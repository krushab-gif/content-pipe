# Irys content pipeline

A local web app that runs the Irys content agent and hands you finished `.docx` articles to preview and download.

**Status: working end to end against the real Irys site.** Each article: research a real question legal teams in the US, UK or India are asking, plan it, prepare synthetic documents, run the task live in Irys (screenshots + Irys output read from the page), write an answer-first article, review it (three model reviewers, link check, lint, structure checks), and build a publish-ready `.docx` with preview. Publishing (irys.ai/university, WordPress.com, Internet Archive, LexBlog) is a later step.

## Run it

```bash
cp .env.example .env      # then fill in ANTHROPIC_API_KEY (APP_URL is prefilled)
docker compose up --build
```

Open http://localhost:8000.

The port is bound to `127.0.0.1` on purpose: the form takes login credentials, so it should not be reachable from other machines.

Without Docker (development):

```bash
pip install -r requirements-dev.txt
export ANTHROPIC_API_KEY=... APP_URL=https://core.iqidis.ai/
uvicorn --factory app.main:create_app --port 8000
```

That path needs `libreoffice` and `poppler-utils` for the preview, and Chromium for the browser: `playwright install chromium`. Set `BROWSER_HEADLESS=false` to watch it work.

## Configuration

Deployment settings live in `.env` and are never entered in the UI.

| Variable | Required | Meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | yes | Used by the agent stages (from step 3). Never returned by any endpoint. |
| `APP_URL` | yes | The Irys web app the agent works in. |
| `MAX_ARTICLES_PER_RUN` | no (5) | Upper limit for the form, so a typo cannot start an expensive run. |
| `MODEL` | no | Reserved for the agent stages. |
| `BROWSER_TIMEOUT_SECONDS` | no (45) | How long the browser waits for each sign-in step. |
| `BROWSER_HEADLESS` | no (true) | `false` shows the browser window (outside Docker). |
| `SCREENSHOT_MASK_SELECTORS` | no | Comma-separated CSS selectors blurred in every screenshot (e.g. `.chat-list-panel`, the chat history sidebar). |

If a required value is missing, the UI shows a banner and the Generate button stays disabled.

## The form (per run)

- **Irys username and password**: the test account only.
- **Number of articles**: 1 up to `MAX_ARTICLES_PER_RUN`.
- **Suggested topics** (optional, one per line): candidates, not commands. The agent will still research each one and may skip a poor fit. With fewer topics than articles, it picks the rest itself.

## Several articles per run

Articles in a run are generated in parallel (up to `MAX_PARALLEL_ARTICLES`, default 5), each with its own research,
writing and Irys browser tab, after one shared sign-in. If one article fails, it is listed with its reason and the
others still finish; the run only fails if every article fails. **Retry N failed articles** (in the Run panel; enter the Irys
username and password again) re-runs only those articles, and each resumes after its last completed stage, so research,
planning and writing already paid for are reused. Each article's model cost is saved in `work/article-NN-usage.json`. Parallel articles get different focus jurisdictions
(and, beyond three articles, different practice areas) so they do not research the same question.

## Sign-in

The Irys sign-in page is email-first: an email field and Continue, with Google and SSO alternatives. The browser code enters the email, continues, and then handles whatever comes next. Each outcome has its own message:

| What happens after Continue | Result |
|---|---|
| A password field appears | Signs in, and waits until the workspace loads. |
| Wrong email or password | `rejected`: "Irys rejected the email or password." |
| An emailed code or magic link is required | `needs_email_code`: reported, not worked around. The pipeline cannot receive email. |
| A CAPTCHA appears | `captcha`: reported. The pipeline never tries to solve CAPTCHAs. |
| The email is sent to another identity provider | `sso_redirect`: names the host it was sent to. |
| No password field ever appears | `no_password_step`: the account may be Google or SSO only. |

Sign-in happens once per run. If it fails, the run fails immediately with that message, before any article work, and a screenshot of the failed page is saved as `login-failure.png` in the run folder (password fields are emptied first).

**Use the Test login button before your first run.** It signs in with the form's username and password, then shows the message and a screenshot of what the pipeline sees. It is the fastest way to find out which row of the table you are in, and which parts of the screen (email, name, avatar) need masking.

## Screenshots

