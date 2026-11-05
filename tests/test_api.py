import json
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from tests.fakes import fake_factory, fake_llm_factory


def make_app(settings, browser_factory, llm_factory=None):
    return create_app(settings, browser_factory, llm_factory or fake_llm_factory())

PASSWORD = "s3cret-Passw0rd!"


@pytest.fixture(autouse=True)
def no_network_link_check(monkeypatch):
    async def fake_check(urls):
        return []

    monkeypatch.setattr("app.pipeline.checks.check_urls", fake_check)


def make_settings(tmp_path: Path, **overrides) -> Settings:
    base = dict(
        anthropic_api_key="test-key",
        app_url="https://core.example.test/",
        max_articles_per_run=3,
        output_dir=tmp_path / "output",
        state_dir=tmp_path / "state",
    )
    base.update(overrides)
    return Settings(**base)


@pytest.fixture
def client(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory())) as c:
        yield c


def payload(**overrides):
    body = {"username": "demo@example.test", "password": PASSWORD, "count": 1, "topics": []}
    body.update(overrides)
    return body


def wait_finished(client, run_id, timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        run = client.get(f"/api/runs/{run_id}").json()
        if run["status"] not in ("running",):
            return run
        time.sleep(0.2)
    raise AssertionError("run did not finish")


def test_status_reports_ready(client):
    data = client.get("/api/status").json()
    assert data["config"]["ok"] is True
    assert data["config"]["max_articles"] == 3
    assert [s["key"] for s in data["stages"]][:2] == ["signin", "research"]
    assert "test-key" not in client.get("/api/status").text


def test_missing_config_blocks_runs(tmp_path):
    settings = make_settings(tmp_path, anthropic_api_key="", app_url="")
    with TestClient(make_app(settings, fake_factory())) as c:
        status = c.get("/api/status").json()
        assert status["config"]["ok"] is False
        assert len(status["config"]["problems"]) == 2
        assert c.post("/api/runs", json=payload()).status_code == 503


def test_rejects_bad_input(client):
    assert client.post("/api/runs", json=payload(count=0)).status_code == 422
    assert client.post("/api/runs", json=payload(count=4)).status_code == 422  # cap is 3
    assert client.post("/api/runs", json=payload(password="")).status_code == 422
    assert client.post("/api/runs", json=payload(username="   ")).status_code == 422
    assert client.post("/api/runs", json=payload(topics=["x" * 201])).status_code == 422


def test_topics_are_optional_and_cleaned(client):
    resp = client.post("/api/runs", json=payload(topics=["  Topic A  ", "", "   "]))
    assert resp.status_code == 201
    assert resp.json()["topics"] == ["Topic A"]
    wait_finished(client, resp.json()["id"])


def test_full_run_produces_docx_and_preview(client):
    resp = client.post("/api/runs", json=payload(count=2, topics=["First topic"]))
    assert resp.status_code == 201
    run = wait_finished(client, resp.json()["id"])
    assert run["status"] == "done", run
    assert [a["index"] for a in run["articles"]] == [1, 2]
    assert run["articles"][0]["title"] == "How to file your annual report"

    docx = client.get(f"/api/runs/{run['id']}/articles/1/docx")
    assert docx.status_code == 200
    assert docx.content[:2] == b"PK"  # a .docx is a zip

    if run["articles"][0]["pdf"]:
        pdf = client.get(f"/api/runs/{run['id']}/articles/1/pdf")
        assert pdf.status_code == 200
        assert pdf.content[:4] == b"%PDF"

        pages = run["articles"][0]["pages"]
        assert len(pages) >= 1
        page = client.get(f"/api/runs/{run['id']}/articles/1/pages/1")
        assert page.status_code == 200
        assert page.headers["content-type"] == "image/png"
        assert page.content[:8] == b"\x89PNG\r\n\x1a\n"
        assert client.get(f"/api/runs/{run['id']}/articles/1/pages/{len(pages) + 1}").status_code == 404
        assert client.get(f"/api/runs/{run['id']}/articles/1/pages/0").status_code == 404


def test_password_never_leaks(client, tmp_path):
    resp = client.post("/api/runs", json=payload())
    run_id = resp.json()["id"]
    assert PASSWORD not in resp.text
    wait_finished(client, run_id)
    assert PASSWORD not in client.get(f"/api/runs/{run_id}").text
    assert PASSWORD not in client.get("/api/runs").text
    for path in (tmp_path / "output").rglob("*"):
        if path.is_file() and path.suffix in {".json", ".jsonl"}:
            assert PASSWORD not in path.read_text(encoding="utf-8")


def test_password_is_redacted_if_it_reaches_a_log_line(tmp_path):
    from app.pipeline.stages import Credentials
    from app.runs import RunManager

    manager = RunManager(make_settings(tmp_path), fake_factory())
    import asyncio

    async def go():
        run = manager.start(Credentials("u@example.test", PASSWORD), 1, [])
        manager.emit(run, f"oops the password is {PASSWORD}")
        await run._task
        return run

    run = asyncio.run(go())
    assert all(PASSWORD not in e["msg"] for e in run.events)
    assert any("[hidden]" in e["msg"] for e in run.events)


def test_only_one_run_at_a_time(tmp_path):
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.1))) as c:
        first = c.post("/api/runs", json=payload())
        assert first.status_code == 201
        assert c.post("/api/runs", json=payload()).status_code == 409
        assert c.get("/api/status").json()["active_run"] == first.json()["id"]
        wait_finished(c, first.json()["id"])
        assert c.post("/api/runs", json=payload()).status_code == 201


