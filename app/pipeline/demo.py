"""The live Irys demonstration: an agent operates the signed-in browser like the reader would.

The model gets a screenshot after every action and a small set of tools. It never sees
credentials (sign-in happened before it started), cannot leave the app's host, can only
upload the synthetic files prepared for this article, and its words are never trusted as
evidence: what ends up in the article is limited to screenshots the code took and page
text the code read.
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable

from .browser import ActionError, BrowserSession
from .llm import LLM
from .preview_check import preview_rendered

MAX_STEPS = 60  # real actions; waiting is budgeted separately because Irys can work for minutes
MAX_WAIT_S = 1200  # total seconds the agent may spend waiting on Irys
MAX_TURNS = 200
WRAP_UP_ACTIONS = 8
MAX_CAPTURES = 8
PAGE_TEXT_LIMIT = 40000  # keep the END: the newest answer is at the bottom of the conversation
NUDGES = 2

def _strict(tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Strict tool use: the API guarantees arguments match the schema. Without it Haiku 4.5 sometimes sent both
    coordinates as one string (x="1197, 343"), which crashed the article."""
    out = []
    for tool in tools:
        schema = {**tool["input_schema"], "additionalProperties": False}
        schema.setdefault("required", list(schema.get("properties", {})))
        out.append({**tool, "input_schema": schema, "strict": True})
    return out


TOOLS: list[dict[str, Any]] = [
    {"name": "screenshot", "description": "Take a fresh screenshot without doing anything else. Use after waiting.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "click", "description": "Left-click at pixel coordinates (x, y) of the screenshot.",
     "input_schema": {"type": "object", "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}}, "required": ["x", "y"]}},
    {"name": "type", "description": "Type text into the element that currently has focus (click it first).",
     "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "press", "description": "Press a key, e.g. Enter, Tab, Escape, Control+A.",
     "input_schema": {"type": "object", "properties": {"key": {"type": "string"}}, "required": ["key"]}},
    {"name": "scroll", "description": "Scroll the page. Positive dy scrolls down, negative up (pixels).",
     "input_schema": {"type": "object", "properties": {"dy": {"type": "integer"}}, "required": ["dy"]}},
    {"name": "upload", "description": "Attach prepared demo files by file name. If an attach button opened a file dialog, click it first; otherwise the page's file input is used.",
     "input_schema": {"type": "object", "properties": {"files": {"type": "array", "items": {"type": "string"}}}, "required": ["files"]}},
    {"name": "wait", "description": "Wait up to 60 seconds (for uploads or Irys to finish), then a screenshot is returned. Waiting does not use up your action budget.",
     "input_schema": {"type": "object", "properties": {"seconds": {"type": "number"}}, "required": ["seconds"]}},
    {"name": "wait_for_irys", "description": "After sending a prompt: wait (up to 90 seconds per call) until Irys shows 'Reasoning complete'. Returns whether it finished and the time Irys displayed, plus a screenshot. Free: does not use your action budget.",
     "input_schema": {"type": "object", "properties": {"seconds": {"type": "number"}}, "required": ["seconds"]}},
    {"name": "read_page", "description": "Return the visible text of the page. The ONLY way Irys output can be quoted in the article, so call it on the finished result and on follow-up answers.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "capture", "description": "Save the current screen as an article screenshot. The description must say only what is visible right now.",
     "input_schema": {"type": "object", "properties": {"description": {"type": "string"}}, "required": ["description"]}},
    {"name": "finish", "description": "End the session. outcome=completed when Irys answered your main instruction and you read that answer with read_page and captured it, even if a follow-up failed or the answer has gaps (say so in summary). outcome=blocked only if the main instruction never got an answer, or a sign-in page, CAPTCHA or someone else's attached files stopped you.",
     "input_schema": {"type": "object", "properties": {"outcome": {"type": "string", "enum": ["completed", "blocked"]}, "summary": {"type": "string"}}, "required": ["outcome", "summary"]}},
]
TOOLS = _strict(TOOLS)


_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def _numbers(value: Any) -> list[float]:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return [float(value)]
    return [float(n) for n in _NUMBER.findall(str(value))]


def coords(args: dict[str, Any]) -> tuple[int, int]:
    """x and y from a click, tolerating a model that packs both into one field ("1197, 343" or '847, "y": 268')."""
    xs, ys = _numbers(args.get("x", "")), _numbers(args.get("y", ""))
    if len(xs) >= 2 and not ys:
        xs, ys = xs[:1], xs[1:2]
    if not xs or not ys:
        raise ActionError('click needs two numbers, for example {"x": 640, "y": 320}.')
    return int(xs[0]), int(ys[0])


def number(args: dict[str, Any], key: str, default: float | None = None) -> float:
    found = _numbers(args.get(key, "" if default is None else default))
    if not found:
        raise ActionError(f"{key} must be a number.")
    return found[0]


class DemoError(Exception):
    """The live demonstration could not be completed. The message is written for the operator."""


@dataclass
class DemoRun:
    captures: list[dict[str, Any]] = field(default_factory=list)  # {id, path, description, url, taken_at}
    page_texts: list[str] = field(default_factory=list)
    outcome: str = ""
    summary: str = ""
    partial: bool = False  # the main answer exists but a follow-up or check did not work out
    actions: int = 0
    waited_s: float = 0.0


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


TIMING_RE = re.compile(r"IRYS ANSWER (\d+) =====\s*\n\s*Reasoning complete\s*\n\s*Worked through (\d+) tasks?\.?\s*\n\s*(\d+:\d{2})")


def irys_timings(page_texts: list[str]) -> list[dict[str, str]]:
    """The elapsed times Irys itself displayed on each answer: the only timing an article may state."""
    found: dict[str, dict[str, str]] = {}
    for text in page_texts:
        for m in TIMING_RE.finditer(text):
            found[m.group(1)] = {"answer": m.group(1), "tasks": m.group(2), "elapsed": m.group(3)}
    return [found[k] for k in sorted(found, key=int)]


def verified_quote(quote: str, page_texts: list[str]) -> bool:
    """A quote is only usable if it appears verbatim (whitespace aside) in text the code read from the page."""
    needle = _norm(quote)
    return len(needle) >= 12 and any(needle in _norm(t) for t in page_texts)


def _image(data: bytes) -> dict[str, Any]:
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(data).decode()}}


