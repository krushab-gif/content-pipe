
## RESEARCH notes
- Searches used: 17. Fetches used: 10 (plus one local pdftotext read of a PDF the fetch tool saved, which is how the signed act was read in full).
- The pack says "opened in full" but WebFetch returns a small-model extract driven by my prompt, not the page. Only the session law PDF was truly read in full. The pack needs a rule for what counts as "opened in full" with this tool, or the gate count is unenforceable.
- The pack never says what to do when the primary text cross-references a definition in another statute (here 6-1-1701(2), rewritten by a different 2026 act). I listed it under NOT VERIFIED; the WRITE stage has no instruction on how to handle a gap like that in the page.
- "Insurance" is ambiguous: this question is health insurance, a subset. The pack has no guidance on whether a sub-vertical pick (health vs P&C vs life) is fine or counts against weights. Also no stated way to treat a question where a sibling statute (Georgia, Utah) is a separate page.
- Output format has no field for the date the facts were checked, and the "Opened in full?" column has no allowed values; I added a short note in brackets. Also the pack says question under 75 characters but SHORT ANSWER and table rows have no length limit, so mine ran long.
- Pack says 20 searches and 10 fetches, "about"; no instruction on whether a failed or empty fetch (two returned nothing useful) counts against budget. I counted them.

## GATE and WRITE notes
- No selection table exists in the pack for choosing the Irys paragraph; I used JOB TYPE review -> P-REVIEW because the task said so. P-REVIEW talks about "the other side's draft and your last version", which fits a statute-compliance review badly, and the pack says paste it word for word.
- Contradiction: the outline says the title is "never about Irys or AI", but the QUESTION blueprint is built on an AI law and the research question itself contains "AI-assisted". I dropped "AI-assisted" from the title and kept it in CELL.
- Contradiction: "bracket form on first mention" in the AI section (outline 6) versus rules and REVIEW saying the bracket form may appear only once, on first mention in the body. I used it once, in the opening paragraph.
- Unclear: whether the one example sentence is added when the research gives no files, only a MAIN ACTION line. I built the files from MAIN ACTION; the pack should say where "the row" supplies files and task for QUESTION cells. Also the gate says "lookup ids" but QUESTION research has numbered source rows, and "opened in full" is marked Yes for fetch extracts, so the count is not a real test.
- Unclear: the banned word "landscape" and the cited source's own URL and title contain it; and "check" is banned for readers but is in the mandated section heading. Also the quote limit (one short quote) is not in the pack, and META's 155-character cap is hard to meet while compressing two sentences; I counted by script.

## REVIEW notes
- List B bans "landscape" but the required Snell and Wilmer URL contains it; the pack never says URLs are exempt, so a correct draft cannot get PASS.
- P-REVIEW (the only paragraph for JOB TYPE review) talks about "the other side's draft" and "the deal you agreed"; it does not fit a statute-against-policy review, and the pack forbids editing it.
- "Irys section in the first half" has no measure (words, lines, sections); I used word position and found it ambiguous at the midpoint.
- "Why it matters ... Short", "close" and other sections have no numeric length, so the "outside the blueprint's length" check in List A item 6 cannot be run for them.
- Rule 8 is about "verify, confirm or check" but the draft can tell the reader to "read it yourself" as often as it likes; List B only greps the three words. Also List A items 5 (variants) is n.a. and the pack gives no way to say so, and subsection letters are not in the research table format, so letter-level cites cannot be judged.

## Demo
- "Starting from Home creates a new chat" does not hold: /dashboard redirected to the previous chat, and the dashboard composer can sit inside that old chat ("THIS CHAT"). I used "+ New" then "New Chat" and closed the inline old-chat panel, which cleared the attachments, so the three files were uploaded twice (duplicates in the library). The pack should say how to start a clean chat and that attachments are lost on closing the panel.
- The chat URL stays /dashboard until "Open in Workbench" is clicked, so the chat URL cannot be recorded straight after sending.
- The file input is found only by reading the dialog tabpanel with read_page; "find" does not see it.
- Page text includes the whole conversation sidebar, so get_page_text is dominated by chat titles; a page script is needed to read only the answer or the Sources panel. A scripted click on the Sources button did nothing; only a real click opened the panel.
- The Sources panel scrolls only in steps of at most 10 ticks per call, and one entry (4.2) is cut with a "Show more" control; the pack does not say whether to expand it. The answer was text only (no file card), so the Preview rule did not apply.
- Follow-up: the Thinking panel disappeared with no answer text after about 30 seconds; the reload rule in the pack (reload the chat URL) was right and worked, but the pack words it for "Reasoning complete", which did not show here.
- The 150-word and 80-word copies are awkward: citation markers appear as bare digits in page text and tables flatten to cells, and the pack does not say how to render them. The pack's "long dash becomes a comma" also needs a rule for dashes inside reference entries.
- Pack word "Commissioner" is not used by the research (Division of Insurance), and entry 11 in the Sources panel points to a page outside the attached files; the pack's check on "claims about what Irys found" should expect that.

