"""Publishing for approved articles.

- WordPress.com: automatic, through its REST API.
- Medium: assisted. Medium has no API for new integrations and blocks automated browsers, so once the
  WordPress post is live the UI copies its URL and opens Medium's "Import a story" page in the operator's own
  browser. The operator imports and publishes there, then pastes the published Medium link back; it is
  checked and recorded here.
- LexBlog: no step; it reads the WordPress.com feed once the blog is accepted at lexblog.com/join.

Each article keeps output/<run>/article-NN-publish.json: one record per destination with status, URL, remote
id, time and error. Publishing again updates the WordPress post instead of duplicating it.
(app/publish/archive.py is kept for a later Internet Archive step but is not offered now.)
"""

from __future__ import annotations

import asyncio
from collections import deque
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..config import Settings
from ..pipeline.llm import LLMFactory
from . import wordpress
from .content import ContentError, load_article
from .wordpress import PublishError

ORDER = ("wordpress",)  # destinations the pipeline publishes to itself
LABELS = {"wordpress": "WordPress.com", "medium": "Medium", "lexblog": "LexBlog"}
MEDIUM_IMPORT = "https://medium.com/p/import"
# A published story: medium.com/@user/slug-<id>, medium.com/p/<id>, or <user>.medium.com/slug-<id>. Not the editor.
MEDIUM_POST = re.compile(r"^https://([a-z0-9-]+\.)?medium\.com/(?!.*/edit\b)\S*[0-9a-f]{10,12}/?(?:[?#].*)?$")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class PublishBusy(Exception):
    pass


class PublishRejected(Exception):
    """The request cannot run as asked (not configured, missing dependency). Message is for the operator."""


def destinations(settings: Settings) -> list[dict[str, Any]]:
    """What the UI offers, and why something is unavailable. Never includes secrets."""
    wp_ok = wordpress.configured(settings)
    return [
        {"key": "wordpress", "label": LABELS["wordpress"], "method": "API", "available": wp_ok,
         "sites": list(settings.wpcom_sites or ([settings.wpcom_site] if settings.wpcom_site else [])),
         "reason": "" if wp_ok else "Set WPCOM_SITE and WPCOM_TOKEN (or the app + Application Password) in .env."},
        {"key": "medium", "label": LABELS["medium"], "method": "Assisted", "available": wp_ok, "assisted": True,
         "import_url": MEDIUM_IMPORT,
         "reason": "Publish to WordPress.com first; then import that post on Medium and paste the published link here."},
        {"key": "lexblog", "label": LABELS["lexblog"], "method": "RSS", "available": False,
         "reason": "Automatic: LexBlog reads the WordPress.com feed once the blog is accepted at lexblog.com/join."},
    ]


