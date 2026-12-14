# Blueprint QUESTION: a live question in one vertical

The page answers one question lawyers in a vertical (financial regulation, healthcare, insurance, real estate,
immigration, and others added to `rows.md`) are asking now. This is the irys0 shape with jurisdiction pinned to the
United States, the vertical as the axis, no FAQ, no disclosure, and one added section on the AI angle. Irys is on.

## Cell

`QUESTION / <vertical> / <question>`. There are no leaders and no variants. Each question is its own page. The
research stage finds the question; the ledger keeps it from being found twice.

## Research (discovery, not a fetch list)

Use `prompts/11-research.md`. Budget about 20 searches and 10 fetches. The question must be:
- something a lawyer in this vertical would type or ask an AI assistant, in roughly those words,
- tied to a rule, deadline, enforcement action or ruling from the last few months or the next 30 to 90 days,
- answerable with work on documents (a review, a notice, a memo, an inventory),
- still open on the page date: a deadline ahead or a window running is preferred; a date that has passed is taken only
  as a missed-deadline question with an action the sources show still open,
- not on the ALREADY COVERED list, which includes irys0's ledger.

## Gate

PASS when at least 2 sources were opened (fetched and quoted from), at least 1 of them primary or a mirror of a
primary text, the question is specific (names the rule, the date or the document), and no date on the research
output's DATES line is passed without an open action and its source beside it. FOLD does not exist here.
REJECT with the reason otherwise; NOT READY does not exist here either, every QUESTION cell is its own leader.

## The slot that must differ

The question itself. Two questions that share the same rule and the same action are one page.

## Page outline

1. Title = the question, under 90 characters, as the reader would search it. Never about Irys or AI.
2. Opening paragraph, no heading, under 80 words: the direct answer, then the consequence of doing nothing.
3. `## Why it matters`: who is affected, what goes wrong, the deadline. 60 to 120 words.
4. `## What to do now`: 3 to 6 concrete actions, in order.
5. Irys section, in the first half of the page: heading about the reader's job, the frozen paragraph for the job type
   (`review`, `research`, `stack` or `draft`, whichever the main action is), then the example sentence, the on-screen
   sentences and the screenshot lines from the demo transcript, as the write prompt describes.
6. `## What to give the AI and what to check`: 3 to 5 bullets. Bracket form on first mention here, and nowhere else on
   the page: a sentence about an insurer's, employer's or regulator's AI says `AI`. What files to attach, what to ask,
   what in the answer must be read against the source. (Delete this section for a pure irys0 page.)
7. `## The details that matter`: one to three short sections under level 3 headings (the one place level 3 is used),
   phrased as the reader would ask them. Only the
   exceptions, edge cases and dates the reader needs to act correctly.
8. Close: one or two sentences with the next step, under 50 words. No link, no CTA.
9. `## Sources` as a bulleted list, one bullet per URL, then `Updated on <date in words>`.

Length: 900 to 1,400 words. Counted by the common rules: the page's own words, quoted source words excluded.

## Demo (every cell)

The files are what the MAIN ACTION works on: a policy, a contract, a notice, a facts memo. The instruction asks the
question of those files for the named jurisdiction and names the rule from the research output.

## Cadence

Each vertical has a weight in `rows.md`. A run picks the vertical least recently written, weighted. A person changes
weights; the model never does.
