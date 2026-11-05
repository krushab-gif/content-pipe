"""The five parts of a topic, and the rule that says when two topics are one article.

Word overlap could not tell "Colorado's AI law for hiring tools" from "Colorado's chatbot law" (every word shared but
one) and could not see that two RBI directions with the same words are two laws. So each topic is split into five
parts by a small model reading its ledger line: jurisdiction, the US states named, the law it rests on, the deadline
it names, and the decision the reader is making. Two topics are one article only when the parts say so:

    1. a different jurisdiction, or no state in common when both name states, is another article;
    2. the same law with a different deadline is another article (two separate dates to act by);
    3. the same law and date with a different decision is another article;
    4. the same on all five is the same article.

Steps 1 and 2 are code. Steps 3 and 4 need judgement ("Colorado AI law" and "Colorado ADMT Act" are one law; "does it
apply to our hiring tool" and "does it cover our resume screener" are one question), so each is one small model call
over a short list, with the prompt broken into steps a small model can follow.

Parts live in this stack's own output folder (PARTS_FILE under OUTPUT_DIR), never in the shared ledger, so other
stacks neither see nor depend on them. Every ledger entry without parts gets them before a pre-pass, whichever stack
wrote it, so this stack still dedupes against articles the others keep adding.
"""

from __future__ import annotations

import asyncio
import fcntl
import json
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .agents import STR, _arr, _obj, _read, _system
from .ledger import JURISDICTIONS
from .llm import LLM

PARTS_MODEL = "claude-haiku-4-5"  # five short fields from four short lines; the 2026-10-30 check of ten was clean
# Step 4 (same decision?) is judgement over a list, and the 2026-10-30 replay of 875 past candidates showed Haiku
# saying "same" to a broad earlier article on the same statute (seven wrong drops in twelve). Sonnet on the same
# pairs was clean, at about six cents per run of thirty-six candidates.
DECISION_MODEL = "claude-sonnet-5-5"
PARTS_FILE = "topic-parts.json"
PARALLEL = 8  # a first backfill is over a thousand short calls; after that it is a handful

PARTS_SCHEMA = _obj(
    {
        "jurisdiction": {"type": "string", "enum": list(JURISDICTIONS)},
        "states": _arr(STR),
        "law": STR,
        "deadline": STR,
        "decision": STR,
    }
)
SAME_SCHEMA = _obj({"same": _arr({"type": "integer"})})
DECISION_SCHEMA = _obj(
    {"lines": _arr(_obj({"line": {"type": "integer"}, "same_situation": {"type": "boolean"},
                         "same_action": {"type": "boolean"}}))}
)

Parts = dict[str, Any]


def is_article(entry: dict[str, Any]) -> bool:
    """A ledger line that is a real question. Some past lines read "Not determinable from the research notes":
    they are not articles and must not be matched against."""
    q = entry.get("question") or entry.get("topic") or ""
    return "?" in q


def key(entry: dict[str, Any]) -> str:
    return f"{entry.get('run', '')}#{entry.get('article', '')}"


def describe(entry: dict[str, Any]) -> str:
    """The four lines the extractor reads. A ledger entry has all four; a pre-pass candidate has a question, an
    instrument (its topic line) and a jurisdiction, which is enough."""
    return (
        f"QUESTION: {entry.get('question') or ''}\n"
        f"TOPIC: {entry.get('topic') or entry.get('instrument') or ''}\n"
        f"JURISDICTION NOTE: {entry.get('jurisdiction') if entry.get('focus') else ''}\n"
        f"FOCUS: {entry.get('focus') or entry.get('jurisdiction') or ''}"
    )


async def extract(llm: LLM, entry: dict[str, Any], *, model: str = PARTS_MODEL) -> Parts:
    result = await llm.structured(
        name="topic-parts", system=_system(_read("topic-parts.md")), user=describe(entry), schema=PARTS_SCHEMA,
        effort="low", model=model,
    )
    focus = entry.get("focus") or entry.get("jurisdiction")
    return {
        "jurisdiction": result.get("jurisdiction") or (focus if focus in JURISDICTIONS else JURISDICTIONS[0]),
        "states": sorted({s.strip() for s in result.get("states") or [] if s.strip()}),
        "law": (result.get("law") or "").strip(),
        "deadline": (result.get("deadline") or "").strip(),
        "decision": (result.get("decision") or "").strip(),
    }


