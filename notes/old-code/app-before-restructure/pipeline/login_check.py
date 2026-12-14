"""One-off "does the login work?" check, used by the Test login button.

Signs in with the supplied test account, captures what the pipeline sees,
and reports the outcome. The screenshot is written to STATE_DIR/login-check/
(replaced on every check) and is only served to the local operator.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from ..config import Settings
from .browser import BrowserFactory, LoginError, scrub
from .credentials import Credentials


@dataclass
class LoginCheckResult:
    ok: bool
    code: str | None
    message: str
    screenshot: Path | None


def check_dir(settings: Settings) -> Path:
    return settings.state_dir / "login-check"


def latest_screenshot(settings: Settings) -> Path | None:
    for name in ("home.png", "failure.png"):
        path = check_dir(settings) / name
        if path.is_file():
            return path
    return None


async def check_login(
    settings: Settings, credentials: Credentials, factory: BrowserFactory
) -> LoginCheckResult:
    out = check_dir(settings)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)

    def emit(*_args, **_kwargs) -> None:  # progress is not shown for a check
        pass

    def failed(exc: LoginError, shot: Path | None) -> LoginCheckResult:
        return LoginCheckResult(False, exc.code, scrub(exc.message, credentials.password), shot)

    try:
        async with factory(settings, credentials, emit) as browser:
            try:
                await browser.login()
            except LoginError as exc:
                shot = out / "failure.png"
                return failed(exc, shot if await browser.failure_screenshot(shot) else None)

            try:
                await browser.open_home()
            except LoginError as exc:
                shot = out / "failure.png"
                return failed(exc, shot if await browser.failure_screenshot(shot) else None)

            shot = out / "home.png"
            await browser.capture(shot, "Workspace home after sign-in")
            return LoginCheckResult(
                True,
                None,
                f"Signed in to {settings.app_host}. The screenshot is what the pipeline sees after sign-in.",
                shot,
            )
    except LoginError as exc:  # the browser itself could not start
        return failed(exc, None)
