# Blueprint SETUP: a firm process, mostly outside the AI

The page tells a lawyer how to set up a process in their practice, which rule governs it, and where AI belongs in it
and where it does not. Irys is off unless the row says on; when on, the spine paragraph is Intake or Sign.

## Cell

`SETUP / <process> / <practice area or "any"> / <firm shape: solo | small team | any> / <state or "any">`

- Leader: `<process> / any / any / any`. Title pattern: `How do you set up <process> in a small law practice?`
- Practice variant: `<process> / <practice area> / any / any`. Title: `<Process> for <practice area> practices`
- Firm-shape variant: only when the process differs by shape in a way a rule or standard names (supervision duties,
  trust accounting roles). Title: `<Process> as a solo` or `... for a small team`.
- State variant: only when the governing rule is state-adopted with material differences (trust accounting, file
  retention periods, e-signature validity, conflict-check standards). Title: `<Process> in <State>: the rule that applies`

## Lookups (fixed, four)

| # | Lookup | What to search for | Primary source looks like |
|---|---|---|---|
| L1 | Governing rule | the professional conduct rule, statute or standard that governs this process | ABA Model Rule and its state adoption on the state bar site, state statute |
| L2 | The standard | what the rule or guidance says the process must include | bar ethics opinions, practice management guidance from a bar, court rule |
| L3 | The AI rule | what the bar or court says about using AI in this process | bar AI opinions, ABA Formal Opinion 512 as reproduced on a bar or .edu site, court standing orders |
| L4 | The sample | an official checklist, template or sample policy for this process | state bar practice management pages, legal-aid or court pages |

Query seeds: `[process] rules of professional conduct [state]`, `[process] ethics opinion bar`, `[process] AI
ethics opinion [state] bar`, `[process] checklist state bar practice management`.

## Gate (count, do not judge)

### Leader

PASS when L1 found the governing rule on a bar, court or legislature site or a mirror of its text, and L3 found at
least one AI opinion or order on a bar, court or official site or a mirror. Otherwise NOT READY, with NEXT FETCH
filled.

### Variant

PASS when L1 or L2 found a primary source specific to this practice area, firm shape or state that adds at
least one duty, step or period the leader's table does not contain.

FOLD when the only difference is a number (a retention period, a fee threshold) with no change of duty. The number
becomes a row on the leader's table.

REJECT when L1 found nothing beyond vendor or consultant pages.

## The slot that must differ

`## The rule that governs this` and `## The setup, step by step`. Same rule and same steps means the same page.

## Page outline

1. Opening paragraph, no heading, under 80 words: what the process is for, the rule that governs it, what goes wrong
   without it.
2. `## The rule that governs this`: table, Duty | What it requires | Source. 3 to 6 rows from L1 and L2.
3. `## The setup, step by step`: numbered, 5 to 10 steps, each one or two sentences, from L2 and L4. Name the
   documents the step produces (an engagement letter, a conflict log, a retention schedule). A step the table does
   not give may stand only as a plain action with no figure, duty, period or rule.
4. `## Where AI fits, and where it does not`: 3 to 5 bullets from L3. Bracket form at the first body mention of the
   reader's own AI tool (the heading is not a mention). Each bullet
   names a step from section 3 and says what the rule allows there.
5. Irys section, only when the row says Irys on: heading about the reader's job (`## Where the work lands when it
   arrives` for Intake, `## Getting the agreement signed` for Sign), then the frozen paragraph, then the example
   sentence, the on-screen sentences and the screenshot lines from the demo transcript, as the write prompt describes.
   When off, skip this section entirely and do not mention Irys anywhere.
6. `## Sources` as a bulleted list, one bullet per URL, then `Updated on <date in words>`.

Length: 900 to 1,300 words. Counted by the common rules: the page's own words, quoted source words excluded.

## Demo (leader only, Irys on only)

Intake: one incoming letter with an attachment, uploaded to Intake; the capture shows the register row and the facts
pulled out. Sign: one agreement, carried to the Send for signature sheet and no further. Irys off: no demo stage.