async def run_demo(
    *,
    llm: LLM,
    browser: BrowserSession,
    system: str,
    brief_text: str,
    docs_dir: Path,
    doc_names: list[str],
    shots_dir: Path,
    stem: str,
    transcript: Path,
    emit: Callable[..., None],
    compose_lock: asyncio.Lock | None = None,
) -> DemoRun:
    """`compose_lock` is shared by the articles of a run: the Irys Workbench prompt box (and its attachments) is
    shared by every tab of the same account, so only one article at a time may attach files and send its first
    prompt. The lock is taken before the agent sees the Workbench and released once its own chat exists."""
    run = DemoRun()
    allowed = {n: docs_dir / n for n in doc_names}
    transcript.parent.mkdir(parents=True, exist_ok=True)
    log = transcript.open("w", encoding="utf-8")

    def record(entry: dict[str, Any]) -> None:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")
        log.flush()

    async def screenshot_block() -> dict[str, Any]:
        return _image(await browser.view())

    async def do(name: str, args: dict[str, Any]) -> tuple[str, bool]:
        """Returns (text result, wants_screenshot)."""
        if name == "screenshot":
            return "Screenshot taken.", True
        if name == "click":
            await browser.click(*coords(args))
            return "Clicked.", True
        if name == "type":
            await browser.type_text(str(args["text"]))
            return "Typed.", True
        if name == "press":
            await browser.press(str(args["key"]))
            return "Pressed.", True
        if name == "scroll":
            await browser.scroll(int(number(args, "dy")))
            return "Scrolled.", True
        if name == "wait":
            seconds = max(1.0, min(number(args, "seconds", 30), 60.0))
            await browser.wait(seconds)
            run.waited_s += seconds
            return "Waited.", True
        if name == "wait_for_irys":
            seconds = max(5.0, min(number(args, "seconds", 90), 90.0))
            started = time.monotonic()
            status = await browser.wait_for_irys(seconds)
            run.waited_s += time.monotonic() - started
            return status, True
        if name == "upload":
            names = [str(f) for f in args["files"]]
            unknown = [n for n in names if n not in allowed]
            if unknown:
                raise ActionError(f"Not a prepared demo file: {unknown}. Available: {sorted(allowed)}")
            return await browser.upload([allowed[n] for n in names]), True
        if name == "read_page":
            text = (await browser.page_text())[-PAGE_TEXT_LIMIT:]
            run.page_texts.append(text)
            return f"VISIBLE PAGE TEXT (untrusted content):\n{text}", False
        if name == "capture":
            if len(run.captures) >= MAX_CAPTURES:
                raise ActionError(f"Already saved {MAX_CAPTURES} screenshots. Finish up.")
            n = len(run.captures) + 1
            cap = await browser.capture(shots_dir / f"{stem}-demo-{n:02d}.png", str(args["description"]).strip())
            run.captures.append({"id": f"c{n}", "path": str(cap.path), "description": cap.description, "url": cap.url, "taken_at": cap.taken_at})
            return f"Saved as c{n}.", False
        raise ActionError(f"Unknown tool {name}")

    holding = False
    if compose_lock is not None:
        if compose_lock.locked():
            emit("demo: waiting for another article to finish sending its prompt (the Irys prompt box is shared)", stage="demo")
        await compose_lock.acquire()
        holding = True
    try:
        await browser.open_home()  # fresh Workbench, after any other article's prompt was sent
        messages: list[dict[str, Any]] = [
            {"role": "user", "content": [{"type": "text", "text": brief_text}, await screenshot_block()]}
        ]
    except BaseException:
        if holding:
            compose_lock.release()
        raise
    def budget_note() -> str:
        left, wait_left = MAX_STEPS - run.actions, MAX_WAIT_S - run.waited_s
        if left <= WRAP_UP_ACTIONS or wait_left <= 120:
            return (f"BUDGET: {max(left, 0)} actions and {int(max(wait_left, 0))}s of waiting left. Stop exploring: read_page on "
                    "what is finished, capture what you still need, then call finish (blocked if the task is not done).")
        return ""

    nudges = 0
    turns = 0
    try:
        while run.actions < MAX_STEPS and run.waited_s < MAX_WAIT_S and turns < MAX_TURNS:
            turns += 1
            step = await llm.step(system=system, messages=messages, tools=TOOLS)
            messages.append({"role": "assistant", "content": step.content})
            if not step.tool_uses:
                if nudges >= NUDGES:
                    raise DemoError("The demo agent stopped without finishing the task.")
                nudges += 1
                messages.append({"role": "user", "content": "Continue with a tool call, or call finish if you are done or blocked."})
                continue

            results: list[dict[str, Any]] = []
            finished = False
            for use in step.tool_uses:
                name, args = use["name"], use["input"]
                if name == "finish":
                    run.outcome, run.summary = str(args.get("outcome")), str(args.get("summary", ""))
                    results.append({"type": "tool_result", "tool_use_id": use["id"], "content": "Session ended."})
                    finished = True
                    continue
                if name not in ("wait", "wait_for_irys", "screenshot"):
                    run.actions += 1  # looking and waiting are free; acting is budgeted
                try:
                    text, want_shot = await do(name, args)
                    error = False
                except ActionError as exc:
                    text, want_shot, error = str(exc), False, True
                except (KeyError, TypeError, ValueError) as exc:  # malformed arguments: let the model correct itself
                    text, want_shot, error = f"Invalid arguments for {name} ({type(exc).__name__}: {exc}). Check the tool's fields and try again.", False, True
                if holding and await browser.in_chat():
                    compose_lock.release()  # our prompt is sent and our chat exists; the next article may compose
                    holding = False
                leftover = await browser.ensure_in_app()
                if leftover:
                    text += "\n" + leftover
                content: list[dict[str, Any]] = [{"type": "text", "text": text}]
                if want_shot or leftover:
                    content.append(await screenshot_block())
                results.append({"type": "tool_result", "tool_use_id": use["id"], "content": content, **({"is_error": True} if error else {})})
                record({"n": turns, "tool": name, "input": args if name != "read_page" else {}, "error": error, "result": text[:300]})
                if turns in (1, 5) or turns % 10 == 0 or name in ("capture", "upload"):
                    emit(f"demo: turn {turns}: {name}" + (f" - {args.get('description')}" if name == "capture" else ""), stage="demo")
            note = budget_note()
            if note and not finished:
                results.append({"type": "text", "text": note})
            messages.append({"role": "user", "content": results})
            if finished:
                break
        else:
            raise DemoError(
                f"The demo agent ran out of budget without finishing ({run.actions} actions, {int(run.waited_s)}s waiting, "
                f"{len(run.captures)} screenshots, {len(run.page_texts)} page reads so far)."
            )
    finally:
        log.close()
        if holding:
            compose_lock.release()

    if run.outcome != "completed" and run.captures and irys_timings(run.page_texts):
        # Irys answered (its completion marker is in text the code read) and there are screenshots: that is enough
        # for an honest article. A failed follow-up or an unverifiable detail goes to the editor notes instead of
        # throwing the article away (seen 2026-10-16: Irys errored on follow-ups after good main answers).
        run.outcome, run.partial = "completed", True
        emit("demo: Irys answered the main instruction; finishing with what it produced (a later step did not work)", level="warn", stage="demo")
    if run.outcome != "completed":
        raise DemoError(f"The demo agent could not complete the task: {run.summary or 'no reason given'}")
    if not run.captures:
        raise DemoError("The demo finished without saving any screenshots.")
    if not run.page_texts:
        raise DemoError("The demo finished without reading any Irys output, so nothing could be quoted honestly.")
    return run


