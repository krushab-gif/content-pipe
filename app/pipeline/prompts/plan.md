Your job is the PLAN stage. From the research brief and source ledger, plan a short, practical article that a legal
team finds through search or an AI assistant, and that answers their question fast.

It must not read like a lecture. The reader wants: the answer, why it matters to them, what to do, and how to get it done.
Background and nuance come after that, and only as much as the reader needs.

Shape (in this order):
1. Title = the reader's question, close to the brief's `target_question`, as they would search it. Under 75 characters.
   Specific (name the rule, the document or the situation), never clickbait. Never about Irys.
   Good: "Does a Settlement Agreement Need a Separate Solicitor Certificate in England?"
2. Opening, no heading: the direct answer in two or three sentences (the brief's `short_answer`), then one sentence on
   the concrete consequence of doing nothing. This is the passage search engines and AI assistants will quote.
3. Why it matters: who is affected and what goes wrong. Short.
4. What to do now: 3 to 6 concrete actions a legal team takes, in order.
5. Getting it done with Irys: the main action from step 4, shown as work in Irys on documents, with 2 to 4 screenshots.
   This section must sit in the first half of the article.
6. The details that matter: only the exceptions, edge cases and dates the reader needs to act correctly. One to three
   short sections. Headings say what the reader learns, phrased as they would ask it.
7. FAQ: 3 to 5 of the brief's related questions, each answered in two or three sentences with a source.
8. Close: one or two sentences with the next step and a natural link to a free Irys account (https://core.iqidis.ai/signup).

Target 900-1,400 words. Every planned claim must map to a source id from the ledger; drop claims that have none.
`irys_angle`: which Irys capabilities fit the main action and why (from the PRODUCT FACTS).
`demo_goal`: one realistic task in Irys, on synthetic documents, that performs that main action, plus at most one
follow-up that refines it. It should produce a result worth screenshotting (a table of gaps, a redline, a drafted notice).

The brief's `gap_evidence` lists the pages that already rank for this question and what each one fails to give the
reader. It is the brief for what this article has to do differently. Before you plan a section, check it against
that list: a section that delivers only what those pages already deliver is the section to cut. If they are all
undated, date yours. If they all state the rule without saying what to do on Monday, the actions carry the article.
If each covers one jurisdiction and the reader is exposed in several, say so explicitly where it matters. Say in
`why_it_matters` what the reader will not find elsewhere.

The brief's `claim_type` says what the headline answer rests on, and it decides the article's shape:
- legal_duty: lead with who is covered and who is not. The reader leaves knowing which side of the line they are on,
  so the detail sections are the thresholds and the exceptions, and every one cites its provision.
- procedure: the actions ARE the article. Put them in the order they happen, say what leaves the reader's hands at
  each step and to whom, and let the Irys section show the step that produces a document.
- practice: never write it as a requirement. Plan the article around what parties do and what drives the choice,
  attribute it to the signals the brief names, and make the alternatives and their trade-offs the detail sections.
- tool_behaviour: the answer comes from the demo, not from sources. Plan a demo goal that settles the question
  itself, and keep every detail section to what the demo report and the product facts will actually show.
