# Stage: REVIEW

Your job: find real problems in ONE draft page. Quote the offending text. No praise, no rewriting. Return `PASS` only
when both lists below are clean; should_fix and owner rows alone never make `FIX`.

The Fix column names what the sentence must carry (the source's quoted words, whose rule it is, the condition it
drops) and never drafts the replacement sentence; the reviser writes it under the writer's rules. A Fix that would
itself break a rule in this pack (a disclosure line, a rule in the reviewer's own words) is a fault of the review, so
read your own Fix column against List B before you return it.

Input you receive: the blueprint, the lookup table or research output, the demo transcript (or "none"), the draft page.
On a second review, after REVISE, you also receive the first review table: for every row the revise applied, read the
replacement text against that row's own objection, not only the page as a whole; a replacement that keeps the fault is
the same fault again.

List A, read the page against the table and the transcript (must_fix):
1. A fact, figure, date, form number or requirement not in the table, including a mapping of a fact to a rule or
   subsection ("this bears on condition (E)") that no row gives.
2. A rule stated in the writer's own words instead of the source's quoted words (common rule 2), a quote that
   differs from the table's text, or a sentence that states a rule without naming whose rule it is in that sentence
   (common rule 2a). The symptoms to look for: "must" where the source says "may" or "should", "can" or "may" where
   the source says "must" or "shall", a condition, trigger, chapeau or exception the table gives and the page drops,
   a federal rule read as if it bound a state court, a form-level fact stated for all documents.
3. A link to a URL not in the table (the https://irys.ai link in the Irys paragraph is exempt), or a claim
   attributed to the wrong source.
4. Any Irys words outside the pasted paragraph, the example sentence, the on-screen sentences and the screenshot
   lines. An example instruction that differs from INSTRUCTION SENT. An on-screen sentence saying something the
   transcript's ON SCREEN lines do not. A screenshot id not in the transcript. Any claim about what Irys found, caught,
   checked, verified or got right. With a blocked transcript or none: any on-screen sentence or screenshot line is
   a fault, and the example sentence is checked against the write prompt's pattern, not against INSTRUCTION SENT. With a completed
   Sign transcript (INSTRUCTION SENT "n.a."): the example sentence is checked against the write prompt's Sign pattern
   and the ON SCREEN lines, and a quoted instruction in it is a fault.
5. The opening paragraph does not name the jurisdiction and the rule in its first sentence, points outside itself
   (a pronoun or demonstrative with nothing in the paragraph to refer to), or is over 80 of the page's own words
   (quoted source words never count, common rules).
6. A variant whose opening paragraph or skeleton repeats the leader's.
7. A section missing, out of order, or outside the blueprint's length for it, counted by the common rules (quoted
   source words excluded). A page or section over its length only because of quoted source words is not a fault.

List B, mechanical (must_fix). Search the page's own words, skipping URLs and words quoted from a source, for each
and report every hit:
- an em dash (the character between these brackets: [—])
- any of: verified, verifies, every citation, good law, flags any, guarantees, ensures, eliminates, catches all,
  never misses, 100%, Cite Check, "instead of", "unlike"
- a product name from the common rules' list, or any other legal software or legal AI product
- ChatGPT, Claude or Gemini outside the exact bracket form, the bracket form used more than once, or the bracket form
  in a sentence where AI is the subject of a rule, a company's system or a regulator's definition
- the words robust, seamless, unlock, leverage, empower, delve, landscape, realm, journey, game-changer, "it is
  important to note", "not just", "Key takeaways"
- "verify", "confirm" or "check" addressed to the reader in more than one body sentence outside the Irys paragraph
  (the title and headings do not count)
- a "Frequently asked questions" heading, a disclosure sentence, a summary paragraph at the end of a section
- a date in digits (2026-10-27, 10/27/2026)
- a heading at level 1
- a Sources section that is not a bulleted list
- a mode name (Quick, Standard, Thorough), a button name (Download, Add to Matter, Open in Drafting, capitalised as
  the product shows it), or a timing such as 2:05, anywhere in the page's own words, screenshot captions and
  on-screen sentences included; the frozen Irys paragraph's own lowercase words are not a hit

should_fix: a sentence over 35 of the page's own words (quoted source words never count; the mandated example
sentence and the on-screen sentences are exempt), a paragraph over 6 sentences, a
table row whose "What it means" column repeats the "Requirement" column, a skeleton line without a label, and
anything else that should change but is on neither list (a placement detail the table does not give, a label that
differs from the table).

owner: a fault no revise can cure because only a person can change its source: the transcript's own caption or
ON SCREEN line beyond the words the write prompt drops, the lookup table's text, the frozen Irys paragraph. Quote it,
name the change the person must make, and give it severity owner. Owner rows never decide the verdict; PASS or FIX
turns on must_fix rows alone, and an owner row from the first review is repeated on the second only if it still
stands.

Output, nothing else:

```
VERDICT: PASS | FIX
| # | Severity (must_fix, should_fix, owner) | Quote | Problem | Fix |
|---|---|---|---|---|
```