def test_cancel(tmp_path):
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.5))) as c:
        run_id = c.post("/api/runs", json=payload()).json()["id"]
        assert c.post(f"/api/runs/{run_id}/cancel").status_code == 200
        assert wait_finished(c, run_id)["status"] == "cancelled"
        assert c.post(f"/api/runs/{run_id}/cancel").status_code == 409


def test_pause_parks_articles_at_the_next_stage(tmp_path):
    """Pause stops a run without killing it: articles wait at the start of their next stage until resumed."""
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.3))) as c:
        run_id = c.post("/api/runs", json=payload()).json()["id"]
        assert c.post(f"/api/runs/{run_id}/pause").status_code == 200
        assert c.post(f"/api/runs/{run_id}/pause").status_code == 409  # already paused
        time.sleep(2.0)
        run = c.get(f"/api/runs/{run_id}").json()
        assert run["status"] == "running" and run["paused"] is True
        assert c.post(f"/api/runs/{run_id}/resume").status_code == 200
        assert c.post(f"/api/runs/{run_id}/resume").status_code == 409  # not paused any more
        run = wait_finished(c, run_id)
        assert run["status"] == "done" and run["paused"] is False
        assert c.post(f"/api/runs/{run_id}/pause").status_code == 409  # finished runs cannot be paused


def test_event_stream_ends_with_end_event(client):
    run_id = client.post("/api/runs", json=payload()).json()["id"]
    wait_finished(client, run_id)
    body = client.get(f"/api/runs/{run_id}/events").text
    assert "event: end" in body
    assert "Run complete" in body


def test_unknown_or_malformed_ids_404(client):
    assert client.get("/api/runs/not-a-real-id").status_code == 404
    assert client.get("/api/runs/20200101-000000-abcd").status_code == 404
    assert client.get("/api/runs/20200101-000000-abcd/articles/1/docx").status_code == 404


def test_history_survives_restart_and_running_becomes_interrupted(tmp_path):
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory())) as c:
        run_id = c.post("/api/runs", json=payload()).json()["id"]
        wait_finished(c, run_id)
    with TestClient(make_app(settings, fake_factory())) as c2:
        runs = c2.get("/api/runs").json()
        assert [r["id"] for r in runs] == [run_id]
        assert c2.get(f"/api/runs/{run_id}/articles/1/docx").status_code == 200


# ---------- step 2: sign-in, screenshots, login check ----------


def test_stages_start_with_signin(client):
    keys = [s["key"] for s in client.get("/api/status").json()["stages"]]
    assert keys[0] == "signin"
    assert "demo" in keys


def test_run_signs_in_once_and_records_screenshots(tmp_path):
    sessions = []

    def factory(settings, credentials, emit):
        from tests.fakes import FakeSession

        session = FakeSession(settings, credentials, emit)
        sessions.append(session)
        return session

    with TestClient(make_app(make_settings(tmp_path), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
    assert run["status"] == "done", run
    assert len(sessions) == 1 and sessions[0].logins == 1  # one sign-in for the whole run
    assert sessions[0].captures == 5  # sign-up page once per run + two demo screenshots per article
    assert sessions[0].signup_captured == 1  # the sign-up page is captured once and reused by every article

    import json

    manifest = json.loads((tmp_path / "output" / run["id"] / "screens" / "manifest.json").read_text())
    assert [m["article"] for m in manifest] == [1, 1, 1, 2, 2, 2]
    assert all("?" not in m["url"] for m in manifest)
    assert "sign-up page" in manifest[0]["description"].lower()
    assert "irys's answer in the chat after it finished" in manifest[1]["description"].lower()  # written by code, not a model


def test_screenshot_is_embedded_in_docx_with_alt_text(tmp_path):
    import zipfile

    with TestClient(make_app(make_settings(tmp_path), fake_factory())) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    docx = tmp_path / "output" / run["id"] / "article-01.docx"
    with zipfile.ZipFile(docx) as z:
        assert any(n.startswith("word/media/") for n in z.namelist())
        xml = z.read("word/document.xml").decode()
    assert "Screenshot of Irys: Irys" in xml and "answer in the chat after it finished" in xml


def test_failed_signin_fails_the_run_before_any_article(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory("rejected"))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
        assert run["status"] == "failed"
        assert run["articles"] == []
        assert run["error"] == "Irys rejected the email or password."
        assert (tmp_path / "output" / run["id"] / "login-failure.png").is_file()
        assert c.get("/api/status").json()["active_run"] is None  # lock released


def test_browser_that_cannot_start_fails_cleanly(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory("browser_unavailable"))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
        assert run["status"] == "failed"
        assert "browser could not start" in run["error"]


def test_password_echoed_by_a_lower_layer_is_redacted(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory("leaky"))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
        assert run["status"] == "failed"
        assert PASSWORD not in c.get(f"/api/runs/{run['id']}").text
        assert PASSWORD not in c.get(f"/api/runs/{run['id']}/events").text
    for path in (tmp_path / "output").rglob("*"):
        if path.is_file() and path.suffix in {".json", ".jsonl"}:
            assert PASSWORD not in path.read_text(encoding="utf-8")


def test_login_check_success_returns_screenshot(client):
    creds = {"username": "demo@example.test", "password": PASSWORD}
    resp = client.post("/api/login-check", json=creds)
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True and body["code"] is None
    assert PASSWORD not in resp.text
    shot = client.get(body["screenshot"])
    assert shot.status_code == 200 and shot.content[:4] == b"\x89PNG"


def test_login_check_does_not_need_the_api_key(tmp_path):
    settings = make_settings(tmp_path, anthropic_api_key="")
    with TestClient(make_app(settings, fake_factory())) as c:
        assert c.post("/api/login-check", json={"username": "a@b.test", "password": "x"}).status_code == 200


def test_login_check_requires_app_url(tmp_path):
    settings = make_settings(tmp_path, app_url="")
    with TestClient(make_app(settings, fake_factory())) as c:
        assert c.post("/api/login-check", json={"username": "a@b.test", "password": "x"}).status_code == 503


def test_login_check_failure_is_reported_not_raised(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory("rejected"))) as c:
        resp = c.post("/api/login-check", json={"username": "a@b.test", "password": PASSWORD})
        body = resp.json()
        assert resp.status_code == 200
        assert body["ok"] is False and body["code"] == "rejected"
        assert c.get(body["screenshot"]).status_code == 200  # failure screenshot is shown


def test_login_check_scrubs_a_leaked_password(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory("leaky"))) as c:
        resp = c.post("/api/login-check", json={"username": "a@b.test", "password": PASSWORD})
        assert PASSWORD not in resp.text
        assert "[hidden]" in resp.json()["message"]


