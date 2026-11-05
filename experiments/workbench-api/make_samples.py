"""Rebuild the sample .docx files of a finished article from its demo plan (synthetic documents only).
Run inside the lab container:  python /srv/experiments/workbench-api/make_samples.py <demo-plan.json> <out-dir>"""
import json, sys, pathlib
from docx import Document
plan = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for d in plan["documents"]:
    doc = Document(); doc.add_heading(d["title"], level=1)
    for p in d["paragraphs"]: doc.add_paragraph(p)
    doc.save(out / d["filename"]); print("wrote", d["filename"])
json.dump({"irys_prompt": plan["irys_prompt"], "follow_ups": plan["follow_ups"], "mode_hint": plan["mode_hint"],
           "files": [d["filename"] for d in plan["documents"]]}, open(out / "case.json", "w"), indent=2)
