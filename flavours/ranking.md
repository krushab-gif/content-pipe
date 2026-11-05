# Practice area flavours for the Irys article pipeline: ranking

Date of measurement: 2026-11-05. US only. Scores are 1 (weak) to 5 (strong) on four tests, total out of 20.

Tests:
- T1 Regulatory density and change velocity.
- T2 Buyer fit (solos, small firms, small in-house teams who would pay $299/mo; not pro se, not big-enterprise only).
- T3 Demand and underservice (practitioner question volume, thin or dated or jurisdiction-blind answers).
- T4 Irys fit (research plus document drafting a demo can show; not courtroom or negotiation).

Tag rule used throughout: [M] = measured, with URL. [E] = estimated, with the method stated. Scores themselves are judgment calls built on those numbers.

Method notes, read these first:
- Federal Register counts come from the public API (https://www.federalregister.gov/api/v1/documents.json). Counts are agency-tagged. Parent agencies include their sub-agencies, so rows overlap. Never add them up.
- CFR size is a word count of the full eCFR title as of 2026-11-03 with XML tags stripped (https://www.ecfr.gov/api/versioner/v1/full/2026-11-03/title-N.xml). It is a proxy for density. It is not pages.
- Final-rule counts for 2025 are depressed by the deregulation push (2,441 rules, lowest ever per CEI https://cei.org/publication/chapter-3-10kc-2026/ ). 2026 year to date (to Nov 5) is already 2,507, above all of 2025. Use 2024 as the normal year.
- Quote discipline: every figure below was read from the cited page or API response during the run. The verbatim source quote for each figure was not copied into this file. Treat figures as "read from the URL given" and re-check before publishing any of them in an article.
- Reddit, Fishbowl, Lawyerist and ABA group volumes could not be measured (see section 4). Law Stack Exchange tag counts are a lay, all-jurisdiction audience, so they are a weak proxy only.

Federal rule count key, "final rules 2024 | 2025 | 2026 YTD" (proposed rules 2025 | 2026 YTD) [M, Federal Register API]:
All agencies: 3,248 | 2,441 | 2,507 (1,498 proposed in 2025). Executive orders 239 in 2025, 68 in 2026 YTD.

---

## 1. Ranked table (n = 18 areas)

| Rank | # | Area | T1 | T2 | T3 | T4 | Total | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 (tie) | 1 | Healthcare regulatory | 5 | 4 | 4 | 4 | 17 | Densest rulebook with a real small-practice buyer and record enforcement. Best flavour. |
| 1 (tie) | 4 | Consumer finance and fintech | 5 | 4 | 4 | 4 | 17 | Federal retreat pushed the action to 50 states. Very jurisdiction-sensitive, answers are vendor blogs. |
| 1 (tie) | 5 | Startups and venture | 3 | 5 | 4 | 5 | 17 | Best buyer and demo fit. Regulation is lighter, but blue sky and QSBS give verifiable questions. |
| 4 | 3 | Investment management and funds | 4 | 4 | 4 | 4 | 16 | Small advisers, heavy state and SEC overlap. Pairs naturally with startups. First alternate. |
| 5 | 18 | Nonprofit and tax-exempt | 3 | 4 | 4 | 4 | 15 | Thin supply, roughly 40 state registrations. Quiet federal velocity. Good niche. |
| 6 (tie) | 2 | Corporate finance and securities | 4 | 3 | 3 | 4 | 14 | Solid, but overlaps funds and startups. Merge rather than run alone. |
| 6 (tie) | 6 | Data privacy and cybersecurity | 5 | 3 | 2 | 4 | 14 | Highest state velocity, but the most crowded content supply. |
| 6 (tie) | 8 | Immigration (business) | 4 | 4 | 3 | 3 | 14 | High velocity, strong solo base. Mostly federal and form-driven. |
| 6 (tie) | 15 | Employment and labor (baseline) | 3 | 5 | 2 | 4 | 14 | Great buyer fit and state variation, but heavily covered and little federal rulemaking. |
| 6 (tie) | 17 | Commercial contracts and M&A | 2 | 4 | 3 | 5 | 14 | Best demo fit, weak regulatory pull. Needs a regulated angle to be verifiable. |
| 11 (tie) | 7 | Real estate and land use | 3 | 4 | 3 | 3 | 13 | Good solo base. State and local heavy, hard to verify at scale. |
| 11 (tie) | 9 | Tax | 4 | 3 | 3 | 3 | 13 | Huge rulebook, OBBBA churn, but answers need heavy computation and are well served. |
| 11 (tie) | 10 | Insurance regulatory | 3 | 2 | 4 | 4 | 13 | Under-served, 50-state, but a narrow buyer pool. Counts unmeasured. |
| 11 (tie) | 11 | Construction | 2 | 4 | 4 | 3 | 13 | Thin supply, 50-state notice rules. Low federal change, sources are lien vendors. |
| 11 (tie) | 13 | Government contracts | 4 | 2 | 3 | 4 | 13 | FAR overhaul is a 2026 spike. Specialist and mid-size firm buyer base. |
| 11 (tie) | 14 | Energy and environmental | 5 | 2 | 3 | 3 | 13 | Largest rulebook measured, but buyers skew to large firms and enterprise. |
| 17 | 12 | IP (trademark and licensing) | 2 | 4 | 2 | 3 | 11 | Slow rule change, very crowded, mostly forms and filings. |
| 18 | 16 | Bankruptcy and restructuring | 2 | 4 | 2 | 2 | 10 | Court and statute driven, procedure heavy, low regulatory change. |

Reconciliation by index: n = 18 areas. Indices 1 to 18 all appear in the table and in section 2. Difference (1..18 minus written) is empty.

Tie handling: three areas tie at 17. Tie-break by T1 plus T3 (the pipeline's value is verifying fast-moving, under-served answers): healthcare 9, fintech 9, startups 7, funds 8. On that rule funds would edge startups. Startups is kept in the top three because its T2 and T4 are both 5 and because blue sky and QSBS give clean, checkable questions. Funds is the first alternate, and the two share Reg D data (see section 3).

---

## 2. Evidence per area

### 1. Healthcare regulatory (17)
- [M] HHS parent final rules 177 | 119 | 156 (proposed 55 | 88); CMS 50 | 18 | 28; FDA 66 | 74 | 102 (proposed 21 | 30). FDA and HHS are running above 2024 levels in 2026. https://www.federalregister.gov/api/v1/documents.json
- [M] CFR size: Title 42 (public health) 3,281,517 words; Title 21 (food and drugs) 2,872,643; Title 45 (includes HIPAA rules) 1,930,904. https://www.ecfr.gov/api/versioner/v1/full/2026-11-03/title-42.xml
- [M] DOJ False Claims Act FY2025 recoveries over $6.8B (record); health care over $5.7B (about 83 to 84%); 1,297 qui tam suits (prior record 980). https://www.justice.gov/index%2Ephp/opa/pr/false-claims-act-settlements-and-judgments-exceed-68b-fiscal-year-2025
- [M] Certificate of need: 35 states plus DC in 2026 (NASHP-based report; North Carolina status conflicting). https://www.beckersasc.com/new-asc-development/certificate-of-need-laws-by-state-in-2026/
- [M] AMA 2024 benchmark: 42.2% of physicians in private practice (60.1% in 2012), so a large independent base still needs counsel. https://www.ama-assn.org/about-ama/research/physician-practice-benchmark-survey
- [M] CY2026 Physician Fee Schedule final rule at 90 FR 49266 (Nov 5, 2025), corrected at 91 FR 12071. Annual rule, annual change.
- [E] Demand: JD Supra "hipaa" topic shows 6,057 results with items dated through Nov 4 2026 (https://www.jdsupra.com/topics/hipaa/ ), so general HIPAA is well supplied. Underservice is in state corporate practice of medicine, business associate agreements and CON, where search results were mostly vendor marketing blogs and a 2012 settlement note. Method: manual review of top results for "do we need a business associate agreement" style queries, qualitative.
- Not verified: CPOM state count, HIPAA Security Rule rulemaking status, a Becker's "37 state measures on healthcare consolidation in 2025" headline (page returned 403).

### 2. Corporate finance and securities (14)
- [M] SEC final rules 27 | 25 | 16 (proposed 3 | 27). Proposed rules jumped in 2026, so a rule wave is coming. CFTC 16 | 13 | 14 (proposed 4 | 21).
- [M] CFR size: Title 17 (securities and commodities) 2,447,737 words.
- [M] Reg D 2025: 34,553 offerings, $2,391.5B sold. https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings
- [M] FinCEN final rules 6 | 10 | 7 (proposed 3 | 11). Corporate Transparency Act: interim final rule in March 2025 exempts domestic companies (dates reported as Mar 2, 21 and 26, 2025 across sources). https://www.reedsmith.com/en/perspectives/2025/03/corporate-transparency-act-fincen-rule-exempting-domestic-boi-reporting and https://natlawreview.com/article/fincens-new-interim-final-rule-1-exempts-domestic-companies-corporate-transparency . Final rule status not verified.
- [E] Demand: JD Supra "securities" 1,773 results and "private-equity" 6,212 (not comparable across topics). Buyer fit is mixed: issuer-side securities work sits with mid-size and large firms, small firms do private placements.
- [E] Overlap with funds and startups is high, so run as one flavour with them.

### 3. Investment management and funds (16)
- [M] 16,544 SEC-registered advisers at year-end 2025 (+674, +4.2%); 92.8% employ 100 or fewer people; 67.4% manage under $1B. https://www.thinkadvisor.com/amp/2026/06/03/number-of-rias-sets-new-record-report/
- [M] Reg D 2025: fund issuers filed 17,593 offerings (about 50.9% of 34,553) and raised $2,118.3B (about 88.6% of $2,391.5B). https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings
- [M] SEC proposed rules 27 in 2026 YTD against 3 in 2025.
- [E] Venture advisers are exempt reporting advisers filing a short Form ADV, with state notice filings that vary by state. Source is an older ABA piece (2016): https://www.americanbar.org/groups/business_law/resources/business-law-today/2016-october/registration-and-compliance-for-exempt-reporting-advisers/ . Marked dated, re-verify.
- [E] Buyer: small advisers and emerging managers use small firms. Estimated from the 92.8% small-staff figure, not from a count of law firm clients.

### 4. Consumer finance and fintech (17)
- [M] CFPB final rules 35 | 22 | 6 (proposed 21 | 2): federal output has collapsed. Fed Reserve 18 | 17 | 9; OCC 9 | 5 | 14; FDIC 11 | 8 | 10; NCUA 7 | 3 | 20 (proposed 10 | 35).
- [M] CFR size: Title 12 (banks) 5,668,879 words; Title 31 (money and finance) 1,335,826.
- [M] CSBS, Aug 2026: 35 states enacted the Money Transmission Modernization Act in full or part; MTMA states about 99% of reported activity; Massachusetts became the 49th state to regulate domestic money transmission. https://www.csbs.org/mtma-legislative-update-august-2026
- [M] CFPB rescinded 67 guidance documents in 2025 and rescinded its May 2022 interpretive rule on state enforcement (May 15, 2025). https://jdsupra.com/legalnews/rescission-of-cfpb-s-2022-interpretive-6262760 . A claim that 23 states invoked 1042 came from a low-quality blog and is not used.
- [E] Underservice: top results for money transmitter questions are licensing consultancies. Holding funds briefly can trigger licensing, keyed to customer location. https://www.taftlaw.com/news-events/law-bulletins/fastest-route-to-market-money-transmission-licensing-roadmaps-for-fintechs/ . Method: manual review of top results, qualitative.
- Risk: federal posture is moving fast, so every article needs a dated "as of" line.

### 5. Startups and venture (17)
- [M] Reg D 2025: 34,553 initial offerings, $2,391.5B sold; 2024 count 32,554 (secondary). https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings
- [M] Census Business Formation Statistics: Nov 2025 535,041 seasonally adjusted applications. https://www.census.gov/econ/bfs/pdf/historic/bfs_2025m11.pdf . Full-year 2025 of 5,671,836 comes from a secondary blog only, not checked against Census: https://founderreports.com/how-many-businesses-are-started-each-year/
- [M] SBA final rules 22 | 4 | 8; Title 13 553,696 words. Low federal velocity.
- [E] Blue sky: notice filings are due per investor state, NASAA EFD system fee $160, deadlines vary (Carta and law-firm blog sources, commercial). Good "Do we need to file in X" question class.
- [E] QSBS under the One Big Beautiful Bill Act: gross assets limit $50M to $75M, cap $10M to $15M, tiered 50, 75, 100 percent exclusion at 3, 4, 5 years. https://crowell.com/en/insights/client-alerts/the-one-big-beautiful-bill-act-expands-favorable-qsbs-treatment . Treasury and IRS guidance status not verified.
- [M] JD Supra "venture-capital" 2,721 results (non-comparable taxonomy).
- Buyer: founders use small firms and solos; T2 and T4 scored 5 on that basis [E, judgment from document types: SAFEs, term sheets, Form D].

### 6. Data privacy and cybersecurity (14)
- [M] 19 or 20 states have comprehensive privacy laws in effect in 2026 (20 if Florida is counted); Indiana, Kentucky and Rhode Island took effect Jan 1 2026; Oklahoma signed Mar 20 2026 (effective Jan 1 2027); about 23 to 24 enacted counting future dates. https://www.agg.com/news-insights/publications/agg-celebrates-data-privacy-day-2026-with-a-u-s-privacy-law-update/ , https://www.bytebacklaw.com/2026/06/u-s-state-privacy-law-landscape-expands-to-24-states-what-the-latest-legislative-wave-means-for-businesses/ , https://multistate.us/insider/2026/2/4/all-of-the-comprehensive-privacy-laws-that-take-effect-in-2026
- [M] FTC final rules 19 | 5 | 4 (proposed 6 | 13); HHS rules in 2025 mentioning HIPAA: 14.
- [M] JD Supra "data-privacy" 16,436 results, the largest supply count measured. Content supply is crowded.
- [M] Law Stack Exchange tags: privacy 997, gdpr 1073, data-protection 344 (lay, multi-jurisdiction; weak proxy).
- Verdict: velocity is top, but a new article has to beat thousands of existing ones, so T3 is 2.

### 7. Real estate and land use (13)
- [M] HUD final rules 33 | 14 | 12 (proposed 3 | 10). Title 24 1,786,639 words. Low federal change.
- [M] FinCEN residential real estate rule delayed from Dec 1 2025 to Mar 1 2026, covers non-financed transfers to entities and trusts, reporting by closing professionals including attorneys. https://www.buchalter.com/insights/fincen-extends-deadline-for-implementation-of-residential-real-estate-reporting-rule-to-march-1-2026/ . Status after March 2026 not verified.
- [M] Law Stack Exchange real-estate tag 490 (lay audience).
- [M] ABA RPTE section 16,000+ members on one page, 25,000 on another (sources disagree, both recorded; neither verified as current).
- [E] Most real questions are county and city level, which a state-level pipeline cannot verify at scale.

### 8. Immigration (business) (14)
- [M] DHS final rules 432 | 266 | 387 (proposed 69 | 85), but this includes Coast Guard, CBP and TSA, so it overstates immigration. A narrower proxy: DHS rules mentioning "Citizenship and Immigration Services" 13 in 2025 and 19 in 2026 YTD. EOIR 6 | 4 | 6.
- [M] Executive orders 239 in 2025 and 68 in 2026 YTD, high policy churn.
- [M] AffiniPay 2025: individual AI use highest in immigration at 47% (trusts and estates 25%, PI 37%, civil litigation 36%, criminal 28%, family 26%). https://www.lawnext.com/2025/03/affinipays-2025-legal-industry-report-portrays-a-profession-at-a-technological-crossroads.html
- [M] Title 8 822,363 words. Law Stack Exchange immigration 387. JD Supra "immigration" 469.
- [E] Buyer base is solo and small (Docketwise audience per a third-party review, marketing-adjacent). Work is mostly federal and form-driven, so state variation, Irys's edge, is small. Business immigration is a minority of immigration practice; the share was not measured.

### 9. Tax (13)
- [M] IRS final rules 55 | 27 | 24 (proposed 36 | 50). Title 26 12,071,154 words, second largest title measured.
- [M] OBBBA (July 2025) drove the new proposed-rule wave. No 2026 IRS guidance count was found.
- [M] Clio 2016 average hourly rate: Tax $262 (old, about 40,000 users). https://www.slaw.ca/2016/10/17/new-legal-trends-report-provides-data-insights-for-small-to-medium-sized-law-firms/
- [M] ABA Section of Taxation: more than 11,000 members (self-reported). https://www.americanbar.org/groups/taxation/about/sponsorship
- [E] Questions are computation-heavy and tax software and commentary already serve them. Law SE "tax" tag 14 is a poor proxy because of tag naming.

### 10. Insurance regulatory (13)
- [M] Law Stack Exchange insurance 259 (lay).
- [E] State-regulated, 50-state variation, which suits a jurisdiction-aware pipeline. NAIC Insurance Data Security Model Law adoption: map as of May 1 2026 could not be read; older counts 21 (May 2022) and 22 (Vermont). Marked unmeasured.
- [E] Buyer pool is narrow (carriers, MGAs, brokers, insurtechs), so T2 is 2. No federal rule counts were pulled because most insurance rulemaking is state.

### 11. Construction (13)
- [M] About 35 states have some preliminary notice requirement; deadlines differ (California 20 days, Wyoming 30 days; Florida and Minnesota can forfeit lien rights). Source is a lien software vendor: https://www.levelset.com/blog/lien-and-notice-deadlines-in-all-50-states/
- [M] Law Stack Exchange has no construction tag. Search supply is dominated by lien software vendor blogs (qualitative).
- [E] Contractors and subs are a strong small-firm client base. Federal change is low (Title 48 and OSHA aside: OSHA final rules 6 | 5 | 8, proposed 46 | 18).
- Verdict: great underservice, weak velocity.

### 12. IP (trademark and licensing) (11)
- [M] USPTO final rules 10 | 7 | 4; Copyright Office 8 | 3 | 1. Title 37 657,165 words.
- [M] USPTO FY2025: more than 824,000 new trademark classes (+7.4%), unexamined inventory 346,378, first-action pendency 5.6 months. https://www.uspto.gov/subscription-center/2025/trademark-quality-improves-inventory-falls-below-350000
- [M] Law Stack Exchange: copyright 3,254, trademark 661, IP 1,190, patents 355 (lay). JD Supra "trademarks" 7,017.
- Verdict: high question volume but already crowded and mostly low-change, so little for a verified-answer pipeline to add.

### 13. Government contracts (13)
- [M] Revolutionary FAR Overhaul: formal rulemaking began June 23, 2026 with proposed rules for 20 FAR parts (FAR Cases 2026-001, -002, -005, -007, comments due July 23, 2026); more proposed rules Sept 18, 2026; final rules reportedly stalled at OMB in April 2026. https://www.wiley.law/FAR-Overhaul-Rulemaking , https://federalnewsnetwork.com/acquisition-policy/2026/06/first-17-parts-of-the-far-move-into-formal-rulemaking-process/
- [M] GSA final rules 68 | 24 | 11; Defense Acquisition Regulations System 35 | 9 | 1. The FAR slug itself returns 0 because FAR cases ride other agency slugs. Title 48 2,661,251 words.
- [E] Buyers are small business contractors and specialist boutiques. Heavy federal, little state variation, so Irys's jurisdiction edge is small.
- Risk: the overhaul is in flux, so claims go stale quickly.

### 14. Energy and environmental (13)
- [M] EPA final rules 370 | 281 | 252 (proposed 242 | 212); DOE 70 | 89 | 40; FERC 14 | 14 | 11; NRC 48 | 32 | 39; Interior 106 | 114 | 76.
- [M] Title 40 is the largest title measured at 16,955,933 words; Title 10 (energy) 2,691,474.
- [E] Buyer fit skews to large firms, utilities, developers and industrial enterprises, which is why T2 is 2. Smaller environmental compliance questions (permits, state programs) exist but were not sized.

### 15. Employment and labor (baseline) (14)
- [M] Labor Dept final rules 38 | 25 | 33 (proposed 91 | 36); OSHA 6 | 5 | 8; Wage and Hour 5 | 3 | 3; EEOC 8 | 2 | 2; NLRB 4 | 0 | 1. Federal output is thin.
- [M] State churn is high: more than 50 new workplace laws effective since Jan 1 2026 across over half the states; paid sick leave in DC plus 19 states; Connecticut and California coverage widened to employers with 11 or more employees on Jan 1 2026; new paid family and medical leave programs in Minnesota, Delaware and Maryland. https://www.bradley.com/insights/publications/2026/01/happy-new-laws-some-employment-law-changes-taking-effect-in-2026
- [M] Title 29 3,894,968 words. Law Stack Exchange employment 982, labor-law 204.
- [E] T3 scored 2 because it is the pipeline's current heavy topic, so the content supply is already high and the pipeline's own backlog covers it. JD Supra "employment" page returned 404, so no supply count.
- Baseline: strong buyer fit, but a bad flavour for adding new differentiation.

### 16. Bankruptcy and restructuring (10)
- [M] uscourts.gov: Chapter 11 filings 9,201 in 2025 vs 8,884 in 2024; business filings 24,737 vs 23,107 (+7.1%); Chapter 7 356,724; Chapter 13 207,889. https://www.uscourts.gov/data-news/reports/statistical-reports/judicial-business-united-states-courts/judicial-business-2025/us-bankruptcy-courts-judicial-business-2025
- [M] Epiq: commercial Chapter 11 7,940 (+1%), Subchapter V 2,446 (+11%). https://www.epiqglobal.com/en-US/Resource-Center/News/Total-Bankruptcy-Filings-Increase-11-in-Calendar-Year-2025
- [M] Law Stack Exchange bankruptcy 115. Clio 2016: Bankruptcy had the highest average hourly rate at $275 (old).
- [E] Bankruptcy is statute plus local court rules (Title 11 USC, not CFR), so regulatory change is low. Filings are volume work with specialised software. Much of the volume is consumer filing, which is outside the B2B scope.

### 17. Commercial contracts and M&A (14)
- [M] Law Stack Exchange contract 2,356 (lay), the third largest tag measured.
- [M] Clio 2016: Corporate $272 average hourly rate (old).
- [E] Document work is the core Irys demo (clauses, redlines, diligence), so T4 is 5. Regulatory density is low, so an article here needs a regulated hook (for example non-competes, which tie back to employment, or CTA and antitrust filings) to be verifiable against primary sources.

### 18. Nonprofit and tax-exempt (15)
- [M] About 40 jurisdictions require charitable solicitation registration: Wiss (Apr 30 2026) https://wiss.com/charitable-solicitation-registration-state-guide/ ; IRS says approximately 40. Other counts disagree: Cogency 36 plus DC, Cause-Comply 41 plus DC, Labyrinth 18 requiring with others disclosure only. Recorded as a range, definitions differ.
- [M] Law Stack Exchange non-profit 98. JD Supra "nonprofits" 1,752.
- [M] IRS final rules 27 in 2025 and 24 in 2026 YTD (all of IRS, not only exempt orgs).
- [E] Small organisations use small firms and solos, and state registration and annual filings are classic "do we need to register in X" questions. Supply is mostly compliance vendor blogs.

---

## 3. Top three

### 1. Healthcare regulatory (17)
Rationale: The densest and fastest-moving rulebook with the strongest enforcement signal (record FCA year, health care over $5.7B), and a real small-practice buyer (42.2% of physicians still in private practice). State layers (CON in 35 states plus DC, corporate practice of medicine) make jurisdiction-blind answers wrong, which is where Irys adds the most.

Five example questions:
1. Do we need a business associate agreement with our billing vendor?
2. Do we need a certificate of need to open an ambulatory surgery center in this state?
3. What happens if a physician practice sells to a private equity backed management company in a corporate practice of medicine state?
4. Do we have to report a self-identified Medicare overpayment, and by when?
5. Does our telehealth group need a separate license in each patient's state?

Document types: business associate agreements, management services agreements, physician employment and non-compete agreements, HIPAA policies and breach notice letters, overpayment refund letters, CON applications.

### 2. Consumer finance and fintech (17)
Rationale: Federal rulemaking has fallen (CFPB final rules 35 to 6) while states fill the gap, and 35 states have enacted the Money Transmission Modernization Act in full or part. That makes jurisdiction-aware answers the whole value, and current top results are licensing consultancies and vendor blogs.

Five example questions:
1. Do we need a money transmitter license if we hold customer funds for two days?
2. Which states require a license for a lender that buys receivables from our platform?
3. What happens if a state attorney general enforces a rule the CFPB rescinded?
4. Do we need to register as a money services business with FinCEN, and in which states do we also need a license?
5. Does our buy now pay later product count as credit under state law?

Document types: state license applications and surety bond forms, money services business registration, compliance management policies, bank partnership and sponsor agreements, consumer disclosure and terms of service, state regulator response letters.

### 3. Startups and venture (17)
Rationale: Best buyer and demo fit in the set. Founders and emerging managers hire solos and small firms, and the work is research plus drafting (Form D, blue sky notices, SAFEs). Reg D volume is large (34,553 offerings in 2025) and the 2025 QSBS changes give dated, checkable answers.
Note: funds and startups share data (fund issuers are about 50.9% of Reg D offerings). A combined "private capital" flavour is a reasonable alternative, with funds as the first alternate at 16.

Five example questions:
1. Do we need to file a blue sky notice in every state where an investor lives?
2. What happens to our QSBS exclusion if we raise at a valuation above $75M of gross assets?
3. Do we need a Form D if we only sell to accredited investors under 506(b)?
4. Does a SAFE count as a security we have to disclose to new investors?
5. Do we need to register as an investment adviser if we manage a single angel syndicate?

Document types: SAFEs and convertible notes, term sheets and stock purchase agreements, Form D and state notice filings, 83(b) election and founder stock documents, QSBS opinion memos, side letters.

---

## 4. What could not be measured

- Reddit volumes (r/Lawyertalk, r/inhouse, r/LawFirm): endpoints returned an HTML shell, and an attempt to work around it was refused by the permission system. Not retried. Reddit is also blocked for web search. Fishbowl, Lawyerist and ABA group volumes were not reachable either.
- Google "People also ask" density per topic: not measured.
- Practice-area share of solos and small firms: Clio and ABA pages returned 403. The best web search found was an ABA 2019 technology survey statement that estates, wills and trusts and real estate are the largest primary areas for solos and small firms (no percentages). A "Legal Stack 2026" report with practice shares (estate planning 14%, immigration 10%) was seen but its methodology is unverified, so it is not used.
- Buyer size context that was measured: Clio 2025 solo and small firm report (1,437 customers, surveyed April 2024): 72% solo and 67% small firm legal professionals use AI in some capacity, 8% solo and 4% small widely or universally; Smokeball 2025: 53% of small firms and solos integrating gen AI vs 27% in 2023; ABA 2025 Profile 1.37M lawyers; ALPS says solos are 49% of private practice lawyers. URLs: https://www.clio.com/en-au/about/press/legal-trends-solo-small-law-firms-2025/ , https://www.lawnext.com/2025/03/ai-adoption-nearly-doubles-among-small-law-firms-according-to-smokeballs-2025-state-of-law-report.html , https://www.americanbar.org/news/abanews/aba-news-archives/2025/12/aba-2025-profile-of-the-legal-profession-report/ , https://www.alpsinsurance.com/2025-solo-well-being-report
- In-house buyer size: ACC 2024 benchmark covers 130 legal departments under $100M revenue; Lexpert 2025 says median 2 lawyers (3 staff) at companies under $1B (secondary): https://www.lexpert.ca/news/in-house-lawyer/legal-department-structure-models-headcount-benchmarks/394335 . In-house job postings by sector and size were not measured.
- Number of boutique firms per area; BLS lawyers-by-industry table (pages returned the index, not the table).
- ABA section membership: Business Law section not found; Public Contract Law not found; Health Law section only an old 10,000+ figure (2015 era); Tax 11,000+ found; RPTE 16,000+ vs 25,000 (conflict, unresolved).
- NAIC Insurance Data Security Model Law adoption count (map unreadable). Census full-year 2025 business applications (PDF unreadable; only a secondary figure).
- JD Supra topic counts are not comparable across topics (for example "tax" returned 2, "venture-capital" 2,721), and several slugs 404. Used only inside one topic, never to rank across.
- Law Stack Exchange is a lay, multi-jurisdiction audience, so tag counts understate practitioner demand. Tags missing entirely: securities-law, healthcare, construction, startups, fintech.
- Status checks not completed: CTA final rule, FinCEN residential real estate rule after March 2026, IRS guidance on OBBBA, HIPAA Security Rule proposal, CPOM state count.
- Verbatim source quotes per figure were not saved in this file (see method notes).
- The Federal Register is a deregulation-year distortion: 2025 had the fewest rules ever recorded (2,441 rules; 60,917 pages per CEI, 61,584 per Ballotpedia https://news.ballotpedia.org/2026/01/07/an-overview-of-the-rules-agency-documents-and-notices-published-in-the-federal-register-in-the-last-quarter-of-2025/ ). Sources disagree on the 2024 page count (106,109 vs 107,261); both recorded.

## 5. Excluded consumer-facing areas

- Family law: individual clients, retail pricing, court procedure over regulation, and not a B2B buyer.
- Personal injury: contingency, court and negotiation driven, low regulatory content.
- Criminal defence: courtroom work, individual clients, little document research.
- Landlord-tenant: mostly local court procedure and individual or small landlord clients, thin B2B budget.
- Estate planning: consumer clients, form-driven, low regulatory change, already served by templates and software.

## 6. Source list (distinct sources used: more than 30)

federalregister.gov API; ecfr.gov API; cei.org; news.ballotpedia.org; sec.gov Reg D statistics; census.gov BFS; founderreports.com; thinkadvisor.com; americanbar.org (Business Law Today 2016, 2025 Profile, Tax section); justice.gov FCA release; beckersasc.com; ama-assn.org; csbs.org; jdsupra.com (CFPB rescission, topic pages); taftlaw.com; reedsmith.com; natlawreview.com; agg.com; bytebacklaw.com; multistate.us; bradley.com; buchalter.com; wiley.law; federalnewsnetwork.com; uscourts.gov; epiqglobal.com; uspto.gov; lawnext.com (AffiniPay, Smokeball); clio.com press; alpsinsurance.com; slaw.ca; lexpert.ca; levelset.com; wiss.com; crowell.com; law.stackexchange.com API.

Tool calls ran to roughly twice the planned estimate (planned about 25, used about 50), so research stopped here.

---

## 7. Forum volume, measured after the fact (added 2026-11-05, 23:30)

Source: the Reddit pull already on this machine, /Users/krushabhmistry/Desktop/reddit-complaints-90d/bundle/reddit-complaints-90d/00_raw (posts.jsonl 9,796 posts, comments.jsonl 226,392 comments; r/Lawyertalk, r/biglaw, r/paralegal, r/LawFirm, r/legaltech; 31 July to 29 October 2026; pulled from the Arctic Shift mirror on 29 October). Scoring script: scratchpad forum/tight.py (keyword match on title plus first 2,000 characters of body, then posts with career words removed, then titles read by hand).

| Flavour | Posts matched | After removing career posts | Of those, actual practice-area questions (read by hand) |
|---|---|---|---|
| Healthcare regulatory | 102 | 55 | about 3 (a HIPAA form, medical-records retrieval; the rest is personal injury workflow) |
| Consumer finance and fintech | 33 | 17 | 2 (both "interest/usury") |
| Investment funds | 30 | 12 | 0 (all career: "is funds the future", "funds work at top firms") |
| Startups and venture | 127 | 58 | 0 practice questions (matches are legal-tech startups and "solo law firm startup") |

Reading: these five subreddits are career and practice-management forums. Substantive practice-area questions in any of the four flavours are close to zero over 90 days, so Reddit practitioner volume cannot rank the flavours and should not be used to. The pipeline's demand scoring (app/pipeline/demand.py) already treats these subreddits that way (a post must pass a legal-question test) and leans on advice and adjacent subreddits instead (r/legaladvice, r/startups, r/fintech, r/healthcare and others), which are not in this pull. Comparison areas in the same pull: employment 327 posts matched, real estate 278, immigration 187, privacy 104, IP 80, with the same career noise. Forum demand for the flavours therefore stays unmeasured; the T3 column rests on search and regulator evidence only.
