# Flavour rows A to D and the distinctness test

> Research record. The pipeline's final wording is in `flavours/table.md` (three flavours: rows B and C below were merged into Financial services and row D became Startups, per Krushabh's decision on 2026-11-05).

Date of research: 2026-11-05. US only. Written for the pipeline configuration, so field wording is meant to be copied as is.

Tags: [M] measured, read from the URL given. [E] estimated, method stated. [S] the source was only seen as a search-result summary, not opened (treat as unverified). Source marks in lists: (R) page opened and read this run. (U) URL answered HTTP 200 to a script check, page not read in full. Cornell LII is used for statute and CFR text because ecfr.gov redirects to a block page for scripts.

Method gaps up front (details in the final section):
- Reddit could not be fetched (the fetch tool refused www.reddit.com). I did not try to work around it. No Reddit counts or posts are used. Subreddit names below are from general knowledge and unverified.
- Law Stack Exchange was reached through its public API. It is a lay, multi-jurisdiction audience, so it understates practitioner demand.
- Several secondary law-firm pages were seen only as search summaries. They are marked [S] and must not be quoted in articles without opening them.

---

## Row A. Healthcare regulatory

1. `name`: Healthcare regulatory
2. `reader`: a United States legal team serving the healthcare sector
3. `client_types`: a physician group; a telehealth company; a dental or specialty practice; an ambulatory surgery center; a home health or hospice agency; a medical billing company; a health technology vendor that handles patient records; a private equity backed physician management company; a skilled nursing operator.
4. `area_line`: A question is in this flavour when the client is a health care provider, health plan, health care clearinghouse or one of their vendors, and the answer is decided by HIPAA, Medicare or Medicaid rules, the federal fraud and abuse laws, or a state health care licensing, corporate practice of medicine or certificate of need law.
5. `governing_law` (names, then URL):
   - HIPAA Privacy Rule, 45 CFR Part 164 Subpart E https://www.law.cornell.edu/cfr/text/45/part-164/subpart-E (U)
   - HIPAA Security Rule, 45 CFR Part 164 Subpart C https://www.law.cornell.edu/cfr/text/45/part-164/subpart-C (U)
   - HIPAA Breach Notification Rule, 45 CFR Part 164 Subpart D https://www.law.cornell.edu/cfr/text/45/part-164/subpart-D (U)
   - HIPAA definitions of covered entity and business associate, 45 CFR 160.103 https://www.law.cornell.edu/cfr/text/45/160.103 (R)
   - Anti-Kickback Statute, 42 USC 1320a-7b(b) https://oig.hhs.gov/compliance/physician-education/fraud-abuse-laws/ (R)
   - Physician Self-Referral Law (Stark), 42 USC 1395nn https://www.law.cornell.edu/uscode/text/42/1395nn (U)
   - False Claims Act, 31 USC 3729 to 3733 https://www.law.cornell.edu/uscode/text/31/3729 (U)
   - Medicare and Medicaid overpayment rule, 42 USC 1320a-7k(d) and 42 CFR 401.305 https://www.law.cornell.edu/cfr/text/42/401.305 (R)
   - Exclusion Statute, 42 USC 1320a-7 (OIG page above) (R)
   - Civil Monetary Penalties Law, 42 USC 1320a-7a (OIG page above) (R)
   - Confidentiality of substance use disorder records, 42 CFR Part 2 https://www.law.cornell.edu/cfr/text/42/part-2 (U)
   - Controlled substance prescribing by telemedicine, 21 USC 829 https://www.law.cornell.edu/uscode/text/21/829 (U)
   - EMTALA, 42 USC 1395dd https://www.law.cornell.edu/uscode/text/42/1395dd (U)
   - State corporate practice of medicine doctrine (state statutes and case law, no federal source)
   - State certificate of need statutes (state health planning agencies)
   - State medical board and telehealth licensure rules
   - Regulators and enforcers: HHS Office for Civil Rights, CMS, HHS Office of Inspector General, DOJ, FDA, state medical boards, state health departments, state attorneys general.
