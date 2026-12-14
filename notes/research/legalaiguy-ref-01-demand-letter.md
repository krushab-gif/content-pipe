# Reference article 01: demand letter (category 1, Irys on)

Written 27 Oct 2026 by Fable from `legalaiguy-ref-01-research.md` (Sonnet research) and the Workbench docs
(`irys-website/docs/workbench/*.mdx`, `drafting-assistant/*.mdx`, `research/cite-check.mdx`). Nothing published.

## Metadata

- title tag: Can AI Draft a Demand Letter, and How Do You Check It? (2026)
- H1: Can AI Draft a Demand Letter, and How Do You Check It?
- meta description: AI will draft a demand letter in a minute. Here is what it gets wrong (invented statutes, wrong figures, threats the rules forbid) and the eight-step check a lawyer runs before it goes out.
- slug: can-ai-draft-a-demand-letter-how-to-check-it
- datePublished / dateModified: 2026-10-27
- schema: Article + FAQPage (6 questions), BreadcrumbList
- cell: artifact = demand letter; angle = can AI draft it and how do you check it; jurisdiction = none (US examples)
- Irys switch: on (capabilities used: Matter-aware drafting, Drafting Assistant tracked changes, Chat tab on own documents, source-linked output)
- words: about 1,700 body plus FAQ

## Process that produced it (becomes the prompt)

1. Cell in: artifact, angle, jurisdiction, Irys switch and the capability rows it may use.
2. Research (Sonnet): six fixed buckets (statutory content rules, ethics rules, evidence rule, documented AI failures, confidentiality, practitioner sources). A fact needs a loaded page; a snippet is not a source; vendor pages skipped; failures listed so the writer cannot invent around them.
3. Write (Fable), template 1: answer in first 100 words; what it must contain (with a statute table); where AI goes wrong; what to give the AI; the check in order; worked example on fictional facts; Irys section (one section, one link, one disclosure line, what the feature does and what the lawyer still does); FAQ 5 to 7; sources; Updated line.
4. Checks: claims guard (check, link, surface, flag; never verify or guarantee); no competitor or vendor names; no em dashes; no sentence with Irys as subject and a negative verb; every statute and case links to the loaded source; anything the research could not load is either absent or stated as unsourced.
5. Metadata block above.

---

# Can AI Draft a Demand Letter, and How Do You Check It?

Yes. Give an AI tool the contract, the invoices and a clear instruction and it will return a usable first draft of a demand letter in under a minute. The draft is the cheap part. The letter earns its fee in the checking: every figure and date against your file, every statute and waiting period against the official text, and the tone against the rules on threats and false statements. Below is what the letter must contain, the four ways AI drafts go wrong, what to feed the tool so most of them never appear, and the check to run before it goes out, with a worked example.

## What a demand letter has to contain

A demand letter sets out who you act for, what happened, why the recipient is liable, exactly what you want (an amount, an act, or a stop), the date by which you want it, and what follows if they do nothing. Its job is to make settlement look cheaper than the fight, and it often becomes an exhibit later, as evidence that your client acted reasonably before suing.

For many claims the content is a matter of judgment. For some it is dictated by statute, and getting it wrong delays or defeats the suit. The ones an AI draft most often misses:

| Claim | What the letter must contain | Wait before suing | If you skip it |
|---|---|---|---|
| Consumer debt collection: FDCPA, [15 U.S.C. 1692g](https://www.law.cornell.edu/uscode/text/15/1692g), and [Regulation F, 12 CFR 1006.34](https://www.consumerfinance.gov/rules-policy/regulations/1006/34/) | Validation information: amount owed, itemised interest, fees, payments and credits, the creditor, and the 30-day dispute right; Model Form B-1 is the safe harbor | Collection stops if the consumer disputes within 30 days | Statutory liability |
| Written warranty: Magnuson-Moss, [15 U.S.C. 2310(e)](https://www.law.cornell.edu/uscode/text/15/2310) | A reasonable opportunity to cure | None fixed | No suit under the Act |
| Texas DTPA, [Bus. & Com. Code 17.505](https://texas.public.law/statutes/tex._bus._and_com._code_section_17.505) | The specific complaint and the amount of economic damages, mental anguish damages and expenses including attorney's fees | 60 days | Suit abates until 60 days after proper notice |
| California CLRA, [Civ. Code 1782](https://california.public.law/codes/ca_civ_code_section_1782) | The specific section 1770 violations and a demand to correct, repair, replace or rectify; certified or registered mail, return receipt requested | 30 days | No damages claim; a timely cure ends it |
| Florida property insurance, [s. 627.70152](http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0600-0699/0627/Sections/0627.70152.html) | The alleged acts or omissions and an itemised presuit settlement demand, filed on the Department's form | 10 business days | Dismissal without prejudice |
| Florida civil theft, [s. 772.11](http://www.leg.state.fl.us/statutes/index.cfm?App_mode=Display_Statute&URL=0700-0799/0772/Sections/0772.11.html) | A written demand for $200 or the treble damage amount | 30 days | Payment in time buys a written release |

Statutes get amended. Check the current text on the official site before relying on any row.

## Where AI drafts go wrong

**1. Invented authority.** The published sanctions are for court filings, but the mechanism is the same in a letter: the tool produces a case name, a statute section or a quotation that does not exist or does not say that. In [Mata v. Avianca](https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0.pdf) (S.D.N.Y. 2023) counsel filed non-existent opinions with fake quotes and paid $5,000. In [Fletcher v. Experian](https://www.ca5.uscourts.gov/opinions/pub/25/25-20086-CV0.pdf) (5th Cir. Feb. 2026) counsel used AI to draft most of a reply brief, did not verify it, and was fined $2,500. In [Glenn v. Absolute Resolutions](https://www.damiencharlotin.com/documents/3288/Mikka_Glenn_v._Absolute_Resolutions_Investments_United_States_09-10-2026.pdf) (M.D. Fla. Oct. 2026) a memorandum carried one non-existent case and one quotation the real case never contained. A [running database](https://www.damiencharlotin.com/hallucinations/) lists 2,217 such decisions worldwide as of 25 October 2026. A demand letter with a fabricated statute goes to opposing counsel, who will look it up, and the letter's leverage dies there.

**2. Wrong numbers and dates.** The amount, the interest rate, the payment term and the deadline tend to come from your prompt rather than from the document, and are then stated with confidence. If the draft says 1.5% monthly interest, that figure has to be in the contract.

**3. Tone that crosses an ethics line.** A draft told to be "firm" will often threaten criminal charges or a bar complaint. [California Rule 3.10](https://www.calbar.ca.gov/Portals/0/documents/rules/Rules-of-Professional-Conduct.pdf) prohibits threatening criminal, administrative or disciplinary charges to obtain an advantage in a civil dispute, and [Texas Rule 4.04(b)](https://legalethicstexas.com/resources/rules/texas-disciplinary-rules-of-professional-conduct/respect-for-rights-of-third-persons/) is to the same effect. The ABA's position in Formal Opinion 92-363, [discussed by the North Carolina State Bar](https://www.ncbar.gov/for-lawyers/ethics-and-governing-rules/ethics-articles/when-may-a-lawyer-threaten-the-other-party-with-criminal-prosecution/), permits a reference to related criminal conduct under narrower conditions, so the answer depends on your state. Other lines a draft can cross: a false statement of material fact or law to a third person ([Rule 4.1](https://dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/transactions-with-persons-other-than-clients/truthfulness-in-statements-to-others)), means with no substantial purpose other than to embarrass, delay or burden ([Rule 4.4(a)](https://dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/transactions-with-persons-other-than-clients/respect-for-rights-of-third-persons)), and a threat to sue when the client has decided not to, which [NYSBA Opinion 1228](https://nysba.org/ethics-opinion-1228/) treats as potential deceit under Rule 8.4(c).

**4. Confidentiality on the way in.** [ABA Formal Opinion 512](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/) (2024) requires the client's informed consent before information relating to the representation goes into a self-learning generative AI tool, and says boilerplate waivers are not enough. Know which kind of tool you are pasting into before you paste.

## What to give the AI

Most of the errors above are input errors. Give the tool:

- The contract, policy or statute-driven notice form, as a file, not a summary.
- The invoices, ledger or damages calculation, as a file.
- The correspondence showing the demand was made before and ignored.
- The client's instruction: the exact remedy, the deadline, and whether suit is authorised.
- The jurisdiction and the governing-law clause.
- Two constraints in the prompt: "take every figure, date and term from the attached documents and cite the page or clause for each" and "cite no case or statute; write [AUTHORITY] where one belongs".

Ask for a facts table first (party, obligation, breach, amount, date, source clause) and only then the letter. A draft built on a checked table is faster to review than a draft you have to reverse-engineer.

## The check, in order

1. **Every figure and date to its source.** Open the clause or invoice the draft relies on. Correct the draft, not the file.
2. **Every [AUTHORITY] slot, and every citation the tool added anyway.** Look the statute up on the official site and the case up in a case-law database. Delete anything you cannot find in sixty seconds.
3. **Statutory content and waiting period.** If the claim is in the table above or a similar state scheme, map each required element to a sentence in the letter, and diary the waiting period.
4. **Delivery.** Certified mail with return receipt where the statute says so; otherwise the method the contract's notice clause names.
5. **Threats.** Remove any reference to criminal, administrative or disciplinary charges unless your state's rule and the facts permit it. Confirm the client has authorised the suit you say you will file.
6. **Statements of fact.** Each one true, and each one you would be comfortable reading aloud at a deposition.
7. **Settlement marking.** Decide whether the letter is a compromise offer. [Federal Rule of Evidence 408](https://www.law.cornell.edu/rules/fre/rule_408) bars compromise offers and statements made in compromise negotiations from proving the validity or amount of a disputed claim, but a bare demand for an admittedly owed sum is outside the rule, and the label at the top of the letter does not decide the question. Write the letter so you are content with either outcome.
8. **Confidentiality.** Confirm the tool's terms and the client's consent before the first upload, not after.

## Worked example (fictional)

Your client, a design studio, is owed $48,500 on a services contract with 30-day payment terms, a late-interest clause at 1% per month, and a fee-shifting clause. Two reminder emails went unanswered.

The AI draft, given the contract and the invoices, produced a serviceable letter with three problems. It stated interest "at 1.5% per month, the maximum permitted by law" (the contract says 1%, and the legal maximum was invented). It cited a state prompt-payment statute that does not apply to private contracts. And it closed with "we will also refer this matter to the district attorney for theft of services", which in several states is a disciplinary violation in itself and in every state is something the client had not asked for.

The corrected letter: interest at the contractual 1% from day 31, with the clause quoted; no statute; a demand for $48,500 plus accrued interest within 14 days, sent by the method the contract names; and a statement that suit will follow with a claim for attorney's fees under the contract, because the client has authorised it. Twenty minutes, most of it reading the contract.

## Doing this in Irys

In [Irys](https://irys.ai), the contract, invoices and emails sit in the Matter, so Workbench drafts the letter from those files, and the Chat tab answers "what does clause 7 say about late payment" with the passage from your own document. In the Drafting Assistant, every edit the AI makes appears as a tracked change you accept or reject, so step 1 is a read of the redline. Where the draft relies on an authority, the output links to it, so you open it rather than search for it. Neither Irys nor any tool does step 2 for you: read the authorities yourself before you rely on them. The lawyer still reads the clause, confirms the statute on the official site, and signs. This site is published by the team behind Irys.

## FAQ

**Is it ethical to use AI to draft a demand letter?**
Yes, within the ordinary rules. ABA Formal Opinion 512 frames it as a competence and confidentiality question: understand the tool, review the output to a degree that fits the task, and get informed consent before client information goes into a self-learning tool.

**Does the client have to be told?**
Where the tool learns from inputs, Opinion 512 says informed consent is required and boilerplate waivers do not suffice. For a closed tool the consent question is narrower, but telling the client is rarely wrong.

**Can the letter threaten criminal charges?**
In California and Texas, not to gain advantage in a civil matter. In states that follow ABA Formal Opinion 92-363, only where the criminal matter is related to the civil claim and the threat is well founded. Check your state's rule before any such sentence survives review.

**Is a demand letter protected by Rule 408?**
Only if it is a compromise offer or a statement in compromise negotiations about a disputed claim. A demand for the full amount of an undisputed debt is not. Treat the letter as something the other side may read to a jury.

**Which demand letters have statutory content rules?**
Debt collection under the FDCPA and Regulation F, Magnuson-Moss warranty claims, Texas DTPA, California CLRA, Florida property-insurance and civil-theft claims, and many other state consumer and notice statutes. Check the claim type before drafting, not after.

**Has anyone been sanctioned for an AI-drafted demand letter?**
The published sanctions decisions to date involve court filings, not letters. The exposure for a letter runs through Rules 4.1 and 8.4(c), and through lost credibility with opposing counsel, which is the thing the letter was for.

## Sources

15 U.S.C. 1692g (LII); 12 CFR 1006.34 (CFPB); 15 U.S.C. 2310 (LII); Tex. Bus. & Com. Code 17.505; Cal. Civ. Code 1782; Fla. Stat. 627.70152 and 772.11 (Florida Legislature); Fed. R. Evid. 408 (LII); California Rules of Professional Conduct, Rules 3.10, 4.1, 8.4 (State Bar of California); Texas Disciplinary Rule 4.04; D.C. Rules 4.1 and 4.4; North Carolina State Bar on ABA Formal Op. 92-363; NYSBA Ethics Op. 1228; Mata v. Avianca, No. 22-cv-1461 (S.D.N.Y. June 22, 2023), ECF 54; Fletcher v. Experian, No. 25-20086 (5th Cir. Feb. 18, 2026); Glenn v. Absolute Resolutions Investments, No. 3:25-cv-198 (M.D. Fla. Oct. 9, 2026); Charlotin, AI Hallucination Cases database (25 Oct 2026); NCBE Bar Examiner on ABA Formal Op. 512 (Fall 2024); Stanford Law School Justice Innovation lab, demand letter report (Sept. 2025); LII Wex, "demand letter".

Updated 27 October 2026.

---

## Writer's notes (not for publication)

- Massachusetts 93A left out: no primary page loaded. Texas and California statutes link to public.law mirrors because the official sites refused the fetch; swap to official links when they load.
- ABA Op. 512 and 92-363 are linked through bar-journal and state-bar pages because americanbar.org returns 403 to fetches; the ABA PDF URL can replace them if a human confirms it.
- No practitioner source on demand-letter technique loaded (all 403 or members-only), so the "what it has to contain" section rests on Wex and the Stanford report plus the statutes.
- Irys section uses four docs-backed capabilities only. Thorough mode and the Word add-in were left out on purpose (not needed for this artifact).
