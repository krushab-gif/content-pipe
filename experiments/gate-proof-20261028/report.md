# Gate proof, 2026-10-28: 50 questions, both gates, blind judge

Same 50 questions as run50 (45 seeded from that run, 5 free picks), researched once each under the new research prompt. Both gate verdicts computed on the same brief. The judge saw only the question and jurisdiction.

Files: table.csv (all 50, one row each), run50b.jsonl (full briefs), judge.jsonl (judge output), run50b.py and judge.py (the harness).

## The 7 the new gate rejects

### [7] United States (free pick)
**Question:** Will the USPTO accept our trademark consent agreement to overcome a likelihood-of-confusion refusal, and what does the agreement have to say?

Claim type: practice. Sources fully read: 6 (2 primary). Real-user signals found: 2.
Old gate: pass. New gate: FAIL (type practice not written).

**Short answer (research):** There is no mandatory form, but the TMEP tells examining attorneys to give substantial weight to a "clothed" consent, in which both parties agree, give reasons why confusion is unlikely and set out concrete arrangements to avoid it, while a bare "we consent" gets little weight. Where marks are highly similar and goods identical, the Board affirmed a refusal despite a signed consent and said trade-channel and field-of-use restrictions become critical (In re Ye Mystic Krewe of Gasparilla, precedential, Oct. 14, 2025).

