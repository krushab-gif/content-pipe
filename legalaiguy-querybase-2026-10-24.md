# legalaiguy query base and category finding
Date: 24 October 2026. Owner: Krushabh Mistry, Irys.
Status: finding, not a decision. No prompt written. Nothing published.

## 1. What was built

A search-demand base harvested from live autocomplete, not from guesses.

| | |
|---|---|
| Seeds | 103, grouped from the 14,828-post Reddit corpus plus bare head terms |
| Probes per seed | 48 (a-z suffixes, 15 qualifier suffixes, 7 question prefixes) |
| Engines | Bing and DuckDuckGo (Google 403-blocked, backfills later) |
| Raw unique queries | 18,016 new, 23,251 including the earlier Google pilot |
| After cuts | 16,650 |
| Artifact heads found | 117, covering 93% of the survivors |

Method note: Reddit was used only to build the legal vocabulary and the seeds.
The demand signal itself is autocomplete, which is what people actually type.
This is the fix for the problem recorded in the previous handoff, that Reddit
tells you what lawyers discuss, not what they query.

## 2. Cuts applied, all reversible

| cut | removed | example |
|---|---|---|
| non-US | 691 | legal ai tools india |
| local service | 968 | in-house counsel jobs near me |
| jobs and school | 807 | in-house counsel salary |
| consumer seeking help | 426 | free legal document review |
| vendor navigational | 499 | legal chatgpt login |
| off-domain drift | 379 | how to smoke walleye fillets |
| vendor brand, belongs on irys.ai | 2,831 | clio v6, harvey ai benchmark |

The drift cut is measured, not guessed: a query was kept only if it shares at
least one content word with the 6,175 real legal question headlines.

The vendor-brand cut follows the decision already made, that "X vs Y",
"X pricing" and "X alternatives" are irys.ai money pages and do not belong here.

## 3. The finding

The organising unit in this data is the **legal work artifact**, not a topic.

