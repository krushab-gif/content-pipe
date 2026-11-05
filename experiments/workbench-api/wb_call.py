"""Call the Irys Workbench public API directly (no browser) and save the reply + timings.

Runs INSIDE the lab container so the key is read from the container environment only:
  docker compose run --rm --no-deps -v "$PWD/experiments:/srv/experiments" --entrypoint python pipeline \
      /srv/experiments/workbench-api/wb_call.py usage
      ... wb_call.py text "Your question" --tier balanced --out /srv/experiments/workbench-api/results/q1.json
      ... wb_call.py file --case /srv/experiments/workbench-api/samples/case.json --follow-up \
          --out /srv/experiments/workbench-api/results/case.json

Env: WORKBENCH_API_KEY (required), WORKBENCH_API_URL (optional).
The key is never printed, never written to the result file. Shape copied from the irys-website
free-tools client (src/lib/tools/workbench.ts): /openai/chat/completions for text,
/sessions -> /sessions/{id}/documents -> /sessions/{id}/turns -> DELETE /sessions/{id} for files.
"""
import argparse, json, mimetypes, os, pathlib, sys, time, uuid, urllib.request, urllib.error

BASE = (os.environ.get("WORKBENCH_API_URL") or "https://core.iqidis.ai/api/public/workbench/v1").rstrip("/")
KEY = os.environ.get("WORKBENCH_API_KEY")
END_USER = "eu_pipeline_lab_experiment"


def req(method, path, body=None, headers=None, timeout=600):
    h = {"Authorization": f"Bearer {KEY}", "X-End-User": END_USER}
    h.update(headers or {})
    r = urllib.request.Request(f"{BASE}{path}", data=body, method=method, headers=h)
    t0 = time.time()
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            raw = resp.read()
            return {"status": resp.status, "seconds": round(time.time() - t0, 1),
                    "headers": {k: v for k, v in resp.headers.items() if k.lower().startswith("x-workbench") or k.lower() == "retry-after"},
                    "body": _json(raw)}
    except urllib.error.HTTPError as e:
        raw = e.read()
        return {"status": e.code, "seconds": round(time.time() - t0, 1),
                "headers": {k: v for k, v in e.headers.items() if k.lower().startswith("x-workbench") or k.lower() == "retry-after"},
                "body": _json(raw), "error": True}


def _json(raw):
    try:
        return json.loads(raw)
    except Exception:
        return {"_non_json": raw[:500].decode("utf-8", "replace")}


def multipart(files):
    boundary = "----wb" + uuid.uuid4().hex
    out = bytearray()
    for p in files:
        p = pathlib.Path(p)
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        if p.suffix == ".docx":
            ctype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        out += f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{p.name}\"\r\nContent-Type: {ctype}\r\n\r\n".encode()
        out += p.read_bytes() + b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def cmd_usage(a):
    return req("GET", "/usage")


def cmd_text(a):
    body = json.dumps({"model": a.tier, "messages": [{"role": "user", "content": a.question}]}).encode()
    r = req("POST", "/openai/chat/completions", body,
            {"Content-Type": "application/json", "Idempotency-Key": uuid.uuid4().hex})
    text = None
    if r["status"] == 200:
        text = (r["body"].get("choices") or [{}])[0].get("message", {}).get("content")
    return {"kind": "text", "question": a.question, "tier": a.tier, "call": r, "text": text}


def cmd_file(a):
    case = json.load(open(a.case))
    sample_dir = pathlib.Path(a.case).parent
    out = {"kind": "file", "case": a.case, "tier": a.tier, "steps": []}
    sid = None
    try:
        mk = req("POST", "/sessions", b"{}", {"Content-Type": "application/json", "Idempotency-Key": uuid.uuid4().hex})
        out["steps"].append({"step": "create_session", **mk})
        sid = (mk["body"] or {}).get("id") if mk["status"] in (200, 201) else None
        if not sid:
            return out
        body, ctype = multipart([sample_dir / f for f in case["files"]])
        up = req("POST", f"/sessions/{sid}/documents", body, {"Content-Type": ctype})
        out["steps"].append({"step": "upload_documents", "files": case["files"], **up})
        if up["status"] not in (200, 201):
            return out
        prompts = [case["irys_prompt"]] + (case.get("follow_ups", []) if a.follow_up else [])
        out["turns"] = []
        for i, p in enumerate(prompts):
            tr = req("POST", f"/sessions/{sid}/turns", json.dumps({"message": p, "model": a.tier}).encode(),
                     {"Content-Type": "application/json"})
            txt = (tr["body"] or {}).get("text") if tr["status"] == 200 else None
            out["turns"].append({"n": i + 1, "prompt": p, "call": tr, "text": txt,
                                 "body_keys": sorted((tr["body"] or {}).keys()) if isinstance(tr["body"], dict) else None})
            if tr["status"] != 200:
                break
        return out
    finally:
        if sid:
            d = req("DELETE", f"/sessions/{sid}")
            out["steps"].append({"step": "delete_session", **d})


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("usage")
    t = sub.add_parser("text"); t.add_argument("question"); t.add_argument("--tier", default="balanced")
    f = sub.add_parser("file"); f.add_argument("--case", required=True); f.add_argument("--tier", default="balanced")
    f.add_argument("--follow-up", action="store_true")
    for s in (t, f, sub.choices["usage"]):
        s.add_argument("--out")
    a = ap.parse_args()
    if not KEY:
        print("WORKBENCH_API_KEY is not set in this environment. Add it to the lab .env and `docker compose up -d`.", file=sys.stderr)
        sys.exit(2)
    started = time.time()
    res = {"usage": cmd_usage, "text": cmd_text, "file": cmd_file}[a.cmd](a)
    res = {"base": BASE, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
           "total_seconds": round(time.time() - started, 1), **(res if isinstance(res, dict) else {"result": res})}
    s = json.dumps(res, indent=2, ensure_ascii=False)
    if a.out:
        pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.out).write_text(s)
        print(f"wrote {a.out}  ({res['total_seconds']}s)")
    else:
        print(s)


if __name__ == "__main__":
    main()
