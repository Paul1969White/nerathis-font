"""Render proof text with the built TTF (PIL/FreeType). Usage: proof.py out.png "LINE1" "LINE2" ..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

font_path = Path(__file__).parent.parent / "fonts" / "ttf" / "Nerathis-Regular.ttf"
out, lines = sys.argv[1], sys.argv[2:]
size = int(next((l[5:] for l in lines if l.startswith("size=")), 120))
lines = [l for l in lines if not l.startswith("size=")]
f = ImageFont.truetype(str(font_path), size)
W = max(int(f.getlength(l)) for l in lines) + 2 * size // 2
Hh = int(size * 1.6)
im = Image.new("L", (W, Hh * len(lines) + size // 2), 255)
d = ImageDraw.Draw(im)
for i, l in enumerate(lines):
    y = size // 4 + i * Hh + int(size * 0.35)
    d.line([(0, y + int(size * 0.9)), (W, y + int(size * 0.9))], fill=200)
    d.text((size // 2, y), l, font=f, fill=0)
im.save(out)