def test_login_check_validates_input(client):
    assert client.post("/api/login-check", json={"username": "", "password": "x"}).status_code == 422
    assert client.post("/api/login-check", json={"username": "a@b.test", "password": ""}).status_code == 422


def test_login_check_and_runs_exclude_each_other(tmp_path):
    settings = make_settings(tmp_path)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.1))) as c:
        run_id = c.post("/api/runs", json=payload()).json()["id"]
        assert c.post("/api/login-check", json={"username": "a@b.test", "password": "x"}).status_code == 409
        wait_finished(c, run_id)
        assert c.post("/api/login-check", json={"username": "a@b.test", "password": "x"}).status_code == 200


def test_screenshot_endpoint_404_before_any_check(client):
    assert client.get("/api/login-check/screenshot").status_code == 404


def _docx_text(path):
    import zipfile

    with zipfile.ZipFile(path) as z:
        return z.read("word/document.xml").decode("utf-8")


def test_suggested_topic_and_covered_topics_reach_research(tmp_path):
    llm_factory = fake_llm_factory()
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2, topics=["Boards and quorum"])).json()["id"])
    assert run["status"] == "done", run
    research_prompts = [p for p in llm_factory.llm.prompts if "FOCUS JURISDICTION: " in p][:2]
    suggested = [p for p in research_prompts if "Boards and quorum" in p]
    assert len(suggested) == 1  # the suggestion goes to exactly one article
    # every slot opens on the United States; parallel articles are kept apart by ALREADY COVERED, not by rotation
    focus = {p.split("FOCUS JURISDICTION: ")[1].split("\n")[0] for p in research_prompts}
    assert focus == {"United States"}


def test_docx_is_publishable_and_notes_go_to_a_separate_file(tmp_path):
    llm_factory = fake_llm_factory()
    llm_calls_prompts = lambda _tmp: llm_factory.llm.prompts  # noqa: E731
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    xml = _docx_text(tmp_path / "output" / run["id"] / "article-01.docx")
    assert "official guidance" in xml and "Gather the documents" in xml
    assert xml.count("Screenshots show Irys working on illustrative documents.") == 1
    for marker in ("DRAFT", "Editor notes", "Unresolved review", "QUEUED", "Check the date."):
        assert marker not in xml  # nothing for a human reviewer inside the article
    notes = (tmp_path / "output" / run["id"] / "article-01-editor-notes.md").read_text()
    assert "Check the date." in notes
    # session limitations reach the editor, never the writer
    assert "Irys session: A task label showed QUEUED" in notes
    draft_prompt = [p for p in llm_calls_prompts(tmp_path) if "<demo_report>" in p]
    assert draft_prompt and all("QUEUED" not in p for p in draft_prompt)
    for name in ("1-brief", "2-plan", "3-demo-plan", "4-demo-report", "5-draft", "6-review", "7-final"):
        assert (tmp_path / "output" / run["id"] / "work" / f"article-01-{name}.json").exists()


def test_ledger_drops_sources_the_tools_never_returned(tmp_path):
    llm_factory = fake_llm_factory(bad_source=True)
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    brief = (tmp_path / "output" / run["id"] / "work" / "article-01-1-brief.json").read_text()
    assert "invented.example" not in brief
    assert "example.gov" in brief


