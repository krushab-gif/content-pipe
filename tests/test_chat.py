"""The chat watcher (lab restructure): the code sends an Irys chat and watches it, no model involved.

Shared page (2026-10-21): one stub page per account holds every chat the test starts; the watcher visits a chat by
its URL to read it. A fake clock advances by the watcher's own sleeps (and by the stub's switch time), so a
"three minute" stall takes microseconds."""

from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from app.pipeline.browser import ActionError, Capture
from app.pipeline.chat import AccountLimited, ChatConfig, ChatFailed, ChatWatcher, inspect

FINISHED = "Reasoning complete\nWorked through 2 tasks.\n1:05\n" + "The clause is missing. " * 6
PARTIAL = "The agreement does not contain a limitation of liability clause, so the exposure is uncapped here."
ERROR = "Sorry, I encountered an error while processing your request."
CFG = ChatConfig(stall_s=180, spare_grace_s=180, answer_max_s=600, follow_up_max_s=300, poll_s=5)


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t

    async def sleep(self, s):
        self.t += s


@dataclass
class Chat:
    url: str
    answers: dict[float, str]
    messages: list[str] = field(default_factory=list)
    sent_at: float | None = None


class StubPage:
    """The one page of an account. `scripts` holds one answer script per chat the watcher starts (main first, then
    the spare); a script maps elapsed seconds since that chat's send to the assistant text shown from then on
    ("" = the text is gone). `after_reload` replaces the reloaded chat's script once the watcher refreshes the page.
    `switch_s` is how long visiting a different chat takes; `visit_fails` makes that many visits raise."""

    def __init__(self, clock: Clock, scripts=(), *, limited=False, send_fails=False, after_reload=None, switch_s=0.0, visit_fails=0):
        self.clock, self.scripts, self.limited, self.send_fails = clock, list(scripts), limited, send_fails
        self.after_reload, self.switch_s, self.visit_fails = after_reload, switch_s, visit_fails
        self.chats: list[Chat] = []
        self.current: Chat | None = None
        self.reloads = 0
        self.screenshots: list[str] = []
        self.visits: list[str] = []

    # what the tests poke at
    @property
    def answers(self) -> dict[float, str]:
        assert self.current
        return self.current.answers

    @answers.setter
    def answers(self, value: dict[float, str]) -> None:
        assert self.current
        self.current.answers = value

    def _chat(self, url: str) -> Chat:
        return next(c for c in self.chats if c.url == url)

    @contextlib.asynccontextmanager
    async def visit(self, url: str):
        if self.visit_fails > 0:
            self.visit_fails -= 1
            raise ActionError("The chat did not show its messages within 30 s.")
        if self.current is None or self.current.url != url:
            self.clock.t += self.switch_s
            self.current = self._chat(url)
        self.visits.append(url)
        yield

    async def start_chat(self, files, prompt, mode):
        if self.send_fails:
            raise ActionError("the send button never became enabled")
        chat = Chat(url=f"https://core.example.test/chat/stub-{len(self.chats) + 1}", answers=self.scripts.pop(0) if self.scripts else {})
        chat.messages.append(prompt)
        chat.sent_at = self.clock()
        self.chats.append(chat)
        self.current = chat
        return chat.url

    async def send_message(self, text):
        assert self.current
        self.current.messages.append(text)
        self.current.sent_at = self.clock()

    async def conversation(self):
        chat = self.current
        if chat is None:
            return []
        conv = [{"role": "user", "text": m} for m in chat.messages]
        elapsed = self.clock() - chat.sent_at  # type: ignore[operator]
        text = ""
        for at in sorted(chat.answers):
            if elapsed >= at:
                text = chat.answers[at]
        # one assistant message per prompt sent; only the latest carries the scripted text
        for i, _ in enumerate(chat.messages):
            conv.insert(2 * i + 1, {"role": "assistant", "text": text if i == len(chat.messages) - 1 else FINISHED})
        return conv

    async def body_has(self, pattern):
        return bool(self.limited)

    async def failure_screenshot(self, path):
        self.screenshots.append(path.name)
        return True

    async def capture(self, path, description):
        self.screenshots.append(path.name)
        return Capture(path=path, description=description, url=self.current.url if self.current else "", taken_at="2026-10-21T00:00:00+00:00")

    async def reload(self):
        self.reloads += 1
        if self.after_reload is not None and self.current is not None:
            self.current.answers = self.after_reload


