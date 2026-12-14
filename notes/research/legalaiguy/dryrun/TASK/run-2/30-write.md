TITLE: Can AI build a damages spreadsheet, and what do you check?
SLUG: can-ai-build-a-damages-spreadsheet
META: In federal court, Rule 26(a)(1)(A)(iii) covers a computation of each damages category. AI can draft the sheet, but a lawyer ties each line to a document.
CELL: TASK / build a damages spreadsheet from invoices and records / any / any
IRYS: on
DEMO: blocked
WORDS: 1380

In United States federal court, [Rule 26(a)(1)(A)(iii)](https://www.law.cornell.edu/rules/frcp/rule_26) covers a computation of each category of damages claimed, and the party must also make the documents behind it available, unless privileged or protected. AI can draft that spreadsheet, but a lawyer still has to tie each line to a document and rebuild the totals. A party that fails to disclose [is not allowed to use that information](https://www.law.cornell.edu/rules/frcp/rule_37) to supply evidence, unless the failure was substantially justified or is harmless.

## What this job checks for

1. **Medical bills.** California's court self-help guide for personal injury lists medical bills first among damages, and says some damages "are easy to prove with bills", [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
2. **Lost wages.** The same guide lists lost wages as its own category, so the sheet needs a separate total for it, [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
3. **Ongoing treatment.** The guide lists ongoing treatment apart from medical bills, so keep it in its own category, [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
4. **Emotional harm.** The guide says damages like emotional distress are "harder to measure the value of", so no invoice supports this figure, [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
5. **Future problems from the injury.** The guide lists these as a category of damages, [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
6. **A computation for each category.** Federal Rule 26(a)(1)(A)(iii) speaks of "a computation of each category of damages claimed", not one blended total, [source](https://www.law.cornell.edu/rules/frcp/rule_26).
7. **The documents behind each computation.** The same rule says the disclosing party must also make available for inspection and copying the documents on which each computation is based, "unless privileged or protected from disclosure", [source](https://www.law.cornell.edu/rules/frcp/rule_26).
8. **Records that qualify as business records.** Federal Rule of Evidence 803(6) lists conditions, among them that the record was made at or near the time by someone with knowledge and kept in the course of a regularly conducted activity, [source](https://www.law.cornell.edu/rules/fre/rule_803).
9. **Cause of the business loss.** A New York State Bar Association article of 26 May 2023, stating New York law, describes a test of certainty that the damages were caused by the breach, [source](https://nysba.org/limitations-on-the-recovery-of-lost-profits/).
10. **Reasonable certainty.** The same article says the loss must be capable of proof with reasonable certainty and not be "merely speculative, possible or imaginary", [source](https://nysba.org/limitations-on-the-recovery-of-lost-profits/).
11. **Within the parties' contemplation.** The article's third test is that the damages were fairly within the contemplation of the parties to the contract when it was made, [source](https://nysba.org/limitations-on-the-recovery-of-lost-profits/).
12. **Reliable data, not projections.** The article reports that courts will not rely on a party's internal financial projections as a stable foundation for a reasonable estimate of general lost profits if not based on reliable data, [source](https://nysba.org/limitations-on-the-recovery-of-lost-profits/).

## What to give the AI

- Give AI (like ChatGPT, Claude or Gemini) each source file on its own: the invoices, the medical bills, the pay records and the facts memo. Each figure can then be traced to one document.
- Name the damages categories you claim and ask for one total for each. The federal rule speaks of "a computation of each category of damages claimed", [source](https://www.law.cornell.edu/rules/frcp/rule_26).
- Ask for one row per charge, with the document name and page on the row. Tell it to leave a cell empty where the files say nothing, and never to estimate.
- For a business loss, give it the financial records themselves rather than internal projections. A New York State Bar Association article reports that courts will not rely on projections that are not based on reliable data, [source](https://nysba.org/limitations-on-the-recovery-of-lost-profits/).
- Leave out privileged or client-identifying material unless the tool's terms allow it, and strip names and account numbers the computation does not need.

## Where it goes wrong

In *Mata v. Avianca*, the Southern District of New York wrote on 22 June 2023 that there is "nothing inherently improper about using a reliable artificial intelligence tool for assistance", but that existing rules "impose a gatekeeping role on attorneys". The respondents had submitted non-existent judicial opinions with fake quotes and citations created by an AI tool, and the court imposed a $5,000 penalty, jointly and severally, payable within 14 days, [source](https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_1.pdf).

Judge Baylson's standing order in the Eastern District of Pennsylvania, dated 6 June 2023, covers any complaint, answer, motion, brief or other paper filed in his cases. An attorney who has used AI in preparing it MUST disclose, in a clear and plain factual statement, that AI has been used in any way, and CERTIFY that each citation to the law or the record is accurate, [source](https://www.paed.uscourts.gov/sites/paed/files/documents/procedures/Standing%20Order%20Re%20Artificial%20Intelligence%206.6.pdf).

Under federal Rule 37(c)(1), a party that fails to provide information as required by Rule 26(a) or (e) is not allowed to use it to supply evidence on a motion, at a hearing, or at a trial, unless the failure was substantially justified or is harmless. The court may also order payment of reasonable expenses, including attorney's fees, and may impose other appropriate sanctions, [source](https://www.law.cornell.edu/rules/frcp/rule_37).

The sanctions order and the standing order concern citations in filings. The sources for this page include no order on AI errors in damages arithmetic, so the totals are yours to rebuild by hand.

## How to read the output

1. Look for a source document on every row. A summary, chart or calculation offered under Federal Rule of Evidence 1006 to prove the content of voluminous records brings a duty: the proponent must make the underlying originals or duplicates available for examination or copying, or both, by other parties at a reasonable time and place, [source](https://www.law.cornell.edu/rules/fre/rule_1006).
2. Match the totals to the categories in the list above, one total for each category (items 1 to 6).
3. Re-add each category from its rows yourself.
4. Open the bill or pay record behind a row and compare the amount and the date. For a record you will offer as a business record, Rule 803(6) also lists who can show the conditions are met: the custodian or another qualified witness, or a certification, [source](https://www.law.cornell.edu/rules/fre/rule_803).
5. Look at the categories with no bill behind them, such as emotional harm and future problems. Any figure there is yours, with its basis written beside it, since the court guide calls such damages harder to measure, [source](https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury).
6. For a business loss, set the records behind each figure against the tests in items 9 to 11.
7. Open each case, rule or order the AI cites and read it yourself. In *Mata*, the court said existing rules impose a gatekeeping role on attorneys, [source](https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_1.pdf).
8. Add new bills and pay records as they arrive and re-run the totals: a party who has made a Rule 26(a) disclosure must supplement or correct its disclosure or response, [source](https://www.law.cornell.edu/rules/frcp/rule_26).

## Drafting it from the file

In [Irys](https://irys.ai), the file you are working from sits in the Matter: one page for the documents, conversations, drafts and tasks of a single case or deal. Open Workbench from the Matter, attach the contract, the invoices or the letter you are answering, and ask for the draft in plain English. Workbench reads the attached files, returns the draft as a Word document you can download, and shows in its Sources panel where each fact and authority came from. The draft is a starting point, not a finished document: read the clause it relies on, open each authority it links, and read the authorities yourself before you rely on them.

For example, given the invoices, medical bills, pay records and facts memo for a personal injury claim, ask: "Build a damages spreadsheet for a personal injury claim from the attached invoices, medical bills, pay records and facts memo, with one row per charge, the source document named on each row, and a total for each category of damages."

## Sources

- Personal Injury, California Courts Self-Help Guide, https://selfhelp.courts.ca.gov/civil-lawsuit/personal-injury (accessed 27 October 2026)
- Limitations on the Recovery of Lost Profits, Christopher E. Vatter and Laurel R. Kretzing, New York State Bar Association, https://nysba.org/limitations-on-the-recovery-of-lost-profits/ (accessed 27 October 2026)
- Fed. R. Civ. P. 26, Cornell Legal Information Institute (mirror), https://www.law.cornell.edu/rules/frcp/rule_26 (accessed 27 October 2026)
- Fed. R. Civ. P. 37, Cornell Legal Information Institute (mirror), https://www.law.cornell.edu/rules/frcp/rule_37 (accessed 27 October 2026)
- Fed. R. Evid. 803, Cornell Legal Information Institute (mirror), https://www.law.cornell.edu/rules/fre/rule_803 (accessed 27 October 2026)
- Fed. R. Evid. 1006, Cornell Legal Information Institute (mirror), https://www.law.cornell.edu/rules/fre/rule_1006 (accessed 27 October 2026)
- Mata v. Avianca, Inc., Opinion and Order on Sanctions, S.D.N.Y., 22 June 2023, https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_1.pdf (accessed 27 October 2026)
- Standing Order Re: Artificial Intelligence ("AI") in Cases Assigned to Judge Baylson, E.D. Pa., 6 June 2023, https://www.paed.uscourts.gov/sites/paed/files/documents/procedures/Standing%20Order%20Re%20Artificial%20Intelligence%206.6.pdf (accessed 27 October 2026)

Updated on 27 October 2026
