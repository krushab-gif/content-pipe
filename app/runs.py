"""Run lifecycle.

- MAX_PARALLEL_RUNS runs at a time (default 1). Each run drives its own browser session(s) with its own Irys
  account(s); two runs on the same account are refused, because Irys keeps the Workbench prompt box and its
  attachments per account and the runs would trample each other's files.
- A run may be given a second Irys account (lab experiment). Everything up to the demo stage is shared; the
  Irys demos are split across the accounts, one signed-in browser per account, each with its own prompt-box
  lock and demo-slot cap. Articles are dealt round-robin, so 6 articles on 2 accounts means 3 + 3.
- Runs are persisted under OUTPUT_DIR/<run_id>/ as run.json + log.jsonl so the
  results list survives container restarts.
- Credentials never touch disk, run.json, the event log or any API response.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .config import Settings
from .pipeline.browser import BrowserFactory, LoginError, open_browser, ActionError
from .pipeline.agents import ResearchError
from .pipeline.ledger import Ledger
from .pipeline import parts
from .pipeline.demo import DemoError
from .pipeline.llm import LLMError, LLMFactory, open_llm, usage_cost
from .pipeline import flavours, topics
from .pipeline.stages import (
    ArticleContext,
    ArticleResult,
    Credentials,
    NoLaneAvailable,
    run_article,
)

RUN_ID_RE = re.compile(r"^[0-9]{8}-[0-9]{6}-[0-9a-f]{4}$")
REDACTED = "[hidden]"
FINISHED = {"done", "failed", "cancelled", "interrupted"}


class RunInProgress(Exception):
    pass


class AccountBusy(Exception):
    """That Irys account already has a run going (or the same account was given twice)."""


class RetryRejected(Exception):
    """A retry cannot run as asked. The message is for the operator."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Run:
    id: str
    created_at: str
    requested: int
    topics: list[str]
    status: str = "running"
    progress: dict[str, Any] = field(default_factory=lambda: {"article": 0, "stage": None})
    articles: list[dict[str, Any]] = field(default_factory=list)
    failures: list[dict[str, Any]] = field(default_factory=list)  # {index, error} for articles that failed
    error: str | None = None
    finished_at: str | None = None
    events: list[dict[str, Any]] = field(default_factory=list)
    auto_publish: bool = False  # closing step: send each finished article to WordPress.com
    sites: list[str] = field(default_factory=list)  # WordPress sites this run may publish to, in turn
    flavour: str = "default"  # sector of the run (flavours.KEYS): who the reader is, which questions may be picked
    account_problems: list[dict[str, Any]] = field(default_factory=list)  # accounts that could not sign in
    accounts_signed_in: int = 0  # accounts this run is actually working with
    _secrets: list[str] = field(default_factory=list, repr=False)
    _pool: Any = field(default=None, repr=False)  # live lanes while the run is going, so an account can join late
    _usernames: list[str] = field(default_factory=list, repr=False)  # in memory only, to keep two runs off one account
    _task: asyncio.Task | None = field(default=None, repr=False)
    # Pause (5 Nov 2026). `_running` is set while the run may proceed and cleared while it is paused; articles await
    # it at stage starts only (see ArticleContext.hold), so a pause never strands an open Irys chat. The event is
    # created lazily because a Run is also built when reading a finished run back off disk.
    paused: bool = False
    _running: asyncio.Event | None = field(default=None, repr=False)

    def _gate_event(self) -> asyncio.Event:
        if self._running is None:
            self._running = asyncio.Event()
            self._running.set()
        return self._running

    async def hold_if_paused(self) -> None:
        await self._gate_event().wait()

    def set_paused(self, value: bool) -> bool:
        """True when the state actually changed."""
        if self.finished or self.paused == value:
            return False
        self.paused = value
        event = self._gate_event()
        event.clear() if value else event.set()
        return True

    def unfinished(self) -> int:
        """Articles still queued or running (the whole request while signing in)."""
        articles = self.progress.get("articles") or {}
        if not articles:
            return self.requested if not self.finished else 0
        return sum(1 for a in articles.values() if a.get("status") in ("queued", "running"))

    @property
    def finished(self) -> bool:
        return self.status in FINISHED

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "created_at": self.created_at,
            "finished_at": self.finished_at,
            "status": self.status,
            "requested": self.requested,
            "topics": self.topics,
            "progress": self.progress,
            "articles": self.articles,
            "failures": self.failures,
            "error": self.error,
            "auto_publish": self.auto_publish,
            "sites": self.sites,
            "flavour": self.flavour,
            "account_problems": self.account_problems,
            "accounts_signed_in": self.accounts_signed_in,
            "paused": self.paused,
        }


