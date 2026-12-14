from app.pipeline import checks


def test_lint_flags_banned_phrases_and_irys_title():
    blocks = [{"type": "paragraph", "text": "It's important to note that this is seamless."}]
    found = {f["quote"] for f in checks.lint("How Irys files taxes", blocks)}
    assert {"it's important to note", "seamless", "How Irys files taxes"} <= found


def test_lint_passes_clean_text():
    blocks = [{"type": "heading", "text": "Check the filing date", "level": 1}, {"type": "paragraph", "text": "File by June 1."}]
    assert checks.lint("How to file your report on time", blocks) == []


def test_unknown_urls_ignore_trailing_slash_and_fragment():
    blocks = [{"type": "paragraph", "text": "See [x](https://a.gov/rule/#part) and https://b.gov/other."}]
    found = checks.unknown_urls(blocks, {"https://a.gov/rule"})
    assert [f["quote"] for f in found] == ["https://b.gov/other"]


def test_private_hosts_are_never_fetched():
    assert checks._fetch_status("http://127.0.0.1:8000/")[0] is None
    assert checks._fetch_status("http://169.254.169.254/latest/meta-data/")[0] is None
    assert checks._fetch_status("file:///etc/passwd")[0] is None


def test_mechanical_requires_signup_step_and_no_draft_title():
    from app.pipeline.agents import mechanical

    brief = {"sources": []}
    article = {"title": "DRAFT - How to file", "blocks": [{"type": "paragraph", "text": "No account step."}]}
    problems = {f["problem"][:30] for f in mechanical(article, brief, set())}
    assert any("free Irys account" in p for p in {f["problem"] for f in mechanical(article, brief, set())})
    assert any(p.startswith("Do not put DRAFT") for p in problems)


def test_session_narration_in_the_body_is_flagged():
    from app.pipeline.agents import mechanical

    article = {"title": "What the rule means", "blocks": [
        {"type": "paragraph", "text": "In our test run the agent uploaded synthetic documents. [Try Irys](https://core.iqidis.ai/signup)"}]}
    quotes = {f["quote"].lower() for f in mechanical(article, {"sources": []}, set()) if "Narrates" in f["problem"]}
    assert {"in our test", "the agent", "synthetic documents"} <= quotes


def test_repeated_verification_hedges_are_blocking():
    from app.pipeline.agents import mechanical

    text = ("Confirm the date on the source. Verify this against the operative text. Check the amount in the legislation.gov.uk "
            "version. [Try Irys](https://core.iqidis.ai/signup)")
    problems = [f["problem"] for f in mechanical({"title": "T", "blocks": [{"type": "paragraph", "text": text}]}, {"sources": []}, set())]
    assert any("hedges" in p for p in problems)


def _para(text):
    return {"type": "paragraph", "text": text}


def test_structure_wants_answer_first_demo_early_and_faq():
    from app.pipeline.agents import structure_findings

    lecture = {"title": "A long history of the employment harassment regime in the United Kingdom since 1975 and beyond", "blocks": [
        {"type": "heading", "text": "Background", "level": 1},
        _para("word " * 400),
        {"type": "screenshot", "text": "c1"},
    ]}
    problems = " | ".join(f["problem"] for f in structure_findings(lecture))
    assert "Open with the direct answer" in problems
    assert "first half" in problems
    assert "Frequently asked questions" in problems
    assert "Title over" in problems

    good = {"title": "Do UK employers need new harassment policies?", "blocks": [
        _para("Yes. From 30 October employers must take all reasonable steps."),
        {"type": "screenshot", "text": "c1"},
        _para("word " * 200),
        {"type": "heading", "text": "Frequently asked questions", "level": 1},
        _para("Short answer."),
    ]}
    assert structure_findings(good) == []


def test_ledger_rotates_jurisdictions_and_remembers_topics(tmp_path):
    from app.pipeline.ledger import Ledger

    ledger = Ledger(tmp_path)
    seen = []
    for n in range(1, 5):
        focus = ledger.next_jurisdiction()
        seen.append(focus)
        ledger.record(run_id="r1", article=n, focus=focus, brief={"target_question": f"Q{n}?", "jurisdiction": focus})
    assert seen == ["United States", "United Kingdom", "India", "United States"]
    ledger.finish(run_id="r1", article=1, title="T1")
    covered = Ledger(tmp_path).covered()  # survives a new instance (i.e. a new run)
    assert "Q1? (United States)" in covered and len(covered) == 4



def test_screenshot_ids_echoed_from_the_review_rendering_are_normalised():
    from app.pipeline.agents import normalize

    art = {"blocks": [{"type": "screenshot", "text": "[SCREENSHOT c1]", "items": ["Gap table"]},
                      {"type": "screenshot", "text": "c2", "items": []}]}
    normalize(art)
    assert [b["text"] for b in art["blocks"]] == ["c1", "c2"]
    assert art["blocks"][0]["items"] == ["Gap table"]