class PublishManager:
    def __init__(self, settings: Settings, llm_factory: LLMFactory, runs: Any, wp_factory=None):
        self.settings = settings
        self.runs = runs  # RunManager: run lookup and log events
        self.wp_factory = wp_factory or (lambda s, site="": wordpress.WordPressCom(s, site=site))
        self.active: tuple[str, int] | None = None
        self._task: asyncio.Task | None = None
        self._queue: deque[tuple[str, int]] = deque()   # articles waiting for the one-at-a-time WordPress job
        self._worker: asyncio.Task | None = None

    # ---------- records ----------

    def _path(self, run_id: str, index: int) -> Path:
        return self.settings.output_dir / run_id / f"article-{index:02d}-publish.json"

    def record(self, run_id: str, index: int) -> dict[str, Any]:
        try:
            data = json.loads(self._path(run_id, index).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        data.setdefault("destinations", {})
        data["active"] = self.active == (run_id, index)
        return data

    def _save(self, run_id: str, index: int, data: dict[str, Any]) -> None:
        data = {k: v for k, v in data.items() if k != "active"}
        path = self._path(run_id, index)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)

    def _set(self, run_id: str, index: int, key: str, **fields: Any) -> dict[str, Any]:
        data = self.record(run_id, index)
        entry = data["destinations"].get(key, {})
        entry.update(fields, at=_now())
        data["destinations"][key] = entry
        self._save(run_id, index, data)
        return entry

    def _emit(self, run_id: str, message: str, level: str = "info") -> None:
        run = self.runs.get(run_id)
        if run:
            self.runs.emit(run, message, level=level, stage="publish")

    def _check_article(self, run_id: str, index: int) -> None:
        run = self.runs.get(run_id)
        if not run or not any(a["index"] == index for a in run.articles):
            raise PublishRejected("That article does not exist or is not finished.")

    # ---------- WordPress (automatic) ----------

    def site_for(self, run_id: str, index: int, preferred: str = "") -> str:
        """Which WordPress site this article belongs to.

        Once a post exists the site is settled: the remote id only means anything on the site holding it, so a
        retry or an edit has to go back to the same place. Only a first publish takes the caller's choice."""
        recorded = self.record(run_id, index)["destinations"].get("wordpress", {}).get("site")
        if recorded:
            return recorded
        if preferred and preferred in (self.settings.wpcom_sites or (self.settings.wpcom_site,)):
            return preferred
        return self.settings.wpcom_site


    def start(self, run_id: str, index: int, selected: list[str], site: str = "") -> dict[str, Any]:
        # One WordPress job at a time. A run going on in parallel is fine: publishing talks to WordPress.com over
        # its API and reads finished files only, so it shares nothing with the browser or the articles in flight.
        if self.active or self._queue or (self._task and not self._task.done()):
            raise PublishBusy()
        self._check_article(run_id, index)
        chosen = [k for k in ORDER if k in selected]
        if not chosen:
            raise PublishRejected("Select WordPress.com to publish. Medium is done from its own button after WordPress.")
        if not wordpress.configured(self.settings):
            raise PublishRejected(f"WordPress.com is not set up: {destinations(self.settings)[0]['reason']}")
        try:
            load_article(self.settings.output_dir / run_id, index)
        except ContentError as exc:
            raise PublishRejected(str(exc)) from None
        self._set(run_id, index, "wordpress", status="queued", site=self.site_for(run_id, index, site), error=None)
        self.active = (run_id, index)
        self._task = asyncio.create_task(self._execute(run_id, index))
        return self.record(run_id, index)

    def enqueue(self, run_id: str, index: int, site: str = "") -> bool:
        """Closing step of a run (lab): publish an article to WordPress.com as soon as it is ready.

        Unlike `start`, a busy publisher is not an error: the article waits its turn and the queue drains one
        article at a time. Returns False (and logs why) when WordPress.com is not set up or the article is
        already published, so a retry does not post a duplicate."""
        if not wordpress.configured(self.settings):
            self._emit(run_id, f"Article {index}: not publishing, WordPress.com is not set up", level="warn")
            return False
        if self.record(run_id, index)["destinations"].get("wordpress", {}).get("status") == "published":
            return False
        if (run_id, index) in self._queue or self.active == (run_id, index):
            return False
        self._set(run_id, index, "wordpress", status="queued", site=self.site_for(run_id, index, site), error=None)
        self._queue.append((run_id, index))
        self._emit(run_id, f"Article {index} queued for WordPress.com" + (f" ({len(self._queue)} waiting)" if len(self._queue) > 1 else ""))
        if not self._worker or self._worker.done():
            self._worker = asyncio.create_task(self._drain())
        return True

    async def _drain(self) -> None:
        while self._queue:
            if self.active or (self._task and not self._task.done()):
                await asyncio.sleep(0.5)  # a manual publish is in flight; wait for it
                continue
            run_id, index = self._queue.popleft()
            self.active = (run_id, index)
            await self._execute(run_id, index)

    RETRY_DELAY_S = 5.0  # one immediate second try for a WordPress.com timeout or 5xx (lab)

    async def _execute(self, run_id: str, index: int) -> None:
        try:
            article = load_article(self.settings.output_dir / run_id, index)
            existing = self.record(run_id, index)["destinations"].get("wordpress", {})
            site = existing.get("site") or self.settings.wpcom_site
            self._set(run_id, index, "wordpress", status="running", error=None)
            self._emit(run_id, f"Publishing article {index} to WordPress.com ({site})")
            try:
                result = await self.wp_factory(self.settings, site).publish(article, existing if existing.get("remote_id") else None)
            except PublishError as exc:
                # A timeout is the common failure and almost always passes on the next try. Retry once, straight
                # away, reusing the remote id if the first attempt created the post before timing out.
                self._emit(run_id, f"WordPress.com did not answer cleanly ({exc}); trying once more", level="warn")
                await asyncio.sleep(self.RETRY_DELAY_S)
                existing = self.record(run_id, index)["destinations"].get("wordpress", {})
                result = await self.wp_factory(self.settings, site).publish(article, existing if existing.get("remote_id") else None)
            self._set(run_id, index, "wordpress", status="published", error=None, **result)
            self._emit(run_id, f"WordPress.com ({site}): published {result.get('url', '')}")
        except (PublishError, ContentError) as exc:
            self._set(run_id, index, "wordpress", status="failed", error=str(exc))
            self._emit(run_id, f"WordPress.com failed: {exc}", level="error")
        except Exception as exc:  # noqa: BLE001 - surface anything unexpected to the operator
            self._set(run_id, index, "wordpress", status="failed", error=f"{type(exc).__name__}: {str(exc)[:300]}")
            self._emit(run_id, f"WordPress.com failed: {type(exc).__name__}", level="error")
        finally:
            self.active = None

    def publish_remaining(self, run_id: str) -> int:
        """Queue every finished article of a run that is not on WordPress.com yet. Returns how many were queued."""
        run = self.runs.get(run_id)
        if run is None:
            raise PublishRejected("Unknown run")
        queued = 0
        for article in getattr(run, "articles", None) or []:
            if self.enqueue(run_id, article["index"]):
                queued += 1
        if not queued:
            self._emit(run_id, "Publish remaining: every finished article is already published or queued")
        return queued

    # ---------- Medium (assisted) ----------

    def record_medium(self, run_id: str, index: int, url: str) -> dict[str, Any]:
        """Store the link of a story the operator published on Medium themselves."""
        self._check_article(run_id, index)
        if self.record(run_id, index)["destinations"].get("wordpress", {}).get("status") != "published":
            raise PublishRejected("Publish to WordPress.com first: Medium imports that post.")
        url = url.strip()
        if not MEDIUM_POST.match(url):
            raise PublishRejected("That does not look like a published Medium story link (open the story and copy its address).")
        self._set(run_id, index, "medium", status="published", url=url.split("?")[0], error=None, method="assisted")
        self._emit(run_id, f"Medium: recorded {url.split('?')[0]}")
        return self.record(run_id, index)