@dataclass
class _Lane:
    """One signed-in Irys account inside a run: the browser plus the per-account locks the demo stage needs."""

    number: int
    credentials: Credentials = field(repr=False)
    browser: Any = field(repr=False)
    compose_lock: asyncio.Lock = field(repr=False)
    demo_slots: asyncio.Semaphore = field(repr=False)
    active: int = 0      # articles in Irys on this account right now
    last_used: int = 0   # claim order, so equally loaded accounts are used in turn
    limited: bool = False  # hit Irys's daily message limit: takes no more articles this run


class _LanePool:
    """The accounts a run is actually signed in to.

    An account can join while the run is going (the operator corrects a password in the dialog), so an article
    picks its account when it starts rather than when the run is planned. The least busy account wins, which
    means a late joiner takes the next articles."""

    def __init__(self, manager: "RunManager", run: Run, stack: contextlib.AsyncExitStack,
                 emit: Any, lanes: list[_Lane], next_number: int) -> None:
        self.manager = manager
        self.run = run
        self.stack = stack
        self.emit = emit
        self.lanes = lanes
        self.limit: asyncio.Semaphore | None = None
        self.next_number = next_number
        self._add_lock = asyncio.Lock()
        self._seq = 0
        self._changed = asyncio.Event()  # set whenever a place frees up or an account joins or retires

    def claim(self) -> _Lane:
        lane = min(self.lanes, key=lambda item: (item.active, item.last_used))
        lane.active += 1
        self._seq += 1
        lane.last_used = self._seq
        return lane

    def _pick(self) -> _Lane | None:
        cap = max(1, self.manager.settings.chats_per_account)
        free = [lane for lane in self.lanes if not lane.limited and lane.active < cap]
        return min(free, key=lambda item: (item.active, item.last_used)) if free else None

    async def acquire(self) -> _Lane:
        """An account with a free Irys place, waiting for one if every account is at its cap. The cap counts
        articles that are IN IRYS right now; research and writing never hold a place."""
        while True:
            if self.lanes and all(lane.limited for lane in self.lanes):
                raise NoLaneAvailable("every signed-in account is out of Irys messages for today")
            lane = self._pick()
            if lane is not None:
                lane.active += 1
                self._seq += 1
                lane.last_used = self._seq
                return lane
            self._changed.clear()
            await self._changed.wait()

    def release(self, lane: _Lane) -> None:
        lane.active = max(0, lane.active - 1)
        self._changed.set()

    def retire(self, lane: _Lane, reason: str) -> None:
        """The account hit Irys's daily message limit: it leaves the rotation and the operator is told which one."""
        if lane.limited:
            return
        lane.limited = True
        self.run.account_problems.append({
            "number": lane.number,
            "username": lane.credentials.username,
            "code": "daily_limit",
            "error": self.manager._redact(self.run, reason),
            "screenshot": None,
            "resolved": "limited",  # nothing to correct: the dialog stays closed, the log names the account
        })
        remaining = [item for item in self.lanes if not item.limited]
        self.manager.emit(
            self.run,
            f"Account {lane.number} ({lane.credentials.username}) has hit its daily Irys message limit; "
            + (f"its remaining articles go to the other {len(remaining)} account(s)" if remaining
               else "no signed-in account can send to Irys any more"),
            level="warn",
        )
        self.manager._state_changed(self.run)
        self._changed.set()

    async def add(self, credentials: Credentials) -> _Lane:
        """Sign in to one more account and let the articles still queued use it. Raises LoginError if it fails."""
        async with self._add_lock:
            if self.run.finished:
                raise RetryRejected("That run has finished.")
            if any(lane.credentials.username == credentials.username for lane in self.lanes):
                raise AccountBusy("That account is already signed in for this run.")
            number = self.next_number
            self.next_number += 1
            self.run._secrets.append(credentials.password)  # so it is redacted out of the log
            self.manager.emit(self.run, f"Signing in to {self.manager.settings.app_host} as {credentials.username} (joining the run)")
            browser = await self.stack.enter_async_context(
                self.manager.browser_factory(self.manager.settings, credentials, self.emit))
            await browser.login()
            lane = _Lane(
                number=number,
                credentials=credentials,
                browser=browser,
                compose_lock=asyncio.Lock(),
                demo_slots=asyncio.Semaphore(max(1, self.manager.settings.chats_per_account)),
            )  # last_used stays 0: an account that just joined is the next one an article picks
            self.lanes.append(lane)
            self.run.accounts_signed_in = len(self.lanes)
            if credentials.username not in self.run._usernames:
                self.run._usernames.append(credentials.username)
            # more accounts, more articles can be worked on at once (only when the cap is automatic)
            if self.limit is not None and self.manager.settings.max_parallel_articles == 0:
                for _ in range(max(1, self.manager.settings.chats_per_account)):
                    self.limit.release()
            self.manager.emit(self.run, f"{credentials.username} joined the run; articles still queued will use it")
            self._changed.set()
            return lane


