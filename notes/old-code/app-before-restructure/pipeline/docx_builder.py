"""Builds the article .docx.

Kept deliberately small and content-agnostic: the writer stage produces a
list of blocks, this module turns them into a Word file. Blocks:

    {"type": "heading", "text": "...", "level": 1|2|3}
    {"type": "paragraph", "text": "..."}
    {"type": "paragraph", "parts": [{"text": "..."}, {"text": "link", "url": "https://..."}]}
    {"type": "bullets", "items": ["...", [{"text": "..."}, {"text": "link", "url": "https://..."}]]}
    {"type": "image", "path": "...png", "alt": "...", "caption": "optional"}
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

LINK_COLOR = "1D5C7A"
MAX_IMAGE_WIDTH_IN = 6.0  # US Letter with 1" margins leaves 6.5"


def _add_hyperlink(paragraph, url: str, text: str) -> None:
    r_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), LINK_COLOR)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(color)
    props.append(underline)
    run.append(props)

    node = OxmlElement("w:t")
    node.text = text
    node.set(qn("xml:space"), "preserve")
    run.append(node)

    link.append(run)
    paragraph._p.append(link)


def _add_parts(paragraph, parts: list[dict[str, str]]) -> None:
    for part in parts:
        if part.get("url"):
            _add_hyperlink(paragraph, part["url"], part["text"])
        else:
            paragraph.add_run(part["text"])


def _add_paragraph(doc, block: dict[str, Any]) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(8)
    _add_parts(paragraph, block.get("parts") or [{"text": block.get("text", "")}])


def _add_image(doc, block: dict[str, Any]) -> None:
    path = Path(block["path"])
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    shape = paragraph.add_run().add_picture(str(path), width=Inches(MAX_IMAGE_WIDTH_IN))
    alt = block.get("alt", "").strip()
    if alt:
        # python-docx has no alt-text API; the attribute lives on wp:docPr.
        doc_pr = shape._inline.docPr
        doc_pr.set("descr", alt)
        doc_pr.set("title", alt[:80])
    caption = block.get("caption", "").strip()
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x5B, 0x6B, 0x7A)


def build_docx(path: Path, title: str, blocks: list[dict[str, Any]]) -> Path:
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    doc.core_properties.title = title
    doc.add_heading(title, level=0)

    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            doc.add_heading(block["text"], level=block.get("level", 1))
        elif kind == "paragraph":
            _add_paragraph(doc, block)
        elif kind == "bullets":
            for item in block["items"]:
                if isinstance(item, list):
                    _add_parts(doc.add_paragraph(style="List Bullet"), item)
                else:
                    doc.add_paragraph(item, style="List Bullet")
        elif kind == "image":
            _add_image(doc, block)
        else:
            raise ValueError(f"Unknown block type: {kind}")

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))
    return path
