"""Phase c: inspect the attachment chip above the composer and remove OUR probe file. No message sent."""
import asyncio, json, re, sys
from pathlib import Path
sys.path.insert(0, "/srv")
from app.config import load_settings
from app.pipeline.browser import PlaywrightSession
from app.pipeline.credentials import Credentials
OUT = Path("/data/output/experiments/irys-load")
CHIP_JS = """() => { const el = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && /probe-note/.test(e.textContent||''));
  if (!el) return null; let box = el; for (let i=0;i<4;i++){ if (box.parentElement) box = box.parentElement; }
  const btns = [...box.querySelectorAll('button, [role=button], svg')].map(b => { const r=b.getBoundingClientRect(); return {tag:b.tagName, aria:b.getAttribute('aria-label'), cls:(b.getAttribute('class')||'').toString().slice(0,60), x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2), w:Math.round(r.width)} });
  return {html: box.outerHTML.replace(/<svg[\\s\\S]*?<\\/svg>/g,'<svg/>').slice(0,2500), btns} }"""
MODE_JS = """() => [...document.querySelectorAll('button')].filter(b => /^(Quick|Standard|Thorough)$/.test((b.innerText||'').trim())).map(b => ({text:b.innerText.trim(), name:b.getAttribute('aria-label'), pressed:b.getAttribute('aria-pressed'), state:b.getAttribute('data-state'), cls:b.className.slice(0,200), parentCls:(b.parentElement.className||'').slice(0,120)}))"""
async def main(slot):
    s = load_settings(); u, p = s.irys_accounts[slot - 1]
    async with PlaywrightSession(s, Credentials(u, p), lambda *a, **k: None) as sess:
        await sess.login(); await sess.open_home(); page = sess.page
        await page.wait_for_timeout(1500)
        print("MODES before:", json.dumps(await page.evaluate(MODE_JS), indent=1))
        std = page.locator('button', has_text=re.compile(r'^Standard$')); print("standard via has_text:", await std.count())
        if await std.count(): await std.first.click(); await page.wait_for_timeout(600)
        print("MODES after click:", json.dumps(await page.evaluate(MODE_JS), indent=1))
        chip = await page.evaluate(CHIP_JS); print("CHIP:", json.dumps(chip, indent=1))
        if not chip: print("no chip; nothing to remove"); return
        await page.screenshot(path=str(OUT / "compose-c0-chip.png"))
        # hover the chip then re-dump (remove controls often appear on hover)
        el = page.locator('text=probe-note').first; await el.hover(); await page.wait_for_timeout(500)
        chip2 = await page.evaluate(CHIP_JS); print("CHIP after hover:", json.dumps(chip2["btns"], indent=1))
        await page.screenshot(path=str(OUT / "compose-c1-hover.png"))
        cands = [b for b in chip2["btns"] if b["tag"] == "BUTTON" and b["w"] and b["w"] < 40]
        print("remove candidates:", cands)
        if cands:
            await page.mouse.click(cands[-1]["x"], cands[-1]["y"]); await page.wait_for_timeout(1500)
            print("CHIP after click:", json.dumps(await page.evaluate(CHIP_JS) and 'STILL THERE' or 'gone'))
            await page.screenshot(path=str(OUT / "compose-c2-after-remove.png"))
            await sess.open_home(); await page.wait_for_timeout(1500)
            print("after reload:", await page.evaluate(CHIP_JS) and 'STILL THERE' or 'gone')
asyncio.run(main(int(sys.argv[1])))
