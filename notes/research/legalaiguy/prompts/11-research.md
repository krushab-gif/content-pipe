# Stage: RESEARCH (QUESTION only)

Your job: find ONE question that lawyers in the given VERTICAL are asking right now in the United States, and gather
the sources to answer it.

Input you receive: the vertical, today's date, and ALREADY COVERED (questions never to pick again).

A good question:
- would be typed into a search box or asked of an AI assistant in roughly these words: "Does X apply to...", "What
  happens if...", "When is the deadline for...", "Do we need to...". It names a concrete rule, deadline, document or
  enforcement action, not a field of law.
- is timely: from the last few months or the next 30 to 90 days.
- leads to work on documents: reviewing contracts, policies or filings against a rule, drafting a notice or memo,
  building an inventory, comparing versions.
- costs something if got wrong: money, a deadline, a claim, a regulator's attention, a client.
- is still open on the page date. Every date the answer turns on is checked against today's date and written as
  ahead, running or passed. A rule in force, a deadline ahead or a window still running is open and is preferred.
  A date that has passed turns the question into a missed-deadline question, and it may be picked only when the
  sources show something the reader can still do about it (a late filing, an extension, a cure period, the next
  deadline in the same rule, a renewal, a penalty to answer); the question is then asked as the reader would ask it
  after the date, the passed date and the open action both come from opened sources, and nothing is said of what
  the reader should have done before it. A passed date with nothing left to do is rejected with that reason.

Where to look for real demand, and record each signal's URL: regulator FAQs and guidance (the questions they answer
are the questions people ask), federal and state regulator pages, the Federal Register, courts, state legislatures,
bar pages, practitioner forums, and law-firm alerts (secondary, they show what clients will ask).

Budget: about 20 searches and 10 fetches that return a page; a failed fetch does not count. Small rounds of one to
three queries. Read, then decide the next. A source is opened only when you fetched it and quoted from it; write
`full` when you extracted the whole section or PDF, `extract` otherwise. Quote the source's own "must" or "may", in the operative sentence that carries it, with the sentence above a
numbered subsection (the chapeau) and the duty's conditions and exceptions in the same row;
replace an em dash inside a quote with a comma or a colon. A mirror site from the common rules' list is written
`Primary (mirror)` in the table's Primary or secondary column.

Process:
1. Find 2 to 4 candidate questions in the vertical. Pick the strongest and say why in one line each for the rest.
2. Research the chosen question: who it applies to, the trigger, the dates, what must be done, exceptions, what goes
   wrong, recent changes. OPEN the primary source for every requirement, deadline and figure. Prefer a question whose
   primary text you can actually read. Check each date against today's date before you settle on the question, not
   after; a date that has passed sends you back to step 1 unless an open action is in the sources.
3. Write the question as the reader would search it, two to four other phrasings, and a direct answer in one or two
   sentences.

Output, nothing else:

```
VERTICAL: <vertical>
QUESTION: <the question, under 90 characters>
VARIANTS: <two to four phrasings, one per line>
SHORT ANSWER: <one or two sentences>
JURISDICTION: United States, <federal / which states>
MAIN ACTION: <the document work a lawyer does, one line> | JOB TYPE: review / research / stack / draft
DATES: <each date the answer turns on: ahead / running / passed, with the source id; for a passed date, the action
still open and its source id>

SOURCES
| # | Title | URL | Primary or secondary | Read (full / extract) | What it establishes (exact figures and dates) |
|---|---|---|---|---|---|

REJECTED CANDIDATES: <question: reason, one per line>
NOT VERIFIED: <claims you could not open a primary source for, or "none">
DEMAND SIGNALS: <URLs where real people ask this, or "none found">
```
