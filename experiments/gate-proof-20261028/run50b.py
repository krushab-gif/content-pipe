"""All 50 run50 questions through the 2026-10-28 gate (OG source gate, practice/tool_behaviour not written,
demand = written account with a 'nobody' fail). Signals are still recorded, so the OLD gate's verdict is computed
on the same brief. Both verdicts and the demand account go in the row for a blind judge and a human to read.
"""
import asyncio, json, os, sys, time, traceback, collections
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, "/srv")
from app.config import load_settings
from app.pipeline import agents
from app.pipeline.llm import AnthropicLLM

CASES = json.loads(Path(os.environ["CASES"]).read_text())
OUT = Path(os.environ["OUT"])
settings = load_settings()

OLD = {"legal_duty": (2, True, 1), "procedure": (2, True, 1), "practice": (2, False, 2), "tool_behaviour": (1, False, 1)}

_orig_create = AnthropicLLM._create
async def traced(self, **kw):
    r = await _orig_create(self, **kw)
    t = getattr(self, "_trace", None)
    if t is not None and "web_search" in str(kw.get("tools", "")):
        t["rounds"] += 1
        for b in r.content:
            k = getattr(b, "type", "")
            if k == "server_tool_use":
                t["tool_calls"][getattr(b, "name", "?")] += 1
            elif k in ("web_search_tool_result", "web_fetch_tool_result"):
                c = b.content
                code = getattr(c, "error_code", None) if not isinstance(c, list) else None
                if code:
                    t["errors"][f"{k.split('_')[1]}:{code}"] += 1
    return r
AnthropicLLM._create = traced


def verdicts(brief: dict) -> dict:
    ct = brief.get("claim_type") or ""
    srcs = brief.get("sources") or []
    prim = [s for s in srcs if s.get("kind") == "primary"]
    sigs = brief.get("real_user_signals") or []
    # old gate, same brief
    ms, np_, msig = OLD.get(ct, (2, True, 1))
    old = []
    if len(srcs) < ms: old.append(f"sources {len(srcs)}<{ms}")
    if np_ and not prim: old.append("no primary")
    if len(sigs) < msig: old.append(f"signals {len(sigs)}<{msig}")
    # new gate
    new = []
    if ct in agents.NOT_WRITTEN: new.append(f"type {ct} not written")
    else:
        ms2, np2 = agents.SUBSTANTIATION.get(ct, (2, True))
        if len(srcs) < ms2: new.append(f"sources {len(srcs)}<{ms2}")
        if np2 and not prim: new.append("no primary")
    if (brief.get("demand") or {}).get("verdict") == "nobody": new.append("demand: nobody")
    return {"old_fail": old, "new_fail": new, "n_sources": len(srcs), "n_primary": len(prim), "n_signals": len(sigs),
            "signal_hosts": [urlparse(s.get("url", "")).netloc for s in sigs]}


async def one(case: dict) -> dict:
    llm = AnthropicLLM(settings, lambda *a, **k: None)
    llm._trace = {"rounds": 0, "tool_calls": collections.Counter(), "errors": collections.Counter()}
    t0 = time.time()
    row = {"i": case["i"], "focus": case["focus"], "seed_q": case["q"], "run50_ok": case["old_ok"]}
    brief = None
    try:
        brief, notes = await agents.research(llm, suggested=case["q"], covered=[], jurisdiction=case["focus"], area=None)
        row |= {"ok": True, "notes_chars": len(notes or "")}
    except agents.ResearchError as exc:
        brief = exc.brief
        row |= {"ok": False, "error": str(exc)[:400]}
    except Exception as exc:
        row |= {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:400], "trace": traceback.format_exc()[-400:]}
    if brief:
        row |= {"question": brief.get("target_question"), "short_answer": brief.get("short_answer"),
                "claim_type": brief.get("claim_type"), "claim_type_reason": brief.get("claim_type_reason"),
                "demand": brief.get("demand"), "why_now": brief.get("why_now"),
                "signals": brief.get("real_user_signals"), "gap": brief.get("gap_evidence"),
                "sources": [(s.get("kind"), s.get("url")) for s in brief.get("sources") or []]} | verdicts(brief)
    tr = llm._trace
    row |= {"tool_calls": dict(tr["tool_calls"]), "tool_errors": dict(tr["errors"]),
            "secs": round(time.time() - t0, 1), "usage": llm.usage}
    return row


async def main() -> None:
    sem = asyncio.Semaphore(int(os.environ.get("PAR", "5")))
    done = set()
    if OUT.exists():
        done = {json.loads(l)["i"] for l in OUT.read_text().splitlines() if l.strip()}
    async def guarded(c):
        async with sem:
            row = await one(c)
            with OUT.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"[{c['i']:02d}] {c['focus']:14s} {'OK ' if row.get('ok') else 'ERR'} type={row.get('claim_type')} "
                  f"src={row.get('n_sources')}/{row.get('n_primary')}p sigs={row.get('n_signals')} "
                  f"old={row.get('old_fail')} new={row.get('new_fail')} errs={row['tool_errors']}", flush=True)
            print(f"     {(row.get('question') or row.get('error') or '')[:150]}", flush=True)
            return row
    todo = [c for c in CASES if c["i"] not in done]
    rows = await asyncio.gather(*(guarded(c) for c in todo))
    print(f"\ndone: {sum(1 for r in rows if r.get('ok'))}/{len(rows)} ok (skipped {len(done)} already in OUT)")

asyncio.run(main())
