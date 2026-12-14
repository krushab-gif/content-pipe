# Irys content pipeline

A web app that writes and publishes articles for Irys (the legal AI workspace at https://core.iqidis.ai).
For each article it researches one real question lawyers ask, then:

1. signs in to Irys with a real browser and uses the product to answer that question
2. screenshots what Irys did
3. writes an answer-first article
4. reviews it
5. builds a Word file and publishes it to WordPress.com

You start runs from a small web form. Everything runs inside one Docker container.

This copy came from the lab version on Krushabh's Mac ("lab2"). It is the code that produced the
~2,000 published articles. The section **Read this first** lists everything that differs from what
you would expect, or that has caught people out.

---

## Read this first: things that are different or confusing

1. **The form is on port 8002, not 8000.** Inside the container the app listens on 8000; Docker maps
   it to `127.0.0.1:8002` on the host. Older notes and `CLAUDE.md` say `localhost:8000`. Use 8002.
2. **The form is deliberately NOT reachable from the internet.** It is bound to `127.0.0.1` because it
   shows Irys account usernames and starts runs that spend money. On a server, reach it through an SSH
   tunnel (see Quick start, step 7). Never change the port line to `0.0.0.0` or `8002:8000`. That would
   put an unauthenticated control panel on the open internet.
3. **The topic list (`state/topics.json`) is the most important file in the repo.** It holds every
   question already written (3,433 when this copy was made). Every research call reads it so it never
   writes the same question twice. Two consequences:
   - If it goes missing or empty, the pipeline silently starts re-writing topics that are already
     published, onto the same WordPress sites. Nothing errors. Check it exists before the first run.
   - **It is a snapshot.** If the Mac copy keeps running at the same time as the server, the two lists
     drift apart and both can pick the same question. Run from one place only, or copy the newer
     `topics.json` across before switching. Back it up: it is the one file you cannot regenerate.
   - On the Mac this file lived in a different folder (`../irys-content-pipeline/state`, shared with the
     production copy). In this repo it is `./state`, so the repo is self-contained.
4. **Names still say "lab2".** The Docker project is called `irys-pipeline-lab2` and every topic it
   records is tagged `source: lab2` (`PIPELINE_SOURCE` in `docker-compose.yml`). That is only a label.
   It is the real pipeline. Change both if you want a different name; nothing else depends on them.
5. **Several Irys accounts, not one.** Accounts live in `.env` as numbered pairs `IRYS_USERNAME_1` /
   `IRYS_PASSWORD_1`, `_2`, ... The form shows the usernames as checkboxes. Each ticked account opens ONE
   Chromium browser and runs several Irys chats on it (`CHATS_PER_ACCOUNT`). If `.env` has no pairs, the
   form quietly falls back to "type one username and password", which works but is slow.
6. **The code folder is mounted live.** `docker-compose.yml` mounts `./app` and `./prompts` into the
   container. After `git pull`, a `docker compose restart` is enough to run the new code (seconds). A
   rebuild (`up -d --build`) is only needed when `Dockerfile` or `requirements.txt` change. Side effect:
   editing a file on the server changes what the next run does, with no build step in between.
7. **Restarting the container kills any run in progress.** Finished articles are kept. Articles that were
   mid-way can be resumed with the "Retry failed" button on the run (each picks up from its last saved
   step). Pause first (the "Pause run" button) if you need to restart cleanly.
8. **It needs a real amount of memory.** Each account is a full Chromium browser. The Mac setup of
   2 runs x 5 accounts x 5 chats ran hot on 16 GB. Plan 16-24 GB RAM and 4-8 CPUs on a server. A 2-4 GB
   VPS will stall or crash. `shm_size: 2gb` in the compose file is required for Chromium; do not remove it.
9. **Disk fills with screenshots.** A 100-article run leaves roughly 500-700 MB of PNG screenshots in
   `output/<run>/screens/`. Nothing deletes them. Once a run's articles are published, those PNGs can go
   (the published copies live on WordPress). Keep the `.docx`, `run.json`, `log.jsonl` and `work/` files.
10. **WordPress publishing is live.** The Publish panel posts real articles to the real sites in
    `WPCOM_SITE`. There is no draft or staging site. Medium is a manual copy-paste step, not automatic.
11. **The container runs as user id 1000.** On a fresh server where you work as `root`, the cloned
    `output/` and `state/` folders belong to root and the app cannot write to them. Fix once with
    `sudo chown -R 1000:1000 output state` (Quick start, step 5).
12. **`notes/` is not part of the app.** It holds research notes, old copies of the code from before a
    restructure, snapshots, and two Mac-only helper scripts. Nothing in `app/` reads it. Safe to ignore.
13. **`CLAUDE.md` is the deep technical history** (decisions, gotchas, why things are the way they are).
    It is written for Claude Code and is dated in places (it still says port 8000 and "one run at a time").
    This README wins where they disagree.
14. **Settings that look important but do nothing:** `EXA_API_KEY` and `SUBSTACK_URL` are not read by
    any code (both features were removed). `WORKBENCH_API_KEY` is only used by an experiment in
    `experiments/workbench-api/`. Details at the bottom of `.env.example`.
15. **Container time is UTC.** Run folder names (`output/20261214-152908-a7ff/`) are UTC timestamps.

---

## Quick start on a Linux server (Ubuntu)

1. **Server:** 16 GB+ RAM, 4+ vCPU, 100 GB+ disk, x86. (Contabo Cloud VPS 8 or Hetzner CPX42 were the
   options looked at.)
2. **Install Docker:**
   ```bash
   curl -fsSL https://get.docker.com | sh
   ```
3. **Get the code:**
   ```bash
   git clone https://github.com/krushab-gif/content-pipe.git && cd content-pipe
   ```
4. **Settings:** either copy the ready `.env` you were sent into this folder (for example
   `scp .env user@server:~/content-pipe/.env` from your own machine), or start from the template:
   ```bash
   cp .env.example .env && nano .env
   ```
   Lock it down: `chmod 600 .env`.
5. **Folder permissions** (needed if you are root, harmless otherwise):
   ```bash
   sudo chown -R 1000:1000 output state
   ```
6. **Start it:**
   ```bash
   docker compose up -d --build
   ```
   The first build takes 5-10 minutes (it installs LibreOffice and Chromium). `docker compose ps` should
   show it `healthy` after about 30 seconds.
7. **Open the form from your own computer** through an SSH tunnel:
   ```bash
   ssh -N -L 8002:127.0.0.1:8002 user@server
   ```
   Leave that running and open http://localhost:8002 in your browser.
8. **First check:** press **Test login** on the form. It signs in to Irys with the first account and shows
   a screenshot. Do not start a run until this works.
9. **First run:** start small (3-5 articles, one account) and watch it finish before going big.

Useful commands:
```bash
docker compose logs -f           # live log
docker compose restart           # pick up new code after git pull
docker compose up -d --build     # after Dockerfile / requirements.txt changes
docker compose down              # stop (kills a running run)
```
`restart: unless-stopped` brings the container back after a server reboot, but a run that was going is
lost (retry its failed articles).

---

## Using it

**Launch form** (http://localhost:8002):
- **Accounts:** tick the Irys accounts to use. More accounts = faster run = more memory.
- **Flavour:** the sector the run writes for: General (default), Healthcare, Financial services or Startups.
  Same rules and sites; only the reader and the question pool change.
- **Number of articles:** up to `MAX_ARTICLES_PER_RUN`.
- **Suggested topics** (optional): candidates, not orders. The agent may skip a weak one.

**During a run:** one line per article shows its stage (research, plan, prepare, demo, write, review,
build, preview). **Pause run** parks every article at the start of its next stage (an Irys chat already
open always finishes first). **Cancel run** stops it. Up to `MAX_PARALLEL_RUNS` runs can go at once, each on
different accounts.

**After a run:** each article has a preview, a Word download and a **Publish** panel. "Retry failed" re-runs only the failures, from their last saved step.

**Timing:** roughly 1.5-2.5 minutes of wall time per article on the full Mac setup, so a 100-article run
takes 2.5-4 hours. One article on its own takes 10-25 minutes end to end.

---

## Costs

Measured on the Mac over 8-14 Dec 2026 (378 articles attempted, 326 finished): **about $3.41 per finished
article**, about $1,100 a week at that pace. Research is roughly three quarters of it. All of it is
billed to the `ANTHROPIC_API_KEY` in `.env`. Per-article cost is saved in
`output/<run>/work/article-NN-usage.json`.

Failed articles still cost what they spent before failing (usually the research).

---

## Known failures (normal, not bugs in your setup)

| Message | What it means |
|---|---|
| "ran out of output space" during research | The model wrote more than the research step allows. A few per 100-article run. The article fails, the run carries on. |
| "Could not plan this run's topics up front" | On big runs (about 100) the up-front topic plan is too long for one model reply. The run falls back to each article picking its own topic. It still works, but costs more per article. |
| Irys "stalled" / spare chat used | Irys did not answer in 3 minutes, so a second (spare) chat was tried. If the spare also fails, the article fails before anything is written or published. |
| Sign-in failed | Wrong password, Irys down, or Irys asked for an emailed code. The run stops at once. Nothing fake is produced. |

Failures are listed on the run page with their reason, and in `output/<run>/log.jsonl`.

---

## What is where

```
app/                 the application (FastAPI web app + the pipeline)
  main.py            web form and API
  runs.py            run lifecycle: parallel articles, pause, retry
  config.py          every .env setting and its default
  pipeline/          the stages: research, plan, prepare, demo (operates Irys), write, review, build
  pipeline/prompts/  the instructions each stage gives the model
  publish/           WordPress (automatic) and Medium (assisted)
prompts/
  product-facts.md   what the articles may claim about Irys. Edit this when the product changes.
  original-system-prompt.md  the original editorial spec
flavours/            the sector wording table and the research behind it
state/topics.json    the topic list (see point 3 above). Back it up.
output/              everything a run produces (one folder per run). Not in git.
experiments/         one-off tests (research cost A/B, Irys API test). Not used by runs.
tests/               automated tests
notes/               research notes, old code copies, Mac-only scripts. Not used by the app.
CLAUDE.md            detailed technical history and decisions
```

Each run folder `output/<run_id>/` holds `article-NN.docx`, `article-NN.pdf`, `article-NN-editor-notes.md`
(what a human reviewer should know; never published), `screens/` (screenshots), `work/` (every stage's
saved output, used for retry), `run.json` and `log.jsonl` (no passwords in either).

---

## Tests

On a machine with Python 3.12:
```bash
pip install -r requirements-dev.txt && playwright install chromium
pytest                     # full suite, a few minutes
pytest -m "not browser"    # skips the tests that need Chromium
```
Inside the container the test tools are not installed: run `pip install pytest httpx` first (again after
every rebuild).

---

## Security notes

- `.env` holds the Anthropic key, Irys account passwords and WordPress credentials. It is in `.gitignore`.
  Keep it out of git: anything committed stays in the history for good, even after deletion.
- Passwords are only used by the browser code to sign in. They never go into logs, `run.json`, API
  responses or any model prompt.
- Screenshots blur the Irys sidebar (`SCREENSHOT_MASK_SELECTORS`) so account names and chat history do
  not appear in published images.
- The Irys accounts are test accounts with synthetic documents. Never point this at real client data.
- The pipeline never solves CAPTCHAs or works around emailed-code sign-in. If Irys asks for one, the run
  stops.