def make(clock, page=None, **cfg):
    rows: dict[str, dict] = {}
    log: list[str] = []
    watcher = ChatWatcher(article=1, account=2, emit=lambda msg, **kw: log.append(msg), record=lambda r: rows.__setitem__(r.key, r.row()),
                          config=CFG if not cfg else ChatConfig(**{**CFG.__dict__, **cfg}), chats_open=lambda: 3, clock=clock, sleep=clock.sleep)
    return watcher, rows, log


def run(coro):
    return asyncio.run(coro)


def sent(page: StubPage, n: int) -> float:
    return page.chats[n].sent_at  # type: ignore[return-value]


def test_inspect_states():
    conv = [{"role": "user", "text": "q"}, {"role": "assistant", "text": FINISHED}]
    assert inspect(conv, 1)[0] == "finished"
    assert inspect([{"role": "user", "text": "q"}], 1) == ("none", "")
    assert inspect([{"role": "user", "text": "q"}, {"role": "assistant", "text": PARTIAL}], 1)[0] == "answering"
    assert inspect([{"role": "user", "text": "q"}, {"role": "assistant", "text": "Thinking"}], 1)[0] == "none"
    assert inspect([{"role": "user", "text": "q"}, {"role": "assistant", "text": ERROR}], 1)[0] == "error"


def test_main_chat_finishes_and_timings_are_recorded():
    clock = Clock()
    page = StubPage(clock, [{20: PARTIAL, 65: FINISHED}])
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review this", mode="Standard"))
    assert result.tab is page and len(page.chats) == 1
    rec = result.record
    assert rec.role == "main" and rec.outcome == "finished" and rec.url == page.chats[0].url
    assert rec.irys_tasks == 2 and rec.irys_elapsed == "1:05"
    assert 60 <= rec.seconds_to_finish <= 70 and 20 <= rec.seconds_to_first_text <= 25
    assert 60 <= rec.watched_s <= 70 and rec.reads >= 12  # one page, so watched time is wall time
    assert rec.chats_open_on_account_at_send == 2 and rec.mode == "Standard"  # the other two articles on this account
    assert rows["a01-main"]["outcome"] == "finished" and "_sent_mono" not in rows["a01-main"]
    assert any("finished: Irys shows 1:05 for 2 task(s)" in m for m in log)


def test_spare_opens_at_stall_on_the_same_page_and_wins():
    clock = Clock()
    page = StubPage(clock, [{}, {30: PARTIAL, 90: FINISHED}])  # the main never answers
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Quick"))
    assert result.tab is page and result.record.role == "spare" and result.record.url == page.chats[1].url
    assert rows["a01-main"]["outcome"] == "abandoned"
    assert any("no answer in the main chat 180 s after the send, seen on the chat just now (180 s watched); opening a spare chat" in m for m in log)
    assert sent(page, 1) - sent(page, 0) == pytest.approx(180, abs=5)
    assert page.chats[0].url in page.visits[-3:]  # the main chat kept being read after the spare went out


def test_late_main_answer_still_wins_after_spare_opened():
    clock = Clock()
    page = StubPage(clock, [{200: PARTIAL, 240: FINISHED}, {}])  # answers only after the spare went out
    watcher, rows, _ = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "main"
    assert rows["a01-spare"]["outcome"] == "abandoned"


def test_gives_up_three_minutes_after_the_spare_when_neither_started():
    clock = Clock()
    page = StubPage(clock, [{}, {}])
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="did not start answering in either chat"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert clock.t - 1000 == pytest.approx(360, abs=10)
    assert rows["a01-main"]["outcome"] == "failed" and rows["a01-spare"]["outcome"] == "failed"


def test_error_text_opens_the_spare_at_once():
    clock = Clock()
    page = StubPage(clock, [{5: ERROR}, {10: FINISHED}])
    watcher, rows, _ = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "spare"
    assert rows["a01-main"]["outcome"] == "error" and "encountered an error" in rows["a01-main"]["error_text"]
    assert sent(page, 1) - sent(page, 0) < 30


