
## LOOKUP notes
- Searches used: 5 of 12. Fetches used: 10 of 10 (4 of them returned nothing usable: leginfo 403, public.law 404, justia 403, uscourts.gov redirect).
- Unclear: the pack fixes "five lookups" but the leader runs them at federal and one state, so the output has ten lookups while the table format shows only L1 to L5. I used ids L1-F and L1-CA. The format should say how to number them.
- Unclear: the 10-fetch budget cannot cover ten lookups when the first-choice primary sites block fetches (leginfo and justia returned 403). The pack says try one mirror, but not what a failed mirror costs against the budget; I burned three fetches on 425.10 alone.
- Unclear: the "Found" column allows "yes / no / mirror" but does not say whether a mirror like Cornell LII counts as primary when it is the first source tried. I marked Cornell as mirror, which is arguably wrong since federal rules text is reproduced exactly. FindLaw is also not in the pack's mirror list.
- Missing: no rule for a page that returns a summary, not verbatim text (the fetch tool answers through a small model). The pack says quote exactly, but a fetch cannot always deliver that, and a rule needs a way to flag it.
- Missing: the leader's "Same as leader?" column has no value for leaders; I wrote n.a., and the pack does not say so. Also L3 (timing) and the federal L5 sample ended up unopened, which may wrongly push a leader to NOT READY at the gate when L5-CA exists but only at state level.

## GATE and WRITE notes

- The Leader PASS rule says L5 must be an official, bar or legal-aid sample, but not whether it must be at the same level as L1/L2 or for the same document type: here the sample was a California personal injury form, the rule was federal, and the pack gave no way to say whether that is a PASS or a person's call.
- The WRITE stage says to add the example instruction "if the row gives you files and a task", and the task gave none, so I omitted it with no rule for what the Irys section looks like then (heading plus paragraph only). Also the outline step 5 says first AI mention goes in "What to give the AI", while the write prompt says first mention in the body, and the opening paragraph comes earlier: I used the bracket form in the opening.
- Word-count rule is ambiguous: 1,200 to 1,600 words for the page, but nothing says whether URLs, the table pipes and the Sources list count. My page is 1,583 by plain wc and about 1,550 with link URLs stripped.
- The skeleton format `**Paragraph n, <label>.**` fits a letter, not a complaint with a caption and an enclosure (summons) that are not paragraphs, and a leader with federal plus one state has no rule for whether the skeleton shows both or one; "6 to 10 lines" forced a mixed federal/California skeleton. The outline also says the table is 3 to 8 rows "from L1 and L2" but L4 facts (caption) belong there too.
- The rule against telling the reader to verify, confirm or check more than once collides with the mandatory heading "What to check in the draft" and 5 to 8 checks, and with the "read the authority" check the blueprint itself asks for; I avoided the words in bodies and used "look for", "compare", "open and read". No rule says how to handle a lookup table whose own notes say a lookup was only not opened (L3-CA, L5-F) or a mirror outside the mirror list (FindLaw).

## REVIEW notes
- List B bans "verify", "confirm" and "check" to the reader more than once, but the blueprint's own title pattern ("how do you check it?") and mandatory heading "What to check in the draft" contain "check"; the grep hits only those two, and the pack does not say they are exempt.
- No severity guidance for a table row that gets facts only from a heading (the table lists the heading of Rule 8(d)(1) but not its text), or for a lookup the table itself says was not opened (L3-CA, L5-F); I treated pages built on them as must_fix on List A1 by judgment.
- "Disclosure line" in common rule 6 is undefined; I counted a sentence explaining that sources were read through mirrors as one, but a pack reader could equally call it allowed process honesty.
- The blueprint says every cited URL goes in Sources, but the pasted Irys paragraph links irys.ai and the Sources stage never lists it; the pack is silent, so I raised it as should_fix.
- Sentence length is measured how? I stripped link URLs and counted label words; a count with URLs, or one that treats table cells as sentences, would differ. Also the pack says no rewriting, yet the Fix column asks for a fix, so I kept fixes to one clause each.

