"""Render specimen.html to specimen.png with headless Chrome or Edge, then trim the empty bottom."""
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

root = Path(__file__).resolve().parent.parent
browsers = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            shutil.which("chromium") or "", shutil.which("google-chrome") or ""]
exe = next(b for b in browsers if b and Path(b).exists())
out = root / "specimen.png"
with tempfile.TemporaryDirectory() as prof:
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                    "--force-device-scale-factor=1", "--window-size=1400,4200", "--virtual-time-budget=4000",
                    f"--screenshot={out}", (root / "specimen.html").as_uri()], check=True, capture_output=True)
im = Image.open(out).convert("RGB")
bg = Image.new("RGB", im.size, im.getpixel((2, im.height - 2)))
box = ImageChops.difference(im, bg).getbbox()
im.crop((0, 0, im.width, min(im.height, box[3] + 60))).save(out)
print(out, im.size)
