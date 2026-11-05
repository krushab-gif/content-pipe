"""A stand-in browser for tests that do not need a real one."""

from __future__ import annotations

import asyncio
import contextlib
import re

from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from app.pipeline.browser import Capture, LoginError


class FakeSession:
    def __init__(self, settings, credentials, emit, fail=None):
        self.settings = settings
        self.credentials = credentials
        self.emit = emit
        self.fail = fail
        self.logins = 0
        self.captures = 0
        self.actions = []

    async def __aenter__(self):
        if self.fail == "browser_unavailable":
            raise LoginError("browser_unavailable", "The browser could not start: fake")
        return self

    async def __aexit__(self, *_exc):
        return False

    async def login(self):
        self.logins += 1
        if self.fail == "rejected":
            raise LoginError("rejected", "Irys rejected the email or password.")
        if self.fail == "leaky":
            # Simulates a lower layer that accidentally echoed the password.
            raise LoginError("timeout", f"boom while typing {self.credentials.password}")

    async def open_home(self):
        pass

    # demo actions
    PAGE_TEXT = "Irys answer: The agreement has no limitation of liability clause, so liability is uncapped."

    async def view(self) -> bytes:
        import io

        buf = io.BytesIO()
        Image.new("RGB", (64, 40), (200, 210, 220)).save(buf, "JPEG")
        return buf.getvalue()

    async def click(self, x, y):
        self.actions.append(("click", x, y))

    async def type_text(self, text):
        self.actions.append(("type", text))

    async def press(self, key):
        self.actions.append(("press", key))

    async def scroll(self, dy):
        self.actions.append(("scroll", dy))

    async def upload(self, paths):
        self.actions.append(("upload", [p.name for p in paths]))
        assert all(p.exists() for p in paths)
        return "ok"

    # scripted chat (lab restructure): the code attaches, picks the mode, sends and reads the chat itself
    FINISHED_ANSWER = ("Reasoning complete\nWorked through 1 tasks.\n0:42\n"
                       "The agreement has no limitation of liability clause, so liability is uncapped. "
                       "Clause 9 (termination) allows either party to end on 30 days' notice.")

    ERROR_ANSWER = "Sorry, I encountered an error while processing your request."

    async def start_chat(self, files, prompt, mode):
        self.actions.append(("upload", [p.name for p in files]))
        self.actions.append(("start_chat", prompt, mode))
        assert all(p.exists() for p in files)
        self.chats = getattr(self, "chats", 0) + 1  # chats started on this account's page
        convs = getattr(self, "_convs", None)
        if convs is None:
            convs = self._convs = {}
        url = f"https://core.example.test/chat/fake-{self.chats}"
        answer = self.FINISHED_ANSWER
        errors = getattr(self, "chat_errors", None)  # only fake_factory(chat_errors=N) sets it
        stem = next((part for p in files for part in p.parts if part.startswith("article-")), "")  # demo-docs/<stem>/
        if errors and errors.get("left", 0) > 0 and (not errors.get("article") or errors["article"] == stem):
            errors["left"] -= 1  # scripted Irys-side failure: the chat shows an error instead of an answer
            answer = self.ERROR_ANSWER
        convs[url] = [{"role": "user", "text": prompt}, {"role": "assistant", "text": answer}]
        self._current = url
        return url

    @contextlib.asynccontextmanager
    async def visit(self, url):
        self.visits = getattr(self, "visits", 0) + 1
        self._current = url
        yield

    async def send_message(self, text):
        self.actions.append(("send_message", text))
        conv = self._convs[self._current]
        conv.append({"role": "user", "text": text})
        conv.append({"role": "assistant", "text": self.FINISHED_ANSWER})

    async def conversation(self):
        return list(getattr(self, "_convs", {}).get(getattr(self, "_current", ""), []))

    async def click_button(self, pattern, timeout_ms=5000, nth=0):
        return False

    async def count_buttons(self, pattern):
        return 0

    async def show_last_answer(self):
        pass

    async def show_answer_start(self):
        pass

    async def scroll_answer(self, dy):
        return True  # the whole answer fits on one screen

    async def close_overlay(self):
        pass

    async def body_has(self, pattern):
        return False

    async def reload(self):
        self.actions.append(("reload",))

    async def page_text(self):
        return self.PAGE_TEXT

    async def wait(self, seconds):
        pass

    async def wait_for_irys(self, timeout_s):
        return "Irys finished: worked through 1 task(s) in 0:42."

    async def ensure_in_app(self):
        return None

    async def in_chat(self):
        return any(a[0] == "press" for a in self.actions)  # the fake "sends" with Enter

    async def capture(self, path: Path, description: str) -> Capture:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1440, 900), (232, 237, 241)).save(path)
        self.captures += 1
        return Capture(
            path=path,
            description=description,
            url="https://core.example.test/",
            taken_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )

    async def open_tab(self):
        self.tabs = getattr(self, "tabs", 0) + 1
        return self  # the fake has no page state worth separating

    async def close_tab(self):
        pass

    async def capture_signup(self, path: Path) -> Capture:
        self.signup_captured = getattr(self, "signup_captured", 0) + 1
        return await self.capture(path, 'Irys sign-up page: "Start your 7-day free trial"')

    async def failure_screenshot(self, path: Path) -> bool:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (800, 500), (250, 236, 235)).save(path)
        return True


