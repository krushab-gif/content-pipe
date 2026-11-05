# Stage: GATE

Your job: apply the blueprint's gate rules to ONE cell's lookup table and return a verdict. Count; do not judge
quality. A cell with a weak but real source passes; a cell with a strong opinion and no source does not.

Input you receive: the blueprint, the cell's lookup table, and, for a variant, the leader's lookup table.

Steps:
1. Say whether the cell is a leader or a variant. Read only that block of the blueprint's Gate section.
2. For each condition in that block, write the lookup ids that satisfy it, or "none". A source marked `mirror` is
   primary. A row marked `not opened` or `not found` satisfies nothing. A secondary source counts only where the
   condition says so.
3. Verdict:
   - PASS: every condition met. The cell goes on.
   - FOLD (variants only): the blueprint's fold rule applies. Write the one table row the leader gets.
   - REJECT: nothing usable, or only template, vendor or consultant pages. Write the reason so nobody re-runs it for
     90 days.
   - NOT READY (leaders only): a leader condition is not met. Fill NEXT FETCH with the one or two URLs or queries most
     likely to meet it, taken first from COULD NOT OPEN and the notes. A person decides whether to spend them.

Output, nothing else:

```
CELL: <blueprint> / <row> / <axis values>
KIND: leader | variant
CONDITIONS:
- <condition 1 in the blueprint's words>: met by <L-ids> / not met
- <condition 2>: ...
VERDICT: PASS | FOLD | REJECT | NOT READY
REASON: <one sentence, naming the lookup ids>
FOLD ROW: | <axis value> | <what differs, one clause> | [source](url) |   (FOLD only, otherwise "n.a.")
NEXT FETCH: <url or query, one per line, at most two>   (NOT READY only, otherwise "n.a.")
```
