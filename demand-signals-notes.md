# Real-user demand signals: what is verified, what is not, what to test after a few runs

Written 2026-10-28 from the 50-topic research-only harness and live probes. Nothing here is implemented yet.

## Why this exists

In the 50-topic run, 110 "real user signals" were recorded across 38 of 45 articles. On inspection:

| | |
|---|---|
| never opened, search snippet only | 43/110 (39%) |
| wording describes someone actually asking | 31/110 (28%) |
| wording describes a publisher publishing | 13/110 (12%) |
| on an actual community or Q&A host | 12/110 (11%), in 9 of 45 articles |
| articles with zero signals of any kind | 12 of 50 slots |

The schema is `{url, what_it_shows}`. A URL is all it takes. Nothing checks that a human asked anything.

## Verified by live probe, 2026-10-28

- **Arctic Shift** (arctic-shift.photon-reddit.com) works with no key and no login. Live since 2023-08-03,
  last commit 2026-10-11, monthly dump cadence held through 2026-09, 1738 stars, no licence, one maintainer
  funded by donations. Author's words: "my (limited) API", "this is a free service, so be considerate".
  Rate limits are dynamic; 429 carries `X-RateLimit-Reset`.
- **Free-text search requires a subreddit.** `query=` with no `subreddit=` returns 400.
- **Free-text search fails on large subreddits.** `query=non-compete&subreddit=Lawyertalk` returns real
  threads. The same query against r/startups returns 422, as does any `query=` against it. The plain
  listing (`subreddit=startups` with no query) is fine. Read: full-text search is only optimised for
  smaller subs, which is the author's documented "parameter combination I haven't optimized" case.
- **`site:reddit.com` through web_search returns no Reddit threads** for a real legal query (tested on the
  UK October 2026 harassment duty). Every result was a law firm. So web_search is not the unrestricted
  fallback it looked like.
- **Stack Exchange API works** with no key: 300 requests/day, `quota_remaining` returned in the body.
  law.stackexchange.com relevance is poor and the site is small, so it is a backup, not a primary.
- Arctic Shift rejects Python's default user agent (403). It answers normal browser-class fetchers,
  which is the same family as the pipeline's web_fetch. Not worked around.

## What this means for the design

Live free-text search cannot be the foundation: it is blind to exactly the big general subreddits where
non-lawyers (founders in r/startups, HR in r/humanresources) ask legal questions. The monthly dumps solve
that completely, with a 4 to 6 week lag and no rate limit, because the search happens locally.

Proposed shape, not built:
1. Dumps for breadth, searched locally across any subreddit regardless of size.
2. Arctic Shift live for recency, on the smaller legal subs where `query=` is supported.
3. PullPush (api.pullpush.io) as a second operator for the live leg.
4. Stack Exchange as a non-Reddit backup.
5. A health check at run start. If no demand source answers, every article in the run records
   "demand source unavailable" rather than quietly passing with zero signals.

Subreddit list is a PREFERENCE, never a filter: a legal question asked in r/SaaS still counts.

## To test after a few live runs

- [ ] Does requiring at least one signal actually reject ~16% (the harness figure) or more in production?
- [ ] How often does Arctic Shift 429 or go down over a month of real runs?
- [ ] Does the dump-based local search surface questions the live API misses, and by how much?
- [ ] Which subreddits actually produce usable signals, so the preference list can be re-ranked on evidence
      rather than on the guess it starts from?
- [ ] Is 422 on large subs stable, or does it vary with server load?
- [ ] After the fetch fixes land, does `url_not_in_prior_context` drop from the measured 6 per 5 articles?

## Related measured facts

- Fetch budget is the binding constraint, not search: 3 of 5 retried articles hit 12/12 fetches, none
  reached 25/25 searches.
- 12 of those fetch calls were wasted on errors: 6 `url_not_in_prior_context` (invented URLs) and
  6 `url_not_accessible`.
- Duplicate questions on the same topic are acceptable when the question and the reader goal differ.
  Dedupe on the question, not the subject area. Thin content is the thing to avoid, not overlap.
