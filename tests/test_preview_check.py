"""The one-look preview check (app/pipeline/preview_check.py): keep the capture only when a document is on screen."""
from pathlib import Path

from PIL import Image, ImageDraw

from app.pipeline.preview_check import preview_rendered

W, H = 1440, 900


def _overlay(draw: ImageDraw.ImageDraw) -> None:
    """A dimmed page with a white overlay frame in the middle, like Irys's document preview."""
    draw.rectangle((0, 0, W, H), fill=(132, 132, 132))
    draw.rectangle((int(W * 0.1), int(H * 0.05), int(W * 0.9), int(H * 0.95)), fill=(255, 255, 255))


def _save(tmp_path: Path, name: str, paint) -> Path:
    img = Image.new("RGB", (W, H), (255, 255, 255))
    paint(ImageDraw.Draw(img))
    path = tmp_path / name
    img.save(path)
    return path


def test_rendered_document_is_kept(tmp_path):
    def paint(draw):
        _overlay(draw)
        for y in range(260, 760, 24):  # text lines across the page
            draw.rectangle((int(W * 0.3), y, int(W * 0.7), y + 8), fill=(40, 40, 40))
    assert preview_rendered(_save(tmp_path, "rendered.png", paint)) is True


def test_empty_frame_is_dropped(tmp_path):
    assert preview_rendered(_save(tmp_path, "empty.png", _overlay)) is False


def test_loading_splash_is_dropped(tmp_path):
    def paint(draw):
        _overlay(draw)
        draw.rectangle((int(W * 0.46), int(H * 0.45), int(W * 0.54), int(H * 0.58)), fill=(30, 90, 200))  # a logo
    assert preview_rendered(_save(tmp_path, "splash.png", paint)) is False


def test_chat_page_without_overlay_is_dropped(tmp_path):
    def paint(draw):  # bright page, lots of chat text, but no overlay backdrop
        for y in range(100, 850, 20):
            draw.rectangle((int(W * 0.2), y, int(W * 0.8), y + 8), fill=(40, 40, 40))
    assert preview_rendered(_save(tmp_path, "chat.png", paint)) is False


def test_unreadable_picture_is_left_alone(tmp_path):
    path = tmp_path / "broken.png"
    path.write_bytes(b"png")
    assert preview_rendered(path) is None
    assert preview_rendered(tmp_path / "missing.png") is None