Every screenshot is 1440x900 at 2x for legible text. Anything matching `SCREENSHOT_MASK_SELECTORS` is blurred before the image is saved. Each run keeps `screens/manifest.json` recording what each image shows, the page it came from (without query string), and when it was taken.

## How credentials are handled

- The password is held in memory for the duration of one run and cleared when it ends.
- It is never written to disk, `run.json`, the log, or any API response, and log lines are scrubbed for it as a backstop.
- Only the browser code performs the login. The password is never placed in any model prompt.
- Playwright's own timeout errors can echo typed values in their call log. Errors are cut to their first line and scrubbed before they are shown or stored, and a test enforces this.
- Use a dedicated demo account and synthetic documents. Nothing here should touch real customer data.

## Output

Each run writes to `output/<run_id>/`:

```
article-01.docx          the deliverable
article-01.pdf           used for the preview
preview/                 page images shown in the UI
screens/                 screenshots embedded in the article, plus manifest.json
article-01-editor-notes.md  for the human reviewer: unverified points, Irys-session limits, review findings (never in the article)
demo-docs/               the synthetic documents uploaded to Irys
work/                    stage hand-offs: brief, plan, demo plan, demo transcript and report, drafts, review
article-01-demo-failure.png  only if the Irys demo could not finish
login-failure.png        only if sign-in failed
run.json, log.jsonl      run summary and log (no credentials)
```

Past runs are listed in the UI and survive restarts. A run that was in progress when the service stopped is marked *interrupted*.

Only one run can be active at a time.

## Publishing

Each finished article has a **Publish** panel under its preview:

1. **WordPress.com (automatic).** Press **Publish to WordPress.com**. The article goes up through the REST API as
   native blocks, with the screenshots resized to 1600 px. Publishing again updates the same post. Setup: `WPCOM_*`
   in `.env` (see `.env.example`); the site must be launched, not "Coming soon".
2. **Medium (assisted).** Medium has no API for new integrations and blocks automated browsers, so once the WordPress
   post is live, press **Open Medium import**: it copies the WordPress link and opens Medium's "Import a story" page in
   your own browser. Paste the link, Import, check the draft, Publish, then paste the published story link back into
   the panel and press **Save link**. The pipeline checks it is a published story and records it.
3. **LexBlog** needs no step: apply once at lexblog.com/join and it reads the WordPress.com feed.

The first mention of Irys in each section links to https://irys.ai; the closing call to action and the sign-up step
link to https://core.iqidis.ai/signup. Records live in `output/<run>/article-NN-publish.json`.
(`app/publish/archive.py`, an Internet Archive client, is kept for later but not offered in the panel.)

## Tests

```bash
pip install -r requirements-dev.txt
playwright install chromium
pytest                    # everything
pytest -m "not browser"   # skip the tests that drive a real Chromium
```

- **API tests** (fake browser and fake model): validation, a full run, downloads and previews, one run at a time, cancel, restart recovery, the login check, credential redaction, research gates, the topic ledger, demo fail-closed, verified quotes only, editor notes kept out of the article.
- **Check tests**: lint, hedges, session narration, answer-first structure, screenshot ids.
- **Browser tests** (real Chromium against a local mock): sign-in variants, screenshot blurring, and the demo actions (click, type, file dialog upload, reading collapsed conversation messages, waiting for Irys to finish, staying on the app host).

## Build steps

1. Skeleton: UI, run manager, live log, docx build, preview, download. (done)
2. Sign-in and screenshots, verified against the real site. (done)
3. Agent stages: question-led research, plan, write, with a user-maintained product facts sheet. (done)
4. Live Irys demo: synthetic documents, task, follow-up, screenshots, verified quotes. (done)
5. Review passes and deterministic checks. (done)
6. Topic ledger in `state/topics.json`: no repeats, jurisdiction rotation. (minimal version done)
7. Publishing: WordPress.com (automatic, verified live), Medium (assisted), LexBlog via RSS.

## Known limits

- Every article needs human review before publishing. The pipeline fails closed (thin research, an unfinished demo, or blocking checks that survive two revisions all fail the article) but it can still get a legal point wrong.
- Research sometimes cannot open official sources (for example India's e-Gazette) and falls back to faithful reproductions; the article then cites those.
- The demo agent works by looking at screenshots. If the Irys UI changes, update the UI map in `app/pipeline/prompts/demo.md`.
- Cost per article is roughly $1-3 on Sonnet 5.5 (research dominates; most of its input is cached).
