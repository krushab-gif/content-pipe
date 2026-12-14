# Blueprint TASK: a job done on documents

The page tells a lawyer what this job checks for in this practice area, what the AI gets wrong on it, and how to read
the output. Irys is always on; the spine paragraph is picked by job type.

## Cell

`TASK / <task> / <practice area or "any"> / <state or "any">`

- Leader: `<task> / any / any`. Title pattern: `Can AI <task>, and what do you check?`
- Practice variant: `<task> / <practice area> / any`. Title pattern: `<Task, as a noun phrase> in <practice area>: what to check`
- State variant: `<task> / any / <state>`. Only for research, pleading and discovery tasks, where a state rule shapes
  the job. All other tasks: state is never a cell.

Job type (for the Irys paragraph): `review` (redline, compare, mark up), `research` (case law, statute, memo),
`stack` (same questions across many documents), `draft` (produce a document from files). The row says which.

## Lookups (fixed, four)

| # | Lookup | What to search for | Primary source looks like |
|---|---|---|---|
| L1 | The checklist | what a competent lawyer checks for when doing this job in this practice area | bar practice guides, CLE outlines, court self-help, treatise tables of contents on a .edu or bar site |
| L2 | The authority behind each item | the rule, statute or case that makes each checklist item matter | statute, court rule, leading case on an official or law-school site |
| L3 | The known failures | documented ways this job goes wrong, including AI-specific ones (invented citations, wrong version, missed clause) | sanctions orders, bar opinions, court standing orders on AI |
| L4 | Output standard | what the finished product must look like or contain (memo format, redline conventions, privilege log fields) | court rule, bar guidance, official template |

Query seeds: `[task] checklist [practice area]`, `[practice area] [document type] review checklist bar`,
`[task] AI sanctions order`, `[practice area] [task] standing order AI`.

## Gate (count, do not judge)

### Leader

PASS when both hold:
1. L1 found at least 6 checklist items in total, summed across sources, each from a bar, court, .edu, official or
   mirror page (template and vendor pages never count), and each with an authority in L2, and
2. L3 found at least one documented failure in a primary source: a sanctions order, a bar opinion or a court
   standing order, on an official site or a mirror.
Counting rules: an evidence item (what document proves a category) is a checklist item; one rule in L2 may be the
authority for several items; a source from one state serves an "any" leader when the page names that state
beside the item; L3 need not concern this task, a failure in any filing counts.
Otherwise NOT READY, with NEXT FETCH filled.

### Variant

PASS when L1 produced at least 5 checklist items specific to this practice area that are not on the
leader's checklist, and L2 found authority for at least 3 of them.

FOLD when L1 found fewer than 5 specific items, or the items repeat the leader's. A FOLD produces one row for the
leader's "By practice area" table: Practice area | What changes | Source.

REJECT when L1 found nothing beyond template sites or vendor pages.

## The slot that must differ

The `## What this job checks for` list. If two pages share more than 2 items, the second folds.

## Page outline

1. Opening paragraph, no heading, under 80 words: what the job is, whether AI can do it, the one thing a lawyer still
   has to do. Names the practice area if a variant.
2. `## What this job checks for`: numbered list, 6 to 12 items, each `**Item.** why it matters, [source](url)`.
3. `## What to give the AI`: 4 to 6 bullets. Bracket form on first mention. What files, what instruction, what not to
   paste (privileged or client-identifying material unless the tool's terms allow it).
4. `## Where it goes wrong`: 3 to 5 short paragraphs from L3, each with its source. AI failures and human ones.
5. `## How to read the output`: 4 to 8 numbered checks tied to the list in section 2 and to L4.
6. Irys section: heading about the reader's job (for review `## Checking the other side's draft`, for research
   `## Running the research`, for stack `## Asking the same questions of the whole stack`, for draft `## Drafting it
   from the file`), then the frozen paragraph for the job type, then the example sentence, the on-screen sentences
   and the screenshot lines from the demo transcript, as the write prompt describes.
7. `## Sources` as a bulleted list, one bullet per URL, then `Updated on <date in words>`.

Length: leader 1,000 to 1,400 words. Variant 800 to 1,100. Counted by the common rules: the page's own words, quoted source words excluded.

## Demo (leader only)

The files match the job type (see the demo prompt). The instruction is the job itself, in the reader's words, for a
named state or practice area, and names at least one item from the L1 checklist to look for.
