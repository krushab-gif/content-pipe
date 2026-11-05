"""One Irys chat, sent by code and watched by code (lab restructure, 2026-10-21).

Before this, one model agent per article drove the browser from the first click to the last, and waited on Irys
by polling with its own tool calls. Now the code does the mechanical part: attach the prepared files, pick the
mode, send the instruction, then read the conversation every few seconds and keep a written record of what it
saw. The finish (captures, Sources panel, preview, follow-up) is code as well; the model only writes the report.

Shared page (second step, 2026-10-21): every chat of ONE Irys account lives on that account's single browser page.
A chat is visited only to be read (browser.visit holds the page on the chat's URL for the seconds a read takes),
so the page cycles over the chats of every article on the account and no chat gets a page of its own.

Stall rule (decided with the operator, 2026-10-21): the clock is wall time since the send, but it is only ENFORCED
by a read, and a read only happens with the page on that chat. So: the first read that lands STALL seconds or more
after the send and still shows no answer text declares the chat stalled and a SPARE chat is sent at once (Irys's own
retry button never helped and costs a daily message). A read at 3:05 and a read at 5:00 both decide the same way;
nothing is ever decided while the page is elsewhere, and the page reaching a chat late never makes it fail earlier,
only later. The same applies to giving up: the article fails only when a read of the spare, SPARE_GRACE seconds or
more after the spare was sent, shows that neither chat has started. An answer that has started may take up to
ANSWER_MAX seconds of wall-clock time. The first chat to finish wins. `watched_s` (time the page actually spent
reading this chat) is kept in the chat row as a diagnostic only.

"Started" means answer text is present (at least MIN_ANSWER_CHARS characters): the assistant bubble Irys shows
while it thinks is transient and was mistaken for progress in earlier load tests.

Every chat is a row in the run's chat table (run.json -> progress.chats), so timings and stall rates can be read
after the run without digging through logs. Credentials never appear here: the browser scrubs the password out
of everything it returns.
"""

from __future__ import annotations

import asyncio
import re
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from .browser import ActionError, BrowserSession, IRYS_DONE

MIN_ANSWER_CHARS = 80
POLL_S = 5.0
WATCH_CREDIT_S = 20.0  # on top of POLL_S: the most one read may count as watched time (diagnostic `watched_s` only)
PAGE_FAILURES_MAX = 5  # reads in a row where the chat page would not open before the chat is given up
ERROR_RE = re.compile(r"Sorry, I encountered an error|Something went wrong", re.I)
# Free plan: 3 messages a day per account. The overlay names the limit and offers an upgrade; never click it.
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LIMIT_RE = re.compile(r"daily limit of \d+ messages|upgrade to premium", re.I)
# Finish gate (Krushabh, 30 Oct 2026). Irys shows "Reasoning complete / Worked through N tasks" BEFORE the answer body
# streams in: across the lab's runs 113 of 693 finished main chats were recorded with the marker alone (42 chars), and
# three of lab2 run 32a7's ten articles were written and published with no Irys answer at all. So a chat is finished
# only when a read shows the marker AND the body is the same length as at the previous read (one confirming read,
# poll_s later). A marker whose body is still near-empty gets `settle_grace_s` to fill; after that, or when the body
# says Irys could not read the uploads, the chat is an error: the main chat gets its one spare as usual, and a spare
# that ends the same way fails the article (no article is written or published without an Irys answer).
THIN_ANSWER_CHARS = 100  # body characters (after the completion line) below which an answer counts as empty
DOCUMENT_CARD_RE = re.compile(r"\.(docx|xlsx|pptx|pdf)\b|Word document|Excel (workbook|spreadsheet)", re.I)  # a card is an answer
UNREAD_UPLOADS_RE = re.compile(
    r"\b(cannot|can't|could not|couldn't|unable to|not able to|was not able to|am not able to)\s+"
    r"(access|read|open|view|retrieve|see|locate|find)\s+"
    r"(?:the\s+|your\s+|of\s+|any\s+|all\s+|either\s+|these\s+|those\s+|\d+\s+|two\s+|three\s+|four\s+)*"
    r"(?:uploaded\s+|attached\s+|provided\s+|supplied\s+)?(files?|documents?|attachments?|uploads?)\b", re.I)
