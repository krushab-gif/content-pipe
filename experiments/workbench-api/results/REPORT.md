# Workbench API vs browser capture: demo-stage experiment (2026-10-20)

**Decision in one line:** the API is fast and reliable enough to replace the browser for getting Irys's *answer*, but a replica screenshot is not a like-for-like substitute for the real capture. It loses the Sources panel, the Word preview and the real app around the chat, and it is a reconstruction rather than a screenshot of the product. Recommended: use the API for the answer text and verification, and keep at least one real browser capture per article (or label replica images clearly).

## (a) Timings

Same prompt, same three synthetic .docx files, prompt plus one follow-up.

| Run | Main answer | Follow-up (Word note) | Whole run incl. session, upload, delete | Outcome |
|---|---|---|---|---|
| API case-run1 (balanced) | 30.5 s | 31.9 s | 66.2 s | OK, .docx 38.8 KB |
| API case-run2 (balanced) | 32.3 s | 46.4 s | 83.3 s | OK, .docx 8.3 KB **plus** an .html file |
| API case-run3 (balanced) | 30.3 s | 44.2 s | 77.7 s | OK, .docx 38.7 KB |
| API case-run4 (thorough) | 18.4 s | 59.0 s | 80.7 s | OK, .docx 39.8 KB; no web search on turn 1 |
| Real Irys, run 7a73 article 05 (browser) | 1:00 shown, but cut off after the table header; retry 0:17 | first send: no answer after about 3 min of waiting; retry shown as 0:03 | demo stage 10 min 45 s (16:08:46 to 16:19:31, includes sign-up capture and agent steps) | 2 retries, duplicate prompt left in chat |

Simple questions (`/openai/chat/completions`, balanced): q1 limitation period (England) 8.2 s, q2 without prejudice 14.1 s, q3 warranty vs indemnity 7.1 s, q4 Order XI CPC 6.7 s. Session create 0.5 to 1.9 s, upload 1.5 to 2.0 s, delete about 1 s, `GET /usage` 0.7 s.

Full per-call table (status, seconds, body keys, X-Workbench headers, tokens, capabilities): `calls-table.md`.

## (b) Stalls or failures

None. 14 API requests that do work (4 chat completions, 8 session turns) plus sessions, uploads, deletes and usage calls: all 200/201, no retries, no timeouts. `usage-after.json` agrees: 12 turns, 12 completed, 0 failed, average turn 26.5 s, average time to first token 21.1 s. Run-to-run spread on the main answer was small (18 to 32 s); the follow-up varied more (32 to 59 s). The legal findings were the same in all four runs (2017 vs 2018 year mismatch, Lakeside "directory" misquote, Orchid not verified, Rs 42,00,000 vs 45,00,000, 12% vs 18%, fictional copies flagged).

## (c) What the API returns, and what it cannot show

Session turn body keys: `text` (markdown), `files` (generated files: filename, sizeBytes, mimeType, modifiedAt), `capabilitiesUsed` (web_search on the main answer; code_execution and file_write on the follow-up), `usage` (input, cached input, output, reasoning, total tokens), `durationMs`, `model` (tier), `sessionId`, `builtinTools`. Chat completion body: OpenAI shape (`choices[0].message.content`, `usage`) plus a `workbench` object (builtin_tools, capabilities_used). Headers: `X-Workbench-Revision`, `-Tokens-Remaining` and `-Turns-Remaining` (session turns), `-Builtin-Tools` and `-Capabilities-Used` (chat). `/usage` returns key, endUser, spend, limits, pricing (empty) and resetsAt; `costUsd` is null, so cost cannot be read from the API.

**Not returned:** no structured sources or citations list. Citations come only as inline markdown links to web pages (indiacode.nic.in, legislation.gov.uk), 0 to 2 per answer; no passage-level citations to the uploaded documents. **The Word file is metadata only:** the reply text contains a `sandbox:` link that cannot be used, and nothing in the turn lets us fetch the file. A `GET /files` endpoint exists but listed nothing (`files-probe.json`); fetching generated files before the session is deleted was not tested.

**What the real capture shows and the API cannot:** the Sources & Citations panel (3 citations from 3 sources, the actual paragraph 9 and paragraph 14 passages from the uploaded files, Supreme Court case-law card), numbered in-text markers and a References block, the Word preview with the real one-page note (OPEN status cells, clearance tracker, sign-off line), the live reasoning task list, and the real app around the chat (sidebar, workspace switcher, mode bar).

## (d) Presentability verdict

The main answer in the replica is presentable: the table renders cleanly, and the whole answer fits in one image with no retry and no duplicate prompt. It does **not** match the real screenshots:
- **Table:** 8 columns in a 900 px chat column give tall, narrow cells (about 1,100 px for 3 rows). Readable, but dense.
- **Formatting lost:** the renderer writes plain text, so the API's bold verdicts ("No.", "Only partially."), italic case names and links show as plain text. Fixable in `render_chat.py`.
- **Citations:** no superscript markers, no References, no Sources button or panel. The two web links appear as bare text ("Code of Civil Procedure, 1908, s. 34").
- **Task list and timing are ours, not Irys's.** The API returns no task list; the 3 to 4 tasks shown are made up from the reply's structure, and the time is the measured HTTP time.
- **Follow-up:** the real capture shows the finished Word note. The replica can only show a file card and three lines of text, because we never receive the file.
- **Tone and length:** API main answers run 4.7k to 5.3k characters of dense, hedged legal prose, close in substance to the live answer (same findings, same "fictional copies" warning), and they contain em dash characters, so they would need the lint. (The live answer's full text was not stored, so its length cannot be compared exactly.)
- **App chrome:** the replica is only the chat column (1800 px wide at 2x vs 2880 px for the real window), with no sidebar or header bar.

## (e) What switching the demo stage to the API would gain and lose

**Gain:** about 1 to 1.5 min per article instead of about 11; no stalls in 8 runs, against the 11 of 20 first-send stalls in run 7a73; no browser, no sign-in, no per-account Irys slot contention, so articles could run fully in parallel; exact answer text with no `read_page` truncation (the real transcript stored only 300 characters per page read); token counts per turn.

**Lose:** authentic screenshots. A replica image of a real API answer is a reconstruction, which conflicts with the pipeline rule "never fabricate screenshots" unless it is labelled. Also lost: the Sources panel and per-document citations (the strongest proof point for a citation-check article), the Word note's content, the real app UI, and Irys's own displayed timing (the only timing articles may state). The follow-up output is also less consistent: different file names every run, and one run produced an 8 KB .docx plus an .html.

**Suggested next test:** a hybrid run. Use the API for the answer and the article's verified facts, and use the browser only for one or two hero captures (Sources panel, Word preview), with the API reply as the fallback when the browser stalls.

## Files

Raw results: `usage-before.json`, `q1.json` to `q4.json`, `case-run1.json` to `case-run3.json`, `case-run4-thorough.json`, `usage-after.json`, `files-probe.json`, `calls-table.md`.
Replica renders: `q1-replica.png` to `q4-replica.png` (q3 is the reference simple question), `case-run1-turn1-replica.png` (full main answer), `case-run1-turn1-replica-viewport.png`, `case-run1-turn2-replica.png` (follow-up), plus each `*.exchange.json`.
Side by side: `side-by-side-main-answer.png` (real demo-02 vs last screen of the replica), `side-by-side-main-answer-full.png` (real demo-02 vs the full replica answer), `side-by-side-word-followup.png` (real demo-03 vs the replica follow-up).
Scripts: `to_exchange.py` (reply to exchange JSON), `composite.py`, `summarize.py`.
