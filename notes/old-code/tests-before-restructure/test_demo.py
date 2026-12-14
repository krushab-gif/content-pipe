import asyncio

import pytest

from app.config import Settings
from app.pipeline import demo
from app.pipeline.demo import DemoError, run_demo
from app.pipeline.llm import StepResult
from tests.fakes import FakeSession


class Scripted:
    """Plays a fixed list of (tool, input) calls, one per turn, and records what the agent was told."""

    def __init__(self, calls):
        self.calls, self.i, self.seen = calls, 0, []

    async def step(self, *, system, messages, tools):
        self.seen.append(messages[-1])
        name, args = self.calls[min(self.i, len(self.calls) - 1)]
        self.i += 1
        use = {"id": f"t{self.i}", "name": name, "input": args}
        return StepResult(content=[{"type": "tool_use", **use}], text="", tool_uses=[use], stop_reason="tool_use")


def play(tmp_path, calls):
    session = FakeSession(Settings(output_dir=tmp_path, state_dir=tmp_path), None, print)
    llm = Scripted(calls)
    coro = run_demo(llm=llm, browser=session, system="", brief_text="x", docs_dir=tmp_path, doc_names=[],
                    shots_dir=tmp_path / "s", stem="a", transcript=tmp_path / "t.jsonl", emit=lambda *a, **k: None)
    return llm, asyncio.run(coro)


TAIL = [("read_page", {}), ("capture", {"description": "result"}), ("finish", {"outcome": "completed", "summary": "ok"})]


def test_waiting_does_not_use_the_action_budget(tmp_path):
    waits = [("wait", {"seconds": 10})] * (demo.MAX_STEPS + 20)  # more waits than the action limit
    _, run = play(tmp_path, waits + TAIL)
    assert run.outcome == "completed"
    assert run.waited_s == 10 * len(waits)
    assert run.actions == 2  # read_page and capture; waits are free


def test_wait_budget_is_finite(tmp_path):
    with pytest.raises(DemoError, match="ran out of budget"):
        play(tmp_path, [("wait", {"seconds": 60})] * 50)


def test_budget_warning_and_failure_message(tmp_path):
    with pytest.raises(DemoError, match="ran out of budget"):
        play(tmp_path, [("click", {"x": 1, "y": 1})] * 500)


def test_agent_is_warned_before_the_budget_ends(tmp_path):
    calls = [("click", {"x": 1, "y": 1})] * (demo.MAX_STEPS - demo.WRAP_UP_ACTIONS + 1) + TAIL
    llm, run = play(tmp_path, calls)
    warned = [m for m in llm.seen if isinstance(m.get("content"), list) and any(b.get("type") == "text" and "BUDGET" in b.get("text", "") for b in m["content"])]
    assert warned and run.outcome == "completed"


def test_shared_prompt_box_is_used_by_one_article_at_a_time(tmp_path):
    """Two articles' demos in parallel: the second may not attach files until the first has sent its prompt."""
    timeline = []

    class Tab(FakeSession):
        def __init__(self, name):
            super().__init__(Settings(output_dir=tmp_path, state_dir=tmp_path), None, print)
            self.name, self.sent = name, False

        async def upload(self, paths):
            timeline.append((self.name, "attach"))
            await asyncio.sleep(0.01)
            return "ok"

        async def press(self, key):
            self.sent = True
            timeline.append((self.name, "send"))

        async def wait_for_irys(self, timeout_s):
            await asyncio.sleep(0.02)  # Irys answering runs in parallel
            timeline.append((self.name, "answered"))
            return "Irys finished: worked through 1 task(s) in 0:10."

        async def in_chat(self):
            return self.sent

    calls = [("upload", {"files": ["doc.docx"]}), ("press", {"key": "Enter"}), ("wait_for_irys", {"seconds": 30})] + TAIL
    (tmp_path / "doc.docx").write_text("x")
    lock = asyncio.Lock()

    async def one(name):
        return await run_demo(llm=Scripted(list(calls)), browser=Tab(name), system="", brief_text="x", docs_dir=tmp_path,
                              doc_names=["doc.docx"], shots_dir=tmp_path / name, stem=name, transcript=tmp_path / f"{name}.jsonl",
                              emit=lambda *a, **k: None, compose_lock=lock)

    async def both():
        return await asyncio.gather(one("a"), one("b"))

    runs = asyncio.run(both())
    assert all(r.outcome == "completed" for r in runs)
    first, second = timeline[0][0], "b" if timeline[0][0] == "a" else "a"
    assert timeline.index((first, "send")) < timeline.index((second, "attach"))  # never two drafts at once
    assert not lock.locked()



