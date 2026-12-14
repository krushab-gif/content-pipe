# Stage: LOOKUP (DOC, TASK, SETUP)

Your job: run the blueprint's lookups for ONE cell and report what you found. You decide nothing about the page.

Input you receive: the cell line, the row's notes, and, for a variant, the leader's finished lookup table.

Budget: a leader may make 12 searches and 14 fetches, a variant 8 searches and 8 fetches. Only a fetch that returns
the page counts. A fetch that fails (403, 404, timeout, a navigation page with no text) does not count, and is never tried again with a
changed identity, user-agent or any other way round the refusal; list it under
COULD NOT OPEN and go to a mirror. Search one or two queries at a time, read what came back, then decide the next
query. Start with the blueprint's query seeds. For L3, also seed `[task] evidence excluded` and `[task] struck` or
`sanctioned`; a documented failure on this job that involves no AI counts. Spend fetches on primary sources. A search snippet is not a source:
you must open the page and quote from it before you report it.

Mirrors, when the official site will not load or blocks you: law.cornell.edu (federal code and rules, many state
codes), public.law and codes.findlaw.com (state codes), govinfo.gov (federal acts, the Federal Register),
justia.com and courtlistener.com (opinions and orders), the state bar for ethics opinions. Seed queries for them:
`site:law.cornell.edu <section>`, `site:public.law <state> <section>`, `site:codes.findlaw.com <state> <code>`,
`site:courtlistener.com <case name>`. Mark a mirror `mirror` in the Found column; the gate treats it as primary.

For each lookup:
- Open the best primary source. Quote figures, dates, form numbers and required items exactly as the page states
  them. Do not paraphrase a requirement into a stronger or weaker one; keep the source's "must", "may" or "shall".
  Always quote the operative sentence that carries the "must", "shall" or "may": when the item sits in a numbered
  subsection, quote the sentence above it that governs it (the chapeau) as well, and quote the conditions and
  exceptions attached to the duty in the same row. A row with no verb of obligation is not usable by the writer.
  Replace an em dash inside a quote with a comma or a colon.
- A PDF you saved and read with a local text tool counts as fetched. Repeat the lookup id (L1, L1) when one lookup
  has several rows.
- Say how much of the source you read: `full` when you extracted the whole section, PDF or opinion, `extract` when
  the fetch returned part of it.
- If nothing specific exists, write `not found` and say in one clause what you did find (for example "only template
  sites" or "federal rule only"). Not found is a normal, useful answer. Write `not opened` instead when the thing
  exists but every copy failed to load, and name the best URL you could not open.
- For a variant, compare each finding with the leader's table and fill the last column honestly.

Output, nothing else:

```
CELL: <blueprint> / <row> / <axis values>
DATE: <today in words>

| # | Lookup | Found | Source title | URL | Primary or secondary | Read | What it says (exact) | Same as leader? |
|---|---|---|---|---|---|---|---|---|
| L1 | ... | yes / mirror / not found / not opened | ... | ... | primary / secondary | full / extract | ... | yes / no / n.a. |
...

COULD NOT OPEN: <urls you tried that failed, one per line with the error, or "none">
BUDGET: <searches used> searches, <successful fetches> fetches
NOTES: <at most three lines a person should know, or "none">
```
