# Artifact citation test, 2026-10-26

## Caveats

- Coverage: 72 of 72 lookups returned an answer. None were gated. 54 of 72 returned at least one citation: Perplexity 24 of 24, Google 24 of 24, ChatGPT 6 of 24.
- Location: this connection looks like it exits from India. ChatGPT answered 08B by offering to tailor to a US or an Indian court, and for 12A and 12B it cited Indian sources only (indiankanoon.org, supremecourt.gov.in, sci.gov.in, indiacode.nic.in, ecourts.gov.in). Google was requested with gl=us and hl=en, but the IP can still bias it. Google showed an AI Overview on 24 of 24 here; the earlier run saw 0 of 20 from a similar connection. Treat all numbers as location-dependent.
- ChatGPT logged out: 18 of 24 answers came from model knowledge with no web search, no inline links and no Sources control. Its 13 total citations are the only ones it showed, so its columns are a floor and say little about what it would cite with search on.
- Perplexity: the sources panel sits behind a sign-up overlay. The links were read from the page DOM with no sign-in and no form interaction. Each lookup listed 10 sources. 12B first returned "Sign up and repeat your request." and was retried once, which returned the full answer.
- Google AI Overview: the cited links are encrypted, so sources are the visible site labels, mapped to domains by name. "Show all", "Show more" and "+N" labels can hide further sources, so Google counts are a floor. Cards from YouTube (12 entries) and Reddit (4 entries) are counted as sources. YouTube is classed OTHER. Without YouTube the displaceable shares below are 47.5 percent for A and 72.8 percent for B. AI Overviews load late; a first read at about 3 seconds showed no overview on 5 pages that did show one after 5 seconds, so all Google lookups were read after a 4 second wait plus polling. Organic top 5 comes from the displayed URL lines; their order changed between two loads of 04A.
- Classification is by domain and is a judgement call. thomsonreuters.com (including practicallaw and westlaw), lexisnexis.com and lexis.com are AUTHORITY. AmLaw 100 firms and large publishers are BIGPUB. Small and mid law firms are SMALLSITE. Nonprofits, legal aid, courts-adjacent orgs without a .gov or .edu domain, trade magazines, news, video, SlideShare, LinkedIn and arXiv are OTHER. Where a label gave no domain (for example The Legal Connection, GenText, LibGuides) the domain was inferred from the name.
- Stability control 12B, against the earlier run: Perplexity kept aallnet.org, kybar.org, uw.edu and emory.edu and added thomsonreuters.com (twice), americanbar.org, ohio.gov, arxiv.org and harvey.ai. ChatGPT moved from ncsc.org, stanford.edu, uw.edu and ucdavis.edu to three Indian government domains. Google moved from no AI Overview, with Reddit and Quora in results, to an AI Overview citing thomsonreuters.com, clio.com, legalbrandmarketing.com and YouTube, with no Reddit or Quora in the organic top 5. 12B was not stable between runs.
- One pass per lookup, no repeats.

## Counts by engine and phrasing

Citations are counted per source entry. Google rows count AI Overview citations. Organic top 5 is shown on its own rows.

Phrasing A (pure procedure)

| Engine | Answered | Total sources | AUTHORITY | BIGPUB | VENDOR | SMALLSITE | REDDIT | OTHER |
|---|---|---|---|---|---|---|---|---|
| Perplexity | 12 of 12 | 120 | 60 | 6 | 17 | 16 | 0 | 21 |
| ChatGPT | 12 of 12 | 5 | 4 | 0 | 0 | 0 | 0 | 1 |
| Google (AI Overview) | 12 of 12 | 60 | 23 | 1 | 3 | 16 | 1 | 16 |
| Google (organic top 5) | 12 of 12 | 60 | 23 | 1 | 11 | 13 | 0 | 12 |

Phrasing B (AI applied to the task)

| Engine | Answered | Total sources | AUTHORITY | BIGPUB | VENDOR | SMALLSITE | REDDIT | OTHER |
|---|---|---|---|---|---|---|---|---|
| Perplexity | 12 of 12 | 120 | 24 | 8 | 73 | 4 | 0 | 11 |
| ChatGPT | 12 of 12 | 8 | 3 | 0 | 4 | 0 | 0 | 1 |
| Google (AI Overview) | 12 of 12 | 75 | 12 | 3 | 37 | 4 | 3 | 16 |
| Google (organic top 5) | 12 of 12 | 60 | 7 | 1 | 42 | 5 | 0 | 5 |