def fake_factory(fail=None, chat_errors=0, chat_errors_article=""):
    """`chat_errors`: how many chats, across every session the factory makes, show an Irys error instead of an answer;
    `chat_errors_article` limits that to one article's chats (its stem, e.g. "article-02")."""
    errors = {"left": chat_errors, "article": chat_errors_article}

    def factory(settings, credentials, emit):
        session = FakeSession(settings, credentials, emit, fail=fail)
        session.chat_errors = errors
        return session

    return factory


# ---------- fake model ----------

from app.pipeline.llm import ResearchResult  # noqa: E402

SOURCE_URL = "https://example.gov/official-guidance"


class FakeLLM:
    """Canned hand-offs. `bad_source` adds a source the tools never returned;
    `dirty` writes a draft containing a banned phrase, an off-ledger URL and an Irys title."""

    def __init__(self, demo_outcome: str = "completed", dirty: bool = False, bad_source: bool = False, fail: str | None = None, delay: float = 0.0, thin: bool = False, snippet: bool = False, thin_once: bool = False):
        self.delay = delay
        self.thin = thin
        self.thin_once = thin_once
        self.thin_seen = False
        self.snippet = snippet
        self.demo_outcome = demo_outcome
        self.model = "claude-sonnet-5-5"
        self.usage: dict[str, dict[str, int]] = {}
        self.step_no = 0
        self.steps: dict[int, int] = {}
        self.dirty = dirty
        self.bad_source = bad_source
        self.fail = fail
        self.calls: list[str] = []
        self.prompts: list[str] = []

    def _tally(self, label):
        u = self.usage.setdefault(label, {"calls": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
        u["calls"] += 1
        u["input"] += 1000
        u["output"] += 500

    async def research(self, *, system, user):
        self._tally("research")
        await asyncio.sleep(self.delay)
        self.calls.append("research")
        self.prompts.append(user)
        if self.fail == "research":
            from app.pipeline.llm import LLMError

            raise LLMError("The Anthropic API rejected ANTHROPIC_API_KEY.")
        return ResearchResult(text=f"Notes. The rule is described at {SOURCE_URL}, {SOURCE_URL}/faq and {SOURCE_URL}/forms. Asked at {SOURCE_URL}/forum.", urls=[SOURCE_URL, SOURCE_URL + "/faq", SOURCE_URL + "/forms", SOURCE_URL + "/forum"])

    async def step(self, *, system, messages, tools):
        from app.pipeline.llm import StepResult

        self._tally("demo-step")
        await asyncio.sleep(self.delay)
        self.calls.append("step")
        script = [
            ("ask_follow_up", {"text": "Which clause is missing?"}),
            ("click", {"x": 100, "y": 200}),
            ("scroll", {"dy": 300}),
            ("wait", {"seconds": 1}),
            ("read_page", {}),
            ("capture", {"description": "Irys answer listing the missing clause"}),
            ("capture", {"description": "Files attached to the prompt box"}),
            ("finish", {"outcome": self.demo_outcome, "summary": "Did the task."}),
        ]
        # one counter per conversation: articles run in parallel and interleave their steps
        key = id(messages)
        n = 0 if len(messages) == 1 else self.steps.get(key, 0)  # a one-message list is a new conversation (ids get reused)
        self.steps[key] = n + 1
        self.step_no = n + 1
        name, args = script[min(n, len(script) - 1)]
        return StepResult(
            content=[{"type": "tool_use", "id": f"t{self.step_no}", "name": name, "input": args}],
            text="", tool_uses=[{"id": f"t{self.step_no}", "name": name, "input": args}], stop_reason="tool_use",
        )

    async def structured(self, *, name, system, user, schema, effort="medium", model=None):
        self._tally(name)
        await asyncio.sleep(self.delay)
        self.calls.append(name)
        self.prompts.append(user)
        if name == "topic-parts":
            # the four input lines back as parts: the question is the decision, the topic line is the law
            lines = dict(line.split(": ", 1) if ": " in line else (line, "") for line in user.splitlines())
            return {"jurisdiction": lines.get("FOCUS") or "United States", "states": [], "law": lines.get("TOPIC", ""),
                    "deadline": "", "decision": lines.get("QUESTION", "")}
        if name in ("topic-same-law", "topic-same-decision"):
            # exact text match stands in for the model's judgement
            head, _, body = user.partition("\n\nLIST:\n")
            want = head.split(": ", 1)[1]
            hits = [int(line.split(". ", 1)[0]) for line in body.splitlines() if line.split(". ", 1)[1] == want]
            if name == "topic-same-law":
                return {"same": hits}
            return {"lines": [{"line": n, "same_situation": n in hits, "same_action": n in hits}
                              for n in range(1, len(body.splitlines()) + 1)]}
        if name == "research-brief":
            sources = [{"id": "s1", "url": SOURCE_URL, "title": "Official guidance", "kind": "primary", "read": "full"},
                       {"id": "s3", "url": SOURCE_URL + "/faq", "title": "FAQ", "kind": "primary", "read": "full"},
                       {"id": "s4", "url": SOURCE_URL + "/forms", "title": "Forms", "kind": "secondary", "read": "full"}]
            if self.thin or (self.thin_once and not self.thin_seen):
                self.thin_seen = True
                sources = sources[:1]
            if self.snippet:
                sources.append({"id": "s5", "url": SOURCE_URL + "/faq", "title": "Snippet page", "kind": "primary", "read": "snippet"})
                sources[1] = {**sources[1], "url": SOURCE_URL + "/forms"}
            if self.bad_source:
                sources.append({"id": "s2", "url": "https://invented.example/paper", "title": "Made up", "kind": "secondary", "read": "full"})
            return {
                "topic": "Annual report filing", "target_question": "When is the annual report due?",
                "question_variants": ["annual report deadline"], "short_answer": "By the date in the guidance.",
                "related_questions": ["What if we miss it?"], "chosen_from_suggestions": False, "rejected_candidates": [],
                "why_now": "x", "reader": "founder", "job_to_be_done": "file", "irys_fit": "x",
                "consequence_of_inaction": "x", "jurisdiction": "Delaware, US",
                "real_user_signals": [{"url": SOURCE_URL + "/forum", "what_it_shows": "A team asking this"}],
                "demand": {"who_asks": "founders at year end", "when_and_why": "the filing date", "verdict": "asked"},
                "sources": sources,
                "facts": [{"claim": "Due by a date", "source_id": "s1", "as_of": "2026-01-01"}] + (
                    [{"claim": "Fake", "source_id": "s2", "as_of": ""}] if self.bad_source else []
                ),
                "unverified": [],
            }
        if name == "topic-pre-pass":
            count = int((re.search(r"THIS RUN: (\d+) articles", user) or ["", "1"])[1])
            spares = int((re.search(r"propose (\d+) spare", user) or ["", "1"])[1])
            picks = ["United States"] * (count + spares)
            return {"candidates": [
                {"jurisdiction": j, "question": f"Do we have to file return {n} in time?",
                 "instrument": f"Form {n}", "reader_decision": f"Whether to file return {n}",
                 "different_from": "a different return", "confidence": "sure"}
                for n, j in enumerate(picks, start=1)
            ]}
        if name == "claim-type":
            return {"claim_type": "legal_duty", "deciding_test": "Test 2: a numbered provision, and the reader ends in a state."}
        if name == "prepare":
            return {"documents": [{"filename": "Service Agreement.docx", "title": "Service Agreement", "description": "Planted: no liability cap",
                                   "paragraphs": ["Example Co agrees to provide services to Harbor Test LLC."]}],
                    "irys_prompt": "Review this agreement for Delaware law issues.", "follow_ups": ["Which clause is missing?"],
                    "what_to_check": ["clause cited"], "mode_hint": "no preference"}
        if name == "demo-report":
            return {"task_summary": "s", "mode_used": "Standard", "prompt_used": "Review this agreement for Delaware law issues.",
                    "steps": [{"title": "Upload", "reader_action": "Attach the file", "capture_ids": ["c2", "c9"]}],
                    "observations": [
                        {"what": "Missing cap", "quote": "The agreement has no limitation of liability clause, so liability is uncapped."},
                        {"what": "Invented", "quote": "Irys found forty hidden problems in the agreement."},
                    ],
                    "limitations": ["A task label showed QUEUED after the answer finished."]}
        if name == "plan":
            return {"title": "How to file your annual report", "meta_description": "x", "target_reader": "x",
                    "short_answer": "x", "why_it_matters": "x", "actions": ["x"], "irys_angle": "x", "demo_goal": "x",
                    "detail_sections": [], "faq": [], "closing_next_step": "x"}
        blocks = [
            {"type": "paragraph", "text": f"Read the [official guidance]({SOURCE_URL}) first. Create a [free Irys account](https://core.iqidis.ai/signup).", "level": 0, "items": []},
            {"type": "paragraph", "text": "First, sign up for a [7-day free trial of Irys](https://core.iqidis.ai/signup).", "level": 0, "items": []},
            {"type": "screenshot", "text": "c0", "level": 0, "items": ["The sign-up page"]},
            {"type": "screenshot", "text": "c1", "level": 0, "items": []},
            {"type": "screenshot", "text": "c2", "level": 0, "items": []},
            {"type": "bullets", "text": "", "level": 0, "items": ["Gather the documents", "Upload them"]},
            {"type": "heading", "text": "Frequently asked questions", "level": 1, "items": []},
            {"type": "heading", "text": "What if we miss it?", "level": 2, "items": []},
            {"type": "paragraph", "text": f"See the [official guidance]({SOURCE_URL}).", "level": 0, "items": []},
        ]
        title = "How to file your annual report"
        if self.dirty:
            title = "How Irys files your report"
            blocks[0]["text"] = "Let's dive in. See https://invented.example/paper for details."
        if name == "write":
            return {"title": title, "editor_notes": ["Check the date."], "blocks": blocks}
        if name.startswith("review-"):
            return {"findings": [{"severity": "should_fix", "quote": "Read", "problem": "Tighten."}] if name == "review-editorial" else []}
        if name == "revise":
            fixed = [{"type": "paragraph", "text": f"Read the [official guidance]({SOURCE_URL}). Create a [free Irys account](https://core.iqidis.ai/signup).", "level": 0, "items": []}] + blocks[1:]
            return {"title": "How to file your annual report", "editor_notes": ["Check the date."], "blocks": fixed if not self.dirty else blocks, "disputed": []}
        raise AssertionError(name)


def fake_llm_factory(**kwargs):
    llm = FakeLLM(**kwargs)

    def factory(settings, emit):
        return llm

    factory.llm = llm
    return factory
