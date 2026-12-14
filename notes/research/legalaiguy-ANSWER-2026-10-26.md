# legalaiguy: the answer
26 October 2026. Evidence: 16,984 US keywords from 9 Keyword Planner batches,
cross-referenced against 18,016 harvested autocomplete queries and 14,828 Reddit posts.

## Publish one page per legal work artifact, chosen by trend, not by volume.

12 artifacts, about 50 pages. Not the 150 estimated before the data came in.

## Why trend and not volume

Of 37 practitioner artifacts with real US search volume:

| | artifacts | searches/mo | direction |
|---|---|---|---|
| shrinking | 24 | 68,790 | falling |
| growing | 13 | 33,690 | rising |

The bigger half is the dying half. Ranking by volume would have pointed
straight at it.

What is shrinking is template lookup:
retainer agreement -64%, witness list -56%, preservation letter -36%,
exhibit list -33%, answer to complaint -32%, proof of service -30%.

What is growing is AI applied to the task, and artifacts that are hard to get right:
contract review +191%, privilege log +84%, meet and confer +80%,
deposition summary +63%, appellate brief +26%, discovery responses +24%.

Read plainly: people stopped googling "retainer agreement template" and started
asking an assistant. The demand did not disappear. It moved to exactly the place
we want to be cited. The trend data is the strategy validating itself.

## The 12

| artifact | mo. volume | competition | YoY |
|---|---|---|---|
| contract review | 3,290 | 24 | +191% |
| privilege log | 970 | 0 | +84% |
| meet and confer letter | 160 | 2 | +80% |
| deposition summary | 650 | 8 | +63% |
| appellate brief | 1,610 | 11 | +26% |
| discovery responses | 330 | 3 | +24% |
| jury instructions | 220 | 0 | +24% |
| motion to compel | 2,870 | 11 | +19% |
| demand letter | 16,890 | 30 | +16% |
| trial brief | 1,390 | 8 | +10% |
| tolling agreement | 680 | 8 | +5% |
| legal research | 2,020 | 31 | +1% |

31,080 searches/month, growing, and almost entirely uncontested by advertisers.

Start with the five where Irys does the task most directly: contract review,
privilege log, deposition summary, discovery responses, meet and confer letter.

Demand letter is the volume anchor but it is the one contested entry at
competition 30. Expect it to behave differently from the rest.

## Facets per artifact

Each artifact supports 4 to 6 distinct pages, measured from the query data:
what it is, what goes in it, example or format, how to produce one,
the rules that govern it, and where it goes wrong.

Privilege log, measured: what it is 17 queries, what goes in it 6,
example or format 16, how to make one 5, rules under FRCP 23.

## What this is not

It is not an impressions play. 31,080 searches a month is small, and the
honest expectation is that classic search traffic stays small while the
category keeps shifting to assistants. The bet is citation, which was the
stated priority: leads first, assistant citations second, impressions last.

Measure it with the Bing Copilot grounding-query report and Ahrefs Brand Radar,
not with Search Console impressions. Impressions will look like failure for
months even if this works.

## What was ruled out, with reasons

- Consumer document demand (bill of sale 823,430, power of attorney 627,200,
  NDA 44,280). Huge, and it is LegalZoom's. No Irys logic.
- Vendor comparison (clio, harvey, westlaw). Belongs on irys.ai as money pages.
- Careers, paralegal and law-student content. Largest Reddit theme, no budget.
- The 24 shrinking artifacts above, including every pure template page.
- Five heads that looked large and were not legal at all: timeline was Google
  Maps, redlining was housing discrimination, case summary was the LA Superior
  Court records portal, subpoena was people who had been served, contract
  template was roommate and sublease agreements.

## Still blocking

`WPCOM_SITE=irys0.wordpress.com` in the lab .env lists one destination.
legalaiguy receives nothing until it reads both sites. Only Krushabh can edit it.

No article prompt has been written. That waits for a go, per standing instruction.
