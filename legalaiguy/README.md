# legalaiguy: blueprints and prompts

What this folder is: everything a cheap model (Sonnet or lower) needs to produce pages for legalaiguy.wordpress.com without
inventing anything. People decide what to write about (the rows), the blueprints decide what each page must contain, the
model only fills slots.

## The four blueprints

| Blueprint | The page is about | Example page | Strong axis | Weak axis | Irys |
|---|---|---|---|---|---|
| DOC | A document a lawyer produces, and its rule | What must a Texas demand letter contain? | State | Practice area | Always on, Workbench drafting |
| TASK | A job done on documents | Checking the other side's lease redline | Practice area | State | Always on, Workbench review / research / stack |
| SETUP | A firm process, mostly outside the AI | Setting up client intake for a small firm | Practice area, solo vs team | State, only where a rule is state-adopted | Off by default; on when the row says so |
| QUESTION | A live question in one vertical (finance, healthcare, insurance, real estate...) | Does the new HHS rule apply to our billing vendor? | Vertical | Federal vs state inside the answer | On, as irys0 |

DOC, TASK and SETUP are fetch-list pages: the blueprint names the exact things to look up. QUESTION is a discovery page:
the model finds the question first, as irys0 does. Jurisdiction is the United States for all four.

## One page = one cell

A cell is one row of a blueprint at one point on its axes: `DOC / demand letter / Texas / any practice area`. The
first cell of a row is its leader (no state, no practice area). Every other cell is a variant and must earn its page
at the gate, or it folds into one table row on the leader.

## Run order for one cell

1. **Lookup** (DOC, TASK, SETUP) or **Research** (QUESTION): fetch the blueprint's list and report found / not found.
2. **Gate**: PASS, FOLD or REJECT, by the blueprint's counting rules. Only PASS goes on.
3. **Demo** (leaders and every QUESTION cell): the model writes 2 to 3 fictional files, runs the job in Irys in a
   browser already signed in to the test account, captures 4 to 8 screenshots and writes a transcript. Variants reuse
   the leader's transcript. No signed-in browser means the stage returns blocked and the page is written with the
   frozen paragraph alone.
4. **Write**: the page, from the lookup table and the transcript only.
5. **Review**: hostile read against the table and the transcript, plus the mechanical checklist. PASS goes on.
6. **Revise** (only on FIX): apply the review rows, never add a fact; then **Review** once more. A second FIX with a
   must_fix row ends the cell as `failed_review`. Nobody revises twice.
7. **Ledger**: one line per cell, whatever happened. See `ledger.md`.

The DEMO stage needs a host with a browser signed in to the Irys test account: the irys0 container (driver, account
and screenshot upload are already there) or a Claude Code session with its built-in browser. Every other stage runs
anywhere. The model never receives a password; a sign-in page ends the stage as blocked.

## How to assemble one call for a cheap model

Paste, in this order: `00-common.md` + the blueprint file + the stage prompt + the input for that stage.
Nothing else. A model that gets the wrong blueprint produces a wrong page, so the ledger line names the blueprint.

## What people do, what the model does

- People: add rows (`rows.md`), add verticals, read the gate's FOLD and REJECT reasons monthly and tune a blueprint's
  lookups when a pattern shows, keep `irys-spine.md` true to the product. The spine paragraphs are the only Irys words
  on any page and are never written by the model.
- Model: lookup, gate, demo, write, review, revise, review, ledger line.

## Files

- `00-common.md` rules in force for every call
- `blueprints/DOC.md`, `TASK.md`, `SETUP.md`, `QUESTION.md`
- `prompts/10-lookup.md`, `11-research.md`, `20-gate.md`, `25-demo.md`, `30-write.md`, `40-review.md`, `45-revise.md`
- `irys-spine.md` the frozen Irys paragraphs and how one is picked
- `ledger.md` the cell ledger format and status values
- `rows.md` starter rows per blueprint, the state list, the practice areas, the verticals

Decided on 27 October 2026: QUESTION pages carry the AI angle (one section, "What to give the AI and what to
check") or are pure irys0 articles on another host. The QUESTION blueprint includes the section; delete it for pure.

Decided on 27 October 2026: the model never adds absolute language of its own. Where the law itself is absolute it
quotes the law's words. A rule is stated neither stronger nor weaker than its source.

Decided on 27 October 2026: a DEMO stage sits between GATE and WRITE. The frozen paragraph stays; the example
instruction, the on-screen sentences and the screenshots come from a real run and are checked against its transcript.

Decided on 27 October 2026, after dry run 2 (dryrun/REPORT-2026-10-27-run2.md): title limit 90 characters; word
count runs from the opening paragraph to the Updated line, Sources excluded; banned words and product names are not
checked inside words quoted from a source (a product name there becomes "[the AI tool]"); a step the table does not
give may stand only as a plain action with no figure, duty, period or rule.

Decided on 27 October 2026: a REVISE stage after a FIX review, one pass only, then one more REVIEW. The judge pass
on a PASS is Opus 5 or Fable, never Opus 5.5.

Decided on 27 October 2026, after dry run 3 (dryrun/REPORT-2026-10-27-run3.md): the pack is never rebuilt while a
loop is in flight (edit prompts/, run build.sh between loops). Mechanical rules added: a word is a whitespace token
with a letter or digit; mode names, Download, Add to Matter, Open in Drafting and timings are stripped by WRITE when
copying captions and on-screen lines and are a List B fault; every federal rule sentence or list item says federal;
a rule mapping no table row gives is a List A 1 fault; the second REVIEW re-reads each applied row against its
objection; REVISE leaves rows addressed to a person as NOT APPLIED; a source's own words are exempt from the 35-word
rule; the opening paragraph points at nothing outside itself; captures are capped at 8; the research table writes
`Primary (mirror)`; QUESTION's details section may use level 3 headings.

Decided on 27 October 2026, after dry run 4 (dryrun/REPORT-2026-10-27-run4.md): rules are written as concepts, not
as cases. Never paraphrase a rule: the source's operative words (the shortest span with the verb, its condition and
its scope) sit in quotation marks and the writer's words only around them; a row with no operative sentence is named
and not stated. Every length limit counts the page's own words only; quoted source words never count and are never
cut for length. Every sentence that states a rule names whose rule it is in that sentence. A review's Fix column
names what a sentence must carry and never drafts it; a Fix whose wording would break the pack is applied as an
objection. A third severity, owner, for faults only a person can cure; owner rows never decide a verdict. Captions
and on-screen lines state only what is visible; a mode, button, timing or result Irys reached is dropped with what
hangs on it. The opening paragraph points at nothing outside itself and REVIEW tests it.
