# legalaiguy: article-volume table, 26 Oct 2026

Question answered: how many genuinely distinct articles can each category produce, and how does that compare with irys0.
Dimension lists: legalaiguy-dimensions-2026-10-26.json (Haiku enumeration, 26 Oct). Raw counts were padded with
near-synonyms, so trimmed counts are used: litigation artifacts 166 -> 110, transactional 59 -> 40, contract types 94 -> 70,
software categories 50 -> 35, AI-workflow topics 63 -> 45. Practice areas 27, industries 22, jurisdictions 52, angles 10
used as listed. A density factor removes cells where the content would not actually differ.

| # | Category | Sample titles | Content types a page can carry | Grid | Articles |
|---|---|---|---|---|---|
| 1a | Artifact, jurisdiction-free | How do I prepare a privilege log? / What goes in a deposition summary? / Can AI draft a meet and confer letter, and how do you check it? | answer-first opening, numbered steps, annotated structure of the document, worked example on fictional facts, common-mistakes list, governing rule box with court or bar link, AI section (what to give it, what it gets wrong, how to check), FAQ | 150 artifacts x 6 real angles | 900 |
| 1b | Artifact x US jurisdiction (procedural only) | Motion to compel under the California CCP: what the rule requires / Privilege log requirements in federal court vs Texas / Deposition notice timing in New York | the state rule in plain English, deadlines table, differences from the federal rule, how the artifact changes, AI section, FAQ | 60 procedural artifacts x 16 jurisdictions (federal + 15 largest states) x 2 angles | 1,920 |
| 1b+ | same, all 52 jurisdictions | same | same | 60 x 52 x 2 | 6,240 |
| 1c | Contract type x angle (x industry) | What to check when reviewing an MSA / Red flags in a SaaS subscription agreement / How to redline an NDA with AI and verify it / Reviewing a construction MSA: what is different | clause-by-clause checklist, red-flag list, redline approach, negotiation fallbacks, industry variant, AI section, FAQ | 70 types x 6 angles = 420; plus top 20 types x 10 industries x 2 angles = 400 | 820 |
| 1d | Artifact x practice area | Demand letter in a personal injury case / Deposition summary for medical malpractice / Discovery responses in employment litigation | how the document differs in this practice, what the other side expects, worked example, AI section, FAQ | 30 artifacts x 12 practice areas x 2 angles x 50% density | 360 |
| 2 | Tool-category guides, no vendor names | What kind of software summarises depositions, and how to test one on your own transcripts / What a solo needs from time-and-billing software / How an in-house team should evaluate contract review tools | what the category does, what to test with your own documents, what to ignore, cost structures, questions to ask a vendor, FAQ | 35 categories x 4 buyer contexts x 3 angles x 70% density | 300 |
| 3 | Lawyer AI-workflow questions (proven citation lane, no competitor comparisons) | How do lawyers protect client data when using a general AI tool? / Redacting before upload: what has to come out / Can you bill a client for AI time in Texas? | the rule or bar opinion, step list, a checklist, what goes wrong, state variant where bar opinions differ, FAQ | 45 topics x 3 contexts x 2 angles = 270; plus 30 bar-opinion topics x 5 states = 150 | 400 |

## Row 4 added after the first draft

| 4 | Renewing event stream: AI-in-practice events (the irys0 mechanism, in the lane irys0 does not cover) | Court sanctions a lawyer for fabricated citations in a summary judgment brief: what check would have caught it / Judge X now requires an AI-use certification on every filing: what to attach / State bar opinion on billing AI time: what changes in your engagement letter | what happened, which work product it was, the exact failure, the check that would have caught it, what the court or bar now requires, what to change in the artifact, FAQ | sanctions decisions: 2,217 recorded to 25 Oct 2026 (1,514 US), about 55 a month averaged over the database's life, rate rising; court AI standing orders and state bar AI opinions: hundreds and about 30 states respectively, counts unverified today (tracker 403, NCSC 404) | 2,200 backlog + 50 to 100 a month |

## Totals

| Scope | Articles | Research needed |
|---|---|---|
| Jurisdiction-free only: 1a + 1c + 1d + 2 + 3 | about 2,800 | none beyond naming the governing rule and linking the court or bar page |
| plus 1b at 16 jurisdictions | about 4,700 | state rule lookup on each 1b page (lookup, not case-law analysis) |
| plus 1b at all 52 jurisdictions | about 9,000 | same, 52 times over |
| plus row 4 backlog | about 11,000 in year one, then 600 to 1,200 a year renewing | read one court order or opinion per page (single primary source, lookup grade) |

## irys0 for comparison

irys0 lane: a substantive law question tied to a specific rule, case or deadline. Grid: 27 practice areas x 55 jurisdictions
(52 US, UK, India, EU) x about 30 recurring question types = about 44,000 cells, and the lane renews itself because law
changes. At 25% density it is still 11,000. 533 posts published 8 to 26 October 2026, so under 5% consumed.

Two differences that matter beyond size:
- irys0 pages are partly perishable (a 2027 deadline article dies in 2027). Artifact pages are durable: a privilege log
  does not change.
- irys0 needs real research on every page (its gate: 2 fully read sources, 1 primary). The artifact lane needs none on
  2,800 pages and lookup-grade research on the rest.

## Files
legalaiguy-dimensions-2026-10-26.json (raw lists), this file.
