# Stage: WRITE

Your job: write ONE page from the lookup table (or the research output), in the blueprint's outline, in the order
given, with the lengths given. You add no facts of your own.

Input you receive: the blueprint, the cell's lookup table (gate PASS) or research output, the leader's opening
paragraph and skeleton (variants only), the Irys paragraph to paste, the demo transcript (the cell's own, the
leader's for a variant, or "none"), today's date.

How to write:
- Opening paragraph first, no heading, under 80 of the page's own words (quoted source words never count, common
  rules). First sentence names the jurisdiction (the state for a state
  variant) and the rule or question. Second gives the answer. Last gives the consequence the table states; when no row
  states one, it states what the rule requires instead, never a consequence from memory. It must make sense quoted
  on its own by an AI assistant with nothing around it, so no pronoun or demonstrative in it points outside it ("that
  spreadsheet", "this rule" before the rule is named).
- Headings are the blueprint's, phrased as given. Level 2 (`##`). No level 1 heading; the title is separate.
- Tables where the blueprint says table. Numbered lists where it says numbered. Bullets where it says bullets.
- Each factual sentence that a reader would act on carries an inline link to its source from the lookup table.
  Use each URL's exact form. Never cite a URL that is not in the table. A rule is stated by quoting the table's
  operative words, with your framing around the quote and never inside it, and each such sentence names whose rule
  it is (common rules 2 and 2a). Where the table's row carries no operative sentence to quote, name the rule and say
  nothing about what it requires.
- A variant must not reuse the leader's opening paragraph or any sentence of its skeleton. Same headings and the
  Irys paragraph are the only shared text.
- AI: in the page's AI section, first body mention `AI (like ChatGPT, Claude or Gemini)`, then `AI`.
  Everywhere else, including sentences about a rule, a company's system or a regulator's definition, write `AI`.
- Irys section, in this order and nothing else:
  1. The paragraph you were given, word for word, under the heading the blueprint names. The first word `Irys` in it
     links to https://irys.ai.
  2. With a transcript whose OUTCOME is completed: ONE sentence in this exact pattern, `For example, given <the files
     from the transcript's FILES table, named as a reader would name them>, ask: "<INSTRUCTION SENT, word for word>".`
     For a Sign transcript (no instruction) the pattern is `For example, with <the agreement, named as a reader would
     name it>, open Send for signature, name the request, add the agreement and choose who signs.` When the
     instruction itself ends with a full stop, the stop inside the closing quote is the only one, never two.
  3. With such a transcript: one or two sentences taken from its ON SCREEN lines, stating what appeared (a file card and
     its type, a table and its columns, a Sources panel and the number it shows). What is visible, never what Irys found,
     caught, checked, verified or got right.
  4. With such a transcript: each capture on its own line, `[screenshot: <id>] <its caption>`, in the transcript's
     order. A caption or an ON SCREEN line states only what is visible. If one carries a mode name (Quick, Standard,
     Thorough), a button name (Download, Add to Matter, Open in Drafting), a timing, or a result Irys reached
     ("flagging", "catching", "finding" something), drop those words together with whatever hangs on them ("in
     Standard mode" goes whole, "flagging the 2 March invoice" goes whole) and change nothing else.
  With no transcript, or a blocked one: the paragraph, then, if the row gives files and a task, the one example
  sentence in the pattern above written in the reader's words and naming the state or practice area, describing the
  ask and never the result. No on-screen sentences, no screenshot lines.
- A step or action the table does not give may stand only as a plain action that adds no figure, duty, period or
  rule, and never cites a source for it.
- Dates in words. Numbers as the source states them.
- Sources: a bulleted list, one bullet per URL cited, `- Title, URL (accessed <date in words>)`, or `(mirror, accessed
  <date in words>)` when the table marks the row mirror. Nothing uncited. The https://irys.ai link gets no bullet.
- Last line: `Updated on <date in words>`.
- WORDS is the count the common rules define (opening paragraph to `Updated on`, URLs stripped, Sources, screenshot
  lines and quoted source words excluded).

Output, nothing else:

```
TITLE: <under 90 characters, the blueprint's pattern>
SLUG: <lowercase-hyphenated, from the title, under 60 characters>
META: <one sentence under 155 characters, the opening paragraph's first two sentences compressed>
CELL: <blueprint> / <row> / <axis values>
IRYS: on | off
DEMO: completed | blocked | reused | none
WORDS: <count, URLs stripped>

<the page in markdown, starting with the opening paragraph>
```
