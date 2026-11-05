"""Topic ledger in STATE_DIR/topics.json: what has been researched and written, across runs.

It keeps the research stage off questions already covered. It used to rotate the focus jurisdiction
(US, UK, India) as well; that rotation is gone. The reader is always a United States legal team, and the
topic pre-pass decides per article whether a question is domestic or a cross-border exposure (UK or India
law) within a small allowance. Category balance and "when may a topic be revisited" can grow from the
same file later.
"""

from __future__ import annotations

import fcntl
import json
import os
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

JURISDICTIONS = ("United States", "United Kingdom", "India")
RETRY_WINDOW = timedelta(days=3)
# Kept, but not applied: plan_focus no longer narrows an article to a practice area. The five below are too few and
# too broad to be a useful editorial filter, and they were rejecting good questions; ALREADY COVERED is what actually
# prevents duplicates. They stay here so a future pipeline aimed at one domain can switch the filter back on.
AREAS = (
    "employment and workplace",
    "data protection and privacy",
    "corporate, commercial and contracts",
    "financial services and consumer regulation",
    "litigation and disputes",
)  # a researched-but-unfinished question is skipped for this long


def _now() -> datetime:
    return datetime.now(timezone.utc)


# Which copy of the pipeline wrote an entry. Production entries have no "source" field; the lab
# sets PIPELINE_SOURCE=lab in its compose file. The ledger file itself is shared between the two.
SOURCE = os.environ.get("PIPELINE_SOURCE", "").strip() or None


class Ledger:
    def __init__(self, state_dir: Path):
        self.path = state_dir / "topics.json"

    @contextmanager
    def _locked(self):
        """Hold an exclusive lock on the ledger while reading and writing it, so two containers
        sharing the same file cannot overwrite each other's entries."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock = self.path.with_suffix(".lock")
        with open(lock, "w") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def _load(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def _save(self, entries: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def next_jurisdiction(self) -> str:
        """The focus jurisdiction for an article the pre-pass did not plan: always the United States.

        Until 2026-10-29 this rotated US, UK, India to whichever was least recently used. Rotation was a
        duplicate-avoidance device and never prevented a duplicate; the pre-pass does that now. UK and India
        articles are chosen by the pre-pass as exposures of a US reader, never by turn-taking."""
        return JURISDICTIONS[0]

    def plan_focus(self, count: int, skip: int = 0) -> list[tuple[str, str | None]]:
        """(jurisdiction, practice area or None) for each article of a run, decided up front because the articles
        research in parallel and cannot see each other's choices.

        Every slot opens on the United States. This is the fallback the article keeps if the pre-pass fails; when
        the pre-pass succeeds it overwrites the slot with the jurisdiction of the candidate it chose, which is the
        United States for a domestic question and the United Kingdom or India for a cross-border one. The fixed
        US, UK, India cycle that used to live here is gone: see next_jurisdiction.

        The practice area is always None: see AREAS above. Duplicate protection comes from the ledger file, not
        from the area filter. Every question a run records is in the next research call's ALREADY COVERED list,
        whichever run or account it came from.

        `skip` is kept for callers that counted other runs' articles in flight; with no rotation it changes
        nothing."""
        return [(JURISDICTIONS[0], None) for _ in range(count)]

    def covered_entries(self) -> list[dict[str, Any]]:
        """Articles to avoid: every finished one, plus recent attempts that did not finish."""
        cutoff = (_now() - RETRY_WINDOW).isoformat()
        return [e for e in self._load() if e.get("status") == "done" or e.get("at", "") >= cutoff]

    def covered(self) -> list[str]:
        """The same, as lines for a prompt: the question and the article's focus (one of JURISDICTIONS). The brief's
        own jurisdiction wording is free text ("United States (federal)") and is not used here."""
        return [f"{e.get('question') or e.get('topic')} ({e.get('focus') or ''})" for e in self.covered_entries()]

    def record(self, *, run_id: str, article: int, focus: str, brief: dict[str, Any], flavour: str | None = None) -> None:
        """`flavour` is additive: a sector run tags its entry, the general run (and production, which never sends
        one) writes the same entry as before. Every entry feeds ALREADY COVERED whichever flavour wrote it."""
        with self._locked():
            entries = self._load()
            entry: dict[str, Any] = {
                "at": _now().isoformat(timespec="seconds"),
                "run": run_id,
                "article": article,
                "focus": focus,
                "jurisdiction": brief.get("jurisdiction", ""),
                "topic": brief.get("topic", ""),
                "question": brief.get("target_question", ""),
                "status": "researched",
            }
            if SOURCE:
                entry["source"] = SOURCE
            if flavour and flavour != "default":
                entry["flavour"] = flavour
            entries.append(entry)
            self._save(entries)

    def finish(self, *, run_id: str, article: int, title: str) -> None:
        with self._locked():
            entries = self._load()
            for e in entries:
                if e.get("run") == run_id and e.get("article") == article:
                    e.update(status="done", title=title, done_at=_now().isoformat(timespec="seconds"))
            self._save(entries)
