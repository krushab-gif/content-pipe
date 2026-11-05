from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, SecretStr, field_validator, model_validator

from .config import Settings, load_settings
from .pipeline.browser import BrowserFactory, LoginError, open_browser
from .pipeline.login_check import check_login, latest_screenshot
from .pipeline import flavours
from .pipeline.stages import STAGES, Credentials
from .pipeline.llm import LLMFactory, open_llm
from .publish.manager import PublishBusy, PublishManager, PublishRejected, destinations
from .runs import RUN_ID_RE, AccountBusy, RetryRejected, RunInProgress, RunManager

STATIC_DIR = Path(__file__).parent / "static"
MAX_TOPICS = 20
MAX_TOPIC_LENGTH = 200


class LoginFields(BaseModel):
    """Which Irys account(s) a run or login check uses.

    `accounts`: usernames picked from the accounts configured in .env (IRYS_USERNAME_n / IRYS_PASSWORD_n); the
    passwords are looked up on the server and never travel through the browser. And/or one typed `username` and
    `password`, held in memory for the run only. At least one of the two; both together is fine (lab)."""
    accounts: list[str] | None = Field(default=None, max_length=50)
    username: str | None = Field(default=None, max_length=256)
    password: SecretStr | None = None

    @field_validator("accounts")
    @classmethod
    def _accounts(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        cleaned = [name.strip() for name in value if name and name.strip()]
        if len(set(cleaned)) != len(cleaned):
            raise ValueError("The same Irys account is listed twice")
        return cleaned

    @field_validator("username")
    @classmethod
    def _username(cls, value: str | None) -> str | None:
        value = (value or "").strip()
        return value or None

    @model_validator(mode="after")
    def _some_source(self) -> "LoginFields":
        picked = bool(self.accounts)
        has_password = bool(self.password and self.password.get_secret_value())
        typed = self.username is not None or has_password
        if typed or not picked:
            if not self.username:
                raise ValueError("Username is required")
            if not has_password:
                raise ValueError("Password is required")
        if picked and self.username and self.username in self.accounts:
            raise ValueError("The typed account is already ticked in the list")
        return self

    def resolve(self, settings: Settings) -> list[Credentials]:
        out = []
        for name in self.accounts or []:
            password = settings.account_password(name)
            if password is None:
                raise HTTPException(422, f"Irys account {name!r} is not configured in the lab .env (IRYS_USERNAME_n / IRYS_PASSWORD_n)")
            out.append(Credentials(username=name, password=password))
        if self.username and self.password:
            out.append(Credentials(username=self.username, password=self.password.get_secret_value()))
        return out


class AddAccountRequest(LoginFields):
    """One more Irys account for a run that is already going (the operator corrected a password)."""
    replaces: str | None = Field(default=None, max_length=256)


class SkipAccountRequest(BaseModel):
    username: str = Field(min_length=1, max_length=256)


class PublishRequest(BaseModel):
    destinations: list[str] = Field(default_factory=list, max_length=8)
    site: str = Field(default="", max_length=200)  # which WordPress site; empty means the default one


class MediumLinkRequest(BaseModel):
    url: str = Field(min_length=1, max_length=500)


class LoginCheckRequest(LoginFields):
    pass


class RunRequest(LoginFields):
    count: int = Field(ge=1)
    topics: list[str] = Field(default_factory=list)
    publish: bool = True  # closing step: each finished article is posted to WordPress.com (lab default)
    sites: list[str] = Field(default_factory=list, max_length=8)  # WordPress sites to spread the run across
    flavour: str = "default"  # sector of the run; one of flavours.KEYS

    @field_validator("flavour")
    @classmethod
    def _flavour(cls, value: str) -> str:
        key = (value or "default").strip()
        if key not in flavours.KEYS:
            raise ValueError("Flavour must be one of: " + ", ".join(flavours.KEYS))
        return key

    @field_validator("topics")
    @classmethod
    def _topics(cls, value: list[str]) -> list[str]:
        cleaned = [line.strip() for line in value if line and line.strip()]
        if len(cleaned) > MAX_TOPICS:
            raise ValueError(f"At most {MAX_TOPICS} suggested topics")
        for line in cleaned:
            if len(line) > MAX_TOPIC_LENGTH:
                raise ValueError(f"Each topic must be {MAX_TOPIC_LENGTH} characters or fewer")
        return cleaned


def create_app(
    settings: Settings | None = None,
    browser_factory: BrowserFactory | None = None,
    llm_factory: LLMFactory | None = None,
    publish_manager_factory=None,
) -> FastAPI:
    settings = settings or load_settings()
    browser_factory = browser_factory or open_browser
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    settings.state_dir.mkdir(parents=True, exist_ok=True)
    manager = RunManager(settings, browser_factory, llm_factory or open_llm)
    publisher = (publish_manager_factory or PublishManager)(settings, llm_factory or open_llm, manager)
    manager.on_article_ready = publisher.enqueue  # a run's closing step: finished article -> WordPress.com queue
    manager.publish_record = publisher.record  # the end-of-run check reads WordPress status through this

    app = FastAPI(title="Irys content pipeline", docs_url=None, redoc_url=None)

    @app.middleware("http")
    async def revalidate_ui(request: Request, call_next):
        """The UI ships inside the image; make browsers revalidate it so a rebuild is picked up at once."""
        response = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-cache"
        return response

    def _run_or_404(run_id: str):
        if not RUN_ID_RE.match(run_id):
            raise HTTPException(404, "Run not found")
        run = manager.get(run_id)
        if not run:
            raise HTTPException(404, "Run not found")
        return run

    def _article_file(run_id: str, index: int, kind: str) -> Path:
        run = _run_or_404(run_id)
        article = next((a for a in run.articles if a["index"] == index), None)
        name = article.get(kind) if article else None
        if not name:
            raise HTTPException(404, "File not available")
        path = (settings.output_dir / run.id / name).resolve()
        if settings.output_dir.resolve() not in path.parents or not path.is_file():
            raise HTTPException(404, "File not available")
        return path

    # ---------- API ----------

    @app.get("/api/status")
    def status():
        problems = settings.problems()
        active = manager.active()
        return {
            "config": {
                "ok": not problems,
                "problems": problems,
                "app_host": settings.app_host,
                "max_articles": settings.max_articles_per_run,
                "accounts": list(settings.account_usernames),  # usernames only; passwords never leave the server
                "account_warnings": list(settings.irys_account_warnings),
                "chats_per_account": settings.chats_per_account,
                "max_parallel_articles": settings.max_parallel_articles,  # 0 = automatic (accounts x demos + 2)
            },
            "stages": [{"key": key, "label": label} for key, label in STAGES],
            "flavours": flavours.describe(),
            "active_run": active.id if active else None,
            "active_runs": [run.id for run in manager.active_runs()],
            "can_start": manager.can_start(),
        }

    def run_slots_full() -> HTTPException:
        n = settings.max_parallel_runs
        return HTTPException(409, "A run is already in progress" if n <= 1 else f"Already running {n} runs at once; wait for one to finish")

    @app.post("/api/login-check")
    async def login_check(body: LoginCheckRequest):
        problems = settings.problems(require_api_key=False)
        if problems:
            raise HTTPException(503, "Configuration incomplete: " + "; ".join(problems))
        accounts = body.resolve(settings)
        if len(accounts) != 1:
            raise HTTPException(422, "Test one Irys account per call")
        if not manager.try_begin_check():
            raise run_slots_full()
        try:
            result = await check_login(settings, accounts[0], browser_factory)
        finally:
            manager.end_check()
        return {
            "ok": result.ok,
            "code": result.code,
            "message": result.message,
            "screenshot": f"/api/login-check/screenshot?t={time.time_ns()}" if result.screenshot else None,
        }

    @app.get("/api/login-check/screenshot")
    def login_check_screenshot():
        path = latest_screenshot(settings)
        if not path:
            raise HTTPException(404, "No login check screenshot")
        return FileResponse(path, media_type="image/png", headers={"Cache-Control": "no-store"})

    @app.get("/api/runs")
    def list_runs():
        return [run.summary() for run in manager.list()]

    @app.post("/api/runs", status_code=201)
    async def start_run(body: RunRequest):
        problems = settings.problems()
        if problems:
            raise HTTPException(503, "Configuration incomplete: " + "; ".join(problems))
        if body.count > settings.max_articles_per_run:
            raise HTTPException(
                422, f"Number of articles is capped at {settings.max_articles_per_run} per run"
            )
        # The run may only name sites the lab is configured for; with none named it falls back to the first.
        known = settings.wpcom_sites or ((settings.wpcom_site,) if settings.wpcom_site else ())
        chosen = [site for site in body.sites if site in known] or list(known[:1])
        try:
            run = manager.start(body.resolve(settings), body.count, body.topics, auto_publish=body.publish, sites=chosen,
                                flavour=body.flavour)
        except RunInProgress:
            raise run_slots_full()
        except AccountBusy as exc:
            raise HTTPException(409, str(exc) or "That Irys account already has a run going. Use a different account or wait for it to finish.")
        return run.summary()

    @app.post("/api/runs/{run_id}/publish-remaining", status_code=202)
    async def publish_remaining(run_id: str):
        """Queue every finished article that is not on WordPress.com yet (lab)."""
        _run_or_404(run_id)
        try:
            return {"queued": publisher.publish_remaining(run_id)}
        except PublishRejected as exc:
            raise HTTPException(422, str(exc))

    @app.post("/api/runs/{run_id}/retry", status_code=202)
    async def retry_run(run_id: str, body: LoginFields):
        """Re-run a finished run's failed articles; each resumes after its last saved stage."""
        _run_or_404(run_id)
        problems = settings.problems()
        if problems:
            raise HTTPException(503, "Configuration incomplete: " + "; ".join(problems))
        try:
            return manager.retry(run_id, body.resolve(settings)).summary()
        except RunInProgress:
            raise run_slots_full()
        except AccountBusy as exc:
            raise HTTPException(409, str(exc) or "That Irys account already has a run going. Use a different account or wait for it to finish.")
        except RetryRejected as exc:
            raise HTTPException(422, str(exc))

    @app.post("/api/runs/{run_id}/accounts")
    async def add_account(run_id: str, body: AddAccountRequest):
        """Sign in to one more account mid-run. A refusal comes back as ok=false, not an error, so the
        operator can correct the password and try again without losing the run."""
        _run_or_404(run_id)
        accounts = body.resolve(settings)
        if len(accounts) != 1:
            raise HTTPException(422, "Add one Irys account at a time")
        try:
            run = await manager.add_account(run_id, accounts[0], replaces=body.replaces)
        except AccountBusy as exc:
            raise HTTPException(409, str(exc) or "That Irys account already has a run going.")
        except RetryRejected as exc:
            raise HTTPException(422, str(exc))
        except LoginError as exc:
            return {"ok": False, "message": exc.message, "run": manager.get(run_id).summary()}
        return {"ok": True, "message": f"{accounts[0].username} joined the run.", "run": run.summary()}

    @app.post("/api/runs/{run_id}/accounts/skip")
    def skip_account(run_id: str, body: SkipAccountRequest):
        _run_or_404(run_id)
        try:
            return manager.skip_account(run_id, body.username).summary()
        except RetryRejected as exc:
            raise HTTPException(422, str(exc))

    @app.get("/api/publish/destinations")
    def publish_destinations():
        return destinations(settings)

    @app.get("/api/runs/{run_id}/articles/{index}/publish")
    def publish_status(run_id: str, index: int):
        _run_or_404(run_id)
        return publisher.record(run_id, index)

    @app.post("/api/runs/{run_id}/articles/{index}/publish", status_code=202)
    async def publish_article(run_id: str, index: int, body: PublishRequest):
        _run_or_404(run_id)
        try:
            return publisher.start(run_id, index, body.destinations, body.site)
        except PublishBusy:
            raise HTTPException(409, "Another publish job is in progress; try again in a moment")
        except PublishRejected as exc:
            raise HTTPException(422, str(exc))

    @app.post("/api/runs/{run_id}/articles/{index}/publish/medium")
    def record_medium(run_id: str, index: int, body: MediumLinkRequest):
        _run_or_404(run_id)
        try:
            return publisher.record_medium(run_id, index, body.url)
        except PublishRejected as exc:
            raise HTTPException(422, str(exc))

    @app.get("/api/runs/{run_id}")
    def get_run(run_id: str):
        return _run_or_404(run_id).summary()

    @app.post("/api/runs/{run_id}/cancel")
    async def cancel_run(run_id: str):
        _run_or_404(run_id)
        if not manager.cancel(run_id):
            raise HTTPException(409, "Run is not active")
        return {"ok": True}

    @app.post("/api/runs/{run_id}/pause")
    async def pause_run(run_id: str):
        _run_or_404(run_id)
        if not manager.set_paused(run_id, True):
            raise HTTPException(409, "Run is not active, or is already paused")
        return {"ok": True, "paused": True}

    @app.post("/api/runs/{run_id}/resume")
    async def resume_run(run_id: str):
        _run_or_404(run_id)
        if not manager.set_paused(run_id, False):
            raise HTTPException(409, "Run is not active, or is not paused")
        return {"ok": True, "paused": False}

    @app.get("/api/runs/{run_id}/events")
    async def run_events(run_id: str, request: Request, after: int = 0):
        run = _run_or_404(run_id)

        async def stream():
            cursor = max(after, 0)
            while True:
                while cursor < len(run.events):
                    yield f"id: {cursor + 1}\ndata: {json.dumps(run.events[cursor])}\n\n"
                    cursor += 1
                if run.finished and cursor >= len(run.events):
                    yield "event: end\ndata: {}\n\n"
                    return
                if await request.is_disconnected():
                    return
                await asyncio.sleep(0.25)

        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.get("/api/runs/{run_id}/articles/{index}/docx")
    def download_docx(run_id: str, index: int):
        path = _article_file(run_id, index, "docx")
        return FileResponse(
            path,
            filename=f"{run_id}-{path.name}",
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    @app.get("/api/runs/{run_id}/articles/{index}/pdf")
    def preview_pdf(run_id: str, index: int):
        path = _article_file(run_id, index, "pdf")
        return FileResponse(
            path,
            media_type="application/pdf",
            headers={"Content-Disposition": f'inline; filename="{run_id}-{path.name}"'},
        )

    @app.get("/api/runs/{run_id}/articles/{index}/pages/{page}")
    def preview_page(run_id: str, index: int, page: int):
        run = _run_or_404(run_id)
        article = next((a for a in run.articles if a["index"] == index), None)
        pages = (article or {}).get("pages", [])
        if page < 1 or page > len(pages):
            raise HTTPException(404, "Page not available")
        path = (settings.output_dir / run.id / pages[page - 1]).resolve()
        if settings.output_dir.resolve() not in path.parents or not path.is_file():
            raise HTTPException(404, "Page not available")
        return FileResponse(path, media_type="image/png")

    # ---------- UI ----------

    @app.get("/")
    def index():
        return FileResponse(STATIC_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    return app


# No module-level app: importing this module (tests, scripts) must not load ./output, because
# startup marks any 'running' run as interrupted. Serve with: uvicorn --factory app.main:create_app