## Write (run 3)
- Capture 2's caption in the transcript names the mode ("Standard mode selected"), which the pack bans on a page; the pack also says to use the caption as given. I cut the mode words from that one caption.
- The selection table gave P-REVIEW and the heading "Checking the other side's draft", which reads oddly over a statute-against-policy review; pasted as instructed.
- The research table does not quote the "must" or "shall" wording of subsections (3) and (4), so I used the table's own words and avoided modal verbs elsewhere; the pack has no rule for a table row that paraphrases.
- Outline item 7 asks for "one to three short sections" under one heading while the Write stage says all headings are level 2; I used level 3 for those sections.
- The Why it matters length (60 to 120 words) and the opening limit (under 80) conflict with fitting both the scope list and the clinician wording, so the quote of the plan-terms review moved into Why it matters.
- The public.law row is marked secondary in the table but the common rules call it a mirror; I marked the Sources bullet "mirror". The swlaw URL contains "landscape" so I did not cite it.
- The title drops "AI-assisted" (title is never about AI) while CELL keeps it; the Irys on-screen sentence cannot name the Sources panel count because ON SCREEN only gives the button.

## Review (run 3)
- List A item 5 (variants) is n.a. for a QUESTION cell and the pack has no way to say so; I left it out of the table.
- Outline item 9 puts `Updated on` after Sources, WRITE says it is the "last line", but the word-count rule counts "to the Updated on line, Sources excluded", which reads as if Updated on comes before Sources. I treated the outline and "last line" as binding (row 6); the pack should say which.
- The transcript's capture 2 caption names the mode ("Standard mode selected"); the common rules ban the mode on a page, and the page cut it. The review cannot call that a fault against the transcript, so I left it out of the table; the pack should say a mode-naming caption is cut or rewritten by the transcript stage.
- The research table paraphrases subsections (3) and (4) in its own words, so "stronger or weaker than its source" can only be judged against the table's paraphrase. For subsections without a quoted "shall", I judged only the (5)(b) quote and the (6) "shall not".
- Rule 9 and the List B grep cover only "verify", "confirm" and "check"; the page repeats "Read ... yourself" in many sentences and List B cannot catch it.
- should_fix says "anything else that should change" but not how to rate a repeated omission across sections; I split by location (opening versus actions), which the pack does not specify.

## Revise (run 3)
- Rows 1 and 3 (must_fix) add the competence qualifier and the plan-terms review to the opening, but the opening is capped under 80 words and the sentence-length should_fix (row 10) wants no sentence over 35 words. Both fit only by splitting the opening into three sentences, cutting the opening's date clause (row 1 allows this), and moving the link into the sentence words so link labels do not eat the budget; the pack does not say whether a link label counts toward WORDS (I counted labels, stripped URLs). The opening ended at 79 words by whitespace count, one word of margin, so a counter that splits on hyphens would call it 80.
- The must_fix rows lengthen "Why it matters" (blueprint 60 to 120 words); to stay inside, I cut the sentence "Subsection (2) reaches a carrier that uses an AI system ... contracts with a person that does" (its content is in the opening) and the approval date "2 June 2026" (a sourced fact no row named). The pack says to cut rather than guess, but does not say what to cut when a must_fix fix pushes a section past its blueprint length.
- Row 6 and the word-count rule conflict in the same way as in the review notes: with `Updated on` after Sources, "opening paragraph to the Updated on line, Sources excluded" needs a reading (I counted all non-Sources text plus the Updated on line).
- Row 5 asks to drop any claim that HB26-1139 uses the C.R.S. 10-16-112 definition, but the heading (which must stay) asks which entities count under the act; I kept the heading and made the body speak only about the existing statute. The pack has no rule for a heading whose question the table cannot answer.
- Row 2 says to "carry the table's full wording" while row 10 caps sentences at 35 words; a sentence with the full (5)(b) wording is 40+ words, so I split into several sentences, each with its own link.
- Row 11's header recount is mine (1,175 by whitespace tokens), not the reviewer's method; the reviewer's 1,059 vs my 1,056 on the draft shows a small counting difference.

## Review 2 (run 3)