def test_malformed_click_arguments_are_parsed_or_returned_as_errors(tmp_path):
    """Haiku sent x="1197, 343" and x='847, "y": 268'. Both must work; nonsense must not crash the article."""
    from app.pipeline.demo import TOOLS, coords

    assert coords({"x": "1197, 343"}) == (1197, 343)
    assert coords({"x": '847, "y": 268'}) == (847, 268)
    assert coords({"x": 10, "y": 20}) == (10, 20)

    clicks = []

    class Tab(FakeSession):
        async def click(self, x, y):
            clicks.append((x, y))

    session = Tab(Settings(output_dir=tmp_path, state_dir=tmp_path), None, print)
    llm = Scripted([("click", {"x": "1197, 343"}), ("click", {"x": "nonsense"}), ("scroll", {}), ("press", {})] + TAIL)
    run = asyncio.run(run_demo(llm=llm, browser=session, system="", brief_text="x", docs_dir=tmp_path, doc_names=[],
                               shots_dir=tmp_path / "s", stem="a", transcript=tmp_path / "t.jsonl", emit=lambda *a, **k: None))
    assert run.outcome == "completed" and clicks == [(1197, 343)]
    errors = [b for m in llm.seen for b in (m.get("content") if isinstance(m.get("content"), list) else []) if isinstance(b, dict) and b.get("is_error")]
    assert len(errors) == 3  # bad click, scroll without dy, press without key: reported back, not fatal

    # every tool is strict, so the API itself enforces well-formed arguments
    assert all(t.get("strict") and t["input_schema"]["additionalProperties"] is False for t in TOOLS)



def test_main_answer_is_enough_when_a_follow_up_fails(tmp_path):
    """Seen 2026-10-16: good main answers thrown away because a follow-up errored. Irys's completion marker in text the
    code read, plus screenshots, makes the demo usable; it is marked partial for the editor notes."""

    class Tab(FakeSession):
        async def page_text(self):
            return "===== IRYS ANSWER 2 =====\nReasoning complete\nWorked through 3 tasks.\n1:41\nA full answer."

    def demo(calls):
        session = Tab(Settings(output_dir=tmp_path, state_dir=tmp_path), None, print)
        return asyncio.run(run_demo(llm=Scripted(calls), browser=session, system="", brief_text="x", docs_dir=tmp_path,
                                    doc_names=[], shots_dir=tmp_path / "s", stem="a", transcript=tmp_path / "t.jsonl",
                                    emit=lambda *a, **k: None))

    run = demo([("read_page", {}), ("capture", {"description": "answer"}),
                ("finish", {"outcome": "blocked", "summary": "follow-up errored twice"})])
    assert run.outcome == "completed" and run.partial

    # no Irys answer at all: still a failure
    with pytest.raises(DemoError):
        demo([("capture", {"description": "prompt sent"}), ("finish", {"outcome": "blocked", "summary": "Irys never answered"})])


def test_blocked_without_any_answer_stays_blocked(tmp_path):
    session = FakeSession(Settings(output_dir=tmp_path, state_dir=tmp_path), None, print)
    session.PAGE_TEXT = "Workbench home with someone else's files attached"
    with pytest.raises(DemoError, match="other files"):
        asyncio.run(run_demo(llm=Scripted([("capture", {"description": "home"}),
                                           ("finish", {"outcome": "blocked", "summary": "other files were attached"})]),
                             browser=session, system="", brief_text="x", docs_dir=tmp_path, doc_names=[],
                             shots_dir=tmp_path / "s", stem="a", transcript=tmp_path / "t.jsonl", emit=lambda *a, **k: None))