**Why this claim type (classifier):** Test 1 does not fire because the answer concerns how the USPTO and the Board treat agreements, not software; Test 2 does not fire because the answer rests on TMEP guidance and Board precedent about the weight given to consents, not a numbered statute or rule that makes it true (Section 2(d) only sets the refusal ground, and no provision mandates the agreement's content), so Test 3 decides: it describes what examiners and the Board actually do where no binding text prescribes the form.

**Model's demand account, verdict asked:**
- Who asks: Trademark counsel at law firms, in-house brand or IP counsel, and operating-company lawyers whose client received a Section 2(d) Office action citing a prior registration.
- When and why: On receiving the Office action. The response period is three months (extendable once by three months for a fee) for section 1 or 44 applications, within which the senior registrant must be found, approached and persuaded to sign an agreement that the USPTO will accept.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- US trademark prosecution counsel and in-house brand/IP managers who receive a Section 2(d) refusal and are negotiating with the cited registrant; the trigger is an Office Action deadline and the client asking whether a coexistence/consent deal will fix it.
- Premise note: Consent agreements are indeed a recognized way to rebut a 2(d) refusal, with TMEP 1207.01(d)(viii) and cases like du Pont, In re Four Seasons, In re Bay State Brewing and In re American Cruise Lines showing 'naked' consents carry little weight while detailed ones are given substantial weight. I cannot verify any TMEP or examination-guide updates issued after my knowledge cutoff.

Sources: secondary https://www.bitlaw.com/source/tmep/1207-01-d-viii.html, primary https://ttabvue.uspto.gov/ttabvue/ttabvue-90522364-EXA-25.pdf, secondary https://thettablog.blogspot.com/2026/04/affirming-section-2d-refusal-ttab.html, secondary https://www.law.cornell.edu/cfr/text/37/2.62, secondary https://www.law.cornell.edu/uscode/text/15/1052, primary https://www.uspto.gov/trademarks/guides-and-manuals/tmep-archives

### [15] India (seeded)
**Question:** Do we have to adopt the Model Standing Orders 2026?

Claim type: legal_duty. Sources fully read: 0 (0 primary). Real-user signals found: 1.
Old gate: FAIL (sources 0<2; no primary). New gate: FAIL (sources 0<2; no primary).

**Short answer (research):** Per secondary sources only (primary text not read), standing orders are required for an industrial establishment with 300 or more workers on any day in the preceding 12 months, and you need not opt in because Section 29(2) deems the model adopted until your certified standing orders take effect. Whether the central model applies depends on the establishment's "appropriate government", which remains unresolved.

**Why this claim type (classifier):** Test 1 did not fire because the answer concerns an employer's obligations rather than software; Test 2 fired because Section 29(2) and the 300-worker threshold are numbered provisions, and the reader ends up in a state (covered or not, with the model deemed adopted) rather than having filed or produced a document.

**Model's demand account, verdict asked:**
- Who asks: The head of HR, in-house counsel or general counsel of an IT/ITeS/GCC entity in India with roughly 300 or more staff or approaching that number, or a law firm advising such a client.
- When and why: Prompted by the Industrial Relations Code and the Model Standing Orders, 2026 now being in force, headcount crossing 300, new appointment-letter templates and HR handbook refreshes after the labour codes. A services-sector model now exists, and IT companies were historically outside the old Act in some states such as Karnataka. Evidence is publisher-side only (law-firm alerts and vendor pages); no practitioner thread was found, and none was searched for.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house HR/employment counsel and law-firm labour teams at Indian manufacturing, IT/ITeS and retail employers with 300+ workers, triggered by the rollout of the Industrial Relations Code 2020 and the related central/state model standing orders and the need to certify or adopt standing orders. Compliance heads also ask this when deciding whether to draft bespoke standing orders or simply rely on the model set deemed applicable pending certification.
- Premise note: I cannot verify an instrument specifically titled 'Model Standing Orders 2026'; what I know of are the draft/final Model Standing Orders notified under the IR Code 2020 (including the 2020 central drafts for manufacturing, mining and services) plus state-level versions. The answer should confirm the exact notification, its date and the states covered, and distinguish deemed adoption pending certification from a positive obligation to adopt.

Sources: none

### [16] United States (seeded)
**Question:** A customer is asking for a share of our IEEPA tariff refund. Does our contract require us to pay it?

Claim type: practice. Sources fully read: 5 (1 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<2). New gate: FAIL (type practice not written).

**Short answer (research):** No federal rule requires an importer of record to pass an IEEPA refund downstream. Whether you owe the customer anything turns on your contract's express terms (refund-sharing, true-up, cost-plus or surcharge clauses) and how you invoiced and described the tariff charge; where the contract is silent, customer claims such as unjust enrichment are still untested.

**Why this claim type (classifier):** Test 1 does not fire because the answer is about the reader's contract, not software; Test 2 does not fire because the answer itself says no federal rule or other numbered provision requires passing the refund downstream, and the outcome turns on private contract terms and untested claims, so Test 3 applies and the answer rests on how parties contract and invoice rather than on a cited provision.

**Model's demand account, verdict asked:**
- Who asks: An in-house counsel or commercial-contracts lawyer at an importer of record who has received a written or emailed request from a B2B customer for its share of an IEEPA refund.
- When and why: When a customer demand or reservation-of-rights letter arrives while CBP refunds are being paid through CAPE. The notes found no practitioner thread or Q&A asking the B2B question and cannot prove volume, but believe a customer letter forces the question.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house counsel and commercial/trade lawyers at US importers, distributors and manufacturers that added tariff surcharges or passed IEEPA duties through to buyers, now fielding customer demands for a cut of any refund after the Supreme Court/Federal Circuit litigation over the 2025 IEEPA tariffs. The trigger is a concrete customer letter or audit of supply contracts, purchase orders and surcharge clauses to see who owns the refund.
- Premise note: The premise that IEEPA tariff refunds are in play is sound — the CIT and Federal Circuit held the 2025 IEEPA tariffs unlawful and the Supreme Court heard argument in November 2025 — but I cannot confirm the final ruling or CBP's refund mechanics (who is paid, on what timetable) after my knowledge cutoff. Note also that only the importer of record is normally entitled to a CBP refund, so the customer's claim is contractual or restitutionary, which is consistent with how the question is framed.

Sources: secondary https://www.bakerdonelson.com/ieepa-tariff-refunds-can-retailers-keep-the-money-without-triggering-downstream-claims, secondary https://www.mondaq.com/unitedstates/international-trade-investment/1853198/after-the-mess-ieepa-refunds-and-the-contractual-lessons-for-businesses, secondary https://www.jdsupra.com/legalnews/practical-guidance-for-suppliers-7893917/, secondary https://www.clm.com/tariff-recovery-litigation-the-focus-shifts-to-downstream-claims-and-b2b-customers/, primary https://content.govdelivery.com/accounts/USDHSCBP/bulletins/413a632

### [19] United States (seeded)
**Question:** Not determinable from the provided research notes

Claim type: practice. Sources fully read: 0 (0 primary). Real-user signals found: 0.
Old gate: FAIL (sources 0<2; signals 0<2). New gate: FAIL (type practice not written).

**Short answer (research):** The research notes contained no content, only a placeholder instruction, so no answer can be given without inventing facts.

**Why this claim type (classifier):** Test 3 decided it: the short answer cites no software subject (Test 1) and no numbered provision (Test 2), so it rests on no text at all, and with no provision to point to the default type is practice.

**Model's demand account, verdict asked:**
- Who asks: The notes do not say who asks this question.
- When and why: The notes do not describe the situation in which it is asked.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand no, one decision False, premise no
- This is not a question at all but a placeholder string indicating the research notes were insufficient; no lawyer or in-house team would ever type it into a search engine or AI assistant.
- Premise note: There is no factual premise to assess — the text is an error/placeholder output rather than a legal question, and it names no legal issue, party, or jurisdiction-specific trigger despite being tagged to the United States.

Sources: none

### [21] India (seeded)
**Question:** Our supplier contracts give 60 or 90 days to pay. Does the MSME 45-day rule override that?

Claim type: legal_duty. Sources fully read: 6 (0 primary). Real-user signals found: 0.
Old gate: FAIL (no primary; signals 0<1). New gate: FAIL (no primary).

**Short answer (research):** For a registered micro or small enterprise supplier, a written payment term beyond 45 days from acceptance is capped by the proviso to s.15 of the MSMED Act, and s.16 charges compound interest notwithstanding any agreement. The rule does not reach medium or large suppliers or supplies made before the supplier's registration, and the Act says the period is capped rather than calling the clause void.

**Why this claim type (classifier):** Test 2 decided it: ss.15 and 16 of the MSMED Act are numbered provisions that make the answer true, and the reader is left in a state (whether the 45-day cap and interest liability apply to their supplier contracts) rather than having filed or produced any document.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel, procurement legal and finance-legal teams at Indian companies with net-60 or net-90 standard terms, including Indian subsidiaries of foreign groups. This is the notes' own account; no practitioner thread or Q&A post was found.
- When and why: On a compliance calendar: the MSME-1 return for April–September is due 31 October 2026, s.22 audit disclosure falls at year end, and FY 2026-27 is the first tax year under the Income-tax Act 2025. Auditors and tax advisers then ask which contracts allow more than 45 days.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- Indian in-house counsel, CFOs and procurement teams reviewing supplier payment terms after the Income-tax Act s.43B(h) disallowance (effective AY 2024-25) made late payments to MSMEs non-deductible, plus MSME Samadhaan recovery claims and the mandatory MSME Form-1 half-yearly filings. Law firms advising on vendor contract templates and audit queries field this constantly.
- Premise note: Sections 15-16 of the MSMED Act 2006 cap the credit period at 45 days (or the agreed date, which cannot exceed 45 days) from acceptance/deemed acceptance, with compound interest at three times the RBI notified bank rate, and s.24 gives the Act overriding effect over inconsistent contract terms. The practical nuances worth checking are supplier Udyam registration status, trader vs manufacturer/service enterprise coverage, and the date of acceptance/deemed acceptance.

Sources: secondary https://indiankanoon.org/doc/352833/, secondary https://taxguru.in/company-law/companies-furnishing-information-payment-micro-small-enterprise-suppliers-order-2019.html, secondary https://bharattax.co/income-tax/act-2025/section/37, secondary https://taxguru.in/company-law/msme-form-1-due-31-october-2026-report-overdue-supplier-payments.html, secondary https://www.taxmann.com/post/blog/faqs-liability-of-buyer-u-s-15-of-msmed-act-to-make-timely-payments-to-mse-suppliers, secondary https://cfomatrix.in/insight/msme/msme-45-day-payment-rule-section-15

### [39] India (seeded)
**Question:** Our arbitration clause says arbitration in Mumbai but the jurisdiction clause gives Delhi courts exclusive jurisdiction. Which court do we go to?

Claim type: legal_duty. Sources fully read: 6 (0 primary). Real-user signals found: 0.
Old gate: FAIL (no primary; signals 0<1). New gate: FAIL (no primary).

**Short answer (research):** The competent court is the one at the juridical seat, which is worked out by reading the whole agreement rather than the arbitration clause alone. Where the arbitration clause names two places, the Supreme Court in Arcis Clean Energy v. Parshva Innovation (12 October 2026) used the clause giving exclusive jurisdiction to one place to make it the seat; the single-place-plus-different-jurisdiction combination has not been squarely settled by the Supreme Court in the sources reviewed.

**Why this claim type (classifier):** Test 1 does not fire because the answer describes courts and contract construction, not software; Test 2 fires because the Arbitration and Conciliation Act 1996 (s.2(1)(e) and s.42) and seat case law supply the provisions, and the reader ends in a state (which court has jurisdiction) rather than having filed or produced a document, so it is legal_duty.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel and law-firm lawyers who hold Indian commercial contracts such as franchise agreements, MSAs, vendor and distributor agreements and leases, where clauses were stitched together from different templates.
- When and why: When a dispute notice arrives or a team must file for interim relief, appointment of an arbitrator or setting aside an award; a wrong choice of court wastes months. No Reddit or forum thread raising it was found in the last 30 days, which the notes say is not evidence that nobody asks.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- Indian in-house counsel and litigators deciding where to file a Section 9 interim-relief or Section 11 appointment petition, or resisting such a filing, when their contract has a Mumbai arbitration clause and a Delhi exclusive-jurisdiction clause; also drafting teams reviewing legacy templates.
- Premise note: Conflicting seat/venue and exclusive-jurisdiction clauses are a very common drafting outcome in Indian contracts, and the answer turns on whether 'arbitration in Mumbai' designates the seat (Indus Mobile, BGS SGS Soma, Mankastu Impex line of cases) or merely a venue. Nothing in the premise is factually wrong; the only uncertainty is the clause's full wording, which decides the outcome.

Sources: secondary https://www.indialaw.in/blog/arbitration-and-conciliation/arcis-clean-energy-v-parshva-innovation-arbitration-seat-venue/, secondary https://www.scconline.com/blog/post/2026/07/30/supreme-court-exclusive-jurisdiction-clause-seat-of-arbitration/, secondary https://disputeresolution.cyrilamarchandblogs.com/2025/10/seat-venue-place-and-exclusive-jurisdiction-clauses-analysing-the-different-complex-combinations-with-recent-judicial-trends/, secondary https://indiankanoon.org/doc/1306164/, secondary https://indiankanoon.org/doc/75853915/, secondary https://www.advocatekhoj.com/library/judgments/index.php?go=2026%2Foctober%2Farcis-clean-energy-pvt-ltd-vs-parshva-innovation-31

### [46] United States (seeded)
**Question:** Does California's SB 690 get our CIPA pen register lawsuit dismissed?

Claim type: legal_duty. Sources fully read: 7 (0 primary). Real-user signals found: 2.
Old gate: FAIL (no primary). New gate: FAIL (no primary).

**Short answer (research):** Probably yes for a private § 638.51 claim about website or app conduct against a business, but not yet and not for every claim. New § 637.2(d) lets only the Attorney General bring such claims and applies retroactively to pending claims in actions commenced within two years before the operative date (January 1, 2027, derived from the California Constitution), and it does not touch § 631 or § 632 claims.

**Why this claim type (classifier):** Test 1 does not fire because the answer concerns a statute and not software, and Test 2 fires because numbered provisions (Penal Code § 637.2(d), § 638.51) make the answer true and the reader ends in a state (whether the claim is barred or survives), not in a filed or produced document.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel and outside litigators at businesses with a California-facing website or app who have been served with a § 638.51 complaint or a form demand letter.
- When and why: After the Governor signed SB 690 on September 30, 2026, when the retroactivity window turns on the complaint's filing date and they must decide in the coming weeks whether to answer, move, seek a stay or open settlement talks before January 1, 2027. The notes found no community threads and rely on the Variety Media docket event, law-firm and vendor alerts, and the account of who is affected.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- Defense-side privacy litigators and in-house counsel at e-commerce, adtech, healthcare and media companies facing the flood of CIPA §638.51 'pen register/trap and trace' demand letters and class actions over website pixels, chatbots and session replay; any legislative fix is immediately checked for dismissal or demurrer leverage. The trigger is a live motion-to-dismiss deadline or an arbitration/settlement valuation where counsel asks whether SB 690 changes exposure.
- Premise note: SB 690 (Niello) would exempt processing for a 'commercial business purpose' from CIPA, but as of my knowledge it passed the Senate and was held in the Assembly as a two-year bill rather than being enacted, and it was drafted to operate prospectively — so it would not of itself dismiss a pending suit. I cannot verify any 2026 enactment, effective date, or retroactivity language added after my cutoff.

Sources: secondary https://legiscan.com/CA/text/SB690/id/3461234, secondary https://50constitutions.org/ca/constitution/section-id-62297, secondary https://law.justia.com/codes/california/code-pen/part-1/title-15/chapter-1-5/section-638-51/, secondary https://www.joneswalker.com/en/insights/blogs/ai-law-blog/cipa-update-sb-690-is-law-and-variety-media-may-be-its-first-casualty.html, secondary https://www.spencerfane.com/insight/sb-690-passed-the-legislature-what-does-that-mean-for-pending-cipa-website-tracking-cases/, secondary https://www.hklaw.com/en/insights/publications/2026/10/sb-690-is-law-will-the-cipa-shakedown-continue, secondary https://www.kelleydrye.com/viewpoints/client-advisories/reining-in-cipa-abuse-s-b-690-becomes-law-and-fixes-key-cipa-provision

## The 2 the judge marked unsure (both passed the new gate)

### [22] United States (seeded)
**Question:** Can our California-licensed lawyers still put client or company information into our AI tool after 1 January 2027 under SB 574?

Claim type: legal_duty. Sources fully read: 4 (1 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<1). New gate: pass.

**Short answer (research):** From 1 January 2027, a California-licensed lawyer may enter confidential, personal identifying or other nonpublic information into a generative AI system only if access to what the lawyer inputs is restricted to the lawyer and the persons the lawyer authorises, who must be under obligations to protect it. A tool whose terms let the vendor, its staff or other customers reach inputs fails that test, so the answer for each tool depends on its contract and configuration.

**Why this claim type (classifier):** Test 1 did not fire because the answer's subject is the California-licensed lawyer, not a piece of software; Test 2 fired because SB 574 supplies a numbered provision that makes the answer true, and the reader is left in a state (permitted or not permitted to enter confidential information into a given tool) with no document filed or produced.

**Model's demand account, verdict asked:**
- Who asks: California-licensed in-house lawyers and law-firm lawyers, and the general counsel or legal-ops person who owns the approved-tools list.
- When and why: Triggered by the 1 January 2027 effective date and any vendor renewal, procurement or pilot of an AI tool in the coming nine weeks: 'We use [tool] for contract review, research or drafting under a vendor click-through or enterprise agreement; does that satisfy the statute?' The notes found no direct practitioner thread; the demand case rests on the deadline and on firm alerts and is called moderate and plausible.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand unsure, one decision True, premise unsure
- California-admitted in-house counsel and firm lawyers rolling out AI tools do regularly search whether they may input client or company confidential data, prompted by State Bar practical guidance and vendor diligence. But I cannot confirm that 'SB 574' is the trigger, so I cannot name a concrete event that would make lawyers search this bill number specifically.
- Premise note: I cannot verify a California SB 574 that governs lawyers' input of client or company information into AI tools with a 1 January 2027 operative date; the California AI measures I know of are SB 942 (AI Transparency Act), SB 53, SB 7 and AB 2013, and lawyer-confidentiality duties currently flow from Rules 1.6/1.1 and State Bar guidance rather than statute. If SB 574 was enacted in the 2026 session it is after my knowledge cutoff and the bill text, scope and effective date should be checked against the chaptered version.

Sources: secondary https://www.govbuddy.com/california/bills/sb-574/, secondary https://www.quentir.ai/blog/2026/california-sb-574-chapter-858-attorneys-generative-ai-citations-arbitrators-30-september-2026, secondary https://www.morganlewis.com/pubs/2026/10/california-sb-574-what-legal-departments-should-know-about-new-rules-for-lawyer-use-of-genai, primary https://www.calbar.ca.gov/sites/default/files/portals/0/documents/ethics/Generative-AI-Practical-Guidance.pdf

### [31] United States (seeded)
**Question:** Does the Louisiana Data Privacy Act apply to us from 1 January 2027?

Claim type: legal_duty. Sources fully read: 7 (3 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<1). New gate: pass.

**Short answer (research):** The Act applies only to a person or entity that does business in Louisiana and meets at least one of three thresholds: gross revenues above $25 million, personal information of 75,000 or more consumers, households or devices, or 50% or more of revenue from selling personal information. Entity-level exemptions (such as GLBA financial institutions, HIPAA covered entities and business associates, and nonprofits) can still take you out, and 'consumer' covers only Louisiana residents acting in an individual or household context.

**Why this claim type (classifier):** Test 1 does not fire because the answer describes persons and entities, not software; Test 2 fires because the applicability thresholds and exemptions are numbered statutory provisions, and the reader ends in a state (in scope or out of scope) with nothing filed or produced.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel, privacy officers and outside counsel at companies that sell to consumers or hold consumer data in several states and have not decided whether Louisiana is on their list, for example a mid-to-large company with a few Louisiana customers.
- When and why: Calendar-driven and inferred: the effective date is 1 January 2027, about two months away, and procurement and customer questionnaires may also ask. No practitioner or Reddit thread asking this was found; law-firm alerts flag the revenue trigger.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand unsure, one decision True, premise unsure
- US privacy counsel and in-house compliance teams routinely run applicability checks as each new state comprehensive privacy law approaches its effective date, so a Louisiana entry on a 2027 compliance calendar would prompt exactly this query. But I cannot confirm a Louisiana comprehensive privacy statute exists to trigger it, which makes the audience hypothetical.
- Premise note: As of my knowledge, Louisiana had not enacted a comprehensive consumer data privacy act — only breach notification, insurance data security, and minors'/age-verification online laws — with comprehensive bills repeatedly failing in committee. I cannot verify whether a 'Louisiana Data Privacy Act' passed in a 2025 or 2026 session with a 1 January 2027 effective date.

Sources: primary https://www.legis.la.gov/Legis/ViewDocument.aspx?d=1475339, primary https://www.legis.la.gov/Legis/ViewDocument.aspx?d=1483793, primary https://legis.la.gov/legis/LawPrint.aspx?d=104031, secondary https://brannlaw.com/louisianas-catch-all-privacy-law-threshold-for-businesses-over-25m/, secondary https://www.shb.com/intelligence/newsletters/pds/hansen-cozzolino-june-2026-louisiana, secondary https://www.osano.com/articles/louisiana-data-privacy-act-ldpa, secondary https://bigid.com/blog/louisiana-data-privacy-act/

## 10 random passed (seed 2026): [6, 10, 17, 20, 28, 32, 34, 37, 44, 47]

### [6] India (seeded)
**Question:** What does the DPDP Act actually require our vendor (data processor) contracts to say?

Claim type: legal_duty. Sources fully read: 7 (1 primary). Real-user signals found: 1.
Old gate: pass. New gate: pass.

**Short answer (research):** The Act and Rules fix little contract content: Section 8(2) requires a "valid contract" when a Data Processor is engaged for activities related to offering goods or services to Data Principals, and Rule 6(1)(f) requires appropriate contract provision for reasonable security safeguards. Other terms (breach notice, erasure, logs, sub-processors, rights assistance) are not prescribed clauses but follow from duties that fall on you as Data Fiduciary.

**Why this claim type (classifier):** Test 2 decided it: Section 8(2) of the DPDP Act and Rule 6(1)(f) are numbered provisions that make the answer true, and the reader is left in a state (what the contract must contain to be compliant) rather than having filed or submitted anything, and the contract is not a document the provision itself creates as a filing.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel, procurement and privacy leads at Indian companies, and foreign companies holding Indian individuals' data (the notes' own account, not a measured count).
- When and why: Ahead of the main obligations starting 18 months after 13 November 2025, at contract renewals, and when vendor questionnaires or customer DPAs arrive from enterprise buyers. A predictable surge ahead of a known date. No public thread asking the question directly was found.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- Indian in-house counsel and privacy leads at companies (plus outside counsel advising them) running vendor contract remediation as DPDP Act obligations and the 2025 DPDP Rules phase in. The trigger is concrete: procurement and SaaS renewals require a DPDP-compliant processor addendum, and many teams are repurposing GDPR Art. 28 templates and want to know what is genuinely mandated.
- Premise note: Section 8(2) of the DPDP Act, 2023 requires a data fiduciary to engage a processor only under a valid contract, and the Act is notably thin on prescribed clause content compared with GDPR Art. 28, so the framing is apt. Any clause-level detail depends on the DPDP Rules and their phased commencement, which I cannot fully verify.