- Screenshot captions: the write prompt says each screenshot line carries "its caption" from the transcript, but the DEMO prompt says captions never name the mode. Transcript capture colorado-hb1139-2 reads "Instruction text in prompt box, Standard mode selected". The page (correctly) dropped "Standard mode selected". The pack does not say whether the page may edit a transcript caption, so the review could not treat the difference as a fault or as a pass by rule.
- 80-word opening versus the full (5)(b) wording: the pack requires both an opening under 80 words and no weakening of a rule's qualifiers. The qualifier "competent to evaluate the specific clinical issues, and a review of the plan's terms of coverage" takes about 20 words, so adding any other scope words (such as "contracts with") breaks the cap. The pack does not say which wins, and the review fix had to propose merging sentences.
- P-REVIEW fit: the frozen paragraph and heading ("Checking the other side's draft", "the other side's draft and your last version", "the deal you agreed") do not fit a QUESTION cell whose main action is reviewing the carrier's own policy, notice and vendor contract against a statute. The pack says to use it as is; the review cannot judge fit, only paste fidelity.
- Mirror labelling: the pack says a mirror counts as primary, but the research table marks the public.law row "Secondary (unofficial copy of a statute)". The review followed the page's `mirror` marking in Sources and did not raise it.
- Word counts: the pack counts from the opening to `Updated on`, yet `Updated on` is the last line after Sources. The review read this as "exclude the Sources section, include everything else".

## Research (run 4)
- Fetch tool cannot read PDFs (returns binary); session laws and the fiscal note had to be downloaded and text-extracted with Bash (curl, pdftotext). The pack does not say whether that counts as a fetch or is allowed.
- Budget "about 10 fetches" was impossible here: about 13 searches and about 18 fetches, because several official pages returned 403, 404, 429 or empty and a mandatory primary check (reading the cross-referenced SB24-205 and SB26-189 session laws) needed extra fetches. Unclear whether failed fetches count.
- Session law prints new text in capital letters; the pack does not say whether quotes keep the capitals or are set in normal case. I used normal case and stated it in a note line inside SOURCES, which is not in the RESEARCH format.
- The research format has only Primary or secondary: no category for an official non-law document (a fiscal note). I marked it Secondary (official legislative staff analysis).
- The pack requires quoting full operative sentences, while the system copyright rule allows one short quote per response. Statute text is public law, so I quoted it in full; the pack should say so.
- Format has no field for a rule that is uncertain on its face (here: the act cross-refers to 6-1-1701 (2), which SB26-189 rewrites from 1 January 2027). I put it in NOT VERIFIED, which is for unopened sources. A "LEGAL UNCERTAINTY" line would help WRITE avoid stating the scope too firmly.
- The format has no place to list "what the text does not contain" (no penalty, no filing date). I put it in a source row (1j) so WRITE can cite the absence.
- Sub-rows (1a to 1j) under one source: the table's # column assumes one row per source; I numbered sub-rows to keep chapeau plus conditions together as the pack requires.
- Official site gave different dates for the same event (page: signed June 2; Signed Act file dated 06/03; search results said June 3 and even July 8). Pack has no rule for conflicting dates; I followed the session law's "Approved" line.
- Regulation 10-1-1 text (doi.colorado.gov) is blocked to the fetch tool (403); Cornell mirror shows only the life-insurer version. Primary for health plans could not be opened.

## Gate (run 4)

- The GATE stage prompt says "Read only that block of the blueprint's Gate section" for leader or variant, but the QUESTION Gate section has one block only and no leader/variant split. Treated as KIND: leader, per "every QUESTION cell is its own leader".
- The GATE stage speaks of "lookup ids" and an "L-ids" label, but a QUESTION cell has a research table with a # column and sub-rows (1a to 1j) sharing one URL. Unclear whether 1a to 1j count as separate sources; counted distinct URLs (row 1 once), which does not change the outcome here.
- "Specific" has no counting test (the question "names the rule, the date or the document"); judged by the question text alone, which names HB26-1139 only, no date or document.

## Write (run 4)
- Caption 2 of the transcript says "Standard mode selected"; the pack says drop the mode word and change nothing else, which leaves "Instruction text in prompt box, mode selected". It reads awkwardly and the pack gives no rule for a caption that makes no sense after the drop.
- The word range (900 to 1,400) is tight once the frozen Irys paragraph, the full INSTRUCTION SENT and the on-screen sentences (about 300 words with no source) are counted. The first draft was 1,526 words and I cut a sourced fact (the mirror definition of a private utilization review organization, and the section 1 statement of purpose) to fit. The pack does not say whether the Irys section counts toward the limit or which sourced facts to drop first.
- The opening paragraph limit (under 80 words, quotes excluded) forced me to quote the statute's coverage clauses in full to keep every qualifier. The pack does not say whether a quote may carry most of the sentence.
- Research row 6 gives the SB26-189 effective date as a quote, but the page uses it only for what the definition says; no row says how the two AI system definitions fit together and there is no pack slot for an unresolved legal question. I wrote "Read both texts together before relying on either definition" as a plain action with no source.
- The "Updated on" and WORDS count: I counted from the opening paragraph through the details section and the close, excluding Sources and screenshot lines, plus the Updated on line. URLs inside link markdown are stripped, but the Sources URLs and the "/download" in the session-law URLs contain the word "download", which the "Download anywhere on the page" ban would catch if URLs were not exempt. The pack only exempts URLs in rule 8, not in the REVIEW mechanical list.
- No research row states a consequence for non-compliance, so the opening ends on what the rule requires, as the pack allows.
- The Irys section sits after "What to do now" and before the AI section, which is the first half of the page by position but not by word count.

