"""A/B: the pipeline's research stage as it runs today (arm A) vs the same stage with programmatic tool calling
(arm B: code execution added, web_search and web_fetch callable from code). Same prompts, same seeded question,
same model. Measures tokens, dollars, rounds, time; writes the notes for a blind quality judge (judge.py).
Runs on the host, never touches the Docker lab. Reads ANTHROPIC_API_KEY from the lab .env and nothing else."""
import asyncio, json, sys, time
from pathlib import Path
import anthropic
from dotenv import dotenv_values

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
PROMPTS = LAB / "app" / "pipeline" / "prompts"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
MODEL = "claude-sonnet-5-5"
PRICE = (2.00, 10.00, 0.20, 2.50)  # in, out, cache read, cache write ($/M)
MAX_RESUMES = 6
TOPICS = json.loads((HERE / "topics.json").read_text())

def tools(arm: str):
    if arm == "C":  # the OLD tool versions, before Anthropic added code-execution filtering: what the pipeline ran before
        return [
            {"type": "web_search_20250305", "name": "web_search", "max_uses": 25},
            {"type": "web_fetch_20250910", "name": "web_fetch", "max_uses": 12, "max_content_tokens": 60000},
        ]
    base = [
        {"type": "web_search_20260209", "name": "web_search", "max_uses": 25},
        {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": 12, "max_content_tokens": 60000},
    ]
    if arm == "B":
        for t in base:
            t["allowed_callers"] = ["code_execution_20260120"]
        base.append({"type": "code_execution_20260120", "name": "code_execution"})
    return base

def system(arm: str) -> str:
    text = (PROMPTS / "common.md").read_text() + "\n\n" + (PROMPTS / "research.md").read_text()
    if arm == "B":
        text += ("\n\nYou can call web_search and web_fetch from code. Prefer that for the heavy lifting: fetch several "
                 "pages in one script and print only the passages you need (the provisions, figures, dates and the "
                 "sentences around them, with the URL), instead of pulling whole pages into the conversation.")
    return text

def user(topic: dict) -> str:
    return (f"Today is {time.strftime('%Y-%m-%d')}.\n\nFOCUS JURISDICTION: {topic['jurisdiction']}\n\n"
            f"The question for this article has already been chosen by the operator; research THIS question and do not "
            f"replace it with another: {topic['question']}\n\nALREADY COVERED (do not repeat):\n- nothing yet")

def add(tally, usage):
    tally["input"] += usage.input_tokens or 0
    tally["output"] += usage.output_tokens or 0
    tally["cache_read"] += getattr(usage, "cache_read_input_tokens", 0) or 0
    tally["cache_write"] += getattr(usage, "cache_creation_input_tokens", 0) or 0
    st = getattr(usage, "server_tool_use", None)
    if st:
        tally["searches"] += getattr(st, "web_search_requests", 0) or 0
        tally["fetches"] += getattr(st, "web_fetch_requests", 0) or 0
        tally["code_runs"] += getattr(st, "execution_time_seconds", 0) or 0  # seconds of code execution billed

def dollars(t):
    pi, po, pr, pw = PRICE
    return (t["input"] * pi + t["output"] * po + t["cache_read"] * pr + t["cache_write"] * pw) / 1e6

async def run(client, arm: str, topic: dict):
    tag = f"{topic['id']}-{arm}"
    tally = dict(calls=0, input=0, output=0, cache_read=0, cache_write=0, searches=0, fetches=0, code_runs=0.0)
    messages = [{"role": "user", "content": user(topic)}]
    kwargs = dict(model=MODEL, max_tokens=16000, system=system(arm), tools=tools(arm),
                  output_config={"effort": "high"}, extra_body={"cache_control": {"type": "ephemeral"}})
    texts, urls, blocks_log, container = [], [], [], None
    t0 = time.time()
    for _ in range(MAX_RESUMES + 1):
        if container:
            kwargs["container"] = container
        resp = await client.messages.create(messages=messages, **kwargs)
        tally["calls"] += 1
        add(tally, resp.usage)
        if getattr(resp, "container", None):
            container = resp.container.id
        for b in resp.content:
            kind = getattr(b, "type", "")
            blocks_log.append(kind)
            if kind == "text":
                texts.append(b.text)
                for c in getattr(b, "citations", None) or []:
                    if getattr(c, "url", None): urls.append(c.url)
            elif kind == "web_search_tool_result" and isinstance(b.content, list):
                urls += [i.url for i in b.content if getattr(i, "url", None)]
            elif kind == "web_fetch_tool_result" and getattr(b.content, "url", None):
                urls.append(b.content.url)
        if resp.stop_reason == "pause_turn":
            messages = [messages[0], {"role": "assistant", "content": resp.content}]
            continue
        break
    notes = "\n".join(texts).strip()
    result = dict(arm=arm, topic=topic["id"], model=MODEL, seconds=round(time.time() - t0), stop=resp.stop_reason,
                  usage=tally, dollars=round(dollars(tally), 3), notes_words=len(notes.split()),
                  urls=sorted(set(urls)), block_kinds={k: blocks_log.count(k) for k in set(blocks_log)})
    (OUT / f"{tag}-notes.md").write_text(notes)
    (OUT / f"{tag}-result.json").write_text(json.dumps(result, indent=2))
    print(f"{tag}: ${result['dollars']} {tally['calls']} calls {result['seconds']}s "
          f"cr {tally['cache_read']:,} cw {tally['cache_write']:,} out {tally['output']:,} "
          f"search {tally['searches']} fetch {tally['fetches']} code {tally['code_runs']}s words {result['notes_words']}", flush=True)
    return result

async def main():
    key = dotenv_values(LAB / ".env").get("ANTHROPIC_API_KEY")
    assert key, "no key"
    client = anthropic.AsyncAnthropic(api_key=key, max_retries=3)
    arms = sys.argv[1:] or ["A", "B"]
    jobs = [run(client, arm, t) for t in TOPICS for arm in arms]
    results = await asyncio.gather(*jobs, return_exceptions=True)
    for r in results:
        if isinstance(r, Exception):
            print("FAILED:", type(r).__name__, str(r)[:300], flush=True)

asyncio.run(main())