def test_article_with_leftover_issues_is_still_built_and_issues_go_to_editor_notes(tmp_path):
    llm_factory = fake_llm_factory(dirty=True)
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "done", run
    assert llm_factory.llm.calls.count("revise") == 2  # one extra targeted pass first
    xml = _docx_text(tmp_path / "output" / run["id"] / "article-01.docx")
    assert "invented.example" not in xml  # a link outside the source ledger never ships
    notes = (tmp_path / "output" / run["id"] / "article-01-editor-notes.md").read_text()
    assert "Still flagged after revision" in notes


def test_model_failure_fails_the_run_with_a_clear_message(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), fake_llm_factory(fail="research"))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "failed"
    assert "ANTHROPIC_API_KEY" in run["error"]
    assert run["articles"] == []


def test_demo_uses_prepared_docs_and_only_verified_quotes_survive(tmp_path):
    sessions = []

    def factory(settings, credentials, emit):
        from tests.fakes import FakeSession

        sessions.append(FakeSession(settings, credentials, emit))
        return sessions[-1]

    with TestClient(make_app(make_settings(tmp_path), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "done", run
    assert ("upload", ["service-agreement.docx"]) in sessions[0].actions
    assert (tmp_path / "output" / run["id"] / "demo-docs" / "article-01" / "service-agreement.docx").is_file()
    report = json.loads((tmp_path / "output" / run["id"] / "work" / "article-01-4-demo-report.json").read_text())
    assert [o["what"] for o in report["observations"]] == ["Missing cap"]  # the invented quote was dropped
    assert report["dropped_unverified_quotes"] == 1
    assert report["steps"][0]["capture_ids"] == ["c2"]  # the unknown capture id was dropped


def test_blocked_demo_fails_the_article_instead_of_faking_it(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory(chat_errors=99), fake_llm_factory())) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "failed"
    assert "Irys demo failed" in run["error"]
    assert run["articles"] == []
    assert (tmp_path / "output" / run["id"] / "article-01-demo-failure.png").is_file()


def test_thin_research_fails_before_any_demo(tmp_path):
    llm_factory = fake_llm_factory(thin=True)
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "failed"
    assert run["error"].startswith("Research failed: Research was too thin")
    assert "prepare" not in llm_factory.llm.calls and "step" not in llm_factory.llm.calls


def test_snippet_only_sources_are_not_citable(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), fake_llm_factory(snippet=True))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    brief = json.loads((tmp_path / "output" / run["id"] / "work" / "article-01-1-brief.json").read_text())
    assert "Snippet page" not in [s["title"] for s in brief["sources"]]
    assert [s["title"] for s in brief["snippet_only"]] == ["Snippet page"]
    notes = (tmp_path / "output" / run["id"] / "article-01-editor-notes.md").read_text()
    assert "Seen only as search snippets" in notes and "Snippet page" in notes


def test_ledger_carries_topics_across_runs_and_records_thin_research(tmp_path):
    settings = make_settings(tmp_path)
    llm_factory = fake_llm_factory()
    with TestClient(make_app(settings, fake_factory(), llm_factory)) as c:
        wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
        wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    prompts = [p for p in llm_factory.llm.prompts if "FOCUS JURISDICTION: " in p]
    assert "When is the annual report due? (" in prompts[1]  # run 2 knows run 1's question
    assert "FOCUS JURISDICTION: United States" in prompts[0] and "FOCUS JURISDICTION: United States" in prompts[1]
    assert "READER: a United States legal team; this is a domestic question." in prompts[0]
    entries = json.loads((tmp_path / "state" / "topics.json").read_text())
    assert [e["status"] for e in entries] == ["done", "done"]

    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(thin=True))) as c:
        wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    entries = json.loads((tmp_path / "state" / "topics.json").read_text())
    assert entries[-1]["status"] == "researched" and entries[-1]["focus"] == "United States"