## Share of citations going to displaceable domains (VENDOR + SMALLSITE + OTHER)

All three engines combined, AI Overview citations for Google:

- Phrasing A: 90 of 185, 48.6 percent.
- Phrasing B: 150 of 203, 73.9 percent.

By engine (A, then B):

- Perplexity: 54 of 120 (45.0 percent), 88 of 120 (73.3 percent).
- ChatGPT: 1 of 5 (20.0 percent), 5 of 8 (62.5 percent).
- Google AI Overview: 35 of 60 (58.3 percent), 57 of 75 (76.0 percent).
- Google organic top 5: 36 of 60 (60.0 percent), 52 of 60 (86.7 percent).

## Per artifact

Slot exists means at least one displaceable citation in at least one engine for that phrasing. Detail is displaceable over total citations per engine (P Perplexity, C ChatGPT, G Google AI Overview).

- 01 contract review: A slot exists (P 7/10, C 0/0, G 2/5); B slot exists (P 9/10, C 0/0, G 7/7).
- 02 privilege log: A slot exists (P 3/10, C 0/1, G 0/3); B slot exists (P 9/10, C 0/0, G 7/8).
- 03 meet and confer letter: A slot exists (P 7/10, C 0/0, G 7/7); B slot exists (P 10/10, C 0/0, G 4/6).
- 04 deposition summary: A slot exists (P 9/10, C 0/0, G 3/3); B slot exists (P 9/10, C 5/5, G 6/7).
- 05 appellate brief: A slot exists (P 3/10, C 0/1, G 7/8); B slot exists (P 4/10, C 0/0, G 4/5).
- 06 discovery responses: A slot exists (P 3/10, C 0/1, G 1/2); B slot exists (P 9/10, C 0/0, G 5/6).
- 07 jury instructions: A slot exists (P 0/10, C 0/0, G 1/6); B slot exists (P 4/10, C 0/0, G 3/5).
- 08 motion to compel: A slot exists (P 3/10, C 0/0, G 5/6); B slot exists (P 8/10, C 0/0, G 4/8).
- 09 demand letter: A slot exists (P 10/10, C 0/0, G 5/7); B slot exists (P 9/10, C 0/0, G 5/6).
- 10 trial brief: A slot exists (P 2/10, C 0/0, G 1/2); B slot exists (P 7/10, C 0/0, G 4/7).
- 11 tolling agreement: A slot exists (P 7/10, C 0/0, G 3/7); B slot exists (P 7/10, C 0/0, G 5/6).
- 12 legal research: A slot exists (P 0/10, C 1/2, G 0/4); B slot exists (P 3/10, C 0/3, G 3/4).
Note on 12A: the only displaceable citation is one ChatGPT link to indiankanoon.org in an India-framed answer; Perplexity and Google show none. Note on 07A: Perplexity shows none; the one slot is on Google.

## Ten most-cited domains

Counted as the number of lookups (of 72) that cite the domain at least once. Four domains tie at 4 lookups for places 8 to 11, so all four are listed, with citation entries in brackets.

1. thomsonreuters.com: 14 lookups (16 entries), AUTHORITY
2. youtube.com: 12 lookups (12), OTHER
3. americanbar.org: 11 lookups (14), AUTHORITY
4. clio.com: 9 lookups (9), VENDOR
5. uscourts.gov: 7 lookups (12), AUTHORITY
6. casemark.com: 7 lookups (8), VENDOR
7. ca.gov: 6 lookups (7), AUTHORITY
8. ezel.ai: 4 lookups (15), VENDOR
9. plaintiffmagazine.com: 4 lookups (4), OTHER
10. advocatemagazine.com: 4 lookups (4), OTHER
11. reddit.com: 4 lookups (4), REDDIT

## Google

- AI Overview fired on 24 of 24 lookups.
- Reddit in the organic top 5: 0 of 24. Reddit appeared as a card inside the AI Overview on 4 of 24 (03B, 05B, 10B, 12A).

## Irys, iqidis and wordpress citations

0 of 72 lookups cite irys.ai, iqidis.ai, irys0.wordpress.com or legalaiguy.wordpress.com. Checked in every cited source and every Google organic top 5 entry.