Evidence: a first pass classified 53% of queries as unshaped. Reading that pile
showed it was not different content. It was the same artifacts with no question
word attached ("bates numbering not working", "motion to compel subpoena
response", "interrogatories ct"). Recounting on the artifact as the unit lifted
coverage to 93%.

This matters because an artifact head is simultaneously three things:
1. a bounded question with a definite answer, which is what gets cited
2. a thing practitioners look up rather than discuss
3. a task Irys performs

Point 3 is the scope filter you set, that the logic leads to Irys rather than
the words. A page that definitively answers what belongs in a privilege log is
intrinsically about work Irys does. Nothing has to be bolted on.

## 4. The visible Irys filter

| group | queries | heads | verdict |
|---|---|---|---|
| A. Irys performs this task | 4,874 | 34 | publish |
| B. no Irys logic: careers, practice areas, software buying | 3,984 | - | drop or irys.ai |
| C. too vague to be a page | 6,611 | - | drop |

Group B holds paralegal, legal assistant, personal injury law, estate planning,
family law, criminal defense, case management software, practice management
software, legal billing software, law firm software, legal tech, in-house
counsel, ediscovery, client intake. Software-buying heads are commercially real
but they are irys.ai pages by the split already agreed.

## 5. Group A, the publishable heads

See the table at the end. 34 heads, 4,874 queries of support.

## 6. Volume

Each head carries several genuinely distinct facets, each with its own query
support. Measured, not assumed:

| head | queries | facets with real support |
|---|---|---|
| privilege log | 126 | what it is 17, what goes in it 6, example or format 16, how to 5, rules 23 |
| bates numbering | 190 | what it is 25, example or format 48, how to 19, tools 10 |
| deposition summary | 72 | what it is 8, example or format 17, how to 6, tools 18 |
| contract review | 390 | what it is 9, example or format 26, how to 12, tools 109 |
| legal memo | 110 | what it is 5, example or format 54, how to 9 |
| interrogatories | 112 | what it is 15, example or format 9, how to 8, rules 8 |

34 heads at roughly 4 to 5 supported facets each is about 150 pages, each one
answering a different real query. That is volume without spun duplicates, which
matters because the actual penalty risk here is Google's scaled content abuse
policy, not backlinks.

## 7. Why this is not already owned

The previous handoff concluded every evergreen category has an incumbent with
permanent authority. That holds for consumer-facing legal reference, which is
FindLaw, Nolo and Cornell LII. It does not hold for practitioner work artifacts.
Nobody authoritative publishes "what belongs in a privilege log under FRCP" or
"what a deposition summary looks like" at volume for the person who has to make
one. The handoff noted the incumbent copy is consumer-facing. That is the gap.

## 8. What is still needed

1. Volume layer: run the 34 heads through Google Keyword Planner and Bing
   Webmaster Tools. Only Krushabh can run these. The plain list is ready.
2. Google backfill: the harvester resumes and fills only the Google gaps when
   the 403 lifts. One command, no rework.
3. Still blocking publication, unchanged from the previous handoff:
   `WPCOM_SITE=irys0.wordpress.com` in the lab .env lists one destination.
   Until it reads both sites, legalaiguy receives nothing.

## 9. Group A table

| head | queries | example queries |
| legal research | 395 | legal research; legal research ai; ai legal research; legal research log |
| contract review | 390 | contract review; ai contract review; contract review ai; contract review log |
| subpoena | 279 | subpoena; subpoena ky; subpoena ga; subpoena nc |
| document review | 266 | ai document review; document review ai; document review dc; document review qc |
| legal forms | 233 | legal forms; legal forms ky; legal forms ks; legal forms ga |
| case history | 221 | case history az; case history cs; case history ea; case history hc |
| redlining | 206 | redlining; redlining nc; redlining kc; redlining ai |
| legal brief | 196 | legal brief; a legal brief; legal brief ai; afr legal brief |
| bates numbering | 190 | bates numbering; bates numbering pdf; bates numbering law; bates numbering app |
| case summary | 161 | case summary; case summary ai; case summary nh; case summary cpr |
| case brief | 156 | case brief ai; case brief of; case brief com; case brief gpt |
| contract template | 147 | contract template; contract template ai; contract template nz; contract template pdf |
| timeline | 142 | v-timeline; px.timeline; timeline.js; video-timeline |
| legal citation | 140 | legal citation; legal citation cf; legal citation id; legal citation ai |
| privilege log | 126 | privilege log; privilege log nj; privilege log on; privilege log ccp |
| data extraction | 119 | data extraction; data extraction api; data extraction sdk; data extraction llm |
| legal templates | 113 | legal templates; 12 legal templates; legal templates w9; legal templates nc |
| interrogatories | 112 | interrogatories; interrogatories hk; interrogatories nh; interrogatories nz |
| legal memo | 110 | legal memo; legal memo pad; legal memo irac; legal memo font |
| court filing | 110 | court filing; e court filing; court filing nc; court filing bc |
| contract drafting | 97 | contract drafting; contract drafting ai; us contract drafting; uj contract drafting |
| medical record review | 90 | medical record review; va medical record review; medical record review ai; ai medical record review |
| pleadings | 85 | pleadings; pleadings cpc; pleadings cpr; pleadings cplr |
| legal document | 84 | legal document ai free; legal document drafting; drafting legal document; legal document templates |
| litigation support | 82 | litigation support; mcs litigation support; vlss litigation support; litigation support guru |
| deposition transcript | 80 | deposition transcript; deposition transcript pdf; 30b6 deposition transcript; cplr deposition transcript |
| deposition | 75 | as-deposition; best deposition; what is a deposition; deposition summaries |
| case law | 75 | ai for case law; search case law; case law searches; case law finder ai |
| document management | 73 | document management hr; document management ui; document management ai; is document management |
| deposition summary | 72 | deposition summary; deposition summary ai; ai deposition summary; deposition summary pdf |
| discovery responses | 68 | discovery responses; discovery responses ai; mtc discovery responses; discovery responses due |
| case law search | 62 | case law search; ai case law search; us case law search; bc case law search |
| legal drafting | 61 | legal drafting ai; ai legal drafting; ai for legal drafting; legal drafting ai free |
| lease review | 58 | lease review; lease review ai; ai lease review; lease review pro |
---

# ADDENDUM, 26 October 2026: Keyword Planner results

Four exports merged: 11,431 unique US keywords, 9,329,770 searches/month,
including Google's own keyword ideas. Batch 1 covers Oct 2025 to Sep 2026,
batches 2 to 4 cover Mar to Sep 2026.

## The volume does not support the category as scoped

| stage | searches/mo |
|---|---|
| merged raw | 9,329,770 |
| after the standard cuts | 8,013,490 |
| mapped to the 34 heads | 1,283,820 |
| practitioner intent only | 184,040 (14%) |
| after removing consumer templates and software buying | about 64,000 |

## What collapsed, and why

| head | raw | practitioner | what the volume actually was |
|---|---|---|---|
| timeline | 281,930 | 5,460 | Google Maps Timeline |
| subpoena | 230,870 | 1,040 | "meaning of subpoena", people who were served |
| redlining | 131,260 | 960 | housing discrimination, not contract markup |
| case summary | 121,710 | 730 | LA Superior Court records portal |
| deposition | 118,670 | 4,730 | bare definition lookups |
| contract template | 104,870 | 0 usable | consumer DIY: roommate, sublease, lease. Competition 64 |
| case brief | 60,720 | 22,360 | mostly law students |

13 of the 34 heads collapse to under 100 searches/month of practitioner intent:
case history, case law search, court filing, deposition transcript, discovery
responses, document management, lease review, legal document, legal forms,
legal templates, litigation support, medical record review, pleadings.

## What survives, clean

| head | mo. volume | avg competition |
|---|---|---|
| case brief | 22,360 | 6 |
| legal memo | 13,820 | 6 |
| bates numbering | 3,620 | 6 |
| interrogatories | 3,340 | 5 |
| contract review | 2,110 | 24 |
| privilege log | 1,850 | 0 |
| legal brief | 1,410 | 34 |
| subpoena (practitioner slice) | 1,040 | 5 |
| legal research | 940 | 2 |
| case summary (practitioner slice) | 730 | 4 |
| deposition summary | 620 | 8 |

Competition is near zero exactly where practitioner intent is cleanest.
Privilege log is competition 0. FRCP interrogatories is competition 0.
Nobody is bidding on these, which means nobody is investing in the content either.

## A methodological catch that must not be misread

Keyword Planner reports only on keywords you feed it plus ideas it generates
from them. "Motion for summary judgment" returned zero. That is not evidence
of zero demand. It means we never asked.

The 103 seeds were built from Reddit vocabulary, so they missed most of the
legal artifact universe. Proof: demand letter (14,380/mo) and affidavit
(10,620/mo) appeared only as incidental ideas. Neither was seeded. Neither
became a head.

## The consumer and practitioner split dominates everything

Every high-volume legal query is consumer: bill of sale 823,430, power of
attorney 627,200, operating agreement 85,340, NDA 44,280. That is LegalZoom
and Rocket Lawyer territory. It carries no Irys logic and should not be chased.

## What this means

On current evidence this is not a volumetric SEO play. It is roughly 64,000
searches a month spread thinly across about 20 heads with competition between
0 and 6. It is an AI-citation play with a low classic-search floor, which is
the stated priority, but impressions will look small for a long time and that
should be a decision made knowingly rather than discovered later.

## Next step before choosing

Second Keyword Planner pass on the actual artifact list, 5 batches, in
kwp-3-artifact-batches.txt. Until that runs, the head list is known to be
incomplete and ranking it further would be ranking an artefact of the seeds.