def test_answer_that_never_finishes_fails_at_ten_minutes():
    clock = Clock()
    page = StubPage(clock, [{20: PARTIAL}])  # starts, never finishes
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="No chat produced a finished answer"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert rows["a01-main"]["outcome"] == "failed"
    assert clock.t - 1000 == pytest.approx(600, abs=10)


def test_vanished_answer_that_comes_back_after_one_refresh_needs_no_spare():
    clock = Clock()
    page = StubPage(clock, [{15: PARTIAL, 40: ""}, {5: FINISHED}], after_reload={15: PARTIAL, 90: FINISHED})  # the refresh restores it
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "main" and page.reloads == 1 and len(page.chats) == 1
    assert "a01-spare" not in rows and rows["a01-main"]["outcome"] == "finished" and rows["a01-main"]["reloads"] == 1
    assert any("disappeared from the page after 4" in m and "refreshing the page once" in m for m in log)
    assert any("is back after the refresh" in m for m in log)


def test_vanished_answer_still_gone_after_refresh_opens_the_spare_at_once():
    clock = Clock()
    page = StubPage(clock, [{15: PARTIAL, 40: ""}, {30: PARTIAL, 60: FINISHED}])  # the text disappears for good (run 7118)
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "spare" and page.reloads == 1
    assert sent(page, 1) - sent(page, 0) == pytest.approx(40, abs=10)  # at the vanish, not at the 180 s stall mark
    row = rows["a01-main"]
    assert row["outcome"] == "abandoned" and row["answer_gone_at"] and row["answer_first_seen_at"]
    assert "page refreshed once, still gone; spare opened; the spare chat answered first" in row["note"]
    assert any("opening a spare chat at once because the main chat's answer disappeared" in m for m in log)


def test_vanished_answer_then_silent_spare_gives_up_after_the_spare_grace():
    clock = Clock()
    page = StubPage(clock, [{15: PARTIAL, 40: ""}, {}])
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="did not finish an answer in either chat"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert clock.t - 1000 == pytest.approx(40 + 180, abs=10)  # the normal stall check still runs after the spare
    assert rows["a01-main"]["outcome"] == "failed" and rows["a01-spare"]["outcome"] == "failed"


def test_second_vanish_is_not_refreshed_again_and_the_answering_spare_keeps_the_ten_minute_cap():
    clock = Clock()
    page = StubPage(clock, [{15: PARTIAL, 40: ""}, {20: PARTIAL}], after_reload={15: PARTIAL, 100: ""})  # back, gone again at 100 s
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="did not finish an answer in either chat"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert page.reloads == 1
    assert sent(page, 1) - sent(page, 0) == pytest.approx(100, abs=10)
    assert clock.t - sent(page, 1) == pytest.approx(600, abs=10)  # the spare got the full ten minutes
    assert rows["a01-spare"]["outcome"] == "failed" and "still not finished after 600 s" in rows["a01-spare"]["note"]


