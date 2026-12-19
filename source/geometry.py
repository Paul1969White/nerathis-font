"""Drawing primitives for Nerathis.

Every primitive returns a skia-pathops Path in font units (y up, baseline 0).
Glyphs are built by unioning primitives and subtracting counters.
"""
import math

from fontTools.pens.transformPen import TransformPen
from pathops import Path, PathOp, op

K = 0.5523  # cubic circle constant


# ---------------------------------------------------------------- basics
def shape(start, *segs):
    """Closed contour. Each seg is (x, y) for a line or ((x1,y1),(x2,y2),(x3,y3)) for a cubic."""
    p = Path()
    p.moveTo(*start)
    for s in segs:
        if isinstance(s[0], (tuple, list)):
            (a, b), (c, d), (e, f) = s
            p.cubicTo(a, b, c, d, e, f)
        else:
            p.lineTo(*s)
    p.close()
    return p


def U(*paths):
    out = Path()
    for p in paths:
        if p is None:
            continue
        if isinstance(p, (list, tuple)):
            p = U(*p)
        out = op(out, p, PathOp.UNION)
    return out


def D(a, *bs):
    for b in bs:
        a = op(a, b, PathOp.DIFFERENCE)
    return a


def X(a, b):
    return op(a, b, PathOp.INTERSECTION)


def T(path, dx=0, dy=0, sx=1, sy=1, rot=0, about=(0, 0)):
    """Scale/rotate about `about`, then translate."""
    ax, ay = about
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    # p' = R*S*(p - about) + about + d
    xx, xy, yx, yy = c * sx, s * sx, -s * sy, c * sy
    dx_ = ax + dx - (xx * ax + yx * ay)
    dy_ = ay + dy - (xy * ax + yy * ay)
    out = Path()
    path.draw(TransformPen(out.getPen(), (xx, xy, yx, yy, dx_, dy_)))
    return out


def mirror_x(path, x):
    return T(path, sx=-1, about=(x, 0))


def mirror_y(path, y):
    return T(path, sy=-1, about=(0, y))


