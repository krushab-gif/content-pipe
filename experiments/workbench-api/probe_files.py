"""One file-case run that tries to DOWNLOAD the generated Word note before the session is deleted."""
import json, os, sys, time, uuid, pathlib, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import wb_call as w
case = json.load(open("experiments/workbench-api/samples/case.json")); sd = pathlib.Path("experiments/workbench-api/samples")
out = {"attempts": []}; sid = None
def raw(method, path, headers=None):
    h = {"Authorization": f"Bearer {w.KEY}", "X-End-User": w.END_USER, **(headers or {})}
    r = urllib.request.Request(f"{w.BASE}{path}", method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()
try:
    mk = w.req("POST", "/sessions", b"{}", {"Content-Type": "application/json", "Idempotency-Key": uuid.uuid4().hex}); sid = mk["body"]["id"]
    body, ct = w.multipart([sd / f for f in case["files"]]); w.req("POST", f"/sessions/{sid}/documents", body, {"Content-Type": ct})
    for p in [case["irys_prompt"]] + case["follow_ups"]:
        tr = w.req("POST", f"/sessions/{sid}/turns", json.dumps({"message": p, "model": "balanced"}).encode(), {"Content-Type": "application/json"})
        out["attempts"].append({"turn_status": tr["status"], "seconds": tr["seconds"], "files": tr["body"].get("files")})
    fname = (out["attempts"][-1]["files"] or [{}])[0].get("filename")
    for path in [f"/sessions/{sid}/files", f"/files?sessionId={sid}", f"/sessions/{sid}/documents", f"/sessions/{sid}"]:
        s, h, b = raw("GET", path); out["attempts"].append({"GET": path, "status": s, "body": b[:700].decode("utf-8", "replace")})
    if fname:
        for path in [f"/sessions/{sid}/files/{fname}", f"/sessions/{sid}/files/{fname}/content", f"/sessions/{sid}/files/{fname}/download", f"/files/{fname}?sessionId={sid}"]:
            s, h, b = raw("GET", path)
            rec = {"GET": path, "status": s, "content_type": h.get("Content-Type"), "bytes": len(b)}
            if s == 200 and b[:2] == b"PK":
                dest = pathlib.Path("experiments/workbench-api/results/downloaded-" + fname); dest.write_bytes(b); rec["saved"] = str(dest)
            else:
                rec["body"] = b[:500].decode("utf-8", "replace")
            out["attempts"].append(rec)
            if "saved" in rec: break
finally:
    if sid: out["delete"] = w.req("DELETE", f"/sessions/{sid}")["status"]
pathlib.Path("experiments/workbench-api/results/files-probe-2.json").write_text(json.dumps(out, indent=2))
for a in out["attempts"]: print(json.dumps({k: v for k, v in a.items() if k != "body"})[:300], ("  BODY: " + a["body"][:200].replace("\n", " ")) if "body" in a else "")
