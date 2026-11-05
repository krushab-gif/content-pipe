"""Convert a wb_call.py result (text or file kind) into render_chat.py exchange JSON files.
Usage: python3 to_exchange.py result.json out_prefix
Markdown handling: tables -> table blocks, -/*/1. lists -> bullets, #/bold-only lines -> headings, else paragraphs.
Inline markdown is flattened to plain text (the replica renders textContent): **bold** -> bold text, [t](url) -> t."""
import json, re, sys

def m2s(sec):
    sec = int(round(sec)); return f"{sec // 60}:{sec % 60:02d}"

def inline(s):
    s = re.sub(r"\[([^\]]+)\]\(([^()]|\([^)]*\))+\)", r"\1", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s); s = re.sub(r"__(.+?)__", r"\1", s)
    s = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return s.strip()

def md_blocks(md):
    blocks, para, bullets, table = [], [], [], []
    def flush():
        nonlocal para, bullets, table
        if para: blocks.append({"type": "paragraph", "text": inline(" ".join(para))}); para = []
        if bullets: blocks.append({"type": "bullets", "items": bullets}); bullets = []
        if table: blocks.append({"type": "table", "rows": table}); table = []
    for raw in (md or "").splitlines():
        line = raw.rstrip()
        st = line.strip()
        if not st or re.fullmatch(r"-{3,}|\*{3,}", st):
            if bullets: continue  # blank line inside a list: keep the list together
            flush(); continue
        if st.startswith("|"):
            if para or bullets: 
                t = table; table = []; flush(); table = t
            cells = [inline(c) for c in st.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c): continue
            table.append(cells); continue
        if table: flush()
        m = re.match(r"^(#{1,6})\s+(.*)", st)
        if m or re.fullmatch(r"\*\*[^*]+\*\*:?", st):
            flush(); blocks.append({"type": "heading", "text": inline(m.group(2) if m else st)}); continue
        m = re.match(r"^(?:[-*+]|\d+[.)])\s+(.*)", st)
        if m:
            if para: t = bullets; bullets = []; flush(); bullets = t
            bullets.append(inline(m.group(1))); continue
        if bullets and raw.startswith("  "):
            bullets[-1] += " " + inline(st); continue
        if bullets: flush()
        para.append(st)
    flush()
    return blocks

def tasks_for(md, caps, kind, follow=False):
    if kind == "text":
        t = ["Read the question and identify the governing rules"]
        if "web_search" in (caps or []): t.append("Searched the web for primary sources")
        t.append("Drafted the answer with citations" if re.search(r"\]\(https?://", md or "") else "Drafted the answer"); return t
    if follow:
        return ["Reviewed the citation table from the previous answer", "Listed open items with owners and sign-off", "Drafted the one-page verification note"]
    t = ["Read the draft submissions and list every authority cited", "Compared each quotation and citation against the attached copies"]
    if "web_search" in (caps or []): t.append("Researched Indian law for context")
    t.append("Flagged unverified authorities and internal inconsistencies"); return t

def main():
    res = json.load(open(sys.argv[1])); pre = sys.argv[2]
    FILES = ["draft-written-submissions-harbor-test-v-example-co.docx", "judgment-copy-northwind-test-traders-v-example-logistics.docx", "judgment-copy-lakeside-sample-finance-v-test-valley-constructions.docx"]
    outs = []
    if res["kind"] == "text":
        c = res["call"]; caps = (c["body"].get("workbench") or {}).get("capabilities_used")
        q = res["question"]
        outs.append({"header": q[:60] + ("…" if len(q) > 60 else ""), "question": q, "files": [], "mode": "Standard",
                     "tasks": tasks_for(res["text"], caps, "text"), "elapsed": m2s(c["seconds"]), "answer": md_blocks(res["text"]), "file_card": None})
    else:
        for t in res.get("turns", []):
            b = t["call"]["body"] if isinstance(t["call"]["body"], dict) else {}
            caps = (b.get("workbench") or {}).get("capabilities_used") or b.get("capabilitiesUsed")
            fc = None
            for k in ("documents", "files", "attachments", "artifacts", "outputs"):
                v = b.get(k)
                if isinstance(v, list) and v and isinstance(v[0], dict):
                    nm = v[0].get("name") or v[0].get("filename") or v[0].get("title")
                    sz = v[0].get("sizeBytes") or v[0].get("size") or 0
                    if nm and nm not in FILES: fc = {"name": nm, "size": f"{round(sz / 1024)} KB" if sz else ""}
            outs.append({"header": "Pre-filing citation check, Harbor Test v Example Co", "question": t["prompt"],
                         "files": FILES if t["n"] == 1 else [], "mode": "Standard",
                         "tasks": tasks_for(t["text"], caps, "file", follow=t["n"] > 1), "elapsed": m2s(t["call"]["seconds"]),
                         "answer": md_blocks(t["text"] or "(no text returned)"), "file_card": fc})
    for i, ex in enumerate(outs, 1):
        p = f"{pre}-turn{i}.exchange.json" if res["kind"] == "file" else f"{pre}.exchange.json"
        json.dump(ex, open(p, "w"), indent=1, ensure_ascii=False); print("wrote", p, len(ex["answer"]), "blocks")

if __name__ == "__main__":
    main()
