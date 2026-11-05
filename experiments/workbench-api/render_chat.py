"""Fill the verified Workbench chat replica (product-mock-ui skill, chat-page.html) with a real exchange and screenshot it.
Usage: python3 render_chat.py exchange.json out.png [height]
exchange.json: {"header": str, "question": str, "files": [name], "mode": "Standard", "tasks": [str], "elapsed": "0:38",
                "answer": [{"type": "paragraph"|"bullets"|"table", "text"|"items"|"rows": ...}], "file_card": {"name": str, "size": str} | null}"""
import json, pathlib, subprocess, sys, html as H
SRC = pathlib.Path.home() / ".claude/skills/product-mock-ui/references/components/chat-page.html"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
data = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); height = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
page = SRC.read_text()
inject = """
<script>
(function(){ try {
 const d = %s;
 const q = s => document.querySelector(s); const esc = s => String(s).replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
 document.documentElement.style.height='auto'; document.body.style.margin='0'; document.body.style.background='#FAF9F6';
 const pg = q('#chatPage'); pg.style.height = '%dpx'; pg.style.borderRadius='0'; pg.style.border='0';
 pg.querySelector('div span').textContent = d.header || (d.question.slice(0, 48) + '\\u2026');
 // sent message: one chip per attached file, then the bubble
 const sent = q('#sentMsg'); sent.style.opacity = 1; const chip = sent.children[0]; const bubble = sent.children[1];
 const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end';
 (d.files || []).forEach(f => { const c = chip.cloneNode(true); c.querySelector(':scope > div > div:first-child').textContent = f.length > 34 ? f.slice(0, 33) + '\\u2026' : f; c.querySelector('div.xs').textContent = f.split('.').pop().toUpperCase(); row.appendChild(c); });
 chip.remove(); sent.insertBefore(row, bubble); bubble.textContent = d.question; bubble.style.maxWidth = '640px'; bubble.style.lineHeight = '1.5';
 // reasoning card, finished state
 const rw = q('#reasonWrap'); rw.style.opacity = 1; q('#rverb').textContent = 'Reasoning complete';
 q('#rsub').textContent = 'Worked through ' + (d.tasks || []).length + ' tasks'; q('#rtime').textContent = d.elapsed || ''; q('#rcount').style.display = 'none';
 const tks = [...rw.querySelectorAll('.tk')]; const tpl = tks[0]; tks.forEach(t => t.remove());
 const card = rw.firstElementChild; const guide = card.lastElementChild; guide.remove();
 (d.tasks || []).forEach((name, i) => { const t = tpl.cloneNode(true); t.querySelector('.dot').style.opacity = 0; t.querySelector('.done').style.opacity = 1;
   const nm = t.querySelector('.tname'); nm.textContent = name; nm.style.color = 'var(--coco)'; const st = t.querySelector('.tstate'); st.textContent = 'DONE'; st.style.color = 'var(--primary)';
   const sub = t.querySelector('.tsub'); if (sub) sub.remove(); if (i === d.tasks.length - 1) t.querySelector('div > span:last-child').style.display = 'none'; card.appendChild(t); });
 card.appendChild(Object.assign(document.createElement('div'), {style: 'height:14px'}));
 // file card
 const fc = q('#fileCard'); if (d.file_card) { fc.style.opacity = 1; fc.querySelector('div[style*="flex:1"] > div:first-child').textContent = d.file_card.name; fc.querySelector('div[style*="flex:1"] div.xs').textContent = 'Word document \\u00b7 ' + (d.file_card.size || ''); } else fc.remove();
 // answer
 const rt = q('#respText'); rt.style.opacity = 1; rt.innerHTML = '';
 const P = 'font-size:14px;color:var(--coco);line-height:1.55;margin-bottom:10px';
 (d.answer || []).forEach(b => { let el;
   if (b.type === 'bullets') { el = document.createElement('div'); b.items.forEach(it => { el.insertAdjacentHTML('beforeend', '<div style="display:flex;gap:11px;align-items:flex-start;margin-bottom:7px"><span style="width:5px;height:5px;border-radius:999px;background:var(--primary);margin-top:8px;flex:0 0 5px"></span><span style="' + P + ';margin:0">' + esc(it) + '</span></div>'); }); el.style.marginBottom = '10px'; }
   else if (b.type === 'table') { el = document.createElement('table'); el.style.cssText = 'border-collapse:collapse;width:100%%;font-size:12.8px;color:var(--coco);margin:6px 0 14px;line-height:1.4';
     b.rows.forEach((r, i) => { const tr = document.createElement('tr'); r.forEach(c => { const td = document.createElement(i ? 'td' : 'th'); td.textContent = c; td.style.cssText = 'border:1px solid var(--border);padding:7px 9px;text-align:left;vertical-align:top' + (i ? '' : ';background:var(--cream);font-weight:500'); tr.appendChild(td); }); el.appendChild(tr); }); }
   else if (b.type === 'heading') { el = document.createElement('div'); el.textContent = b.text; el.style.cssText = 'font-size:15px;font-weight:500;color:var(--deep);margin:14px 0 8px'; }
   else { el = document.createElement('div'); el.textContent = b.text; el.style.cssText = P; }
   rt.appendChild(el); });
 // composer: empty, mode pill
 q('#pendChip').remove(); q('#ctext').textContent = ''; q('#toast').remove();
 const pills = [...q('#composerBar').querySelectorAll('div[style*="border-radius:999px"] > div')];
 pills.forEach(p => { const on = p.textContent.trim() === (d.mode || 'Standard'); p.style.background = on ? 'var(--primary)' : ''; p.style.color = on ? '#fff' : 'var(--muted)'; p.style.fontWeight = on ? '500' : ''; });
 const hint = q('#composerBar').querySelector('div.xs[style*="color:var(--muted)"]:not([style*="padding"])'); if (hint) hint.textContent = {Quick: 'Fast answers to direct questions.', Standard: 'Balanced research and drafting.', Thorough: 'Deep research and multi-step jobs.'}[d.mode || 'Standard'];
} catch (e) { document.body.insertAdjacentHTML('afterbegin', '<pre style="position:absolute;z-index:99;background:#fff;color:#b00;padding:8px;font:12px monospace">' + e.stack + '</pre>'); }
})();
</script>""" % (json.dumps(data), height)
filled = out.with_suffix(".html"); filled.write_text(page + inject)
subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2", f"--window-size=900,{height}", f"--screenshot={out}", f"file://{filled.resolve()}"], check=True, capture_output=True)
print("wrote", out)
