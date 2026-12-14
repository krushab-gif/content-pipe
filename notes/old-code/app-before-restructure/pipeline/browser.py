"""Browser session for the Irys web app.

Responsibilities:
  - sign in with the test account (email first, then password), and say
    precisely why when that is not possible
  - capture screenshots with configurable blurring of private areas
  - never let the password reach a log line, an error message or a screenshot

The login is deliberately tolerant. The sign-in page is email-first, and what
follows the Continue button may be a password field, an emailed code or link,
a CAPTCHA, or a redirect to another identity provider. Only the first can be
automated; the others are detected and reported, never worked around.
"""

from __future__ import annotations

import asyncio
import copy
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncContextManager, Callable, Protocol
from urllib.parse import urlparse

from playwright.async_api import (
    Error as PlaywrightError,
    Locator,
    Page,
    TimeoutError as PlaywrightTimeout,
    async_playwright,
)

from ..config import Settings
from .credentials import Credentials

Emit = Callable[..., None]

BLUR_PX = 9  # screenshot privacy: matching elements are blurred, not boxed, so the UI still looks natural
BLUR_STYLE_ID = "__pipeline_blur"
VIEWPORT = {"width": 1440, "height": 900}

EMAIL_FIELD = 'input[type="email"], input[name="email" i], input[autocomplete="username"]'
PASSWORD_FIELD = 'input[type="password"]:visible'
CONTINUE_BUTTON = re.compile(r"^\s*(continue|next)\s*$", re.I)
SUBMIT_BUTTON = re.compile(r"^\s*(sign in|log in|login|continue|submit)\s*$", re.I)

EMAILED_CODE = re.compile(
    r"(check your (e-?mail|inbox)|verification code|one-time (code|password)|magic link|"
    r"sign-?in link|we(?:'|’)?ve sent|enter the (6|six)[- ]digit|enter the code)",
    re.I,
)
REJECTED = re.compile(
    r"(invalid|incorrect|wrong (e-?mail|password)|does not match|doesn(?:'|’)?t match|"
    r"not recognized|authentication failed|try again)",
    re.I,
)
CAPTCHA_FRAME = re.compile(r"(recaptcha|hcaptcha|turnstile|challenges\.cloudflare)", re.I)
MAIN_TEXT_JS = """() => {
  const vw = window.innerWidth, vh = window.innerHeight;
  const skip = el => el.closest('nav, aside, [role=navigation], [role=complementary], [aria-hidden=true]');
  let best = null, bestArea = 0;
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (!/(auto|scroll)/.test(cs.overflowY) || el.scrollHeight <= el.clientHeight + 20) continue;
    if (skip(el) || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    const w = Math.max(0, Math.min(r.right, vw) - Math.max(r.left, 0));
    const h = Math.max(0, Math.min(r.bottom, vh) - Math.max(r.top, 0));
    if (w < 300 || h < 200 || (r.left + r.right) / 2 < vw / 3) continue;
    if (w * h > bestArea) { best = el; bestArea = w * h; }
  }
  const root = best || document.querySelector('main') || document.body;
  return root.innerText || '';
}"""
# The Irys conversation marks every message with data-role="user|assistant" and data-message-id.
# Older messages are collapsed with content-visibility:auto (innerText is empty, textContent loses
# line breaks), so each message is cloned into a visible off-screen box and read there.
CONVERSATION_JS = """() => {
  const ms = [...document.querySelectorAll('[data-message-id][data-role]')]
    .filter(m => !m.parentElement.closest('[data-message-id]'))
    .filter((m, i, all) => all.findIndex(o => o.dataset.messageId === m.dataset.messageId) === i);
  if (!ms.length) return null;
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;left:-20000px;top:0;width:1000px;visibility:visible';
  document.body.appendChild(box);
  const out = ms.map(m => {
    const c = m.cloneNode(true);
    [c, ...c.querySelectorAll('*')].forEach(e => { e.style.contentVisibility = 'visible'; });
    c.style.height = 'auto';
    box.appendChild(c);
    const text = c.innerText;
    box.removeChild(c);
    return {role: m.dataset.role, text};
  });
  box.remove();
  return out;
}"""
IRYS_DONE = re.compile(r"^\s*Reasoning complete\s*\n\s*Worked through (\d+) tasks?\.?\s*\n\s*(\d+:\d{2})", re.M)
RETRYABLE_LOGIN = {"timeout", "browser_error"}
FIRST_LOAD_MS = 90_000
AUTH_PATHS = ("/login", "/signup", "/sign-in", "/signin", "/register")


