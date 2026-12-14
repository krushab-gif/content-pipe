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
from typing import Any, Callable

from .browser import ActionError, BrowserSession
from .llm import LLM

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