class Store:
    """Parts per ledger entry, keyed "run#article", in one JSON file this stack owns."""

    def __init__(self, output_dir: Path):
        self.path = output_dir / PARTS_FILE

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "w") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def load(self) -> dict[str, Parts]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _add(self, new: dict[str, Parts]) -> None:
        with self._locked():
            parts = self.load()
            parts.update(new)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(parts, indent=1, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)

    async def backfill(self, llm: LLM, entries: list[dict[str, Any]], *, model: str = PARTS_MODEL,
                       limit: int | None = None) -> int:
        """Give parts to every entry that has none. Returns how many were added. Saves in batches, so a run that
        dies part-way keeps what it did."""
        have = self.load()
        todo = [e for e in entries if key(e) not in have and is_article(e)]
        if limit is not None:
            todo = todo[:limit]
        gate = asyncio.Semaphore(PARALLEL)

        async def one(entry: dict[str, Any]) -> tuple[str, Parts]:
            async with gate:
                return key(entry), await extract(llm, entry, model=model)

        for start in range(0, len(todo), 50):
            done = await asyncio.gather(*(one(e) for e in todo[start:start + 50]))
            self._add(dict(done))
        return len(todo)


def compatible(a: Parts, b: Parts) -> bool:
    """Steps 1 and 2 of the rule, in code: can these two even be the same article?"""
    if a["jurisdiction"] != b["jurisdiction"]:
        return False
    if a["states"] and b["states"] and not set(a["states"]) & set(b["states"]):
        return False
    if a["deadline"] and b["deadline"] and a["deadline"] != b["deadline"]:
        return False
    return True


async def _same(llm: LLM, name: str, prompt: str, head: str, lines: list[str], *, model: str) -> set[int]:
    if not lines:
        return set()
    user = head + "\n\nLIST:\n" + "\n".join(f"{i}. {line}" for i, line in enumerate(lines, start=1))
    result = await llm.structured(
        name=name, system=_system(_read(prompt)), user=user, schema=SAME_SCHEMA, effort="low", model=model,
    )
    picked = set()
    for n in result.get("same") or []:
        if isinstance(n, int) and 1 <= n <= len(lines):
            picked.add(n - 1)
    return picked


async def find_repeat(
    llm: LLM, new: Parts, pool: list[tuple[str, Parts]], *, model: str = PARTS_MODEL,
    decision_model: str = DECISION_MODEL,
) -> str | None:
    """The label of the first pool entry that is the same article as `new`, or None.

    Steps 1 and 2 of the rule run in code over the whole pool. Step 3 is one model call over the distinct law names
    that survive; step 4 is one call over the decisions of the entries on that law."""
    candidates = [(label, p) for label, p in pool if compatible(new, p)]
    if not candidates:
        return None
    laws = list(dict.fromkeys(p["law"] for _, p in candidates if p["law"]))
    same_law = await _same(llm, "topic-same-law", "topic-same-law.md", f"NAME: {new['law']}", laws, model=model)
    matched = {laws[i] for i in same_law}
    on_law = [(label, p) for label, p in candidates if p["law"] in matched]
    if not on_law:
        return None
    same_decision = await _same_decision(llm, new["decision"], [p["decision"] for _, p in on_law], model=decision_model)
    for i, (label, _p) in enumerate(on_law):
        if i in same_decision:
            return label
    return None


async def _same_decision(llm: LLM, question: str, lines: list[str], *, model: str) -> set[int]:
    """Step 4: two yes/no checks per earlier article (same situation, same action); a repeat needs both. One
    verdict per line was too easy to say yes to: a broad earlier article "answers" every narrower question on
    the same law."""
    if not lines:
        return set()
    user = f"QUESTION: {question}\n\nLIST:\n" + "\n".join(f"{i}. {line}" for i, line in enumerate(lines, start=1))
    result = await llm.structured(
        name="topic-same-decision", system=_system(_read("topic-same-decision.md")), user=user,
        schema=DECISION_SCHEMA, effort="low", model=model,
    )
    picked = set()
    for row in result.get("lines") or []:
        n = row.get("line")
        if isinstance(n, int) and 1 <= n <= len(lines) and row.get("same_situation") and row.get("same_action"):
            picked.add(n - 1)
    return picked
