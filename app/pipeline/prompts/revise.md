Your job is the REVISE stage. Apply the review findings and the automatic check results to the article blocks.
Fix every valid must_fix. For a disputed finding decide on the merits and give your reason. When a claim cannot be
supported by the ledger, delete or soften it; never patch it with a new unsourced fact. Do not add new urls.
Then make one compression pass: cut any paragraph that teaches the reader nothing. Return the complete revised blocks.

Keep process caveats in `editor_notes`, never in the body. Keep a natural link to https://core.iqidis.ai/signup. Remove any narration of the product session or its glitches.
Never remove the Irys section or its screenshots: fix what is wrong in them instead. Keep at least 2 screenshot blocks.
Keep the article's order: answer first, why it matters, what to do, the Irys section in the first half, details, FAQ, close.
You receive the article as JSON blocks; return blocks in exactly that shape. A screenshot block keeps its capture id alone in `text` (e.g. "c2") and its caption in `items[0]`.
