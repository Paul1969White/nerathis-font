"""Reference lettering above the font's NERATHIS at the same cap height. Usage: compare.py out.png [tracking_em]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).parent.parent
track = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
ref = Image.open(root / "reference" / "nerathis-lettering.webp").convert("RGBA")
bg = Image.new("RGBA", ref.size, (0, 0, 0, 255)); bg.alpha_composite(ref)
ref = bg.convert("L").point(lambda v: 255 - v)
cap_px = 75  # measured cap height in the reference
size = int(round(cap_px * 1000 / 700))
f = ImageFont.truetype(str(root / "fonts" / "ttf" / "Nerathis-Regular.ttf"), size)
txt = "NERATHIS"
W = max(ref.width, int(f.getlength(txt) + track * size * 8)) + 40
im = Image.new("L", (W, ref.height + 170), 255)
im.paste(ref, (20, 0))
d = ImageDraw.Draw(im)
x, y = 20, ref.height + 20
for ch in txt:
    d.text((x, y), ch, font=f, fill=0)
    x += f.getlength(ch) + track * size
scale = int(sys.argv[3]) if len(sys.argv) > 3 else 2
im.resize((im.width * scale, im.height * scale), Image.LANCZOS).save(sys.argv[1])
