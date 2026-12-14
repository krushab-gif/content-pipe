"""Renders a .docx to PDF with LibreOffice so the UI can preview exactly what
the downloaded file will look like (layout, fonts, embedded images)."""

from __future__ import annotations

import asyncio
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def _convert(docx_path: Path, out_dir: Path) -> Path | None:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    # A throwaway profile avoids lock-file clashes between conversions.
    profile = Path(tempfile.mkdtemp(prefix="lo-profile-"))
    try:
        subprocess.run(
            [
                soffice,
                f"-env:UserInstallation=file://{profile}",
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(out_dir),
                str(docx_path),
            ],
            check=True,
            capture_output=True,
            timeout=180,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    pdf = out_dir / (docx_path.stem + ".pdf")
    return pdf if pdf.exists() else None


async def docx_to_pdf(docx_path: Path, out_dir: Path | None = None) -> Path | None:
    """Returns the PDF path, or None if conversion is unavailable or failed."""
    out_dir = out_dir or docx_path.parent
    return await asyncio.to_thread(_convert, docx_path, out_dir)


def _render_pages(pdf_path: Path, out_dir: Path, stem: str, dpi: int) -> list[str]:
    """PDF -> one PNG per page, so the preview works in every browser
    (iframed PDFs are unreliable on mobile and in headless browsers)."""
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        return []
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(out_dir / f"{stem}-p")],
            check=True,
            capture_output=True,
            timeout=180,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return []
    pattern = re.compile(rf"^{re.escape(stem)}-p-(\d+)\.png$")
    found = []
    for path in out_dir.iterdir():
        match = pattern.match(path.name)
        if match:
            found.append((int(match.group(1)), path.name))
    return [name for _, name in sorted(found)]


async def render_pages(pdf_path: Path, out_dir: Path, stem: str, dpi: int = 100) -> list[str]:
    """Returns page image file names (relative to out_dir), in page order."""
    return await asyncio.to_thread(_render_pages, pdf_path, out_dir, stem, dpi)