## Demo
- The pack says planted issues all come from the lookup table, but the table has no date rule, so the "inconsistent date" issues (14 versus 24 April; 9 versus 15 July) could not be tied to a lookup id. The pack lists "an inconsistent date" as an example issue without saying where its source would be.
- Lookup row L4-CA gives a $10,000 limited-civil designation (rule last amended 2017); Irys's complaint and its Sources panel (CCP section 85) use $35,000. The pack has no step for noticing that a lookup row is stale when the demo contradicts it.
- The pack says the Preview shows what the file holds and "only text read this way can be quoted", but the Preview is a Word viewer in a cross-origin frame (view.officeapps.live.com), so page text and page scripts cannot read it; it can only be read from screenshots, which are slow (scroll ticks vary) and push past the 60-action budget. Nothing says how to quote it.
- The pack says the reload fix applies when "Reasoning complete" shows with no answer; this happened for both the main answer and the follow-up, and the first inline "THIS CHAT" panel on the dashboard never shows the answer, so the pack could say to reload as the normal path.
- The Sources panel has two tabs (Inline, All sources), labels statutes as "Case Law", and counts a source per entry (6 citations from 6 sources). The pack describes only "Sources (N)" and "scroll until every entry has been read"; the panel's own count line and tab names are not in the format.
- get_page_text on the dashboard and chat pages returns the whole sidebar (hundreds of thousands of characters on the dashboard); the pack does not warn about it or say to limit the read, and the answer text sits at the end of the chat page output.
- The ANSWER field says to copy the first 150 words with a References list in full, but the page text puts citation markers in a separate chip and the answer's own markers ([1], [2], [R1], [R2]) do not match the panel's numbering 1 to 6; the pack does not say which numbering to keep.
- Counts: the 60-action budget was exceeded (about 80) because of Preview scrolling and the reload; the "waiting apart" clause covers waits only, not scroll steps.

## Write (run 3)
- Leader length 1,200 to 1,600 words was reachable only by cutting; the table has no L5-F, no L3-CA and no verbatim 2.111 text, so section 4 (6 to 10 lines "from L2 and L5") had to lean on L2 and L4 lines, with L5-CA yielding one line only. The pack does not say L4 may feed the skeleton.
- Rule 9 allows one "verify/confirm/check" body sentence "the last sentence of the Irys paragraph", but P-DRAFT contains none of those words (it says "read"); the pack's rule and the paragraph disagree, so I used none.
- The on-screen sentences: the ON SCREEN line includes a timing ("2:05") and button names ("Add to Matter", "Open in Drafting"), which "Never on a page" bans; I dropped them. The pack does not say which wins.
- The demo shows "Amount demanded exceeds $35,000" while L4-CA says $10,000 for a limited civil designation; I omitted the figure ("the figure the rule sets") because I may not resolve it from outside the table.
- Rule 8(a) lead-in words ("must contain") are not in the table, so the page quotes only items (1) to (3) and says "asks for"; the pack does not say how to state a rule whose strength word is missing from the table.
- The mirror marker: the pack says mark a mirror, but the Sources format `Title, URL (accessed <date>)` has no slot, so I put "(mirror, accessed ...)". Cornell and FindLaw are not on the pack's mirror list.
- Opening paragraph: fitting jurisdiction, rule, answer, consequence and "as of" date in under 80 words forced the consequence to be a service deadline (Rule 4(m)), not a pleading-content consequence, because the table gives no consequence for defective contents.
- Section "shape of the filing" template says "letter"; I used "filing" as the blueprint allows.

