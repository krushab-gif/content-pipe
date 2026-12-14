# legalaiguy content strategy, handoff
Date: 24 October 2026. Owner: Krushabh Mistry, Irys.

## 1. What this is

legalaiguy.wordpress.com is a second WordPress property, separate from irys0.wordpress.com.
The question this work set out to answer: what should it publish, and how do we know.

Nothing has been published to it yet. No prompt has been written or changed. No decision is locked.

## 2. Current state of the property

| | irys0.wordpress.com | legalaiguy.wordpress.com |
|---|---|---|
| Posts live | 433 of 456 | 1 (hello-world) plus an about page |
| Indexed in Google and Bing | yes | no |
| Google verification installed | yes | yes |

Both sites carry the same Google verification token in the head of the homepage,
installed through the WordPress.com REST API, confirmed live.

legalaiguy is absent from search results. The cause is that it has one post, not a
configuration fault. Nothing to fix.

### Blocker, needs Krushabh

The lab environment file still lists one publish destination:

    WPCOM_SITE=irys0.wordpress.com

Until it reads both sites and the container is brought back up, legalaiguy receives
nothing no matter what we decide here. I am blocked from editing that file.

### Search console setup, still open

- Google Search Console: use URL prefix with HTML tag verification, not a domain property.
  A domain property needs DNS, which a free wordpress.com subdomain cannot provide.
  Each site is a separate property. There is no merged reporting, so irys.ai data will
  never be polluted by the WordPress sites.
- Sitemap: WordPress generates sitemap.xml automatically. It still needs submitting inside
  each property to get the indexed-versus-submitted report.
- Bing: finish Google verification on both sites first, then run one import from Google
  Search Console so all three land together. It carries verification and sitemaps across
  once. It is not a live sync. Watch the www versus non-www variant.
- Note: WordPress.com serves a 403 challenge to anything claiming to be Googlebot from a
  non-Google IP. This is correct anti-spoofing, not a fault. The real verification crawler
  gets the page.

## 3. Research on how AI answer engines pick sources

Relevant because the goal is being cited when a lawyer asks an AI assistant, not only
ranking in classic search.

- Ahrefs, 2 March 2026, 863K keyword SERPs and 4M AI Overview URLs: 37.9% of cited URLs
  also rank in Google's top 10. The same study in July 2025 found 76.1%. The drop is
  attributed to Gemini 3 expanding a query into many sub-queries. Roughly a third of cited
  pages now appear only in those sub-query results.
  Correction worth recording: I initially told Krushabh an agent had inverted this finding.
  I was wrong and the agent was right. I had read the older study.
- Practical effect: the targeting unit is a question plus the sub-queries it fans out into,
  not a keyword with a volume number.
- Schema markup showed no measurable effect in Ahrefs' controlled test. Do not spend on it.
- Freshness and putting the answer near the top of the page did correlate with citation.
- Legal queries trigger an AI Overview only 23.6% of the time, so the category is less
  saturated than medical or finance.
- ChatGPT in Thinking mode changes about 75% of its cited sources versus normal mode, and
  roughly halves Reddit's share while government, academic and official sources gain.
- Do not buy prompt-volume data. The same query was priced at 9,200 and 250,800 by two
  vendors, and panels observe well under 1% of real usage. Ahrefs Brand Radar at about $50
  and Bing's free Copilot grounding-query report cover the need.

## 4. Competitor map, and why the first version was wrong

An agent reported two large open gaps. Cloudflare had blocked it from the sites most likely
to fill them, so both claims were weaker than they read. Checked directly:

- State-by-state legal reference is occupied. FindLaw runs templated per-state pages under
  a state hub, for example an Ohio civil statute of limitations page. Nolo has a single
  all-states chart. The copy is consumer-facing, not practitioner-facing.
- Practitioner deadline questions are held by thin SEO sites such as
  courtdeadlinecalculator.org and lifelawhub.blog. Beatable on quality, but an AI assistant
  can cite the state court rule directly instead.
- Practical AI guidance for lawyers is not an empty field. The ABA's Law Technology Today,
  the D.C. Bar, NALA and Lawline all publish there. None publish at volume, but they
  outrank a new blog on authority permanently.

Conclusion: every evergreen category already has an owner with more authority than a new
WordPress site will ever have. Category hunting was the wrong frame.

## 5. Demand research

### Sources

Reddit blocks scraping. Data came from Arctic Shift, a public Reddit archive.
13,817 deduplicated posts from r/LawFirm, r/Lawyertalk, r/paralegal and r/biglaw,
July 2025 to October 2026. 5,473 of those have a question-shaped headline.
Raw data and working files are in the session scratchpad. Six cited posts were spot-checked
against the archive and the upvote and comment counts matched exactly.

### Two agents, one usable

- Agent A returned 99 "questions" that were mostly Wikipedia definitions attributed to bare
  homepage URLs, and claimed Reddit was blocked. It had in fact already downloaded 11 MB of
  real Reddit threads and then ignored them. Its report was discarded. Its raw data was kept
  and is the basis of everything below.
- Agent B did genuine work, was honest about what blocked it, and its numbers verified.

### Three method errors found and fixed, in order

1. Ranking by upvotes surfaces venting, not questions. Emotional posts draw far more
   engagement than practical ones, so the first "top billing questions" list came back as
   crying, hating the job and feeling disrespected.