## Review (run 4)
- 35-word rule: the exemption covers "a sentence that is a source's own words", but the pack does not say what to do with a sentence made of a short lead and a long verbatim quote. I treated those as exempt when 14 words or fewer sit outside the quotes (opening sentence 2, details rows on 10-16-102, SB24-205 and the Troutman quote) and flagged the rest.
- The pack limits a demo to 8 captures, but this transcript has 9 and WRITE puts every capture on a line, so the page carries 9 screenshot lines. Neither review list covers a transcript fault or a count, so there is no row for it.
- "Irys section in the first half": the pack does not say position or word count. The section starts at about 42 percent of the words and ends at about 64 percent, so I did not raise it.
- P-REVIEW and its heading ("Checking the other side's draft", "your last version", "the deal you agreed") do not fit a cell that reviews the carrier's own policy, notice and contract against a statute. The pack has no review rule for this mismatch, so I did not raise it.
- List A 2 says a requirement must not be stated weaker than its source, but not whether a paraphrase of a source clause must carry every qualifier. I made the dropped reviewer-competence condition on the human-review rule must_fix, and the other dropped qualifiers (for the purpose of, sufficient to demonstrate compliance, referendum condition) should_fix.
- "Why it matters" is 119 words with its heading and 116 without; the pack does not say whether a heading counts in a section's length, so I treated the section as inside 60 to 120 either way.
- No rule says whether an action sentence in "What to do now" that carries a link to the act (items 2 and 4) breaks "never cites a source for it"; I did not raise it.

## Revise (run 4)

- The pack gives no length rule for the Sources-excluded total when a row's fix adds words: three must_fix-grade length limits (opening under 80 outside quotes, Why it matters 60 to 120, page 900 to 1,400) all bind at once, and the REVISE prompt only says to cut "a sentence the table does not source or that repeats the opening". Here that meant cutting two sentences in the vendor details paragraph (row 14, cut instead of split because both repeated the opening). It is unclear whether a mixed sentence (own words plus a long quote) counts in full or only outside the quotes for the 35-word rule; the first review flagged one mixed sentence but not another, so the opening was split into short sentences to be safe.
- Row 1 offers "quote (5)(b)" or "cut the paraphrase"; quoting it a second time repeated the opening and pushed the page over 1,400, so the paraphrase was cut and item 2 now points to subsection (5)(b). Row 15 asked for a statement that the regulation text was not opened; the pack's rule 7 bans sentences about what a page does not cover, so that clause is a possible conflict.

## Review 2 (run 4)
- Disclosure ban versus the second-review instruction to flag unopened sources: rule 7 bans a sentence about what a page does not cover, yet first-review row 15 told REVISE to state that the regulation text was not opened. REVISE followed the row and created a List B fault. The pack does not say which wins; I treated the clause as a disclosure (must_fix) because the rule is explicit.
- Dropped qualifiers in a question or action sentence: List A 2 covers a requirement stated weaker than its source, but not whether a vendor question built from the rule ("ask which denials can be issued without human review and approval by a licensed clinician...") counts as stating the rule. I treated it as stating the rule, because the same dropped competence clause was must_fix in the first review. The first review's own Fix for row 16 prescribed that wording, so the review fix and the review rule conflict.
- 35-word rule on mixed sentences (own lead plus long quote): still no rule. I kept the first review's convention (exempt at 14 words or fewer outside the quotes), which exempts opening sentences 3 and 4 and the 10-16-102 and SB24-205 detail sentences.
- Length limits bind together: the page is at 1,393 words (1,397 with the Updated on line, under 1,400), the opening is at 78 of 80 words outside quotes and Why it matters is at 116 to 119 of 120, so almost every should_fix Fix that adds words needs an offsetting cut. The pack gives REVISE no priority among these limits.
- Time-sensitive facts: the common rules say to date them in words ("as of 27 October 2026") but neither review list tests it. The ninety-day referendum window has already closed on the page date (research NOT VERIFIED 3 says whether a petition was filed is unknown), and the pack has no way to say so without a disclosure line.
- The transcript has 9 captures (pack maximum 8) and WRITE puts all 9 on the page; no review row covers a transcript fault. P-REVIEW and the heading "Checking the other side's draft" still do not fit a cell that reviews the carrier's own documents. "Irys section in the first half": the section starts at about 44 percent of the words, so I did not raise it.
