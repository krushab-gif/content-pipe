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

Shared page (2026-10-21): one browser page serves every chat of one Irys account. `visit(chat_url)` holds the
page on a chat for the duration of a read or a capture (an asyncio lock, re-entrant for the task that holds it);
chats are told apart by their URL only, never by sidebar position or name. Irys keeps working on an answer when no
page is open on its chat, so the page can cycle over many chats.
"""

from __future__ import annotations

import asyncio
import contextlib
import copy
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncContextManager, AsyncIterator, Callable, Protocol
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
# Run c2d7 (2026-10-21): both follow-up answers ended "Reasoning complete / Worked through N tasks." with NO m:ss line
# (the Word document card came next), so the watcher never saw them finish and waited the full 5 minutes. The time
# is optional now; group(2) is None when Irys does not show it.
IRYS_DONE = re.compile(r"^\s*Reasoning complete\s*\n\s*Worked through (\d+) tasks?\.?(?:\s*\n\s*(\d+:\d{2}))?", re.M)
RETRYABLE_LOGIN = {"timeout", "browser_error"}
# Workbench composer, observed 2026-10-21 (experiments/irys-load/compose_probe.py): the paperclip opens a dialog
# whose own "Upload" button (bottom right, not the "Upload" tab at the top) confirms the files; they then show as
# chips above the prompt box. The mode buttons carry no aria state; the selected one has the text-white class.
ATTACH_BUTTON = "[data-role=attachments-button]"
DIALOG = "[role=dialog]"
DIALOG_CONFIRM_TEXT = re.compile(r"^\s*Upload\s*$")
COMPOSER = "textarea"
SEND_BUTTON = '[aria-label^="Click to enter prompt"]'
MODE_SELECTED_CLASS = "text-white"
MODES = ("Quick", "Standard", "Thorough")
# A chat counts as shown once its messages are in the DOM (the composer alone appears before the messages render).
MESSAGE_SELECTOR = "[data-message-id][data-role]"
# Run 406d (2026-10-23): Irys shipped an announcement ("Irys is simpler now.") whose dialog covered the Workbench,
# so the paperclip could never be clicked and all 50 articles failed with the same 45 s click timeout. Products keep
# announcing themselves, and announcements stack, so the recovery below is about the SHAPE of a dismiss button
# rather than that one release. It runs only after an action has already failed, never as a routine check.
# Run 23e5 (2026-10-23): the announcement is NOT a [role=dialog], so looking only inside dialogs found nothing
# while the screenshot plainly showed it. Two passes now: anything inside a real dialog, then, page-wide, a button
# whose wording only ever belongs to an announcement. "Close"/"OK"/"Done" stay dialog-only, because those words
# also appear in the ordinary interface and must never be clicked by accident.
DISMISS_TEXT = re.compile(r"^\s*(got it!?|dismiss|close|skip( for now)?|not now|maybe later|later|no thanks|okay|ok|done|continue)\s*$", re.I)
ANNOUNCEMENT_TEXT = re.compile(r"^\s*(got it!?|dismiss|skip( for now)?|not now|maybe later|no thanks)\s*$", re.I)
CLOSE_ICON = 'button[aria-label*="lose" i], button[aria-label*="ismiss" i]'
OVERLAY = "[role=dialog], [aria-modal=true]"
MAX_DIALOGS = 6  # stacked announcements to clear in one pass before giving up
# What is actually sitting on the attach button: its own element, or whatever covers it. Logged on a failure so a
# blocker we have not seen before names itself in the log instead of leaving us reading screenshots.
BLOCKER_PROBE = """(sel) => {
  const el = document.querySelector(sel);
  if (!el) return "the attach button is not on the page at all";
  const r = el.getBoundingClientRect();
  if (!r.width || !r.height) return "the attach button is on the page but has no size";
  const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  if (!top) return "nothing is at the attach button's position";
  if (el.contains(top) || top.contains(el)) return "";
  const name = (n) => n.tagName.toLowerCase()
    + (n.id ? "#" + n.id : "")
    + (n.getAttribute("role") ? "[role=" + n.getAttribute("role") + "]" : "")
    + (n.className && typeof n.className === "string" ? "." + n.className.trim().split(/\\s+/).slice(0, 3).join(".") : "");
  const words = (top.closest("[role=dialog]") || top).innerText || "";
  return "covered by " + name(top) + (words ? ": " + words.trim().split("\\n")[0].slice(0, 60) : "");
}"""
# The other blocked state in that run: the app never left its loading screen inside the click budget.
LOADING_TEXT = re.compile(r"Preparing your workspace|Loading your matters", re.I)
LOADING_WAIT_S = 60
SWITCH_WAIT_MS = 30_000  # probe 2026-10-21: a sidebar switch rendered messages in 3 s once, 16 s another time


def _name_prefix(path: Path, length: int = 12) -> str:
    """The part of a file name Irys still shows after it shortens long names (17 chars + "...")."""
    return path.name[:length]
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
    # Scripted chat handling (no model involved): the code attaches files, picks the mode and sends the prompt,
    # then reads the conversation while it waits. See pipeline/chat.py.
    async def start_chat(self, files: list[Path], prompt: str, mode: str) -> str: ...
    async def send_message(self, text: str) -> None: ...
    async def conversation(self) -> list[dict[str, str]]: ...
    async def body_has(self, pattern: "re.Pattern[str]") -> bool: ...
    async def reload(self) -> None: ...
    # Shared page: hold the page on a chat while reading or capturing it (see module docstring).
    def visit(self, chat_url: str) -> AsyncContextManager[None]: ...
    async def click_button(self, pattern: "re.Pattern[str]", timeout_ms: int = 5000, nth: int = 0) -> bool: ...
    async def count_buttons(self, pattern: "re.Pattern[str]") -> int: ...
    async def show_last_answer(self) -> None: ...
    async def show_answer_start(self) -> None: ...
    async def scroll_answer(self, dy: int) -> bool: ...
    async def close_overlay(self) -> None: ...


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
        self._page_lock = asyncio.Lock()  # who may drive the page right now (visit / start_chat)
        self._page_owner: asyncio.Task | None = None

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
        tab._page_lock, tab._page_owner = asyncio.Lock(), None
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

    # ---------- shared page: one page, many chats ----------

    @contextlib.asynccontextmanager
    async def _hold(self) -> AsyncIterator[None]:
        """Own the page for a block. Re-entrant: a task that already holds it just continues."""
        me = asyncio.current_task()
        if self._page_owner is me:
            yield
            return
        await self._page_lock.acquire()
        self._page_owner = me
        try:
            yield
        finally:
            self._page_owner = None
            self._page_lock.release()

    @contextlib.asynccontextmanager
    async def visit(self, chat_url: str) -> AsyncIterator[None]:
        """Hold the page on `chat_url` (a chat of this account) for the block. Switches by clicking the chat's
        sidebar link when it is there (client-side, cheap), else by loading the URL. Waits until the chat's messages
        are in the DOM: a read taken before that would mistake an unrendered chat for an empty one.
        Raises ActionError when the chat would not show."""
        async with self._hold():
            await self._goto_chat(chat_url)
            yield

    async def _goto_chat(self, chat_url: str) -> None:
        assert self.page
        page = self.page
        path = urlparse(chat_url).path
        if not path:
            raise ActionError("Cannot open a chat without a URL.")
        try:
            if urlparse(page.url).path != path:
                link = page.locator(f'a[href="{path}"]').first
                clicked = False
                if await link.count():
                    try:
                        await link.click(timeout=5000)
                        clicked = True
                    except PlaywrightError:
                        clicked = False  # run 2258: the link did not take the click once; loading the URL works regardless
                if not clicked:
                    await page.goto(chat_url, wait_until="domcontentloaded")
            if await self._chat_shown(path):
                return
            await page.goto(chat_url, wait_until="domcontentloaded")  # the client-side switch did not render; load it
            if await self._chat_shown(path):
                return
        except PlaywrightError as exc:
            raise ActionError("Could not open the chat: " + self._clean(exc)) from None
        raise ActionError(f"The chat did not show its messages within {SWITCH_WAIT_MS // 1000} s.")

    async def _chat_shown(self, path: str) -> bool:
        assert self.page
        try:
            await self.page.wait_for_function(
                "([path, sel]) => location.pathname === path && !!document.querySelector(sel)",
                arg=[path, MESSAGE_SELECTOR], timeout=SWITCH_WAIT_MS)
            return True
        except PlaywrightTimeout:
            return False

    async def click_button(self, pattern: re.Pattern[str], timeout_ms: int = 5000, nth: int = 0) -> bool:
        """Click the nth visible button whose text matches (nth=-1: the last one, i.e. the newest answer's).
        False when there is none (not an error)."""
        assert self.page
        try:
            buttons = self.page.locator("button:visible", has_text=pattern)
            if not await buttons.count():
                return False
            await buttons.nth(nth).click(timeout=timeout_ms)
            return True
        except PlaywrightError as exc:
            raise ActionError("Could not click the button: " + self._clean(exc)) from None

    async def count_buttons(self, pattern: re.Pattern[str]) -> int:
        """How many visible buttons match. The finish compares the count before and after an answer to know whether
        THIS answer offered a Sources panel or a document preview, instead of re-opening an earlier answer's."""
        assert self.page
        try:
            return await self.page.locator("button:visible", has_text=pattern).count()
        except PlaywrightError as exc:
            raise ActionError("Could not look for the button: " + self._clean(exc)) from None

    async def show_answer_start(self) -> None:
        """Scroll the chat so the last assistant message starts at the top of the view."""
        assert self.page
        try:
            await self.page.evaluate(
                "(sel) => { const all = document.querySelectorAll(sel + '[data-role=assistant]');"
                " const last = all[all.length - 1]; if (last) last.scrollIntoView({block: 'start'}); }", MESSAGE_SELECTOR)
            await self.page.wait_for_timeout(400)
        except PlaywrightError as exc:
            raise ActionError("Could not scroll to the answer: " + self._clean(exc)) from None

    async def scroll_answer(self, dy: int) -> bool:
        """Scroll the pane that holds the last assistant message by dy pixels. True when the end of that message is now
        in view, or when nothing moved (the pane is at its bottom), so a scroll-and-shoot loop always terminates."""
        assert self.page
        try:
            done = await self.page.evaluate(
                """([sel, dy]) => {
                  const all = document.querySelectorAll(sel + '[data-role=assistant]');
                  const last = all[all.length - 1];
                  if (!last) return true;
                  let pane = last.parentElement;
                  while (pane && pane !== document.body) {
                    const cs = getComputedStyle(pane);
                    if (/(auto|scroll)/.test(cs.overflowY) && pane.scrollHeight > pane.clientHeight + 20) break;
                    pane = pane.parentElement;
                  }
                  const target = (pane && pane !== document.body) ? pane : document.scrollingElement;
                  const before = target.scrollTop;
                  if (dy) target.scrollBy(0, dy);
                  const moved = target.scrollTop !== before;
                  const r = last.getBoundingClientRect();
                  return r.bottom <= window.innerHeight + 2 || (dy !== 0 && !moved);
                }""", [MESSAGE_SELECTOR, dy])
            await self.page.wait_for_timeout(400)
            return bool(done)
        except PlaywrightError as exc:
            raise ActionError("Could not scroll the answer: " + self._clean(exc)) from None

    async def show_last_answer(self) -> None:
        """Scroll the chat so the last assistant message is in view (its end, where the completion line is)."""
        assert self.page
        try:
            await self.page.evaluate(
                "(sel) => { const all = document.querySelectorAll(sel + '[data-role=assistant]');"
                " const last = all[all.length - 1]; if (last) last.scrollIntoView({block: 'end'}); }", MESSAGE_SELECTOR)
            await self.page.wait_for_timeout(400)
        except PlaywrightError as exc:
            raise ActionError("Could not scroll to the answer: " + self._clean(exc)) from None

    async def close_overlay(self) -> None:
        """Escape closes the Sources panel and the document preview."""
        assert self.page
        try:
            await self.page.keyboard.press("Escape")
            await self.page.wait_for_timeout(400)
        except PlaywrightError as exc:
            raise ActionError("Could not close the panel: " + self._clean(exc)) from None

    # ---------- scripted chat handling (pipeline/chat.py) ----------

    async def _composer(self) -> Locator:
        assert self.page
        box = self.page.locator(COMPOSER).first
        await box.wait_for(state="visible", timeout=self._timeout_ms)
        return box

    async def _fill_composer(self, text: str) -> None:
        box = await self._composer()
        await box.click()
        await box.fill(text)
        if (await box.input_value()).strip() != text.strip():
            await box.fill("")
            await self.page.keyboard.type(text, delay=3)  # type: ignore[union-attr]
        if not (await box.input_value()).strip():
            raise ActionError("The prompt box did not keep the typed instruction.")

    async def _user_messages(self) -> int:
        return sum(1 for m in await self.conversation() if m.get("role") == "user")

    async def start_chat(self, files: list[Path], prompt: str, mode: str) -> str:
        """From the Workbench home: attach `files`, select `mode`, send `prompt`. Returns the new chat's URL.
        Holds the account's page for the whole send. Raises ActionError (scrubbed, one line) when the interface
        does not behave as expected."""
        async with self._hold():
            try:
                return await self._start_chat(files, prompt, mode)
            except ActionError as exc:
                cleared = await self._unblock()
                if not cleared:
                    raise
                self.emit(f"chat start failed ({exc}); {cleared}, trying once more", level="warn", stage="demo")
                return await self._start_chat(files, prompt, mode)

    async def _start_chat(self, files: list[Path], prompt: str, mode: str) -> str:
        assert self.page
        page = self.page
        step = "opening the Workbench home"
        try:
            await self.open_home()
            if files:
                step = "opening the attachments dialog"
                await page.locator(ATTACH_BUTTON).first.click()
                dialog = page.locator(DIALOG)
                await dialog.wait_for(state="visible", timeout=15_000)
                step = "handing the files to the dialog"
                await dialog.locator('input[type="file"]').first.set_input_files([str(p) for p in files])
                # Irys shortens long names ("dpa-placeholder-c..."), so match on a prefix, never the full name.
                for path in files:
                    await dialog.get_by_text(_name_prefix(path), exact=False).first.wait_for(timeout=30_000)
                step = "confirming the upload"
                confirm = dialog.locator('button:not([id*="trigger"])', has_text=DIALOG_CONFIRM_TEXT).last
                await confirm.click()
                await dialog.wait_for(state="hidden", timeout=30_000)
                step = "waiting for the attached files to show above the prompt box"
                for path in files:
                    await page.get_by_text(_name_prefix(path), exact=False).first.wait_for(timeout=30_000)
            if mode in MODES:
                step = f"selecting the {mode} mode"
                button = page.locator("button:visible", has_text=re.compile(rf"^\s*{mode}\s*$")).first
                await button.click()
                await page.wait_for_timeout(500)
                if MODE_SELECTED_CLASS not in (await button.get_attribute("class") or ""):
                    await button.click()  # one more try; the mode then shows in the chat's answer header either way
                    await page.wait_for_timeout(500)
            step = "typing the instruction"
            await self._fill_composer(prompt)
            step = "sending the instruction"
            await page.keyboard.press("Enter")
            if not await self._wait_in_chat(30):
                send = page.locator(SEND_BUTTON).first
                if await send.count():
                    await send.click()
                if not await self._wait_in_chat(30):
                    raise ActionError("The prompt did not send: the page never moved to a chat.")
            await self._settle()
            return self._safe_url(page.url)
        except PlaywrightError as exc:
            raise ActionError(f"Could not start the chat ({step}): " + self._clean(exc) + self._blocker(exc)) from None

    async def _wait_in_chat(self, seconds: float) -> bool:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if await self.in_chat():
                return True
            await self.page.wait_for_timeout(500)  # type: ignore[union-attr]
        return False

    def _blocker(self, exc: BaseException) -> str:
        """The line of Playwright's call log that says WHY a click never happened (what sat on top of the element,
        or that it was hidden or disabled), scrubbed. Empty when the log has no such line."""
        for line in str(exc).splitlines():
            if "intercepts pointer events" in line or "element is not" in line:
                return " [" + scrub(line.strip(), self._credentials.password) + "]"
        return ""

    # ---------- recovery after a failure (never on the happy path) ----------

    async def _dialog_title(self, dialog: Locator) -> str:
        try:
            text = (await dialog.inner_text()).strip()
        except PlaywrightError:
            return "no title"
        first = next((line.strip() for line in text.splitlines() if line.strip()), "")
        return (first[:60] or "no title")

    async def _blocked_by(self) -> str:
        """What is covering the attach button right now, in words. Empty when nothing is."""
        assert self.page
        try:
            return str(await self.page.evaluate(BLOCKER_PROBE, ATTACH_BUTTON) or "")
        except PlaywrightError:
            return ""

    async def _dismiss_once(self) -> str:
        """Dismiss the topmost thing covering the interface. Returns what it clicked, or "" when it found nothing.

        Two passes, narrowing as it widens: a real dialog gets the full set of dismiss wordings, because inside a
        dialog "Close" can only mean close. Page-wide, only wording that belongs to an announcement is allowed,
        so an ordinary "Done" button in the interface is never clicked by mistake."""
        assert self.page
        page = self.page
        dialogs = page.locator(f"{OVERLAY}:visible")
        if await dialogs.count():
            top = dialogs.last
            if await top.locator('input[type="file"]').count():
                return ""  # our own attachments dialog, not something in the way
            title = await self._dialog_title(top)
            for target in (top.locator("button:visible", has_text=DISMISS_TEXT).last, top.locator(CLOSE_ICON).last):
                if await target.count():
                    await target.click(timeout=5000)
                    return title
            await page.keyboard.press("Escape")
            return title
        loose = page.locator("button:visible", has_text=ANNOUNCEMENT_TEXT)
        if await loose.count():
            button = loose.last
            label = (await button.inner_text()).strip()[:40]
            await button.click(timeout=5000)
            return f'"{label}"'
        return ""

    async def _dismiss_dialogs(self) -> int:
        """Clear whatever is sitting on top of the interface and say how many went.

        Announcements stack, and closing one often reveals the next, so each pass takes the topmost one and then
        looks again. A pass that leaves the attach button just as covered as before ends the loop, so something we
        cannot close is reported through the original failure instead of being clicked forever."""
        assert self.page
        cleared = 0
        for _ in range(MAX_DIALOGS):
            before = await self._blocked_by()
            what = await self._dismiss_once()
            if not what:
                break
            await self.page.wait_for_timeout(700)
            after = await self._blocked_by()
            if after and after == before:
                break
            cleared += 1
            self.emit(f"cleared something covering the interface ({what})", level="warn", stage="demo")
            if not after:
                break
        return cleared

    async def _wait_out_loading(self) -> bool:
        """True when the app was still on its loading screen and finished while we waited."""
        assert self.page
        if not await self.body_has(LOADING_TEXT):
            return False
        self.emit("the workspace had not finished loading; waiting for it", level="warn", stage="demo")
        end = time.monotonic() + LOADING_WAIT_S
        while time.monotonic() < end:
            await self.page.wait_for_timeout(1000)
            if not await self.body_has(LOADING_TEXT):
                return True
        return False

    async def _unblock(self) -> str:
        """After an action has failed, find out whether something was in the way and clear it.

        Returns what was cleared, in words, or "" when the page held nothing to clear, in which case the original
        failure is real and stands. This is the only place that looks for announcements: checking before every
        click would cost a page query on every article for a thing that is almost never there."""
        done: list[str] = []
        try:
            count = await self._dismiss_dialogs()
            if count:
                done.append(f"{count} dialog{'s' if count > 1 else ''} dismissed")
            if await self._wait_out_loading():
                done.append("workspace finished loading")
        except PlaywrightError as exc:
            self.emit("could not clear the way: " + self._clean(exc), level="warn", stage="demo")
            return ""
        if not done:
            blocker = await self._blocked_by()
            self.emit("nothing could be cleared: " + (blocker or "nothing is covering the attach button"),
                      level="warn", stage="demo")
        return ", ".join(done)

    async def _clear_the_way(self) -> None:
        """Run f2d5 (2026-10-21): after the Sources panel had been opened and closed with Escape, the click on the
        prompt box waited the full 45 s and timed out in both articles, so no follow-up was sent. A trial click asks
        Playwright whether the box can take a click right now (visible, stable, nothing on top) without clicking.
        When it cannot: Escape once more, then reload the chat, which drops whatever panel is still on the page."""
        assert self.page
        page = self.page
        box = await self._composer()
        for attempt in range(2):
            try:
                await box.click(timeout=5000, trial=True)
                return
            except PlaywrightError as exc:
                fix = "pressing Escape" if attempt == 0 else "reloading the chat"
                self.emit(f"the prompt box did not take a click ({self._clean(exc)}{self._blocker(exc)}); {fix}",
                          level="warn", stage="demo")
                if attempt == 0:
                    await page.keyboard.press("Escape")
                    await page.wait_for_timeout(400)
                else:
                    await page.goto(page.url, wait_until="domcontentloaded")
                    await self._chat_shown(urlparse(page.url).path)
                    box = await self._composer()
        # still blocked: let the real click below report it

    async def send_message(self, text: str) -> None:
        """Send a follow-up in the open chat; returns once the message shows in the conversation."""
        try:
            await self._send_message(text)
        except ActionError as exc:
            cleared = await self._unblock()
            if not cleared:
                raise
            self.emit(f"the follow-up failed ({exc}); {cleared}, trying once more", level="warn", stage="demo")
            await self._send_message(text)

    async def _send_message(self, text: str) -> None:
        assert self.page
        try:
            before = await self._user_messages()
            await self._clear_the_way()
            await self._fill_composer(text)
            await self.page.keyboard.press("Enter")
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if await self._user_messages() > before:
                    return
                await self.page.wait_for_timeout(500)
            send = self.page.locator(SEND_BUTTON).first
            if await send.count():
                await send.click()
            end = time.monotonic() + 20
            while time.monotonic() < end:
                if await self._user_messages() > before:
                    return
                await self.page.wait_for_timeout(500)
            raise ActionError("The follow-up did not send.")
        except PlaywrightError as exc:
            raise ActionError("Could not send the follow-up: " + self._clean(exc) + self._blocker(exc)) from None

    async def conversation(self) -> list[dict[str, str]]:
        """Every message in the open chat as {role, text}, scrubbed. Empty when the page is not a chat."""
        assert self.page
        try:
            messages = await self.page.evaluate(CONVERSATION_JS) or []
        except PlaywrightError:
            return []
        return [{"role": m["role"], "text": scrub(m["text"], self._credentials.password)} for m in messages]

    async def body_has(self, pattern: re.Pattern[str]) -> bool:
        return bool(pattern.search(await self._body_text()))

    async def reload(self) -> None:
        """Refresh the current chat page (stays on the same URL). The watcher does this once when Irys takes
        an answer away from the page, before it opens a spare chat."""
        assert self.page
        try:
            await self.page.reload(wait_until="domcontentloaded", timeout=self._timeout_ms)
            await self._settle()
        except PlaywrightError as exc:
            raise ActionError("Could not refresh the chat page: " + self._clean(exc)) from None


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
                    return f"Irys finished: worked through {done.group(1)} task(s) in {done.group(2) or 'an unshown time'}."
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
