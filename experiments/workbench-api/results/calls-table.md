| Call | Step | HTTP | Seconds | Body keys | X-Workbench headers | Tokens (in / cached / out / reasoning) | Capabilities | Reply chars |
|---|---|---|---|---|---|---|---|---|
| usage-after | GET /usage | 200 | 0.7 | key, endUser, spend, limits, pricing, resetsAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| usage-before | GET /usage | 200 | 0.7 | key, endUser, spend, limits, pricing, resetsAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| q1 | chat completion | 200 | 8.2 | id, object, created, model, system_fingerprint, choices, usage, workbench | Builtin-Tools=on; Capabilities-Used=web_search; Revision=wb_e45c3ef3fe2b | 41483 / 23442 / 357 / 33 | web_search | 613 |
| q2 | chat completion | 200 | 14.1 | id, object, created, model, system_fingerprint, choices, usage, workbench | Builtin-Tools=on; Capabilities-Used=web_search; Revision=wb_e45c3ef3fe2b | 57899 / 31590 / 642 / 39 | web_search | 1648 |
| q3 | chat completion | 200 | 7.1 | id, object, created, model, system_fingerprint, choices, usage, workbench | Builtin-Tools=on; Capabilities-Used=none; Revision=wb_e45c3ef3fe2b | 11535 / 0 / 344 / 0 | none | 1728 |
| q4 | chat completion | 200 | 6.7 | id, object, created, model, system_fingerprint, choices, usage, workbench | Builtin-Tools=on; Capabilities-Used=web_search; Revision=wb_e45c3ef3fe2b | 29266 / 11558 / 362 / 26 | web_search | 992 |
| case-run1 | create_session | 201 | 0.9 | id, status, skill, turnsUsed, tokensUsed, documentCount, createdAt, expiresAt, endedAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run1 | upload_documents | 201 | 2.0 | registered, extractedChars | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run1 | turn 1 | 200 | 30.5 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999858014; Turns-Remaining=999999995 | 47187 / 26918 / 2250 / 805 | web_search | 5252 |
| case-run1 | turn 2 (follow-up) | 200 | 31.9 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999807772; Turns-Remaining=999999994 | 201776 / 193555 / 3082 / 281 | code_execution, file_write | 239 + file: pre-filing-citation-verification-note.docx (38814 B) |
| case-run1 | delete_session | 200 | 1.0 | id, status | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run1 | **total wall clock** | | **66.2** | | | | | |
| case-run2 | create_session | 201 | 1.9 | id, status, skill, turnsUsed, tokensUsed, documentCount, createdAt, expiresAt, endedAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run2 | upload_documents | 201 | 1.7 | registered, extractedChars | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run2 | turn 1 | 200 | 32.3 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999602633; Turns-Remaining=999999993 | 32359 / 13086 / 2436 / 1188 | web_search | 5067 |
| case-run2 | turn 2 (follow-up) | 200 | 46.4 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999566650; Turns-Remaining=999999992 | 192719 / 186086 / 3627 / 955 | code_execution, file_write | 184 + file: verification_note.docx (8288 B); verification_note.html (5184 B) |
| case-run2 | delete_session | 200 | 0.9 | id, status | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run2 | **total wall clock** | | **83.3** | | | | | |
| case-run3 | create_session | 201 | 0.5 | id, status, skill, turnsUsed, tokensUsed, documentCount, createdAt, expiresAt, endedAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run3 | upload_documents | 201 | 1.7 | registered, extractedChars | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run3 | turn 1 | 200 | 30.3 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999369349; Turns-Remaining=999999991 | 57427 / 32448 / 2104 / 833 | web_search | 4655 |
| case-run3 | turn 2 (follow-up) | 200 | 44.2 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999308985; Turns-Remaining=999999990 | 204521 / 196802 / 5138 / 495 | code_execution, file_write | 236 + file: pre_filing_verification_note_jane_sample.docx (38660 B) |
| case-run3 | delete_session | 200 | 0.9 | id, status | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run3 | **total wall clock** | | **77.7** | | | | | |
| case-run4-thorough | create_session | 201 | 0.8 | id, status, skill, turnsUsed, tokensUsed, documentCount, createdAt, expiresAt, endedAt | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run4-thorough | upload_documents | 201 | 1.5 | registered, extractedChars | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run4-thorough | turn 1 | 200 | 18.4 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999098831; Turns-Remaining=999999989 | 13087 / 0 / 1288 / 264 | none | 4695 |
| case-run4-thorough | turn 2 (follow-up) | 200 | 59.0 | builtinTools, capabilitiesUsed, durationMs, files, model, sessionId, text, usage | Revision=wb_e45c3ef3fe2b; Tokens-Remaining=999999084192; Turns-Remaining=999999988 | 190652 / 181192 / 5007 / 629 | code_execution, file_write | 209 + file: Pre-filing_Citation_Verification_Note_Jane_Sample.docx (39812 B) |
| case-run4-thorough | delete_session | 200 | 1.0 | id, status | Revision=wb_e45c3ef3fe2b | - | - | - |
| case-run4-thorough | **total wall clock** | | **80.7** | | | | | |