## Review (run 3)
- The REVIEW prompt says to check "a form-level fact stated for all documents" but does not say whether a mixed skeleton (first-page rule items plus an official form for one claim type) is acceptable; I treated PLD-PI-001 as a fault in the skeleton.
- The pack's write rules and its "Never on a page" list collide on captions: the transcript caption "instruction typed in Standard mode" contains a banned mode name. The pack does not say which wins; I logged it as should_fix.
- A statement such as "a federal rule does not bind a California state court" is required in spirit by the write prompt but is in no table row. The pack does not say whether the writer may state it uncited; I treated it as a fact not in the table.
- The table lacks the lead-in words of Rule 8(a), so "asks for" cannot be judged as stronger or weaker. The pack does not say whether the reviewer reads the real rule or only the table; I read only the table and logged it as should_fix.
- "A sentence about this page itself" (disclosure) is not defined for table lead-ins such as "The first five rows are federal"; I logged these as should_fix, not must_fix.
- Sentence length: unclear whether a table cell or a skeleton line counts as one sentence; I counted quoted text inside them.
- Word count: the pack's WORDS definition does not say whether table pipes, bullet marks and heading markers count; I counted tokens with a letter or digit.

## Revise (run 3)

- Review row 19 asks a person to decide between rewording the transcript caption and dropping the mode name, because the pack's "Never on a page" list bans Quick / Standard / Thorough while WRITE says screenshot captions come word for word from the transcript. REVISE says never touch screenshot lines unless a row names them, but gives no way to act on a row whose fix is "a person decides". I left the line as it was and listed row 19 under NOT APPLIED. The pack should say what REVISE does with a row addressed to a person.
- The pack's example-sentence pattern ends with a full stop after the closing quote, which yields `require.".` when the instruction itself ends in a full stop. Row 20 required it, so I applied it, but the result looks like a typo; the pack should say whether a doubled stop is wanted.
- Row 21 and the WRITE rule for the opening paragraph conflict when the only consequence in the lookup table (Rule 4(m), service) is about service, not contents. The 80-word cap leaves no room to state the table's good-cause sentence as well. I used the review's alternative (what the rule requires about contents); the pack should say which wins.
- Rows 11 and 17 depend on a rule lead-in ("shall", "must") the lookup table does not hold; REVISE forbids adding it. I used the neutral verb "lists". The pack could say that LOOKUP must capture a rule's lead-in words.
- WORDS: the common rules do not say how to count tokens like `|`, `---`, `##` or `**Paragraph`. I counted whitespace-separated tokens containing a letter or digit, with link URLs stripped. Cutting and adding rows left the total within 40 words of the 1,600 ceiling, so a different counting method could cross it.
- Row 17 (add a plain reading to every table row) adds length to a page already near the blueprint's ceiling; the pack gives no order of priority between a should_fix row and the length limit. I trimmed three readings to stay inside it.

## Review 2 (run 3)
- The REVIEW prompt lists no home for the "Never on a page" list (mode names Quick / Standard / Thorough in a screenshot caption). Neither List A nor List B names it, so I filed it as should_fix; the pack does not say whether a mode name in a copied caption is a must_fix. Because a second FIX with any must_fix ends the cell, the choice changes the outcome.
- The pack does not say how far a "federal rule stated as if it bound a state court" reaches: whether a federal quote in a numbered check or a standalone paragraph, with the scope given only in a neighbouring sentence, needs its own "federal" label. I filed an unlabelled check item in a mixed federal and California list as must_fix and an unlabelled paragraph that directly follows a labelled one as should_fix.
- The WORDS definition still does not say whether table pipes, `---` rules and heading marks count. The page is 1,570 words counting only tokens with a letter or digit and 1,619 counting every whitespace token, so the 1,600 ceiling can be read either way.
- The skeleton instruction ("one line per paragraph of the document, what it states and why") does not fit a rule whose L4 source lists first-page elements and not complaint paragraphs. The pack does not say whether first-page elements may stand as skeleton "paragraphs".
- A "What it means" cell that restates a "shall" as a plain statement ("the amount is stated") is not covered by List A item 2 (strength change) or by any B item; I filed it as should_fix.