UNREAD_UPLOADS_WINDOW = 600  # a refusal is an opener: only this many body characters are checked


def answer_body(text: str) -> str:
    """The answer text after the completion line (and its optional m:ss), stripped."""
    done = IRYS_DONE.search(text)
    return (text[done.end():] if done else text).strip()


def finish_verdict(body: str) -> str | None:
    """Why a finished answer is unusable, or None when it is fine."""
    if len(body) < THIN_ANSWER_CHARS and not DOCUMENT_CARD_RE.search(body):
        return f"Irys showed its completion line but {'no' if not body else f'only {len(body)} characters of'} answer text and no document"
    hit = UNREAD_UPLOADS_RE.search(body[:UNREAD_UPLOADS_WINDOW])
    if hit:
        return f"Irys said it could not read the uploads ({hit.group(0)!r})"
    return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _mmss(seconds: float) -> str:
    seconds = int(max(0, seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


class AccountLimited(Exception):
    """The account hit Irys's daily message limit. The caller moves the article to another account."""


class ChatFailed(Exception):
    """Irys never produced a finished answer within the rules above. Message is for the operator."""


@dataclass(frozen=True)
class ChatConfig:
    stall_s: float = 180.0
    spare_grace_s: float = 180.0
    answer_max_s: float = 600.0
    follow_up_max_s: float = 300.0
    settle_grace_s: float = 60.0  # how long a completion line may stand with an empty body before the chat is an error
    poll_s: float = POLL_S
    watch_credit_s: float = WATCH_CREDIT_S

    @classmethod
    def from_settings(cls, settings: Any) -> "ChatConfig":
        return cls(
            stall_s=getattr(settings, "chat_stall_s", 180.0),
            spare_grace_s=getattr(settings, "chat_spare_grace_s", 180.0),
            answer_max_s=getattr(settings, "chat_answer_max_s", 600.0),
            follow_up_max_s=getattr(settings, "chat_follow_up_max_s", 300.0),
            settle_grace_s=getattr(settings, "chat_settle_grace_s", 60.0),
        )

    @property
    def read_credit_s(self) -> float:
        return self.poll_s + self.watch_credit_s


@dataclass
class ChatRecord:
    key: str            # "a03-main", "a03-spare", "a03-followup"
    article: int
    account: int
    role: str           # main | spare | followup
    url: str = ""
    mode: str = ""
    sent_at: str | None = None
    answer_first_seen_at: str | None = None
    finished_at: str | None = None
    seconds_to_first_text: float | None = None
    seconds_to_finish: float | None = None
    irys_elapsed: str | None = None   # the m:ss Irys displayed
    irys_tasks: int | None = None
    chats_open_on_account_at_send: int = 0
    # sending | waiting | answering | finished | stalled | error | abandoned | limited | failed
    outcome: str = "sending"
    error_text: str | None = None
    answer_chars: int = 0
    answer_preview: str = ""          # first 200 characters of what Irys shows in the answer (emails scrubbed)
    last_change_at: str | None = None  # when the answer text last changed; a frozen answer is how a stall looks
    text_changes: int = 0
    reloads: int = 0                   # page refreshes after the answer text disappeared (at most one per chat)
    answer_gone_at: str | None = None  # when the answer text was still missing after that refresh
    # shared page: how much of the time since the send this chat was actually being watched (see module docstring)
    watched_s: float = 0.0
    reads: int = 0
    last_read_at: str | None = None
    page_failures: int = 0             # reads in a row where the chat page would not open
    progress_shot: str = ""            # screenshot of Irys still working on the answer (one per chat, no scrolling; demo.FinishLimits)
    progress_shot_at: str | None = None
    # TEMPORARY DIAGNOSTIC (2026-10-21, for Krushabh's Irys bug report, remove when the Irys side is repaired):
    # chat URL + screenshot taken the moment an answer vanished or a chat was declared stalled. See ChatWatcher._evidence.
    evidence: list[dict[str, Any]] = field(default_factory=list)
    note: str = ""
    settle_reads: int = 0              # reads that showed the completion line before the answer text had settled
    _sent_mono: float | None = field(default=None, repr=False)
    _marker_mono: float | None = field(default=None, repr=False)   # first read that showed the completion line
    _settle_chars: int | None = field(default=None, repr=False)    # answer length at the previous read with the line
    _last_read_mono: float | None = field(default=None, repr=False)
    _first_empty_mono: float | None = field(default=None, repr=False)  # first read that showed no answer text

    def row(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if not k.startswith("_")}

    def since_sent(self, now: float) -> float:
        return now - self._sent_mono if self._sent_mono is not None else 0.0

    def empty_span(self, now: float) -> float:
        """Seconds between the first read that showed nothing and now (0 when no such read yet)."""
        return now - self._first_empty_mono if self._first_empty_mono is not None else 0.0


@dataclass
class ChatResult:
    tab: BrowserSession          # the account's page; the finish steps visit record.url on it
    record: ChatRecord
    answer_index: int            # which assistant message is the finished answer (1-based)
    records: list[ChatRecord]


Record = Callable[[ChatRecord], None]


def inspect(messages: list[dict[str, str]], answer_index: int) -> tuple[str, str]:
    """State of the answer_index-th assistant message: none | answering | finished | error, plus its text."""
    assistants = [m for m in messages if m.get("role") == "assistant"]
    if len(assistants) < answer_index:
        return "none", ""
    text = assistants[answer_index - 1].get("text", "") or ""
    if IRYS_DONE.search(text):
        return "finished", text
    if ERROR_RE.search(text):
        return "error", text
    if len(text.strip()) >= MIN_ANSWER_CHARS:
        return "answering", text
    return "none", text


class ChatWatcher:
    """Sends chats and watches them for one article. `clock` and `sleep` are injectable so tests run in no time."""

    def __init__(self, *, article: int, account: int, emit: Callable[..., None], record: Record,
                 config: ChatConfig | None = None, chats_open: Callable[[], int] | None = None,
                 clock: Callable[[], float] = time.monotonic, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
                 evidence_path: Callable[[str], Path] | None = None,
                 progress_path: Callable[[str], Path] | None = None):
        self.article = article
        self.evidence_path = evidence_path  # TEMPORARY DIAGNOSTIC, see _evidence
        self.progress_path = progress_path  # where the one "Irys working" screenshot of a chat goes (None: none taken)
        self.account = account
        self.emit = emit
        self.record = record
        self.config = config or ChatConfig()
        self.chats_open = chats_open or (lambda: 0)
        self.clock = clock
        self.sleep = sleep
        self.records: list[ChatRecord] = []

    def _where(self) -> str:
        return f"Article {self.article}"

    def _new(self, role: str, mode: str) -> ChatRecord:
        rec = ChatRecord(key=f"a{self.article:02d}-{role}", article=self.article, account=self.account, role=role, mode=mode)
        self.records.append(rec)
        return rec

    def _save(self, rec: ChatRecord) -> None:
        try:
            self.record(rec)
        except Exception:  # noqa: BLE001 - bookkeeping must never break the chat
            pass

    async def _evidence(self, tab: BrowserSession, rec: ChatRecord, what: str) -> None:
        """TEMPORARY DIAGNOSTIC (2026-10-21). Krushabh asked for this so he can report the Irys-side failures
        (answer text vanishing, chats that never start answering) to the Irys team with a chat id and a picture.
        Not a permanent part of the watcher: remove this method, the `evidence` field on ChatRecord, the
        `evidence_path` argument and the call sites once the Irys side is repaired. Called while the page is on the chat.
        Side effects: one PNG per event in the run folder (same place as demo-failure.png) and an entry in
        progress.chats; nothing leaves the machine. Never raises: a failed screenshot must not disturb the watcher."""
        if self.evidence_path is None:
            return
        entry: dict[str, Any] = {"what": what, "at": _now(), "chat_url": rec.url, "seconds_since_sent": int(rec.since_sent(self.clock())),
                                 "seconds_watched": int(rec.watched_s), "answer_chars_before": rec.answer_chars, "screenshot": None}
        try:
            path = self.evidence_path(f"{rec.key}-{what}-{len(rec.evidence) + 1}")
            if await tab.failure_screenshot(path):
                entry["screenshot"] = path.name
        except Exception as exc:  # noqa: BLE001 - evidence is best effort
            entry["error"] = str(exc)[:200]
        rec.evidence.append(entry)
        self.emit(f"{self._where()}: Irys evidence saved for the {rec.role} chat ({what}): chat {rec.url or '?'}"
                  + (f", screenshot {entry['screenshot']}" if entry["screenshot"] else ", no screenshot"), stage="demo")
        self._save(rec)

    async def _progress(self, tab: BrowserSession, rec: ChatRecord) -> None:
        """One screenshot of Irys still working, taken at the first read that shows the answer started but not
        finished, exactly as the screen is (no scrolling): the page is on the chat for the read anyway, so this costs
        about a second once per chat. The finish puts it before the answer captures. Never raises."""
        if self.progress_path is None or rec.progress_shot or rec.role.startswith("followup"):
            return
        try:
            cap = await tab.capture(self.progress_path(rec.role), "Irys working on the instruction, before the answer finished")
            rec.progress_shot, rec.progress_shot_at = str(cap.path), cap.taken_at
            self.emit(f"{self._where()}: captured Irys working on the {rec.role} chat", stage="demo")
            self._save(rec)
        except Exception as exc:  # noqa: BLE001 - a missed picture must not disturb the watcher
            self.emit(f"{self._where()}: could not capture Irys working on the {rec.role} chat: {str(exc)[:200]}", level="warn", stage="demo")

    async def _start(self, tab: BrowserSession, rec: ChatRecord, files: list[Path], prompt: str,
                     compose_lock: asyncio.Lock | None) -> None:
        """Send a new chat from the Workbench home. The browser holds the account's page for the whole send."""
        held = False
        try:
            if compose_lock is not None:
                if compose_lock.locked():
                    self.emit(f"{self._where()}: waiting for another article to finish sending on this account", stage="demo")
                await compose_lock.acquire()
                held = True
            others = max(0, self.chats_open() - 1)
            rec.url = await tab.start_chat(files, prompt, rec.mode)
            rec.sent_at, rec._sent_mono = _now(), self.clock()
            rec.chats_open_on_account_at_send = others
            rec.outcome = "waiting"
            self.emit(f"{self._where()}: {rec.role} chat sent on account {self.account} "
                      f"({others} other article{'s' if others != 1 else ''} in Irys on this account), {rec.mode} mode", stage="demo")
        except ActionError as exc:
            rec.outcome, rec.error_text = "error", str(exc)
            rec.sent_at, rec._sent_mono = _now(), self.clock()
            self.emit(f"{self._where()}: the {rec.role} chat could not be sent: {exc}", level="warn", stage="demo")
        finally:
            if held:
                compose_lock.release()  # type: ignore[union-attr]
            self._save(rec)

    def _stalled(self, rec: ChatRecord, now: float) -> bool:
        """Called from a read, with the page on the chat: stalled when that read is STALL seconds or more after the send."""
        return rec.since_sent(now) >= self.config.stall_s

    def _grace_over(self, spare: ChatRecord, now: float) -> bool:
        """Judged on the spare's LAST READ (the page was on the spare then), never on the clock alone: true when that
        read was SPARE_GRACE seconds or more after the spare was sent."""
        last = spare._last_read_mono
        return last is not None and spare.since_sent(last) >= self.config.spare_grace_s

    async def _poll(self, tab: BrowserSession, rec: ChatRecord, answer_index: int, *, watch_stall: bool = False) -> str:
        """Visit the chat, read it once and update the record. Returns none | answering | finished | error, or
        `unreadable` when the chat page would not open (nothing is credited as watched then)."""
        try:
            async with tab.visit(rec.url):
                rec.page_failures = 0
                return await self._read(tab, rec, answer_index, watch_stall)
        except ActionError as exc:
            rec.page_failures += 1
            if rec.page_failures >= PAGE_FAILURES_MAX:
                rec.outcome, rec.error_text = "error", f"the chat page would not open {rec.page_failures} times in a row: {exc}"
                self.emit(f"{self._where()}: the {rec.role} chat's page would not open ({exc}); giving up on it", level="warn", stage="demo")
            else:
                self.emit(f"{self._where()}: the {rec.role} chat's page did not open ({exc}); trying again at the next read",
                          level="warn", stage="demo")
            self._save(rec)
            return "unreadable"

    async def _read(self, tab: BrowserSession, rec: ChatRecord, answer_index: int, watch_stall: bool) -> str:
        cfg = self.config
        now = self.clock()
        gap = now - rec._last_read_mono if rec._last_read_mono is not None else rec.since_sent(now)
        rec.watched_s += max(0.0, min(gap, cfg.read_credit_s))
        rec._last_read_mono, rec.reads, rec.last_read_at = now, rec.reads + 1, _now()
        if await tab.body_has(LIMIT_RE):
            rec.outcome, rec.note = "limited", "Irys showed its daily message limit"
            self._save(rec)
            raise AccountLimited(f"Account {self.account} has hit its daily Irys message limit")
        state, text = inspect(await tab.conversation(), answer_index)
        chars = len(text.strip())
        if rec.answer_first_seen_at is not None and rec.answer_chars and not chars and rec.outcome in ("answering", "stalled"):
            # Irys showed an answer and then took it off the page (how the Irys-side stall looked on 2026-10-20).
            # Refresh the page once; if the text is still gone the chat counts as stalled and run() opens a spare at once.
            await self._evidence(tab, rec, "vanish")  # TEMPORARY DIAGNOSTIC: picture of the page before the refresh
            if rec.reloads == 0:
                rec.reloads += 1
                self.emit(f"{self._where()}: the {rec.role} chat's answer text disappeared from the page after "
                          f"{int(rec.since_sent(now))} s; refreshing the page once", level="warn", stage="demo")
                try:
                    await tab.reload()
                except ActionError as exc:
                    self.emit(f"{self._where()}: the {rec.role} chat's page could not be refreshed: {exc}", level="warn", stage="demo")
                state, text = inspect(await tab.conversation(), answer_index)
                chars = len(text.strip())
                if chars:
                    self.emit(f"{self._where()}: the {rec.role} chat's answer text is back after the refresh", stage="demo")
            else:
                self.emit(f"{self._where()}: the {rec.role} chat's answer text disappeared again after "
                          f"{int(rec.since_sent(now))} s (page already refreshed once)", level="warn", stage="demo")
            if not chars:
                rec.outcome, rec.answer_gone_at = "stalled", _now()
                rec.note = f"answer text disappeared after {int(rec.since_sent(now))} s; page refreshed once, still gone"
                self.emit(f"{self._where()}: the {rec.role} chat's answer text is still gone; treating the chat as stalled",
                          level="warn", stage="demo")
                self._save(rec)
        gate_error: str | None = None
        if state == "finished":
            # the finish gate: one confirming read with the same text, patience for an empty body, then the verdict
            if rec._marker_mono is None:
                rec._marker_mono = now
                self.emit(f"{self._where()}: the {rec.role} chat shows the completion line; confirming the answer text has settled", stage="demo")
            body = answer_body(text)
            if len(body) < THIN_ANSWER_CHARS and not DOCUMENT_CARD_RE.search(body) and now - rec._marker_mono < cfg.settle_grace_s:
                state = "answering"
                rec.settle_reads += 1
            elif rec._settle_chars != chars:
                rec._settle_chars = chars
                rec.settle_reads += 1
                state = "answering"
            else:
                gate_error = finish_verdict(body)
                if gate_error:
                    state = "error"
        if chars != rec.answer_chars:
            rec.answer_chars = chars
            rec.answer_preview = _EMAIL_RE.sub("<email>", text.strip()[:200])
            rec.last_change_at = _now()
            rec.text_changes += 1
        if state in ("answering", "finished") and rec.answer_first_seen_at is None:
            rec.answer_first_seen_at = _now()
            rec.seconds_to_first_text = round(rec.since_sent(now), 1)
            rec.outcome = "answering"
            self.emit(f"{self._where()}: the {rec.role} chat started answering after {int(rec.seconds_to_first_text)} s", stage="demo")
            self._save(rec)
        elif state == "answering" and rec.outcome == "stalled":
            rec.outcome = "answering"
            self.emit(f"{self._where()}: the {rec.role} chat's answer text is showing again", stage="demo")
            self._save(rec)
        if state == "answering" and rec._marker_mono is None:
            await self._progress(tab, rec)
        if state == "finished":
            done = IRYS_DONE.search(text)
            rec.finished_at = _now()
            rec.seconds_to_finish = round(rec.since_sent(now), 1)
            rec.irys_tasks, rec.irys_elapsed = int(done.group(1)), done.group(2)  # type: ignore[union-attr]
            rec.outcome = "finished"
            self.emit(f"{self._where()}: the {rec.role} chat finished: Irys shows {rec.irys_elapsed or 'no time'} for {rec.irys_tasks} task(s), "
                      f"{int(rec.seconds_to_finish)} s after the send", stage="demo")
            self._save(rec)
        elif state == "error":
            rec.outcome = "error"
            rec.error_text = gate_error or (ERROR_RE.search(text) or re.match(r".*", text)).group(0)[:200]  # type: ignore[union-attr]
            self.emit(f"{self._where()}: the {rec.role} chat shows an error: {rec.error_text}", level="warn", stage="demo")
            self._save(rec)
        elif state == "none" and rec.answer_first_seen_at is None:
            # nothing on the page yet: this read is what the stall rule is judged on (the page is on the chat right now)
            if rec._first_empty_mono is None:
                rec._first_empty_mono = now
            if watch_stall and rec.outcome == "waiting" and self._stalled(rec, now):
                rec.outcome = "stalled"
                rec.note = f"no answer text {int(rec.since_sent(now))} s after the send (page on the chat, {int(rec.watched_s)} s watched)"
                self.emit(f"{self._where()}: no answer in the {rec.role} chat {int(rec.since_sent(now))} s after the send, "
                          f"seen on the chat just now ({int(rec.watched_s)} s watched); "
                          + ("opening a spare chat" if rec.role == "main" else "skipping it"), level="warn", stage="demo")
                await self._evidence(tab, rec, "stall")  # TEMPORARY DIAGNOSTIC
                self._save(rec)
            elif (watch_stall and rec.role == "main" and rec.outcome == "stalled" and len(rec.evidence) == 1
                  and rec.since_sent(now) >= cfg.stall_s + 120):
                await self._evidence(tab, rec, "stall")  # TEMPORARY DIAGNOSTIC: a second picture two minutes later
        return state

    async def run(self, *, tab: BrowserSession, files: list[Path], prompt: str, mode: str,
                  compose_lock: asyncio.Lock | None = None) -> ChatResult:
        """Main chat on the account's page; a spare chat on the same page when the main stalls. Raises ChatFailed
        or AccountLimited."""
        cfg = self.config
        main = self._new("main", mode)
        await self._start(tab, main, files, prompt, compose_lock)
        live: list[ChatRecord] = [main]
        spare: ChatRecord | None = None

        while True:
            for rec in list(live):
                if rec.outcome not in ("waiting", "answering", "stalled"):
                    continue
                state = await self._poll(tab, rec, 1, watch_stall=(rec is main))
                if state == "finished":
                    for other in self.records_live(live, rec):
                        other.outcome = "abandoned"
                        other.note = (other.note + "; " if other.note else "") + f"the {rec.role} chat answered first"
                        self._save(other)
                    if spare is not None and rec is spare:
                        self.emit(f"{self._where()}: the spare chat answered; the main chat is abandoned", stage="demo")
                    return ChatResult(tab=tab, record=rec, answer_index=1, records=list(self.records))
            now = self.clock()
            live = [r for r in live if r.outcome in ("waiting", "answering", "stalled")]

            # answers that started but never finish
            for rec in list(live):
                if rec.outcome == "answering" and rec.since_sent(now) >= cfg.answer_max_s:
                    rec.outcome, rec.note = "failed", f"answer still not finished after {int(cfg.answer_max_s)} s"
                    self.emit(f"{self._where()}: the {rec.role} chat was still working after {_mmss(cfg.answer_max_s)}; giving up on it",
                              level="warn", stage="demo")
                    self._save(rec)
            live = [r for r in live if r.outcome in ("waiting", "answering", "stalled")]

            # the spare: the main chat was read as stalled (no answer text STALL seconds after the send, or its answer
            # text disappeared and a refresh did not bring it back), or it errored / could not be sent
            if spare is None and main.outcome in ("error", "stalled"):
                if main.outcome == "stalled":
                    main.note = (main.note + "; " if main.note else "") + "spare opened"
                    self._save(main)  # it stays watched: a late answer in the main chat still counts
                    if main.answer_gone_at:
                        self.emit(f"{self._where()}: opening a spare chat at once because the main chat's answer disappeared",
                                  level="warn", stage="demo")
                else:
                    self.emit(f"{self._where()}: opening a spare chat because the main chat failed", level="warn", stage="demo")
                spare = self._new("spare", mode)
                await self._start(tab, spare, files, prompt, compose_lock)
                if spare.outcome == "waiting":
                    live.append(spare)

            # give up: a read of the spare SPARE_GRACE seconds or more after its send, and no chat shows an answer
            # (an answer that disappeared from the page does not count as one)
            if spare is not None and not any(r.outcome == "answering" for r in (main, spare)):
                spare_failed = spare.outcome == "error"
                if spare_failed or self._grace_over(spare, now):
                    never_started = all(r.answer_first_seen_at is None for r in (main, spare))
                    for r in live:
                        r.outcome = "failed"
                        r.note = (r.note + "; " if r.note else "") + "no answer text before the deadline"
                        self._save(r)
                    if spare_failed:
                        raise ChatFailed("Irys did not answer the main chat and the spare chat "
                                         f"{'failed' if spare.url else 'could not be sent'}: {spare.error_text}")
                    if never_started:
                        raise ChatFailed("Irys did not start answering in either chat "
                                         f"(main sent, spare opened {int(spare._sent_mono - main._sent_mono)} s later, "  # type: ignore[operator]
                                         f"nothing {int(spare.since_sent(now))} s after the spare was sent).")
                    reasons = "; ".join(f"{r.role}: {r.note or r.outcome}" for r in (main, spare))
                    raise ChatFailed(f"Irys did not finish an answer in either chat ({reasons}).")
            if not live:
                reasons = "; ".join(f"{r.role}: {r.outcome}" + (f" ({r.error_text or r.note})" if (r.error_text or r.note) else "")
                                    for r in self.records)
                raise ChatFailed(f"No chat produced a finished answer ({reasons}).")
            await self.sleep(cfg.poll_s)

    @staticmethod
    def records_live(live: list[ChatRecord], winner: ChatRecord) -> list[ChatRecord]:
        return [r for r in live if r is not winner and r.outcome in ("waiting", "answering", "stalled")]

    async def follow_up(self, *, tab: BrowserSession, url: str, text: str, mode: str = "") -> ChatRecord:
        """Send a follow-up in the finished chat at `url` and wait for its answer. The page is held only while
        sending and for each read, so other articles on the account keep being watched in between. Never raises on
        a stall: the record's outcome says what happened and the caller decides (the main answer is enough)."""
        cfg = self.config
        n = sum(1 for r in self.records if r.role.startswith("followup"))
        rec = self._new("followup" if not n else f"followup{n + 1}", mode)
        rec.url = url
        try:
            async with tab.visit(url):
                before = sum(1 for m in await tab.conversation() if m.get("role") == "assistant")
                try:
                    await tab.send_message(text)
                except ActionError:
                    await self._evidence(tab, rec, "send-failed")  # TEMPORARY DIAGNOSTIC: picture of the page that refused the send
                    raise
            rec.sent_at, rec._sent_mono = _now(), self.clock()
            rec.outcome = "waiting"
            self.emit(f"{self._where()}: follow-up sent", stage="demo")
        except ActionError as exc:
            rec.outcome, rec.error_text = "error", str(exc)
            rec.sent_at, rec._sent_mono = _now(), self.clock()
            self.emit(f"{self._where()}: the follow-up could not be sent: {exc}", level="warn", stage="demo")
            self._save(rec)
            return rec
        self._save(rec)
        while True:
            state = await self._poll(tab, rec, before + 1, watch_stall=True)
            if state in ("finished", "error") or rec.outcome == "error":
                return rec
            if rec.outcome == "stalled":  # read as stalled: no text STALL seconds after the send, or the answer vanished for good
                rec.note += "; follow-up skipped"
                self.emit(f"{self._where()}: the follow-up got no answer; skipping it", level="warn", stage="demo")
                self._save(rec)
                return rec
            now = self.clock()
            if rec.since_sent(now) >= cfg.follow_up_max_s:
                rec.outcome, rec.note = "failed", f"follow-up still not finished after {int(cfg.follow_up_max_s)} s"
                self.emit(f"{self._where()}: the follow-up was still working after {_mmss(cfg.follow_up_max_s)}; moving on", level="warn", stage="demo")
                self._save(rec)
                return rec
            await self.sleep(cfg.poll_s)
