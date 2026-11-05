"""Side-by-side: left = real Irys browser capture, right = API reply in replica UI. Both captured at device scale 2,
so pixels map to the same CSS size (same scale); no resizing. Usage: composite.py left.png right.png out.png [title]"""
import sys
from PIL import Image, ImageDraw, ImageFont
L, R, OUT = sys.argv[1:4]; title = sys.argv[4] if len(sys.argv) > 4 else ""
a, b = Image.open(L).convert("RGB"), Image.open(R).convert("RGB")
pad, band = 40, 150 if title else 110
W = a.width + b.width + pad * 3; H = max(a.height, b.height) + band + pad
im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
def font(sz):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/SFNS.ttf", "/Library/Fonts/Arial.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
f, ft = font(44), font(34)
y0 = band - 70
if title: d.text((pad, 20), title, fill=(90, 90, 90), font=ft)
d.text((pad, y0), "Real Irys (browser capture)", fill=(20, 20, 20), font=f)
d.text((pad * 2 + a.width, y0), "API reply in replica UI", fill=(20, 20, 20), font=f)
im.paste(a, (pad, band)); im.paste(b, (pad * 2 + a.width, band))
d.rectangle([pad - 1, band - 1, pad + a.width, band + a.height], outline=(200, 200, 200), width=2)
d.rectangle([pad * 2 + a.width - 1, band - 1, pad * 2 + a.width + b.width, band + b.height], outline=(200, 200, 200), width=2)
im.save(OUT, optimize=True); print("wrote", OUT, im.size)