class LoginError(Exception):
    """A sign-in problem with a stable `code` and a message written for the operator."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class ActionError(Exception):
    """A browser action failed. The message is safe to show to the demo agent."""


@dataclass(frozen=True)
class Capture:
    path: Path
    description: str
    url: str  # query string and fragment removed
    taken_at: str


class BrowserSession(Protocol):
    async def login(self) -> None: ...
    async def open_home(self) -> None: ...
    async def capture(self, path: Path, description: str) -> Capture: ...
    async def capture_signup(self, path: Path) -> Capture: ...
    async def open_tab(self) -> "BrowserSession": ...
    async def close_tab(self) -> None: ...
    async def failure_screenshot(self, path: Path) -> bool: ...

    # Actions used by the demo agent. Coordinates are CSS pixels in a 1440x900 viewport.
    async def view(self) -> bytes: ...
    async def click(self, x: int, y: int) -> None: ...
    async def type_text(self, text: str) -> None: ...
    async def press(self, key: str) -> None: ...
    async def scroll(self, dy: int) -> None: ...
    async def upload(self, paths: list[Path]) -> str: ...
    async def page_text(self) -> str: ...
    async def wait(self, seconds: float) -> None: ...
    async def wait_for_irys(self, timeout_s: float) -> str: ...
    async def ensure_in_app(self) -> str | None: ...
    async def in_chat(self) -> bool: ...


BrowserFactory = Callable[[Settings, Credentials, Emit], AsyncContextManager[BrowserSession]]


def scrub(text: str, secret: str) -> str:
    return text.replace(secret, "[hidden]") if secret else text


class PlaywrightSession:
    def __init__(self, settings: Settings, credentials: Credentials, emit: Emit):
        self.settings = settings
        self._credentials = credentials
        self.emit = emit
        self._timeout_ms = int(settings.browser_timeout_s * 1000)
        self._pw = None
        self._browser = None
        self._context = None
        self.page: Page | None = None
        self._chooser = None  # a file chooser the page opened and nobody has answered yet

    # ---------- lifecycle ----------

    async def __aenter__(self) -> "PlaywrightSession":
        try:
            self._pw = await async_playwright().start()
            self._browser = await self._pw.chromium.launch(
                headless=self.settings.browser_headless,
                args=["--disable-dev-shm-usage"],  # Docker's default /dev/shm is tiny
            )
            self._context = await self._browser.new_context(
                viewport=VIEWPORT,
                device_scale_factor=2,
                locale="en-US",
                accept_downloads=False,
            )
            self.page = await self._context.new_page()
            self.page.set_default_timeout(self._timeout_ms)
            self.page.on("filechooser", lambda chooser: setattr(self, "_chooser", chooser))
        except PlaywrightError as exc:
            await self.__aexit__(None, None, None)
            raise LoginError(
                "browser_unavailable",
                "The browser could not start: " + self._clean(exc),
            ) from None
        return self

    async def __aexit__(self, *_exc) -> bool:
        for closer in (
            getattr(self._context, "close", None),
            getattr(self._browser, "close", None),
            getattr(self._pw, "stop", None),
        ):
            if closer:
                try:
                    await closer()
                except Exception:  # noqa: BLE001 - best effort during teardown
                    pass
        self._context = self._browser = self._pw = self.page = None
        return False

    # ---------- helpers ----------

    def _clean(self, exc: BaseException) -> str:
        """First line only (Playwright's call log can echo typed values), scrubbed."""
        first = (str(exc).strip().splitlines() or [""])[0]
        return scrub(first, self._credentials.password)

    @property
    def _app_host(self) -> str:
        return urlparse(self.settings.app_url).netloc

    def _safe_url(self, url: str) -> str:
        parts = urlparse(url)
        return f"{parts.scheme}://{parts.netloc}{parts.path}"

    async def _settle(self) -> None:
        assert self.page
        try:
            await self.page.wait_for_load_state("networkidle", timeout=8000)
        except PlaywrightTimeout:
            pass
        await self.page.wait_for_timeout(400)

    async def _body_text(self) -> str:
        assert self.page
        try:
            return await self.page.inner_text("body", timeout=2000)
        except PlaywrightError:
            return ""  # mid-navigation; the next poll will see the new page

    async def _has_captcha(self) -> bool:
        assert self.page
        for frame in self.page.frames:
            if CAPTCHA_FRAME.search(frame.url or ""):
                return True
        try:
            src_list = await self.page.eval_on_selector_all(
                "iframe", "els => els.map(e => (e.src || '') + ' ' + (e.title || ''))"
            )
        except PlaywrightError:
            return False
        return any(CAPTCHA_FRAME.search(item) for item in src_list)

    def _left_app(self) -> bool:
        assert self.page
        return urlparse(self.page.url).netloc != self._app_host

    async def _authenticated(self) -> bool:
        assert self.page
        url = urlparse(self.page.url)
        if url.netloc != self._app_host:
            return False
        if url.path.lower().startswith(AUTH_PATHS):
            return False
        return await self.page.locator(PASSWORD_FIELD).count() == 0

    def _sso_error(self) -> LoginError:
        assert self.page
        host = urlparse(self.page.url).netloc or "another site"
        return LoginError(
            "sso_redirect",
            f"Irys sent this email to another sign-in provider ({host}). "
            "Use a test account that signs in with a password.",
        )

    async def _fill_verified(self, locator: Locator, value: str, *, secret: bool) -> None:
        """Fill and confirm the value stuck. Next.js forms can drop input typed before hydration."""
        for _ in range(3):
            await locator.click()
            await locator.fill(value)
            current = await locator.input_value()
            if (len(current) == len(value)) if secret else (current == value):
                return
            await self.page.wait_for_timeout(400)  # type: ignore[union-attr]
        raise LoginError("timeout", "The sign-in form did not accept the typed value.")

    async def _click_when_accepted(self, box: Locator, value: str, button: Locator, *, secret: bool, what: str) -> None:
        """Click a submit button only once the form holds our value and the button is enabled.

        A slow page can finish hydrating after we type, wiping the field and leaving the button disabled
        (seen on the real sign-in page). Re-check, re-fill if needed, and retry with short waits instead of one
        long blocked click."""
        assert self.page
        for _ in range(4):
            current = await box.input_value()
            if not ((len(current) == len(value)) if secret else (current == value)):
                await self._fill_verified(box, value, secret=secret)
            try:
                await button.click(timeout=5000)  # waits for the button to be enabled
                return
            except PlaywrightTimeout:
                await self.page.wait_for_timeout(1000)
        raise LoginError(
            "timeout",
            f"The {what} button stayed disabled: the sign-in page did not keep the typed {what.lower()} value. "
            "The site may be slow right now; try again.",
        )

    # ---------- sign-in ----------

    async def login(self) -> None:
        """Sign in. A slow or flaky page (timeout, browser error) gets one more full attempt; definite answers
        (wrong password, emailed code, CAPTCHA, SSO) fail at once, as before."""
        for attempt in (1, 2):
            try:
                await self._login()
                return
            except LoginError as exc:
                if attempt == 2 or exc.code not in RETRYABLE_LOGIN:
                    raise
            except PlaywrightError as exc:
                code = "timeout" if isinstance(exc, PlaywrightTimeout) else "browser_error"
                if attempt == 2:
                    raise LoginError(code, "Sign-in did not complete: " + self._clean(exc)) from None
            self.emit("The sign-in page was slow or failed to load; trying once more", level="warn")
            await asyncio.sleep(5)

    async def _login(self) -> None:
        page = self.page
        assert page
        deadline_s = self.settings.browser_timeout_s

        self.emit(f"Opening {self._app_host}")
        # the first load of the app can be slow (75 s seen on 2026-10-15); allow more than the per-action timeout
        await page.goto(self.settings.app_url, wait_until="domcontentloaded", timeout=max(self._timeout_ms, FIRST_LOAD_MS))
        await self._settle()

        if await self._authenticated():
            return

        email_box = page.locator(EMAIL_FIELD).first
        try:
            await email_box.wait_for(state="visible", timeout=self._timeout_ms)
        except PlaywrightTimeout:
            raise LoginError(
                "no_email_field",
                "The sign-in page has no email field the pipeline recognises. "
                "The page may have changed.",
            ) from None
        await self._fill_verified(email_box, self._credentials.username, secret=False)

        password_box = page.locator(PASSWORD_FIELD).first
        if await password_box.count() == 0:
            self.emit("Submitting email")
            await self._click_when_accepted(email_box, self._credentials.username,
                                            page.get_by_role("button", name=CONTINUE_BUTTON).first, secret=False, what="Continue")
            password_box = await self._wait_for_password_step(deadline_s)

        if password_box is not None:
            self.emit("Submitting password")
            await self._fill_verified(password_box, self._credentials.password, secret=True)
            submit = page.get_by_role("button", name=SUBMIT_BUTTON)
            if await submit.count():
                await self._click_when_accepted(password_box, self._credentials.password, submit.first, secret=True, what="Sign in")
            else:
                await password_box.press("Enter")

        await self._wait_for_signed_in(deadline_s)
        await self._settle()
        self.emit("Signed in")

    async def _wait_for_password_step(self, deadline_s: float) -> Locator | None:
        assert self.page
        end = time.monotonic() + deadline_s
        while time.monotonic() < end:
            password_box = self.page.locator(PASSWORD_FIELD).first
            if await password_box.count():
                return password_box
            if self._left_app():
                raise self._sso_error()
            if await self._authenticated():
                return None
            if EMAILED_CODE.search(await self._body_text()):
                raise LoginError(
                    "needs_email_code",
                    "Irys asked for an emailed code or link instead of a password. "
                    "The pipeline cannot receive email, so this account cannot be used unattended.",
                )
            if await self._has_captcha():
                raise LoginError(
                    "captcha",
                    "Irys showed a CAPTCHA. The pipeline does not attempt to solve CAPTCHAs.",
                )
            await asyncio.sleep(0.25)
        raise LoginError(
            "no_password_step",
            "After the email step, no password field appeared. The account may use Google or SSO "
            "sign-in only. Use a test account that signs in with a password.",
        )

    async def _wait_for_signed_in(self, deadline_s: float) -> None:
        assert self.page
        end = time.monotonic() + deadline_s
        while time.monotonic() < end:
            if await self._authenticated():
                return
            on_login_page = (
                not self._left_app()
                and urlparse(self.page.url).path.lower().startswith(AUTH_PATHS)
            )
            if on_login_page:
                if REJECTED.search(await self._body_text()):
                    raise LoginError("rejected", "Irys rejected the email or password.")
                if await self._has_captcha():
                    raise LoginError(
                        "captcha",
                        "Irys showed a CAPTCHA. The pipeline does not attempt to solve CAPTCHAs.",
                    )
            await asyncio.sleep(0.25)
        raise LoginError(
            "timeout",
            f"Sign-in could not be confirmed within {int(deadline_s)} seconds.",
        )

    # ---------- navigation and capture ----------

    async def open_home(self) -> None:
        assert self.page
        try:
            await self.page.goto(self.settings.app_url, wait_until="domcontentloaded")
            await self._settle()
        except PlaywrightError as exc:
            raise LoginError("browser_error", "Could not open the workspace: " + self._clean(exc)) from None
        if not await self._authenticated():
            raise LoginError("rejected", "The session ended: the workspace redirected back to sign-in.")

    async def _shot(self, **kwargs) -> bytes:
        """Screenshot with every SCREENSHOT_MASK_SELECTORS match blurred for just this capture."""
        assert self.page
        selectors = [sel for sel in self.settings.screenshot_mask_selectors if sel.strip()]
        if not selectors:
            return await self.page.screenshot(animations="disabled", **kwargs)
        css = ", ".join(selectors) + f" {{ filter: blur({BLUR_PX}px) !important; }}"
        await self.page.evaluate(
            "([id, css]) => { const s = document.createElement('style'); s.id = id; s.textContent = css; document.head.appendChild(s); }",
            [BLUR_STYLE_ID, css],
        )
        try:
            await self.page.wait_for_timeout(120)  # let the filter paint
            return await self.page.screenshot(animations="disabled", **kwargs)
        finally:
            await self.page.evaluate("(id) => document.getElementById(id)?.remove()", BLUR_STYLE_ID)

    async def open_tab(self) -> "PlaywrightSession":
        """A new page in the same signed-in browser context, for one article running in parallel with others.
        It shares the session cookies but has its own page, file chooser and Irys chat."""
        assert self._context
        tab = copy.copy(self)
        tab._is_tab = True
        tab._chooser = None
        try:
            tab.page = await self._context.new_page()
        except PlaywrightError as exc:
            raise LoginError("browser_error", "Could not open a browser tab: " + self._clean(exc)) from None
        tab.page.set_default_timeout(self._timeout_ms)
        tab.page.on("filechooser", lambda chooser: setattr(tab, "_chooser", chooser))
        return tab

    async def close_tab(self) -> None:
        if getattr(self, "_is_tab", False) and self.page:
            try:
                await self.page.close()
            except PlaywrightError:
                pass

    async def capture_signup(self, path: Path) -> Capture:
        """Screenshot of the public sign-up page, the reader's first step. Taken in a separate, signed-out context:
        the signed-in session would be sent to the workspace instead of the sign-up form."""
        assert self._browser
        url = self.settings.app_url.rstrip("/") + "/signup"
        context = await self._browser.new_context(viewport=VIEWPORT, device_scale_factor=2, locale="en-US", accept_downloads=False)
        try:
            page = await context.new_page()
            page.set_default_timeout(self._timeout_ms)
            await page.goto(url, wait_until="domcontentloaded")
            try:
                await page.wait_for_load_state("networkidle", timeout=8000)
            except PlaywrightTimeout:
                pass
            await page.wait_for_timeout(800)
            if "signup" not in urlparse(page.url).path.lower():
                raise ActionError(f"The sign-up page redirected to {self._safe_url(page.url)} instead of showing the form.")
            heading = ""
            for selector in ("h1", "h2"):
                if await page.locator(selector).count():
                    heading = (await page.locator(selector).first.inner_text()).strip()
                    break
            path.parent.mkdir(parents=True, exist_ok=True)
            await page.screenshot(path=str(path), animations="disabled")
            return Capture(
                path=path,
                description=f"Irys sign-up page" + (f": \"{heading[:80]}\"" if heading else ""),
                url=self._safe_url(page.url),
                taken_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            )
        except PlaywrightError as exc:
            raise ActionError("Could not open the sign-up page: " + self._clean(exc)) from None
        finally:
            await context.close()

    async def capture(self, path: Path, description: str) -> Capture:
        assert self.page
        path.parent.mkdir(parents=True, exist_ok=True)
        await self._shot(path=str(path))
        return Capture(
            path=path,
            description=description,
            url=self._safe_url(self.page.url),
            taken_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )

    # ---------- actions for the demo agent ----------
    # Every failure becomes an ActionError with a scrubbed one-line message, for the same
    # reason as login(): Playwright's own messages echo typed values.

    async def view(self) -> bytes:
        assert self.page
        try:
            return await self._shot(type="jpeg", quality=60, scale="css")
        except PlaywrightError as exc:
            raise ActionError("Could not take a screenshot: " + self._clean(exc)) from None

    async def _act(self, what: str, action) -> None:
        assert self.page
        try:
            await action()
            await self.page.wait_for_timeout(600)
        except PlaywrightError as exc:
            raise ActionError(f"{what} failed: " + self._clean(exc)) from None

    async def click(self, x: int, y: int) -> None:
        assert self.page
        await self._act("click", lambda: self.page.mouse.click(x, y))

    async def type_text(self, text: str) -> None:
        assert self.page
        await self._act("typing", lambda: self.page.keyboard.type(text, delay=5))

    async def press(self, key: str) -> None:
        assert self.page
        await self._act(f"key {key}", lambda: self.page.keyboard.press(key))

    async def scroll(self, dy: int) -> None:
        assert self.page

        async def go():
            await self.page.mouse.move(VIEWPORT["width"] / 2, VIEWPORT["height"] / 2)
            await self.page.mouse.wheel(0, dy)

        await self._act("scroll", go)

    async def upload(self, paths: list[Path]) -> str:
        assert self.page
        files = [str(p) for p in paths]
        try:
            if self._chooser is not None:
                chooser, self._chooser = self._chooser, None
                await chooser.set_files(files)
                return "Files were given to the file dialog you opened."
            inputs = self.page.locator('input[type="file"]')
            if await inputs.count() == 0:
                raise ActionError("No file input is on the page. Click the attach (paperclip) button first, then call upload again.")
            await inputs.first.set_input_files(files)
            return "Files were set on the page's file input."
        except PlaywrightError as exc:
            raise ActionError("upload failed: " + self._clean(exc)) from None
        finally:
            await self.page.wait_for_timeout(1500)

    async def page_text(self) -> str:
        """Text of the main content pane (the conversation), not the whole body.

        The Irys Workbench keeps a long conversation-history sidebar in the DOM even when it is
        collapsed, so body text is mostly sidebar. Pick the largest visible scrollable region that is
        not a nav/aside and sits right of the left third of the viewport; fall back to <main>, then body.
        """
        assert self.page
        text = ""
        try:
            messages = await self.page.evaluate(CONVERSATION_JS)
            if messages:
                label = {"user": "PROMPT SENT", "assistant": "IRYS ANSWER"}
                text = "\n\n".join(f"===== {label.get(m['role'], m['role'])} {i} =====\n{m['text'].strip()}"
                                    for i, m in enumerate(messages, 1))
            else:
                text = await self.page.evaluate(MAIN_TEXT_JS)
        except PlaywrightError:
            text = ""
        return scrub(text or await self._body_text(), self._credentials.password)

    async def wait_for_irys(self, timeout_s: float) -> str:
        """Wait until the newest assistant message shows Irys's completion marker, or timeout."""
        assert self.page
        deadline = time.monotonic() + max(1.0, min(timeout_s, 90.0))
        while True:
            try:
                messages = await self.page.evaluate(CONVERSATION_JS) or []
            except PlaywrightError:
                messages = []
            last = messages[-1] if messages else None
            if last and last["role"] == "assistant":
                done = IRYS_DONE.search(last["text"])
                if done:
                    return f"Irys finished: worked through {done.group(1)} task(s) in {done.group(2)}."
            if time.monotonic() >= deadline:
                state = "still working" if last and last["role"] == "assistant" else "no answer has started yet"
                return f"Not finished yet ({state}). Call wait_for_irys again to keep waiting."
            await self.page.wait_for_timeout(3000)

    async def wait(self, seconds: float) -> None:
        assert self.page
        await self.page.wait_for_timeout(int(max(0.0, min(seconds, 60.0)) * 1000))

    async def in_chat(self) -> bool:
        """True once the page is an Irys conversation (/chat/<id>), i.e. the first prompt has been sent."""
        assert self.page
        return "/chat/" in urlparse(self.page.url).path

    async def ensure_in_app(self) -> str | None:
        """The agent must stay on the app's host. If a link took it elsewhere, bring it back."""
        assert self.page
        if not self._left_app():
            return None
        went_to = urlparse(self.page.url).netloc or "another site"
        try:
            await self.page.go_back(wait_until="domcontentloaded")
            if self._left_app():
                await self.page.goto(self.settings.app_url, wait_until="domcontentloaded")
        except PlaywrightError:
            pass
        return f"The page had navigated to {went_to}, outside Irys. The browser was returned to Irys; do not follow external links."

    async def failure_screenshot(self, path: Path) -> bool:
        """Screenshot of whatever the browser is showing, with password fields emptied first."""
        if not self.page:
            return False
        try:
            await self.page.evaluate(
                "document.querySelectorAll('input[type=password]').forEach(i => { i.value = ''; })"
            )
            path.parent.mkdir(parents=True, exist_ok=True)
            await self.page.screenshot(path=str(path), animations="disabled")
            return True
        except PlaywrightError:
            return False


def open_browser(settings: Settings, credentials: Credentials, emit: Emit) -> PlaywrightSession:
    return PlaywrightSession(settings, credentials, emit)