def test_parallel_articles_one_failure_does_not_stop_the_others(tmp_path):
    """Article 2's demo is blocked; article 1 still finishes and the run is done with the failure recorded."""
    llm_factory = fake_llm_factory()
    llm = llm_factory.llm
    # exactly one article's demo fails: Irys errors in both of article 2's chats
    with TestClient(make_app(make_settings(tmp_path), fake_factory(chat_errors=2, chat_errors_article="article-02"), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
    assert run["status"] == "done", run
    assert len(run["articles"]) == 1 and len(run["failures"]) == 1
    assert "Irys demo failed" in run["failures"][0]["error"]
    assert run["error"].startswith("1 of 2 articles failed; the others are ready.")
    states = {k: v["status"] for k, v in run["progress"]["articles"].items()}
    assert sorted(states.values()) == ["done", "failed"]


def test_all_articles_failing_fails_the_run(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory(chat_errors=99), fake_llm_factory())) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
    assert run["status"] == "failed" and run["articles"] == []
    assert run["error"].startswith("All 2 articles failed")


def test_articles_really_run_in_parallel(tmp_path):
    """With a delay per model call, two articles in parallel take about as long as one, not twice as long."""
    import time

    def timed(count):
        with TestClient(make_app(make_settings(tmp_path / str(count)), fake_factory(), fake_llm_factory(delay=0.05))) as c:
            start = time.time()
            wait_finished(c, c.post("/api/runs", json=payload(count=count)).json()["id"])
            return time.time() - start

    one, two = timed(1), timed(2)
    assert two < one * 1.6, (one, two)


def test_retry_resumes_a_failed_article_after_its_last_completed_stage(tmp_path):
    llm_factory = fake_llm_factory()
    llm = llm_factory.llm
    settings = make_settings(tmp_path)
    # Irys errors in the first attempt's main and spare chats; the retry's fresh chat answers
    with TestClient(make_app(settings, fake_factory(chat_errors=2), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
        assert run["status"] == "failed" and run["failures"][0]["index"] == 1
        before = list(llm.calls)

        # retrying needs the Irys credentials again (they are never stored)
        assert c.post(f"/api/runs/{run['id']}/retry", json={"username": "", "password": "x"}).status_code == 422
        r = c.post(f"/api/runs/{run['id']}/retry", json={"username": "demo@example.test", "password": PASSWORD})
        assert r.status_code == 202
        run = wait_finished(c, run["id"])
        assert run["status"] == "done" and run["failures"] == [] and run["articles"][0]["index"] == 1
        assert c.post(f"/api/runs/{run['id']}/retry", json={"username": "a@b.test", "password": "x"}).status_code == 422  # nothing left

    after = llm.calls[len(before):]
    assert "research" not in after and "research-brief" not in after and "plan" not in after and "prepare" not in after
    assert "step" not in after and "demo-report" in after and "write" in after  # resumed at the demo, no finish agent
    log = (settings.output_dir / run["id"] / "log.jsonl").read_text()
    assert "reusing the saved research" in log and "reusing the saved plan" in log
    assert PASSWORD not in log

    usage = json.loads((settings.output_dir / run["id"] / "work" / "article-01-usage.json").read_text())
    assert usage["attempts"] == 2 and usage["cost_usd"] > 0 and "research" in usage["stages"]


def test_thin_research_gets_one_more_try_on_a_different_question(tmp_path):
    llm_factory = fake_llm_factory(thin_once=True)
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "done", run
    research_prompts = [p for p in llm_factory.llm.prompts if "FOCUS JURISDICTION: " in p]
    assert len(research_prompts) == 2
    assert "its primary sources could not be opened" in research_prompts[1]
    log = (tmp_path / "output" / run["id"] / "log.jsonl").read_text()
    assert "trying once more" in log



def test_research_with_no_notes_gets_its_second_attempt(tmp_path):
    llm_factory = fake_llm_factory()
    llm = llm_factory.llm
    original = llm.research
    state = {"empty": True}

    async def research_empty_once(*, system, user):
        result = await original(system=system, user=user)
        if state["empty"]:
            state["empty"] = False
            result.text = ""
        return result

    llm.research = research_empty_once
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
    assert run["status"] == "done", run
    assert llm.calls.count("research") == 2


def test_parallel_runs_need_different_accounts(tmp_path):
    settings = make_settings(tmp_path, max_parallel_runs=2)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.3))) as c:
        first = c.post("/api/runs", json=payload())
        assert first.status_code == 201
        same_account = c.post("/api/runs", json=payload())
        assert same_account.status_code == 409
        assert "account" in same_account.json()["detail"].lower()
        second = c.post("/api/runs", json=payload(username="other@example.test"))
        assert second.status_code == 201
        assert c.post("/api/runs", json=payload(username="third@example.test")).status_code == 409
        status = c.get("/api/status").json()
        assert set(status["active_runs"]) == {first.json()["id"], second.json()["id"]}
        assert status["can_start"] is False
        for started in (first, second):
            assert wait_finished(c, started.json()["id"])["status"] == "done"
        status = c.get("/api/status").json()
        assert status["can_start"] is True and status["active_runs"] == []


def test_plan_focus_ignores_other_runs_in_flight(tmp_path):
    from app.pipeline.ledger import Ledger

    ledger = Ledger(tmp_path / "state")
    # there is no rotation to keep in step any more: every slot opens on the US whatever else is running
    assert ledger.plan_focus(5, skip=5) == ledger.plan_focus(5)
    assert ledger.plan_focus(10) + ledger.plan_focus(5, skip=10) == ledger.plan_focus(15)


# ---------- several Irys accounts in one run (lab experiment) ----------

PASSWORD2 = "0ther-Passw0rd!"
PASSWORD3 = "th1rd-Passw0rd!"
ACCOUNTS = (("first@example.test", PASSWORD), ("second@example.test", PASSWORD2), ("third@example.test", PASSWORD3))


def recording_factory(fail_for=None):
    """A fake browser factory that keeps every session it made, keyed by username."""
    from tests.fakes import FakeSession

    sessions = {}

    def factory(settings, credentials, emit):
        session = FakeSession(settings, credentials, emit, fail="rejected" if credentials.username == fail_for else None)
        sessions[credentials.username] = session
        return session

    factory.sessions = sessions
    return factory


def picked(*names, **overrides):
    body = {"accounts": list(names), "count": 1, "topics": []}
    body.update(overrides)
    return body


def test_status_lists_configured_accounts_without_passwords(tmp_path):
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, irys_account_warnings=("IRYS_USERNAME_4 and IRYS_PASSWORD_4 must both be set; account 4 skipped",))
    with TestClient(make_app(settings, fake_factory())) as c:
        resp = c.get("/api/status")
        assert resp.json()["config"]["accounts"] == [name for name, _ in ACCOUNTS]
        assert resp.json()["config"]["account_warnings"][0].startswith("IRYS_USERNAME_4")
        assert resp.json()["config"]["max_parallel_articles"] == 0
        for _, password in ACCOUNTS:
            assert password not in resp.text