Sources: primary https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf, secondary https://www.dpdpa.com/DPDP_Rules_2025_English_only.pdf, secondary https://dpdpa.in/notification_timeline_act.pdf, secondary https://www.scconline.com/blog/post/2026/10/15/dpdp-removal-of-difficulties-order-2026/, secondary https://www.cynorsense.com/post/processors-vendors-data-processing-agreement, secondary https://ksandk.com/data-protection-and-data-privacy/how-should-companies-handle-data-shared-with-vendors-under-dpdp-act/, secondary https://treelife.in/legal/data-fiduciary-vs-data-processor-redrafting-your-b2b-vendor-dpas/

### [10] United States (seeded)
**Question:** Do we need to change our AI vendor contracts before Colorado's new AI law takes effect on January 1, 2027?

Claim type: legal_duty. Sources fully read: 6 (4 primary). Real-user signals found: 3.
Old gate: pass. New gate: pass.

**Short answer (research):** No Colorado statute prescribes contract clauses, but the duties attach by law: deployers cannot send the 30-day adverse-outcome letter or run meaningful human review without developer-held information, so existing contracts should be amended to secure it. Any term making a party indemnify the other for its own Colorado anti-discrimination violations in ADMT use is void under § 6-1-1707(7).

**Why this claim type (classifier):** Test 1 does not fire because the answer is about parties' contract obligations rather than software; Test 2 fires because numbered provisions (e.g. § 6-1-1707(7)) make the answer true, and the reader is left in a state (whether contract terms are void or inadequate to support statutory duties) rather than having filed or produced a document the statute itself created.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel, procurement or legal-ops staff, and law-firm technology and employment lawyers with a vendor tool used in consequential decisions affecting Colorado residents.
- When and why: Triggered by the 1 January 2027 date, about nine weeks away, when they must decide whether to amend vendor contracts. Evidence is calendar reasoning and comment-letter activity; no public thread of a practitioner asking this exact question was found.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house counsel, procurement and privacy teams at Colorado-touching deployers (insurers, lenders, healthcare, HR/hiring tech buyers) are mapping Colorado AI Act duties onto their AI supply chain, since the statute's deployer obligations depend on developer-supplied documentation, impact-assessment inputs and notice/incident cooperation that only contracts can secure. Law firm tech/AI practices field this during renewal cycles and in diligence on new AI tooling.
- Premise note: The Colorado AI Act (SB 24-205) was originally effective 1 Feb 2026 and was delayed by the August 2025 special session (SB 25B-004) to 30 June 2026; I cannot confirm a further delay to 1 January 2027, which may have occurred in the 2026 session after my cutoff. The underlying premise that the Act imposes developer-deployer information duties that typically require contract amendments is sound.