def test_daily_limit_raises_account_limited():
    clock = Clock()
    page = StubPage(clock, [{}], limited=True)
    watcher, rows, _ = make(clock)
    with pytest.raises(AccountLimited, match="Account 2"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert rows["a01-main"]["outcome"] == "limited"


def test_send_failure_in_both_chats_fails_cleanly():
    clock = Clock()
    page = StubPage(clock, [{}, {}], send_fails=True)
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="could not be sent"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert rows["a01-main"]["outcome"] == "error" and rows["a01-spare"]["outcome"] == "error"


def test_follow_up_finishes_or_is_skipped_without_raising():
    clock = Clock()
    page = StubPage(clock, [{10: FINISHED}])
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    page.answers = {15: FINISHED}
    rec = run(watcher.follow_up(tab=page, url=result.record.url, text="Which clause?"))
    assert rec.role == "followup" and rec.outcome == "finished" and rec.irys_elapsed == "1:05" and rec.url == result.record.url
    page.answers = {}
    rec2 = run(watcher.follow_up(tab=page, url=result.record.url, text="And this?"))
    assert rec2.role == "followup2" and rec2.outcome == "stalled" and "skipped" in rec2.note
    assert rows["a01-followup2"]["outcome"] == "stalled"
    assert len(watcher.records) == 3


# ---------- shared page: the 3-minute clock is wall time, enforced only by a read made on the chat ----------

def test_stall_is_decided_by_the_first_read_at_or_after_three_minutes():
    clock = Clock()
    page = StubPage(clock, [{}, {10: FINISHED}])  # the main never answers
    watcher, rows, log = make(clock)
    real_sleep, held = clock.sleep, {"done": False}

    async def sleep(s):  # the first wait is 100 s: another article's finish held the page that long
        if not held["done"]:
            held["done"] = True
            return await real_sleep(100)
        await real_sleep(s)

    watcher.sleep = sleep
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "spare"
    # reads at 0, 100, 105, ... : the read at 180 s is the first one at or past the mark and it shows nothing
    assert sent(page, 1) - sent(page, 0) == pytest.approx(180, abs=6)
    assert any("no answer in the main chat 180 s after the send, seen on the chat just now" in m for m in log)
    assert rows["a01-main"]["watched_s"] <= 125  # diagnostic only: the 100 s away from the chat counted at most 25 s (plus the spare's one confirming read)


def test_a_chat_reached_late_is_judged_at_that_visit_not_earlier():
    clock = Clock()
    page = StubPage(clock, [{}, {10: FINISHED}])
    watcher, rows, log = make(clock)
    watcher.sleep = lambda s: clock.sleep(100)  # the page comes back to this chat only every 100 s
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "spare"
    # reads at 0, 100, 200 s: 100 s is before the 3-minute mark, so the decision falls on the 200 s visit
    assert sent(page, 1) - sent(page, 0) == pytest.approx(200, abs=6)
    assert any("no answer in the main chat 200 s after the send, seen on the chat just now" in m for m in log)


def test_slow_switches_delay_a_stall_by_at_most_one_loop():
    clock = Clock()
    page = StubPage(clock, [{}, {}], switch_s=16)  # every switch between the two chats takes 16 s (probe 2026-10-21)
    watcher, rows, _ = make(clock)
    with pytest.raises(ChatFailed, match="did not start answering in either chat"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    # one chat alone: 180 s wall. Two chats on the page: each loop is 5 s + two 16 s switches = 37 s, so the give-up
    # read of the spare lands between 180 and 217 s after its send, never later
    assert sent(page, 1) - sent(page, 0) == pytest.approx(180, abs=10)
    assert 180 <= clock.t - sent(page, 1) <= 180 + 37 + 1


def test_give_up_waits_for_a_read_of_the_spare_not_the_clock():
    clock = Clock()
    page = StubPage(clock, [{}, {}])
    watcher, rows, _ = make(clock)
    real_sleep, state = clock.sleep, {"n": 0}

    async def sleep(s):  # right after the spare is sent the page is held elsewhere for 400 s
        state["n"] += 1
        await real_sleep(400 if state["n"] == 37 else s)  # 36 polls of 5 s bring the main to its 180 s stall

    watcher.sleep = sleep
    with pytest.raises(ChatFailed, match="did not start answering in either chat"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    # the clock passed 180 s while the page was away; the fail happens at the first read of the spare after that
    assert clock.t - sent(page, 1) == pytest.approx(400, abs=6)
    assert rows["a01-spare"]["reads"] == 1  # the one read that decided; nothing was decided while the page was away


def test_chat_page_that_will_not_open_is_given_up_after_five_reads():
    clock = Clock()
    page = StubPage(clock, [{}, {}], visit_fails=99)
    watcher, rows, log = make(clock)
    with pytest.raises(ChatFailed, match="would not open"):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert rows["a01-main"]["outcome"] == "error" and rows["a01-main"]["page_failures"] == 5
    assert rows["a01-main"]["watched_s"] == 0 and rows["a01-main"]["reads"] == 0
    assert any("trying again at the next read" in m for m in log) and any("giving up on it" in m for m in log)


def test_temporary_evidence_records_chat_url_and_screenshot_on_vanish_and_stall(tmp_path):
    # TEMPORARY DIAGNOSTIC coverage; delete with ChatWatcher._evidence
    clock = Clock()
    rows: dict[str, dict] = {}
    # vanish: text shows at 10 s, is gone at 30 s, comes back after the refresh
    page = StubPage(clock, [{10: "x" * 100, 30: ""}], after_reload={0: FINISHED})
    w = ChatWatcher(article=1, account=1, emit=lambda *a, **k: None, record=lambda r: rows.__setitem__(r.key, r.row()),
                    config=ChatConfig(poll_s=5), clock=clock, sleep=clock.sleep,
                    evidence_path=lambda tag: tmp_path / f"article-01-irys-{tag}.png")
    run(w.run(tab=page, files=[], prompt="q", mode="Quick"))
    assert len(page.chats) == 1
    ev = rows["a01-main"]["evidence"]
    assert [e["what"] for e in ev] == ["vanish"]
    assert ev[0]["chat_url"] == rows["a01-main"]["url"] and ev[0]["screenshot"] == "article-01-irys-a01-main-vanish-1.png"
    assert page.screenshots == ["article-01-irys-a01-main-vanish-1.png"]

    # stall: main never answers, spare finishes; pictures at 3 and 5 watched minutes, both taken on the main chat
    clock = Clock()
    rows = {}
    page = StubPage(clock, [{}, {150: FINISHED}])  # the spare answers 150 s after its own send, inside the spare grace
    w = ChatWatcher(article=2, account=1, emit=lambda *a, **k: None, record=lambda r: rows.__setitem__(r.key, r.row()),
                    config=ChatConfig(poll_s=5), clock=clock, sleep=clock.sleep,
                    evidence_path=lambda tag: tmp_path / f"article-02-irys-{tag}.png")
    run(w.run(tab=page, files=[], prompt="q", mode="Quick"))
    ev = rows["a02-main"]["evidence"]
    assert [e["what"] for e in ev] == ["stall", "stall"]
    assert 180 <= ev[0]["seconds_since_sent"] < 190 and 300 <= ev[1]["seconds_since_sent"] < 310
    assert ev[0]["seconds_watched"] >= 170  # one page in this test, so watched is about wall time
    assert page.screenshots == ["article-02-irys-a02-main-stall-1.png", "article-02-irys-a02-main-stall-2.png"]


def test_one_irys_working_picture_is_taken_at_the_first_read_with_text_and_no_scrolling():
    clock = Clock()
    page = StubPage(clock, [{20: PARTIAL, 65: FINISHED}])
    watcher, rows, log = make(clock)
    watcher.progress_path = lambda role: Path(f"/x/article-01-demo-progress-{role}.png")
    result = run(watcher.run(tab=page, files=[], prompt="Review this", mode="Standard"))
    rec = result.record
    assert rec.progress_shot.endswith("article-01-demo-progress-main.png") and rec.progress_shot_at
    assert page.screenshots.count("article-01-demo-progress-main.png") == 1  # once, not on every read while answering
    assert rows["a01-main"]["progress_shot"] == rec.progress_shot
    assert any("captured Irys working on the main chat" in m for m in log)


def test_no_irys_working_picture_when_the_first_read_already_shows_the_finished_answer():
    clock = Clock()
    page = StubPage(clock, [{3: FINISHED}])
    watcher, rows, log = make(clock)
    watcher.progress_path = lambda role: Path(f"/x/progress-{role}.png")
    result = run(watcher.run(tab=page, files=[], prompt="Review this", mode="Standard"))
    assert result.record.progress_shot == "" and page.screenshots == []


def test_a_completion_line_without_the_time_still_counts_as_finished():
    """Run c2d7 (2026-10-21): follow-up answers ended with the task count and a Word document card, no m:ss."""
    from app.pipeline.chat import inspect as answer_state
    text = "Reasoning complete\nWorked through 3 tasks.\nSome Agreement - Redline.docx\nWord document · 37.6 KB\nPreview\nDownload"
    state, _ = answer_state([{"role": "user", "text": "q"}, {"role": "assistant", "text": text}], 1)
    assert state == "finished"
    text_with_time = "Reasoning complete\nWorked through 2 tasks.\n1:05\nDone."
    state, _ = answer_state([{"role": "user", "text": "q"}, {"role": "assistant", "text": text_with_time}], 1)
    assert state == "finished"


# ---------- the finish gate (2026-10-30): a completion line alone is not an answer ----------

MARKER = "Reasoning complete\nWorked through 2 tasks.\n1:05\n"
HALF = MARKER + "The clause is missing. " * 3
REFUSAL = MARKER + "I could not access the three uploaded documents, so I cannot review them. " + "Please upload them again. " * 4
CARD = "Reasoning complete\nWorked through 3 tasks.\nSome Agreement - Redline.docx\nWord document · 37.6 KB\nPreview\nDownload"


def test_finish_waits_for_the_answer_text_to_settle_after_the_completion_line():
    """Irys shows "Reasoning complete" before the body streams in; the chat is finished only once the text holds still."""
    clock = Clock()
    page = StubPage(clock, [{20: MARKER, 40: HALF, 50: FINISHED}])
    watcher, rows, log = make(clock)
    rec = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard")).record
    assert rec.outcome == "finished" and rec.role == "main"
    assert 50 <= rec.seconds_to_finish <= 60  # the first read with the full text plus one confirming read
    assert rec.answer_chars == len(FINISHED.strip()) and rec.settle_reads >= 3
    assert any("confirming the answer text has settled" in m for m in log)
    assert rows["a01-main"]["settle_reads"] == rec.settle_reads


def test_completion_line_with_no_answer_text_is_an_error_after_the_grace_and_the_spare_wins():
    """Lab2 run 32a7: three articles were written and published on a 42-character "answer" (the marker alone)."""
    clock = Clock()
    page = StubPage(clock, [{20: MARKER}, {10: FINISHED}])
    watcher, rows, log = make(clock)
    result = run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert result.record.role == "spare" and result.record.outcome == "finished"
    main = rows["a01-main"]
    assert main["outcome"] == "error" and "no answer text and no document" in main["error_text"]
    assert 80 <= sent(page, 1) - sent(page, 0) <= 95  # marker at 20 s + 60 s grace + the confirming read, then the spare
    assert any("chat shows an error: Irys showed its completion line but no answer text" in m for m in log)


def test_irys_saying_it_could_not_read_the_uploads_is_an_error_and_both_chats_failing_raises():
    """Run ada7 a04: a long, well-formed answer that only explained Irys could not open the files."""
    clock = Clock()
    page = StubPage(clock, [{20: REFUSAL}, {20: REFUSAL}])
    watcher, rows, log = make(clock)
    with pytest.raises(ChatFailed):
        run(watcher.run(tab=page, files=[], prompt="Review", mode="Standard"))
    assert "could not read the uploads" in rows["a01-main"]["error_text"]
    assert "could not read the uploads" in rows["a01-spare"]["error_text"]
    assert len(page.chats) == 2  # one spare, no third attempt


def test_a_document_card_alone_is_a_finished_answer():
    clock = Clock()
    page = StubPage(clock, [{10: CARD}])
    watcher, rows, log = make(clock)
    rec = run(watcher.run(tab=page, files=[], prompt="Draft it", mode="Standard")).record
    assert rec.outcome == "finished" and rec.role == "main" and rec.irys_tasks == 3 and rec.irys_elapsed is None
    assert len(page.chats) == 1


def test_finish_verdict_wording():
    from app.pipeline.chat import answer_body, finish_verdict
    assert finish_verdict(answer_body(FINISHED)) is None
    assert finish_verdict(answer_body(CARD)) is None
    assert "no answer text" in finish_verdict(answer_body(MARKER))
    assert "only 5 characters" in finish_verdict(answer_body(MARKER + "Done.\n\n"))
    assert "could not read the uploads" in finish_verdict(answer_body(REFUSAL))
    assert finish_verdict("I was unable to open either of the attached files, so here is a general view. " * 3).startswith("Irys said")
    assert finish_verdict("The uploaded document could not be clearer on this point. " * 3) is None
