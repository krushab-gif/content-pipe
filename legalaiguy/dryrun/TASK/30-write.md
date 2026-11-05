TITLE: Can AI build a damages spreadsheet from invoices and records, and what do you check?
SLUG: can-ai-build-a-damages-spreadsheet-from-invoices-records
META: In federal court, Rule 26(a)(1)(A)(iii) is the rule on a damages computation, and AI can lay out invoice and record figures but a lawyer reads each row.
CELL: TASK / build a damages spreadsheet from invoices and records / any / any
IRYS: on
DEMO: completed
WORDS: 1106

In United States federal court, the rule on a party's damages computation is [federal Rule 26(a)(1)(A)(iii)](https://www.law.cornell.edu/rules/frcp/rule_26), so the question is whether AI can build a damages spreadsheet from invoices and records. AI can lay invoice and record figures out in rows, but a lawyer still has to read each row against the document behind it. Under [federal Rule 37(c)(1)](https://www.law.cornell.edu/rules/frcp/rule_37): "If a party fails to provide information or identify a witness as required by Rule 26(a) or (e), the party is not allowed to use that information or witness to supply evidence on a motion, at a hearing, or at a trial, unless the failure was substantially justified or is harmless."

## What this job checks for

1. **A computation of each category, with the documents behind it.** [Federal Rule 26(a)(1)(A)](https://www.law.cornell.edu/rules/frcp/rule_26) opens: "Except as exempted by Rule 26(a)(1)(B) or as otherwise stipulated or ordered by the court, a party must, without awaiting a discovery request, provide to the other parties:" and its item (iii) reads: "a computation of each category of damages claimed by the disclosing party, who must also make available for inspection and copying as under Rule 34 the documents or other evidentiary material, unless privileged or protected from disclosure, on which each computation is based, including materials bearing on the nature and extent of injuries suffered; and"
2. **A computation that is more than a lump sum.** In its order of 12 October 2023, the federal district court for the Middle District of North Carolina wrote of federal Rule 26(a)(1)(A)(iii): "The computation must be more than a lump sum figure or disclosure of financial documents." ([order](https://www.ncmd.uscourts.gov/sites/ncmd/files/opinions/20cv425_o_10_12.pdf))
3. **Disclosure on what is reasonably available.** [Federal Rule 26(a)(1)(E)](https://www.law.cornell.edu/rules/frcp/rule_26) says: "A party must make its initial disclosures based on the information then reasonably available to it. A party is not excused from making its disclosures because it has not fully investigated the case or because it challenges the sufficiency of another party's disclosures or because another party has not made its disclosures."
4. **Room to revise.** [Federal Rule 26(e)(1)](https://www.law.cornell.edu/rules/frcp/rule_26) is the federal rule on supplementing or correcting a disclosure, so give the spreadsheet a column that names the source document for each figure.
5. **Records that qualify as business records.** [Federal Rule of Evidence 803(6)](https://www.law.cornell.edu/rules/fre/rule_803) follows this lead-in: "The following are not excluded by the rule against hearsay, regardless of whether the declarant is available as a witness:" and its item (6) reads: "A record of an act, event, condition, opinion, or diagnosis if: (A) the record was made at or near the time by, or from information transmitted by, someone with knowledge; (B) the record was kept in the course of a regularly conducted activity of a business, organization, occupation, or calling, whether or not for profit; (C) making the record was a regular practice of that activity; (D) all these conditions are shown by the testimony of the custodian or another qualified witness, or by a certification that complies with Rule 902(11) or (12) or with a statute permitting certification; (E) the opponent does not show that the source of information or the method or circumstances of preparation indicate a lack of trustworthiness."
6. **A spreadsheet offered as a summary of voluminous records.** [Federal Rule of Evidence 1006(a)](https://www.law.cornell.edu/rules/fre/rule_1006) says: "The court may admit as evidence a summary, chart, or calculation offered to prove the content of voluminous admissible writings, recordings, or photographs that cannot be conveniently examined in court, whether or not they have been introduced into evidence." Federal Rule of Evidence 1006(b) says: "The proponent must make the underlying originals or duplicates available for examination or copying, or both, by other parties at a reasonable time and place."
7. **The categories a damages sheet lists.** Instruction 5.2 of the [Ninth Circuit Manual of Model Civil Jury Instructions](http://www.ce9.uscourts.gov/uploads/civil-instructions-8-2026.pdf), a model instruction and not a rule, names these categories in bracketed options: past medical care, future medical care, past lost wages or earnings, future lost wages or earnings, household help and other expenses, and repairs to damaged property.
8. **A but-for comparison for business losses.** The [Federal Judicial Center's reference guide](https://fjc.gov/sites/default/files/2014/12.econ_loss.PDF) by Hall and Lazear, a descriptive guide and not a rule, also covers mitigation and inflation, and describes damages this way: "Damages are the difference between the but-for value and the actual value."
9. **Burden of proof and no speculation.** [Ninth Circuit model jury instruction 5.1](http://www.ce9.uscourts.gov/uploads/civil-instructions-8-2026.pdf), which does not bind courts outside that circuit, says: "The plaintiff [name] has the burden of proving damages by a preponderance of the evidence." and: "Your award must be based upon evidence and not upon speculation, guesswork or conjecture."
10. **Mitigation.** [Ninth Circuit model jury instruction 5.3](http://www.ce9.uscourts.gov/uploads/civil-instructions-8-2026.pdf) says: "The plaintiff [name] has a duty to use reasonable efforts to mitigate damages. To mitigate means to avoid or reduce damages. The defendant [name] has the burden of proving by a preponderance of the evidence: First, that the plaintiff [name] failed to use reasonable efforts to mitigate damages; and Second, the amount by which damages would have been mitigated."
11. **Future losses at present cash value.** In an optional bracketed paragraph, [Ninth Circuit model jury instruction 5.4](http://www.ce9.uscourts.gov/uploads/civil-instructions-8-2026.pdf) says: "[Any award for future economic damages must be for the present cash value of those damages.]"

## What to give the AI

- Give AI (like ChatGPT, Claude or Gemini) the invoices, bills, payroll records and other documents that the damages figures come from, one file for each source document.
- Name the court system and the rule in the instruction: say the case is in United States federal court and that the spreadsheet is the computation under federal Rule 26(a)(1)(A)(iii).
- Ask for one row per invoice or record, grouped by category of damages, with a total for each category. Add a column for the invoice or record number, so each figure can be traced to its page.
- Ask it to show, for each category, the documents behind it, and to say which category has no document, so a gap is visible before the spreadsheet goes anywhere.
- Leave out privileged or client-identifying material unless the tool's terms allow it; a total does not need a client's address or account number.
- Give the date of the event, and the date each record was made, so each record can be placed against the event in time.

## Where it goes wrong

One failure is documented in a federal district court order. In The Intercollegiate Women's Lacrosse Coaches Association v. Corrigan Sports Enterprises, Inc., the federal district court for the Middle District of North Carolina described the spreadsheet offered by the party it calls CSE, in its order of 12 October 2023: "CSE argues that it satisfied Rule 26 by providing a 10-tab spreadsheet of finances that would print to over 250 pages (Doc. 116-27) and a deponent to explain it (Doc. 116-8). Review of the spreadsheet and deposition testimony fails to reveal any place where CSE demonstrates how it arrived at the damages it seeks. In fact, CSE conceded at the hearing on this motion that the spreadsheet was a business document not created to compute damages for this litigation." ([order](https://www.ncmd.uscourts.gov/sites/ncmd/files/opinions/20cv425_o_10_12.pdf))

The same order records when the computation was first offered. The court wrote: "CSE offered a computation for the first time in response to IWLCA's pre-trial motion in limine. (Doc. 174 at 7.) This is plainly inadequate." Its order ends the point with: "Accordingly, the motion to exclude Defendants' damages evidence will be granted." ([order](https://www.ncmd.uscourts.gov/sites/ncmd/files/opinions/20cv425_o_10_12.pdf))

The AI failure on record concerns briefs, not a damages spreadsheet. In Mata v. Avianca, Inc., a federal personal injury case in the Southern District of New York, the court wrote in its sanctions order of 22 June 2023: "Technological advances are commonplace and there is nothing inherently improper about using a reliable artificial intelligence tool for assistance. But existing rules impose a gatekeeping role on attorneys to ensure the accuracy of their filings." It said the respondents "abandoned their responsibilities when they submitted non-existent judicial opinions with fake quotes and citations created by the artificial intelligence tool [the AI tool], then continued to stand by the fake opinions after judicial orders called their existence into question." ([order](https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_4.pdf))

The same court quoted federal Rule of Civil Procedure 11(b) this way: "By presenting to the court a pleading, written motion, or other paper, whether by signing, filing, submitting, or later advocating it, an attorney or unrepresented party certifies that to the best of the person's knowledge, information, and belief, formed after an inquiry reasonable under the circumstances: . . . the claims, defenses, and other legal contentions are warranted by existing law or by a nonfrivolous argument for extending, modifying, or reversing existing law or for establishing new law . . . ." The sanction it ordered: "A penalty of $5,000 is jointly and severally imposed on Respondents and shall be paid into the Registry of this Court within 14 days of this Opinion and Order." ([order](https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_4.pdf))

## How to read the output

1. Look for one row per document, grouped by category, with one total for each category (items 1 and 2).
2. Open each document a row cites and read the figure against the row, keeping in mind the court's words on a lump sum figure in item 2.
3. Find any category with no document behind it and see that it is labelled as such and not folded into a total (items 1 and 9).
4. Read each record's date against the date of the event and against the conditions quoted in item 5.
5. Look for a future-loss line, and see whether it is stated at present cash value (item 11) and whether it allows for mitigation (items 8 and 10).
6. Open any authority the AI cites and read it before it goes into anything filed, as the Mata order above shows.
7. Keep the source column for each figure, so that a later change to one record can be followed through to the total it moves (item 4).
8. If the spreadsheet will be offered as a summary of voluminous records, read it against the text quoted in item 6, and decide before filing which underlying originals or duplicates go with it.

## Drafting it from the file

In [Irys](https://irys.ai), the file you are working from sits in the Matter: one page for the documents, conversations, drafts and tasks of a single case or deal. Open Workbench from the Matter, attach the contract, the invoices or the letter you are answering, and ask for the draft in plain English. Workbench reads the attached files, returns the draft as a file you can download, and shows in its Sources panel where each fact and authority came from. The draft is a starting point, not a finished document: read the clause it relies on, open each authority it links, and read the authorities yourself before you rely on them.

For example, given three text files, the Halloran medical invoices, the Halloran wage records and the Halloran matter notes, ask: "We act for the plaintiff in a federal personal injury case in the United States. Using only the attached files, build a damages spreadsheet with one row per invoice or record, grouped by category of damages, with a total for each category, as the computation for our initial disclosures under Federal Rule of Civil Procedure 26(a)(1)(A)(iii). Apply that rule from your own research, and show for each category which documents support it and which category has none."

The screen shows a file card "Halloran Rule 26 Damages Computation.xlsx" (Spreadsheet, 8.6 KB) with Preview, then a short text answer with numbered citation chips and a References list, and a Sources (6) button. The output was a spreadsheet, not a Word file.

[screenshot: damages-spreadsheet-1] Three Halloran text files attached in the prompt box
[screenshot: damages-spreadsheet-2] Instruction typed in the prompt box
[screenshot: damages-spreadsheet-3] Instruction sent, assistant shows Thinking
[screenshot: damages-spreadsheet-4] Task panel: Running down the record, Task 1 of 3
[screenshot: damages-spreadsheet-5] Spreadsheet file card and short answer with citations
[screenshot: damages-spreadsheet-6] Sources and Citations panel, six citations from five sources
[screenshot: damages-spreadsheet-7] Follow-up about document dates typed in prompt box
[screenshot: damages-spreadsheet-8] Follow-up sent, assistant shows Thinking
[screenshot: damages-spreadsheet-9] Updated file card and answer

## Sources

- Federal Rules of Civil Procedure, Rule 26, https://www.law.cornell.edu/rules/frcp/rule_26 (mirror, accessed 27 October 2026)
- Federal Rules of Civil Procedure, Rule 37, https://www.law.cornell.edu/rules/frcp/rule_37 (mirror, accessed 27 October 2026)
- The Intercollegiate Women's Lacrosse Coaches Association v. Corrigan Sports Enterprises, Inc., No. 1:20-CV-425, Memorandum Order (M.D.N.C., 12 October 2023), https://www.ncmd.uscourts.gov/sites/ncmd/files/opinions/20cv425_o_10_12.pdf (accessed 27 October 2026)
- Federal Rules of Evidence, Rule 803, Exceptions to the rule against hearsay, https://www.law.cornell.edu/rules/fre/rule_803 (mirror, accessed 27 October 2026)
- Federal Rules of Evidence, Rule 1006, Summaries to Prove Content, https://www.law.cornell.edu/rules/fre/rule_1006 (mirror, accessed 27 October 2026)
- Manual of Model Civil Jury Instructions for the District Courts of the Ninth Circuit (2025 Edition, last updated August 2026), http://www.ce9.uscourts.gov/uploads/civil-instructions-8-2026.pdf (accessed 27 October 2026)
- Hall and Lazear, Reference Guide on Estimation of Economic Losses in Damages Awards, Federal Judicial Center, https://fjc.gov/sites/default/files/2014/12.econ_loss.PDF (accessed 27 October 2026)
- Mata v. Avianca, Inc., No. 22-cv-1461 (PKC), Opinion and Order on Sanctions (S.D.N.Y., 22 June 2023), https://storage.courtlistener.com/recap/gov.uscourts.nysd.575368/gov.uscourts.nysd.575368.54.0_4.pdf (mirror, accessed 27 October 2026)

Updated on 27 October 2026