Sources: primary https://www.jacksonlewis.com/sites/default/files/2026-05/Colorado-2026a_189_signed-act.pdf, primary https://coag.gov/ai/, primary https://storage.courtlistener.com/recap/gov.uscourts.cod.253513/gov.uscourts.cod.253513.24.0.pdf, primary https://coag.gov/app/uploads/2026/10/2026.10.06-ADMT-Chatbot-Act-Rulemaking-Interim-Draft-Redline.pdf, secondary https://staussfirm.com/2026/10/13/colorado-attorney-general-publishes-updated-admt-act-draft-rules/, secondary https://www.aipolicydesk.com/blog/colorado-ai-act-compliance-deadline-2026

### [17] United Kingdom (seeded)
**Question:** Do we need to change our probation clauses before the unfair dismissal qualifying period drops to six months on 1 January 2027?

Claim type: legal_duty. Sources fully read: 6 (4 primary). Real-user signals found: 1.
Old gate: pass. New gate: pass.

**Short answer (research):** No statute requires you to rewrite the clause, but a probation clause cannot switch off the statutory right, and from 1 January 2027 a six-month probation period will end at the point the right arises. Clause length, extension wording, notice or pay-in-lieu terms and review dates need to be reset so the keep-or-dismiss decision lands before the employee reaches six months, counting any statutory notice.