def _as_accounts(accounts: Credentials | list[Credentials]) -> list[Credentials]:
    return [accounts] if isinstance(accounts, Credentials) else list(accounts)


class RunManager:
    def __init__(
        self,
        settings: Settings,
        browser_factory: BrowserFactory = open_browser,
        llm_factory: LLMFactory = open_llm,
    ):
        self.settings = settings
        self.browser_factory = browser_factory
        self.llm_factory = llm_factory
        self.runs: dict[str, Run] = {}
        self.active_ids: set[str] = set()
        self._checking = False
        # Set by the app: called with (run_id, index) when an article is ready and the run asked for auto-publish.
        self.on_article_ready: Callable[[str, int], Any] | None = None
        self.publish_record: Callable[[str, int], dict[str, Any]] | None = None  # set by main: publish status lookup
        self._background: set[asyncio.Task] = set()
        self._load_from_disk()

    # ---------- persistence ----------

    def _run_dir(self, run_id: str) -> Path:
        return self.settings.output_dir / run_id

    def _backfill_costs(self, run: Run) -> None:
        """Runs made before the cost was kept on the article record have it only in work/article-NN-usage.json.
        Lift it across once, at load, so the run panel averages it without re-reading files on every poll."""
        work = self._run_dir(run.id) / "work"
        for article in run.articles:
            if article.get("cost_usd") is not None:
                continue
            try:
                saved = json.loads((work / f"article-{int(article['index']):02d}-usage.json").read_text(encoding="utf-8"))
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if isinstance(saved.get("cost_usd"), (int, float)):
                article["cost_usd"] = saved["cost_usd"]

    def _save(self, run: Run) -> None:
        directory = self._run_dir(run.id)
        directory.mkdir(parents=True, exist_ok=True)
        tmp = directory / "run.json.tmp"
        tmp.write_text(json.dumps(run.summary(), indent=2), encoding="utf-8")
        tmp.replace(directory / "run.json")

    def _load_from_disk(self) -> None:
        root = self.settings.output_dir
        if not root.exists():
            return
        for meta in sorted(root.glob("*/run.json")):
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
                run = Run(
                    id=data["id"],
                    created_at=data["created_at"],
                    requested=data["requested"],
                    topics=data.get("topics", []),
                    status=data["status"],
                    progress=data.get("progress", {}),
                    articles=data.get("articles", []),
                    failures=data.get("failures", []),
                    error=data.get("error"),
                    finished_at=data.get("finished_at"),
                    auto_publish=bool(data.get("auto_publish", False)),
                    sites=list(data.get("sites") or []),
                    flavour=str(data.get("flavour") or "default"),
                    account_problems=data.get("account_problems", []),
                    accounts_signed_in=int(data.get("accounts_signed_in", 0) or 0),
                )
            except (KeyError, ValueError, OSError):
                continue
            if not RUN_ID_RE.match(run.id):
                continue
            self._backfill_costs(run)
            if run.status == "running":
                run.status = "interrupted"
                run.error = "The service restarted while this run was in progress."
                run.finished_at = run.finished_at or _now()
                self._save(run)
            log = meta.parent / "log.jsonl"
            if log.exists():
                for line in log.read_text(encoding="utf-8").splitlines():
                    try:
                        run.events.append(json.loads(line))
                    except ValueError:
                        continue
            self.runs[run.id] = run

    # ---------- events ----------

    def _redact(self, run: Run, text: str) -> str:
        for secret in run._secrets:
            if secret:
                text = text.replace(secret, REDACTED)
        return text

    def emit(self, run: Run, message: str, *, level: str = "info", stage: str | None = None, kind: str = "log") -> None:
        event = {
            "ts": _now(),
            "kind": kind,
            "level": level,
            "stage": stage,
            "msg": self._redact(run, message),
        }
        run.events.append(event)
        with (self._run_dir(run.id) / "log.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")

    def _state_changed(self, run: Run) -> None:
        self._save(run)
        run.events.append({"ts": _now(), "kind": "state", "level": "info", "stage": None, "msg": ""})

    # ---------- lifecycle ----------

    def get(self, run_id: str) -> Run | None:
        return self.runs.get(run_id)

    def list(self) -> list[Run]:
        return sorted(self.runs.values(), key=lambda r: r.created_at, reverse=True)

    def active_runs(self) -> list[Run]:
        return [r for r in (self.runs.get(i) for i in sorted(self.active_ids)) if r and not r.finished]

    def active(self) -> Run | None:
        """The oldest run still going, or None."""
        runs = self.active_runs()
        return runs[0] if runs else None

    def can_start(self) -> bool:
        """Is there a free slot for another run (or login check)? A login check takes a slot while it runs."""
        busy = len(self.active_runs()) + (1 if self._checking else 0)
        return busy < max(1, self.settings.max_parallel_runs)

    def _claim(self, run: Run, accounts: list[Credentials]) -> None:
        if not self.can_start():
            raise RunInProgress()
        names = [c.username for c in accounts]
        if len(set(names)) != len(names):
            raise AccountBusy("The two Irys accounts must be different.")
        for other in self.active_runs():
            if other.id != run.id and any(name in other._usernames for name in names):
                raise AccountBusy()
        run._secrets = [c.password for c in accounts]
        run._usernames = names
        self.active_ids.add(run.id)

    def try_begin_check(self) -> bool:
        """Claim a slot for a login check. False if none is free."""
        if not self.can_start():
            return False
        self._checking = True
        return True

    def end_check(self) -> None:
        self._checking = False

    def start(self, accounts: Credentials | list[Credentials], count: int, topics: list[str],
              auto_publish: bool = False, sites: list[str] | None = None, flavour: str = "default") -> Run:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        chosen = flavours.get(flavour)  # KeyError for a name that is not a flavour: the API validates first
        run = Run(
            id=f"{stamp}-{secrets.token_hex(2)}",
            created_at=_now(),
            requested=count,
            topics=topics,
            auto_publish=auto_publish,
            sites=list(sites or []),
            flavour=chosen.key,
        )
        accounts = _as_accounts(accounts)
        self._claim(run, accounts)
        self._run_dir(run.id).mkdir(parents=True, exist_ok=True)
        self.runs[run.id] = run
        self._save(run)
        self.emit(run, f"Run started: {count} article(s) requested"
                  + ("" if chosen.default else f", {chosen.label} flavour (reader: {chosen.reader})")
                  + (f", Irys demos split across {len(accounts)} accounts" if len(accounts) > 1 else "")
                  + (", each article goes to WordPress.com when ready" if auto_publish else "")
                  + (f", split in turn across {len(run.sites)} sites" if auto_publish and len(run.sites) > 1 else ""), stage=None)
        self._state_changed(run)
        run._task = asyncio.create_task(self._execute(run, accounts))
        return run

    async def add_account(self, run_id: str, credentials: Credentials, replaces: str | None = None) -> Run:
        """Sign in to one more Irys account while the run is going. Raises LoginError if Irys refuses it."""
        run = self.runs.get(run_id)
        if not run or run.finished or run._pool is None:
            raise RetryRejected("That run is not going any more; start a new run instead.")
        for other in self.active_runs():
            if other.id != run.id and credentials.username in other._usernames:
                raise AccountBusy()
        try:
            await run._pool.add(credentials)
        except LoginError as exc:
            self._note_problem(run, replaces or credentials.username, error=self._redact(run, exc.message))
            raise
        self._resolve_problem(run, replaces or credentials.username, "retried")
        return run

    def skip_account(self, run_id: str, username: str) -> Run:
        """The operator chose to carry on without an account that could not sign in."""
        run = self.runs.get(run_id)
        if not run:
            raise RetryRejected("That run does not exist.")
        if not self._resolve_problem(run, username, "skipped"):
            raise RetryRejected("That account is not waiting for an answer.")
        self.emit(run, f"Carrying on without {username}")
        return run

    def _open_problem(self, run: Run, username: str) -> dict[str, Any] | None:
        return next((p for p in run.account_problems
                     if p["username"] == username and not p.get("resolved")), None)

    def _resolve_problem(self, run: Run, username: str, how: str) -> bool:
        problem = self._open_problem(run, username)
        if problem is None:
            return False
        problem["resolved"] = how
        self._state_changed(run)
        return True

    def _note_problem(self, run: Run, username: str, error: str) -> None:
        problem = self._open_problem(run, username)
        if problem is not None:
            problem["error"] = error
            self._state_changed(run)

    def _publish_site(self, run: Run, index: int) -> str:
        """Which site this article goes to. Taking them in turn by article number splits a run evenly across
        the chosen sites, where picking at random would sometimes put a whole short run in one place."""
        return run.sites[(index - 1) % len(run.sites)] if run.sites else ""

    def _publish_when_ready(self, run: Run, index: int) -> None:
        if not run.auto_publish or self.on_article_ready is None:
            return
        try:
            self.on_article_ready(run.id, index, self._publish_site(run, index))
        except Exception as exc:  # noqa: BLE001 - publishing must never fail the article itself
            self.emit(run, f"Article {index}: could not queue for WordPress.com ({type(exc).__name__}: {exc})", level="warn")

    def cancel(self, run_id: str) -> bool:
        run = self.runs.get(run_id)
        if not run or run.finished or not run._task:
            return False
        run._task.cancel()
        return True

    def set_paused(self, run_id: str, paused: bool) -> bool:
        """Pause or resume a running run. Articles stop at the next stage boundary; work already inside Irys
        finishes, because a half-watched chat cannot be parked (its stall clock is wall time since the send)."""
        run = self.runs.get(run_id)
        if not run or run.finished or not run._task:
            return False
        if not run.set_paused(paused):
            return False
        if paused:
            self.emit(run, "Run paused: articles stop at the next stage; anything already in Irys finishes first")
        else:
            self.emit(run, "Run resumed")
        self._save(run)
        return True

    def _article_error(self, run: Run, exc: BaseException) -> str:
        if isinstance(exc, LoginError):
            text = f"Irys session problem: {exc.message}"
        elif isinstance(exc, (LLMError, DemoError, ResearchError)):
            what = {LLMError: "Model call", DemoError: "Irys demo", ResearchError: "Research"}[type(exc)]
            text = f"{what} failed: {exc}"
        else:
            text = f"{type(exc).__name__}: {exc}"
        return self._redact(run, text)

    def _record_chat(self, run: Run, rec: Any) -> None:
        """The chat table: one row per Irys chat (main, spare, follow-up), kept in run.json under progress.chats."""
        run.progress.setdefault("chats", {})[rec.key] = rec.row()
        self._state_changed(run)

    def _sweep_publishing(self, run: Run) -> None:
        """Closing step of an auto-publish run: queue every finished article that is not published yet (a WordPress
        timeout earlier in the run gets another go), then report in the log whether everything made it."""
        if not run.auto_publish or self.on_article_ready is None or not run.articles:
            return
        queued = 0
        for article in run.articles:
            try:
                if self.on_article_ready(run.id, article["index"], self._publish_site(run, article["index"])):
                    queued += 1
            except Exception as exc:  # noqa: BLE001 - publishing must never fail the run
                self.emit(run, f"Article {article['index']}: could not queue for WordPress.com ({type(exc).__name__}: {exc})", level="warn")
        if queued:
            self.emit(run, f"End-of-run check: {queued} article(s) still had to be published; queued them")
        if self.publish_record is None:
            return
        task = asyncio.create_task(self._await_publishing(run))
        self._background.add(task)
        task.add_done_callback(self._background.discard)

    async def _await_publishing(self, run: Run, timeout_s: float = 900.0, poll_s: float = 15.0) -> None:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + timeout_s
        states: dict[int, str | None] = {}
        while True:
            states = {}
            for article in run.articles:
                try:
                    record = self.publish_record(run.id, article["index"])  # type: ignore[misc]
                    states[article["index"]] = (record.get("destinations") or {}).get("wordpress", {}).get("status")
                except Exception:  # noqa: BLE001
                    states[article["index"]] = None
            pending = [i for i, state in states.items() if state in ("queued", "running")]
            if not pending or loop.time() >= deadline:
                break
            await asyncio.sleep(poll_s)
        unpublished = sorted(i for i, state in states.items() if state != "published")
        if not unpublished:
            self.emit(run, f"All {len(run.articles)} finished article(s) are published on WordPress.com")
        else:
            self.emit(run, "Still unpublished on WordPress.com: article(s) " + ", ".join(map(str, unpublished))
                           + '. Use "Publish remaining" to try again.', level="warn")

    def _set_article(self, run: Run, index: int, **fields: Any) -> None:
        articles = run.progress.setdefault("articles", {})
        articles[str(index)] = {**articles.get(str(index), {}), **fields}
        self._state_changed(run)

    def _save_usage(self, run: Run, index: int, llm: Any) -> float | None:
        """Adds this attempt's token usage to output/<run>/work/article-NN-usage.json and returns the total cost so far."""
        return self._merge_usage(self._run_dir(run.id) / "work" / f"article-{index:02d}-usage.json", llm)

    def _merge_usage(self, path: Path, llm: Any) -> float | None:
        """Adds a client's token usage to a usage file and returns the total cost so far."""
        usage = getattr(llm, "usage", None)
        if usage is None:
            return None
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = {"model": getattr(llm, "model", ""), "attempts": 0, "stages": {}}
        saved["model"] = getattr(llm, "model", saved.get("model", ""))
        saved["attempts"] += 1
        for label, tally in usage.items():
            into = saved["stages"].setdefault(label, {"calls": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
            for key, value in tally.items():
                if key == "model":
                    into["model"] = value  # the model this stage last used
                else:
                    into[key] = into.get(key, 0) + value
        saved["cost_usd"] = round(usage_cost(saved["model"], saved["stages"]), 4)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(saved, indent=2), encoding="utf-8")
        return saved["cost_usd"]

    async def _pre_pass(self, run: Run, plan: dict[int, tuple[str, str | None]], ledger: Ledger,
                        emit: Callable[..., None]) -> tuple[dict[int, str], list[dict[str, str]]]:
        """Pick every article's question in one call, before any of them starts researching.

        Returns (question per article index, reserve candidates as {question, jurisdiction}). Each chosen
        candidate's jurisdiction is written into `plan`, so an article researches UK or India law only when the
        pre-pass chose that for it as a cross-border question. A failure here costs the run nothing: the articles
        fall back to choosing their own questions in the United States, which is what they did before this stage.
        """
        slots = sorted((index, focus) for index, (focus, _area) in plan.items())
        llm = self.llm_factory(self.settings, emit)
        store = parts.Store(self.settings.output_dir)
        token = flavours.current.set(run.flavour)  # the pre-pass prompt is filled for this run's flavour
        try:
            covered = ledger.covered_entries()
            added = await store.backfill(llm, covered)
            if added:
                self.emit(run, f"Split {added} past article(s) into their five parts for the duplicate check")
            chosen, reserve, dropped = await topics.propose(llm, slots=slots, covered=covered, store=store,
                                                            flavour=flavours.get(run.flavour))
        except (LLMError, OSError) as exc:
            self.emit(run, f"Could not plan this run's topics up front ({exc}); each article will choose its own",
                      level="warn")
            return {}, []
        finally:
            flavours.current.reset(token)
            self._merge_usage(self._run_dir(run.id) / "work" / "run-usage.json", llm)
        for line in dropped:
            self.emit(run, f"Topic plan: dropped a candidate, {line}", level="warn")
        for index, candidate in sorted(chosen.items()):
            plan[index] = (candidate["jurisdiction"], plan[index][1])
            self.emit(run, f"Article {index} will research \"{candidate['question']}\" ({candidate['jurisdiction']}, "
                           f"{candidate['instrument']})")
        if reserve:
            self.emit(run, f"{len(reserve)} spare question(s) held back for any article whose research falls through")
        return ({i: c["question"] for i, c in chosen.items()},
                [{"question": c["question"], "jurisdiction": c["jurisdiction"]} for c in reserve])

    def retry(self, run_id: str, accounts: Credentials | list[Credentials]) -> Run:
        """Re-run the failed (or never finished) articles of a finished run. Each resumes after its last saved stage."""
        run = self.runs.get(run_id)
        if not run or not run.finished:
            raise RetryRejected("That run is not finished.")
        done = {a["index"] for a in run.articles}
        indexes = [i for i in range(1, run.requested + 1) if i not in done]
        if not indexes:
            raise RetryRejected("Every article in this run is already finished.")
        accounts = _as_accounts(accounts)
        self._claim(run, accounts)
        run.status, run.error, run.finished_at = "running", None, None
        run.failures = [f for f in run.failures if f["index"] not in indexes]
        self.emit(run, f"Retrying article(s) {', '.join(map(str, indexes))}; each resumes after its last completed stage")
        self._state_changed(run)
        run._task = asyncio.create_task(self._execute(run, accounts, indexes))
        return run

    async def _execute(self, run: Run, accounts: list[Credentials], indexes: list[int] | None = None) -> None:
        def emit(message: str, level: str = "info", stage: str | None = None) -> None:
            self.emit(run, message, level=level, stage=stage)

        try:
            run.progress = {"stage": "signin", "articles": {}, "chats": dict(run.progress.get("chats") or {})}
            self._state_changed(run)
            covered: list[str] = []
            indexes = indexes or list(range(1, run.requested + 1))
            async with contextlib.AsyncExitStack() as stack:
                # One signed-in browser per Irys account. Each is a "lane" for the demo stage with its own
                # prompt-box lock and demo-slot cap, because Irys keeps the prompt box per account.
                lanes: list[_Lane] = []
                refused: list[LoginError] = []
                for number, credentials in enumerate(accounts, start=1):
                    who = f" (account {number} of {len(accounts)})" if len(accounts) > 1 else ""
                    self.emit(run, f"Signing in to {self.settings.app_host} as {credentials.username}{who}", stage="signin")
                    browser = await stack.enter_async_context(self.browser_factory(self.settings, credentials, emit))
                    try:
                        await browser.login()
                    except LoginError as exc:
                        # One account that cannot sign in must not cost the whole run: the others carry on and the
                        # operator is told which account it was, so they can correct it and let it join (or skip it).
                        suffix = f"-{number}" if number > 1 else ""
                        saved = self._run_dir(run.id) / f"login-failure{suffix}.png"
                        shot = await browser.failure_screenshot(saved)
                        named = (f"Account {number} of {len(accounts)} ({credentials.username}): {exc.message}"
                                 if len(accounts) > 1 else exc.message)
                        run.account_problems.append({
                            "number": number,
                            "username": credentials.username,
                            "code": exc.code,
                            "error": self._redact(run, exc.message),
                            "screenshot": saved.name if shot else None,
                            "resolved": None,
                        })
                        self.emit(run, f"Sign-in failed: {named}", level="error")
                        if shot:
                            self.emit(run, f"Saved a screenshot of the failed sign-in: {saved.name}", level="warn")
                        refused.append(LoginError(exc.code, named))
                        self._state_changed(run)
                        continue
                    lanes.append(_Lane(
                        number=number,
                        credentials=credentials,
                        browser=browser,
                        compose_lock=asyncio.Lock(),  # the Irys prompt box is shared by every tab of ONE account
                        demo_slots=asyncio.Semaphore(max(1, self.settings.chats_per_account)),
                    ))
                run.accounts_signed_in = len(lanes)
                if not lanes:
                    first = refused[0]
                    raise LoginError(first.code, first.message if len(refused) == 1 else
                                     "No account could sign in. " + "; ".join(e.message for e in refused))
                if refused:
                    self.emit(run, f"Carrying on with {len(lanes)} of {len(accounts)} accounts; "
                                   + ", ".join(e.message.split("(")[-1].split(")")[0] for e in refused)
                                   + " could not sign in", level="warn")

                # The reader's first step, the public sign-up page, is the same for every article: capture it once.
                signup = None
                try:
                    signup = await lanes[0].browser.capture_signup(self._run_dir(run.id) / "screens" / "signup.png")
                    self.emit(run, "Captured the Irys sign-up page once for this run", stage="signin")
                except ActionError as exc:
                    self.emit(run, f"Could not capture the sign-up page now ({exc}); each article will try again", level="warn")

                # Every article runs as its own task with its own research, browser tab and Irys chat.
                # Every slot opens on the United States; the pre-pass below overwrites a slot's jurisdiction when it
                # picks a cross-border (UK or India) question for it. There is no rotation any more.
                in_flight = sum(other.unfinished() for other in self.active_runs() if other.id != run.id)
                ledger = Ledger(self.settings.state_dir)
                plan = dict(zip(indexes, ledger.plan_focus(len(indexes), skip=in_flight)))
                if in_flight:
                    self.emit(run, f"Another run has {in_flight} article(s) in flight; this run's topics continue after them")
                previous = run.progress.get("articles") or {}
                run.progress = {"stage": None, "chats": dict(run.progress.get("chats") or {}), "articles": {
                    str(i): (previous.get(str(i)) if i not in indexes and str(i) in previous else {"stage": None, "status": "queued"})
                    for i in range(1, run.requested + 1)}}
                self._state_changed(run)
                # `limit` is the START gate: how many articles may be in flight before their demo (research, plan,
                # prepare). An article leaves it as soon as its Irys demo is over (after_demo), so a finished demo
                # lets the next article start researching while this one is still being written. The Irys places
                # themselves (chats_per_account per account, all on that account's one page) are handed out by the lane pool at demo time.
                limit = asyncio.Semaphore(self.settings.article_parallelism(len(lanes)))
                if len(indexes) > 1:
                    self.emit(run, f"Generating {len(indexes)} articles in parallel (up to {limit._value} at a time; "
                                   f"{len(lanes)} account(s) x {max(1, self.settings.chats_per_account)} Irys chats)")
                # The account is chosen when each article's DEMO starts (least busy first), so one that joins later
                # takes the next articles and a limited one takes none.
                pool = _LanePool(self, run, stack, emit, lanes, next_number=len(accounts) + 1)
                pool.limit = limit
                run._pool = pool
                # Topic pre-pass: one call picks every article's question before any of them starts researching.
                # Without it parallel articles are blind to each other (each records its question only when its
                # research finishes) and two in the same jurisdiction take the same topic. It runs after the pool
                # exists so that its model call does not close the window in which an account can still join.
                candidates, reserve = await self._pre_pass(run, plan, ledger, emit)

                async def one(index: int) -> None:
                    await limit.acquire()
                    released = False

                    def after_demo() -> None:
                        nonlocal released
                        if not released:
                            released = True
                            limit.release()

                    self._set_article(run, index, status="running", error=None)
                    # each article has its own model client: its own conversation state and its own cost tally
                    llm = self.llm_factory(self.settings, emit)
                    try:
                        def set_stage(key: str, _index: int = index) -> None:
                            self._set_article(run, _index, stage=key)

                        focus, area = plan[index]
                        ctx = ArticleContext(
                            settings=self.settings,
                            credentials=lanes[0].credentials,
                            run_dir=self._run_dir(run.id),
                            index=index,
                            total=run.requested,
                            # an operator's own suggestion outranks the pre-pass; the pre-pass fills the rest
                            suggested_topic=(run.topics[index - 1] if index <= len(run.topics)
                                             else candidates.get(index)),
                            emit=emit,
                            set_stage=set_stage,
                            llm=llm,
                            covered=covered,
                            reserve=reserve,
                            focus=focus,
                            area=area,
                            flavour=run.flavour,
                            gate=run.hold_if_paused,
                            lanes=pool,
                            signup=signup,
                            record_chat=lambda rec, _run=run: self._record_chat(_run, rec),
                            after_demo=after_demo,
                        )
                        result: ArticleResult = await run_article(ctx)
                        run.articles.append({"index": index, "title": result.title, "docx": result.docx,
                                             "pdf": result.pdf, "pages": result.pages})
                        run.articles.sort(key=lambda a: a["index"])
                        self.emit(run, f"Article {index} of {run.requested} is ready: {result.title}")
                        self._set_article(run, index, status="done", stage=None)
                        self._publish_when_ready(run, index)
                    except asyncio.CancelledError:
                        raise
                    except Exception as exc:  # noqa: BLE001 - one article must not take down the others
                        message = self._article_error(run, exc)
                        run.failures.append({"index": index, "error": message})
                        run.failures.sort(key=lambda f: f["index"])
                        self.emit(run, f"Article {index} of {run.requested} failed: {message}", level="error")
                        self._set_article(run, index, status="failed", error=message)
                    finally:
                        after_demo()  # releases the start gate if the demo never got that far
                        cost = self._save_usage(run, index, llm)
                        if cost is not None:
                            # on the article record too, so the run panel can average it without reading files
                            for article in run.articles:
                                if article["index"] == index:
                                    article["cost_usd"] = cost
                            self.emit(run, f"Article {index} of {run.requested}: model cost so far ${cost:.2f}")

                await asyncio.gather(*(one(i) for i in indexes))

            if run.articles:
                run.status = "done"
                failed = len(run.failures)
                if failed:
                    run.error = f"{failed} of {run.requested} articles failed; the others are ready. Use Retry to resume them."
                self.emit(run, "Run complete" + (f" ({len(run.articles)} ready, {failed} failed)" if failed else ""))
                self._sweep_publishing(run)
            else:
                run.status = "failed"
                run.error = (run.failures[0]["error"] if len(run.failures) == 1
                             else f"All {run.requested} articles failed. First error: {run.failures[0]['error']}")
                self.emit(run, f"Run failed: {run.error}", level="error")
        except asyncio.CancelledError:
            run.status = "cancelled"
            self.emit(run, "Run cancelled", level="warn")
        except LoginError as exc:
            run.status = "failed"
            run.error = self._redact(run, exc.message)
            self.emit(run, f"Sign-in failed: {run.error}", level="error")
        except Exception as exc:  # noqa: BLE001 - surface any failure to the UI
            run.status = "failed"
            run.error = self._redact(run, f"{type(exc).__name__}: {exc}")
            self.emit(run, f"Run failed: {run.error}", level="error")
        finally:
            run._pool = None
            run.finished_at = _now()
            run.progress = {**run.progress, "stage": None}
            for item in (run.progress.get("articles") or {}).values():
                if item.get("status") in ("queued", "running"):
                    item["status"] = run.status if run.status in ("cancelled", "failed") else "failed"
            run._secrets.clear()
            run._usernames = []
            self.active_ids.discard(run.id)
            self._state_changed(run)
