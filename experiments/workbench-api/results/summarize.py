"""Build calls table (markdown) from all result JSONs. Usage: python3 summarize.py > calls-table.md"""
import json, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rows = ["| Call | Step | HTTP | Seconds | Body keys | X-Workbench headers | Tokens (in / cached / out / reasoning) | Capabilities | Reply chars |",
        "|---|---|---|---|---|---|---|---|---|"]
def hdr(h): return "; ".join(f"{k.replace('X-Workbench-','')}={v}" for k, v in sorted(h.items())) or "-"
for f in sorted(glob.glob("usage-*.json")) + sorted(glob.glob("q*.json")) + sorted(glob.glob("case-run*.json")):
    if f.endswith(".exchange.json"): continue
    d = json.load(open(f)); name = f[:-5]
    if d.get("kind") == "text":
        c = d["call"]; b = c["body"]; u = b.get("usage") or {}
        tok = f"{u.get('prompt_tokens')} / {(u.get('prompt_tokens_details') or {}).get('cached_tokens')} / {u.get('completion_tokens')} / {(u.get('completion_tokens_details') or {}).get('reasoning_tokens')}"
        rows.append(f"| {name} | chat completion | {c['status']} | {c['seconds']} | {', '.join(b.keys())} | {hdr(c['headers'])} | {tok} | {', '.join((b.get('workbench') or {}).get('capabilities_used') or []) or 'none'} | {len(d.get('text') or '')} |")
    elif d.get("kind") == "file":
        for s in d["steps"]:
            if s["step"] == "delete_session": continue
            rows.append(f"| {name} | {s['step']} | {s['status']} | {s['seconds']} | {', '.join((s['body'] or {}).keys())} | {hdr(s['headers'])} | - | - | - |")
        for t in d.get("turns", []):
            c = t["call"]; b = c["body"] if isinstance(c["body"], dict) else {}; u = b.get("usage") or {}
            tok = f"{u.get('inputTokens')} / {u.get('cachedInputTokens')} / {u.get('outputTokens')} / {u.get('reasoningTokens')}"
            files = "; ".join(f"{x.get('filename')} ({x.get('sizeBytes')} B)" for x in b.get("files") or [])
            rows.append(f"| {name} | turn {t['n']}{' (follow-up)' if t['n'] > 1 else ''} | {c['status']} | {c['seconds']} | {', '.join(t.get('body_keys') or [])} | {hdr(c['headers'])} | {tok} | {', '.join(b.get('capabilitiesUsed') or []) or 'none'} | {len(t.get('text') or '')}{' + file: ' + files if files else ''} |")
        dl = [s for s in d["steps"] if s["step"] == "delete_session"]
        if dl: rows.append(f"| {name} | delete_session | {dl[0]['status']} | {dl[0]['seconds']} | {', '.join((dl[0]['body'] or {}).keys())} | {hdr(dl[0]['headers'])} | - | - | - |")
        rows.append(f"| {name} | **total wall clock** | | **{d['total_seconds']}** | | | | | |")
    else:
        c = d; rows.append(f"| {name} | GET /usage | {c.get('status')} | {c.get('seconds')} | {', '.join((c.get('body') or {}).keys())} | {hdr(c.get('headers') or {})} | - | - | - |")
print("\n".join(rows))
