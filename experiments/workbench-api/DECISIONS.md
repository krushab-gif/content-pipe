# Workbench API route for the demo stage: what was decided (19 Oct 2026)

Status: decided, NOT built. Lab experiment only. Production is untouched.

## The idea
Stop driving Irys in a headless browser for the demo stage. Call the Workbench public API
with the same instruction and the same sample files, drop the reply into our replica of the
Workbench chat screen (product-mock-ui skill, components/chat-page.html, read-only reuse),
screenshot it. Download the Word file Irys generates and render that as the Word preview.

## What the test showed (results/REPORT.md, results/side-by-side-*.png)
- API never stalled or failed: 17 calls, 0 retries. Main answer 18 to 32 s, Word follow-up
  29 to 59 s, whole demo 66 to 83 s. Browser route: about 11 min per article, first-message
  stall in about half of all demos, 1 article lost per run.
- Same legal findings as the live product, same table, same pinpoints.
- Word note is real: GET /sessions/{id}/files/{filename} downloads the docx before the session
  is deleted (results/files-probe-2.json, downloaded-verification_note.docx).
- Web sources come back as inline markdown links in the sentence. No numbered references,
  no Sources panel data, no clickable anchors into the uploaded documents.
- Reply carries durationMs: use it as the timer shown in the replica (Krushabh's ruling).

## Rulings
- Acceptable loss: the Sources side panel. Readers come from search, the inline pinpoints and
  links already communicate that citations are checked.
- Do not invent: task list and timer in the replica must come from the API reply or be left
  out. Timer = durationMs from the turn response.
- Renderer fixes needed before use: markdown links and bold to real anchors/bold, wider table
  column for 8-column tables, em-dash lint on API text.
- Lab flag to switch the demo stage to the API route; production stays on the browser route.

## Pieces that exist
- wb_call.py (text + file sessions + usage), probe_files.py (download generated files),
  render_chat.py (reply -> replica PNG), samples/ (synthetic article-5 case),
  results/ (raw replies, renders, side-by-sides, REPORT.md).
- Key: WORKBENCH_API_KEY in the lab .env only. Never print or copy it anywhere.

## Separate question, also open: two Irys accounts inside ONE run
Split the demo stage across two signed-in browsers (one per account, each with its own
prompt-box lock and slot counter); articles rejoin as one article afterwards. Doable in
runs.py; needs a second credential pair on the form. Test plan: 6 articles, 3+3, compare
against run 20261019-181449-4b92 (52 min, one account, one chat at a time) and production
7a73 (100 min / 20 articles, 3 chats at once). Stalls are not load-related, so this test
measures throughput only.


## 2026-10-20: two accounts in one run, measured; scaled to N accounts

**Result of the 3 + 3 run (`20261019-205213-2449`, 6 articles, 2 accounts, 3 chats per account).**
30.5 min total, 6 of 6 done, no article waited for an Irys slot. Single-account run `4b92` (6 articles, 1 chat at a
time): 52 min, 5 of 6, four articles waited 9 to 18 min each for a slot. Demo stage per article in the 3 + 3 run:
5.0, 8.7, 10.4, 10.2, 13.6, 8.4 min (median 9.5), against about 5 min when a chat runs alone and about 10 min with
3 chats on one account (production `7a73`). Stalls: 3 of 6 demos (same 50% as before). Article 6 started only at
minute 14 because of the old fixed cap of 5 articles in flight.

**Readings.** The account split removes the queue; Irys's per-chat speed under load is the remaining cost and it
looked the same with 6 chats across 2 accounts as with 3 on one, so the slowdown is per account or per chat, not
server-wide (one run, small sample). Stalls are not load-related. Next experiment if demos stay near 10 min: 2 chats
per account rather than more accounts.

**Built (lab only, not committed).** Accounts come from `.env` as `IRYS_USERNAME_n` / `IRYS_PASSWORD_n`; the form
shows them as checkboxes (all ticked), typed fields only when none are configured; Test login runs once per ticked
account; articles are dealt round-robin over the ticked accounts in the order listed; `MAX_PARALLEL_ARTICLES` now
defaults to automatic = accounts x `MAX_PARALLEL_DEMOS` + 2 (1 account x 3 + 2 = the old 5); container `/dev/shm`
raised to 2 GB for several Chromium browsers. Docker VM has 8 GB; five browsers plus 15 tabs is untested.

### 2026-10-20 (later): publish as the run's closing step, typed account alongside env accounts
- A run now queues each finished article to WordPress.com by itself (form checkbox, on by default; API `publish: false` opts out). The publisher works one article at a time, so they post in order of finishing. Side effect declared: this posts to the public irys0.wordpress.com site without a second click. Failures are logged on the article and never fail the run; a retried article that is already published is not posted twice.
- The form takes the .env accounts (ticked) plus one typed extra account in the same run. The typed password stays in memory for the run only.
- Parked: several WordPress sites or categories; Medium preferred over WordPress once an account exists. 2 vs 3 chats per account still parked (needs 10 + 10 articles).
- Lab code is kept local as the requirements reference; nothing committed or pushed.

### 2026-10-20 (later still): one bad account no longer kills a run
- **Why.** A 30-article run with 4 accounts died at the first sign-in: account 1's password was wrong, nothing was
  generated. Cause was a stale container, not a bad password, but the run was fragile either way.
- **Carry on.** The run now signs in to every account it can, records the ones it cannot, and starts work with the
  rest. It fails only when no account signs in at all.
- **Which one failed.** Every sign-in failure names the account: `Account 2 of 4 (name@example.com): ...`, in the
  log, in `account_problems` on the run, and in the dialog. Routine per-article lines still say `account 2 of 4`
  with no email.
- **Dialog.** A failed account opens a dialog naming it, saying how many accounts are carrying the run, and
  offering either a re-typed password (`POST /api/runs/{id}/accounts`) or "Carry on without it"
  (`POST /api/runs/{id}/accounts/skip`). A rejected retry keeps the dialog open rather than erroring.
- **Joining mid-run.** Accounts are now a pool. An article picks its account when it starts, least busy first, so an
  account that joins takes the next queued articles. When the parallel cap is automatic it also rises on a join.
  Articles already running keep the account they started on.
- **Caution.** A typed password in that dialog applies to this run only. It never changes `.env`, so an env account
  with a wrong password in the file fails again on the next run until the file is fixed AND the container restarted
  (env_file is read only at container start).
- Side effects: none new. Nothing is stored outside the run's own files; no credential is written to `run.json`,
  the log, or any model prompt. Usernames (not passwords) now appear in `run.json` under `account_problems`, because
  the dialog has to say which account to re-enter.
