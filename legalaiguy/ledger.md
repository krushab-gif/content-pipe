# The cell ledger

One line per cell, appended whatever happened, never edited. A person reads the FOLD and REJECT reasons monthly and
tunes a blueprint's lookups when a pattern shows. The model reads it to skip cells already done or rejected.

File: `ledger.csv` next to this file. Columns, in order:

| Column | Values |
|---|---|
| cell_id | `<blueprint>-<row slug>-<axis slug>` e.g. `DOC-demand-letter-TX`, `TASK-lease-redline-real-estate`, `QUESTION-healthcare-0012` |
| blueprint | DOC / TASK / SETUP / QUESTION |
| row | the row name from `rows.md`, or the question for QUESTION |
| state | two-letter code or `any` |
| practice_area | from the list in `rows.md`, or `any` |
| leader_id | the leader's cell_id, blank for a leader or a QUESTION |
| status | `looked_up` / `pass` / `fold` / `reject` / `not_ready` / `demoed` / `written` / `reviewed` / `revised` / `failed_review` / `published` / `dropped` |
| reason | the gate's REASON line, or the review's verdict, or blank |
| lookups_found | `n/5` for DOC, `n/4` for TASK and SETUP, `sources/primary` for QUESTION |
| irys | on / off |
| demo | `completed` / `blocked` / `reused` (a variant on its leader's transcript) / `none` (Irys off, or no demo host) |
| url | the published URL, blank until published |
| date | ISO date of this line (the ledger is the one place digits are allowed) |

Rules the model follows when it reads the ledger:
- A cell with `published` or `written` is never run again.
- A cell with `reject` is not run again for 90 days.
- A cell with `fold` is not run again unless the leader is rewritten.
- A leader with `demo = blocked` may still be written and published with the frozen paragraph alone. It is listed
  for a DEMO rerun; when the transcript exists, only the Irys section is rewritten and re-reviewed.
- A QUESTION line counts as ALREADY COVERED for every later research call. irys0's `state/topics.json` questions
  are also ALREADY COVERED; append them to the list passed to research.
- The share of `irys = on` across `published` lines is reported monthly; SETUP rows switch on or off to hold it
  near half.
