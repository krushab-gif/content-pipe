"""The flavour layer: a sector run fills every prompt for its reader, the general run keeps today's wording and
stays out of the three sectors, and the ledger tags sector entries additively."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.pipeline import agents, flavours
from tests.fakes import fake_factory, fake_llm_factory
from tests.test_api import make_app, make_settings, payload, wait_finished

PROMPTS = sorted(p.name for p in (Path(agents.__file__).parent / "prompts").glob("*.md"))


def _read(name: str, key: str) -> str:
    token = flavours.current.set(key)
    try:
        return agents._read(name)
    finally:
        flavours.current.reset(token)


@pytest.mark.parametrize("key", flavours.KEYS)
def test_every_prompt_fills_for_every_flavour(key):
    for name in PROMPTS:
        text = _read(name, key)
        assert "{{" not in text and "}}" not in text, (key, name)


def test_unfilled_token_is_refused():
    with pytest.raises(ValueError):
        flavours.fill("hello {{NOPE}}", flavours.get("default"))


def test_default_keeps_todays_wording_and_excludes_the_sectors():
    common = _read("common.md", "default")
    assert "legal teams (in-house and law firms) in the United States, the United Kingdom and India" in common
    research = _read("research.md", "default")
    assert "Audience: in-house legal teams and law-firm lawyers in the United States. The United Kingdom" in research
    assert "THIS RUN IS" not in research
    pre = _read("topic-pre-pass.md", "default")
    assert ("The reader of every article is a United States legal team: in-house counsel or a law-firm lawyer "
            "advising a US business.") in pre
    assert "Write for a busy legal team that arrived" in _read("write.md", "default")
    for text in (research, pre):
        assert "Sector runs exist for healthcare, financial services and startups" in text
        for sector in flavours.KEYS[1:]:
            assert flavours.get(sector).exclusion in text
        assert "is still yours" in text


def test_sector_prompts_carry_the_scope_and_the_other_exclusions():
    for key in flavours.KEYS[1:]:
        flavour = flavours.get(key)
        pre = _read("topic-pre-pass.md", key)
        assert f"THIS RUN IS THE {flavour.label.upper()} RUN" in pre
        assert flavour.scope in pre and flavour.guardrail in pre
        assert flavour.exclusion not in pre  # a run is never told to stay out of itself
        for other in flavours.KEYS[1:]:
            if other != key:
                assert flavours.get(other).exclusion in pre
        assert "skip it and choose another" in pre
        assert f"The reader of every article is {flavour.reader}" in pre
        assert flavour.readers in _read("common.md", key)
        assert f"Audience: in-house legal teams and law-firm lawyers in the United States serving" in _read("research.md", key)
        assert "Write for a busy legal team serving" in _read("write.md", key)


def test_startup_questions_are_kept_out_of_financial_services():
    fin = flavours.get("financial-services")
    assert "SAFEs" in fin.guardrail and "never take it here" in fin.guardrail
    assert "venture fund" in fin.guardrail.lower()  # the fund's own questions may land here


def test_status_lists_the_flavours(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory())) as c:
        listed = c.get("/api/status").json()["flavours"]
    assert [f["key"] for f in listed] == list(flavours.KEYS)
    assert listed[1]["reader"] == "a United States legal team serving the healthcare sector"


def test_unknown_flavour_is_rejected(tmp_path):
    with TestClient(make_app(make_settings(tmp_path), fake_factory())) as c:
        response = c.post("/api/runs", json=payload(flavour="crypto"))
    assert response.status_code == 422


def test_sector_run_reaches_research_and_the_ledger(tmp_path):
    llm_factory = fake_llm_factory()
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=1, flavour="healthcare")).json()["id"])
    assert run["status"] == "done", run
    assert run["flavour"] == "healthcare"
    research = [p for p in llm_factory.llm.prompts if "FOCUS JURISDICTION: " in p]
    assert research and all("READER: a United States legal team serving the healthcare sector" in p for p in research)
    assert all("THIS RUN: the Healthcare run" in p for p in research)
    pre_pass = [p for p in llm_factory.llm.prompts if "THIS RUN: 1 articles" in p]
    assert pre_pass and "This is the Healthcare run" in pre_pass[0]
    entries = json.loads((tmp_path / "state" / "topics.json").read_text())
    assert entries and all(e["flavour"] == "healthcare" for e in entries)


def test_default_run_writes_no_flavour_field(tmp_path):
    llm_factory = fake_llm_factory()
    with TestClient(make_app(make_settings(tmp_path), fake_factory(), llm_factory)) as c:
        run = wait_finished(c, c.post("/api/runs", json=payload(count=1)).json()["id"])
    assert run["status"] == "done", run
    assert run["flavour"] == "default"
    research = [p for p in llm_factory.llm.prompts if "FOCUS JURISDICTION: " in p]
    assert research and all("READER: a United States legal team; this is a domestic question." in p for p in research)
    assert not any("THIS RUN: the" in p for p in research)
    entries = json.loads((tmp_path / "state" / "topics.json").read_text())
    assert entries and all("flavour" not in e for e in entries)