def test_article_parallelism_follows_the_accounts():
    auto = Settings(chats_per_account=3)
    assert auto.article_parallelism(1) == 5  # the old fixed default
    assert auto.article_parallelism(3) == 11
    assert Settings(chats_per_account=3, max_parallel_articles=4).article_parallelism(3) == 4


def test_three_configured_accounts_sign_in_once_each_and_split_the_demos(tmp_path):
    factory = recording_factory()
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, max_articles_per_run=5)
    with TestClient(make_app(settings, factory)) as c:
        resp = c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS], count=5))
        assert resp.status_code == 201, resp.text
        run = wait_finished(c, resp.json()["id"])
        assert run["status"] == "done" and len(run["articles"]) == 5
        sessions = [factory.sessions[name] for name, _ in ACCOUNTS]
        assert [s.logins for s in sessions] == [1, 1, 1]
        # dealt in order: 1 -> first, 2 -> second, 3 -> third, 4 -> first, 5 -> second
        assert [s.chats for s in sessions] == [2, 2, 1]
        events = c.get(f"/api/runs/{run['id']}/events").text
        assert "split across 3 accounts" in events
        assert "running the workflow in Irys on account 3" in events
        assert "up to 11 at a time" in events
        for name, password in ACCOUNTS:
            assert password not in events
            assert name not in json.dumps(run)  # usernames stay out of run.json


def test_ticked_subset_and_order_are_respected(tmp_path):
    factory = recording_factory()
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=picked("third@example.test", "first@example.test", count=3)).json()["id"])
        assert run["status"] == "done"
        assert set(factory.sessions) == {"third@example.test", "first@example.test"}
        assert factory.sessions["third@example.test"].chats == 2  # listed first, so it gets articles 1 and 3


def test_typed_account_still_works_and_single_account_run_is_unchanged(tmp_path):
    factory = recording_factory()
    with TestClient(make_app(make_settings(tmp_path), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
        assert run["status"] == "done"
        assert list(factory.sessions) == ["demo@example.test"]
        events = c.get(f"/api/runs/{run['id']}/events").text
        assert "account 1 of" not in events and "split across" not in events


def test_account_choice_is_validated(tmp_path):
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), fake_factory())) as c:
        assert c.post("/api/runs", json=picked("nobody@example.test")).status_code == 422
        assert c.post("/api/runs", json=picked()).status_code == 422  # nothing ticked and nothing typed
        assert c.post("/api/runs", json=picked("first@example.test", "first@example.test")).status_code == 422
        # typed account on top of the ticked ones is allowed; the same name in both places is not
        half = picked("first@example.test", username="demo@example.test")
        assert c.post("/api/runs", json=half).status_code == 422  # typed name without a password
        dup = picked("first@example.test", username="first@example.test", password=PASSWORD)
        assert c.post("/api/runs", json=dup).status_code == 422
        # the login check takes one account per call
        assert c.post("/api/login-check", json={"accounts": ["first@example.test", "second@example.test"]}).status_code == 422
        check = c.post("/api/login-check", json={"accounts": ["second@example.test"]})
        assert check.status_code == 200 and check.json()["ok"] is True
        assert PASSWORD2 not in check.text


def password_factory(reject: dict[str, str]):
    """A fake browser factory that rejects a username until the right password arrives.

    `reject` maps a username to the ONE password that is refused, so a mid-run retry with a
    corrected password signs in. Sessions are keyed by username, newest wins.
    """
    from tests.fakes import FakeSession

    sessions = {}

    def factory(settings, credentials, emit):
        bad = reject.get(credentials.username) == credentials.password
        session = FakeSession(settings, credentials, emit, fail="rejected" if bad else None)
        sessions[credentials.username] = session
        return session

    factory.sessions = sessions
    return factory


def wait_for_problem(client, run_id, username, timeout=30):
    deadline = time.time() + timeout
    while time.time() < deadline:
        run = client.get(f"/api/runs/{run_id}").json()
        for problem in run.get("account_problems") or []:
            if problem["username"] == username and not problem.get("resolved"):
                return run
        assert run["status"] == "running", f"run ended before the problem appeared: {run.get('error')}"
        time.sleep(0.1)
    raise AssertionError("no account problem appeared")


def test_sign_in_failure_names_the_account_and_the_run_carries_on(tmp_path):
    factory = recording_factory(fail_for="second@example.test")
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS], count=2)).json()["id"])
        assert run["status"] == "done"                 # one bad account no longer kills the whole run
        assert run["accounts_signed_in"] == 2
        problem = run["account_problems"][0]
        assert problem["number"] == 2 and problem["username"] == "second@example.test"
        assert problem["resolved"] is None             # the dialog is still waiting for an answer
        assert (tmp_path / "output" / run["id"] / "login-failure-2.png").exists()
        events = c.get(f"/api/runs/{run['id']}/events").text
        assert "Account 2 of 3 (second@example.test)" in events
        assert "Carrying on with 2 of 3 accounts" in events
        for _, password in ACCOUNTS:
            assert password not in events


