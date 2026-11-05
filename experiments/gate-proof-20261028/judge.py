"""Blind judge for the 50-run. Sees ONLY the question and jurisdiction: not the gate verdicts, not the notes, not
the demand account. Opus 5 (the judging model per the operator's tiering rule). Writes judge.jsonl keyed by i."""
import asyncio, json, os, re, sys
from pathlib import Path
import anthropic

IN = Path(os.environ["IN"]); OUT = Path(os.environ["OUT"])
MODEL = os.environ.get("JUDGE_MODEL", "claude-opus-5")
client = anthropic.AsyncAnthropic()

SYSTEM = """You judge ONE candidate article question for a legal publisher whose readers are in-house legal teams and
law-firm lawyers in the United States, the United Kingdom and India. You see only the question and its jurisdiction.
Answer three things, honestly and from your own knowledge of what such readers deal with:

1. demand: would a lawyer or in-house team in this jurisdiction plausibly type this question, or one meaning the same,
   into a search engine or an AI assistant during the coming 12 months? "yes" if you can name who and what puts it in
   front of them; "no" if you cannot imagine anyone typing it; "unsure" if it is plausible but you cannot name the
   trigger. Do not reward novelty or a recent date on its own; reward a concrete situation.
2. one_decision: does the question resolve to ONE decision, or is it two or more questions joined by "and"?
3. premise: is the factual premise of the question sound as far as you know? "yes", "no" (say what is wrong), or
   "unsure" (say what you could not check, including anything after your knowledge cutoff).

Keep who_and_trigger and premise_note to two sentences each. Reply with a single JSON object only, no prose before or after:
{"demand": "yes|no|unsure", "who_and_trigger": "...", "one_decision": true|false, "premise": "yes|no|unsure", "premise_note": "..."}"""


async def one(row: dict, sem: asyncio.Semaphore) -> dict:
    q = row.get("question") or row.get("seed_q")
    if not q:
        return {"i": row["i"], "skipped": "no question"}
    async with sem:
        r = await client.messages.create(
            model=MODEL, max_tokens=1500, system=SYSTEM,
            messages=[{"role": "user", "content": f"JURISDICTION: {row['focus']}\nQUESTION: {q}"}],
        )
    text = "".join(getattr(b, "text", "") for b in r.content)
    m = re.search(r"\{.*\}", text, re.S)
    try:
        j = json.loads(m.group(0)) if m else {"parse_error": text[:300]}
    except json.JSONDecodeError:
        j = {"parse_error": text[:300]}
    return {"i": row["i"], "judged_question": q, **j,
            "usage": {"in": r.usage.input_tokens, "out": r.usage.output_tokens}}


async def main():
    rows = [json.loads(l) for l in IN.read_text().splitlines() if l.strip()]
    done = {json.loads(l)["i"] for l in OUT.read_text().splitlines() if l.strip()} if OUT.exists() else set()
    sem = asyncio.Semaphore(5)
    results = await asyncio.gather(*(one(r, sem) for r in rows if r["i"] not in done))
    with OUT.open("a") as fh:
        for j in results:
            fh.write(json.dumps(j, ensure_ascii=False) + "\n")
            print(f"[{j['i']:02d}] demand={j.get('demand')} one={j.get('one_decision')} premise={j.get('premise')}  {j.get('who_and_trigger','')[:110]}")

asyncio.run(main())
