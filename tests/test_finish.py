"""The code-driven finish as a checklist (demo.finish_by_code, 2026-10-21).

A stub page scripts what each answer offers on screen (how tall it is, whether it shows a Sources button or a document
Preview) and which page actions fail; a stub watcher scripts the follow-up outcomes. The tests pin the behaviour a
reader-like finish must have: every answer is scrolled through and shot until its end, what the newest answer offers
is opened once (never an earlier answer's button again), a failed action is retried on a later visit with the page
released in between, and only the first answer's read and first screenshot can fail the article."""

from __future__ import annotations

import asyncio
import contextlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.pipeline.browser import ActionError, Capture
from app.pipeline.chat import AccountLimited, ChatRecord
from app.pipeline.demo import PREVIEW_BUTTON, SOURCES_BUTTON, DemoError, FinishLimits, finish_by_code

URL = "https://core.example.test/chat/abc"


@dataclass
class Answer:
    screens: int = 1          # how many scroll steps until the end of the answer is in view
    sources: bool = False
    preview: bool = False


@dataclass
class StubPage:
    answers: list[Answer]
    fail: dict[str, int] = field(default_factory=dict)  # action name -> how many times it raises before working
    visits: int = 0
    held: bool = False
    actions: list[str] = field(default_factory=list)
    shown: int = 1            # how many answers the chat shows right now
    _scrolled: int = 0

    def _maybe_fail(self, what: str) -> None:
        self.actions.append(what)
        if self.fail.get(what, 0) > 0:
            self.fail[what] -= 1
            raise ActionError(f"{what} broke")

    @contextlib.asynccontextmanager
    async def visit(self, url):
        assert url == URL
        if self.held:
            yield
            return
        self.visits += 1
        self._maybe_fail("visit")
        self.held = True
        try:
            yield
        finally:
            self.held = False

    async def page_text(self):
        self._maybe_fail("read")
        return "===== IRYS ANSWER 1 =====\nReasoning complete\nWorked through 2 tasks.\n0:41\nThe answer."

    async def show_answer_start(self):
        self._maybe_fail("start")
        self._scrolled = 0

    async def show_last_answer(self):
        self._scrolled = self.answers[self.shown - 1].screens

    async def scroll_answer(self, dy):
        if dy:
            self._scrolled += 1
        return self._scrolled >= self.answers[self.shown - 1].screens - 1

    async def count_buttons(self, pattern):
        offered = "sources" if pattern is SOURCES_BUTTON else "preview"
        return sum(1 for a in self.answers[: self.shown] if getattr(a, offered))

    async def click_button(self, pattern, timeout_ms=5000, nth=0):
        what = "sources" if pattern is SOURCES_BUTTON else "preview"
        self._maybe_fail(f"click {what}")
        return await self.count_buttons(pattern) > 0

    async def wait(self, seconds):
        pass

    async def close_overlay(self):
        self.actions.append("close")

    async def capture(self, path: Path, description: str) -> Capture:
        self._maybe_fail("capture")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"png")
        return Capture(path=path, description=description, url=URL, taken_at="2026-10-21T00:00:00+00:00")


class StubWatcher:
    """follow_up answers in order from `outcomes`: "finished", "stalled", or "limited"."""

    def __init__(self, page: StubPage, outcomes: list[str]):
        self.page, self.outcomes, self.records = page, list(outcomes), []

    async def follow_up(self, *, tab, url, text, mode=""):
        assert not self.page.held, "the page must be released while a follow-up is waited on"
        outcome = self.outcomes.pop(0)
        if outcome == "limited":
            raise AccountLimited("daily limit of 30 messages")
        rec = ChatRecord(key="a01-followup", article=1, account=1, role="followup", url=url, outcome=outcome)
        if outcome == "finished":
            rec.irys_elapsed, rec.irys_tasks = "0:30", 1
            self.page.shown += 1
        else:
            rec.note = "no answer text 180 s after the send"
        self.records.append(rec)
        return rec


def record() -> ChatRecord:
    return ChatRecord(key="a01-main", article=1, account=1, role="main", url=URL, outcome="finished",
                      irys_elapsed="0:41", irys_tasks=2, answer_chars=900)


