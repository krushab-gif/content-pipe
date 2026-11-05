"""Publishing: HTML, WordPress.com and Internet Archive clients (mocked HTTP), and WordPress + assisted
Medium through the API (fake WordPress)."""

import asyncio
import json
import re
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.publish import archive as ia
from app.publish.content import PublishArticle, load_article, slugify, tagged_url, to_html, to_wordpress
from app.publish.manager import MEDIUM_IMPORT, PublishManager
from app.publish.wordpress import PublishError, WordPressCom
from tests.fakes import fake_factory
from tests.test_api import make_app, make_settings, payload, wait_finished


@pytest.fixture(autouse=True)
def no_network_link_check(monkeypatch):
    async def fake_check(urls):
        return []

    monkeypatch.setattr("app.pipeline.checks.check_urls", fake_check)


# ---------- content ----------

def test_html_has_links_images_and_no_title(tmp_path):
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory())) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(publish=False)).json()["id"])  # manual flow under test
    article = load_article(settings.output_dir / run["id"], 1)
    html = to_html(article, lambda p: f"https://cdn.example/{p.name}")
    assert "<h1>" not in html and article.title not in html
    assert '<a href="https://example.gov/official-guidance">official guidance</a>' in html
    assert html.count("<figure>") == 3 and 'src="https://cdn.example/article-01-demo-01.png"' in html
    first_img = html.index("<figure>")
    assert "/signup.png" in html[first_img:first_img + 200]  # the sign-up step comes first (captured once per run)
    assert html.rfind("core.iqidis.ai/signup", 0, first_img) != -1  # with the free-trial link just before it
    assert "core.iqidis.ai/signup" in html
    assert "<h2>Sources</h2>" in html
    assert to_html(article, lambda p: None).count("<figure>") == 0  # unhosted images are left out


# ---------- WordPress.com ----------

def wp_settings(tmp_path, **kw):
    base = dict(output_dir=tmp_path, state_dir=tmp_path, wpcom_site="irys.wordpress.com", wpcom_client_id="cid",
                wpcom_client_secret="csecret", wpcom_username="me", wpcom_app_password="app-pass")
    base.update(kw)
    return Settings(**base)


def test_wordpress_token_grant_images_post_and_update(tmp_path):
    calls = []
    uploaded = []

    def handler(request: httpx.Request):
        calls.append((request.method, request.url.path))
        if request.url.path == "/oauth2/token":
            assert b"grant_type=password" in request.content and b"app-pass" in request.content
            return httpx.Response(200, json={"access_token": "tok"})
        assert request.headers["Authorization"] == "Bearer tok"
        if request.url.path == "/rest/v1.1/sites/irys.wordpress.com" and request.method == "GET":
            return httpx.Response(200, json={"ID": 1, "is_coming_soon": False, "is_private": False, "launch_status": "launched"})
        if request.url.path.endswith("/media"):
            import io
            from PIL import Image
            uploaded.append(Image.open(io.BytesIO(request.content)).size)
            return httpx.Response(201, json={"id": 7, "source_url": "https://irys.files.wordpress.com/x.png"})
        if re.search(r"/media/\d+$", request.url.path):
            return httpx.Response(200, json={"id": 7})
        if request.url.path.endswith("/posts"):
            body = json.loads(request.content)
            assert body["status"] == "publish"
            assert '<!-- wp:image {"id":7,"sizeSlug":"large"' in body["content"] and 'class="wp-image-7"' in body["content"]
            assert "<!-- wp:paragraph -->" in body["content"]
            assert "<h2" not in body["content"]  # nothing in the body may outrank the theme's post title
            return httpx.Response(201, json={"id": 42, "link": "https://irys.wordpress.com/2026/10/08/post/"})
        if request.url.path.endswith("/posts/42"):
            return httpx.Response(200, json={"id": 42, "link": "https://irys.wordpress.com/2026/10/08/post/"})
        return httpx.Response(200, json={})

    from PIL import Image
    img = tmp_path / "shot.png"
    Image.new("RGB", (3000, 1500), (200, 210, 220)).save(img)
    from app.publish.content import PublishArticle

    article = PublishArticle("r", 1, "Title?", "Excerpt", [
        {"type": "heading", "text": "Section", "level": 1},
        {"type": "paragraph", "parts": [{"text": "Hello"}]},
        {"type": "image", "path": str(img), "alt": "alt", "caption": "cap"}], tags=["Irys"])

    async def go():
        wp = WordPressCom(wp_settings(tmp_path), httpx.AsyncClient(transport=httpx.MockTransport(handler)))
        first = await wp.publish(article)
        second = await wp.publish(article, first)  # update: no new post, no re-upload
        return first, second

    first, second = asyncio.run(go())
    assert first["remote_id"] == 42 and first["url"].startswith("https://irys.wordpress.com/")
    assert second["remote_id"] == 42
    paths = [p for _, p in calls]
    assert paths.count("/wp/v2/sites/irys.wordpress.com/media") == 1
    assert uploaded == [(1600, 800)]  # downscaled from 3000 px before upload
    assert first["images"]["shot.png"] == {"id": 7, "url": "https://irys.files.wordpress.com/x.png"}
    assert "/wp/v2/sites/irys.wordpress.com/posts/42" in paths


