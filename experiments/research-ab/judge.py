"""Blind quality judge for the research A/B. For each topic, the two notes are shown as "Notes 1" and "Notes 2"
in a random order; the judge (Sonnet 5.5) scores each on the things the pipeline needs from research and names
specific problems. Output: out/judge.json and a printed table. Nothing but the notes goes to the model."""
import asyncio, json, random, re, sys
from pathlib import Path
import anthropic
from dotenv import dotenv_values

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TOPICS = json.loads((HERE / "topics.json").read_text())
JUDGE = "claude-sonnet-5-5"
RUBRIC = """You are judging two research reports written for the same legal question. Score each report 1-10 on:
- primary_source: did the author actually open and quote the primary source (statute, judgment, regulator text), or only secondary write-ups and snippets?
- traceability: does every factual claim carry a URL and a primary/secondary label?
- precision: figures, dates, section numbers stated exactly as a source would state them, no vague ranges, no invented detail?
- coverage: who it applies to, trigger, dates, obligations, penalties, exceptions, practical pitfalls, recent changes?
- usability: could a writer draft a reliable article from this without re-researching?
Also list up to 3 concrete problems per report (a wrong-looking figure, a claim with no URL, a missing element, signs of hallucination). Then say which report you would hand to the writer, and why, in two sentences.
Return ONLY JSON: {"report1": {"primary_source": n, "traceability": n, "precision": n, "coverage": n, "usability": n, "problems": [...]},
"report2": {...same...}, "prefer": 1 or 2, "why": "..."}"""

def urls(text): return len(set(re.findall(r"https?://\S+", text)))

async def judge(client, topic):
    a = (OUT / f"{topic['id']}-A-notes.md").read_text()
    b = (OUT / f"{topic['id']}-B-notes.md").read_text()
    order = ["A", "B"]; random.shuffle(order)
    first, second = (a, b) if order[0] == "A" else (b, a)
    msg = (f"QUESTION: {topic['question']}\n\n<report1>\n{first}\n</report1>\n\n<report2>\n{second}\n</report2>")
    resp = await client.messages.create(model=JUDGE, max_tokens=4000, system=RUBRIC,
                                        messages=[{"role": "user", "content": msg}])
    text = "".join(bl.text for bl in resp.content if bl.type == "text")
    data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    out = {"topic": topic["id"], "order": order,
           "A": data["report1"] if order[0] == "A" else data["report2"],
           "B": data["report1"] if order[0] == "B" else data["report2"],
           "prefer": order[data["prefer"] - 1], "why": data["why"],
           "urls_in_notes": {"A": urls(a), "B": urls(b)}}
    return out

async def main():
    key = dotenv_values(HERE.parents[1] / ".env")["ANTHROPIC_API_KEY"]
    client = anthropic.AsyncAnthropic(api_key=key, max_retries=3)
    topics = [t for t in TOPICS if (OUT / f"{t['id']}-A-notes.md").exists() and (OUT / f"{t['id']}-B-notes.md").exists()]
    results = await asyncio.gather(*(judge(client, t) for t in topics))
    (OUT / "judge.json").write_text(json.dumps(results, indent=2))
    keys = ["primary_source", "traceability", "precision", "coverage", "usability"]
    for r in results:
        sa = sum(r["A"][k] for k in keys); sb = sum(r["B"][k] for k in keys)
        print(f"{r['topic']}: A {sa}/50  B {sb}/50  prefers {r['prefer']}  urls A {r['urls_in_notes']['A']} B {r['urls_in_notes']['B']}")
        print("   why:", r["why"])
        for arm in "AB":
            for p in r[arm]["problems"][:3]:
                print(f"   {arm} problem: {p}")

asyncio.run(main())
