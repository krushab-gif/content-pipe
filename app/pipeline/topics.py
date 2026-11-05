"""Run-level topic pre-pass: every article's question is chosen in ONE model call, before any research starts.

Why this exists. Articles research in parallel. Each one opens with the same snapshot of the shared ledger and
records its own question only when its research finishes, five minutes later, so parallel articles are blind to each
other's choices. Jurisdiction rotation spread them over three countries, which is enough for a run of three and
nothing more: a run of ten put three or four articles on the same jurisdiction, and two of those reached for the same
live filing deadline. The ledger cannot fix this, because there is nothing in it to read yet.

The fix is to move the choice to a place where one mind sees every slot at once. The pre-pass has no web tools and
verifies nothing: it proposes, and the research stage checks each candidate properly and may reject it exactly as it
may reject an operator's suggested topic. Over-proposing leaves a reserve, so an article whose question dies at the
research gate takes a prepared spare instead of guessing blind.
"""

from __future__ import annotations

import asyncio
import math
from datetime import date
from typing import Any

from . import demand, flavours, parts
from .agents import STR, _arr, _obj, _read, _system
from .ledger import JURISDICTIONS
from .llm import LLM

RESERVE_SHARE = 0.2  # over-propose this much, so a candidate killed at the gate has a prepared successor
CANDIDATES_SCHEMA = _obj(
    {
        "candidates": _arr(
            _obj(
                {
                    "jurisdiction": {"type": "string", "enum": list(JURISDICTIONS)},
                    "question": STR,
                    "instrument": STR,
                    "reader_decision": STR,
                    "different_from": STR,
                    "confidence": {"type": "string", "enum": ["sure", "unsure"]},
                }
            )
        )
    }
)

async def _demand_blocks(jurisdictions: list[str], area: str | None = None) -> str:
    """One block per jurisdiction. demand.collect caches, so repeats cost nothing. `area` ranks the questions for a
    sector run (its flavour key is a demand.AREA_WORDS entry)."""
    wanted = list(dict.fromkeys(jurisdictions))
    collected = await asyncio.gather(*(demand.collect(jurisdiction=j, area=area) for j in wanted), return_exceptions=True)
    blocks = []
    for jurisdiction, result in zip(wanted, collected):
        if isinstance(result, BaseException):
            blocks.append(f"DEMAND SIGNALS, {jurisdiction}: not available for this run.")
            continue
        block = demand.as_prompt_block(result)
        if block:
            blocks.append(f"=== {jurisdiction} ===\n{block}")
    return "\n\n".join(blocks)


def covered_line(entry: dict[str, Any]) -> str:
    """How a covered article is shown to the pre-pass model: its question and the legal system it is in."""
    return f"{entry.get('question') or entry.get('topic')} ({entry.get('focus') or ''})"


async def _dedupe(
    llm: LLM, candidates: list[dict[str, Any]], covered: list[dict[str, Any]], store: parts.Store | None
) -> tuple[list[dict[str, Any]], list[str]]:
    """Keep the first of any pair that is really one article. Returns (kept, reasons for what was dropped).

    The model is told to make its candidates distinct and has every one of them in front of it, so this is a
    backstop, not the mechanism. Each candidate is split into its five parts and checked, by the rule in `parts`,
    against the candidates kept before it and against every covered article that has parts. A covered article with
    no parts yet (the store is missing, or a backfill was cut short) is simply not checked; the model still saw it
    in ALREADY COVERED.
    """
    have = store.load() if store else {}
    pool: list[tuple[str, parts.Parts]] = [
        (f"already covered by an earlier article: {covered_line(e)}", have[parts.key(e)])
        for e in covered if parts.key(e) in have and parts.is_article(e)
    ]
    kept: list[dict[str, Any]] = []
    dropped: list[str] = []
    for candidate in candidates:
        question = (candidate.get("question") or "").strip()
        if not question:
            continue
        own = await parts.extract(llm, candidate)
        clash = await parts.find_repeat(llm, own, pool)
        if clash:
            dropped.append(f"{question} ({clash})")
            continue
        kept.append(candidate)
        pool.insert(0, (f"repeats another candidate in this run: {question}", own))  # in-run repeats are named first
    return kept, dropped


def _assign(
    slots: list[tuple[int, str]], candidates: list[dict[str, Any]]
) -> tuple[dict[int, dict[str, Any]], list[dict[str, Any]]]:
    """One candidate per slot, in order. Leftovers become the reserve."""
    pool = list(candidates)
    chosen: dict[int, dict[str, Any]] = {}
    for index, _fallback in slots:
        if not pool:
            break  # ran out: this article researches on its own, as it did before the pre-pass existed
        chosen[index] = pool.pop(0)
    return chosen, pool


async def propose(
    llm: LLM, *, slots: list[tuple[int, str]], covered: list[dict[str, Any]], store: parts.Store | None = None,
    flavour: flavours.Flavour | None = None,
) -> tuple[dict[int, dict[str, Any]], list[dict[str, Any]], list[str]]:
    """Choose a question for every slot of this run at once.

    `slots` is [(article index, fallback jurisdiction)] in article order, as planned by Ledger.plan_focus. The
    fallback is what an article keeps if no candidate reaches it; a chosen candidate carries its own jurisdiction.
    `covered` is the ledger's covered entries (every flavour's: a question is never repeated whichever run wrote
    it); `store` holds their parts (see `parts`), None in a stack without one. `flavour` names the run's sector
    (default: the general run); the sector's rules reach the model through topic-pre-pass.md's tokens, filled by
    `_read` for the flavour current in this context, which the caller sets.
    Returns (candidate per article index, reserve candidates, notes about what was dropped).
    """
    if not slots:
        return {}, [], []
    flavour = flavour or flavours.get()
    spares = max(1, math.ceil(RESERVE_SHARE * len(slots)))
    user = (
        f"Today is {date.today().isoformat()}.\n\n"
        f"THIS RUN: {len(slots)} articles, researched in parallel, numbered in order."
        + ("" if flavour.default else f" This is the {flavour.label} run: every candidate is for {flavour.reader}.")
        + "\n\n"
        f"After the last article, propose {spares} spare candidate(s) as the reserve.\n\n"
        + await _demand_blocks(list(JURISDICTIONS), area=None if flavour.default else flavour.key)
        + "\n\nALREADY COVERED (do not repeat, in any jurisdiction):\n"
        + ("\n".join(f"- {covered_line(e)}" for e in covered) if covered else "- nothing yet")
    )
    result = await llm.structured(
        name="topic-pre-pass",
        system=_system(_read("topic-pre-pass.md")),
        user=user,
        schema=CANDIDATES_SCHEMA,
        effort="high",
    )
    kept, dropped = await _dedupe(llm, result.get("candidates") or [], covered, store)
    chosen, reserve = _assign(slots, kept)
    return chosen, reserve, dropped
