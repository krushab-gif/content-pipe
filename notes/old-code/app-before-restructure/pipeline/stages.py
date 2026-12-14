"""Pipeline stages for ONE article.

Build status: every stage is real. `prepare` writes synthetic Word documents and a
demo plan; `demo` lets an agent operate the signed-in Irys workspace (upload, prompt,
inspect, follow up) while the code takes the screenshots and reads the page text; `write`
uses only that record. Fails closed: if the demo cannot be completed the article fails
instead of falling back to invented output. Hand-offs between stages are saved in
<run>/work/. The run manager and the UI do not know about stage internals:

    signin -> research -> plan -> demo -> write -> review -> build -> preview
"""

from __future__ import annotations

import asyncio
import contextlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable

from ..config import Settings
from . import agents
from .demo import DemoError, run_demo
from .ledger import Ledger
from .browser import ActionError, BrowserSession, Capture
from .credentials import Credentials
from .docx_builder import build_docx
from .llm import LLM
from .preview import docx_to_pdf, render_pages

# (key, label shown in the UI). Order matters.
STAGES: list[tuple[str, str]] = [
    ("signin", "Sign in to Irys"),
    ("research", "Research topics"),
    ("plan", "Plan the article"),
    ("prepare", "Prepare demo documents"),
    ("demo", "Run the workflow in Irys"),
    ("write", "Write the draft"),
    ("review", "Review"),
    ("build", "Build the .docx"),
    ("preview", "Render the preview"),
]

Emit = Callable[..., None]


@dataclass
class ArticleContext:
    settings: Settings
    credentials: Credentials
    run_dir: Path
    index: int  # 1-based
    total: int
    suggested_topic: str | None
    emit: Emit
    set_stage: Callable[[str], None]
    browser: BrowserSession
    llm: LLM
    covered: list[str] = field(default_factory=list)  # topics already written in this run
    focus: str | None = None  # jurisdiction planned for this article (parallel runs decide up front)
    area: str | None = None  # practice area, when a run has more articles than jurisdictions
    compose_lock: asyncio.Lock | None = None  # one article at a time in the shared Irys prompt box
    demo_slots: asyncio.Semaphore | None = None  # caps concurrent Irys demos on the shared test account

    @property
    def stem(self) -> str:
        return f"article-{self.index:02d}"


@dataclass
class ArticleResult:
    title: str
    docx: str  # file name inside the run dir
    pdf: str | None
    pages: list[str] = field(default_factory=list)  # preview images, relative to the run dir


def _append_manifest(shots_dir: Path, article_index: int, captures: list[Capture]) -> None:
    """screens/manifest.json records what every screenshot shows and where it came from."""
    manifest = shots_dir / "manifest.json"
    try:
        entries = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        entries = []
    for capture in captures:
        entries.append(
            {
                "article": article_index,
                "file": capture.path.name,
                "description": capture.description,
                "url": capture.url,
                "taken_at": capture.taken_at,
            }
        )
    manifest.write_text(json.dumps(entries, indent=2), encoding="utf-8")