def test_wordpress_errors_are_readable_and_secret_free(tmp_path):
    def handler(request):
        return httpx.Response(400, json={"error": "invalid_grant", "error_description": "Incorrect username or password."})

    async def go():
        wp = WordPressCom(wp_settings(tmp_path), httpx.AsyncClient(transport=httpx.MockTransport(handler)))
        from app.publish.content import PublishArticle
        await wp.publish(PublishArticle("r", 1, "T", "E", []))

    with pytest.raises(PublishError) as err:
        asyncio.run(go())
    assert "Incorrect username or password" in str(err.value)
    assert "app-pass" not in str(err.value) and "csecret" not in str(err.value)


# ---------- Internet Archive ----------

def test_archive_snapshot_polls_until_success(tmp_path):
    def handler(request):
        assert request.headers["Authorization"] == "LOW ak:sk"
        if request.method == "POST":
            return httpx.Response(200, json={"url": "https://x.example/p", "job_id": "spn2-1"})
        return httpx.Response(200, json={"status": "success", "timestamp": "20261008120000", "original_url": "https://x.example/p"})

    async def go():
        archive = ia.InternetArchive(Settings(archive_access_key="ak", archive_secret_key="sk"),
                                     httpx.AsyncClient(transport=httpx.MockTransport(handler)), poll_s=0)
        from app.publish.content import PublishArticle
        return await archive.publish(PublishArticle("r", 1, "T", "E", []), ["https://x.example/p"])

    record = asyncio.run(go())
    assert record["url"] == "https://web.archive.org/web/20261008120000/https://x.example/p"


# ---------- publish through the API: WordPress automatic, Medium assisted ----------

def fake_publisher(calls, fail=False):
    class FakeWP:
        def __init__(self, settings, site=""): pass

        async def publish(self, article, existing=None):
            calls.append(bool(existing))
            if fail:
                raise PublishError("WordPress.com post failed (HTTP 401): bad token")
            return {"remote_id": 42, "url": "https://irys.wordpress.com/post/", "images": {}}

    def factory(settings, llm_factory, runs):
        return PublishManager(settings, llm_factory, runs, wp_factory=FakeWP)

    return factory


def wait_published(c, run_id, timeout=10):
    import time
    deadline = time.time() + timeout
    while time.time() < deadline:
        rec = c.get(f"/api/runs/{run_id}/articles/1/publish").json()
        if not rec["active"]:
            return rec
        time.sleep(0.05)
    raise AssertionError("publish did not finish")


def test_wordpress_then_assisted_medium(tmp_path):
    calls = []
    settings = make_settings(tmp_path, wpcom_site="s", wpcom_token="wp-secret-token")
    from app.main import create_app
    from tests.fakes import fake_llm_factory
    with TestClient(create_app(settings, fake_factory(), fake_llm_factory(), fake_publisher(calls))) as c:
        dests = {d["key"]: d for d in c.get("/api/publish/destinations").json()}
        assert set(dests) == {"wordpress", "medium", "lexblog"}
        assert dests["wordpress"]["available"] and dests["medium"]["assisted"] and dests["medium"]["import_url"] == MEDIUM_IMPORT
        assert "wp-secret-token" not in json.dumps(dests)
        run = wait_finished(c, c.post("/api/runs", json=payload(publish=False)).json()["id"])  # manual flow under test
        base = f"/api/runs/{run['id']}/articles/1/publish"

        # Medium before WordPress is refused
        r = c.post(base + "/medium", json={"url": "https://medium.com/@irys/post-1a2b3c4d5e6f"})
        assert r.status_code == 422 and "WordPress.com first" in r.json()["detail"]

        assert c.post(base, json={"destinations": ["wordpress"]}).status_code == 202
        record = wait_published(c, run["id"])
        assert record["destinations"]["wordpress"]["status"] == "published"

        # the operator pastes back the Medium link: drafts/editor and other sites are rejected
        for bad in ("https://medium.com/p/1a2b3c4d5e6f/edit", "https://evil.example/@x/post-1a2b3c4d5e6f", "not a url"):
            assert c.post(base + "/medium", json={"url": bad}).status_code == 422, bad
        rec = c.post(base + "/medium", json={"url": "https://medium.com/@irys/post-1a2b3c4d5e6f?source=x"}).json()
        assert rec["destinations"]["medium"] == {**rec["destinations"]["medium"], "status": "published",
                                                 "url": "https://medium.com/@irys/post-1a2b3c4d5e6f", "method": "assisted"}

        # publishing WordPress again updates the same post
        c.post(base, json={"destinations": ["wordpress"]})
        wait_published(c, run["id"])
        assert calls == [False, True]
        log = (settings.output_dir / run["id"] / "log.jsonl").read_text()
        assert "WordPress.com (s): published" in log and "Medium: recorded" in log


