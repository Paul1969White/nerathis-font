"""Write release/Nerathis-<version>.zip with the fonts, licence, docs and specimen."""
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
version = "1.000"
files = ["fonts/otf/Nerathis-Regular.otf", "fonts/ttf/Nerathis-Regular.ttf",
         "fonts/webfonts/Nerathis-Regular.woff2", "OFL.txt", "README.md", "FONTLOG.txt", "specimen.png",
         "tools/install_windows.ps1"]
out = root / "release" / f"Nerathis-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(root / f, f"Nerathis-{version}/{f}")
print(out, out.stat().st_size, "bytes")