2. Over-correcting for that, a tone filter deleted real questions for containing words like
   hate, salary or bonus. It killed genuine asks such as "I hate billing, how do you guys do
   them efficiently?" Removing the filter roughly quadrupled the billing count. Krushabh
   caught this one.
3. The keyword patterns leaked. "fee" matched inside "feel", so "Do you feel threatened by
   AI?" counted as a billing question. Plurals were missed too, for example "filings".

### The structural error, caught by Krushabh

The first ranking used eight topics chosen in advance. Measured afterwards, those eight
matched only 9.6% of question posts. The other 90% could not appear in the ranking no
matter how large it was. It ranked my own guesses, not the data.

Redone bottom-up: count the words that actually recur across all 5,473 question headlines,
build themes from what comes back, then measure. Coverage rose to 40.3%.

### Result

| theme | asks | share | can the asker buy a $299 seat |
|---|---|---|---|
| Career, jobs, hiring, pay | 752 | 13.7% | no |
| Paralegal and legal-assistant role | 467 | 8.5% | rarely |
| Solo and small-firm building | 292 | 5.3% | yes |
| AI in practice | 259 | 4.7% | yes |
| Practice-area specific | 236 | 4.3% | partly |
| Software and case management | 190 | 3.5% | yes |
| Court procedure and litigation | 157 | 2.9% | partly |
| Billing and time entry | 136 | 2.5% | partly |
| Client intake and consultations | 68 | 1.2% | yes |
| Ethics, malpractice, bar complaints | 50 | 0.9% | partly |
| Trust accounting and IOLTA | 9 | 0.2% | weak |

The two largest themes are worthless commercially. Job seekers, associates and paralegals
do not buy seats. Chasing raw volume would have pointed at the biggest audience with no budget.

Also corrected: deadlines, docketing and trust accounting had been ranked as major themes
on an agent's summary. In the full corpus "docket" appears in 4 question headlines,
"deadline" in 5 and IOLTA in 9. Near-noise treated as a pillar.

### What hides in the unclassified 60%

Checked rather than assumed. The largest unclassified posts are chatter with no content
value: a Cornell case thread with 1,329 comments, politics, drinking, best buy-it-for-life
products. Four real themes were missed, all smaller than the lanes identified:

| missed theme | asks |
|---|---|
| Client reviews and online reputation | 59 |
| Malpractice insurance, tail coverage, cyber | 47 |
| Virtual assistants, answering services, outsourcing | 22 |
| Paid ads, PPC, Google Ads, landing pages | 17 |

## 6. The source-selection error, and r/legaltech

The four subreddits were chosen by an agent, from a loose prompt, and never audited.
A whole ranking was built on that choice. Source selection decides the answer, so it is the
step to do first and by hand.

Audited afterwards. r/legaltech is a better fit than all four combined: 1,000 posts in four
months, and the top threads are Irys's buyer mid-evaluation.

- "Lawyers using ChatGPT: how are you protecting client data?" 124 comments
- "Retainer language explicitly banning clients from using AI to check a firm's work" 110
- "We trialed CoCounsel, Harvey and Legora, here is why we're building our own" 90
- "Unpopular opinion: most Legal AI tools are not worth paying for" 80
- "Help me understand what Harvey has that Claude plus connectors do not" 62
- "Reasons to reject Harvey / Legora" 62

Also live and on-target, smaller: r/ediscovery, r/LegalOps.
Dead ends, checked: r/inhouse is a graphic design community, r/inhouselawyers has 2 posts,
r/InHouseCounsel stopped in 2025, r/LegalTechAI stopped May 2026, r/lawpractice dead since 2020.
In-house counsel and big-firm partners have no live Reddit presence. That is not a sampling
gap, they are not there.

## 7. Recommendation as it stands

Not a locked decision. Current best read:

Target the solo and small-firm owner as an audience rather than a subject category. The same
person asks three overlapping things: how to build the practice, which software to buy, and
how to use AI safely. That is 625 distinct questions, 11.4% of everything asked, and it is
the group that holds budget.

A recommendation made earlier and since withdrawn: publishing against new rulings and rule
changes for freshness. Tested and not supported. Event-anchored headlines number only 76 in
13,817 and they underperform the average post. The two that broke through were both
AI-and-law events, which is a narrow intersection rather than a strategy.

## 8. Open questions

1. Rerun the demand analysis with r/legaltech, r/ediscovery and r/LegalOps included.
2. Cluster by meaning rather than keywords. Keyword matching has now failed three times in
   visible ways. Embedding 5,473 headlines and clustering them removes the assumption that
   shared words mean shared topic. Cost: about 2.5 GB one-time install, two minutes of
   compute, no API spend. Not started, awaiting a go.
3. Pull Google Search Console query data for irys0. It is free, it is already yours and it
   is the only real search-demand signal in reach. Its limit is that it shows only queries
   where irys0 already ranks, so it confirms rather than discovers. Bing Webmaster Tools
   keyword research and Google Keyword Planner fill that gap free. Semrush at roughly $140
   a month is only worth it for competitor keyword gaps.
4. Decide the publishing angle, then write the prompt. Krushabh's standing instruction is
   that no article prompt is written or changed before he confirms.

## 9. Files

- legalaiguy-demand-2026-10-24.md, the demand evidence with linked example questions
- Session scratchpad holds ALL_POSTS.json (13,817 merged posts), ALLQ.json (5,473 questions),
  BOTTOMUP.json (themes with examples), UNCOVERED.json (the unclassified set),
  legaltech_new.json (1,000 r/legaltech posts)