6. `in_scope_examples` (each a researchable question):
   1. Do we need a business associate agreement with our billing vendor and with the cloud service that stores our patient records? (federal)
   2. When must a physician group report and return a Medicare overpayment it finds in an internal audit, and how far back does the duty reach? (federal; 42 CFR 401.305 sets 60 days after identification and a 6 year lookback [M, https://www.law.cornell.edu/cfr/text/42/401.305])
   3. Does paying a referring physician a medical director fee fit an Anti-Kickback safe harbor? (federal)
   4. Can a private equity backed management company own the non-clinical assets of a physician practice in Oregon, given its 2025 law on private equity backed management companies? (Oregon; the law is reported as SB 951, effective Jan 1 2026 [S, https://production.jdsupra.com/legalnews/oregon-sb-951-new-restrictions-on-the-1503391])
   5. Does a telehealth company need a license in each patient's state before treating a patient by video? (state: the patient's state; research agent names the state)
   6. Do we need a certificate of need to add an ambulatory surgery center in this state? (state: first confirm the state runs a certificate of need program)
   7. Is an in-office imaging referral inside the Stark in-office ancillary services exception? (federal)
   8. Does our addiction treatment program have to follow 42 CFR Part 2 as well as HIPAA? (federal)
   9. What notices are required after a lost laptop holding unencrypted patient records, under the HIPAA Breach Notification Rule and the state breach law? (federal plus state: name the state)
   10. Can a clinic's patient intake vendor use patient data to train its own software under the business associate agreement? (federal)
7. `looks_similar_but_out`:
   1. Can we enforce a physician's non-compete in this state? Goes to default. State employment law decides unless the question turns on corporate practice of medicine.
   2. Does our wellness app's privacy policy comply with state consumer privacy laws? Goes to default. The client is not a covered entity or business associate, so HIPAA does not decide it.
   3. Our digital health company is raising a SAFE round. Goes to D. The issuer's equity law decides, not health law.
   4. Can our patient payment app offer financing on medical bills? Goes to B. Lending law (TILA, ECOA, state lender licensing) decides.
   5. A private equity firm is forming a healthcare fund and asks about Form ADV. Goes to C. The adviser's registration law decides.
   6. Who bears indemnity for a hospital's supply contract? Goes to default. Commercial contract law decides unless an Anti-Kickback safe harbor is in play.
8. `exclusion_line`: Do not choose a question when the client is a health care provider, health plan, health care clearinghouse or their business associate and the answer turns on HIPAA, Medicare or Medicaid payment rules, the Anti-Kickback Statute, Stark, False Claims Act exposure, or a state corporate practice of medicine, health care licensing or certificate of need law.
9. `demand_words` (stems): hipaa, business associate, baa, phi, breach notif, medicare, medicaid, overpayment, stark, kickback, false claims, qui tam, oig, exclusion list, telehealth, cpom, corporate practice, mso, certificate of need, credentialing, npi, patient record, controlled substance, practice sale, medical director. Forums, [E] names from general knowledge, unverified: r/healthIT, r/medicine, r/Lawyertalk, r/lawfirm, r/inhouse, Law Stack Exchange (law.stackexchange.com), AHLA member forums (members only, unreachable). Collisions: "license" and "breach" collide with B and default; "mso" and "practice sale" collide with C and default (private equity deals); "baa" has no collision.
10. `document_types`: business associate agreement; management services agreement; physician employment agreement; medical director agreement; HIPAA privacy and security policies; breach notification letter; overpayment refund letter; certificate of need application; telehealth consent form; patient records request response.
11. `buyer_note`: Buyer is the practice, facility or vendor, and its outside lawyer. [M] 42.2% of physicians were in private practice in 2024, down from 60.1% in 2012, so a large independent base still pays for outside counsel (https://www.ama-assn.org/about-ama/research/physician-practice-benchmark-survey, R). The AMA page gave no size or ownership split, so how many of those practices have in-house lawyers was not measured. [S] AHLA reports about 12,000 members, undated (https://causes.benevity.org/causes/840-237333380). Small practices and surgery centers almost never have in-house lawyers [E, method: inference from the private practice share, not measured]; hospitals and health systems do, but they buy enterprise tools. Law firms: big firms dominate AHLA rankings (one firm reports 200 AHLA member attorneys [S, https://www.alston.com/en/insights/news/2004/06/alston--bird-recognized-by-american-health-lawyers, a 2004 item]); small buyers use health law boutiques and solos [E]. Good Irys customer: yes for the boutique and mid-size firm, medium for the practice. Corporate practice of medicine restrictions exist in "over 30 states" per one firm [S, https://www.foley.com/insights/publications/2026/09/proposed-federal-cpom-legislation-what-the-stop-corporate-takeovers-of-physicians-act-would-mean-for-private-equity-and-mso-based-transactions/], which is the state-variation edge.
12. `sources` (read): https://www.law.cornell.edu/cfr/text/42/401.305 ; https://www.law.cornell.edu/cfr/text/45/160.103 ; https://oig.hhs.gov/compliance/physician-education/fraud-abuse-laws/ ; https://www.ama-assn.org/about-ama/research/physician-practice-benchmark-survey ; Law SE API https://api.stackexchange.com/2.3/search/advanced?q=HIPAA&site=law (total 102 hits [M], full text search, noisy). Failed: hhs.gov HIPAA guidance page returned 403.

Seam with default: HIPAA is the bright line. If the client is a covered entity or business associate and the question is about the patient data or the payment rules, it is A. If the question is about an employee, a supplier contract, a lawsuit or a consumer privacy law, it is default.

---

## Row B. Consumer finance and fintech

1. `name`: Consumer finance and fintech
2. `reader`: a United States legal team serving consumer finance and fintech companies
3. `client_types`: a payments app; a digital wallet; an online lender; a buy now pay later provider; an earned wage access provider; a money transmitter or remittance company; a lending platform that works with a partner bank; a crypto or stablecoin platform that holds customer funds; a debt collector or servicer; a payroll or bill pay company that moves customer money.
4. `area_line`: A question is in this flavour when the client lends to, moves money for, or holds money for customers, and the answer is decided by a state licensing statute, a CFPB rule, the Bank Secrecy Act or a state attorney general.
5. `governing_law`:
   - Consumer Financial Protection Act, unfair, deceptive or abusive acts (UDAAP), 12 USC 5531 https://www.law.cornell.edu/uscode/text/12/5531 (U)
   - Truth in Lending Act, 15 USC 1601, and Regulation Z, 12 CFR Part 1026 https://www.law.cornell.edu/cfr/text/12/part-1026 (U)
   - Equal Credit Opportunity Act, 15 USC 1691, and Regulation B, 12 CFR Part 1002 https://www.law.cornell.edu/cfr/text/12/part-1002 (U)
   - Fair Credit Reporting Act, 15 USC 1681 https://www.law.cornell.edu/uscode/text/15/1681 (U)
   - Electronic Fund Transfer Act, 15 USC 1693, and Regulation E, 12 CFR Part 1005 https://www.law.cornell.edu/cfr/text/12/part-1005 (U)
   - Fair Debt Collection Practices Act, 15 USC 1692 https://www.law.cornell.edu/uscode/text/15/1692 (U)
   - Gramm-Leach-Bliley Act privacy, 15 USC 6801 https://www.law.cornell.edu/uscode/text/15/6801 (U)
   - Military Lending Act, 10 USC 987 https://www.law.cornell.edu/uscode/text/10/987 (U)
   - FinCEN money services business definition, 31 CFR 1010.100(ff) https://www.law.cornell.edu/cfr/text/31/1010.100 (R) and registration, 31 CFR 1022.380 https://www.law.cornell.edu/cfr/text/31/1022.380 (U)
   - Bank Secrecy Act anti-money laundering program rules for money services businesses, 31 CFR Part 1022 (same URL family)
   - Personal financial data rights, 12 CFR Part 1033 https://www.law.cornell.edu/cfr/text/12/part-1033 (U). Status of the rule was not verified.
   - Federal Deposit Insurance Act section 27 (state bank interest rate authority behind bank partnerships), 12 USC 1831d https://www.law.cornell.edu/uscode/text/12/1831d (U)
   - State money transmitter statutes and the Money Transmission Modernization Act (CSBS) https://www.csbs.org/mtma-legislative-update-august-2026 (R)
   - State consumer lender licensing, usury and commercial financing disclosure laws (state statutes)
   - State earned wage access and buy now pay later statutes (state statutes)
   - New York BitLicense and virtual currency rules https://www.dfs.ny.gov/apps_and_licensing/virtual_currency_businesses (U)
   - GENIUS Act (payment stablecoins, enacted 2025). Implementation: final rules missed a July 18, 2026 statutory deadline [S, https://cointelegraph.com/news/federal-agencies-miss-genius-act-deadline]. Public law number not verified.
   - Regulators and enforcers: CFPB, state banking departments and licensing regulators, FinCEN, state attorneys general, FTC (non-banks), FDIC, OCC and Federal Reserve (bank partners).
6. `in_scope_examples`:
   1. Do we need a money transmitter license if we hold customer funds for two days? (federal and state: name the state)
   2. How soon after launch must a new money transmitter register with FinCEN? (federal; FinCEN says within the 180 day period after the business is established, Form 107, renewed every 24 months [M, https://www.fincen.gov/money-services-business-definition])
   3. Which states require a lending license for a platform that originates loans through a partner bank and keeps the receivables? (state: name the state)
   4. How can a state attorney general enforce consumer finance law now that the CFPB has rescinded its 2022 interpretive rule on state enforcement? (federal and state; the rescission is reported as May 15, 2025 [S, https://jdsupra.com/legalnews/rescission-of-cfpb-s-2022-interpretive-6262760])
   5. Does our buy now pay later product count as credit under Regulation Z and under state law? (federal and state)
   6. Does an earned wage access product count as a loan under the law of a state that has an earned wage access statute? (state: the agent first confirms the state has one; sources disagree on how many do [S, https://production.jdsupra.com/legalnews/indiana-and-maryland-become-latest-5235199])
   7. What adverse action notices do ECOA and the FCRA require when an automated model declines a credit application? (federal)
   8. Is a wallet that lets users hold and send stablecoins a money transmitter under FinCEN rules and state law? (federal and state)
   9. What does Regulation E require when a customer disputes an unauthorized transfer? (federal)
   10. Does a state commercial financing disclosure law cover a revenue based financing or merchant cash advance provider? (state: name the state; confirm the state has such a law first)
7. `looks_similar_but_out`:
   1. Our payments startup is signing a Series A term sheet. Goes to D. Equity financing law decides.
   2. A venture fund wants to invest in fintech companies and asks about Form ADV. Goes to C. Adviser law decides.
   3. Can a registered adviser hold client crypto under the custody rule? Goes to C. The Advisers Act decides, not state money transmission law.
   4. Our marketplace uses a payment processor and needs terms of service and a privacy policy. Goes to default. The client does not hold or move customer money itself.
   5. A consumer asks how to fight a debt collector. Goes to default (out of scope as a pipeline client, the client is an individual).
   6. Does our fintech's stock option plan need a 409A valuation? Goes to D. Tax and equity law decides.
8. `exclusion_line`: Do not choose a question when the client lends to, moves money for, or holds money for consumers and the answer turns on a state lending or money transmitter license, TILA, ECOA, FCRA, EFTA, UDAAP, FinCEN money services business rules or a state attorney general's consumer finance enforcement.
9. `demand_words`: money transmitter, msb, mtl, nmls, license, lender, usury, apr, true lender, bank partner, sponsor bank, bnpl, earned wage, ewa, cfpb, udaap, reg e, reg z, tila, ecoa, fcra, chargeback, ach, stablecoin, kyc, aml, bsa, fincen, wallet. Forums [E, unverified names]: r/fintech, r/Compliance, r/paymentprocessing, r/Lawyertalk, r/inhouse, Law Stack Exchange. Collisions: "license" with A; "kyc", "aml", "stablecoin" with C and D; "ach" and "wallet" with default; "apr" with default consumer contracts.
10. `document_types`: state license application; surety bond form; FinCEN Form 107 registration; compliance management policy; AML and know your customer program; bank partnership or sponsor agreement; consumer disclosure and terms of service; Regulation E dispute procedure; adverse action notice; state regulator response letter.
11. `buyer_note`: Buyer is the company or its outside counsel, never the end consumer. Direct answer to "if it's consumer, do they have in-house legal teams, are they good customers": it is two tiers. Large fintechs do hire in-house lawyers: in 2020 Stripe said it had hired roughly 20 lawyers that year and Robinhood at least six more [M, https://news.bloomberglaw.com/esg/riding-record-valuations-fintech-companies-keep-hiring-lawyers, dated Aug 25 2020, old]. Those are enterprise buyers with big firms. Irys's $299 buyer is the small tier: [M] FinCEN counts approximately 24,856 unique active MSB principals and 307,212 agents (https://public-inspection.federalregister.gov/2026-08363.pdf); [M] NMLS 2024: 599 companies licensed as money transmitters held 8,858 approved licenses (https://mortgage.nationwidelicensingsystem.org/knowledge/Products/nmls/aboutNMLS/BusinessReports/2024%20MSB%20Annual%20Report.pdf), about 14.8 licenses per company [E, computed 8,858 divided by 599], which means many state filings per client, which suits a research tool. [S] ACC and MLA 2025: median 2 lawyers (3 staff) at companies under $1 billion revenue, all industries (https://www.lexpert.ca/news/in-house-lawyer/legal-department-structure-models-headcount-benchmarks/394335). I found no measured job posting counts by fintech size (not reachable). [E, method: reasoning from the above] Most MSB principals and lenders outside the top tier have 0 to 2 lawyers, so the best customers are the consumer finance regulatory boutiques and the first in-house lawyer at a Series A to C fintech. Verdict: good customer, with the law firm as the main buyer.
12. `sources` (read): https://www.fincen.gov/money-services-business-definition ; https://www.law.cornell.edu/cfr/text/31/1010.100 ; https://www.consumerfinance.gov/compliance/compliance-resources/ ; https://public-inspection.federalregister.gov/2026-08363.pdf ; https://www.csbs.org/mtma-legislative-update-august-2026 ; NMLS 2024 MSB report URL above ; Bloomberg Law URL above. Failed: nasaa.org 403, congress.gov GENIUS page 403. CFPB compliance page lists Regulation Z, B, E by statute names only, not by designation.

Seam with default: the client has to touch customer money or credit. A marketplace, SaaS or retailer that merely uses Stripe is default.

---

## Row C. Investment funds and asset management

1. `name`: Investment funds and asset management
2. `reader`: a United States legal team serving investment fund managers and investment advisers
3. `client_types`: a venture capital firm raising its own fund; a private equity or real estate fund sponsor; a hedge fund manager; a small registered investment adviser; an exempt reporting adviser; a lead who runs a deal-by-deal investing vehicle (SPV or syndicate) for outside investors; an emerging manager launching a first fund; a family office that starts to take outside money; a fund of funds sponsor.
4. `area_line`: A question is in this flavour when the client manages other people's money in a pooled vehicle or for advisory clients, and the answer is decided by the Investment Advisers Act, the Investment Company Act fund exclusions, the rules on how the fund itself is sold, or a state adviser regime.
5. `governing_law`:
   - Investment Advisers Act of 1940, section 203 (registration and the exemptions in 203(l) and 203(m)), 15 USC 80b-3 https://www.law.cornell.edu/uscode/text/15/80b-3 (R)
   - Rule 203(l)-1, venture capital fund adviser definition https://www.law.cornell.edu/cfr/text/17/275.203(l)-1 (U)
   - Rule 203(m)-1, private fund adviser exemption https://www.law.cornell.edu/cfr/text/17/275.203(m)-1 (U)
   - Form ADV (registration and exempt reporting adviser filing on the SEC's IARD system; form PDF returned 403, not read)
   - Custody Rule, 17 CFR 275.206(4)-2 https://www.law.cornell.edu/cfr/text/17/275.206(4)-2 (U)
   - Marketing Rule, 17 CFR 275.206(4)-1 https://www.law.cornell.edu/cfr/text/17/275.206(4)-1 (U)
   - Performance fee rule, 17 CFR 275.205-3 https://www.law.cornell.edu/cfr/text/17/275.205-3 (U)
   - Investment Company Act of 1940, section 3(c)(1) and 3(c)(7) fund exclusions, 15 USC 80a-3 https://www.law.cornell.edu/uscode/text/15/80a-3 (R)
   - Securities Act Rule 506 of Regulation D, how the fund sells its interests https://www.law.cornell.edu/cfr/text/17/230.506 (U)
   - Rule 503, Form D filing https://www.law.cornell.edu/cfr/text/17/230.503 (R)
   - Securities Act section 18, state notice filings https://www.law.cornell.edu/uscode/text/15/77r (R)
   - Securities Exchange Act section 15(a), unregistered broker-dealer activity, 15 USC 78o https://www.law.cornell.edu/uscode/text/15/78o (R)
   - ERISA plan assets regulation, 29 CFR 2510.3-101 https://www.law.cornell.edu/cfr/text/29/2510.3-101 (U)
   - CFTC Rule 4.13, commodity pool operator exemptions https://www.law.cornell.edu/cfr/text/17/4.13 (U)
   - State investment adviser registration and notice filing statutes (NASAA member regulators; NASAA pages returned 403)
   - Regulators: SEC (Division of Examinations and Division of Investment Management), state securities regulators, CFTC, Department of Labor for ERISA.
6. `in_scope_examples`:
   1. Can a new venture fund adviser rely on the venture capital adviser exemption, and what must the fund hold and not do for the adviser to qualify? (federal; Rule 203(l)-1 and Advisers Act 203(l))
   2. If the adviser is exempt from registration, what does it still have to file, and does the state where it has an office require its own notice filing? (federal plus state: name the state)
   3. Do we qualify as a private fund adviser under the 203(m) exemption, and how is the assets under management cap calculated for a fund with non-US investors? (federal)
   4. Should our fund rely on 3(c)(1) or 3(c)(7), and what does each do to who we may admit as a limited partner? (federal)
   5. How does the custody rule apply to a private fund that holds only private company shares, and what audit route lets us avoid the surprise exam? (federal)
   6. May an exempt reporting adviser put target returns in a pitch deck, and how does the Marketing Rule treat hypothetical performance? (federal)
   7. Can a deal-by-deal syndicate lead charge carry without being an adviser, and when does that make the lead an exempt reporting adviser? (federal)
   8. When does a fund's benefit plan investor share make it subject to ERISA plan asset rules? (federal)
   9. Does paying a placement agent or finder a percentage of capital raised by the fund create unregistered broker-dealer exposure for the fund? (federal plus state: name the state)
   10. Which states require a Form D notice filing and fee for our fund's Rule 506(b) offering, and by when after first sale? (federal plus state; Rule 503 sets the federal Form D at 15 calendar days after first sale [M, https://www.law.cornell.edu/cfr/text/17/230.503])
7. `looks_similar_but_out`:
   1. A startup is selling SAFEs to angels under Rule 506(b) and asks about Form D. Goes to D. The issuer is an operating company, and the Reg D mechanics are shared.
   2. A founder asks how a 409A valuation and 83(b) election affect an option grant. Goes to D. Tax and equity law decides.
   3. Does the fintech portfolio company we backed need a money transmitter license? Goes to B. Licensing law decides, and the fund's own law is not involved.
   4. Our registered adviser wants to hold client crypto. The custody rule decides, so it stays in C. A question about whether a crypto platform needs a state license goes to B.
   5. Individual stock picking for a retail client at a broker-dealer. Goes to default. The client is not a pooled-fund or adviser question the pipeline serves, and FINRA rules, not the Advisers Act, decide.
   6. A hospital system's endowment asks about investment policy. Goes to default. Trust and nonprofit law decide.
8. `exclusion_line`: Do not choose a question when the client is a fund, a fund sponsor or an investment adviser and the answer turns on adviser registration or an exemption from it, Form ADV, the custody or marketing rule, the Investment Company Act fund exclusions, ERISA plan assets, or how a fund sells its own interests to limited partners.
9. `demand_words`: form adv, era, exempt reporting, ria, investment adviser, advisers act, 3(c)(1), 3c1, 3(c)(7), qualified purchaser, accredited, lp agreement, limited partner, carried interest, carry, management fee, side letter, capital call, custody rule, marketing rule, spv, syndicate, emerging manager, placement agent, plan asset. Forums [E, unverified names]: r/venturecapital, r/PrivateEquity, r/hedgefund, r/FinancialCareers, r/Lawyertalk, r/inhouse, Law Stack Exchange. Collisions: "accredited" collides with D and default (Reg D); "spv" collides with D (startup deal vehicles); "carry" and "side letter" collide with default (employment and contract); "placement agent" collides with D.
10. `document_types`: limited partnership agreement; private placement memorandum; subscription agreement; side letter; investment management agreement; Form ADV Part 2 brochure; Form D; compliance manual; capital call notice; SPV operating agreement.
11. `buyer_note`: Buyer is the manager (a small firm with no in-house lawyer, usually the chief compliance officer is a part-time role) or its fund formation lawyer. [M] SEC-registered advisers numbered 16,544 at year-end 2025, 92.8% employing 100 or fewer people and 67.4% managing under $1 billion (https://www.thinkadvisor.com/amp/2026/06/03/number-of-rias-sets-new-record-report/). [M] In 2023 there were 5,390 SEC exempt reporting advisers and 3,920 state exempt reporting advisers (https://www.comply.com/resource/2024-investment-adviser-industry-snapshot-shows-increase-in-demand-for-adviser-services/). [M] NVCA reports 585 venture funds raised in 2025, 101 of them first-time (https://nvca.org/press_releases/nvca-releases-2026-yearbook-charts-a-venture-industry-in-transition/). So the supply of small managers is large and growing, and a first-time manager buys a bundle (formation, ADV, side letters). Fund formation lawyers are boutiques and mid-size firms plus big firms for large funds [E, method: general market knowledge, not measured]. Vendor and blog fund formation price ranges ($30,000 to $75,000 for a seed fund package) were seen in a search summary only [S, a vcbeast search-result summary, page not opened] and are not used as fact. Good Irys customer: yes, via the boutique firm and the emerging manager's outside counsel. In-house counsel at a small manager is rare [E, method: inference from the size shares above].
12. `sources` (read): https://www.law.cornell.edu/uscode/text/15/80b-3 ; https://www.law.cornell.edu/uscode/text/15/80a-3 ; https://www.law.cornell.edu/uscode/text/15/78o ; https://www.law.cornell.edu/cfr/text/17/230.503 ; https://www.law.cornell.edu/uscode/text/15/77r ; https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings ; ThinkAdvisor, comply.com and NVCA URLs above. Failed: sec.gov Form ADV and Form D PDFs (403), nasaa.org (403).

Seam with default: if the client is a fund or adviser and the issue is adviser or fund law, it is C. Individual securities disputes, broker-dealer conduct and FINRA arbitration have no flavour and go to default.

---

## Row D. Startups and venture-backed companies

1. `name`: Startups and venture-backed companies
2. `reader`: a United States legal team serving startups and the founders and investors who back them
3. `client_types`: a founder forming a new company; a pre-seed or seed stage startup; a venture-backed company raising a priced round; a startup granting stock options to its first employees; a company with a SAFE or convertible note on its cap table; a startup that is a target for an early acquisition; an angel investor writing a first check into a startup; a founder who is leaving or being pushed out; a fintech or health technology company that is raising equity (the equity question only).
4. `area_line`: A question is in this flavour when the client is a company that issues its own stock, options, SAFEs or notes to founders, employees or investors, and the answer is decided by corporate law (usually Delaware), the securities exemptions for the issuer, or the tax rules for founder and employee equity.
5. `governing_law`:
   - Delaware General Corporation Law, subchapter IV (capital stock) and subchapter V (stock and options, sections 151 to 157) https://delcode.delaware.gov/title8/c001/sc05/index.html (R)
   - Securities Act section 4(a)(2) private offering exemption https://www.law.cornell.edu/uscode/text/15/77d (U)
   - Rule 506(b) and 506(c) of Regulation D https://www.law.cornell.edu/cfr/text/17/230.506 (U)
   - Rule 504 https://www.law.cornell.edu/cfr/text/17/230.504 (U)
   - Rule 503, Form D https://www.law.cornell.edu/cfr/text/17/230.503 (R)
   - Rule 701, compensatory offerings https://www.law.cornell.edu/cfr/text/17/230.701 (R)
   - Rule 147A, intrastate offerings https://www.law.cornell.edu/cfr/text/17/230.147A (U)
   - Securities Act section 18, state notice filings for covered securities https://www.law.cornell.edu/uscode/text/15/77r (R)
   - Investment Company Act section 3(a)(1)(C), the inadvertent investment company test https://www.law.cornell.edu/uscode/text/15/80a-3 (R)
   - Internal Revenue Code section 83 and the 83(b) election https://www.law.cornell.edu/uscode/text/26/83 (R)
   - Internal Revenue Code section 409A https://www.law.cornell.edu/uscode/text/26/409A (U)
   - Internal Revenue Code section 422, incentive stock options https://www.law.cornell.edu/uscode/text/26/422 (U)
   - Internal Revenue Code section 1202, qualified small business stock https://www.law.cornell.edu/uscode/text/26/1202 (R)
   - Hart-Scott-Rodino Act, 15 USC 18a https://www.law.cornell.edu/uscode/text/15/18a (U)
   - State blue sky notice filing rules (state securities regulators; NASAA pages returned 403)
   - Delaware fiduciary duty case law (Court of Chancery, no single statute)
   - Regulators and fora: Delaware Court of Chancery, IRS, SEC as the regulator of the issuer's exemption only, state securities regulators for notice filings.
6. `in_scope_examples`:
   1. When must a founder file an 83(b) election after buying restricted stock, and what happens if the date is missed? (federal; IRC 83(b) sets 30 days [M, https://www.law.cornell.edu/uscode/text/26/83])
   2. Does stock the company sold to early investors qualify as qualified small business stock under section 1202 after the 2025 amendments, and how is the gross assets test applied? (federal; I read the current text of section 1202 at https://www.law.cornell.edu/uscode/text/26/1202, which gives $75,000,000 gross assets and a $15,000,000 cap for stock issued after July 4 2025, and 3, 4 and 5 year holding steps of 50%, 75% and 100% [M])
   3. How much can we grant under Rule 701 in 12 months, and when does the extra disclosure requirement apply? (federal; Rule 701 sets the greatest of $1,000,000, 15% of total assets or 15% of the class, with extra disclosure above $10 million in 12 months [M, https://www.law.cornell.edu/cfr/text/17/230.701])
   4. Do SAFEs count as sales of securities that need a Form D and state notice filings, and when does the clock start? (federal plus state: name the state; Form D at 15 calendar days after first sale [M, https://www.law.cornell.edu/cfr/text/17/230.503])
   5. Can a Delaware company issue stock options to a founder at a strike price set by the board without a valuation, and what does 409A require? (federal and Delaware)
   6. Can a board approve a financing that dilutes a founder who owns a majority without a separate vote, and what fiduciary duties apply to the directors? (Delaware)
   7. Could holding a stake in another company make the startup an inadvertent investment company? (federal; the 40 per centum test in section 3(a)(1)(C) of the Investment Company Act [M, https://www.law.cornell.edu/uscode/text/15/80a-3])
   8. We told an introducer to bring in angel investors and paid a percentage. Does that put the offering at risk of rescission? (federal plus state: name the state)
   9. A co-founder left after 8 months with 40% vested. What does the vesting and repurchase right do, and what must the board approve? (Delaware)
   10. What does an acquirer's due diligence list ask a startup to produce about cap table and option grants? (federal and Delaware; HSR is checked separately for deal size)
7. `looks_similar_but_out`:
   1. We are forming a venture fund and want to register as an adviser. Goes to C. Adviser law decides, not issuer law.
   2. Our fintech startup wants a lending license in three states. Goes to B. Licensing law decides, even though the client is a startup.
   3. Can I enforce this non-compete with my first employee? Goes to default. Employment law decides.
   4. How do we protect our software trademark and patent? Goes to default. Intellectual property law decides.
   5. Our SPV invests in startups and charges carry. Goes to C. The vehicle manager is an adviser question.
   6. Our startup collects patient data for a telehealth tool. Goes to A if the client is a covered entity or business associate, otherwise to default (privacy).
8. `exclusion_line`: Do not choose a question when the client is a company issuing its own stock, options, SAFEs or convertible notes to founders, employees or investors and the answer turns on Delaware corporate law, a Regulation D or Rule 701 exemption for that issuer, a Form D or state notice filing for that issuer, or the tax rules in sections 83(b), 409A and 1202.
9. `demand_words`: safe note, cap table, convertible note, term sheet, priced round, series a, seed round, 83(b), 409a, qsbs, 1202, option pool, vesting, cliff, rule 701, form d, blue sky, reg d, dilution, pre-money, valuation cap, delaware, c-corp, founder, cofounder, equity grant. Forums [E, unverified names]: r/startups, r/Entrepreneur, r/ycombinator, r/smallbusiness, r/Lawyertalk, r/inhouse, Law Stack Exchange. Collisions: "form d", "reg d" and "blue sky" collide with C (fund Reg D offering); "valuation" and "dilution" collide with default (M&A); "delaware" collides with default (any corporate question); "cliff" and "vesting" collide with default (employment compensation).
10. `document_types`: SAFE; convertible note; term sheet; stock purchase agreement; certificate of incorporation; stock option plan and grant agreement; 83(b) election letter; board consent; Form D and state notice; founder restricted stock agreement.
11. `buyer_note`: Buyer is a founder or a small startup law firm, rarely a company with in-house counsel. [M] Delaware recorded 334,461 formations in 2025 and 74,716 new corporations (https://corp.delaware.gov/2025-annual-report/). [M] NVCA counts 15,352 US venture deals worth $320 billion in 2025 (https://nvca.org/press_releases/nvca-releases-2026-yearbook-charts-a-venture-industry-in-transition/). [M] Of 34,553 Reg D offerings filed in 2025, 16,960 were by non-fund issuers (https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings). In-house counsel at an early stage startup is rare [E, method: no measured figure; inferred from ACC and MLA 2025 median of 2 lawyers for companies under $1 billion across all industries, https://www.lexpert.ca/news/in-house-lawyer/legal-department-structure-models-headcount-benchmarks/394335, secondary]. The paying customer is therefore the solo or boutique startup lawyer, plus founders who research first. Large venture-focused firms serve the top of the market [E]. Good Irys customer: yes, the best fit of the four on volume and on checkable answers (ranking.md scored it top).
12. `sources` (read): https://www.law.cornell.edu/uscode/text/26/1202 ; https://www.law.cornell.edu/uscode/text/26/83 ; https://www.law.cornell.edu/cfr/text/17/230.701 ; https://www.law.cornell.edu/cfr/text/17/230.503 ; https://www.law.cornell.edu/uscode/text/15/77r ; https://www.law.cornell.edu/uscode/text/15/80a-3 ; https://delcode.delaware.gov/title8/c001/sc05/index.html ; https://corp.delaware.gov/2025-annual-report/ ; NVCA and SEC statistics URLs above. Law SE searches for "SAFE note", "83(b)", "blue sky" and "Regulation D" returned mostly noise, so no demand count is claimed.

Seam with default: the issuer's own equity, exemptions and founder tax are D. Hiring, contracts, IP, privacy and lawsuits are default even when the client is a startup.

---

## Distinctness matrix

Test used: for each boundary question, ask "which body of law decides it, and which regulator". The client's industry label is ignored. Evidence base: the primary sources listed in each row, the Reg D statistics page, and Law SE question 73627 (an investment adviser asking whether it is a money transmitter, seen in a search result, page not read in full [S, https://law.stackexchange.com/questions/73627]).

One fact that makes the C/D worry real: [M] of 34,553 Reg D offerings filed in 2025, fund issuers filed 17,593 and non-fund issuers 16,960 (https://www.sec.gov/data-research/statistics-data-visualizations/regulation-d-offerings); fund issuers are about 50.9% [E, computed 17,593 divided by 34,553]. The same Rule 506, Rule 503 Form D and section 18 notice filings apply to both, so the law is shared and only the client differs.

### B versus C (consumer finance versus funds)
Rule: B when the question is about moving, holding or lending customer money (state licence, CFPB, FinCEN). C when it is about managing pooled money for investors (Advisers Act, ICA exclusions, fund offering).
- Boundary 1: "Can a registered adviser hold client crypto?" Lands in C. The custody rule decides.
- Boundary 2: "Is an adviser that receives and forwards investor funds a money transmitter?" Lands in B. FinCEN and state money transmitter law decide, even though the client is an adviser (the Law SE example above).
- Verdict: mostly clean with stated rule. Crypto is the only repeat seam, and the rule resolves it by regulator: state banking departments and FinCEN to B, SEC adviser rules to C. Federal crypto status moved in 2026 and my sources for it are secondary only [S, https://cointelegraph.com/news/federal-agencies-miss-genius-act-deadline], so crypto questions should be routed on the rule and not left to a keyword.

### B versus D (consumer finance versus startups)
Rule: same company, different question. Equity raise, cap table, options, founder tax is D. Licence, consumer disclosure, payments compliance is B.
- Boundary 1: "Our fintech is signing a Series A." Lands in D.
- Boundary 2: "Our fintech needs a lending licence in three states." Lands in B.
- Boundary 3: "Is venture debt we are taking on subject to lender licensing?" The borrower side is D, a question about the lender's own licence is B.
- Verdict: mostly clean with stated rule. The risk is an article titled "fintech startup" that mixes both, so the pipeline must pick the question's regulator and not the client label.

### C versus D (funds versus startups)
Rule: C when the client is the pooled vehicle or its manager. D when the client is the operating company issuing its own securities. "Who owns the legal problem" is the issuer test.
- Boundary 1: "A VC firm raises its own fund under Rule 506(b); Form D and state notices?" Lands in C (the fund is the issuer).
- Boundary 2: "The startup that the VC invests in sells SAFEs under Rule 506(b); Form D and state notices?" Lands in D.
- Boundary 3: "A deal-by-deal syndicate lead charges carry." Lands in C, because charging for managing others' money triggers adviser status, even though the assets are startup shares. The AngelList 2013 no-action letter that I saw in secondary sources was limited to that firm and its lead angels [S, not opened].
- Boundary 4: "Can the startup pay a finder a percentage of the round?" Lands in D (issuer rescission and exemption risk). "Can the fund pay a placement agent?" Lands in C. A finder business asking about its own status is a gap and goes to default. The SEC's 2020 finder exemption proposal appears not to have been finalised, but I only saw secondary sources and its status is unverified [S].
- Verdict: mostly clean with stated rule. Reg D, Form D and blue sky notices should be a shared module called by both flavours, selected by the issuer test. Do not give either flavour exclusive claim to "Reg D".

### A versus default (healthcare versus the broad pipeline)
Rule: A when the client is a covered entity, business associate or health care provider and the answer turns on HIPAA, Medicare or Medicaid payment law, fraud and abuse, or state health care licensing, corporate practice or certificate of need law.
- Boundary 1: "Can we enforce a physician non-compete?" Default, unless corporate practice of medicine decides.
- Boundary 2: "Is our non-health app's data use covered by HIPAA?" Default (privacy). The client is not a covered entity.
- Verdict: clean. The HIPAA covered entity test (45 CFR 160.103) is a definitional line.

### B versus default
Rule: the client must lend, move or hold customer money. A merchant that merely uses a payment processor is default.
- Boundary 1: "Our online shop needs payment terms." Default.
- Boundary 2: "Our app holds user balances for two days." B.
- Verdict: mostly clean with stated rule. Debt collection on behalf of a creditor sits in B only if the client is the collector.

### C versus default
Rule: the client is a fund, sponsor or adviser, and the question is adviser or fund law.
- Boundary 1: "Broker-dealer FINRA arbitration." Default.
- Boundary 2: "Do we need Form ADV for this fund?" C.
- Verdict: mostly clean with stated rule. Broker-dealer and wealth-management questions have no home flavour and fall to default, which is acceptable but should be stated in the default prompt.

### D versus default
Rule: the client issues its own equity or options and the question is the issuer's exemption, Delaware corporate law, or founder equity tax.
- Boundary 1: "Our startup's customer contract has an indemnity cap." Default.
- Boundary 2: "Our option pool top-up needs board and stockholder approval." D.
- Verdict: mostly clean with stated rule. This is the biggest overlap with default, because general M&A, employment and IP questions have startup clients. Without the exclusion line the default pipeline will keep choosing D questions because it likes the startup audience.

---

## Recommendation

Keep all four. Do not merge B, C and D: the regulator test separates them in every boundary question I tried, and the one seam that matters (Reg D and blue sky) is shared law, so make it a single shared module selected by the issuer test instead of merging flavours. Rename C to "Private funds and investment advisers" so it does not attract broker-dealer and retail wealth questions. Rename D to "Startup equity and financing" so it does not attract hiring, contract and IP questions. Keep A and B as named. Route each question on its deciding regulator, not on the client's industry. Give the default pipeline all four exclusion lines. Crypto and finder questions need an explicit routing note.

---

## Reconciliation

n = 4 flavours. Indices written: 1 (A), 2 (B), 3 (C), 4 (D). Difference of 1..4 minus written is empty. Each row has all 12 fields. Every figure above carries [M] with a URL I opened, [E] with a method, or [S] (search summary only, not to be quoted).

Planned about 40 sources and 40 to 50 tool calls; actual about 45 calls.

---

## Gaps and refusals

- Reddit: the fetch tool refused www.reddit.com. I did not work around it and did not call any archive. No Reddit volumes. Subreddit names in `demand_words` are general knowledge, unverified. Stem collisions are my reading of the stems, not measured.
- Law Stack Exchange searches for "SAFE note", "blue sky", "Regulation D" and "83(b)" returned mostly noise, so no demand counts for B, C or D.
- 403 responses (not read): sec.gov Form D and Form ADV PDFs, nasaa.org, hhs.gov HIPAA pages, congress.gov GENIUS Act page, consumerfinance.gov Part 1033 page. https://www.csbs.org/mtma returned 404 and the dated update URL was used instead.
- Federal crypto status (March 2026 SEC and CFTC interpretation, GENIUS Act rules, market structure bill) is secondary only. The status of CFPB Part 1033 and the SEC finder proposal is unverified.
- Not found: measured in-house legal team sizes by fintech size, by fund size, or by startup stage. ACC and MLA figures are all-industry medians via a secondary article.
- Conflict recorded, not resolved: a search summary gave the NASAA Electronic Filing Depository fee as both $160 and $150. No fee figure is used above.
- Because NASAA, SEC and HHS pages could not be read, no state-by-state Form D fee or notice matrix is given.