**Why this claim type (classifier):** Test 1 does not fire because the answer describes employers and their contract terms, not software; Test 2 fires because a numbered statutory provision on the unfair dismissal qualifying period makes the answer true, and the reader ends in a state (whether their existing clauses still work against the six-month threshold) rather than having filed or produced a document the provision itself created, so it is legal_duty.

**Model's demand account, verdict asked:**
- Who asks: In-house HR and legal teams, and employment lawyers advising employers, who hold standard contracts with six-month or longer probation periods and have staff hired since mid-2026 who will cross six months on or after 1 January 2027.
- When and why: Driven by the fixed 1 January 2027 date, probation reviews or dismissals planned for December 2026 or January 2027, contract templates being reissued for new hires, and uncapped tribunal exposure from the same date. The notes treat this as a predictable calendar surge. The supplied Reddit signals contained no direct question on it, so demand was found by the researcher.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise no
- UK in-house employment counsel and law-firm employment teams are reviewing contract templates and probation/performance-management policies ahead of the Employment Rights Act 2025 changes to unfair dismissal; the government's implementation roadmap has put 2027 timing in front of them.
- Premise note: The reform is not a reduction of the qualifying period to six months: it makes unfair dismissal a day-one right subject to a statutory 'initial period of employment' with a lighter-touch dismissal procedure, with nine months the government's stated preference (consultation outstanding). The commencement date is also not fixed at 1 January 2027 — the roadmap indicated 2027 generally, and I cannot verify any later confirmation of a specific date.

Sources: primary https://www.legislation.gov.uk/uksi/2026/559/made, primary https://www.business.gov.uk/campaign/employment-changes/employers/unfair-dismissal-rights/, primary https://www.legislation.gov.uk/ukpga/1996/18/section/97, primary https://www.legislation.gov.uk/ukpga/1996/18/section/86, secondary https://www.mishcon.com/news/unfair-dismissal-rights-from-six-months-and-why-acting-at-five-months-may-not-be-enough, secondary https://www.citation.co.uk/news/hr-and-employment-law/probation-periods-unfair-dismissal-employment-rights-act-2025/

### [20] United Kingdom (seeded)
**Question:** From 1 January 2027, who is liable for UK CBAM on steel, aluminium, cement or fertiliser we buy from overseas: us or our supplier?

Claim type: legal_duty. Sources fully read: 6 (5 primary). Real-user signals found: 1.
Old gate: pass. New gate: pass.

**Short answer (research):** The statute puts UK CBAM on 'the importer', which is the person in whose name the UK customs import declaration is made or, if it is made on someone else's behalf, that other person. A sales contract or Incoterm can move the cost, but it matters for liability only because it decides who is named on the declaration.

