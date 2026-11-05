"""Drives the real Playwright session against a local mock of the Irys sign-in flow."""

from __future__ import annotations

import asyncio
import re
from pathlib import Path

import pytest
from PIL import Image

from app.config import Settings
from app.pipeline.browser import BLUR_STYLE_ID, LoginError, PlaywrightSession
from app.pipeline.credentials import Credentials
from tests.mock_irys import EMAIL, PASSWORD, MockServer

pytestmark = pytest.mark.browser


def _chromium_available() -> bool:
    async def probe():
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            await browser.close()

    try:
        asyncio.run(probe())
        return True
    except Exception:  # noqa: BLE001
        return False


if not _chromium_available():
    pytest.skip("Chromium is not installed (run: playwright install chromium)", allow_module_level=True)


def settings_for(url: str, tmp_path: Path, **overrides) -> Settings:
    base = dict(
        anthropic_api_key="k",
        app_url=url,
        output_dir=tmp_path / "output",
        state_dir=tmp_path / "state",
        browser_timeout_s=8.0,
    )
    base.update(overrides)
    return Settings(**base)


def run(coro):
    return asyncio.run(coro)


async def sign_in(settings, password=PASSWORD, email=EMAIL):
    logs: list[str] = []
    async with PlaywrightSession(
        settings, Credentials(email, password), lambda msg, **_: logs.append(msg)
    ) as session:
        await session.login()
        return logs


def test_signs_in_through_the_email_then_password_flow(tmp_path):
    with MockServer("password") as mock:
        logs = run(sign_in(settings_for(mock.url, tmp_path)))
    assert "Submitting email" in logs
    assert "Submitting password" in logs
    assert logs[-1] == "Signed in"


def test_wrong_password_is_reported_as_rejected(tmp_path):
    with MockServer("password") as mock:
        with pytest.raises(LoginError) as caught:
            run(sign_in(settings_for(mock.url, tmp_path), password="not-the-password"))
    assert caught.value.code == "rejected"
    assert "not-the-password" not in caught.value.message


def test_emailed_code_flow_is_detected_not_bypassed(tmp_path):
    with MockServer("otp") as mock:
        with pytest.raises(LoginError) as caught:
            run(sign_in(settings_for(mock.url, tmp_path)))
    assert caught.value.code == "needs_email_code"
    assert "cannot receive email" in caught.value.message


def test_captcha_is_detected_not_attempted(tmp_path):
    with MockServer("captcha") as mock:
        with pytest.raises(LoginError) as caught:
            run(sign_in(settings_for(mock.url, tmp_path)))
    assert caught.value.code == "captcha"


def test_redirect_to_another_identity_provider_is_reported(tmp_path):
    with MockServer("sso") as mock:
        with pytest.raises(LoginError) as caught:
            run(sign_in(settings_for(mock.url, tmp_path)))
    assert caught.value.code == "sso_redirect"
    assert "localhost" in caught.value.message


def test_timeout_error_never_contains_the_password(tmp_path):
    """Playwright's own call log can echo typed values; make sure ours does not."""
    secret = "typed-into-a-disabled-field-9Qz"
    with MockServer("broken") as mock:
        settings = settings_for(mock.url, tmp_path, browser_timeout_s=3.0)
        with pytest.raises(LoginError) as caught:
            run(sign_in(settings, password=secret))
    assert secret not in caught.value.message
    assert secret not in str(caught.value)
    assert caught.value.__cause__ is None and caught.value.__suppress_context__


def test_unreachable_app_reports_a_clear_error(tmp_path):
    settings = settings_for("http://127.0.0.1:9/", tmp_path, browser_timeout_s=4.0)
    with pytest.raises(LoginError) as caught:
        run(sign_in(settings))
    assert caught.value.code in {"browser_error", "timeout"}


