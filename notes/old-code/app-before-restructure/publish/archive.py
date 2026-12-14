"""Internet Archive: Save Page Now (SPN2) snapshots of every published URL, plus an optional IAS3 item
holding the PDF. Auth is the account's S3-style keys ("LOW access:secret"), never logged."""

from __future__ import annotations

import asyncio
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from ..config import Settings
from .content import PublishArticle
from .wordpress import PublishError

SAVE = "https://web.archive.org/save"
IAS3 = "https://s3.us.archive.org"
POLL_S = 5.0
MAX_WAIT_S = 240.0
STALE_AFTER = timedelta(minutes=10)


def configured(settings: Settings) -> bool:
    return bool(settings.archive_access_key and settings.archive_secret_key)


class InternetArchive:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None, poll_s: float = POLL_S):
        self.settings = settings
        self.client = client or httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=15.0))
        self.poll_s = poll_s
        self.auth = {"Authorization": f"LOW {settings.archive_access_key}:{settings.archive_secret_key}"}
        self.stale: list[str] = []

    async def snapshot(self, url: str) -> str:
        """Ask the Wayback Machine to capture `url`; returns the snapshot URL once the capture finishes."""
        r = await self.client.post(SAVE, headers={**self.auth, "Accept": "application/json"}, data={"url": url, "skip_first_archive": "1"})
        if r.status_code >= 400:
            raise PublishError(f"Save Page Now refused {url} (HTTP {r.status_code}).")
        data = r.json()
        job = data.get("job_id")
        if not job:
            raise PublishError(f"Save Page Now did not start a capture for {url}: {data.get('message', 'no job id')}")
        waited = 0.0
        while waited < MAX_WAIT_S:
            await asyncio.sleep(self.poll_s)
            waited += self.poll_s
            status = (await self.client.get(f"{SAVE}/status/{job}", headers={**self.auth, "Accept": "application/json"})).json()
            if status.get("status") == "success":
                snap = f"https://web.archive.org/web/{status['timestamp']}/{status.get('original_url', url)}"
                taken = datetime.strptime(status["timestamp"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                if datetime.now(timezone.utc) - taken > STALE_AFTER:
                    # The Wayback Machine reuses a capture of the same URL made shortly before (about 45 minutes),
                    # so a just-updated page may not be in it.
                    self.stale.append(f"{url}: the Wayback Machine reused its capture from {taken:%H:%M} UTC; "
                                      "run Internet Archive again in an hour for a fresh one.")
                return snap
            if status.get("status") == "error":
                raise PublishError(f"Save Page Now failed for {url}: {status.get('message') or status.get('status_ext')}")
        raise PublishError(f"Save Page Now did not finish capturing {url} within {int(MAX_WAIT_S)} s.")

    async def upload_pdf(self, article: PublishArticle, links: list[str]) -> str:
        """Create an archive.org item for the article PDF. Returns the item URL."""
        if not article.pdf:
            raise PublishError("This article has no PDF to archive.")
        identifier = re.sub(r"[^a-z0-9._-]", "-", f"irys-{article.run_id}-{article.index:02d}".lower())
        description = article.excerpt + ("<br>Published at: " + " ".join(links) if links else "")
        headers = {
            **self.auth,
            "x-amz-auto-make-bucket": "1",
            "x-archive-meta-mediatype": "texts",
            "x-archive-meta-collection": "opensource",
            "x-archive-meta-title": article.title.encode("ascii", "ignore").decode(),
            "x-archive-meta-description": description.encode("ascii", "ignore").decode()[:2000],
            "x-archive-meta-subject": ";".join(article.tags),
            "x-archive-meta-language": "eng",
        }
        r = await self.client.put(f"{IAS3}/{identifier}/{article.pdf.name}", headers=headers, content=article.pdf.read_bytes())
        if r.status_code >= 400:
            raise PublishError(f"Internet Archive upload failed (HTTP {r.status_code}).")
        return f"https://archive.org/details/{identifier}"

    async def publish(self, article: PublishArticle, links: list[str]) -> dict[str, Any]:
        snapshots = {}
        errors = []
        for url in links:
            try:
                snapshots[url] = await self.snapshot(url)
            except PublishError as exc:
                errors.append(str(exc))
        record: dict[str, Any] = {"snapshots": snapshots}
        if self.settings.archive_upload_pdf:
            record["url"] = await self.upload_pdf(article, links)
        elif snapshots:
            record["url"] = next(iter(snapshots.values()))
        if errors and not snapshots and "url" not in record:
            raise PublishError("; ".join(errors))
        if errors or self.stale:
            record["warnings"] = errors + self.stale
        return record