**Why this claim type (classifier):** Test 1 does not fire because the answer concerns a person (the importer), not software. Test 2 fires because a numbered statutory provision defining 'the importer' makes the answer true, and the reader is left in a state (liable or not liable) rather than having filed or produced anything.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel, procurement and trade-compliance leads at UK businesses buying iron and steel, aluminium, cement or fertiliser from overseas, including manufacturers, contractors and distributors or merchants.
- When and why: They hold supply contracts, framework agreements or customs-broker terms that run past 1 January 2027, the charge start date, and suppliers are being asked for emissions data. The notes' own demand evidence is a practitioner audience question at an Edie webinar, as the demand signals block had nothing on CBAM.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- UK importers of steel, aluminium, cement and fertiliser — and their in-house tax, procurement and commercial counsel — are repapering supply contracts and pricing 2027 purchases now that the CBAM start date of 1 January 2027 is fixed and draft legislation has been published. Law firms advising on Incoterms, indemnities and price-adjustment clauses will field exactly this question.
- Premise note: UK CBAM is set to apply from 1 January 2027 to aluminium, cement, fertiliser, hydrogen and iron/steel (glass and ceramics were dropped after consultation), with liability resting on the UK importer/person responsible for the goods rather than the overseas supplier, subject to a £50,000 registration threshold. Final details depend on the enacting Finance Act and HMRC guidance, which I cannot verify as fully in force.

Sources: primary https://www.legislation.gov.uk/ukpga/2026/11/part/5, primary https://www.legislation.gov.uk/ukpga/2026/11/schedule/17, primary https://www.legislation.gov.uk/uksi/2026/802/made/data.html, primary https://www.legislation.gov.uk/uksi/2026/995/made/data.htm, primary https://www.gov.uk/government/publications/carbon-border-adjustment-mechanism-cbam-policy-summary/carbon-border-adjustment-mechanism-cbam-policy-summary, secondary https://avask.com/blog/uk-cbam/

### [28] United States (seeded)
**Question:** Do we need to change our text opt-out wording before November 25, 2026 under the FCC's new TCPA rule?

Claim type: legal_duty. Sources fully read: 7 (3 primary). Real-user signals found: 1.
Old gate: pass. New gate: pass.

**Short answer (research):** Nothing is mandatory on 25 November 2026. The amended § 64.1200(a)(10) only lets a caller designate one or more of three methods as its exclusive opt-out route, and only if it clearly and conspicuously discloses that method on each call or in each text. A caller that does not designate must keep honouring revocations made by any reasonable means, and the old 31 January 2027 revoke-all date is superseded.

**Why this claim type (classifier):** Test 2: the answer rests on a numbered provision (47 C.F.R. § 64.1200(a)(10)) and leaves the reader in a state (not obliged to change wording unless they choose to designate an exclusive method, otherwise still bound to honour any reasonable revocation), with no filing or produced document required by the rule.

**Model's demand account, verdict asked:**
- Who asks: In-house privacy, marketing-compliance and litigation counsel, and outside counsel, at companies sending autodialed or prerecorded calls or texts to consumers.
- When and why: A compliance lead who has just read 'effective 25 November' and owns the SMS templates would type this, prompted by the hard date, the stale 31 January 2027 project plan and per-message litigation exposure. No practitioner thread or Q&A post was found and the supplied demand signals had nothing on this topic; the law-firm alerts show publisher interest rather than reader demand.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house marketing/privacy counsel and outside TCPA counsel at retailers, banks, healthcare and other SMS-heavy senders routinely re-check opt-out keyword and confirmation-message language whenever an FCC revocation rule deadline approaches, and plaintiff-side TCPA demand letters keep this live. The named date gives them a concrete calendar trigger to search against.
- Premise note: The FCC revocation-of-consent rules I know of took effect April 11, 2025, with the 47 CFR 64.1200(a)(10) 'applies to all messages' requirement waived until April 11, 2026; I am not aware of any November 25, 2026 TCPA compliance date, so the date may be from a later order I cannot verify or may simply be wrong. If no such deadline exists, the question's framing should be corrected to the actual effective dates before publication.

Sources: primary https://www.federalregister.gov/documents/2026/10/26/2026-21821/enhancing-the-ability-of-consumers-to-control-the-robocalls, primary https://www.federalregister.gov/documents/2026/10/26/2026-21820/modernizing-the-ability-of-consumers-to-control-robocalls, primary https://www.law.cornell.edu/uscode/text/47/227, secondary https://www.dlapiper.com/en/insights/publications/2026/10/fcc-tcpa-rule, secondary https://www.mcguirewoods.com/client-resources/alerts/2026/10/the-fccs-new-tcpa-rules-give-businesses-opt-out-control/, secondary https://bassberry.com/news/fcc-replaces-tcpa-revoke-all-rule-new-category-specific-opt-out-rules-for-robocalls-and-robotexts/, secondary https://natlawreview.com/article/no-exit-and-i-do-not-wish-be-contacted-tcpa-class-action-sms-lawsuits-keyword

### [32] United Kingdom (seeded)
**Question:** Should we add a variation clause to our employees' contracts before the fire and rehire ban starts?

Claim type: legal_duty. Sources fully read: 8 (5 primary). Real-user signals found: 5.
Old gate: pass. New gate: pass.

**Short answer (research):** No law requires you to add one; it is a risk decision. The government now plans the fire and rehire protections for March 2027, and a term letting the employer vary pay, hours, pensions or leave without agreement is itself a restricted variation (s.104I(5)(h)), so it can only safely be added by agreement.

**Why this claim type (classifier):** Test 1 does not fire because the answer concerns employers and contracts, not software; Test 2 fires because s.104I(5)(h) is a numbered provision that makes the answer true, and the reader is left in a state (no duty to add a clause, and a unilateral variation term counts as a restricted variation unless agreed) with no document filed or produced because of the provision.

**Model's demand account, verdict asked:**
- Who asks: Employment counsel and HR directors at UK employers with a settled pay-review cycle and legacy contracts with no flexibility clause.
- When and why: They have a change to pay, hours or shifts in mind, and on 22 October 2026 the government moved the ban from January to March 2027; the annual pay-rise letter is a second prompt. No community thread was found, so demand rests on this situation and the firm and press reaction to the delay.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- UK in-house employment counsel and law-firm employment partners advising employers preparing for the Employment Rights Act 2025 provisions making dismissal for refusing a contract variation automatically unfair; the trigger is contract-review and workforce-change planning ahead of the expected 2026 commencement date and the existing Code of Practice on Dismissal and Re-engagement.
- Premise note: There is no outright "ban": the reform makes dismissal for refusing a variation (or to replace with a re-engaged worker on varied terms) automatically unfair subject to a narrow financial-distress exception, with commencement expected around 2026 rather than immediately. I cannot confirm the final statutory wording or commencement regulations, nor whether express flexibility clauses will be effective workarounds given that unilateral variation clauses are construed narrowly and imposed changes may also be caught.