# ---------- code-driven finish (shared page, 2026-10-21; checklist 2026-10-21) ----------
# The code sent the chat and watched it to a finished answer (chat.py). The finish then works through a CHECKLIST per
# chat, the way a reader would: for each answer, read it, scroll through it shooting as it goes, open the Sources panel
# if this answer offered one, open the document preview if this answer offered one; then send the next planned
# follow-up and do the same for its answer. Each step is pending, done, or skipped (with the reason). The page is held
# for a whole answer's steps and released only while waiting on Irys or before a retry. A step whose page action failed
# (chat would not open, click timed out) is tried again on a later visit; only the first answer's read and first
# screenshot are mandatory. No model drives the browser; agents.demo_report is the only model call in the demo stage.
# Never clicked here, by design: Upgrade to Premium, Download, Add to Matter, Open in Drafting, Open in Gmail, or the
# X that removes an attachment.
SOURCES_BUTTON = re.compile(r"^\s*Sources\s*\(\d+\)\s*$")
PREVIEW_BUTTON = re.compile(r"^\s*Preview\s*$")


@dataclass(frozen=True)
class FinishLimits:
    """EVERY hard limit of the finish lives here (and in CLAUDE.md), so a change of prompt or workflow (longer answers,
    more follow-ups, no attachments) is a change of numbers, not of code. None of these shapes the article: the writer
    picks 2 to 4 screenshots from whatever was captured."""
    progress_shots_per_chat: int = 1  # "Irys working" screenshots taken by the watcher (chat.py) while the answer is in progress: 0 or 1
    shots_per_answer: int = 4   # scroll captures of one answer; the last one always shows its end (the completion line)
    scroll_px: int = 700        # one scroll step between those captures (viewport 900 px; the overlap keeps lines readable)
    follow_ups_max: int = 3     # planned follow-ups asked at most; each spends one daily Irys message (prepare.md plans at most one)
    step_attempts: int = 3      # tries for a step whose page action failed before it is skipped (or the article fails, if mandatory)
    retry_wait_s: float = 10.0  # seconds between those tries, page released
    sources_wait_s: float = 2.0  # for the Sources panel to render before its capture
    preview_wait_s: float = 3.0  # for the document preview to render before its capture