async def finish(tmp_path, page, follow_ups=("Turn that into a table.",), outcomes=("finished",), **limits):
    events = []
    watcher = StubWatcher(page, list(outcomes))
    run = await finish_by_code(
        page=page, watcher=watcher, result=SimpleNamespace(record=record()), demo_plan={"follow_ups": list(follow_ups)},
        shots_dir=tmp_path / "screens", stem="article-01", transcript=tmp_path / "t.jsonl",
        emit=lambda msg, **kw: events.append(msg), limits=FinishLimits(retry_wait_s=0, **limits),
    )
    return run, events, watcher


def checklist(tmp_path) -> dict[str, dict]:
    rows = [json.loads(line) for line in (tmp_path / "t.jsonl").read_text().splitlines()]
    return {r["step"]: r for r in rows[-1]["checklist"]}


class SplashPage(StubPage):
    """Like StubPage, but every capture is a real picture: a dimmed overlay whose frame is empty (the loading state)."""

    async def capture(self, path: Path, description: str) -> Capture:
        from PIL import Image, ImageDraw
        self._maybe_fail("capture")
        path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGB", (1440, 900), (132, 132, 132))
        ImageDraw.Draw(img).rectangle((144, 45, 1296, 855), fill=(255, 255, 255))
        img.save(path)
        return Capture(path=path, description=description, url=URL, taken_at="2026-10-21T00:00:00+00:00")


def test_a_preview_that_did_not_render_is_dropped_without_failing_the_article(tmp_path):
    asyncio.run(_test_a_preview_that_did_not_render_is_dropped_without_failing_the_article(tmp_path))


async def _test_a_preview_that_did_not_render_is_dropped_without_failing_the_article(tmp_path):
    page = SplashPage([Answer(sources=True, preview=True)])
    run, events, _ = await finish(tmp_path, page, follow_ups=())
    descs = [c["description"] for c in run.captures]
    assert any("Sources panel" in d for d in descs) and not any("Preview of the document" in d for d in descs)
    assert page.actions.count("click preview") == 1 and page.actions.count("close") == 2  # opened once, closed, never reopened
    assert len(list((tmp_path / "screens").glob("*.png"))) == len(run.captures)  # the dropped picture is gone from disk
    assert {c["id"] for c in run.captures} == {f"c{i}" for i in range(1, len(run.captures) + 1)}  # numbering stays dense
    step = checklist(tmp_path)["answer 1: preview"]
    assert step["state"] == "skipped" and "did not render" in step["reason"]
    assert not run.partial and any("dropped" in e and "preview did not render" in e for e in events)


def test_each_answer_is_shot_scrolled_through_with_sources_and_preview(tmp_path):
    asyncio.run(_test_each_answer_is_shot_scrolled_through_with_sources_and_preview(tmp_path))


async def _test_each_answer_is_shot_scrolled_through_with_sources_and_preview(tmp_path):
    page = StubPage([Answer(screens=3, sources=True, preview=True), Answer(screens=1, sources=True, preview=True)])
    run, _, _ = await finish(tmp_path, page)
    descs = [c["description"] for c in run.captures]
    assert descs[:3] == ["Irys's answer in the chat after it finished: the start of the answer",
                         "Irys's answer in the chat after it finished: further down the answer",
                         "Irys's answer in the chat after it finished: the end of the answer (the completion line shows 0:41 for 2 task(s))"]
    assert "Sources panel" in descs[3] and "Preview of the document" in descs[4]
    assert descs[5].startswith("Irys's answer to the follow-up question: Turn that into a table. (the completion line shows 0:30")
    assert "Sources panel" in descs[6] and "Preview of the document" in descs[7]  # the follow-up's preview was never taken before
    assert len(run.captures) == 8 and len(run.page_texts) == 2 and not run.partial
    assert all(v["state"] == "done" for v in checklist(tmp_path).values())
    assert page.actions.count("click preview") == 2 and page.actions.count("close") == 4


def test_an_earlier_answers_buttons_are_not_opened_again(tmp_path):
    asyncio.run(_test_an_earlier_answers_buttons_are_not_opened_again(tmp_path))


