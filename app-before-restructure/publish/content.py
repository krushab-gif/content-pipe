"""The publishable article: rebuilt from a run's saved hand-offs, rendered as HTML.

It uses the same blocks as the .docx (agents.docx_blocks), so what the reviewer approved in the preview
is what gets published, including the Irys links and the Sources list.
"""

from __future__ import annotations

import html
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from ..pipeline import agents


class ContentError(Exception):
    """The article cannot be published (missing files). The message is written for the operator."""


@dataclass
class PublishArticle:
    run_id: str
    index: int
    title: str
    excerpt: str
    blocks: list[dict[str, Any]]
    tags: list[str] = field(default_factory=list)
    pdf: Path | None = None

    @property
    def images(self) -> list[Path]:
        return [Path(b["path"]) for b in self.blocks if b["type"] == "image"]


def load_article(run_dir: Path, index: int) -> PublishArticle:
    work = run_dir / "work"
    stem = f"article-{index:02d}"
    try:
        article = json.loads((work / f"{stem}-7-final.json").read_text(encoding="utf-8"))
        brief = json.loads((work / f"{stem}-1-brief.json").read_text(encoding="utf-8"))
        demo = json.loads((work / f"{stem}-4-demo-report.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ContentError(f"Article {index} of run {run_dir.name} is missing its saved draft ({type(exc).__name__}).") from None
    try:
        plan = json.loads((work / f"{stem}-2-plan.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        plan = {}
    captures = []
    for cap in demo.get("captures", []):
        n = int(cap["id"][1:])
        path = run_dir / "screens" / (f"{stem}-demo-00-signup.png" if n == 0 else f"{stem}-demo-{n:02d}.png")
        if path.exists():
            captures.append({"id": cap["id"], "description": cap["description"], "path": str(path)})
    published = work / f"{stem}-8-published.json"
    if published.exists():  # the exact blocks the approved .docx was built from
        saved = json.loads(published.read_text(encoding="utf-8"))
        blocks = [{**b, "path": str(run_dir / b["path"])} if b["type"] == "image" else b for b in saved["blocks"]]
        article = {**article, "title": saved["title"]}
    else:  # older runs: rebuild the same way the build stage does
        agents.normalize(article)
        blocks = agents.docx_blocks(article, brief, captures)
    pdf = run_dir / f"{stem}.pdf"
    jurisdiction = brief.get("jurisdiction", "")
    tags = [t for t in ("Legal AI", "Irys", _short_jurisdiction(jurisdiction)) if t]
    return PublishArticle(
        run_id=run_dir.name,
        index=index,
        title=article["title"],
        excerpt=plan.get("meta_description") or brief.get("short_answer", ""),
        blocks=blocks,
        tags=tags,
        pdf=pdf if pdf.exists() else None,
    )


def _short_jurisdiction(text: str) -> str:
    for name in ("United States", "United Kingdom", "India"):
        if name.lower() in text.lower() or (name == "United States" and text.startswith("US")) or (name == "United Kingdom" and text.startswith("UK")):
            return name
    return ""


def _parts_html(parts: list[dict[str, str]]) -> str:
    out = []
    for part in parts:
        text = html.escape(part["text"])
        out.append(f'<a href="{html.escape(part["url"], quote=True)}">{text}</a>' if part.get("url") else text)
    return "".join(out)


def to_html(article: PublishArticle, image_url: Callable[[Path], str | None]) -> str:
    """Article body as HTML (no <h1>: platforms take the title separately). `image_url` maps a local screenshot
    to its hosted URL; images it returns None for are left out."""
    out: list[str] = []
    for b in article.blocks:
        if b["type"] == "heading":
            level = 2 if b.get("level", 1) <= 1 else 3
            out.append(f"<h{level}>{html.escape(b['text'])}</h{level}>")
        elif b["type"] == "paragraph":
            out.append(f"<p>{_parts_html(b.get('parts') or [{'text': b.get('text', '')}])}</p>")
        elif b["type"] == "bullets":
            out.append("<ul>")
            for item in b["items"]:
                parts = item if isinstance(item, list) else [{"text": item}]
                out.append(f"<li>{_parts_html(parts)}</li>")
            out.append("</ul>")
        elif b["type"] == "image":
            src = image_url(Path(b["path"]))
            if not src:
                continue
            caption = b.get("caption", "")
            out.append(
                f'<figure><img src="{html.escape(src, quote=True)}" alt="{html.escape(b.get("alt", ""), quote=True)}">'
                + (f"<figcaption>{html.escape(caption)}</figcaption>" if caption else "")
                + "</figure>"
            )
    return "\n".join(out)


def to_wordpress(article: PublishArticle, images: dict[str, dict[str, Any]]) -> str:
    """Body as native WordPress blocks, so the editor shows real paragraph/heading/list/image blocks and images
    use the theme's "large" size instead of a full-resolution image in a Classic block."""
    out: list[str] = []
    for b in article.blocks:
        if b["type"] == "heading":
            # One level below what a plain page would use: block themes such as Assembler render H2 larger than the
            # post title itself (60 px vs 38 px at desktop width), so sections are H3 and sub-sections H4.
            level = 3 if b.get("level", 1) <= 1 else 4
            attrs = f' {{"level":{level}}}'
            out.append(f'<!-- wp:heading{attrs} -->\n<h{level} class="wp-block-heading">{html.escape(b["text"])}</h{level}>\n<!-- /wp:heading -->')
        elif b["type"] == "paragraph":
            out.append(f"<!-- wp:paragraph -->\n<p>{_parts_html(b.get('parts') or [{'text': b.get('text', '')}])}</p>\n<!-- /wp:paragraph -->")
        elif b["type"] == "bullets":
            items = []
            for item in b["items"]:
                parts = item if isinstance(item, list) else [{"text": item}]
                items.append(f"<!-- wp:list-item -->\n<li>{_parts_html(parts)}</li>\n<!-- /wp:list-item -->")
            out.append('<!-- wp:list -->\n<ul class="wp-block-list">' + "\n".join(items) + "</ul>\n<!-- /wp:list -->")
        elif b["type"] == "image":
            img = images.get(Path(b["path"]).name)
            if not img:
                continue
            caption = b.get("caption", "")
            out.append(
                f'<!-- wp:image {{"id":{int(img["id"])},"sizeSlug":"large","linkDestination":"none"}} -->\n'
                f'<figure class="wp-block-image size-large"><img src="{html.escape(img["url"], quote=True)}" '
                f'alt="{html.escape(b.get("alt", ""), quote=True)}" class="wp-image-{int(img["id"])}"/>'
                + (f'<figcaption class="wp-element-caption">{html.escape(caption)}</figcaption>' if caption else "")
                + "</figure>\n<!-- /wp:image -->"
            )
    return "\n\n".join(out)


def to_text(article: PublishArticle) -> str:
    """Plain-text version, used as the clipboard's text/plain alongside the HTML."""
    lines = []
    for b in article.blocks:
        if b["type"] == "heading":
            lines.append(b["text"])
        elif b["type"] == "paragraph":
            lines.append("".join(p["text"] for p in (b.get("parts") or [{"text": b.get("text", "")}])))
        elif b["type"] == "bullets":
            lines += ["- " + ("".join(p["text"] for p in i) if isinstance(i, list) else i) for i in b["items"]]
    return "\n\n".join(lines)
