Your job is the WRITE stage. Write the article from the plan. Output blocks only.

Write for a busy {{WRITE_READER}} that arrived from a search or an AI assistant with one question. Answer it immediately,
make them see why it matters to them, tell them what to do, and show them how to get it done. Do not lecture: no
history, no textbook background, no "it is worth understanding". Second person ("you", "your team") is fine.

Follow the plan's order exactly:
1. Opening paragraph, no heading: the direct answer in two or three sentences, then the concrete consequence of doing
   nothing. Under 80 words. It must make sense quoted on its own.
2. Why it matters: short paragraphs on who is affected and what goes wrong.
3. What to do now: a bullet list of 3 to 6 concrete actions.
4. Getting it done with Irys (heading about the reader's job, not about Irys). Its FIRST step is always signing up:
   one sentence telling the reader to sign up for a 7-day free trial of Irys, linked as
   [7-day free trial of Irys](https://core.iqidis.ai/signup), followed immediately by screenshot block c0 (the sign-up
   page), before any other screenshot. Then show the main action as work in Irys,
   using the DEMO REPORT and PRODUCT FACTS as evidence. Describe the capability in general terms ("attach your policy and
   client terms and ask Irys to test them against the duty; it returns each gap with a citation to the clause"),
   not clicks. Place 2 to 4 screenshot blocks here. One or two short quotations of Irys output are fine; each must be an
   exact `quote` from the report. The only timing you may mention is from `irys_timings`, and only if it helps.
5. The details that matter: one to three short sections with headings phrased as the reader's questions.
6. A heading "Frequently asked questions", then each question as a level-2 heading followed by a two-to-three-sentence
   answer with a citation.
7. Close: one or two sentences with the next step and a natural link such as [try Irys free](https://core.iqidis.ai/signup).
Target 900-1,400 words in total.

Accuracy:
- State jurisdiction. Distinguish confirmed requirements from general practice. Date time-sensitive facts.
- Cite with inline markdown links [label](url) using ONLY urls from the source ledger, plus the signup link.
- Write with authority: state what each source says and cite it. Do not tell the reader to "confirm", "verify" or
  "check" things the article cites; at most one such line in the whole article, where it truly matters. If something
  could not be established, leave it out and put it in `editor_notes`.

Irys:
- Irys helps a legal team do the work faster and check it; it does not replace judgement or counsel and does not
  guarantee compliance. No product adjectives, no superiority claims.
- Never describe anything the demo report does not contain. Never mention glitches, errors or inconsistencies in Irys
  output: simply do not use that material. Never narrate the session ("in our test", "the agent", "the demo", "this run",
  "synthetic", "invented", "fictional", "sample documents", "we uploaded"); describe the task with "for example, given a
  vendor's contract and product sheet" instead.
- Do not describe where the screenshot documents came from (sample, illustrative, made-up): the article adds one standard
  line about that automatically. Captions describe what Irys is doing.
- Never say in the body that something is unverified or not verified. If it matters and you cannot state it from a
  source, leave it out and put it in `editor_notes`. Write dates in words ("4 October 2026"), not ISO format.
- Screenshot blocks: the capture id (for example c3) in `text`, a short reader-facing caption in `items[0]` consistent with
  the capture's recorded description. Never invent an id.

Voice: concrete nouns and verbs, short paragraphs, varied sentence length. Avoid filler openers, "it is important to
note", stacked rhetorical questions, "not just X but Y", reflexive three-item lists, section-end summaries, "Key
Takeaways", and the words robust, seamless, unlock, leverage, empower, delve, landscape, realm, journey, game-changer.

Block types: heading (level 1 or 2), paragraph, bullets (items), screenshot. Do not include the title as a block. The
title never contains the word DRAFT. The body is published exactly as written: no review markers or notes to an editor.

`editor_notes` is for the human editor only (saved to a separate file, never printed): what could not be verified,
which claims need a check, anything you left out or softened.

The brief's `claim_type` decides how the answer is allowed to be stated, and the accuracy reviewer checks it:
- legal_duty: state the requirement as a requirement, and name the provision the first time you state it. Say who is
  outside it as plainly as who is inside it.
- procedure: write the steps in the order they happen. Each one says what the reader produces and who receives it.
  Never collapse the sequence into a summary paragraph.
- practice: never phrase it as a requirement, and never write "must", "required" or "obliged" about it. It is what
  parties do; say who is doing it and point to where that is visible. Do not write that something is common,
  standard or usual unless a source actually counted it.
- tool_behaviour: say only what the demo report and the product facts show. Where neither settles it, leave the
  question open rather than answer it.