async def _test_an_earlier_answers_buttons_are_not_opened_again(tmp_path):
    page = StubPage([Answer(sources=True, preview=True), Answer()])  # the follow-up answer offers nothing new
    run, _, _ = await finish(tmp_path, page)
    steps = checklist(tmp_path)
    assert steps["answer 2: sources"]["state"] == "skipped" and steps["answer 2: sources"]["reason"].startswith("not offered")
    assert steps["answer 2: preview"]["reason"].startswith("not offered")
    assert page.actions.count("click preview") == 1 and not run.partial
    assert "Not on screen: answer 2: sources" in run.summary


def test_a_very_long_answer_is_capped_and_still_ends_on_the_completion_line(tmp_path):
    asyncio.run(_test_a_very_long_answer_is_capped_and_still_ends_on_the_completion_line(tmp_path))


async def _test_a_very_long_answer_is_capped_and_still_ends_on_the_completion_line(tmp_path):
    page = StubPage([Answer(screens=40)], )
    run, _, _ = await finish(tmp_path, page, follow_ups=(), shots_per_answer=3)
    descs = [c["description"] for c in run.captures]
    assert len(descs) == 3 and descs[-1].endswith("(the completion line shows 0:41 for 2 task(s))")
    assert "no follow-up planned" in run.summary


def test_a_failed_click_is_retried_on_a_later_visit_with_the_page_released(tmp_path):
    asyncio.run(_test_a_failed_click_is_retried_on_a_later_visit_with_the_page_released(tmp_path))


async def _test_a_failed_click_is_retried_on_a_later_visit_with_the_page_released(tmp_path):
    page = StubPage([Answer(sources=True)], fail={"click sources": 1})
    run, events, _ = await finish(tmp_path, page, follow_ups=())
    assert checklist(tmp_path)["answer 1: sources"] == {"step": "answer 1: sources", "state": "done", "reason": "", "attempts": 2}
    assert page.visits == 2  # read + shots + the failed click on the first visit, the sources step alone on the second
    assert any("trying again" in e for e in events) and not run.partial
    assert any("Sources panel" in c["description"] for c in run.captures)


def test_a_step_that_keeps_failing_is_skipped_and_marks_the_demo_partial(tmp_path):
    asyncio.run(_test_a_step_that_keeps_failing_is_skipped_and_marks_the_demo_partial(tmp_path))


async def _test_a_step_that_keeps_failing_is_skipped_and_marks_the_demo_partial(tmp_path):
    page = StubPage([Answer(preview=True)], fail={"click preview": 9})
    run, events, _ = await finish(tmp_path, page, follow_ups=())
    step = checklist(tmp_path)["answer 1: preview"]
    assert step["state"] == "skipped" and step["attempts"] == 3 and step["reason"].startswith("did not work")
    assert run.partial and "Did not work: answer 1: preview" in run.summary
    assert len(run.captures) == 1  # the answer itself was captured


def test_the_first_answer_must_be_read_or_the_article_fails(tmp_path):
    asyncio.run(_test_the_first_answer_must_be_read_or_the_article_fails(tmp_path))


async def _test_the_first_answer_must_be_read_or_the_article_fails(tmp_path):
    page = StubPage([Answer()], fail={"visit": 9})
    with pytest.raises(DemoError, match="answer 1: read"):
        await finish(tmp_path, page, follow_ups=())
    assert page.visits == 3


def test_a_chat_that_will_not_open_once_is_simply_visited_again(tmp_path):
    asyncio.run(_test_a_chat_that_will_not_open_once_is_simply_visited_again(tmp_path))


async def _test_a_chat_that_will_not_open_once_is_simply_visited_again(tmp_path):
    page = StubPage([Answer()], fail={"visit": 1})
    run, _, _ = await finish(tmp_path, page, follow_ups=())
    assert len(run.captures) == 1 and not run.partial and page.visits == 2


def test_every_planned_follow_up_is_asked_up_to_the_limit(tmp_path):
    asyncio.run(_test_every_planned_follow_up_is_asked_up_to_the_limit(tmp_path))


async def _test_every_planned_follow_up_is_asked_up_to_the_limit(tmp_path):
    page = StubPage([Answer(), Answer(), Answer(), Answer()])
    run, _, watcher = await finish(tmp_path, page, follow_ups=("one", "two", "three", "four"), outcomes=["finished"] * 4, follow_ups_max=3)
    assert len(watcher.records) == 3 and len(run.page_texts) == 4
    steps = checklist(tmp_path)
    assert {k for k in steps if k.startswith("follow-up")} == {"follow-up 1: send", "follow-up 2: send", "follow-up 3: send"}


