"""Build Nerathis: glyph code -> UFO source -> OTF, TTF, WOFF2.

    python build.py          # writes source/Nerathis.ufo and fonts/
"""
import shutil
import sys
from pathlib import Path

import ufoLib2
from ufoLib2.objects import Component
from fontTools.pens.roundingPen import RoundingPen
from fontTools.ttLib import TTFont
from ufo2ft import compileOTF, compileTTF

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "source"))
import glyphs as G  # noqa: E402
from kerning import auto_kern  # noqa: E402

FAMILY = "Nerathis"
VERSION = "1.000"
VENDOR = "BLKT"
COPYRIGHT = "Copyright 2026 Blacktop Embers Records"
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"


def draw(glyph, path):
    path = path.__class__(path)  # copy
    path.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
    path.draw(RoundingPen(glyph.getPen()))


def make_ufo():
    ufo = ufoLib2.Font()
    info = ufo.info
    info.familyName = FAMILY
    info.styleName = "Regular"
    info.styleMapFamilyName = FAMILY
    info.styleMapStyleName = "regular"
    info.versionMajor, info.versionMinor = 1, 0
    info.copyright = COPYRIGHT
    info.openTypeNameManufacturer = "Blacktop Embers Records"
    info.openTypeNameDesigner = "Blacktop Embers Records"
    info.openTypeNameDescription = ("Display capitals with blade serifs, drawn from the "
                                    "Nerathis lettering on the After the Ashfall EP cover.")
    info.openTypeNameLicense = LICENSE
    info.openTypeNameLicenseURL = LICENSE_URL
    info.openTypeNameVersion = f"Version {VERSION}"
    info.openTypeNameUniqueID = f"{VERSION};{VENDOR};{FAMILY}-Regular"
    info.postscriptFontName = f"{FAMILY}-Regular"
    info.postscriptFullName = f"{FAMILY} Regular"
    info.openTypeOS2VendorID = VENDOR
    info.openTypeOS2Type = []  # fsType 0: installable embedding
    info.openTypeOS2WeightClass = 400
    info.openTypeOS2WidthClass = 5
    info.openTypeOS2Panose = [2, 0, 5, 3, 0, 0, 0, 0, 0, 0]
    info.openTypeOS2Selection = [7]  # USE_TYPO_METRICS
    info.unitsPerEm = 1000
    info.capHeight = G.CAP.H
    info.xHeight = G.SC.H
    info.ascender = 900
    info.descender = -250
    info.openTypeOS2TypoAscender = 900
    info.openTypeOS2TypoDescender = -250
    info.openTypeOS2TypoLineGap = 0
    info.openTypeHheaAscender = 900
    info.openTypeHheaDescender = -250
    info.openTypeHheaLineGap = 0
    info.openTypeGaspRangeRecords = [{"rangeMaxPPEM": 65535, "rangeGaspBehavior": [0, 1, 2, 3]}]
    info.postscriptUnderlinePosition = -120
    info.postscriptUnderlineThickness = 40
    info.italicAngle = 0

    anchors = {}
    for name, uni, fn, spec in G.registry():
        g = ufo.newGlyph(name)
        res = fn(spec)
        xmin, xmax = G._edges(res.path)
        l = xmin if res.l is None else res.l
        r = xmax if res.r is None else res.r
        dx = round(spec.SB * res.fl - l)
        draw(g, G.T(res.path, dx=dx))
        g.width = max(0, round(r + dx + spec.SB * res.fr))
        g.unicodes = uni
        cx = (l + r) / 2 + dx
        a = {"top": (cx, spec.H), "bottom": (cx, 0), "ogonek": (r + dx - spec.ST * 0.30, 0)}
        a.update({k: (x + dx, y) for k, (x, y) in (res.anchors or {}).items()})
        anchors[name] = a
    for name, uni, base, marks in G.composites():
        g = ufo.newGlyph(name)
        g.width = ufo[base].width
        g.unicodes = uni
        g.components.append(Component(base))
        for mark in marks:
            mk, (mx, my) = next((k, v) for k, v in anchors[mark].items() if k.startswith("_"))
            bx, by = anchors[base][mk[1:]]
            g.components.append(Component(mark, transformation=(1, 0, 0, 1, round(bx - mx), round(by - my))))
    # spacing glyphs
    for name, uni, w in G.spaces():
        g = ufo.newGlyph(name)
        g.width = w
        g.unicodes = uni
    ufo.glyphOrder = [".notdef", "space"] + [n for n in ufo.keys() if n not in (".notdef", "space")]
    ufo.features.text = G.features(set(ufo.keys()))
    groups, kerning = auto_kern(ufo)
    ufo.groups.update(groups)
    ufo.kerning.update(kerning)
    return ufo


def win_metrics(font):
    """Windows clips glyphs outside usWinAscent/usWinDescent: cover the tallest accented A."""
    head = font["head"]
    font["OS/2"].usWinAscent = max(head.yMax, 900)
    font["OS/2"].usWinDescent = max(-head.yMin, 250)
    return font


def main():
    ufo = make_ufo()
    src = ROOT / "source" / "Nerathis.ufo"
    if src.exists():
        shutil.rmtree(src)
    ufo.save(src)
    out = ROOT / "fonts"
    for d in ("otf", "ttf", "webfonts"):
        (out / d).mkdir(parents=True, exist_ok=True)
    otf = compileOTF(ufo, removeOverlaps=True, overlapsBackend="pathops", useProductionNames=False)
    win_metrics(otf).save(out / "otf" / "Nerathis-Regular.otf")
    ttf = compileTTF(ufo, removeOverlaps=True, overlapsBackend="pathops", flattenComponents=True,
                     useProductionNames=False)
    win_metrics(ttf).save(out / "ttf" / "Nerathis-Regular.ttf")
    w = TTFont(out / "ttf" / "Nerathis-Regular.ttf")
    w.flavor = "woff2"
    w.save(out / "webfonts" / "Nerathis-Regular.woff2")
    print("built", len(ufo), "glyphs")


if __name__ == "__main__":
    main()