## Lookup (run 4)

- Unclear: the pack gives no row-id scheme for a two-level leader; I used L1-F, L1-CA and so on, and repeated ids for several rows.
- Unclear: a quote cannot be exact when the fetch tool returns a model-processed rendering (it truncated items of rule 2.111 and its wording of CCP 425.10(b) differs from a search snippet); the pack has no rule for flagging this, so I flagged it in NOTES.
- Hard: the budget of 14 fetches cannot cover five lookups at two levels plus a failure case at each level; SUM-100, CCP 583.210, JS 44 and a California failure case went unopened.
- Hard: the "documented failure" seed found a federal case, but California court pages (leginfo, Justia, tentative-ruling pages) returned 403 or 404, and the one opened ruling overruled the demurrer.
- Unclear: "Same as leader?" is n.a. for a leader, and no rule says whether the federal and California rows count as separate lookups against the budget.

## Gate (run 4)

- Unclear, no effect on the verdict: the leader gate says "at any level" for L1 or L2 but does not say whether the L5 sample must match a level or the leader's example state. I counted any official sample (L5-CA and L5-F both qualify, so the answer is the same either way).
- Unclear, no effect on the verdict: the pack does not say how to treat a row that carries a "recheck before quoting" note (L2-CA). I counted it as found and primary-mirror, since the gate says count, do not judge.

## Write (run 4)
- The "bracket form at first body mention" rule and the opening paragraph: I kept the opening on plain AI because the pack ties the bracket form to the AI section (the "What to give the AI" bullets); a reader could ask whether the opening is the first body mention.
- The caption "instruction typed in Standard mode" becomes "instruction typed in mode" when only the banned word is dropped; the pack says change nothing else, so the leftover "in mode" stays and reads oddly. No rule says to drop the dangling phrase.
- The lookup row for CCP 425.10(b) carries a note to recheck its wording; the pack has no rule for a row the table itself flags as unsure. I quoted only "the amount demanded shall not be stated" and left out the part about section 422.30 and Government Code section 70613.
- The skeleton format "Paragraph n, label" does not fit the California cover sheet (CM-010) or federal rules that are not a paragraph of the document; I used labelled lines anyway and put the two official sample forms in one lead-in, since neither is a paragraph.
- Leader length 1,200 to 1,600 words was only reachable by dropping sourced rows (Rule 8(d)(1) as its own row, Rule 4(c)(1), the Rule 2.111 nature-of-paper item as its own line, a signature check), and the opening paragraph at 80 words net could not hold Rule 4(m)'s foreign-service exceptions, only "with listed exceptions".
- Rule 9 allows one "check" body sentence in the Irys paragraph, but P-DRAFT has none of those words, so the page uses "look for", "compare", "open and read"; the pack's rule and P-DRAFT still disagree.
- Counting: list markers such as "1." contain a digit, so the "token with a letter or a digit" rule counts them while the same rule says list markers do not count; I excluded them.
- No federal L4 (format) or L3 documented-failure row for California exists in the table, so the page says nothing on federal font or line rules and cites no California failure case.

## Review (run 4)

- Pack conflict: P-DRAFT (frozen, pasted word for word) contains the lowercase verb "download" ("returns the draft as a file you can download"), while List B bans "Download" anywhere on the page. I read List B as the button name and did not flag it; the pack should say so.
- The pack does not say how the 35-word rule treats a sentence that mixes the writer's framing with quoted source words (opening sentence 1 is 59 words, 28 of them unquoted). I counted unquoted words only and flagged a sentence only where those exceeded 35.
- "Stands on its own" is a WRITE rule, not a List A test. I treated an opening paragraph that points to things it does not state ("with listed exceptions") as should_fix.
- Dropping a qualifier from a must/shall sentence is not named as its own List A item; I filed it under A2 (stronger than source). Whether a partial quote that cuts a qualifier or an exception-list item counts as must_fix is a judgment call. The pack should say.
- The cell line in the task ("personal injury, business / CA") does not match the leader pattern `<document> / any / any`; the draft's CELL line says "any / any". I did not flag it.
- The WRITE rule drops "Standard" from a caption and changes nothing else, leaving "instruction typed in mode". The page follows the rule; the pack could allow a repair.
- WORDS: header says 1587; my count by the pack's rule is 1594, 6 under the 1,600 ceiling. The pack gives no tolerance for a header count that differs.