def test_a_stalled_follow_up_is_noted_and_the_main_answer_still_counts(tmp_path):
    asyncio.run(_test_a_stalled_follow_up_is_noted_and_the_main_answer_still_counts(tmp_path))


async def _test_a_stalled_follow_up_is_noted_and_the_main_answer_still_counts(tmp_path):
    page = StubPage([Answer(sources=True)])
    run, _, _ = await finish(tmp_path, page, outcomes=["stalled"])
    assert run.outcome == "completed" and run.partial
    assert "follow-up 1 not answered" in run.summary
    assert "answer 2: read" not in checklist(tmp_path)


def test_the_daily_limit_stops_further_follow_ups_and_retires_the_account(tmp_path):
    asyncio.run(_test_the_daily_limit_stops_further_follow_ups_and_retires_the_account(tmp_path))


async def _test_the_daily_limit_stops_further_follow_ups_and_retires_the_account(tmp_path):
    page = StubPage([Answer()])
    retired = []
    watcher = StubWatcher(page, ["limited", "finished"])
    run = await finish_by_code(
        page=page, watcher=watcher, result=SimpleNamespace(record=record()), demo_plan={"follow_ups": ["a", "b"]},
        shots_dir=tmp_path / "screens", stem="article-01", transcript=tmp_path / "t.jsonl",
        emit=lambda msg, **kw: None, on_limited=retired.append, limits=FinishLimits(retry_wait_s=0),
    )
    assert retired == ["daily limit of 30 messages"] and watcher.outcomes == ["finished"]
    assert run.partial and "daily message limit" in run.summary


def test_the_button_patterns_never_match_the_forbidden_actions():
    for text in ("Download", "Add to Matter", "Open in Drafting", "Open in Gmail", "Upgrade to Premium", "Preview all"):
        assert not PREVIEW_BUTTON.match(text) and not SOURCES_BUTTON.match(text)
    assert PREVIEW_BUTTON.match(" Preview ") and SOURCES_BUTTON.match("Sources (18)")


def test_the_watchers_irys_working_picture_comes_first(tmp_path):
    asyncio.run(_test_the_watchers_irys_working_picture_comes_first(tmp_path))


async def _test_the_watchers_irys_working_picture_comes_first(tmp_path):
    shot = tmp_path / "screens" / "article-01-demo-progress-main.png"
    shot.parent.mkdir(parents=True)
    shot.write_bytes(b"png")
    rec = record()
    rec.progress_shot, rec.progress_shot_at = str(shot), "2026-10-21T00:00:00+00:00"
    page = StubPage([Answer()])
    run = await finish_by_code(
        page=page, watcher=StubWatcher(page, []), result=SimpleNamespace(record=rec), demo_plan={"follow_ups": []},
        shots_dir=tmp_path / "screens", stem="article-01", transcript=tmp_path / "t.jsonl",
        emit=lambda msg, **kw: None, limits=FinishLimits(retry_wait_s=0),
    )
    assert [c["id"] for c in run.captures] == ["c1", "c2"]
    assert run.captures[0]["description"].startswith("Irys working on the instruction") and run.captures[0]["path"] == str(shot)
    assert run.captures[1]["path"].endswith("article-01-demo-02.png")  # the finish numbers on from the picture it inherited
    assert "irys's answer in the chat after it finished" in run.captures[1]["description"].lower()


def test_the_irys_working_picture_is_left_out_when_switched_off_or_missing(tmp_path):
    asyncio.run(_test_the_irys_working_picture_is_left_out_when_switched_off_or_missing(tmp_path))


async def _test_the_irys_working_picture_is_left_out_when_switched_off_or_missing(tmp_path):
    rec = record()
    rec.progress_shot = str(tmp_path / "never-written.png")
    page = StubPage([Answer()])
    run = await finish_by_code(
        page=page, watcher=StubWatcher(page, []), result=SimpleNamespace(record=rec), demo_plan={"follow_ups": []},
        shots_dir=tmp_path / "screens", stem="article-01", transcript=tmp_path / "t.jsonl",
        emit=lambda msg, **kw: None, limits=FinishLimits(retry_wait_s=0),
    )
    assert [c["id"] for c in run.captures] == ["c1"] and "after it finished" in run.captures[0]["description"]