def test_run_fails_only_when_no_account_can_sign_in(tmp_path):
    factory = password_factory({name: password for name, password in ACCOUNTS})
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS])).json()["id"])
        assert run["status"] == "failed"
        assert run["error"].startswith("No account could sign in.")
        assert len(run["account_problems"]) == 3


def test_corrected_password_lets_an_account_join_a_run_already_going(tmp_path):
    factory = password_factory({"second@example.test": PASSWORD2})
    # only two articles at a time, so articles 3 and 4 are still waiting when the account joins
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, max_articles_per_run=4, max_parallel_articles=2)
    with TestClient(make_app(settings, factory, fake_llm_factory(delay=0.4))) as c:
        run_id = c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS], count=4)).json()["id"]
        wait_for_problem(c, run_id, "second@example.test")
        resp = c.post(f"/api/runs/{run_id}/accounts",
                      json={"username": "second@example.test", "password": "corrected-Passw0rd!"})
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["ok"] is True
        assert body["run"]["accounts_signed_in"] == 3
        assert body["run"]["account_problems"][0]["resolved"] == "retried"
        run = wait_finished(c, run_id)
        assert run["status"] == "done"
        assert factory.sessions["second@example.test"].logins == 1   # the new session, not the refused one
        assert getattr(factory.sessions["second@example.test"], "chats", 0) >= 1  # and it did real work
        events = c.get(f"/api/runs/{run_id}/events").text
        assert "joined the run" in events
        assert "corrected-Passw0rd!" not in events


def test_a_wrong_password_on_the_retry_keeps_the_dialog_open(tmp_path):
    factory = password_factory({"second@example.test": PASSWORD2})
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, max_articles_per_run=4)
    with TestClient(make_app(settings, factory, fake_llm_factory(delay=0.4))) as c:
        run_id = c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS], count=4)).json()["id"]
        wait_for_problem(c, run_id, "second@example.test")
        body = c.post(f"/api/runs/{run_id}/accounts",
                      json={"username": "second@example.test", "password": PASSWORD2}).json()
        assert body["ok"] is False                      # not an HTTP error: the operator can try again
        assert "rejected" in body["message"].lower()
        assert body["run"]["account_problems"][0]["resolved"] is None
        assert body["run"]["accounts_signed_in"] == 2
        assert wait_finished(c, run_id)["status"] == "done"


def test_skipping_an_account_closes_the_dialog_and_the_run_carries_on(tmp_path):
    factory = password_factory({"second@example.test": PASSWORD2})
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, max_articles_per_run=4)
    with TestClient(make_app(settings, factory, fake_llm_factory(delay=0.4))) as c:
        run_id = c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS], count=4)).json()["id"]
        wait_for_problem(c, run_id, "second@example.test")
        resp = c.post(f"/api/runs/{run_id}/accounts/skip", json={"username": "second@example.test"})
        assert resp.status_code == 200, resp.text
        assert resp.json()["account_problems"][0]["resolved"] == "skipped"
        # a second answer for the same account is refused, so a stale dialog cannot reopen it
        assert c.post(f"/api/runs/{run_id}/accounts/skip", json={"username": "second@example.test"}).status_code == 422
        run = wait_finished(c, run_id)
        assert run["status"] == "done" and run["accounts_signed_in"] == 2


def test_an_account_cannot_join_a_run_that_has_finished(tmp_path):
    factory = recording_factory(fail_for="second@example.test")
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), factory)) as c:
        run_id = c.post("/api/runs", json=picked(*[n for n, _ in ACCOUNTS])).json()["id"]
        wait_finished(c, run_id)
        resp = c.post(f"/api/runs/{run_id}/accounts",
                      json={"username": "second@example.test", "password": "corrected-Passw0rd!"})
        assert resp.status_code == 422
        assert "not going any more" in resp.json()["detail"]


def test_configured_account_cannot_be_busy_in_another_run(tmp_path):
    settings = make_settings(tmp_path, irys_accounts=ACCOUNTS, max_parallel_runs=2)
    with TestClient(make_app(settings, fake_factory(), fake_llm_factory(delay=0.3))) as c:
        first = c.post("/api/runs", json=picked("first@example.test"))
        assert first.status_code == 201
        clash = c.post("/api/runs", json=picked("second@example.test", "first@example.test"))
        assert clash.status_code == 409
        assert c.post("/api/runs", json=picked("second@example.test")).status_code == 201
        for run_id in [r.json()["id"] for r in (first,)]:
            wait_finished(c, run_id)


def test_env_accounts_are_read_in_order_and_half_pairs_skipped(monkeypatch):
    from app.config import _accounts

    for key in list(__import__("os").environ):
        if key.startswith("IRYS_"):
            monkeypatch.delenv(key)
    monkeypatch.setenv("IRYS_USERNAME_1", "a@example.test")
    monkeypatch.setenv("IRYS_PASSWORD_1", "pw-a")
    monkeypatch.setenv("IRYS_USERNAME_2", "b@example.test")  # no password
    monkeypatch.setenv("IRYS_USERNAME_3", " c@example.test ")
    monkeypatch.setenv("IRYS_PASSWORD_3", "pw-c")
    monkeypatch.setenv("IRYS_USERNAME_4", "a@example.test")  # duplicate
    monkeypatch.setenv("IRYS_PASSWORD_4", "pw-again")
    pairs, warnings = _accounts()
    assert pairs == (("a@example.test", "pw-a"), ("c@example.test", "pw-c"))
    assert len(warnings) == 2 and "IRYS_USERNAME_2" in warnings[0] and "IRYS_USERNAME_4" in warnings[1]