def test_capture_masks_configured_selectors_and_strips_the_query(tmp_path):
    shot = tmp_path / "shot.png"
    plain = tmp_path / "plain.png"

    async def scenario(settings):
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            await s.open_home()
            box = await s.page.locator('[data-testid="user-email"]').bounding_box()
            await s.page.screenshot(path=str(plain))
            capture = await s.capture(shot, "Workspace home")
            leftover = await s.page.evaluate("(id) => !!document.getElementById(id)", BLUR_STYLE_ID)
            return box, capture, leftover

    with MockServer("password") as mock:
        settings = settings_for(mock.url, tmp_path, screenshot_mask_selectors=('[data-testid="user-email"]',))
        box, capture, leftover = run(scenario(settings))

    assert capture.url == mock.url.rstrip("/") + "/"
    assert "?" not in capture.url

    image = Image.open(shot).convert("RGB")
    assert image.size == (2880, 1800)  # 1440x900 at 2x
    from PIL import ImageStat

    area = tuple(int(v * 2) for v in (box["x"], box["y"], box["x"] + box["width"], box["y"] + box["height"]))
    blurred = ImageStat.Stat(image.crop(area).convert("L")).stddev[0]
    sharp = ImageStat.Stat(Image.open(plain).convert("RGB").crop(area).convert("L")).stddev[0]
    assert blurred < sharp * 0.7  # the email text is smeared, not boxed
    assert not leftover  # the blur style is removed after the capture


def test_failure_screenshot_has_password_field_emptied(tmp_path):
    shot = tmp_path / "fail.png"

    async def scenario(settings):
        async with PlaywrightSession(settings, Credentials(EMAIL, "wrong-password"), lambda *a, **k: None) as s:
            try:
                await s.login()
            except LoginError:
                pass
            assert await s.failure_screenshot(shot) is True
            return await s.page.locator("input[type=password]").input_value()

    with MockServer("password") as mock:
        remaining = run(scenario(settings_for(mock.url, tmp_path)))
    assert remaining == ""
    assert shot.is_file() and shot.stat().st_size > 1000


def test_full_pipeline_run_with_real_browser(tmp_path):
    """The whole path: form payload -> real sign-in -> real screenshot -> docx with the image."""
    import time
    import zipfile

    from fastapi.testclient import TestClient

    from app.main import create_app
    from tests.fakes import fake_llm_factory

    with MockServer("password") as mock:
        settings = settings_for(mock.url, tmp_path)
        with TestClient(create_app(settings, llm_factory=fake_llm_factory())) as client:
            body = {"username": EMAIL, "password": PASSWORD, "count": 1, "topics": []}
            run_id = client.post("/api/runs", json=body).json()["id"]
            deadline = time.time() + 90
            while time.time() < deadline:
                data = client.get(f"/api/runs/{run_id}").json()
                if data["status"] != "running":
                    break
                time.sleep(0.3)
    assert data["status"] == "done", data
    docx = tmp_path / "output" / run_id / "article-01.docx"
    with zipfile.ZipFile(docx) as z:
        media = [n for n in z.namelist() if n.startswith("word/media/")]
        assert media
        assert Image.open(z.open(media[0])).size == (2880, 1800)
    for path in (tmp_path / "output").rglob("*"):
        if path.is_file() and path.suffix in {".json", ".jsonl"}:
            assert PASSWORD not in path.read_text(encoding="utf-8")


def test_agent_actions_drive_the_page(tmp_path):
    """click / type / file chooser upload / page text / screenshot / leaving the app, in real Chromium."""
    from app.pipeline.browser import ActionError

    doc = tmp_path / "agreement.docx"
    doc.write_text("x")

    async def go(url):
        settings = settings_for(url, tmp_path)
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            await s.open_home()
            shot = await s.view()
            await s.click(440, 360)  # Attach: opens a file dialog
            note = await s.upload([doc])
            await s.click(700, 380)  # prompt box
            await s.type_text("Check liability")
            await s.click(960, 360)  # Send
            done = await s.wait_for_irys(20)
            text = await s.page_text()
            try:
                await s.upload([doc])  # no dialog pending and the input exists, so this still works
            except ActionError:
                pass
            await s.page.goto("http://localhost:" + url.rsplit(":", 1)[1] + "/sso")
            back = await s.ensure_in_app()
            return shot, note, text, back, s.page.url, done

    with MockServer("password") as mock:
        shot, note, text, back, url, done = asyncio.run(go(mock.url))
    assert shot[:2] == b"\xff\xd8"
    assert "file dialog" in note
    assert "Reviewed 1 file(s) for: Check liability" in text
    assert "Old conversation title" not in text  # the long sidebar is excluded
    assert done == "Irys finished: worked through 1 task(s) in 0:42."
    assert "Older answer: clause 9 is missing a cap." in text  # collapsed (content-visibility) messages are read
    assert "===== PROMPT SENT 1 =====" in text and "===== IRYS ANSWER 3 =====" in text

    from app.pipeline.demo import irys_timings

    assert irys_timings([text]) == [{"answer": "2", "tasks": "2", "elapsed": "1:57"}, {"answer": "3", "tasks": "1", "elapsed": "0:42"}]
    assert back and "outside Irys" in back
    assert url.startswith(mock.url)


