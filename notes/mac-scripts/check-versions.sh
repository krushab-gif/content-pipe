#!/bin/bash
# Is the code that is ACTUALLY RUNNING the same as main?
#
# Files on disk tell you what someone wrote. Only this tells you what is
# happening to your articles. Run it after every pull, and any time you are
# about to trust that a fix is live.
#
#   bash ~/Desktop/irys-pipeline-lab/check-versions.sh

export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
REPO="$HOME/Desktop/irys-content-pipeline"

python3 - "$REPO" <<'PY'
import hashlib, json, os, subprocess, sys, tempfile

REPO = sys.argv[1]
# The lab is SUPPOSED to differ here. Anything else differing is drift.
EXPECTED_LAB_DIFFS = {
    "app/pipeline/ledger.py",   # shared-file lock, source tag, plan_focus(skip=)
    "app/config.py",            # MAX_PARALLEL_RUNS
    "app/runs.py",              # several runs at once, one per Irys account
    "app/main.py",              # 409 messages, can_start / active_runs in /api/status
    "app/publish/manager.py",   # publishing allowed while a run is going, one WordPress retry, publish_remaining
    # chat restructure (2026-10-21): code sends, watches and finishes Irys chats on one page per account; the model
    # only writes the demo report
    "app/pipeline/chat.py",
    "app/pipeline/demo.py",
    "app/pipeline/stages.py",
    "app/pipeline/agents.py",
    "app/pipeline/browser.py",
}

def sh(*cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def manifest_local(root):
    out = {}
    for base, _, files in os.walk(os.path.join(root, "app")):
        for f in files:
            if not f.endswith((".py", ".md")):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root)
            with open(p, "rb") as fh:
                out[rel] = hashlib.md5(fh.read()).hexdigest()
    return out

def manifest_container(name):
    r = sh("docker", "exec", name, "sh", "-c",
           r"cd /srv && find app -type f \( -name '*.py' -o -name '*.md' \) -exec md5sum {} +")
    if r.returncode != 0:
        return None
    out = {}
    for line in r.stdout.splitlines():
        if "  " in line:
            h, p = line.split("  ", 1)
            out[p.strip()] = h.strip()
    return out

def built(name):
    img = sh("docker", "inspect", name, "--format", "{{.Config.Image}}").stdout.strip()
    if not img:
        return "?"
    return sh("docker", "image", "inspect", img, "--format", "{{.Created}}").stdout.strip()[:10]

print()
print("=" * 62)
print("  Is the running pipeline the same as main?")
print("=" * 62)

# ---- 1. the folder on disk vs GitHub -------------------------------------
sh("git", "-C", REPO, "fetch", "--quiet", "--prune")
behind = sh("git", "-C", REPO, "rev-list", "--count", "HEAD..origin/main").stdout.strip() or "?"
print()
print("1. Your Desktop folder vs GitHub")
if behind == "0":
    print("   OK    up to date with main")
else:
    print(f"   STALE behind main by {behind} commit(s). Run: git -C {REPO} pull")

# ---- 2. the running containers vs main -----------------------------------
tmp = tempfile.mkdtemp()
tar = subprocess.Popen(["git", "-C", REPO, "archive", "origin/main"], stdout=subprocess.PIPE)
subprocess.run(["tar", "-x", "-C", tmp], stdin=tar.stdout)
tar.wait()
main = manifest_local(tmp)
if not main:
    print("\n   could not read main. Is the repo folder there?")
    sys.exit(1)

for label, cname, allowed in (
    ("2. PRODUCTION container (port 8000)", "irys-content-pipeline-pipeline-1", set()),
    ("3. LAB container (port 8001)", "irys-pipeline-lab-pipeline-1", EXPECTED_LAB_DIFFS),
):
    print()
    print(label)
    got = manifest_container(cname)
    if got is None:
        print("   NOT RUNNING")
        continue
    diffs = sorted(
        p for p in set(main) | set(got)
        if main.get(p) != got.get(p) and p not in allowed
    )
    expected = sorted(p for p in allowed if main.get(p) != got.get(p))
    if not diffs:
        print(f"   OK    running main's code (image built {built(cname)})")
    else:
        print(f"   STALE {len(diffs)} file(s) differ from main (image built {built(cname)})")
        print("         The fix you think is live is NOT live. Rebuild:")
        folder = REPO if "content-pipeline" in cname else f"{os.path.dirname(REPO)}/irys-pipeline-lab"
        print(f"         cd {folder} && docker compose up -d --build")
        for p in diffs[:8]:
            print(f"           - {p}")
        if len(diffs) > 8:
            print(f"           ... and {len(diffs) - 8} more")
    for p in expected:
        print(f"   note  {p} differs on purpose (lab change)")

print()
PY
