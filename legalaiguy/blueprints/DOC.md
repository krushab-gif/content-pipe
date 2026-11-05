# Blueprint DOC: a document a lawyer produces

The page tells a lawyer what this document must contain in this place, shows its shape paragraph by paragraph, and
tells them what to check when AI drafted it. Irys is always on (Workbench drafting).

## Cell

`DOC / <document> / <state or "any"> / <practice area or "any">`

- Leader: `<document> / any / any`. Title pattern: `Can AI draft a <document>, and how do you check it?`
- State variant: `<document> / <state> / any`. Title pattern: `What must a <State> <document> contain?`
- Practice variant: `<document> / any / <practice area>`. Title pattern: `<Document> in <practice area>: what changes`
- State and practice together is never a cell. Pick the strong axis (state) and fold the other into the body.

## Lookups (fixed, five, in this order)

| # | Lookup | What to search for | Primary source looks like |
|---|---|---|---|
| L1 | Governing rule | the statute, court rule or regulation that requires or shapes this document here | a section on a .gov, courts.*.gov, or legislature site |
| L2 | Required contents | what the rule says the document must state, enclose or attach | the same section, or the official form's instructions |
| L3 | Deadline or timing | when it must be sent, served or filed, and any waiting period it starts | the same section or the procedure rule |
| L4 | Format or form | a mandated form number, pleading format, caption, font or line rule | the official form, a court rule on format |
| L5 | Sample | an official or bar-published sample of this document here | a court self-help page, a bar page, a legal-aid page |

For the leader, run the five lookups at the federal level and for one state named in the row as the leader's example.
For a variant, run the five for that state (or that practice area) only.

Query seeds, replace the brackets: `[document] requirements [state] statute`, `[document] [state] rules of court`,
`[state] judicial council form [document]`, `[document] sample [state] bar`.

## Gate (count, do not judge)

### Leader

PASS when L1 or L2 found a primary source (or a mirror of one) at any level, and L5 found a sample from an official,
bar or legal-aid page. Otherwise NOT READY, with NEXT FETCH filled, and a person decides.

### Variant

PASS when both hold:
1. L1 or L2 found a primary source (or a mirror of one) specific to this state (or practice area), and
2. that source states at least one requirement the leader's table does not contain (a different trigger, a required
   statement, an enclosure, a waiting period, a form).

Variant FOLD when only L3 differs (a deadline alone), or when L1 and L2 found nothing specific, or when the specific
source repeats the leader's rule. A FOLD produces one table row for the leader, never a page.

REJECT when nothing was found at all, or when the only sources are template sites. REJECT is recorded with the reason
so nobody re-runs the cell for 90 days.

## The slot that must differ between any two pages

The opening paragraph and the "What the rule requires" section. A variant's opening paragraph names the state and the
rule in its first sentence. Two pages whose "What the rule requires" tables have the same rows are the same page; the
second one folds.

## Page outline

1. Opening paragraph, no heading, under 80 words: the direct answer, the governing rule by name, the consequence of
   getting it wrong. Quotable on its own.
2. `## What the rule requires`: a table, columns Requirement | What it means | Source. 3 to 8 rows from L1 and L2.
   If the document has no governing rule here, say so in one sentence and give the practice standard instead, cited.
3. `## When it has to go out` (from L3, omit if nothing found).
4. `## The shape of the letter` (or "of the filing"): the sample skeleton. One line per paragraph of the document,
   format `**Paragraph n, <label>.** what it states and why`. 6 to 10 lines. Built from L2, L4 and L5, not from
   memory.
   Where L4 mandates a format or form, state it here with the form number and a link.
5. `## What to give the AI` : 4 to 6 bullets. First mention uses the bracket form from the common rules. Leader: full
   section. Variant: two sentences then the bullets.
6. `## What to check in the draft`: 5 to 8 numbered checks, each tied to a row of the table or to a known AI failure
   (invented authority, wrong jurisdiction, missing required statement, wrong deadline, settlement words that waive
   privilege). Cite where a check comes from a rule.
7. Irys section: heading about the reader's job (`## Drafting it from the file`), then the frozen paragraph
   `P-DRAFT` from `irys-spine.md`, then the example sentence, the on-screen sentences and the screenshot lines from the
   demo transcript, as the write prompt describes.
8. `## Sources`: a bulleted list, one bullet per URL cited, as `Title, URL (accessed <date in words>)`.
9. Last line: `Updated on <date in words>`.

Length: leader 1,200 to 1,600 words. Variant 800 to 1,200. Section 4 is the part a reader keeps; do not shorten it. Counted by the common rules: the page's own words, quoted source words excluded.

## Demo (leader only)

The files are the records the document is drafted from: for a demand letter, the contract, an invoice and the
client's note of what happened; for a complaint, the client's facts memo and the contract. The instruction asks for
the draft for the leader's example state and names the governing rule from L1.