def _load(work: Path, name: str) -> Any | None:
    """A saved hand-off, or None if this stage has not completed yet (resume checkpoints)."""
    try:
        return json.loads((work / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _saved_captures(run_dir: Path, stem: str, report: dict[str, Any]) -> list[dict[str, Any]]:
    """Screenshots of a completed demo, rebuilt from the saved report and the files in screens/."""
    out = []
    for cap in report.get("captures", []):
        n = int(cap["id"][1:])
        path = run_dir / "screens" / (f"{stem}-demo-00-signup.png" if n == 0 else f"{stem}-demo-{n:02d}.png")
        if path.exists():
            out.append({"id": cap["id"], "path": str(path), "description": cap["description"]})
    return out


async def run_article(ctx: ArticleContext) -> ArticleResult:
    """Runs one article. Every stage first checks for its saved hand-off in work/ and reuses it, so retrying a
    failed article resumes after the last completed stage instead of paying for research and writing again."""
    where = f"Article {ctx.index} of {ctx.total}"
    work = ctx.run_dir / "work"
    ledger = Ledger(ctx.settings.state_dir)

    def reuse(stage: str, what: str) -> None:
        ctx.set_stage(stage)
        ctx.emit(f"{where}: reusing the saved {what} (no new model calls)", stage=stage)

    # --- research: web search + fetch, then a structured brief with a verified source ledger ---
    brief = _load(work, f"{ctx.stem}-1-brief.json")
    notes_path = work / f"{ctx.stem}-1-research-notes.md"
    if brief and notes_path.exists():
        reuse("research", "research")
        notes = notes_path.read_text(encoding="utf-8")
    else:
        ctx.set_stage("research")
        ctx.emit(f"{where}: researching" + (f" (suggested: {ctx.suggested_topic})" if ctx.suggested_topic else ""), stage="research")
        focus = ctx.focus or ledger.next_jurisdiction()
        ctx.emit(f"{where}: focus jurisdiction {focus}" + (f", practice area {ctx.area}" if ctx.area else ""), stage="research")
        avoid: list[str] = []
        for attempt in (1, 2):
            try:
                brief, notes = await agents.research(
                    ctx.llm, suggested=ctx.suggested_topic if attempt == 1 else None,
                    covered=ctx.covered + ledger.covered() + avoid, jurisdiction=focus, area=ctx.area,
                )
                break
            except agents.ResearchError as exc:
                if exc.brief:  # remember the thin topic too, so later runs look elsewhere
                    ledger.record(run_id=ctx.run_dir.name, article=ctx.index, focus=focus, brief=exc.brief)
                if attempt == 2:
                    raise
                # One more try rather than losing the article: primary sources for some topics simply do not load
                # (seen with legislation.gov.uk and official gazettes), and a research turn can end without notes.
                if exc.brief:
                    avoid.append(f"{exc.brief.get('target_question') or exc.brief.get('topic')} (its primary sources could not be "
                                 "opened; choose a question whose official text you can fetch and read)")
                ctx.emit(f"{where}: research did not produce enough ({exc}); trying once more",
                         level="warn", stage="research")
        ledger.record(run_id=ctx.run_dir.name, article=ctx.index, focus=focus, brief=brief)
        agents.save_handoff(work, f"{ctx.stem}-1-brief.json", brief)
        notes_path.write_text(notes, encoding="utf-8")
        for rejected in brief["rejected_candidates"]:
            ctx.emit(f"{where}: skipped candidate \"{rejected['topic']}\": {rejected['reason']}", stage="research")
        for line in brief["unverified"]:
            ctx.emit(f"{where}: could not verify: {line}", level="warn", stage="research")
    ctx.covered.append(brief["topic"])
    ctx.emit(f"{where}: question \"{brief['target_question']}\" ({brief['jurisdiction']}), {len(brief['sources'])} verified sources", stage="research")

    # --- plan ---
    plan = _load(work, f"{ctx.stem}-2-plan.json")
    if plan:
        reuse("plan", "plan")
    else:
        ctx.set_stage("plan")
        ctx.emit(f"{where}: planning the article", stage="plan")
        plan = await agents.plan(ctx.llm, brief)
        agents.save_handoff(work, f"{ctx.stem}-2-plan.json", plan)
    ctx.emit(f"{where}: working title \"{plan['title']}\"", stage="plan")

    # --- prepare: synthetic documents and the exact instruction to give Irys ---
    docs_dir = ctx.run_dir / "demo-docs" / ctx.stem
    demo_plan = _load(work, f"{ctx.stem}-3-demo-plan.json")
    if demo_plan:
        reuse("prepare", "demo plan and documents")
    else:
        ctx.set_stage("prepare")
        ctx.emit(f"{where}: preparing demo documents", stage="prepare")
        demo_plan = await agents.prepare(ctx.llm, brief, plan)
        agents.save_handoff(work, f"{ctx.stem}-3-demo-plan.json", demo_plan)
    doc_names = agents.write_demo_docs(demo_plan, docs_dir)  # deterministic: rewritten from the plan either way
    ctx.emit(f"{where}: {len(doc_names)} synthetic document(s): {', '.join(doc_names)}", stage="prepare")

    # --- demo: an agent operates the signed-in workspace; the code records screenshots and page text ---
    saved_report = _load(work, f"{ctx.stem}-4-demo-report.json")
    if saved_report:
        reuse("demo", "Irys demo (screenshots and report)")
        demo = {k: v for k, v in saved_report.items() if k != "agent_summary"}
        captures = _saved_captures(ctx.run_dir, ctx.stem, saved_report)
    else:
        slots = ctx.demo_slots or contextlib.nullcontext()
        if ctx.demo_slots is not None and ctx.demo_slots.locked():
            ctx.emit(f"{where}: waiting for a free Irys slot", stage="demo")
        async with slots:
            demo, captures = await _run_demo_stage(ctx, where, work, plan, demo_plan, docs_dir, doc_names)

    # --- write ---
    evidence = agents.writer_view(demo)
    final = _load(work, f"{ctx.stem}-7-final.json")
    review_saved = _load(work, f"{ctx.stem}-6-review.json")
    article = _load(work, f"{ctx.stem}-5-draft.json")
    if final and review_saved:
        reuse("write", "draft")
    elif article:
        reuse("write", "draft")
    else:
        ctx.set_stage("write")
        ctx.emit(f"{where}: writing the draft", stage="write")
        article = agents.normalize(await agents.write(ctx.llm, brief, plan, evidence))
        agents.save_handoff(work, f"{ctx.stem}-5-draft.json", article)

    # --- review: three model reviewers + link check + lint, then one revision ---
    capture_ids = {c["id"] for c in demo["captures"]}
    if final and review_saved:
        reuse("review", "review")
        article = final
        findings, disputed, unresolved = review_saved["findings"], review_saved["disputed"], review_saved["unresolved"]
    else:
        ctx.set_stage("review")
        ctx.emit(f"{where}: review passes (accuracy, editorial, product claims) and link check", stage="review")
        findings = await agents.review(ctx.llm, article, brief, notes, evidence)
        actionable = [f for f in findings if f["severity"] != "note"]
        ctx.emit(f"{where}: {len(actionable)} finding(s) to address", stage="review")
        disputed: list[dict[str, str]] = []
        if actionable:
            revised = agents.normalize(await agents.revise(ctx.llm, article, findings, brief, evidence))
            disputed = revised.pop("disputed")
            article = revised
        unresolved = [f for f in agents.mechanical(article, brief, capture_ids) if f["severity"] == "must_fix"]
        if unresolved:  # one more targeted pass; whatever is left goes to the editor notes, the article is still built
            ctx.emit(f"{where}: {len(unresolved)} blocking check(s) still failing; revising again", level="warn", stage="review")
            revised = agents.normalize(await agents.revise(ctx.llm, article, unresolved, brief, evidence))
            disputed += revised.pop("disputed")
            article = revised
            unresolved = [f for f in agents.mechanical(article, brief, capture_ids) if f["severity"] == "must_fix"]
        agents.save_handoff(work, f"{ctx.stem}-6-review.json", {"findings": findings, "disputed": disputed, "unresolved": unresolved})
        agents.save_handoff(work, f"{ctx.stem}-7-final.json", article)
    agents.strip_unknown_links(article, brief)
    if unresolved:
        # Review never throws an article away: a human approves every article before it is published,
        # so remaining issues are listed for them instead.
        ctx.emit(f"{where}: {len(unresolved)} check(s) still flagged; listed in the editor notes for review", level="warn", stage="review")
        article["editor_notes"] = list(article.get("editor_notes") or []) + [
            f"Still flagged after revision: {f['problem']} (\"{f['quote'][:120]}\")" for f in unresolved
        ]

    # --- build: always rebuilt (no model calls) ---
    ctx.set_stage("build")
    ctx.emit(f"{where}: building the .docx", stage="build")
    title = article["title"]
    article["editor_notes"] = list(article.get("editor_notes") or []) + [f"Irys session: {l}" for l in demo.get("limitations", [])]
    (ctx.run_dir / f"{ctx.stem}-editor-notes.md").write_text(agents.editor_notes_md(article, brief, findings, disputed), encoding="utf-8")
    blocks = agents.docx_blocks(article, brief, captures)
    docx_path = build_docx(ctx.run_dir / f"{ctx.stem}.docx", title, blocks)
    agents.save_published_blocks(work, ctx.stem, ctx.run_dir, title, blocks)

    # --- preview ---
    ctx.set_stage("preview")
    ctx.emit(f"{where}: rendering the preview", stage="preview")
    pdf_path = await docx_to_pdf(docx_path)
    pages: list[str] = []
    if pdf_path is not None:
        pages = [
            f"preview/{name}"
            for name in await render_pages(pdf_path, ctx.run_dir / "preview", ctx.stem)
        ]
    if not pages:
        ctx.emit(f"{where}: preview could not be rendered; the .docx is still available", level="warn", stage="preview")

    ledger.finish(run_id=ctx.run_dir.name, article=ctx.index, title=title)
    return ArticleResult(
        title=title,
        docx=docx_path.name,
        pdf=pdf_path.name if pdf_path else None,
        pages=pages,
    )


async def _run_demo_stage(ctx, where, work, plan, demo_plan, docs_dir, doc_names):
    ctx.set_stage("demo")
    ctx.emit(f"{where}: running the workflow in Irys", stage="demo")
    # First step of the reader's Irys workflow: the public sign-up page (free trial), in a signed-out context.
    try:
        signup = await ctx.browser.capture_signup(ctx.run_dir / "screens" / f"{ctx.stem}-demo-00-signup.png")
    except ActionError as exc:
        raise DemoError(f"Could not capture the Irys sign-up page: {exc}") from None
    ctx.emit(f"{where}: captured the sign-up page", stage="demo")
    try:
        demo_run = await run_demo(
            llm=ctx.llm,
            browser=ctx.browser,
            system=agents.demo_system(),
            brief_text=agents.demo_brief(demo_plan, plan),
            docs_dir=docs_dir,
            doc_names=doc_names,
            shots_dir=ctx.run_dir / "screens",
            stem=ctx.stem,
            transcript=work / f"{ctx.stem}-4-demo-transcript.jsonl",
            emit=ctx.emit,
            compose_lock=ctx.compose_lock,
        )
    except DemoError:
        await ctx.browser.failure_screenshot(ctx.run_dir / f"{ctx.stem}-demo-failure.png")
        raise
    demo_run.captures.insert(0, {"id": agents.SIGNUP_ID, "path": str(signup.path), "description": signup.description,
                                 "url": signup.url, "taken_at": signup.taken_at})
    capture_objs = [
        Capture(path=Path(c["path"]), description=c["description"], url=c["url"], taken_at=c["taken_at"])
        for c in demo_run.captures
    ]
    _append_manifest(ctx.run_dir / "screens", ctx.index, capture_objs)
    ctx.emit(f"{where}: demo complete: {len(demo_run.captures)} screenshots, {len(demo_run.page_texts)} page reads", stage="demo")
    demo = await agents.demo_report(ctx.llm, demo_plan, demo_run)
    agents.save_handoff(work, f"{ctx.stem}-4-demo-report.json", {**demo, "agent_summary": demo_run.summary})
    if demo["dropped_unverified_quotes"]:
        ctx.emit(f"{where}: dropped {demo['dropped_unverified_quotes']} quote(s) that were not found verbatim on the page", level="warn", stage="demo")
    return demo, demo_run.captures
