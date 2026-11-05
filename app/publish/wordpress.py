"""WordPress.com via its REST API.

Auth: WPCOM_TOKEN if set; otherwise the OAuth2 password grant with a registered app (WPCOM_CLIENT_ID /
WPCOM_CLIENT_SECRET, from https://developer.wordpress.com/apps/) and an Application Password
(WPCOM_USERNAME / WPCOM_APP_PASSWORD). Tokens and passwords are never logged or returned.
"""

from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import Any

import httpx

from ..config import Settings
import io

from PIL import Image

from .content import PublishArticle, to_wordpress

API = "https://public-api.wordpress.com"
TIMEOUT = httpx.Timeout(60.0, connect=15.0)
MAX_IMAGE_WIDTH = 1600  # screenshots are 2880 px wide (2x); this is plenty for a blog column and much lighter


class PublishError(Exception):
    """A destination failed. The message is written for the operator and contains no secrets."""


def configured(settings: Settings) -> bool:
    return bool(settings.wpcom_site and (settings.wpcom_token or (
        settings.wpcom_client_id and settings.wpcom_client_secret and settings.wpcom_username and settings.wpcom_app_password)))


def _check(response: httpx.Response, what: str) -> dict[str, Any]:
    if response.status_code >= 400:
        try:
            detail = response.json().get("message") or response.json().get("error_description") or response.json().get("error")
        except ValueError:
            detail = response.reason_phrase
        raise PublishError(f"WordPress.com {what} failed (HTTP {response.status_code}): {detail}")
    return response.json()


def _downscaled(path: Path) -> bytes:
    with Image.open(path) as img:
        if img.width <= MAX_IMAGE_WIDTH:
            return path.read_bytes()
        height = round(img.height * MAX_IMAGE_WIDTH / img.width)
        buf = io.BytesIO()
        img.convert("RGB").resize((MAX_IMAGE_WIDTH, height), Image.LANCZOS).save(buf, "PNG", optimize=True)
        return buf.getvalue()


class WordPressCom:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None, site: str = ""):
        self.settings = settings
        self.site = site or settings.wpcom_site
        self.client = client or httpx.AsyncClient(timeout=TIMEOUT)
        self._token = settings.wpcom_token

    async def _auth(self) -> dict[str, str]:
        if not self._token:
            data = _check(await self.client.post(f"{API}/oauth2/token", data={
                "client_id": self.settings.wpcom_client_id,
                "client_secret": self.settings.wpcom_client_secret,
                "grant_type": "password",
                "username": self.settings.wpcom_username,
                "password": self.settings.wpcom_app_password,
            }), "sign-in")
            self._token = data.get("access_token", "")
            if not self._token:
                raise PublishError("WordPress.com sign-in returned no token.")
        return {"Authorization": f"Bearer {self._token}"}

    async def upload_image(self, path: Path, alt: str) -> dict[str, Any]:
        headers = await self._auth()
        media = _check(await self.client.post(
            f"{API}/wp/v2/sites/{self.site}/media",
            headers={**headers, "Content-Type": mimetypes.guess_type(path.name)[0] or "image/png",
                     "Content-Disposition": f'attachment; filename="{path.name}"'},
            content=_downscaled(path),
        ), f"image upload ({path.name})")
        if alt:
            await self.client.post(f"{API}/wp/v2/sites/{self.site}/media/{media['id']}", headers=headers, json={"alt_text": alt})
        return {"id": media["id"], "url": media.get("source_url") or media.get("guid", {}).get("rendered", "")}

    async def ensure_public(self, headers: dict[str, str]) -> None:
        """A WordPress.com site in "Coming soon" mode hides every post from visitors (and from LexBlog, Medium's
        importer and the Wayback Machine), so publishing there would look successful but reach no one."""
        site = _check(await self.client.get(f"{API}/rest/v1.1/sites/{self.site}", headers=headers), "site lookup")
        if site.get("is_coming_soon") or site.get("is_private") or site.get("launch_status") == "unlaunched":
            raise PublishError(
                f"The WordPress.com site {self.site} is not public yet (Coming soon / unlaunched), so visitors cannot see posts. "
                "Launch it in WordPress.com: Settings > General > Site visibility > Public (or the Launch site button), then publish again."
            )

    async def publish(self, article: PublishArticle, existing: dict[str, Any] | None = None) -> dict[str, Any]:
        """Create the post, or update it if this article was published before. Returns the record."""
        headers = await self._auth()
        await self.ensure_public(headers)
        # local file name -> {"id", "url"}, reused on update; entries from older uploads (a bare URL, full size) are redone
        images = {k: v for k, v in ((existing or {}).get("images") or {}).items() if isinstance(v, dict)}
        alts = {Path(b["path"]).name: b.get("alt", "") for b in article.blocks if b["type"] == "image"}
        for path in article.images:
            if path.name not in images:
                images[path.name] = await self.upload_image(path, alts.get(path.name, ""))
        body = {
            "title": article.title,
            "content": to_wordpress(article, images),
            "excerpt": article.excerpt,
            "status": "publish",
        }
        post_id = (existing or {}).get("remote_id")
        url = f"{API}/wp/v2/sites/{self.site}/posts" + (f"/{post_id}" if post_id else "")
        post = _check(await self.client.post(url, headers=headers, json=body), "post update" if post_id else "post")
        await self._tag(post["id"], article.tags, headers)
        return {"remote_id": post["id"], "url": post.get("link", ""), "images": images}

    async def _tag(self, post_id: int, tags: list[str], headers: dict[str, str]) -> None:
        """Tags are best effort: the v1.1 endpoint accepts names and creates missing tags."""
        if tags:
            try:
                await self.client.post(f"{API}/rest/v1.1/sites/{self.site}/posts/{post_id}", headers=headers,
                                       data={"tags": ",".join(tags)})
            except httpx.HTTPError:
                pass