def test_signup_page_is_captured_signed_out_even_during_a_signed_in_session(tmp_path):
    async def go(url):
        settings = settings_for(url, tmp_path)
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            await s.open_home()
            capture = await s.capture_signup(tmp_path / "signup.png")
            still_home = s.page.url  # the main, signed-in page is untouched
            return capture, still_home

    with MockServer("password") as mock:
        capture, still_home = asyncio.run(go(mock.url))
    assert capture.url.endswith("/signup")
    assert capture.description == 'Irys sign-up page: "Start your 7-day free trial"'
    assert Image.open(tmp_path / "signup.png").size == (2880, 1800)
    assert still_home == mock.url


def test_tabs_share_the_sign_in_but_not_the_page(tmp_path):
    async def go(url):
        settings = settings_for(url, tmp_path)
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            await s.open_home()
            a, b = await s.open_tab(), await s.open_tab()
            await a.open_home()  # signed in through the shared session, no second login
            await b.open_home()
            await a.click(700, 380)
            await a.type_text("only in tab a")
            typed_a = await a.page.input_value("#prompt")
            typed_b = await b.page.input_value("#prompt")
            await a.close_tab()
            main_ok = not s.page.is_closed() and b.page.url == url
            await b.close_tab()
            return typed_a, typed_b, main_ok, a.page.is_closed()

    with MockServer("password") as mock:
        typed_a, typed_b, main_ok, a_closed = asyncio.run(go(mock.url))
    assert typed_a == "only in tab a" and typed_b == ""
    assert main_ok and a_closed


def test_visit_switches_the_shared_page_between_chats_by_url(tmp_path):
    """One page per account (2026-10-21): the watcher reaches a chat through its URL, never the sidebar order."""
    async def go(url):
        settings = settings_for(url, tmp_path)
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            await s.open_home()
            chat = await s.start_chat([], "Review this", "Quick")
            async with s.visit(chat):  # already there: no navigation
                same = s.page.url
                first = len(await s.conversation())
            await s.open_home()
            async with s.visit(chat):  # the mock has no sidebar links, so this is the goto fallback
                back = s.page.url
                again = len(await s.conversation())
                sources = await s.click_button(re.compile(r"^Sources"), nth=-1)  # a <p> on the mock, not a button
                count = await s.count_buttons(re.compile(r"^Sources"))
                await s.show_answer_start()
                at_end = await s.scroll_answer(0)      # the mock's short answer fits on one screen
                moved_to_end = await s.scroll_answer(700)  # nothing to scroll: must still report the end, not loop
                await s.show_last_answer()
                await s.close_overlay()
            return chat, same, first, back, again, sources, count, at_end, moved_to_end

    with MockServer("password") as mock:
        chat, same, first, back, again, sources, count, at_end, moved_to_end = asyncio.run(go(mock.url))
    path = lambda u: u.split("?")[0]  # the mock's chat URL carries the prompt as a query string
    assert "/chat/" in chat and path(same) == path(chat) and path(back) == path(chat)
    assert first >= 2 and again >= 2 and sources is False and count == 0
    assert at_end is True and moved_to_end is True


def test_sign_in_survives_a_late_hydration_that_wipes_the_email(tmp_path):
    """Seen on the real site: the email field was emptied after typing and Continue stayed disabled."""
    async def go(url):
        settings = settings_for(url, tmp_path)
        async with PlaywrightSession(settings, Credentials(EMAIL, PASSWORD), lambda *a, **k: None) as s:
            await s.login()
            return s.page.url

    with MockServer("late") as mock:
        assert asyncio.run(go(mock.url)) == mock.url
