# Irys content pipeline: project context for Claude Code

This file is the handoff from the design/build conversation in claude.ai. Read it fully before changing anything. The user builds this **step by step** and wants each decision surfaced as it becomes relevant, not settled up front.

## Goal

A local, Docker-based web app that runs an autonomous content agent for **Irys**, a legal AI workspace at https://core.iqidis.ai/ (product name Irys, domain iqidis). Each run researches a timely, practical topic based on real user problems, actually performs the workflow in Irys, captures screenshots, writes a reader-outcome article, reviews it, and produces a **.docx** the operator can preview and download in the same UI.

Explicitly **out of scope for now**: email delivery, cron/scheduling, publishing to a CMS. (If scheduling comes back later, a scheduler should just call the same `POST /api/runs`.)

The editorial and behavioural spec is `prompts/original-system-prompt.md` (the user's original monolithic prompt, unchanged). It is strong on: reader-job titles, no fabricated stats/penalties/features, real live product use, verification steps, no AI-filler, three review passes. It is weak on the items listed under "Known gaps in the prompt" below.

## Decisions already made (do not relitigate without asking)

- **No Cowork/Claude scheduled tasks.** Research showed they depend on the desktop app for browser use. Chosen instead: a UI with a Generate button, run locally in Docker.
- **Config split.** `.env` holds deployment settings: `ANTHROPIC_API_KEY`, `APP_URL`, optional `MODEL`, `MAX_ARTICLES_PER_RUN`, browser settings. The **form** holds only per-run input: which Irys account(s) to use, number of articles, optional suggested topics. Lab: Irys test accounts live in `.env` as `IRYS_USERNAME_n` / `IRYS_PASSWORD_n` pairs (n = 1, 2, ...); the form lists the usernames as checkboxes and never sees the passwords. With none configured, the form falls back to typed username + password held in memory for one run.
- **Suggested topics are candidates, not commands.** The agent still researches each, may skip a poor fit, fills remaining slots itself, uses the strongest if given more than needed.
- **Credentials never touch logs, run.json, API responses, or any model prompt.** Only browser code performs the login. Lab exception, decided 2026-10-20: Irys test-account passwords may sit in the lab `.env` (same class of secret as the API keys there; not in git) so a run can use several accounts; `/api/status` returns usernames only. Typed credentials are still held in memory for one run. Test account and synthetic documents only, never real customer data.
- **Port bound to 127.0.0.1** in compose because the form accepts credentials.
- **One run at a time** (real browser session plus API spend). A login check also claims the same lock.
- **Fail closed:** if sign-in fails, the run fails immediately with a specific message. Never fall back to a fake or "non-live" article silently.
- **Preview** = docx -> PDF (LibreOffice) -> PNG pages (pdftoppm), rendered as images in the UI. Iframe PDF was dropped because it is unreliable in headless browsers and on mobile.
- **docx via python-docx** (not docx-js), with alt text and real hyperlinks implemented by hand in `docx_builder.py`.
- Never solve or bypass CAPTCHAs. Never work around emailed-code login.

## 2026-10-04: question-led research and answer-first format

Goal: GEO/SEO. Articles get found and cited when lawyers search or ask Claude/ChatGPT. Human review then one-click publish, 2-3/week. Later distribution: irys.ai/university (canonical, static), WordPress.com (syndicated), Internet Archive, LexBlog (via hub RSS); then Substack/Medium. Word->HTML and publishing APIs deliberately deferred until content format is settled.
Research finds ONE real question for legal teams in the US, UK or India (`ledger.Ledger.next_jurisdiction` picks the least recently used one from `state/topics.json`; research may switch among the three with a reason). The ledger also feeds every past question into ALREADY COVERED (done ones forever, unfinished attempts for 3 days) and records thin-research attempts too. Seeded on 2026-10-04 from past runs' briefs. Research gate: >=2 fully read sources incl. >=1 primary. Brief has `target_question`, `question_variants`, `short_answer`, `related_questions`. Article order: question title (<75 chars) -> answer-first opening paragraph -> why it matters -> what to do -> Irys section with screenshots in the first half -> details -> FAQ -> short close with signup link. `agents.structure_findings` enforces opening paragraph, Irys in first half, FAQ (must_fix), title/opening/length (should_fix). The docx is publish-ready: no DRAFT banner; notes go to `article-NN-editor-notes.md`. Snippet-only sources are not citable. Max 2 'confirm/verify' hedges.

## 2026-09-30 changes

Model default is `claude-sonnet-5-5` (`MODEL` in .env). Articles are natural blog posts for lawyers: issue first, then how Irys helps (capabilities, 2-4 screenshots), not a walkthrough. Demo limitations go only to `article-NN-editor-notes.md` (never the docx); `agents.writer_view()` strips them from what the writer/reviewers see, and `NARRATION_RE` lint fails any session narration in the body. Screenshots blur `SCREENSHOT_MASK_SELECTORS` (CSS filter) instead of grey boxes.

## Real UI verified 2026-09-30 (in the Claude browser, user signed in)

Messages are `[data-message-id][data-role=user|assistant]`; older ones collapse with `content-visibility:auto` (innerText empty), so `browser.CONVERSATION_JS` clones each into an off-screen box. Body text is mostly a 30k-char history sidebar (why the first reads failed). Completion marker `Reasoning complete / Worked through N tasks / m:ss` drives `wait_for_irys` and `demo.irys_timings` (the only timing articles may state). Attach = `[data-role=attachments-button]` -> dialog with `input[type=file][multiple]`. Composer = single `textarea`; mode buttons Quick/Standard/Thorough; send button aria-label 'Click to enter prompt or press "Enter"'. UI map is in `app/pipeline/prompts/demo.md`.

## Current state (2026-10-04): working end to end against real Irys

Stages per article (`app/pipeline/stages.py::STAGES`), all real: `signin` (once per run) -> `research` -> `plan` -> `prepare` -> `demo` -> `write` -> `review` -> `build` -> `preview`. First publish-ready article: run `20261004-143021-e5bd` (India dark-pattern self-audit), approved by the user ("no changes needed"); it was rebuilt from its saved final draft after a now-fixed over-strict lint, and is marked so in its log.

Fail-closed points: sign-in; research gate (<2 fully read sources or no primary -> `ResearchError`); missing product facts; demo blocked/out of budget (`DemoError`); blocking checks surviving two revisions (`ReviewError`). Each fails the article with an operator message; nothing half-baked is delivered.

Cost/time per article on Sonnet 5.5: ~10-25 min, roughly $1-3 (research ~1M input tokens, mostly cached). Thorough mode in Irys can add ~8 min.

### File map

```
app/main.py                 FastAPI app factory create_app(settings, browser_factory, llm_factory); serve with uvicorn --factory
app/config.py               Settings + env loading
app/runs.py                 RunManager: lifecycle, events, persistence, redaction, cancel, lock; maps stage errors to messages
app/pipeline/stages.py      STAGES, ArticleContext, run_article() orchestration, screenshot manifest
app/pipeline/llm.py         AnthropicLLM: research() (web_search/web_fetch_20260209, pause_turn), structured() (json_schema, streamed), step() (demo tool loop, cached)
app/pipeline/agents.py      schemas, research/plan/prepare/demo_report/write/review/revise, writer_view, normalize, mechanical + structure checks, docx_blocks, editor_notes_md
app/pipeline/demo.py        run_demo(): tools (click/type/press/scroll/upload/wait/wait_for_irys/read_page/capture/finish), budgets, verified_quote, irys_timings
app/pipeline/checks.py      banned-phrase lint, URL extraction/normalisation, link checking (public hosts only)
app/pipeline/ledger.py      state/topics.json: covered questions, least-recently-used jurisdiction
app/pipeline/browser.py     PlaywrightSession: login, capture (blurred selectors), demo actions, CONVERSATION_JS, wait_for_irys
app/pipeline/prompts/*.md   stage prompts: common, research, plan, prepare, demo (real UI map), write, review, revise
app/pipeline/docx_builder.py, preview.py, login_check.py, credentials.py
prompts/product-facts.md    USER-MAINTAINED ground truth for Irys claims (copied into the image and mounted read-only)
prompts/original-system-prompt.md   the original spec, unchanged
tests/                      73 tests: test_api.py, test_checks.py, test_demo.py, test_publish.py, test_browser.py (real Chromium + mock_irys.py), fakes.py
```

### Endpoints

`GET /api/status` · `POST /api/login-check` · `GET /api/login-check/screenshot` · `GET /api/runs` · `POST /api/runs` · `GET /api/runs/{id}` · `POST /api/runs/{id}/cancel` · `POST /api/runs/{id}/pause` · `POST /api/runs/{id}/resume` · `GET /api/runs/{id}/events?after=N` (SSE) · `GET /api/runs/{id}/articles/{n}/docx|pdf` · `GET /api/runs/{id}/articles/{n}/pages/{p}` · `GET /`

### Run output layout (`output/<run_id>/`)

`article-NN.docx` (publish-ready), `article-NN.pdf`, `preview/article-NN-p-K.png`, `article-NN-editor-notes.md`, `screens/*.png` + `manifest.json`, `demo-docs/`, `work/` (all stage hand-offs incl. demo transcript), `article-NN-demo-failure.png` / `login-failure.png` on failure, `run.json`, `log.jsonl` (credential-free). `state/topics.json` is the topic ledger; `state/login-check/` the latest Test login screenshot.

### docx block types (`build_docx`)

`heading {text, level}` · `paragraph {text}` or `{parts:[{text},{text,url}]}` · `bullets {items}` · `image {path, alt, caption?}`. The writer's own block types are heading/paragraph/bullets/screenshot (`text` = capture id, `items[0]` = caption); `agents.docx_blocks` converts them and adds the fixed illustration note and Sources list.

### Run and test

```bash
cp .env.example .env && docker compose up --build      # http://localhost:8000
pip install -r requirements-dev.txt && playwright install chromium
pytest                    # 62 tests (about 50 s; the browser ones need playwright install chromium)
pytest -m "not browser"
```

`RunManager` and `create_app` accept injected `browser_factory` and `llm_factory`; tests use `tests/fakes.py::fake_factory(...)` and `fake_llm_factory(dirty=, bad_source=, thin=, snippet=, demo_outcome=, fail=, delay=)`.

## Verified vs not verified

**Verified:** Docker build and run on the user's Mac; real sign-in; the demo agent operating the real Workbench (upload, modes, send, wait, Sources panel, generated Word files, follow-ups); `CONVERSATION_JS` against a real chat; blurred screenshots; a full article approved by the user; 62 tests.

**Open risks:** legal accuracy still needs a human reviewer; research sometimes cites reproductions when official sources will not load; the demo agent is vision-driven, so UI changes need the map in `prompts/demo.md` updated; the test account has live integrations (follow-ups that draft emails are forbidden in prompts, but check the account if in doubt).

### What the real site is known to show

Public sign-in page (`/login?returnUrl=%2F`, Next.js on Vercel): heading "Sign in to your Irys workspace", an **Email \*** field, a **Continue** button, then "Or Continue With" **Google** and **SSO** buttons. Signup is at `/signup` ("Start your 7-day free trial"). Support: support@iqidis.ai. Meta description: "The complete legal AI workspace - research, drafting, workflows, and oversight, all in one place."

Unknown until someone logs in: what follows Continue. `browser.py` distinguishes password field, `rejected`, `needs_email_code`, `captcha`, `sso_redirect`, `no_password_step`, `no_email_field`, `timeout`, `browser_unavailable`, `browser_error`.

## Gotchas learned (do not rediscover these)

- **Playwright timeout errors echo typed values** (`fill("<password>")` in the call log). `PlaywrightSession._clean()` keeps only the first line and scrubs it; `login()` re-raises with `from None`. A test enforces this. Keep any new browser code behind the same pattern, and never log raw Playwright exceptions.
- `asyncio.create_task` needs a running loop. Endpoints that start or cancel runs must be `async def`, not `def`.
- The SSE stream is cursor-based (`?after=N`). The browser client reconnects itself from the last processed event id, because native EventSource retry would replay from the original `after`. `state`-kind events tell the client to refetch the run; `log`-kind events are display lines.
- The UI hides elements with the `hidden` attribute; `[hidden]{display:none!important}` is in the CSS because component display rules otherwise override it.
- Next.js forms can drop input typed before hydration, so `_fill_verified` re-fills and checks the value.
- The sandbox shell had no brace expansion; irrelevant in Claude Code but explains odd `mkdir` history.

## 2026-10-21 (lab only): one browser page per Irys account, chats reached by URL

Tab = account, chat = unit of work. Each Irys account gets ONE Playwright page (`lane.browser`); every article on that
account runs its chats on that page. `PlaywrightSession.visit(chat_url)` holds a re-entrant page lock, clicks the
sidebar link `a[href="/chat/<id>"]` (client-side Next.js switch, 3-16 s measured) or falls back to `goto`, then waits
for `[data-message-id][data-role]`. Chats are never found by sidebar position or name (same prompt = same name).
Irys keeps answering while no page is on the chat.
- `CHATS_PER_ACCOUNT` (default 3; `MAX_PARALLEL_DEMOS` still read as a fallback) replaces the old per-run demo cap;
  the article cap is accounts x chats. `/api/status` reports `chats_per_account`.
- Stall rule (`chat.py`, operator's wording 2026-10-21): the 3-minute clock is wall time since the send, but it is
  enforced only by a read, and reads happen only with the page on that chat. The first read at or after 180 s that
  shows no text declares the stall (a late visit at 5:00 decides at 5:00, never earlier). Giving up likewise needs a
  read of the spare 180 s or more after the spare's send. `watched_s` in the chat row is diagnostic only.
  `answer_max_s` / `follow_up_max_s` stay wall clock. A chat page that will not open 5 reads in a row is an error.
- `demo.finish_by_code` replaced the finish model agent (demo-finish.md deleted). Since 2026-10-21 (later the same
  day) it is a CHECKLIST per chat, the way a reader would work: for each answer `read`, `screenshots` (scroll from the
  answer's start, shooting, until its end is in view; the last shot always has the completion line), `sources` and
  `preview` (opened only when THIS answer added such a button: button counts before vs after); then `follow-up N: send`
  for every planned follow-up and the same four steps for its answer. Each step is pending / done / skipped with a
  reason; "not offered: ..." skips are normal, "did not work: ..." skips make the demo partial. The page is held for
  one answer's steps (~5-15 s) and released while Irys works. A step whose page action raised is tried again on a
  later visit; only `answer 1: read` and `answer 1: screenshots` are mandatory (DemoError). The checklist is the last
  line of `<stem>-4-demo-transcript.jsonl`. `agents.demo_report` is the only model call in the demo stage.
- The watcher (`chat.py`, `_progress`) takes ONE "Irys working" screenshot per chat at the first read that shows the
  answer started but not finished, no scrolling, since the page is on the chat for that read anyway (~1 s). The finish
  puts it first (c1). Main/spare chats only, never follow-ups. `progress_shots_per_chat` 0 turns it off.
- EVERY hard limit of the finish is in `demo.FinishLimits` (one place; change numbers there when the prompt or
  workflow changes, never add limits elsewhere): progress_shots_per_chat 1, shots_per_answer 4, scroll_px 700, follow_ups_max 3 (each follow-up
  spends a daily Irys message; prepare.md plans at most one), step_attempts 3, retry_wait_s 10, sources_wait_s 2,
  preview_wait_s 3. The writer still places 2-4 screenshots, so more captures never lengthen an article.
- The preview step looks once (`preview_check.preview_rendered`, 30 Oct 2026): after `preview_wait_s` the capture is
  kept only if the overlay's backdrop dims the page margins AND text spreads across the document frame; an empty frame,
  the viewer's loading splash, or no overlay at all drops the picture (file deleted, not in `captures`) and skips the
  step as "not offered" (no article failure, no second wait, no reopening). Thresholds live in `preview_check.py`,
  calibrated on 668 past preview captures. The writer only ever sees captures that exist, so prompts are unchanged.
- The finish gate (`chat.py`, 30 Oct 2026): Irys prints "Reasoning complete / Worked through N tasks" BEFORE the
  answer streams in (113 of 693 past finished mains were recorded at 42 chars; run 32a7 published three articles with
  no Irys answer). So the watcher treats a read as finished only when the line is up AND the text is the same length
  as at the previous read (one confirming poll, +5 s). A line with an empty body (< `THIN_ANSWER_CHARS` and no
  document card) gets `settle_grace_s` 60 s to fill, then the chat is an error; an answer that opens by saying Irys
  could not read the uploads (`UNREAD_UPLOADS_RE`, first 600 chars) is an error at once. Errors follow the existing
  path: the main chat gets its one spare (the "check once"), a spare that ends the same way raises ChatFailed and the
  article fails before writing (nothing published); an errored follow-up is skipped as before. Records carry
  `settle_reads`; no "Irys working" picture is taken once the line is showing.
- `browser.py` helpers for the checklist: `count_buttons`, `click_button(nth=-1)` (the newest answer's button),
  `show_answer_start`, `scroll_answer(dy)` (True at the answer's end or when nothing moved, so the loop ends),
  `_goto_chat` falls back to `goto` when the sidebar link does not take the click (seen once in run 2258).
- Tests: `tests/test_chat.py` (StubPage, fake clock), `tests/test_finish.py` (checklist: scripted answers, failing
  actions, follow-up outcomes), `tests/fakes.py` (`fake_factory(chat_errors=N)` for Irys-side failures),
  `test_visit_switches_the_shared_page_between_chats_by_url` on the mock.

## 2026-10-19 (lab only): several runs at once, publish during a run, Irys stall experiment

Run 7a73 (20 articles, main's code) finished 19/1 vs 12/8 on the 14 Oct image: the fixes work. But 11 of 20 demos had
Irys produce no answer to the first send and needed the retry (5-10 min each), and 9 articles queued for one of the
3 Irys slots (45 min idle). The remaining problem is throughput against one Irys account, so the lab now has:
- `MAX_PARALLEL_RUNS` (config, default 1 = old behaviour; lab .env sets 2). `RunManager` keeps `active_ids`; `start`
  and `retry` go through `_claim`, which refuses when no slot is free (`RunInProgress`) or when an active run already
  uses that username (`AccountBusy`, 409 "That Irys account already has a run going"). Username is held in memory
  only, like the password. A login check takes a slot while it runs. `/api/status` adds `active_runs` and `can_start`;
  the UI's Generate button follows `can_start`, not the run it is showing.
- Topic de-duplication across runs uses what already existed, nothing new: the shared ledger file
  (`state/topics.json`, file-locked) feeds ALREADY COVERED to every research call whichever run or container recorded
  the question. The one gap was the up-front plan: two runs started minutes apart would both get the same
  jurisdiction/area order, so `Ledger.plan_focus(count, skip=in_flight)` continues the rotation after the articles
  other active runs still have in flight (`plan_focus(n, skip=k) == plan_focus(n + k)[k:]`).
- Publishing no longer waits for a run to finish (`PublishManager.start` dropped `self.runs.active()`; `/api/runs`
  and retry dropped the symmetric "publishing in progress" refusal). WordPress publishing is API-only and reads
  finished files, so it shares nothing with a run. Still one WordPress job at a time.
- Experiment: lab .env `MAX_PARALLEL_DEMOS=1`. Test 1: one account, ~6 articles, count stalls (editor notes say
  "first send produced no answer"). Test 2: two accounts, two runs at once, each at 1 demo. If stalls vanish at 1 and
  stay away with two accounts, the limit is per account and more accounts scale; if they persist, it is Irys-side.
- `check-versions.sh` lists these files as intended lab differences; anything else differing is drift.

## 2026-10-17: a main Irys answer is enough

Run 20261015-214521-cdce lost 3 of 4 articles with GOOD main answers because a follow-up failed (Irys: "Sorry, I encountered an error" / never started) or the agent graded Irys's answer as incomplete. Now: if Irys's completion marker is in text the code read (`demo.irys_timings`) and there are screenshots, `run_demo` treats a "blocked" finish as completed with `partial=True` (limitation added for the editor notes). The demo prompt: retry a stuck prompt once (Irys retry button or resend after ~3 min), never block on a follow-up, record rather than grade. Haiku for research and demo was tried and reverted (research failed the source gate 10/10; demo sent malformed tool args, now prevented by strict tool schemas). Current .env: MODEL=claude-haiku-4-5, MODEL_RESEARCH and MODEL_DEMO=claude-sonnet-5-5.

## 2026-10-16: failure fixes from a 40-article log; Haiku

Causes found (4 runs, 40 articles, 15 failed) and fixes:
1. Sign-in page took >45 s, whole run lost -> first load gets 90 s; a timeout/browser error retries the whole sign-in once (`browser.RETRYABLE_LOGIN`).
2. Parallel tabs share the Irys Workbench prompt box: one article found another's files attached, clicked X and DELETED them -> `compose_lock` in `run_demo`: one article at a time attaches + sends, released once `in_chat()` (URL /chat/<id>); the demo prompt forbids removing attachments it did not add.
3. Irys never answered (Thorough mode, many demos at once) -> Thorough is never used; `MAX_PARALLEL_DEMOS` (default 3) caps concurrent Irys demos separately from article parallelism.
4. Demo agent stopped because the instruction named a file that was not prepared -> prepare/demo prompts: refer only to prepared files; Irys researches the law itself.
5. Thin research -> one automatic second research attempt on a different question (failed one passed as ALREADY COVERED).
6. "Could not reach the Anthropic API" -> `AnthropicLLM._create` retries network/5xx/529/429 with waits of 5, 20, 45, 90 s (plus the SDK's own retries).
Models: `MODEL` (structured stages: plan, prepare, brief, write, review, revise, demo report), `MODEL_RESEARCH`, `MODEL_DEMO`. Haiku 4.5 (verified live 2026-10-16) rejects `effort`, rejects web_search/fetch_20260209 (needs programmatic tool calling), so it gets web_search_20250305/web_fetch_20250910 with tighter caps; structured outputs and caching work. Haiku research FAILS the source gate (settles for snippets when an official PDF will not load), so the user's .env is MODEL=claude-haiku-4-5, MODEL_RESEARCH=claude-sonnet-5-5, MODEL_DEMO=claude-sonnet-5-5 (Haiku demo untested on the real UI). Usage/cost is priced per stage by the model that stage used. Estimated about $1.20/article with this mix vs about $1.52 all-Sonnet.

## 2026-10-15: resume failed articles from their last checkpoint; cost per article

`run_article` checks `work/` before each stage and reuses saved hand-offs: research (1-brief + notes), plan (2-plan), prepare (3-demo-plan; docs rewritten from it), demo (4-demo-report; captures rebuilt from screens/), write (5-draft), review (6-review + 7-final). Build and preview always re-run (no model calls). A failed demo restarts from the start of the demo. `POST /api/runs/{id}/retry` (credentials required again, never stored) re-runs only unfinished articles of a finished run; UI button "Retry N failed articles". Each article has its own LLM client; `AnthropicLLM.usage` tallies input/output/cache read/cache write per stage label, saved and summed across attempts in `work/article-NN-usage.json` with `cost_usd` (`llm.PRICES`, list prices). Measured on Sonnet 5.5 (2 runs, 7 articles): about $1.52 per article: research ~40%, demo ~20%, review+revise ~20%.

## 2026-10-14: articles run in parallel, failures isolated

`RunManager._execute` signs in once, then runs every article as its own task (`asyncio.gather`, capped by `MAX_PARALLEL_ARTICLES`, default 5; raised from 3 on 2026-10-15 after a 5-article run showed no API rate limits and ~790 MB memory). Each article has its own `ArticleContext`, research, LLM conversation and browser tab (`PlaywrightSession.open_tab()` = new page in the same signed-in context; `close_tab()` after). A failing article is caught, logged and stored in `run.failures` ({index, error}); the others continue. Run status: `done` if at least one article is ready (with `error` saying how many failed), `failed` only if all failed. Because parallel articles cannot see each other's topics, `Ledger.plan_focus(n)` assigns distinct focus jurisdictions up front (least recently used first) and, when n > 3, a distinct practice area each (`ledger.AREAS`), passed to research as `PRACTICE AREA FOR THIS ARTICLE`. `run.progress = {"stage": "signin"|None, "articles": {"1": {"stage", "status": queued|running|done|failed, "error"}}}`; the UI shows one line per article and lists failed articles with their reason.

## 2026-10-13: sign-up is the first Irys step

Before the demo agent starts, `PlaywrightSession.capture_signup()` opens `<APP_URL>/signup` in a separate signed-out context (the signed-in session would redirect) and screenshots it as capture `c0` (`screens/article-NN-demo-00-signup.png`). The writer must open the Irys section with a sentence linking a 7-day free trial at https://core.iqidis.ai/signup, then screenshot c0, before any other screenshot; `mechanical` flags it and `agents.ensure_signup_step()` (inside `docx_blocks`) inserts/moves it if the writer did not. The rest of the demo still signs in with the form's credentials. A failed sign-up capture fails the article (`DemoError`).

## Publishing (2026-10-13)

No canonical hub, no link-backs (user decision). After generation the operator publishes from the article's Publish panel:
- **WordPress.com, automatic** (verified live): REST `wp/v2`, token via password grant with app + Application Password (or `WPCOM_TOKEN`); native blocks; images downscaled to 1600 px; section headings published as H3/H4 because the Assembler theme renders H2 larger than the post title; refuses an unlaunched "Coming soon" site; republishing updates the same post. Content comes from `work/article-NN-8-published.json`, the exact blocks the docx was built from.
- **Medium, assisted**: Medium closed its API to new integrations and its security service blocks automated browsers ("Sorry, you have been blocked"), and Google sign-in refuses automated browsers. The automated Medium agent and Substack were removed at the user's request; we do not try to get around bot checks. The UI copies the WordPress URL and opens https://medium.com/p/import in the operator's browser; the operator pastes back the published story link, validated by `manager.MEDIUM_POST` and recorded via `POST /api/runs/{id}/articles/{n}/publish/medium`.
- **LexBlog**: no step; reads the WordPress.com RSS after lexblog.com/join.
- Internet Archive: client kept in `app/publish/archive.py` (SPN2 + IAS3, verified live) but not offered now.
Irys mentions: first plain mention per section links to https://irys.ai (`agents.link_irys`); CTA and sign-up step link https://core.iqidis.ai/signup. Code: `app/publish/{content,wordpress,archive,manager}.py`. Endpoints: `GET /api/publish/destinations`, `GET|POST /api/runs/{id}/articles/{n}/publish`, `POST .../publish/medium`. One WordPress job at a time, never during a run.

## Next steps (one at a time, as the user decides)

1. Word -> HTML output with SEO/GEO metadata (title tag, meta description, slug, Article + FAQPage JSON-LD, last-updated).
2. Live-test publishing with the user's accounts until each destination works; then SEO/GEO metadata in the WordPress post.
3. Ledger growth: category balance, when a topic may be revisited.
4. Optional: Opus for research/writing with Sonnet for the demo agent; refusal fallbacks.

## Gaps from the original prompt review: status

Addressed: real-user signals (question-led research), staged agents instead of one monolith, fail-closed behaviour with human approval before publishing, the banned-phrase list moved into a mechanical lint, speed claims limited to Irys's own displayed timings, signup link required. Still open: reviewers are the same model as the writer (link checks and lints are the independent layer); no publishing spec yet (next step).

## Working agreements with the user

- Go step by step; raise design decisions when reached, ask at most one question at a time.
- Say plainly what is verified and what is not. Do not claim the real site works until Test login has succeeded against it.
- Secrets: the user shares test credentials only through the app's form or their own `.env`, never in chat or committed files. Do not add credentials to any file in the repo.
- Never fabricate statistics, penalties, deadlines, product features, screenshots, or outputs (this is the product's own rule too).

### 2026-10-21, later: two follow-up findings and a research cost A/B
- Run f2d5: the follow-up send timed out (45 s click on the prompt box) in both articles right after the Sources panel
  was closed. `send_message` now does a trial click first (`_clear_the_way`): Escape, then reload the chat if the box
  is blocked; the error names the blocking element (`_blocker`); a `-irys-<key>-send-failed-N.png` evidence picture is
  saved when a send still fails (TEMPORARY DIAGNOSTIC, same family as the vanish/stall pictures). Run c2d7: both
  sends went through first time.
- Run c2d7: both follow-up answers ended "Reasoning complete / Worked through N tasks." followed by the Word document
  card, with NO m:ss line. `IRYS_DONE` required the time, so the watcher waited the full 300 s and the follow-up answer
  was never captured. The time is optional now (`irys_elapsed` None when absent; log says "no time").
- Research cost A/B (`experiments/research-ab/`, host venv, never touches Docker): arm A = the pipeline's research
  call as is, arm B = same plus `code_execution_20260120` with `allowed_callers` on web_search/web_fetch. Finding:
  the `web_search_20260209` / `web_fetch_20260209` tools ALREADY run code-execution filtering internally (arm A's
  responses contain ~26-30 `code_execution_tool_result` blocks); arm B changed nothing and cost the same within noise
  (A $0.42-0.47, B $0.34-1.04 per research on seeded topics). Do not re-propose "programmatic tool calling" as a saving.
  Remaining research cost: ~40% re-reads inside the one request (unavoidable with server tools), ~35% new page content,
  ~25% output at effort high. Topic selection (steps 1-2 of research.md) is roughly the difference between $0.45
  (seeded question) and $0.55-0.84 (pipeline, chooses its own question).

## Pause (5 Nov 2026)

`POST /api/runs/{id}/pause` / `resume` (UI button "Pause run" / "Resume run", `run.paused` in the summary). A paused run is still `running`: each article parks at the START of its next stage (research, plan, prepare, demo before claiming an Irys account, write, review) via `ArticleContext.hold()`, which awaits the run's `asyncio.Event`. Never mid-chat: the Irys stall clock is wall time since the send, so a chat already open always finishes first. build/preview are not gated. Pause on a finished run, or a double pause/resume, is 409. Test: `test_pause_parks_articles_at_the_next_stage`.

## Flavours (6 Nov 2026, lab2 only)

A flavour is the sector a run writes for. Four exist: `default` (General, all sectors), `healthcare`, `financial-services`, `startups`. Same agents, rules, stages and WordPress targets; only the reader and the question pool change. Pick it in the UI ("Flavour", before "Number of articles") or `POST /api/runs {"flavour": "healthcare"}`; an unknown key is 422. `GET /api/status` lists them under `flavours`; a run's summary carries `flavour`.

How it reaches the prompts: `app/pipeline/flavours.py` holds every row (reader, readers, scope, guardrail, exclusion, demand words). `stages.run_article` and `runs._pre_pass` set `flavours.current` (a ContextVar) and `agents._read` fills the tokens `{{READERS}}` (common.md), `{{AUDIENCE}}` and `{{FLAVOUR_BLOCK}}` (research.md), `{{READER_SENTENCE}}` and `{{FLAVOUR_BLOCK}}` (topic-pre-pass.md), `{{WRITE_READER}}` (write.md). `fill` raises if any `{{...}}` is left, so a typo can never ship a literal placeholder. The default fills reproduce the pre-flavour wording verbatim, plus one new block: the general run is told to stay out of the three sectors. A sector run gets its scope, its edge (guardrail), the other two sectors' exclusions, and the rule "a candidate still in two runs after the test is skipped, never forced". Startup questions never go to financial services; a venture fund's own questions may.

Other effects: `demand.AREA_WORDS` gains the three sectors' words and research/pre-pass rank forum signals with them (forum volume for these sectors is near zero, so most demand comes from the model's own account). The ledger entry gains `"flavour": key` for sector runs only (additive; production and the general run write the same entry as before) and ALREADY COVERED reads every entry whichever flavour wrote it. The run log's first line names the flavour.

Wording table: `flavours/table.md`, generated from the code (regenerate with `flavours/make_table.py`, see its docstring); `flavours/rows.md` and `flavours/ranking.md` are the research behind it. Tests: `tests/test_flavours.py`. Running tests in the container needs `pip install pytest httpx` after each image rebuild, and the test tree needs `prompts/product-facts.md` copied beside `app/` and `tests/`.