def test_demo_framing_and_unverified_notes_are_flagged():
    from app.pipeline.agents import mechanical

    text = ("Example output, on invented sample documents rather than a real engagement (a fictional vendor). "
            "Enforcement depends on an order we have not verified. [Try Irys](https://core.iqidis.ai/signup)")
    quotes = {f["quote"].lower() for f in mechanical({"title": "T", "blocks": [{"type": "paragraph", "text": text}]}, {"sources": []}, set()) if "Narrates" in f["problem"]}
    assert {"invented sample", "fictional vendor", "rather than a real engagement", "we have not verified"} <= quotes
    plain = {"title": "T", "blocks": [{"type": "paragraph", "text": "The screenshots use sample documents. A director who has not verified their identity is unverified. [Try Irys](https://core.iqidis.ai/signup)"}]}
    assert not [f for f in mechanical(plain, {"sources": []}, set()) if "Narrates" in f["problem"]]


def test_first_irys_mention_per_section_links_to_irys_ai():
    from app.pipeline.agents import IRYS_HOME, link_irys

    blocks = [
        {"type": "paragraph", "parts": [{"text": "Use Irys to check. Irys returns a table."}]},
        {"type": "bullets", "items": ["Attach files in Irys", "Ask Irys again"]},
        {"type": "heading", "text": "Next step with Irys", "level": 1},
        {"type": "paragraph", "parts": [{"text": "Try "}, {"text": "Irys free", "url": "https://core.iqidis.ai/signup"}, {"text": " or read how Irys works."}]},
        {"type": "paragraph", "text": "Screenshots show Irys working.", "fixed": True},
        {"type": "heading", "text": "Sources", "level": 1},
        {"type": "paragraph", "parts": [{"text": "Irys docs"}]},
    ]
    link_irys(blocks)
    links = [(p["text"], p["url"]) for b in blocks for p in (b.get("parts") or []) if p.get("url")]
    assert links == [("Irys", IRYS_HOME), ("Irys free", "https://core.iqidis.ai/signup"), ("Irys", IRYS_HOME)]
    assert blocks[1]["items"] == ["Attach files in Irys", "Ask Irys again"]  # section already linked above
    assert blocks[0]["parts"][2]["text"] == " to check. Irys returns a table."  # only the first mention
    assert blocks[2]["text"] == "Next step with Irys"  # headings untouched
    assert blocks[4]["text"] == "Screenshots show Irys working."  # fixed note untouched


def test_signup_step_is_inserted_or_moved_to_open_the_irys_section():
    from app.pipeline.agents import SIGNUP_ID, ensure_signup_step

    shot = lambda i: {"type": "screenshot", "text": i, "items": []}  # noqa: E731
    para = lambda t: {"type": "paragraph", "text": t}  # noqa: E731
    # writer forgot it: inserted at the start of the paragraph run before the first screenshot
    blocks = ensure_signup_step([para("Answer."), {"type": "heading", "text": "Do it", "level": 1}, para("Attach files."), shot("c1")], True)
    kinds = [(b["type"], b.get("text", "")[:20]) for b in blocks]
    assert kinds[2][0] == "paragraph" and "core.iqidis.ai/signup" in blocks[2]["text"] and blocks[3]["text"] == SIGNUP_ID
    assert blocks[4]["text"] == "Attach files." and blocks[5]["text"] == "c1"
    # writer put it last: moved first
    blocks = ensure_signup_step([para("x"), shot("c1"), para("[trial](https://core.iqidis.ai/signup)"), shot("c0")], True)
    assert [b["text"] for b in blocks if b["type"] == "screenshot"] == ["c0", "c1"]
    # already right: unchanged
    good = [para("Sign up for a [trial](https://core.iqidis.ai/signup)."), shot("c0"), shot("c1")]
    assert ensure_signup_step([dict(b) for b in good], True) == good
    # no sign-up capture: nothing added
    assert ensure_signup_step([para("x"), shot("c1")], False) == [para("x"), shot("c1")]


def test_plan_focus_spreads_parallel_articles():
    from app.pipeline.ledger import AREAS, Ledger
    import tempfile
    from pathlib import Path

    ledger = Ledger(Path(tempfile.mkdtemp()))
    assert ledger.plan_focus(2) == [("United States", None), ("United Kingdom", None)]
    five = ledger.plan_focus(5)
    assert [j for j, _ in five] == ["United States", "United Kingdom", "India", "United States", "United Kingdom"]
    assert len({a for _, a in five}) == 5 and five[0][1] == AREAS[0]  # repeats get different practice areas