Sources: primary https://www.legislation.gov.uk/ukpga/2025/36, primary https://www.legislation.gov.uk/uksi/2026/559/made, primary https://www.gov.uk/government/publications/implementing-the-plan-to-make-work-pay-and-employment-rights-act/plan-to-make-work-pay-and-employment-rights-act-timeline-update, primary https://www.gov.uk/government/consultations/make-work-pay-revised-code-of-practice-on-dismissal-and-re-engagement, primary https://assets.publishing.service.gov.uk/media/6ad8e0349ea4857e15ab3217/revised-code-of-practice-on-dismissal-and-re-engagement.pdf, secondary https://www.hsfkramer.com/notes/employment/2026-posts/uk-updated-roadmap, secondary https://www.watershed.law/newsflash-fire-and-rehire-ban-delayed-until-march-2027-act-now-to-protect-your-flexibility/, secondary https://www.tlt.com/insights-and-events/insight/fire-and-rehire-reform-delayed-until-march-2027-what-employers-must-do-now

### [34] United States (seeded)
**Question:** Do we have to send Washington employees and contractors a notice that their non-compete is void, and by when?

Claim type: procedure. Sources fully read: 7 (3 primary). Real-user signals found: 1.
Old gate: pass. New gate: pass.

**Short answer (research):** Yes, if you have current or former Washington employees or independent contractors whose non-compete is still within its effective time period: section 4(3) of ESHB 1155 says that by October 1, 2027 the employer must make reasonable efforts to give them written notice that the covenant is void and unenforceable. The ban itself takes effect June 30, 2027.

**Why this claim type (classifier):** Test 2: section 4(3) of ESHB 1155 is a numbered provision, and the reader ends up having sent written notice by a deadline, a document that the provision itself creates, so the tiebreak makes it procedure rather than legal_duty.

**Model's demand account, verdict asked:**
- Who asks: In-house counsel and HR or people-operations leads at companies with Washington-based employees or contractors, and law-firm employment associates advising such companies.
- When and why: Driven by the statutory calendar (ban effective June 30, 2027; notice deadline October 1, 2027). Companies in Q4 are planning 2027 template refreshes, headcount-file clean-up and budget, and must reconstruct records for former employees. Demand is moderate; no practitioner thread was found and none is claimed.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house employment counsel and outside labor/employment lawyers auditing restrictive covenants for employers with Washington-based employees and independent contractors, especially after the 2024 amendments to RCW 49.62 (SB 5935) broadened what counts as a noncompete and after the FTC's set-aside rule left clients confused about notice duties. The trigger is a template/handbook refresh or an acquisition diligence item asking whether existing agreements must be disclaimed in writing.
- Premise note: Washington's statute as I know it requires pre-hire/at-offer written disclosure of noncompete terms and renders non-conforming covenants void, but I am not aware of an affirmative duty to send workers a 'your noncompete is void' notice with a deadline — that obligation came from the FTC rule, which was set aside nationwide in August 2024. I cannot verify any 2025 Washington amendment or agency guidance adding such a notice requirement, so the premise may be conflating the two regimes.

Sources: primary https://lawfilesext.leg.wa.gov/Biennium/2025-26/Htm/Bills/Session%20Laws/House/1155-S.SL.htm, primary https://lawfilesext.leg.wa.gov/biennium/2025-26/Pdf/Bill%20Reports/House/1155-S.E%20HBR%20PL%2026.pdf, primary https://agportal-s3bucket.s3.us-west-2.amazonaws.com/Antitrust/2026NonCompeteFAQ.pdf, secondary https://www.legal500.com/intelligence/united-states/employment-and-hr/washingtons-noncompete-ban-a-practical-guide-to-auditing-and-updating-your-employment-documents-before-the-deadline, secondary https://www.cooley.com/news/insight/2026/2026-06-29-what-employers-should-know-about-washingtons-new-ban-on-noncompete-agreements, secondary https://www.littler.com/news-analysis/asap/washington-bans-all-noncompetes-and-takes-swipe-traps-clawbacks-and-forfeitures, secondary https://www.troutman.com/insights/washingtons-new-noncompete-prohibition-compliance-roadmap-for-employers/

### [37] United States (seeded)
**Question:** Do we have to send notices to current and former employees that their Washington noncompetes are void, and who has to get one?

Claim type: procedure. Sources fully read: 6 (2 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<1). New gate: pass.

**Short answer (research):** Yes. By October 1, 2027, an employer must make reasonable efforts to provide written notice to all current and former employees and independent contractors whose noncompetition covenant is still within its effective time period, stating that it is void and unenforceable. The definition of noncompetition covenant now includes customer no-accept clauses and repay-or-forfeit clauses triggered by working in a lawful trade or business, so the notice list depends on how your documents are classified.

**Why this claim type (classifier):** Test 1 does not fire because the answer describes an employer's obligation, not software; Test 2 fires because a numbered statutory provision requires the employer to provide written notice by a deadline, so the reader ends up having produced and sent a notice that the provision itself creates, which makes it procedure rather than legal_duty.

**Model's demand account, verdict asked:**
- Who asks: In-house employment or HR counsel and outside employment counsel at any company with Washington-based employees or contractors, including multi-state companies using one template and companies with Washington alumni still inside a noncompete period.
- When and why: When refreshing forms before June 30, 2027 and building a mailing list of former staff for the October 1, 2027 notice deadline. The trigger is the fixed calendar. The notes found no community thread or Q&A post, so the case rests on the described reader and the dates.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house employment counsel and law-firm advisers at multistate employers with Washington-based or Washington-remote workers, re-papering restrictive covenants after the 2024 amendments to RCW 49.62 (SB 5935) and the annual indexing of the compensation thresholds. The vacatur of the FTC noncompete rule also prompted employers to ask which state laws still impose affirmative notice duties.
- Premise note: As far as I know Washington's noncompete statute imposes pre-acceptance written disclosure duties and voids noncompetes below the salary thresholds, but contains no requirement to send current and former employees a notice that existing noncompetes are void — that obligation came from the FTC's 2024 rule, which was set aside nationwide. I cannot rule out a post-2024 Washington amendment or agency guidance adding such a notice duty.

Sources: primary https://lawfilesext.leg.wa.gov/Biennium/2025-26/Htm/Bills/Session%20Laws/House/1155-S.SL.htm, primary https://www.atg.wa.gov/labor-and-antitrust, secondary https://www.cooley.com/news/insight/2026/2026-06-29-what-employers-should-know-about-washingtons-new-ban-on-noncompete-agreements, secondary https://www.troutman.com/insights/washingtons-new-noncompete-prohibition-compliance-roadmap-for-employers/, secondary https://www.littler.com/news-analysis/asap/washington-bans-all-noncompetes-and-takes-swipe-traps-clawbacks-and-forfeitures, secondary https://codes.findlaw.com/ca/business-and-professions-code/bpc-sect-16600-1/

