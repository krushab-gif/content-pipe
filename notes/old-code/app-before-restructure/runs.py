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
from .pipeline.browser import BrowserFactory, LoginError, open_browser
from .pipeline.agents import ResearchError
from .pipeline.ledger import Ledger
from .pipeline.demo import DemoError
from .pipeline.llm import LLMError, LLMFactory, open_llm, usage_cost
from .pipeline.stages import (
    ArticleContext,
    ArticleResult,
    Credentials,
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
    account_problems: list[dict[str, Any]] = field(default_factory=list)  # accounts that could not sign in
    accounts_signed_in: int = 0  # accounts this run is actually working with
    _secrets: list[str] = field(default_factory=list, repr=False)
    _pool: Any = field(default=None, repr=False)  # live lanes while the run is going, so an account can join late
    _usernames: list[str] = field(default_factory=list, repr=False)  # in memory only, to keep two runs off one account
    _task: asyncio.Task | None = field(default=None, repr=False)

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
            "account_problems": self.account_problems,
            "accounts_signed_in": self.accounts_signed_in,
        }


@dataclass
class _Lane:
    """One signed-in Irys account inside a run: the browser plus the per-account locks the demo stage needs."""

    number: int
    credentials: Credentials = field(repr=False)
    browser: Any = field(repr=False)
    compose_lock: asyncio.Lock = field(repr=False)
    demo_slots: asyncio.Semaphore = field(repr=False)
    active: int = 0      # articles using this account right now
    last_used: int = 0   # claim order, so equally loaded accounts are used in turn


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

    def claim(self) -> _Lane:
        lane = min(self.lanes, key=lambda item: (item.active, item.last_used))
        lane.active += 1
        self._seq += 1
        lane.last_used = self._seq
        return lane

    def release(self, lane: _Lane) -> None:
        lane.active = max(0, lane.active - 1)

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
                demo_slots=asyncio.Semaphore(max(1, self.manager.settings.max_parallel_demos)),
            )  # last_used stays 0: an account that just joined is the next one an article picks
            self.lanes.append(lane)
            self.run.accounts_signed_in = len(self.lanes)
            if credentials.username not in self.run._usernames:
                self.run._usernames.append(credentials.username)
            # more accounts, more articles can be worked on at once (only when the cap is automatic)
            if self.limit is not None and self.manager.settings.max_parallel_articles == 0:
                for _ in range(max(1, self.manager.settings.max_parallel_demos)):
                    self.limit.release()
            self.manager.emit(self.run, f"{credentials.username} joined the run; articles still queued will use it")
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
        self._load_from_disk()

    # ---------- persistence ----------

    def _run_dir(self, run_id: str) -> Path:
        return self.settings.output_dir / run_id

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
                    account_problems=data.get("account_problems", []),
                    accounts_signed_in=int(data.get("accounts_signed_in", 0) or 0),
                )
            except (KeyError, ValueError, OSError):
                continue
            if not RUN_ID_RE.match(run.id):
                continue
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
              auto_publish: bool = False) -> Run:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        run = Run(
            id=f"{stamp}-{secrets.token_hex(2)}",
            created_at=_now(),
            requested=count,
            topics=topics,
            auto_publish=auto_publish,
        )
        accounts = _as_accounts(accounts)
        self._claim(run, accounts)
        self._run_dir(run.id).mkdir(parents=True, exist_ok=True)
        self.runs[run.id] = run
        self._save(run)
        self.emit(run, f"Run started: {count} article(s) requested"
                  + (f", Irys demos split across {len(accounts)} accounts" if len(accounts) > 1 else "")
                  + (", each article goes to WordPress.com when ready" if auto_publish else ""), stage=None)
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

    def _publish_when_ready(self, run: Run, index: int) -> None:
        if not run.auto_publish or self.on_article_ready is None:
            return
        try:
            self.on_article_ready(run.id, index)
        except Exception as exc:  # noqa: BLE001 - publishing must never fail the article itself
            self.emit(run, f"Article {index}: could not queue for WordPress.com ({type(exc).__name__}: {exc})", level="warn")

    def cancel(self, run_id: str) -> bool:
        run = self.runs.get(run_id)
        if not run or run.finished or not run._task:
            return False
        run._task.cancel()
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

    def _set_article(self, run: Run, index: int, **fields: Any) -> None:
        articles = run.progress.setdefault("articles", {})
        articles[str(index)] = {**articles.get(str(index), {}), **fields}
        self._state_changed(run)

    def _save_usage(self, run: Run, index: int, llm: Any) -> float | None:
        """Adds this attempt's token usage to output/<run>/work/article-NN-usage.json and returns the total cost so far."""
        usage = getattr(llm, "usage", None)
        if usage is None:
            return None
        path = self._run_dir(run.id) / "work" / f"article-{index:02d}-usage.json"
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
            run.progress = {"stage": "signin", "articles": {}}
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
                        demo_slots=asyncio.Semaphore(max(1, self.settings.max_parallel_demos)),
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

                # Every article runs as its own task with its own research, browser tab and Irys chat.
                # Focus jurisdictions (and practice areas) are planned up front so parallel research does not collide.
                # Articles other runs still have in flight: this run's rotation continues after them, so two
                # accounts do not research the same jurisdiction and practice area at the same time.
                in_flight = sum(other.unfinished() for other in self.active_runs() if other.id != run.id)
                plan = dict(zip(indexes, Ledger(self.settings.state_dir).plan_focus(len(indexes), skip=in_flight)))
                if in_flight:
                    self.emit(run, f"Another run has {in_flight} article(s) in flight; this run's topics continue after them")
                previous = run.progress.get("articles") or {}
                run.progress = {"stage": None, "articles": {
                    str(i): (previous.get(str(i)) if i not in indexes and str(i) in previous else {"stage": None, "status": "queued"})
                    for i in range(1, run.requested + 1)}}
                self._state_changed(run)
                limit = asyncio.Semaphore(self.settings.article_parallelism(len(lanes)))
                if len(indexes) > 1:
                    self.emit(run, f"Generating {len(indexes)} articles in parallel (up to {limit._value} at a time)")
                # Articles are dealt to the accounts in order: 1 -> account 1, 2 -> account 2, 3 -> account 1, ...
                # The account is chosen as each article starts, so one that joins later takes the next articles.
                pool = _LanePool(self, run, stack, emit, lanes, next_number=len(accounts) + 1)
                pool.limit = limit
                run._pool = pool

                async def one(index: int) -> None:
                    async with limit:
                        self._set_article(run, index, status="running", error=None)
                        tab = None
                        lane = pool.claim()
                        # each article has its own model client: its own conversation state and its own cost tally
                        llm = self.llm_factory(self.settings, emit)
                        try:
                            if len(pool.lanes) > 1 or run.account_problems:
                                self.emit(run, f"Article {index} of {run.requested}: "
                                               f"Irys demo on account {lane.number} of {pool.next_number - 1}")
                            tab = await lane.browser.open_tab()

                            def set_stage(key: str, _index: int = index) -> None:
                                self._set_article(run, _index, stage=key)

                            focus, area = plan[index]
                            ctx = ArticleContext(
                                settings=self.settings,
                                credentials=lane.credentials,
                                run_dir=self._run_dir(run.id),
                                index=index,
                                total=run.requested,
                                suggested_topic=run.topics[index - 1] if index <= len(run.topics) else None,
                                emit=emit,
                                set_stage=set_stage,
                                browser=tab,
                                llm=llm,
                                covered=covered,
                                focus=focus,
                                area=area,
                                compose_lock=lane.compose_lock,
                                demo_slots=lane.demo_slots,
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
                            pool.release(lane)
                            if tab is not None:
                                await tab.close_tab()
                            cost = self._save_usage(run, index, llm)
                            if cost is not None:
                                self.emit(run, f"Article {index} of {run.requested}: model cost so far ${cost:.2f}")

                await asyncio.gather(*(one(i) for i in indexes))

            if run.articles:
                run.status = "done"
                failed = len(run.failures)
                if failed:
                    run.error = f"{failed} of {run.requested} articles failed; the others are ready. Use Retry to resume them."
                self.emit(run, "Run complete" + (f" ({len(run.articles)} ready, {failed} failed)" if failed else ""))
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
