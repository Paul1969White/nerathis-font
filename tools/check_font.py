"""Check the built fonts: every required character is in the cmap of OTF, TTF and WOFF2,
the naming and OS/2 fields needed for a clean install are set, and ss01 / kern exist.
Exit code 1 on any failure."""
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = [ROOT / "fonts/otf/Nerathis-Regular.otf", ROOT / "fonts/ttf/Nerathis-Regular.ttf",
         ROOT / "fonts/webfonts/Nerathis-Regular.woff2"]

REQUIRED = {
    "capitals": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "lowercase (small caps)": "abcdefghijklmnopqrstuvwxyz",
    "figures": "0123456789",
    "punctuation and symbols": ".,:;!?'\"-\u2013\u2014()[]&@\uff20#%/*+=_\u00a3$\u20ac",
    "accented": "ÀÁÂÃÄÅĀĂĄÆÇĆČĎĐÈÉÊËĒĖĘĚĞÌÍÎÏĪĮİŁÑŃŇÒÓÔÕÖŌŐŒØŔŘŚŞŠȘŢŤȚÙÚÛÜŪŮŰŲÝŸŹŻŽÞ"
                "àáâãäåāăąæçćčďđèéêëēėęěğìíîïīįıłñńňòóôõöōőœøŕřśşšșţťțùúûüūůűųýÿźżžþßÐð",
    "spaces and quotes": " \u00a0\u2018\u2019\u201c\u201d\u201a\u201e\u2026\u00ab\u00bb\u2039\u203a",
    "other ASCII": "{}\\|<>~^`",
}

failures = []
for path in FONTS:
    f = TTFont(path)
    cmap = f.getBestCmap()
    for group, chars in REQUIRED.items():
        missing = [c for c in chars if ord(c) not in cmap]
        if missing:
            failures.append(f"{path.name}: missing {group}: {''.join(missing)}")
    name = f["name"]
    for nid in (0, 1, 2, 3, 4, 5, 6, 13, 14):
        if not name.getDebugName(nid):
            failures.append(f"{path.name}: name ID {nid} empty")
    if name.getDebugName(5) != "Version 1.000" or abs(f["head"].fontRevision - 1.0) > 1e-6:
        failures.append(f"{path.name}: version is not 1.000")
    os2 = f["OS/2"]
    if os2.fsType != 0:
        failures.append(f"{path.name}: fsType {os2.fsType}, expected 0 (installable)")
    if not os2.fsSelection & (1 << 7) or not os2.fsSelection & (1 << 6):
        failures.append(f"{path.name}: fsSelection lacks REGULAR or USE_TYPO_METRICS")
    if os2.usWinAscent < f["head"].yMax or os2.usWinDescent < -f["head"].yMin:
        failures.append(f"{path.name}: win metrics would clip glyphs on Windows")
    feats = {fr.FeatureTag for fr in f["GSUB"].table.FeatureList.FeatureRecord}
    if not {"ss01", "salt", "c2sc"} <= feats:
        failures.append(f"{path.name}: GSUB features {sorted(feats)}")
    if "kern" not in {fr.FeatureTag for fr in f["GPOS"].table.FeatureList.FeatureRecord}:
        failures.append(f"{path.name}: no kern feature")
    total = sum(len(v) for v in REQUIRED.values())
    print(f"{path.name}: {len(cmap)} code points mapped, {len(f.getGlyphOrder())} glyphs, "
          f"{total} required characters checked")

if failures:
    print("\n".join("FAIL " + x for x in failures))
    sys.exit(1)
print("OK: all required characters present in OTF, TTF and WOFF2")