## Revise (run 4)

- Length ceiling vs the fixes: rows 1 to 12 added about 180 words, taking a 1,594-word page to about 1,770, over the 1,600 ceiling. The REVISE rule says to cut a sentence the table does not source or that repeats the opening, but the page had only a few of those. I cut two unsourced "What to give the AI" bullets (down to the 4 minimum), two unsourced or repeated checks (down to the 5 minimum), the second sentence of check 2, the Rule 4(m) good-cause repeat in section 3, and the table row "Federal: the claim", which repeats the opening's first quote word for word. The pack does not say whether cutting a table row that repeats the opening counts as cutting "a sourced requirement"; I judged it did not.
- Rows 1, 2 and 7 pull against each other: row 2 wants the full Rule 4(m) quote in section 3, row 1 wants the qualifier quoted in the opening, row 7 wants two sentences of 35 words or fewer. A full quote in the opening cannot meet row 7, so the opening carries only the quoted qualifier and a paraphrase, and the full quote stays in section 3. The pack does not say whether a sentence that is mostly a long quote with a short lead-in is "a source's own words" for the 35-word rule.
- Row 9 (and row 10) say to use the source's words "shall be stated" and "shall not be stated"; applying row 9 literally leaves check 4 without the trigger "If the recovery of money or damages is demanded", which is a qualifier the pack's rule 2 says not to drop. I applied it as written and did not add the trigger, to avoid going past the row.
- Row 13 is an owner decision, so not applied, but the quoted 425.10(b) wording stays in the table, a bullet and a check; the pack has no way to hold a row's text out of the page while a person decides.
- WORDS: my count by the pack's rule is 1,588 (the header says 1,588); the original header said 1,587 and my count of it was 1,594, so my counting method is about 6 words above the writer's, which is within the pack's silence on tolerance.

## Review 2 (run 4)

- The 35-word exemption covers "a sentence that is a source's own words". A sentence that mixes a long quotation with the page's own words (the opening's first sentence, table row 1, the Rule 4(m) bullet) is neither clearly exempt nor clearly over. Treated as not exempt, should_fix only.
- List B bans "Download" anywhere on the page, but the frozen P-DRAFT paragraph contains "download" (lowercase, the verb). Treated as not a hit because the paragraph is pasted and the list names the button.
- List A item 2 names only swapped must/may/shall and form-level facts. Dropping an exception the source attaches to a duty (the Rule 4(m) good-cause sentence in the bullet, the condition on "the amount demanded shall be stated" in check 3) is not named, but was read as "stronger than its source" and marked must_fix.
- "Not counting words quoted from a source" for the opening: counted words inside quotation marks as quoted and link labels as the page's own words (77 of 119). The pack does not say how a quotation that spans a partial clause is counted.
- Length cap vs fixes: the page sits at 1588 of 1,600 words, so any review Fix that adds sourced text forces a cut elsewhere. The REVISE stage handles that, but the REVIEW Fix column has to name a cut, which the REVIEW stage says not to rewrite.
- The leader skeleton ("one line per paragraph of the document") is ambiguous when the leader covers a federal and a state level: lines mix both, with an unlabeled lead-in paragraph before the first labeled line. Not treated as a fault.
- The "failed review" rule after a second FIX with a must_fix row means the two fixes above end the cell; the pack gives no route for fixes that are one clause each.