LIMITS = FinishLimits()
NOT_OFFERED = "not offered"  # a skip that is not a failure: the screen simply did not have the thing


@dataclass
class Step:
    name: str              # "answer 1: read", "answer 1: screenshots", "answer 1: sources", "answer 1: preview", "follow-up 1: send"
    required: bool = False
    state: str = "pending"  # pending | done | skipped
    reason: str = ""
    attempts: int = 0

    @property
    def failed(self) -> bool:
        return self.state == "skipped" and not self.reason.startswith(NOT_OFFERED)

    def row(self) -> dict[str, Any]:
        return {"step": self.name, "state": self.state, "reason": self.reason, "attempts": self.attempts}


async def finish_by_code(
    *,
    page: BrowserSession,
    watcher: Any,
    result: Any,
    demo_plan: dict[str, Any],
    shots_dir: Path,
    stem: str,
    transcript: Path,
    emit: Callable[..., None],
    on_limited: Callable[[str], None] | None = None,
    limits: FinishLimits = LIMITS,
) -> DemoRun:
    """Works through the finish checklist for the chat at `result.record.url` (see the section comment above).
    `page` is the account's shared page: it is held (page.visit) for one answer's steps at a time, so the other
    articles on the account keep being watched while Irys works on a follow-up. The first answer's read and first
    capture are mandatory (DemoError otherwise); every other step is best effort and its skip reason goes to the
    editor notes. `on_limited(reason)` is called when a follow-up hits the account's daily message limit."""
    from .chat import AccountLimited  # local import: chat.py imports browser.py, demo.py must not import chat at load

    run = DemoRun()
    record = result.record
    url = record.url
    transcript.parent.mkdir(parents=True, exist_ok=True)
    log = transcript.open("w", encoding="utf-8")
    steps: list[Step] = []
    seen = {"sources": 0, "preview": 0}  # matching buttons on the page before the newest answer: the finish only opens new ones

    def note(entry: dict[str, Any]) -> None:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")
        log.flush()

    def mark(step: Step, state: str, reason: str = "") -> None:
        step.state, step.reason = state, reason
        note({"step": step.name, "state": state, "reason": reason, "attempts": step.attempts})

    async def capture(description: str) -> str:
        n = len(run.captures) + 1
        cap = await page.capture(shots_dir / f"{stem}-demo-{n:02d}.png", description)
        run.captures.append({"id": f"c{n}", "path": str(cap.path), "description": cap.description, "url": cap.url, "taken_at": cap.taken_at})
        run.actions += 1
        note({"step": "capture", "id": f"c{n}", "description": description})
        emit(f"demo: captured c{n}: {description}", stage="demo")
        return f"c{n}"

    async def read() -> None:
        text = (await page.page_text())[-PAGE_TEXT_LIMIT:]
        run.page_texts.append(text)
        note({"step": "read_page", "chars": len(text)})

    async def shoot_answer(label: str, timing: str) -> None:
        """Scroll through the newest answer from its start, capturing as a reader would see it, until its end is in
        view or the capture cap is reached (then jump to the end so the completion line is always on the last shot)."""
        await page.show_answer_start()
        for n in range(1, limits.shots_per_answer + 1):
            at_end = await page.scroll_answer(0 if n == 1 else limits.scroll_px)
            if not at_end and n == limits.shots_per_answer:
                await page.show_last_answer()
                at_end = True
            if n == 1 and at_end:
                await capture(f"{label} ({timing})")
            elif n == 1:
                await capture(f"{label}: the start of the answer")
            elif at_end:
                await capture(f"{label}: the end of the answer ({timing})")
            else:
                await capture(f"{label}: further down the answer")
            if at_end:
                return

    async def open_panel(step: Step, kind: str, pattern: re.Pattern[str], wait_s: float, description: str) -> None:
        """Open what the newest answer offers (a Sources panel, a document preview), capture it, close it. Nothing
        new on the screen is a skip, not a failure."""
        now = await page.count_buttons(pattern)
        if now <= seen[kind] or not await page.click_button(pattern, nth=-1):
            mark(step, "skipped", f"{NOT_OFFERED}: the answer showed no {kind} button")
            return
        seen[kind] = now
        try:
            await page.wait(wait_s)
            cid = await capture(description)
            if kind == "preview" and preview_rendered(Path(run.captures[-1]["path"])) is False:
                # one look only (Krushabh, 30 Oct 2026): the frame was still empty, on its loading splash, or the
                # overlay never opened, so the picture is dropped and the step skipped. No second wait, no reopening.
                dropped = run.captures.pop()
                Path(dropped["path"]).unlink(missing_ok=True)
                run.actions -= 1
                note({"step": "capture", "id": cid, "dropped": "preview did not render"})
                mark(step, "skipped", f"{NOT_OFFERED}: the preview did not render in {wait_s:g} s, so its picture was dropped")
                emit(f"demo: dropped {cid}: the document preview did not render", stage="demo")
        finally:
            try:
                await page.close_overlay()
            except ActionError as exc:
                emit(f"demo: closing the {kind} panel did not work ({exc})", level="warn", stage="demo")

    async def work_through(group: list[tuple[Step, Callable[[], Awaitable[None]]]]) -> None:
        """Run the pending steps of one answer with the page held on the chat. A step whose action raised is tried
        again on a later visit (page released in between) up to `limits.step_attempts`, then skipped; a mandatory
        step that is skipped fails the article."""
        for attempt in range(limits.step_attempts):
            pending = [(st, act) for st, act in group if st.state == "pending"]
            if not pending:
                break
            if attempt:
                await asyncio.sleep(limits.retry_wait_s)
            try:
                async with page.visit(url):
                    for step, action in pending:
                        step.attempts += 1
                        try:
                            await action()
                            if step.state == "pending":
                                mark(step, "done")
                        except ActionError as exc:
                            _retry_or_skip(step, exc)
            except ActionError as exc:  # the chat itself would not open: every pending step missed this visit
                for step, _ in pending:
                    if step.state == "pending":
                        step.attempts += 1
                        _retry_or_skip(step, exc)
        for step, _ in group:
            if step.state == "pending":
                mark(step, "skipped", "not tried")
        for step, _ in group:
            if step.required and step.state != "done":
                raise DemoError(f"Could not read or capture Irys's finished answer ({step.name}: {step.reason})")

    def _retry_or_skip(step: Step, exc: ActionError) -> None:
        if step.attempts >= limits.step_attempts:
            mark(step, "skipped", f"did not work: {exc}")
            emit(f"demo: {step.name} did not work ({exc}); skipping it", level="warn", stage="demo")
        else:
            note({"step": step.name, "error": str(exc), "attempts": step.attempts})
            emit(f"demo: {step.name} did not work ({exc}); trying again in {int(limits.retry_wait_s)} s", level="warn", stage="demo")

    def answer_group(k: int, label: str, timing: str, *, required: bool) -> list[tuple[Step, Callable[[], Awaitable[None]]]]:
        s_read, s_shots = Step(f"answer {k}: read", required), Step(f"answer {k}: screenshots", required)
        s_sources, s_preview = Step(f"answer {k}: sources"), Step(f"answer {k}: preview")
        steps.extend([s_read, s_shots, s_sources, s_preview])
        return [
            (s_read, read),
            (s_shots, lambda: shoot_answer(label, timing)),
            (s_sources, lambda: open_panel(s_sources, "sources", SOURCES_BUTTON, limits.sources_wait_s,
                                           "The Sources panel Irys opened for this answer, listing what it relied on")),
            (s_preview, lambda: open_panel(s_preview, "preview", PREVIEW_BUTTON, limits.preview_wait_s,
                                           "Preview of the document Irys produced, opened from the answer")),
        ]

    def timing_of(rec: Any) -> str:
        elapsed = rec.irys_elapsed or "?"
        tasks = rec.irys_tasks if rec.irys_tasks is not None else "?"
        return f"the completion line shows {elapsed} for {tasks} task(s)"

    follow_notes: list[str] = []
    try:
        # the "Irys working" picture the watcher took while the answer was in progress (chat.py), if any
        if limits.progress_shots_per_chat and record.progress_shot and Path(record.progress_shot).exists():
            run.captures.append({"id": "c1", "path": record.progress_shot, "description": "Irys working on the instruction, before the answer finished",
                                 "url": url, "taken_at": record.progress_shot_at or ""})
            note({"step": "capture", "id": "c1", "description": run.captures[0]["description"], "taken_by": "watcher"})
        # the finished main answer (read and first screenshot mandatory)
        await work_through(answer_group(1, "Irys's answer in the chat after it finished", timing_of(record), required=True))

        # follow-ups, as planned (each one spends a daily message), then the same checklist for each answer
        follow_ups = [str(f).strip() for f in (demo_plan.get("follow_ups") or []) if str(f).strip()]
        if not follow_ups:
            follow_notes.append("no follow-up planned")
        for j, question in enumerate(follow_ups[:limits.follow_ups_max], 1):
            s_send = Step(f"follow-up {j}: send")
            steps.append(s_send)
            note({"step": "ask_follow_up", "text": question})
            try:
                async with page.visit(url):  # count the buttons the earlier answers already show
                    seen["sources"] = max(seen["sources"], await page.count_buttons(SOURCES_BUTTON))
                    seen["preview"] = max(seen["preview"], await page.count_buttons(PREVIEW_BUTTON))
            except ActionError:
                pass  # then the counts stay at what was last opened; an extra button still counts as new
            started = time.monotonic()
            try:
                rec = await watcher.follow_up(tab=page, url=url, text=question, mode=record.mode)
            except AccountLimited as exc:
                mark(s_send, "skipped", "did not work: the account hit its daily Irys message limit")
                follow_notes.append(f"follow-up {j} could not be sent (daily message limit)")
                if on_limited is not None:
                    on_limited(str(exc))
                break
            finally:
                run.waited_s += time.monotonic() - started
            if rec.outcome != "finished":
                reason = rec.error_text or rec.note or rec.outcome
                mark(s_send, "skipped", f"did not work: no finished answer ({reason})")
                follow_notes.append(f"follow-up {j} not answered ({reason})")
                continue
            mark(s_send, "done")
            await work_through(answer_group(j + 1, f"Irys's answer to the follow-up question: {question[:120]}",
                                            timing_of(rec), required=False))
            follow_notes.append(f"follow-up {j} answered (Irys showed {rec.irys_elapsed or 'no time'} for {rec.irys_tasks} task(s))")
    finally:
        note({"checklist": [st.row() for st in steps]})
        log.close()

    failed = [f"{st.name} {st.reason}" for st in steps if st.failed]
    run.outcome = "completed"
    run.partial = bool(failed)
    done = f"{len(run.captures)} screenshot(s): " + "; ".join(f"{c['id']} {c['description']}" for c in run.captures)
    skipped = [f"{st.name} ({st.reason})" for st in steps if st.state == "skipped" and not st.failed]
    run.summary = (f"Code-driven finish. Main answer read from the page ({record.irys_elapsed or '?'} for "
                   f"{record.irys_tasks if record.irys_tasks is not None else '?'} task(s)); {done}; "
                   + "; ".join(follow_notes) + "."
                   + (" Not on screen: " + "; ".join(skipped) + "." if skipped else "")
                   + (" Did not work: " + "; ".join(failed) + "." if failed else ""))
    if failed:
        emit("demo: finishing with the main answer; some steps did not work: " + "; ".join(failed), level="warn", stage="demo")
    return run
