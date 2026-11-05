"""Topic ledger in STATE_DIR/topics.json: what has been researched and written, across runs.

It does two jobs for now: keeps the research stage off questions already covered, and rotates
the focus jurisdiction (US, UK, India) to whichever was used least recently. Category balance and
"when may a topic be revisited" can grow from the same file later.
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
# When a run has more articles than jurisdictions, each article also gets a practice area so parallel research
# does not land on the same question.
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
        """The focus jurisdiction used least recently (never-used ones first, in the listed order)."""
        last: dict[str, str] = {}
        for e in self._load():
            if e.get("focus") in JURISDICTIONS:
                last[e["focus"]] = max(last.get(e["focus"], ""), e.get("at", ""))
        return min(JURISDICTIONS, key=lambda j: (last.get(j, ""), JURISDICTIONS.index(j)))

    def plan_focus(self, count: int, skip: int = 0) -> list[tuple[str, str | None]]:
        """(jurisdiction, practice area or None) for each article of a run, decided up front because the articles
        research in parallel and cannot see each other's choices. Jurisdictions go least recently used first.

        `skip` is how many articles other runs still have in flight: this run's plan continues the rotation after
        them (plan_focus(n, skip=k) == plan_focus(n + k)[k:]), so two overlapping runs do not research the same
        jurisdiction and practice area at the same moment. The ledger file itself does the rest: every question a
        run records is in the next research call's ALREADY COVERED list, whichever run or account it came from."""
        last: dict[str, str] = {}
        for e in self._load():
            if e.get("focus") in JURISDICTIONS:
                last[e["focus"]] = max(last.get(e["focus"], ""), e.get("at", ""))
        order = sorted(JURISDICTIONS, key=lambda j: (last.get(j, ""), JURISDICTIONS.index(j)))
        plan = []
        for i in range(skip, skip + count):
            area = AREAS[i % len(AREAS)] if skip + count > len(JURISDICTIONS) else None
            plan.append((order[i % len(order)], area))
        return plan

    def covered(self) -> list[str]:
        """Questions to avoid: every finished article, plus recent attempts that did not finish."""
        cutoff = (_now() - RETRY_WINDOW).isoformat()
        out = []
        for e in self._load():
            if e.get("status") == "done" or e.get("at", "") >= cutoff:
                out.append(f"{e.get('question') or e.get('topic')} ({e.get('jurisdiction', '')})")
        return out

    def record(self, *, run_id: str, article: int, focus: str, brief: dict[str, Any]) -> None:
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
            entries.append(entry)
            self._save(entries)

    def finish(self, *, run_id: str, article: int, title: str) -> None:
        with self._locked():
            entries = self._load()
            for e in entries:
                if e.get("run") == run_id and e.get("article") == article:
                    e.update(status="done", title=title, done_at=_now().isoformat(timespec="seconds"))
            self._save(entries)
