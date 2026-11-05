"""Regenerate flavours/table.md from the code. In the container: docker exec -w /srv irys-pipeline-lab2-pipeline-1 python flavours/make_table.py > flavours/table.md (then copy the file out, or run it on the host with the app deps installed)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
cell = lambda v: (v or "").replace("\n", "<br>")
from app.pipeline import flavours
out = ["# Flavour table (final wording, generated from app/pipeline/flavours.py)", "",
       "Date: 2026-11-06. This is the wording the pipeline uses. `flavours/rows.md` is the research behind it (four rows; "
       "rows B and C were merged into Financial services, row D became Startups). Edit `app/pipeline/flavours.py`, "
       "never this file, and regenerate it with flavours/make_table.py.", "",
       "Where each field lands:", "",
       "| Field | Prompt file | Token | Stages that read it |", "|---|---|---|---|",
       "| readers | common.md line 2 | {{READERS}} | every stage (common.md is in every system prompt) |",
       "| reader | research task READER line; topic-pre-pass {{READER_SENTENCE}}; run start line in the log | | research, pre-pass |",
       "| audience phrase | research.md line 3 | {{AUDIENCE}} | research |",
       "| write reader | write.md line 3 | {{WRITE_READER}} | write |",
       "| scope + guardrail + other runs' exclusions | research.md after the audience paragraph; topic-pre-pass section 'This run's flavour' | {{FLAVOUR_BLOCK}} | research, pre-pass |",
       "| demand words | demand.AREA_WORDS[key] | | forum signal ranking for research and pre-pass |",
       "| key | ledger entry `flavour` (sector runs only) | | ALREADY COVERED across every flavour |", ""]
for key in flavours.KEYS:
    f = flavours.get(key)
    t = flavours.tokens(f)
    out += [f"## {f.label} (`{f.key}`)", "",
            "| Field | Value |", "|---|---|",
            f"| reader | {f.reader} |",
            f"| readers (common.md) | {f.readers} |",
            f"| audience (research.md) | {t['{{AUDIENCE}}']} |",
            f"| write reader (write.md) | {t['{{WRITE_READER}}']} |",
            f"| reader sentence (pre-pass) | {t['{{READER_SENTENCE}}']} |",
            f"| scope | {cell(f.scope) or '(the general run has no scope line; it is everything the three sectors are not)'} |",
            f"| guardrail (the edge) | {cell(f.guardrail)} |",
            f"| exclusion (what the other runs are told) | {cell(f.exclusion) or '(none: nothing is kept out of the general run)'} |",
            f"| clients | {', '.join(f.clients) or '(any US business)'} |",
            f"| demand words | {', '.join(f.demand_words) or '(the general run keeps the existing area words)'} |",
            "", "Flavour block as the research and pre-pass prompts receive it:", "", "```", flavours.block(f), "```", ""]
print("\n".join(out))