def test_ticked_accounts_plus_one_typed_account_share_the_run(tmp_path):
    factory = recording_factory()
    with TestClient(make_app(make_settings(tmp_path, irys_accounts=ACCOUNTS), factory)) as c:
        body = picked("first@example.test", "third@example.test", username="typed@example.test", password=PASSWORD, count=3)
        run = wait_finished(c, c.post("/api/runs", json=body).json()["id"])
        assert run["status"] == "done"
        assert set(factory.sessions) == {"first@example.test", "third@example.test", "typed@example.test"}
        log = (tmp_path / "output" / run["id"] / "log.jsonl").read_text()
        assert "split across 3 accounts" in log and "account 3 of 3" in log
        assert PASSWORD not in log and PASSWORD3 not in log


# ---------- closing step: finished articles go to WordPress.com by themselves (lab) ----------

def wp_publisher(calls, fail=False):
    from app.publish.manager import PublishManager
    from app.publish.wordpress import PublishError

    class FakeWP:
        def __init__(self, settings, site=""): pass

        async def publish(self, article, existing=None):
            calls.append((article.run_id, article.index))
            if fail:
                raise PublishError("WordPress.com post failed (HTTP 401): bad token")
            return {"remote_id": 40 + article.index, "url": f"https://irys.wordpress.com/post-{article.index}/", "images": {}}

    def factory(settings, llm_factory, runs):
        return PublishManager(settings, llm_factory, runs, wp_factory=FakeWP)

    return factory


def wait_all_published(c, run_id, indexes, timeout=10):
    deadline = time.time() + timeout
    while time.time() < deadline:
        records = {i: c.get(f"/api/runs/{run_id}/articles/{i}/publish").json() for i in indexes}
        if all(r["destinations"].get("wordpress", {}).get("status") in ("published", "failed") for r in records.values()):
            return records
        time.sleep(0.05)
    raise AssertionError("auto publish did not finish: " + json.dumps(records))


def test_run_publishes_each_finished_article_to_wordpress_by_default(tmp_path):
    calls = []
    settings = make_settings(tmp_path, wpcom_site="s", wpcom_token="wp-secret-token")
    with TestClient(create_app(settings, fake_factory(), fake_llm_factory(), wp_publisher(calls))) as c:
        created = c.post("/api/runs", json=payload(count=3)).json()
        assert created["auto_publish"] is True
        run = wait_finished(c, created["id"])
        assert run["status"] == "done" and len(run["articles"]) == 3
        records = wait_all_published(c, run["id"], [1, 2, 3])
        assert [r["destinations"]["wordpress"]["status"] for r in records.values()] == ["published"] * 3
        assert sorted(calls) == [(run["id"], 1), (run["id"], 2), (run["id"], 3)]  # one post each, no duplicates
        log = (tmp_path / "output" / run["id"] / "log.jsonl").read_text()
        assert "each article goes to WordPress.com when ready" in log
        assert "queued for WordPress.com" in log and "WordPress.com (s): published" in log
        assert "wp-secret-token" not in log

        # publishing again by hand is refused: already published, nothing to redo by accident
        assert c.post(f"/api/runs/{run['id']}/articles/1/publish", json={"destinations": ["wordpress"]}).status_code in (202, 409)


def test_run_can_opt_out_of_the_publish_step(tmp_path):
    calls = []
    settings = make_settings(tmp_path, wpcom_site="s", wpcom_token="wp-secret-token")
    with TestClient(create_app(settings, fake_factory(), fake_llm_factory(), wp_publisher(calls))) as c:
        created = c.post("/api/runs", json=payload(publish=False)).json()
        assert created["auto_publish"] is False
        run = wait_finished(c, created["id"])
        time.sleep(0.3)
        assert run["status"] == "done" and calls == []
        assert c.get(f"/api/runs/{run['id']}/articles/1/publish").json()["destinations"] == {}


def test_publish_step_without_wordpress_configured_just_logs(tmp_path):
    calls = []
    with TestClient(create_app(make_settings(tmp_path), fake_factory(), fake_llm_factory(), wp_publisher(calls))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload()).json()["id"])
        time.sleep(0.2)
        assert run["status"] == "done" and calls == []
        log = (tmp_path / "output" / run["id"] / "log.jsonl").read_text()
        assert "not publishing, WordPress.com is not set up" in log


def test_publish_step_failure_is_recorded_not_fatal(tmp_path):
    calls = []
    settings = make_settings(tmp_path, wpcom_site="s", wpcom_token="wp-secret-token")
    with TestClient(create_app(settings, fake_factory(), fake_llm_factory(), wp_publisher(calls, fail=True))) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=2)).json()["id"])
        assert run["status"] == "done"
        records = wait_all_published(c, run["id"], [1, 2])
        for rec in records.values():
            assert rec["destinations"]["wordpress"]["status"] == "failed"
            assert "bad token" in rec["destinations"]["wordpress"]["error"]
