"""Compose probe: learn the Workbench attach dialog and mode buttons WITHOUT sending a message.
  python compose_probe.py <slot> a     open dialog, set one dummy file, dump buttons + screenshots (stops there)
  python compose_probe.py <slot> b     same, then try to confirm the dialog, dump the composer, remove our file, dump again
No model calls. Output: /data/output/experiments/irys-load/compose-*.png and compose-<phase>.json (DOM dumps, no emails).
"""
import asyncio, json, re, sys
from pathlib import Path
sys.path.insert(0, "/srv")
from app.config import load_settings
from app.pipeline.browser import PlaywrightSession
from app.pipeline.credentials import Credentials
from app.pipeline.docx_builder import build_docx

OUT = Path("/data/output/experiments/irys-load"); OUT.mkdir(parents=True, exist_ok=True)
DOC = OUT / "probe-note.docx"
BUTTONS_JS = """() => [...document.querySelectorAll('button, [role=button], [role=tab], input[type=file]')].map(b => {
  const r = b.getBoundingClientRect();
  if (r.width === 0 && b.tagName !== 'INPUT') return null;
  return {tag: b.tagName, text: (b.innerText||'').trim().slice(0,40), aria: b.getAttribute('aria-label'),
          role: b.getAttribute('data-role'), pressed: b.getAttribute('aria-pressed'), state: b.getAttribute('data-state'),
          sel: b.getAttribute('aria-selected'), cls: (b.className||'').toString().slice(0,80), id: b.id,
          multiple: b.hasAttribute('multiple'), x: Math.round(r.x + r.width/2), y: Math.round(r.y + r.height/2),
          inDialog: !!b.closest('[role=dialog]')};
}).filter(Boolean)"""
COMPOSER_JS = """() => { const t = document.querySelector('textarea'); const f = t && t.closest('form') || t && t.parentElement.parentElement.parentElement;
  return f ? f.innerText.slice(0, 1500) : null }"""

def scrub(s): return re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<email>", json.dumps(s, indent=1))

async def dump(page, name):
    data = {"url_path": page.url.split("/", 3)[-1][:60], "buttons": await page.evaluate(BUTTONS_JS), "composer_text": await page.evaluate(COMPOSER_JS)}
    (OUT / f"compose-{name}.json").write_text(scrub(data)); await page.screenshot(path=str(OUT / f"compose-{name}.png"))
    print(f"--- {name}: {len(data['buttons'])} buttons; composer text: {json.dumps((data['composer_text'] or '')[:300])}")
    for b in data["buttons"]:
        if b["inDialog"] or b["role"] or b["tag"] == "INPUT" or re.search(r"quick|standard|thorough|attach|send|remove|done|upload|cancel|close", (b["text"] or "") + (b["aria"] or ""), re.I):
            print("   ", {k: v for k, v in b.items() if v not in (None, "", False)})

async def main(slot, phase):
    build_docx(DOC, "Probe note", [{"type": "paragraph", "text": "Probe file from the pipeline lab. Safe to delete."}])
    s = load_settings(); u, p = s.irys_accounts[slot - 1]
    async with PlaywrightSession(s, Credentials(u, p), lambda *a, **k: None) as sess:
        await sess.login(); await sess.open_home(); page = sess.page
        await dump(page, "0-home")
        att = page.locator('[data-role=attachments-button]')
        print("attach buttons:", await att.count())
        await att.first.click(); await page.wait_for_timeout(1200)
        await dump(page, "1-dialog")
        inp = page.locator('input[type="file"]'); print("file inputs:", await inp.count())
        await inp.first.set_input_files(str(DOC)); await page.wait_for_timeout(3000)
        await dump(page, "2-after-set")
        if phase == "a": return
        # phase b: confirm/close the dialog the gentlest way: a button in the dialog whose text says attach/done/add/confirm, else Escape
        dlg = page.locator('[role=dialog]')
        confirm = dlg.get_by_role("button", name=re.compile(r"^(upload|attach|done|add|confirm)$", re.I))
        if await dlg.count() and await confirm.count():
            print("confirm button:", await confirm.first.inner_text()); await confirm.first.click()
        else:
            print("no confirm button; pressing Escape"); await page.keyboard.press("Escape")
        await page.wait_for_timeout(2000); await dump(page, "3-after-confirm")
        std = page.get_by_role("button", name=re.compile(r"^Standard$"))
        print("standard buttons:", await std.count())
        if await std.count(): await std.first.click(); await page.wait_for_timeout(800)
        await dump(page, "4-after-standard")
        # remove OUR file: a remove/x control next to its name
        chip = page.locator('text=probe-note').first
        if await chip.count():
            box = chip.locator('xpath=ancestor::*[.//button][1]')
            btns = box.locator('button')
            print("buttons in our chip's box:", await btns.count())
            for i in range(await btns.count()):
                b = btns.nth(i); print("   chip btn", i, repr((await b.inner_text())[:30]), b and await b.get_attribute("aria-label"))
            if await btns.count(): await btns.last.click(); await page.wait_for_timeout(1500)
        await dump(page, "5-after-remove")
        print("home reload check:"); await sess.open_home(); await page.wait_for_timeout(1500); await dump(page, "6-home-again")

asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
