"""Profile-based kerning for a curated list of common pairs.

For each pair the horizontal gap between the right profile of the left glyph and the
left profile of the right glyph is measured in 10-unit bands across the shared letter
height. The kern moves the pair so that a blend of its mean and its minimum gap matches
the H-H reference, without letting the glyphs come closer than 40% of the reference.
"""
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import DecomposingRecordingPen

import glyphs as G

LEFT = "A F K L P R T V W Y D O Q C B E X Z".split()
PAIRS = {
    "A": "T V W Y C G O Q U J quoteright quotedblright quotesingle quotedbl",
    "F": "A J O comma period",
    "K": "O C G Q",
    "L": "T V W Y O quoteright quotedblright quotesingle quotedbl",
    "P": "A J comma period",
    "R": "T V W Y O",
    "T": "A C G O Q J S comma period hyphen colon semicolon",
    "V": "A C G O Q J S comma period hyphen colon semicolon",
    "W": "A C G O Q J comma period hyphen",
    "Y": "A C G O Q J S comma period hyphen colon semicolon",
    "D": "A V W Y X comma period",
    "O": "A V W Y X T comma period",
    "Q": "V W Y T",
    "C": "O",
    "B": "V W Y T",
    "E": "J",
    "X": "O C G Q",
    "Z": "O",
}
PUNCT_LEFT = {
    "quoteleft": "A J", "quotedblleft": "A J", "quotesingle": "A J", "quotedbl": "A J",
    "comma": "T V W Y quoteright quotedblright", "period": "T V W Y quoteright quotedblright",
    "hyphen": "T V W Y A", "parenleft": "J", "bracketleft": "J",
}
BAND = 10
FACTOR_MEAN, FACTOR_MIN = 0.45, 0.35
CLOSEST = 0.40
MAX_KERN = 260


class _Flat(BasePen):
    def __init__(self):
        super().__init__(None)
        self.edges = []
        self.start = self.cur = None

    def _moveTo(self, p):
        self.start = self.cur = p

    def _lineTo(self, p):
        self.edges.append((self.cur, p))
        self.cur = p

    def _curveToOne(self, a, b, c):
        p0 = self.cur
        for i in range(1, 9):
            t = i / 8
            mt = 1 - t
            p = tuple(mt ** 3 * p0[k] + 3 * mt * mt * t * a[k] + 3 * mt * t * t * b[k] + t ** 3 * c[k] for k in (0, 1))
            self._lineTo(p)

    def _qCurveToOne(self, a, b):
        p0 = self.cur
        for i in range(1, 9):
            t = i / 8
            mt = 1 - t
            self._lineTo(tuple(mt * mt * p0[k] + 2 * mt * t * a[k] + t * t * b[k] for k in (0, 1)))

    def _closePath(self):
        if self.cur != self.start:
            self._lineTo(self.start)


def profile(ufo, name):
    """{band index: (min x, max x)} of the glyph's ink."""
    rec = DecomposingRecordingPen(ufo)
    ufo[name].draw(rec)
    flat = _Flat()
    rec.replay(flat)
    prof = {}
    for (x0, y0), (x1, y1) in flat.edges:
        if y0 == y1:
            continue
        lo, hi = sorted((y0, y1))
        for b in range(int(lo // BAND), int(hi // BAND) + 1):
            y = b * BAND + BAND / 2
            if lo <= y <= hi:
                x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
                a, c = prof.get(b, (x, x))
                prof[b] = (min(a, x), max(c, x))
    return prof


def gaps(ufo, profs, left, right):
    """Horizontal gaps in every band where both glyphs have ink."""
    pl, pr = profs[left], profs[right]
    w = ufo[left].width
    return [w - pl[b][1] + pr[b][0] for b in pl if b in pr]


def kern_value(ufo, profs, left, right, ref):
    g = gaps(ufo, profs, left, right)
    if not g:
        return 0
    mean, low = sum(g) / len(g), min(g)
    k = -(FACTOR_MEAN * (mean - ref["mean"]) + FACTOR_MIN * (low - ref["min"]))
    k = max(k, CLOSEST * ref["min"] - low)  # never closer than CLOSEST x reference
    k = max(-MAX_KERN, min(0, k))
    return int(round(k / 5.0) * 5)


def auto_kern(ufo):
    names = set(ufo.keys())
    members = {}
    for name, _, base, _ in G.composites():
        members.setdefault(base, []).append(name)
    groups = {}
    for side in (1, 2):
        for base, extra in members.items():
            groups[f"public.kern{side}.{base}"] = [base] + extra
    profs = {}

    def prof(n):
        if n not in profs:
            profs[n] = profile(ufo, n)
        return profs[n]

    refs = {}
    for case in ("H", "h"):
        prof(case)
        g = gaps(ufo, profs, case, case)
        refs[case] = {"mean": sum(g) / len(g), "min": min(g)}

    def candidates(n, side):
        """The glyph plus the group members reaching highest and lowest (accents)."""
        grp = groups.get(f"public.kern{side}.{n}", [n])
        for m in grp:
            prof(m)
        hi = max(grp, key=lambda m: max(profs[m]))
        lo = min(grp, key=lambda m: min(profs[m]))
        return {n, hi, lo}

    def key(n, side):
        grp = f"public.kern{side}.{n}"
        return grp if grp in groups else n

    pairs = []
    for l, rs in PAIRS.items():
        for r in rs.split():
            pairs.append((l, r))
    for l, rs in PUNCT_LEFT.items():
        for r in rs.split():
            pairs.append((l, r))
    kerning = {}
    for l, r in pairs:
        variants = {(l, r)}
        lc_l = l.lower() if len(l) == 1 else l
        lc_r = r.lower() if len(r) == 1 else r
        variants |= {(lc_l, lc_r), (l, lc_r), (lc_l, r)}
        for a, b in list(variants):
            if a in ("A", "a"):
                variants.add((a + ".ss01", b))
            if b in ("A", "a"):
                variants.add((a, b + ".ss01"))
        for a, b in variants:
            if a not in names or b not in names:
                continue
            ref = refs["h" if (a[0].islower() and b[0].islower()) else "H"]
            v = max(kern_value(ufo, profs, ca, cb, ref)
                    for ca in candidates(a, 1) for cb in candidates(b, 2))
            if v:
                kerning[(key(a, 1), key(b, 2))] = v
    return groups, kerning
