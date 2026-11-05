"""Irys concurrency probes, run inside the lab container. No model calls, no credentials printed.

  probe  <slot>            one chat: does deterministic send work; timings
  reload <slot>            two chats at once: one left alone, one whose tab leaves and comes back mid-answer
  load   <slot> <n>        n chats at once in n tabs on one account: start delay and finish time per chat

Writes JSON lines to /data/output/experiments/irys-load/<stamp>-<test>.jsonl. Accounts are named by slot number only.
"""
import asyncio, json, re, sys, time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/srv")
from app.config import load_settings
from app.pipeline.browser import PlaywrightSession, CONVERSATION_JS, IRYS_DONE
from app.pipeline.credentials import Credentials

OUT = Path("/data/output/experiments/irys-load"); OUT.mkdir(parents=True, exist_ok=True)
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
PROMPT = ("Summarise the key obligations for an employer with 300 workers under the standing orders provisions of "
          "India's Industrial Relations Code 2020, with citations to the sections relied on. Variant {k}.")
CHAT_TIMEOUT_S = 15 * 60

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def log(test, **rec):
    rec = {"ts": now(), **rec}
    print(json.dumps(rec), flush=True)
    with open(OUT / f"{STAMP}-{test}.jsonl", "a") as fh: fh.write(json.dumps(rec) + "\n")

async def new_chat_send(tab, k, test, label):
    page = tab.page
    await tab.open_home()
    box = page.locator('textarea, [contenteditable="true"]').first
    await box.wait_for(state="visible", timeout=30000)
    std = page.get_by_role("button", name=re.compile(r"^Standard$"))
    try:
        if await std.count(): await std.first.click(timeout=5000)
    except Exception as exc: log(test, label=label, note="standard button: " + type(exc).__name__)
    await box.click(); await page.keyboard.type(PROMPT.format(k=k), delay=5)
    sent = time.monotonic(); await page.keyboard.press("Enter")
    for _ in range(40):
        if await tab.in_chat(): break
        await page.wait_for_timeout(500)
    else:
        send_btn = page.get_by_role("button", name=re.compile("send", re.I))
        if await send_btn.count(): await send_btn.first.click(); sent = time.monotonic()
        for _ in range(40):
            if await tab.in_chat(): break
            await page.wait_for_timeout(500)
    log(test, label=label, event="sent", in_chat=await tab.in_chat(), url_path=page.url.split("/", 3)[-1][:60])
    if not await tab.in_chat():
        await page.screenshot(path=str(OUT / f"{STAMP}-{test}-{label}-nosend.png"))
    return sent, page.url

async def watch(tab, test, label, sent, deadline_s=CHAT_TIMEOUT_S, hook=None):
    page = tab.page; started = finished = None; last_len = 0; polls = 0
    while time.monotonic() - sent < deadline_s:
        if hook: await hook(time.monotonic() - sent)
        try: msgs = await page.evaluate(CONVERSATION_JS) or []
        except Exception: msgs = []
        polls += 1
        last = msgs[-1] if msgs else None
        if last and last["role"] == "assistant":
            if started is None:
                started = time.monotonic(); log(test, label=label, event="started", after_s=round(started - sent, 1))
            if len(last["text"]) != last_len:
                last_len = len(last["text"])
            m = IRYS_DONE.search(last["text"])
            if m:
                finished = time.monotonic()
                log(test, label=label, event="finished", after_s=round(finished - sent, 1), irys_shown=m.group(2),
                    tasks=int(m.group(1)), answer_chars=len(last["text"]), polls=polls)
                return {"label": label, "start_s": round(started - sent, 1), "finish_s": round(finished - sent, 1), "irys": m.group(2)}
            if re.search(r"encountered an error|something went wrong", last["text"], re.I):
                log(test, label=label, event="error_text", after_s=round(time.monotonic() - sent, 1)); 
        await page.wait_for_timeout(3000)
    await page.screenshot(path=str(OUT / f"{STAMP}-{test}-{label}-timeout.png"))
    log(test, label=label, event="timeout", started=started is not None, after_s=round(time.monotonic() - sent, 1))
    return {"label": label, "start_s": None if started is None else round(started - sent, 1), "finish_s": None}

async def session_for(slot):
    s = load_settings(); u, p = s.irys_accounts[slot - 1]
    return s, PlaywrightSession(s, Credentials(u, p), lambda *a, **k: None)

async def probe(slot):
    s, sess = await session_for(slot)
    async with sess:
        await sess.login(); log("probe", event="signed_in", slot=slot)
        sent, _ = await new_chat_send(sess, 1, "probe", "c1")
        print(await watch(sess, "probe", "c1", sent))

async def load(slot, n):
    s, sess = await session_for(slot)
    async with sess:
        await sess.login(); log("load", event="signed_in", slot=slot, chats=n)
        tabs = [await sess.open_tab() for _ in range(n)]
        sends = []
        t0 = time.monotonic()
        for i, tab in enumerate(tabs, 1):
            sent, _ = await new_chat_send(tab, 100 * n + i, "load", f"c{i}"); sends.append(sent)
        log("load", event="all_sent", after_s=round(time.monotonic() - t0, 1))
        results = await asyncio.gather(*(watch(t, "load", f"c{i}", sd) for i, (t, sd) in enumerate(zip(tabs, sends), 1)))
        log("load", event="summary", chats=n, results=results)

async def reload_test(slot):
    s, sess = await session_for(slot)
    async with sess:
        await sess.login(); log("reload", event="signed_in", slot=slot)
        a, b = await sess.open_tab(), await sess.open_tab()
        sa, _ = await new_chat_send(a, 201, "reload", "control")
        sb, url_b = await new_chat_send(b, 202, "reload", "leaver")
        state = {"left": False, "back": False}
        async def hook(elapsed):
            if not state["left"] and elapsed > 20:
                state["left"] = True; log("reload", label="leaver", event="left_chat", after_s=round(elapsed, 1))
                await b.page.goto(s.app_url, wait_until="domcontentloaded")
            elif state["left"] and not state["back"] and elapsed > 80:
                state["back"] = True; log("reload", label="leaver", event="came_back", after_s=round(elapsed, 1))
                await b.page.goto(url_b, wait_until="domcontentloaded")
        results = await asyncio.gather(watch(a, "reload", "control", sa), watch(b, "reload", "leaver", sb, hook=hook))
        log("reload", event="summary", results=results)

if __name__ == "__main__":
    cmd, slot = sys.argv[1], int(sys.argv[2])
    if cmd == "probe": asyncio.run(probe(slot))
    elif cmd == "load": asyncio.run(load(slot, int(sys.argv[3])))
    elif cmd == "reload": asyncio.run(reload_test(slot))
