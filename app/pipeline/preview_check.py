"""One look at the document-preview screenshot: did the preview actually render?

Irys's Preview button opens an Office viewer in an overlay. Three seconds later the frame is often still empty or
showing the viewer's loading splash (a logo in the middle of a white frame), and sometimes the overlay never opened at
all, so the picture is just the chat. Krushabh's rule (30 Oct 2026): check once; keep the picture if the document is
on screen, otherwise drop that picture and move on. No second wait, no reopening.

Two measurements on the saved PNG, calibrated on 668 preview captures from the three stacks (Oct 2026):

* the page margins outside the overlay are dimmed by its backdrop (mean brightness about 131 to 142) when the overlay
  is open and bright (about 234) when it is not: `DIMMED_BELOW` sits between;
* a rendered page spreads text lines across the document frame (54% or more of the frame's columns hold a dark pixel),
  while an empty frame has about 2% and the loading splash at most 22%: `TEXT_SPREAD` sits between.

`preview_rendered` returns None when the picture cannot be judged (unreadable file, Pillow missing); the caller keeps
the capture then, which is the old behaviour.
"""
from __future__ import annotations

from pathlib import Path

DARK = 140                        # grey level below which a pixel counts as ink
FRAME = (0.25, 0.25, 0.75, 0.85)  # the document area of the overlay, as fractions of the viewport (left, top, right, bottom)
MARGIN = (0.0, 0.35, 0.04, 0.80)  # a strip of the page left of the overlay
DIMMED_BELOW = 180                # margin mean brightness below this: the overlay's backdrop is on screen
TEXT_SPREAD = 0.4                 # share of frame columns holding ink at or above this: a document is rendered
SAMPLE = (300, 200)               # the frame is shrunk to this before counting (speed; thresholds assume it)


def preview_rendered(path: Path) -> bool | None:
    """True: a document is on screen. False: empty frame, loading splash, or no overlay. None: cannot tell."""
    try:
        from PIL import Image, ImageStat

        with Image.open(path) as img:
            grey = img.convert("L")
            width, height = grey.size
            margin = grey.crop((int(width * MARGIN[0]), int(height * MARGIN[1]), int(width * MARGIN[2]), int(height * MARGIN[3])))
            frame = grey.crop((int(width * FRAME[0]), int(height * FRAME[1]), int(width * FRAME[2]), int(height * FRAME[3]))).resize(SAMPLE)
            dimmed = ImageStat.Stat(margin).mean[0] < DIMMED_BELOW
            pixels = frame.tobytes()
    except Exception:
        return None
    if not dimmed:
        return False
    cols, rows = SAMPLE
    inked = sum(1 for x in range(cols) if any(pixels[y * cols + x] < DARK for y in range(rows)))
    return inked / cols >= TEXT_SPREAD