def test_wordpress_failure_is_recorded_and_nothing_else_is_offered(tmp_path):
    calls = []
    settings = make_settings(tmp_path, wpcom_site="s", wpcom_token="t")
    from app.main import create_app
    from tests.fakes import fake_llm_factory
    with TestClient(create_app(settings, fake_factory(), fake_llm_factory(), fake_publisher(calls, fail=True))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(publish=False)).json()["id"])  # manual flow under test
        base = f"/api/runs/{run['id']}/articles/1/publish"
        assert c.post(base, json={"destinations": ["medium"]}).status_code == 422  # Medium is not an automatic step
        assert c.post(base, json={"destinations": []}).status_code == 422
        c.post(base, json={"destinations": ["wordpress"]})
        record = wait_published(c, run["id"])
        assert record["destinations"]["wordpress"]["status"] == "failed" and "bad token" in record["destinations"]["wordpress"]["error"]


def test_unconfigured_destinations_are_refused(tmp_path):
    from app.main import create_app
    from tests.fakes import fake_llm_factory
    with TestClient(create_app(make_settings(tmp_path), fake_factory(), fake_llm_factory())) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(publish=False)).json()["id"])  # manual flow under test
        r = c.post(f"/api/runs/{run['id']}/articles/1/publish", json={"destinations": ["wordpress"]})
        assert r.status_code == 422 and "WPCOM_SITE" in r.json()["detail"]


def test_wordpress_refuses_an_unlaunched_coming_soon_site(tmp_path):
    def handler(request):
        if request.url.path == "/oauth2/token":
            return httpx.Response(200, json={"access_token": "tok"})
        if request.method == "GET":
            return httpx.Response(200, json={"ID": 1, "is_coming_soon": True, "launch_status": "unlaunched"})
        raise AssertionError("must not post to a hidden site")

    async def go():
        from app.publish.content import PublishArticle
        wp = WordPressCom(wp_settings(tmp_path), httpx.AsyncClient(transport=httpx.MockTransport(handler)))
        await wp.publish(PublishArticle("r", 1, "T", "E", []))

    with pytest.raises(PublishError, match="not public yet"):
        asyncio.run(go())


def _tag_article(title="Can you use AI to draft court documents in England & Wales?"):
    return PublishArticle(run_id="r", index=1, title=title, excerpt="e", blocks=[
        {"type": "paragraph", "parts": [
            {"text": "Irys", "url": "https://irys.ai"},
            {"text": " and the "},
            {"text": "free trial", "url": "https://core.iqidis.ai/signup"},
            {"text": " and a "},
            {"text": "source", "url": "https://www.legislation.gov.uk/ukpga/2018/12"},
        ]},
        {"type": "bullets", "items": [[{"text": "sign up", "url": "https://core.iqidis.ai/signup?ref=x"}]]},
    ])


def test_slugify_matches_the_post_address():
    assert slugify("Can you use AI to draft court documents in England & Wales?") == \
        "can-you-use-ai-to-draft-court-documents-in-england-wales"
    assert slugify("Does DGCL § 144 protect a conflicted deal?") == "does-dgcl-144-protect-a-conflicted-deal"


def test_our_links_are_tagged_and_other_links_are_untouched():
    body = to_wordpress(_tag_article(), {})
    slug = "can-you-use-ai-to-draft-court-documents-in-england-wales"
    assert (f"https://irys.ai?utm_source=irys_blog_wordpress&amp;utm_medium=article&amp;utm_campaign=blog"
            f"&amp;utm_content={slug}&amp;utm_term=brand_link") in body
    assert f"utm_content={slug}&amp;utm_term=signup_cta" in body
    assert 'href="https://www.legislation.gov.uk/ukpga/2018/12"' in body  # a source link is never touched
    assert "ref=x&amp;utm_source=" in body  # an existing query string is kept


def test_tags_are_not_added_twice_and_the_preview_stays_clean():
    once = tagged_url("https://core.iqidis.ai/signup", slug="s")
    assert tagged_url(once, slug="s") == once
    assert "utm_" not in to_html(_tag_article(), lambda p: None)  # preview and clipboard copy stay untagged
    assert "utm_source=medium" in to_html(_tag_article(), lambda p: None, source="medium")