def rect(x0, y0, x1, y1):
    return shape((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def ellipse(cx, cy, rx, ry):
    kx, ky = rx * K, ry * K
    return shape(
        (cx + rx, cy),
        ((cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry)),
        ((cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy)),
        ((cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry)),
        ((cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy)),
    )


def bounds(path):
    return path.bounds  # (xmin, ymin, xmax, ymax)


# ---------------------------------------------------------------- strokes
def stem(cx, y0, y1, w, waist=0.90):
    """Vertical stem whose sides curve gently inward (flared Roman stem)."""
    hw = w / 2
    d = hw * (1 - waist) / 0.75
    h = y1 - y0
    return shape(
        (cx - hw, y0),
        (cx + hw, y0),
        ((cx + hw - d, y0 + h / 3), (cx + hw - d, y0 + 2 * h / 3), (cx + hw, y1)),
        (cx - hw, y1),
        ((cx - hw + d, y0 + 2 * h / 3), (cx - hw + d, y0 + h / 3), (cx - hw, y0)),
    )


def knot(cx, yk, w, size=1.0):
    """Small paired spurs on a stem: the 'knuckle' seen on the cover lettering."""
    hw = w * 0.45
    kp, kh = w * 0.15 * size, w * 0.34 * size
    out = []
    for sgn in (1, -1):
        x = cx + sgn * hw
        out.append(shape((x - sgn * 6, yk - kh), (x + sgn * kp, yk), (x - sgn * 6, yk + kh)))
    return U(*out)


def diag(p0, p1, w0, w1, bulge=0.0):
    """Quad from p0 to p1, widths measured horizontally, ends cut horizontally.
    bulge > 0 swells the middle (as a fraction of the mean width)."""
    (x0, y0), (x1, y1) = p0, p1
    if not bulge:
        return shape((x0 - w0 / 2, y0), (x0 + w0 / 2, y0), (x1 + w1 / 2, y1), (x1 - w1 / 2, y1))
    b = bulge * (w0 + w1) / 2

    def side(sgn):
        a = (x0 + sgn * w0 / 2, y0)
        z = (x1 + sgn * w1 / 2, y1)
        c1 = (a[0] + (z[0] - a[0]) / 3 + sgn * b, a[1] + (z[1] - a[1]) / 3)
        c2 = (a[0] + 2 * (z[0] - a[0]) / 3 + sgn * b, a[1] + 2 * (z[1] - a[1]) / 3)
        return a, c1, c2, z

    ra, rc1, rc2, rz = side(1)
    la, lc1, lc2, lz = side(-1)
    return shape(la, ra, (rc1, rc2, rz), lz, (lc2, lc1, la))


def blade(base_l, base_r, tip, bulge_l=0.0, bulge_r=0.0):
    """Tapering spike from a base edge to a sharp tip; bulges bow the sides outward
    (in units, measured perpendicular-ish to the side)."""
    def bow(a, z, amt):
        dx, dy = z[0] - a[0], z[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = dy / L, -dx / L
        return ((a[0] + dx / 3 + nx * amt, a[1] + dy / 3 + ny * amt),
                (a[0] + 2 * dx / 3 + nx * amt, a[1] + 2 * dy / 3 + ny * amt))

    c1, c2 = bow(base_r, tip, bulge_r)
    c3, c4 = bow(tip, base_l, bulge_l)
    return shape(base_l, base_r, (c1, c2, tip), (c3, c4, base_l))


def diamond(cx, cy, w, h, top=None, bottom=None):
    top = h / 2 if top is None else top
    bottom = h / 2 if bottom is None else bottom
    return shape((cx, cy - bottom), (cx + w / 2, cy), (cx, cy + top), (cx - w / 2, cy))


def _cr_segments(pts, closed, start_dir=None, end_dir=None):
    n = len(pts)
    segs = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p1, p2 = pts[i], pts[(i + 1) % n]
        if closed:
            p0, p3 = pts[(i - 1) % n], pts[(i + 2) % n]
        else:
            p0 = pts[i - 1] if i > 0 else None
            p3 = pts[i + 2] if i + 2 < n else None
        L = math.dist(p1, p2)
        if p0 is None:
            d = start_dir or (p2[0] - p1[0], p2[1] - p1[1])
            m = math.hypot(*d) or 1
            c1 = (p1[0] + d[0] / m * L / 3, p1[1] + d[1] / m * L / 3)
        else:
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        if p3 is None:
            d = end_dir or (p2[0] - p1[0], p2[1] - p1[1])
            m = math.hypot(*d) or 1
            c2 = (p2[0] - d[0] / m * L / 3, p2[1] - d[1] / m * L / 3)
        else:
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((p1, c1, c2, p2))
    return segs


def _bez(seg, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    mt = 1 - t
    x = mt**3 * x0 + 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + t**3 * x3
    y = mt**3 * y0 + 3 * mt * mt * t * y1 + 3 * mt * t * t * y2 + t**3 * y3
    dx = 3 * mt * mt * (x1 - x0) + 6 * mt * t * (x2 - x1) + 3 * t * t * (x3 - x2)
    dy = 3 * mt * mt * (y1 - y0) + 6 * mt * t * (y2 - y1) + 3 * t * t * (y3 - y2)
    return x, y, dx, dy


def _cr_contour(pts, closed):
    """Smooth closed contour through pts (Catmull-Rom -> cubics)."""
    p = Path()
    segs = _cr_segments(pts, closed)
    p.moveTo(*pts[0])
    for (_, c1, c2, e) in segs:
        p.cubicTo(*c1, *c2, *e)
    p.close()
    return p


def stroke(pts, stress=None, closed=False, start_dir=None, end_dir=None, n=6,
           spur_start=None, spur_end=None):
    """Variable-width stroke along a Catmull-Rom centreline.

    pts: [(x, y, w), ...]. Without `stress`, w is the stroke width at that point.
    With stress=(thin, thick), the width comes from the stroke direction
    (vertical = thick, horizontal = thin) and w is a multiplier.
    spur_start/spur_end=(length, outer): blade serif growing out of that end of the
    stroke, its straight edge on the right (outer=1) or left (outer=-1) side.
    """
    xy = [(p[0], p[1]) for p in pts]
    ws = [p[2] for p in pts]
    segs = _cr_segments(xy, closed, start_dir, end_dir)
    L, R = [], []
    nw = len(ws)

    def slope(i):  # Catmull-Rom slope of the width profile at control point i
        if closed:
            return (ws[(i + 1) % nw] - ws[(i - 1) % nw]) / 2
        if i == 0 or i == nw - 1:
            return 0.0
        return (ws[i + 1] - ws[i - 1]) / 2

    for i, seg in enumerate(segs):
        j = (i + 1) % nw
        wa, wb, ma, mb = ws[i], ws[j], slope(i), slope(j)
        last = (i == len(segs) - 1) and not closed
        steps = n + 1 if last else n
        for k in range(steps):
            t = k / n
            x, y, dx, dy = _bez(seg, t)
            m = math.hypot(dx, dy) or 1e-9
            nx, ny = -dy / m, dx / m
            t2, t3 = t * t, t * t * t
            f = ((2 * t3 - 3 * t2 + 1) * wa + (t3 - 2 * t2 + t) * ma
                 + (-2 * t3 + 3 * t2) * wb + (t3 - t2) * mb)
            if stress:
                thin, thick = stress
                c = dx / m
                w = (thin + (thick - thin) * (1 - c ** 4)) * f
            else:
                w = max(f, 0.0)
            L.append((x + nx * w / 2, y + ny * w / 2))
            R.append((x - nx * w / 2, y - ny * w / 2))
    if closed:
        outer = _cr_contour(L, True)
        inner = _cr_contour(R[::-1], True)
        a, b = outer, inner
        return D(U(a), U(b)) if abs(a.area) > abs(b.area) else D(U(b), U(a))
    p = Path()
    p.moveTo(*L[0])
    for (_, c1, c2, e) in _cr_segments(L, False):
        p.cubicTo(*c1, *c2, *e)
    Rr = R[::-1]
    p.lineTo(*Rr[0])
    for (_, c1, c2, e) in _cr_segments(Rr, False):
        p.cubicTo(*c1, *c2, *e)
    p.close()
    p.simplify(fix_winding=True)
    if spur_start:
        x, y, dx, dy = _bez(segs[0], 0)
        p = U(p, _spur(L[0], R[0], (-dx, -dy), *spur_start))
    if spur_end:
        x, y, dx, dy = _bez(segs[-1], 1)
        p = U(p, _spur(L[-1], R[-1], (dx, dy), *spur_end))
    return p


def _spur(a, b, d, length, outer):
    """Blade growing from the stroke-end cap a-b in direction d."""
    m = math.hypot(*d) or 1
    d = (d[0] / m, d[1] / m)
    o, i = (a, b) if (a[0] - b[0]) * outer > 0 else (b, a)
    o = (o[0] - d[0] * 3, o[1] - d[1] * 3)
    i = (i[0] - d[0] * 3, i[1] - d[1] * 3)
    w = math.dist(o, i)
    tip = (o[0] + d[0] * length + (i[0] - o[0]) * 0.10, o[1] + d[1] * length + (i[1] - o[1]) * 0.10)
    c1 = (tip[0] + (i[0] - o[0]) * 0.12 - d[0] * length * 0.45, tip[1] + (i[1] - o[1]) * 0.12 - d[1] * length * 0.45)
    c2 = (i[0] + d[0] * w * 0.15, i[1] + d[1] * w * 0.15)
    return shape(o, tip, (c1, c2, i))


# ---------------------------------------------------------------- serifs
def _half_serif(cx, hw, L, h, lift):
    """Right half of a foot serif in local coords (base on y=0, growing up)."""
    tip = (cx + hw + L, lift)
    return shape(
        (cx, 0),
        (cx + hw * 0.5, 0),
        ((cx + hw + L * 0.45, 0), (cx + hw + L * 0.85, lift * 0.3), tip),
        ((cx + hw + L * 0.55, lift + h * 0.10), (cx + hw + 1, h * 0.30), (cx + hw - 2, h)),
        (cx, h),
    )


def serif(cx, y, w, sp, left=True, right=True, top=False, Ll=None, Lr=None, h=None):
    """Bracketed blade serif on a stem of width w centred at cx.
    top=True puts it at the head of a stem (pointing down from line y)."""
    hw = w / 2
    h = sp.SH if h is None else h
    lift = sp.ST * 0.07
    parts = []
    if right:
        parts.append(_half_serif(cx, hw, sp.SL if Lr is None else Lr, h, lift))
    if left:
        parts.append(mirror_x(_half_serif(cx, hw, sp.SL if Ll is None else Ll, h, lift), cx))
    out = U(*parts)
    if top:
        out = mirror_y(out, 0)
    return T(out, dy=y)


def beak(x, y, t, sp, length, down=True, right=True, width=None):
    """Vertical blade serif at the end of a horizontal arm.
    Arm band is y..y+t (down=True: beak hangs below y) or y-t..y (down=False: rises above y).
    The arm ends at x; right=True means the arm extends leftwards from x."""
    bw = sp.ST * 0.55 if width is None else width
    bl = length
    o = bl * 0.06
    p = shape(
        (-bw - 4, t),
        (o * 0.5, t),
        ((o * 0.8, t * 0.3), (o, -bl * 0.6), (o * 1.6, -bl)),
        ((o * 0.2, -bl * 0.5), (-bw * 0.55, -2), (-bw - 4, -1)),
    )
    if not right:
        p = mirror_x(p, 0)
    if not down:
        p = mirror_y(p, 0)
    return T(p, dx=x, dy=y)


# ---------------------------------------------------------------- composites
def pillar(cx, y0, y1, sp, w=None, foot="both", head="both", knot_at=None, waist=0.90):
    """Stem with optional blade serifs at foot (y0) and head (y1)."""
    w = sp.ST if w is None else w
    parts = [stem(cx, y0, y1, w, waist)]
    sides = {"both": (True, True), "left": (True, False), "right": (False, True), None: None}
    if sides[foot]:
        l, r = sides[foot]
        parts.append(serif(cx, y0, w, sp, left=l, right=r))
    if sides[head]:
        l, r = sides[head]
        parts.append(serif(cx, y1, w, sp, left=l, right=r, top=True))
    if knot_at is not None and sp.knots:
        parts.append(knot(cx, knot_at, w))
    return U(*parts)


def arm(x0, x1, y, t, sp):
    """Thin horizontal arm band y..y+t."""
    return rect(x0, y, x1, y + t)


def bar(x0, x1, yc, t):
    """Horizontal bar with pointed blade ends (hyphen, dashes, crossbars)."""
    e = t * 1.6
    return shape((x0, yc), (x0 + e, yc - t / 2), (x1 - e, yc - t / 2), (x1, yc), (x1 - e, yc + t / 2), (x0 + e, yc + t / 2))