### [44] United Kingdom (seeded)
**Question:** Do we have to check every case citation our AI tool gives us before we file?

Claim type: legal_duty. Sources fully read: 5 (1 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<1). New gate: pass.

**Short answer (research):** For anything put before a court or tribunal, yes: the SRA says you should be assured that all named case law authorities are genuine, relevant, have a verifiable citation and advance the arguments made, and the Divisional Court in Ayinde held lawyers have a professional duty to check AI research against authoritative sources. The notice is regulatory guidance rather than a new rule, and the binding duties sit in the SRA Code paragraphs it cites.

**Why this claim type (classifier):** Test 1 does not fire because the answer's subject is the lawyer's duty rather than what the AI tool does; Test 2 fires because the SRA Code paragraphs (not the warning notice alone) make the answer true, and the reader ends in a state (obliged or not to verify, in compliance or in breach) rather than having filed or produced a document the provision itself created.

**Model's demand account, verdict asked:**
- Who asks: Litigation fee-earners and supervising partners at SRA-regulated firms, COLPs, and in-house solicitors using AI for documents going to a court or tribunal.
- When and why: When asked what controls exist after the SRA warning notice of 17 August 2026, Cork v Smith and the Sarker self-report, or before filing an AI-assisted document. The notes found no UK practitioner thread asking this exact question, so demand rests on regulator and court activity.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise yes
- UK litigators, in-house counsel instructing panel firms, and risk/compliance leads rolling out generative AI drafting tools, prompted by the Divisional Court's Hamid ruling in Ayinde v Haringey and Al-Haroun (June 2025), the Judiciary's AI guidance for judicial office holders, and SRA/Bar Council and Law Society warnings about fabricated authorities.
- Premise note: The premise that AI tools can produce fabricated or inaccurate citations and that verification obligations arise under professional conduct duties and the duty to the court is well established in UK guidance and case law; the only open point is the precise scope (every citation versus a risk-based check), which is what the answer must address.

Sources: primary https://www.sra.org.uk/solicitors/guidance/misuse-ai/, secondary https://www.rahmanravelli.co.uk/assets/Uploads/e8f9702c7a/Frederick-Ayinde-R-on-the-application-of-v-The-London-Borough-of-Haringey.pdf, secondary https://websitedc.s3.amazonaws.com/documents/Cork_v._Smith_UK_22_May_2026.pdf, secondary https://www.jmw.co.uk/blog/regulatory-and-disciplinary-proceedings/sra-ai-warning-notice-what-solicitors-and-law-firms-need-to-do-now, secondary https://regulationandcomplianceoffice.co.uk/the-sra-warning-notice-on-misuse-of-ai-what-every-firm-must-do/

### [47] United Kingdom (seeded)
**Question:** What do our subcontractor contracts have to say for right to work checks since 1 October 2026?

Claim type: legal_duty. Sources fully read: 7 (4 primary). Real-user signals found: 0.
Old gate: FAIL (signals 0<1). New gate: pass.

**Short answer (research):** If you are contracted to deliver work or services to a third party and subcontract to another employer, or run an online matching service, you need a written statement before work starts requiring the subcontractor to run prescribed right to work checks, not sub-subcontract without your written consent (passing obligations down), allow your audits, accept enforcement provisions, and cooperate with Secretary of State investigations. The Home Office's final guide says the date test is when the contractual arrangement was entered into (on or after 1 October 2026), not when work continues, though the Code frames the date differently.

**Why this claim type (classifier):** Test 1 does not fire because the answer describes obligations on people and organisations, not software; Test 2 fires because the required contract terms and the 1 October 2026 date test rest on numbered provisions in the statutory scheme and Code, and the tiebreak applies because the written statement is a contract document that the provision requires rather than a document it creates, leaving the reader in a state of compliance or non-compliance, so the type is legal_duty.

**Model's demand account, verdict asked:**
- Who asks: Commercial, procurement and contracts lawyers in businesses that are contracted to deliver work or services and pass part of it to another company, law firms advising them, and platforms matching providers to customers.
- When and why: Since 1 October 2026, when a team with a template subcontract or MSA asks whether a general 'complies with all laws' clause is enough, whether live contracts need amending and whether a freelancer's PSC is caught. Triggers are the commencement date, a client's new right to work schedule, a renewal or new subcontract, and a Home Office audit or penalty exposure at the top of a supply chain. The notes found no direct practitioner thread and inferred this from the situation, the Home Office FAQ and law-firm alerts.

**Blind judge (Opus 5, saw only question + jurisdiction):** demand yes, one decision True, premise unsure
- In-house counsel and employment/immigration advisers in construction, logistics, facilities management, care and delivery businesses that rely on subcontracted or gig labour, who are being told that UK right to work check duties are being extended beyond direct employees to individuals engaged under contracts for services. The trigger is contract repapering and supply-chain compliance programmes ahead of the new regime, plus the current £45k/£60k per-worker civil penalties for illegal working.
- Premise note: The extension of right to work checks to gig-economy, zero-hours and subcontracted workers was announced via the Border Security, Asylum and Immigration Bill, but I cannot confirm that commencement is fixed for 1 October 2026 or the final scope of the duty, which depends on commencement regulations and a revised Home Office Code of Practice. Note also that, as drafted, the statutory excuse attaches to the engager of the individual rather than being discharged by contractual flow-down alone, so contract clauses support but do not replace the check.

Sources: primary https://www.legislation.gov.uk/uksi/2026/700/made, primary https://www.legislation.gov.uk/uksi/2026/683/contents/made, primary https://assets.publishing.service.gov.uk/media/6abe1532943e890cb55e5d97/Code_of_practice_on_preventing_illegal_working_-_Right_to_Work_Scheme_for_employers.pdf, primary https://assets.publishing.service.gov.uk/media/6abd2b2c26660e5f62a7f193/FINAL_-_Employer_s_guide_to_right_to_work_checks.pdf, secondary https://www.lewissilkin.com/insights/2026/09/29/how-the-uks-new-right-to-work-scheme-will-affect-your-commercial-contracts, secondary https://cms.law/en/int/legal-updates/extended-liability-for-right-to-work-checks-the-impact-on-commercial-contracts, secondary https://www.getborderless.co.uk/blog/right-to-work-checks-contractors-october-2026
