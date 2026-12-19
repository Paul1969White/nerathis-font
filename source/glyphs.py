"""Nerathis glyph designs.

Each glyph is a function of a Spec, so capitals and small caps come from the same
drawing at different heights and stem weights (small caps are redrawn, not scaled).
A glyph function returns Glyph(path, left_edge, right_edge, side_bearing_factors).
"""
import math
from dataclasses import dataclass

from geometry import (D, T, U, X, bar, beak, blade, diag, diamond, ellipse, knot,
                      mirror_x, mirror_y, pillar, rect, serif, shape, stem, stroke)


@dataclass(frozen=True)
class Spec:
    H: float      # letter height
    ST: float     # thick stem
    TH: float     # thin stroke
    SB: float     # base side bearing
    knots: bool = True

    @property
    def SL(self):  # serif reach beyond the stem
        return self.ST * 0.58

    @property
    def SH(self):  # serif bracket height
        return self.ST * 0.62

    @property
    def AR(self):  # arm thickness (E, F, L, T, Z)
        return self.TH * 1.25


CAP = Spec(H=700, ST=104, TH=36, SB=125)
SC = Spec(H=520, ST=88, TH=31, SB=92)
APEX = 1.33   # dagger-A apex as a multiple of letter height
FOOT = -0.22  # dagger-A foot depth as a multiple of letter height


@dataclass
class Glyph:
    path: object
    l: float = None   # optical left edge (default: bbox)
    r: float = None   # optical right edge (default: bbox)
    fl: float = 1.0   # left side-bearing factor
    fr: float = 1.0   # right side-bearing factor
    anchors: dict = None


def _edges(path):
    b = path.bounds
    return b[0], b[2]


# ---------------------------------------------------------------- helpers
def leg(top, foot, w, side, profile=((0, 0), (0.15, 0.45), (0.45, 0.9), (0.68, 1.0), (0.88, 0.7), (1, 0))):
    """Blade leg of the dagger A: straight outer edge from top to foot, inner edge bowed
    by up to w (perpendicular). side=+1 bows to the right of top->foot, -1 to the left."""
    (x0, y0), (x1, y1) = top, foot
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = dy / L * side, -dx / L * side
    inner = [(x0 + dx * f + nx * w * o, y0 + dy * f + ny * w * o) for f, o in profile]
    from geometry import _cr_segments
    from pathops import Path
    p = Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y1)
    rev = inner[::-1]
    for (_, c1, c2, e) in _cr_segments(rev, False):
        p.cubicTo(*c1, *c2, *e)
    p.close()
    p.simplify(fix_winding=True)
    return p


def bowl(x0, top, bottom, xr, s, thick=None, thin=None):
    """Closed-right bowl attached to a stem at x0 (P, R, B, D)."""
    thick = s.ST * 0.98 if thick is None else thick
    thin = s.TH * 1.05 if thin is None else thin
    yt, yb = top - thin / 2, bottom + thin / 2
    cx = xr - thick / 2
    ym = (yt + yb) / 2
    ry = (yt - yb) / 2
    xm = max(x0 + s.ST * 0.6, cx - ry * 1.05)
    pts = [(x0, yt, 1)] + arc(xm, ym, cx - xm, ry, 90, -90, 12) + [(x0, yb, 1)]
    return stroke(pts, stress=(thin, thick), start_dir=(1, 0), end_dir=(-1, 0), n=5)


# ---------------------------------------------------------------- capitals
def g_I(s):
    cx = s.ST / 2
    return Glyph(pillar(cx, 0, s.H, s, knot_at=s.H * 0.52))


def g_H(s):
    W = s.H * 0.88
    a, b = s.ST / 2, W - s.ST / 2
    yb = s.H * 0.53
    p = U(pillar(a, 0, s.H, s, knot_at=yb),
          pillar(b, 0, s.H, s, knot_at=yb),
          rect(a, yb - s.TH / 2, b, yb + s.TH / 2))
    return Glyph(p)


def g_T(s):
    W = s.H * 0.94
    cx = W / 2
    yt = s.H - s.AR
    p = U(pillar(cx, 0, yt + 2, s, head=None, knot_at=s.H * 0.5),
          rect(0, yt, W, s.H),
          beak(W, yt, s.AR, s, s.H * 0.17, down=True, right=True),
          beak(0, yt, s.AR, s, s.H * 0.17, down=True, right=False))
    return Glyph(p, fl=0.55, fr=0.55)


def g_E(s, middle=True, bottom=True):
    cx = s.ST / 2
    x_top, x_mid, x_bot = s.H * 0.66, s.H * 0.57, s.H * 0.72
    ym = s.H * 0.52
    parts = [pillar(cx, 0, s.H, s, foot="left" if bottom else "both", head="left"),
             rect(cx, s.H - s.AR, x_top, s.H),
             beak(x_top, s.H - s.AR, s.AR, s, s.H * 0.17, down=True)]
    if middle:
        mt = s.AR * 0.9
        parts += [rect(cx, ym - mt / 2, x_mid, ym + mt / 2),
                  beak(x_mid, ym - mt / 2, mt, s, s.H * 0.075, down=True, width=s.ST * 0.4),
                  beak(x_mid, ym + mt / 2, mt, s, s.H * 0.075, down=False, width=s.ST * 0.4)]
        if s.knots:
            parts.append(knot(cx, ym, s.ST))
    if bottom:
        parts += [rect(cx, 0, x_bot, s.AR),
                  beak(x_bot, s.AR, s.AR, s, s.H * 0.21, down=False)]
    return Glyph(U(*parts), fr=0.45)


def g_F(s):
    g = g_E(s, bottom=False)
    g.fr = 0.4
    return g


def g_L(s):
    cx = s.ST / 2
    x_bot = s.H * 0.66
    p = U(pillar(cx, 0, s.H, s, foot="left", knot_at=s.H * 0.55),
          rect(cx, 0, x_bot, s.AR),
          beak(x_bot, s.AR, s.AR, s, s.H * 0.21, down=False))
    return Glyph(p, fr=0.35)


def g_N(s):
    W = s.H * 0.92
    wl = s.TH * 1.55
    wd = s.ST * 1.15
    tip_y = -s.H * 0.12
    p = U(pillar(wl / 2, 0, s.H - 2, s, w=wl, head=None, knot_at=s.H * 0.5),
          pillar(W - wl / 2, s.H * 0.18, s.H, s, w=wl, foot=None, knot_at=s.H * 0.55),
          diag((wd / 2, s.H), (W - wd / 2, 0), wd, wd),
          blade((W - wd, 0.5), (W, 0.5), (W - wl * 0.3, tip_y), bulge_l=-6, bulge_r=4),
          # long blade serif reaching left from the head
          blade((wl * 0.4, s.H - s.ST * 0.75), (wd * 0.95, s.H), (-s.ST * 1.15, s.H + s.ST * 0.28),
                bulge_l=-s.ST * 0.1, bulge_r=s.ST * 0.12))
    return Glyph(p, l=0, r=W)


def g_R(s):
    cx = s.ST / 2
    yj = s.H * 0.45
    xr = s.H * 0.60
    p = U(pillar(cx, 0, s.H, s, head="left", knot_at=s.H * 0.28),
          bowl(cx, s.H, yj, xr, s),
          stroke([(s.ST * 1.2, yj + s.TH * 0.2, s.TH * 0.9),
                  (s.H * 0.40, yj - s.H * 0.17, s.ST * 0.80),
                  (s.H * 0.58, s.H * 0.05, s.ST * 0.72),
                  (s.H * 0.80, -s.H * 0.10, s.ST * 0.32),
                  (s.H * 1.10, -s.H * 0.155, 0)], n=8))
    return Glyph(p, r=xr + s.H * 0.08, fr=0.4)


def arc(cx, cy, rx, ry, a0, a1, n=10, w=1.0):
    """Points on an elliptical arc from angle a0 to a1 (degrees); w may be a function of 0..1."""
    out = []
    for i in range(n + 1):
        f = i / n
        a = math.radians(a0 + (a1 - a0) * f)
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a), w(f) if callable(w) else w))
    return out


S_PATH = [(0.90, 0.80, 0.62), (0.76, 0.95, 1.0), (0.50, 0.985, 1.0), (0.22, 0.94, 1.0), (0.07, 0.78, 1.0),
          (0.17, 0.615, 1.1), (0.50, 0.49, 1.28), (0.83, 0.365, 1.1), (0.93, 0.20, 1.0), (0.79, 0.05, 1.0),
          (0.50, 0.015, 1.0), (0.21, 0.06, 1.0), (0.06, 0.20, 0.62)]


def g_S(s, W=None):
    H = s.H
    W = H * 0.64 if W is None else W
    st = (s.TH * 1.05, s.ST * 0.98)
    pts = [(W * x, s.TH * 0.5 + (H - s.TH) * y, w) for x, y, w in S_PATH]
    p = stroke(pts, stress=st, n=6, start_dir=(0, 1), end_dir=(0, 1),
               spur_start=(H * 0.12, 1), spur_end=(H * 0.13, -1))
    return Glyph(p, fl=0.85, fr=0.85)


def dagger(cx, s, top=None):
    """The diamond-headed dagger inside the signature A."""
    H = s.H
    top = H * 0.52 if top is None else top
    wd = s.ST * 0.78
    yw = top - H * 0.145
    yn = top - H * 0.24
    head = shape((cx, top),
                 ((cx + wd * 0.18, top - H * 0.05), (cx + wd * 0.45, yw + H * 0.03), (cx + wd / 2, yw)),
                 ((cx + wd * 0.40, yw - H * 0.04), (cx + s.TH * 0.30, yn + H * 0.03), (cx + s.TH * 0.28, yn)),
                 (cx - s.TH * 0.28, yn),
                 ((cx - s.TH * 0.30, yn + H * 0.03), (cx - wd * 0.40, yw - H * 0.04), (cx - wd / 2, yw)),
                 ((cx - wd * 0.45, yw + H * 0.03), (cx - wd * 0.18, top - H * 0.05), (cx, top)))
    shaft = blade((cx - s.TH * 0.28, yn + 4), (cx + s.TH * 0.28, yn + 4), (cx, H * 0.01), bulge_l=-1, bulge_r=-1)
    return U(head, shaft)


def g_A(s):
    """Signature A: tall pointed arch, no crossbar, dagger inside."""
    H = s.H
    spread = H * 0.55
    cx = spread
    small = s.H < CAP.H  # small-cap a: lower apex so it does not read as a capital
    apex = (cx, H * (1.17 if small else APEX))
    foot = H * (-0.17 if small else FOOT)
    lf, rf = (cx - spread, foot), (cx + spread, foot)
    p = U(leg(apex, lf, s.TH * 1.35, side=-1),
          leg(apex, rf, s.ST * 0.86, side=1,
              profile=((0, 0), (0.12, 0.55), (0.35, 0.9), (0.68, 1.0), (0.9, 0.78), (1, 0))),
          dagger(cx, s))
    # barbs on the outer edges of the legs
    for f, sgn in ((0.62, -1), (0.62, 1)):
        x = cx + sgn * spread * f
        y = apex[1] + (lf[1] - apex[1]) * f
        p = U(p, blade((x - sgn * 4, y + s.H * 0.05), (x - sgn * 4, y - s.H * 0.02),
                       (x + sgn * s.ST * 0.28, y - s.H * 0.06), bulge_l=-2, bulge_r=2))
    # spacing measured at the baseline, so the spikes tuck under neighbours
    t0 = (0 - apex[1]) / (lf[1] - apex[1])
    return Glyph(p, l=cx - spread * t0, r=cx + spread * t0, fl=0.35, fr=0.35,
                 anchors={"top": (cx, apex[1] - H * 0.02)})


def g_A_bar(s):
    """Conventional crossbar A (stylistic alternate)."""
    H = s.H
    W = H * 0.96
    cx = W / 2
    top = H + s.H * 0.03
    tl, tr = s.TH * 1.3, s.ST * 1.1
    p = U(diag((cx - tl * 0.2, top), (tl / 2, 0), 1, tl),
          diag((cx + tr * 0.05, top), (W - tr / 2, 0), tr * 0.5, tr),
          shape((cx - s.TH * 0.8, top - s.H * 0.08), (cx, top + s.H * 0.02), (cx + s.TH * 0.9, top - s.H * 0.08)),
          rect(W * 0.25, H * 0.30, W * 0.76, H * 0.30 + s.TH),
          serif(tl / 2, 0, tl, s, Lr=s.SL * 0.7),
          serif(W - tr / 2, 0, tr, s, Ll=s.SL * 0.7))
    return Glyph(p, fl=0.35, fr=0.35, anchors={"top": (cx, top - H * 0.03)})




def g_B(s):
    cx = s.ST / 2
    yj = s.H * 0.535
    p = U(pillar(cx, 0, s.H, s, foot="left", head="left", knot_at=s.H * 0.27),
          bowl(cx, s.H, yj - s.TH * 0.5, s.H * 0.56, s, thick=s.ST * 0.85),
          bowl(cx, yj + s.TH * 0.5, 0, s.H * 0.64, s))
    return Glyph(p, fr=0.8)


def g_D(s):
    cx = s.ST / 2
    p = U(pillar(cx, 0, s.H, s, foot="left", head="left", knot_at=s.H * 0.5),
          bowl(cx, s.H, 0, s.H * 0.86, s, thick=s.ST * 1.02))
    return Glyph(p, fr=0.8)


def g_P(s):
    cx = s.ST / 2
    p = U(pillar(cx, 0, s.H, s, head="left", knot_at=s.H * 0.25),
          bowl(cx, s.H, s.H * 0.42, s.H * 0.62, s))
    return Glyph(p, fr=0.6)


def g_R(s):
    cx = s.ST / 2
    yj = s.H * 0.45
    xr = s.H * 0.63
    p = U(pillar(cx, 0, s.H, s, head="left", knot_at=s.H * 0.24),
          bowl(cx, s.H, yj, xr, s),
          stroke([(s.ST * 1.3, yj + s.TH * 0.5, s.TH * 0.4),
                  (s.H * 0.36, yj - s.H * 0.15, s.ST * 0.78),
                  (s.H * 0.56, s.H * 0.06, s.ST * 0.74),
                  (s.H * 0.82, -s.H * 0.10, s.ST * 0.34),
                  (s.H * 1.16, -s.H * 0.15, 0)], n=8))
    return Glyph(p, r=xr + s.H * 0.10, fr=0.4)


def ring_arc(s, W, a0, a1, cy=None, H=None):
    """Open round stroke (C, G) with vertical stress."""
    H = s.H if H is None else H
    cy = H / 2 if cy is None else cy
    rx, ry = W / 2 - s.ST * 0.5, H / 2 - s.TH * 0.5 + H * 0.012
    return arc(W / 2, cy, rx, ry, a0, a1, 16), (rx, ry)


def g_C(s):
    W = s.H * 0.88
    pts, (rx, ry) = ring_arc(s, W, 42, 322)
    pts[0] = pts[0][:2] + (0.6,)
    pts[-1] = pts[-1][:2] + (0.55,)
    p = stroke(pts, stress=(s.TH * 1.05, s.ST * 1.02), n=5, start_dir=(0, 1), end_dir=(0, 1),
               spur_start=(s.H * 0.16, 1), spur_end=(s.H * 0.11, 1))
    return Glyph(p, fl=0.75, fr=0.5)


def g_G(s):
    W = s.H * 0.90
    pts, (rx, ry) = ring_arc(s, W, 42, 318)
    pts[0] = pts[0][:2] + (0.6,)
    p = stroke(pts, stress=(s.TH * 1.05, s.ST * 1.02), n=5, start_dir=(0, 1), spur_start=(s.H * 0.16, 1))
    xs = W - s.ST * 0.48
    p = U(p, pillar(xs, s.H * 0.08, s.H * 0.47, s, w=s.ST * 0.92, foot=None, head="both"))
    return Glyph(p, fl=0.75, fr=0.75)


def g_O(s):
    W = s.H * 0.98
    o = s.H * 0.012
    cx, cy = W / 2, s.H / 2
    outer = ellipse(cx, cy, W / 2, s.H / 2 + o)
    inner = T(ellipse(cx, cy, W / 2 - s.ST * 1.02, s.H / 2 + o - s.TH * 1.05), rot=-8, about=(cx, cy))
    return Glyph(D(outer, inner), fl=0.75, fr=0.75)


def g_Q(s):
    g = g_O(s)
    W = s.H * 0.98
    tail = stroke([(W * 0.42, s.H * 0.04, s.TH),
                   (W * 0.62, -s.H * 0.07, s.ST * 0.7),
                   (W * 0.90, -s.H * 0.16, s.ST * 0.38),
                   (W * 1.22, -s.H * 0.19, 0)], n=8)
    return Glyph(U(g.path, tail), r=W, fl=0.75, fr=0.75)


def g_J(s):
    cx = s.H * 0.40
    p = U(pillar(cx, s.H * 0.08, s.H, s, foot=None, knot_at=s.H * 0.55),
          stroke([(cx, s.H * 0.12, s.ST * 0.98), (cx - s.ST * 0.06, -s.H * 0.06, s.ST * 0.9),
                  (cx - s.H * 0.18, -s.H * 0.21, s.ST * 0.45), (cx - s.H * 0.46, -s.H * 0.20, 0)],
                 start_dir=(0, -1), n=8))
    return Glyph(p, l=cx - s.ST / 2 - s.SL, fl=1.0)


def g_K(s):
    cx = s.ST / 2
    yj = s.H * 0.47
    xt = s.H * 0.70
    wa = s.TH * 1.45
    p = U(pillar(cx, 0, s.H, s, knot_at=s.H * 0.8),
          diag((s.ST * 0.8, yj - s.H * 0.08), (xt, s.H), wa, wa),
          serif(xt, s.H, wa, s, top=True),
          stroke([(s.ST * 0.9, yj + s.H * 0.02, s.TH),
                  (s.H * 0.30, yj - s.H * 0.08, s.ST * 0.7),
                  (s.H * 0.52, s.H * 0.10, s.ST * 0.78),
                  (s.H * 0.78, -s.H * 0.08, s.ST * 0.34),
                  (s.H * 1.08, -s.H * 0.15, 0)], n=8))
    return Glyph(p, r=xt + wa / 2 + s.SL * 0.5, fr=0.4)


def g_M(s):
    W = s.H * 1.10
    tl = s.TH * 1.5
    td = s.ST * 1.12
    vx, vy = W * 0.5, -s.H * 0.10
    xl_top, xl_bot = tl / 2 + W * 0.05, tl / 2
    xr_top, xr_bot = W - s.ST / 2 - W * 0.05, W - s.ST / 2
    p = U(diag((xl_top, s.H - 2), (xl_bot, 0), tl, tl),
          serif(xl_bot, 0, tl, s),
          diag((xl_top + td / 2 - tl / 2, s.H), (vx - td * 0.2, 0), td, td),
          blade((vx - td * 0.7, 0.5), (vx + td * 0.3, 0.5), (vx, vy), bulge_l=-4, bulge_r=3),
          diag((vx + tl * 0.2, 0), (xr_top - s.ST * 0.25, s.H), tl, tl),
          diag((xr_top, s.H), (xr_bot, 0), s.ST, s.ST),
          serif(xr_bot, 0, s.ST, s),
          serif(xr_top, s.H, s.ST, s, top=True, left=False),
          blade((xl_top - tl * 0.1, s.H - s.ST * 0.7), (xl_top + td * 0.6, s.H), (-s.ST * 0.95, s.H + s.ST * 0.14),
                bulge_l=-s.ST * 0.1, bulge_r=s.ST * 0.1))
    if s.knots:
        p = U(p, knot(W - s.ST / 2 - W * 0.025, s.H * 0.5, s.ST))
    return Glyph(p, l=0, r=W, fl=0.9)


def g_U(s):
    W = s.H * 0.88
    a, b = s.ST / 2, W - s.TH * 0.75
    yb = s.H * 0.34
    p = U(pillar(a, yb, s.H, s, foot=None, knot_at=s.H * 0.62),
          pillar(b, 0, s.H, s, w=s.TH * 1.5, foot=None),
          stroke(arc((a + b) / 2, yb, (b - a) / 2, yb - s.TH * 0.55, 180, 360, 14, w=lambda f: (
              s.TH * 1.1 + (s.ST * 0.98 - s.TH * 1.1) * max(0, 1 - 1.8 * f) ** 1.3 if f < 0.5
              else s.TH * 1.1 + s.TH * 0.4 * (2 * f - 1))), n=5, start_dir=(0, -1), end_dir=(0, 1)),
          blade((b - s.TH * 0.75, 1), (b + s.TH * 0.75, 1), (b + s.TH * 0.5, -s.H * 0.06)))
    return Glyph(p)


def _v(s, W, vy=None):
    vx = W / 2
    vy = -s.H * 0.10 if vy is None else vy
    td = s.ST * 1.12
    tl = s.TH * 1.45
    return U(diag((td / 2, s.H), (vx - td * 0.15, 0), td, td),
             blade((vx - td * 0.65, 0.5), (vx + td * 0.35, 0.5), (vx, vy), bulge_l=-4, bulge_r=3),
             diag((vx + tl * 0.1, 0), (W - tl / 2, s.H), tl, tl),
             serif(td / 2, s.H, td, s, top=True),
             serif(W - tl / 2, s.H, tl, s, top=True))


def g_V(s):
    W = s.H * 0.96
    return Glyph(_v(s, W), fl=0.3, fr=0.3)


def g_W(s):
    H = s.H
    W = H * 1.34
    td, tl = s.ST * 1.08, s.TH * 1.4
    v1, v2, xm = W * 0.27, W * 0.73, W * 0.5
    vy = -H * 0.09
    p = U(diag((td / 2, H), (v1 - td * 0.15, 0), td, td),
          blade((v1 - td * 0.65, 0.5), (v1 + td * 0.35, 0.5), (v1, vy), bulge_l=-4, bulge_r=3),
          diag((v1 + tl * 0.1, 0), (xm - tl * 0.3, H), tl, tl),
          diag((xm - td * 0.05, H), (v2 - td * 0.15, 0), td * 0.9, td),
          shape((xm - tl * 0.8, H - 30), (xm, H + H * 0.03), (xm + td * 0.4, H - 30)),
          blade((v2 - td * 0.65, 0.5), (v2 + td * 0.35, 0.5), (v2, vy), bulge_l=-4, bulge_r=3),
          diag((v2 + tl * 0.1, 0), (W - tl / 2, H), tl, tl),
          serif(td / 2, H, td, s, top=True), serif(W - tl / 2, H, tl, s, top=True))
    return Glyph(p, fl=0.3, fr=0.3)


def g_X(s):
    W = s.H * 0.90
    td, tl = s.ST * 1.1, s.TH * 1.45
    p = U(diag((td / 2, s.H), (W - td / 2, 0), td, td),
          diag((W - tl / 2 - s.ST * 0.1, s.H), (tl / 2 + s.ST * 0.1, 0), tl, tl),
          serif(td / 2, s.H, td, s, top=True), serif(W - td / 2, 0, td, s),
          serif(W - tl / 2 - s.ST * 0.1, s.H, tl, s, top=True), serif(tl / 2 + s.ST * 0.1, 0, tl, s))
    return Glyph(p, fl=0.4, fr=0.4)


def g_Y(s):
    W = s.H * 0.94
    cx, yj = W / 2, s.H * 0.44
    td, tl = s.ST * 1.1, s.TH * 1.45
    p = U(diag((td / 2, s.H), (cx, yj), td, s.ST),
          diag((W - tl / 2, s.H), (cx + s.ST * 0.2, yj + s.H * 0.02), tl, tl),
          pillar(cx, 0, yj + s.H * 0.02, s, head=None, knot_at=s.H * 0.22),
          serif(td / 2, s.H, td, s, top=True), serif(W - tl / 2, s.H, tl, s, top=True))
    return Glyph(p, fl=0.3, fr=0.3)


def g_Z(s):
    W = s.H * 0.82
    td = s.ST * 1.1
    p = U(rect(W * 0.07, s.H - s.AR, W, s.H),
          beak(W * 0.07, s.H - s.AR, s.AR, s, s.H * 0.16, down=True, right=False),
          diag((W - td / 2, s.H - s.AR), (td / 2, s.AR), td, td),
          rect(0, 0, W, s.AR),
          beak(W, s.AR, s.AR, s, s.H * 0.20, down=False))
    return Glyph(p, fl=0.5, fr=0.5)


def g_AE(s):
    W = s.H * 1.16
    xs = W * 0.50
    tl = s.ST * 1.1
    e = g_E(s)
    ep = T(e.path, dx=xs - s.ST / 2 - _edges(e.path)[0] - s.SL)
    p = U(D(ep, rect(xs - s.ST * 2, s.H * 0.7, xs - s.ST / 2 + 1, s.H + 50)),
          diag((xs - s.ST * 0.1, s.H), (tl / 2, 0), s.ST * 0.6, tl),
          serif(tl / 2, 0, tl, s, Lr=s.SL * 0.6),
          rect(W * 0.18, s.H * 0.30, xs, s.H * 0.30 + s.TH))
    return Glyph(p, fl=0.35, fr=0.45)


def g_OE(s):
    W = s.H * 1.2
    wo = s.H * 0.9
    o = g_O(s).path
    o = D(T(o, sx=wo / (s.H * 0.98)), rect(wo * 0.55, -50, wo + 50, s.H + 50))
    xs = wo * 0.55 + s.ST / 2 - 4
    e = g_E(s).path
    e = D(T(e, dx=xs - s.ST / 2), rect(xs - s.ST * 2, -50, xs - s.ST / 2 + 2, s.H + 50))
    p = U(o, e, stem(xs, 0, s.H, s.ST, waist=0.97))
    return Glyph(p, fl=0.75, fr=0.45)


def g_Oslash(s):
    W = s.H * 0.98
    p = U(g_O(s).path, diag((W * 0.88, s.H * 1.05), (W * 0.12, -s.H * 0.05), s.TH * 1.3, s.TH * 1.3))
    return Glyph(p, l=0, r=W, fl=0.75, fr=0.75)


def g_Lslash(s):
    g = g_L(s)
    cx = s.ST / 2
    slash = T(bar(-s.H * 0.21, s.H * 0.21, 0, s.TH * 1.25), rot=28, dx=cx, dy=s.H * 0.47)
    return Glyph(U(g.path, slash), l=0, r=s.H * 0.66, fr=0.35)


def g_Eth(s):
    g = g_D(s)
    cx = s.ST / 2
    return Glyph(U(g.path, bar(-s.H * 0.10, cx + s.H * 0.26, s.H * 0.5, s.TH * 1.25)), fl=0.8, fr=0.8)


def g_Thorn(s):
    cx = s.ST / 2
    p = U(pillar(cx, 0, s.H, s, knot_at=s.H * 0.12),
          bowl(cx, s.H * 0.80, s.H * 0.22, s.H * 0.62, s))
    return Glyph(p, fr=0.6)


def g_germandbls(s):
    a = g_S(s).path
    w = _edges(a)[1] - _edges(a)[0]
    return Glyph(U(a, T(a, dx=w + s.SB * 0.6)), fl=0.85, fr=0.85)


# ---------------------------------------------------------------- figures
def _fig(s):
    return s.H, s.ST * 0.94, s.TH * 1.05


def g_zero(s):
    H, st, th = _fig(s)
    W = H * 0.66
    cx, cy = W / 2, H / 2
    outer = ellipse(cx, cy, W / 2, H / 2 + 8)
    inner = ellipse(cx, cy, W / 2 - st, H / 2 + 8 - th * 1.1)
    return Glyph(D(outer, inner), fl=0.8, fr=0.8)


def g_one(s):
    H, st, th = _fig(s)
    cx = s.SL + st / 2
    p = U(pillar(cx, 0, H, s, w=st, head=None, knot_at=H * 0.5),
          blade((cx - st * 0.5, H - st * 1.25), (cx + st * 0.5, H), (cx - st * 1.6, H * 0.80),
                bulge_l=-st * 0.15, bulge_r=st * 0.1))
    return Glyph(p, fl=1.2, fr=1.2)


def g_two(s):
    H, st, th = _fig(s)
    W = H * 0.62
    p = U(stroke([(th * 0.6, H * 0.74, 0.6), (W * 0.22, H * 0.94, 1), (W * 0.5, H - th * 0.55, 1),
                  (W - st * 0.5, H * 0.72, 1.0), (W * 0.62, H * 0.40, 1.15), (W * 0.25, H * 0.15, 1.1),
                  (th * 0.5, s.AR * 0.5, 1.0)], stress=(th, st), n=6, start_dir=(0, 1),
                 spur_start=(H * 0.10, -1)),
          rect(th * 0.2, 0, W, s.AR),
          beak(W, s.AR, s.AR, s, H * 0.17, down=False))
    return Glyph(p, fl=0.8, fr=0.6)


def g_three(s):
    H, st, th = _fig(s)
    W = H * 0.60
    up = arc(W * 0.46, H * 0.76, W * 0.42 - st * 0.45, H * 0.24 - th * 0.5, 150, -90, 10)
    lo = arc(W * 0.48, H * 0.28, W * 0.52 - st * 0.48, H * 0.28 - th * 0.5, 90, -150, 12)
    up[0] = up[0][:2] + (0.6,)
    lo[-1] = lo[-1][:2] + (0.6,)
    p = U(stroke(up, stress=(th, st * 0.9), n=5, start_dir=(0, 1), spur_start=(H * 0.10, -1)),
          stroke(lo, stress=(th, st), n=5, end_dir=(0, 1), spur_end=(H * 0.11, -1)))
    return Glyph(p, fl=0.7, fr=0.8)


def g_four(s):
    H, st, th = _fig(s)
    W = H * 0.68
    xs = W * 0.70
    yb = H * 0.27
    p = U(pillar(xs, 0, H, s, w=st, head=None, knot_at=H * 0.55),
          diag((xs - st * 0.3, H), (th * 0.6, yb), th * 1.35, th * 1.35),
          rect(0, yb - s.AR / 2, W, yb + s.AR / 2),
          beak(W, yb - s.AR / 2, s.AR, s, H * 0.06, down=True, width=st * 0.35),
          beak(W, yb + s.AR / 2, s.AR, s, H * 0.06, down=False, width=st * 0.35))
    return Glyph(p, fl=0.6, fr=0.6)


def g_five(s):
    H, st, th = _fig(s)
    W = H * 0.60
    xl = st * 0.35
    yj = H * 0.56
    p = U(rect(xl, H - s.AR, W * 0.92, H),
          beak(W * 0.92, H - s.AR, s.AR, s, H * 0.12, down=False),
          diag((xl, H), (xl * 0.6, yj), th * 1.45, th * 1.45),
          stroke([(xl * 0.6, yj, 0.7)] + arc(W * 0.46, H * 0.30, W * 0.52 - st * 0.48, H * 0.30 - th * 0.5, 115, -150, 12)[2:],
                 stress=(th, st), n=5, end_dir=(0, 1), spur_end=(H * 0.11, -1)))
    return Glyph(p, fl=0.8, fr=0.8)


def g_six(s):
    H, st, th = _fig(s)
    W = H * 0.62
    cy = H * 0.31
    ring = D(ellipse(W / 2, cy, W / 2, cy + 6), ellipse(W / 2, cy, W / 2 - st, cy + 6 - th * 1.1))
    p = U(ring, stroke([(W * 0.86, H * 0.90, 0.6), (W * 0.55, H - th * 0.5, 1.0), (W * 0.18, H * 0.75, 1.0),
                        (st * 0.5, H * 0.42, 1.05), (st * 0.5, cy, 1.0)], stress=(th, st), n=6, end_dir=(0, -1),
                       start_dir=(0, 1), spur_start=(H * 0.10, 1)))
    return Glyph(p, fl=0.8, fr=0.8)


def g_nine(s):
    g = g_six(s)
    b = g.path.bounds
    return Glyph(T(g.path, sx=-1, sy=-1, about=((b[0] + b[2]) / 2, s.H / 2)), fl=0.8, fr=0.8)


def g_seven(s):
    H, st, th = _fig(s)
    W = H * 0.62
    p = U(rect(0, H - s.AR, W, H),
          beak(0, H - s.AR, s.AR, s, H * 0.14, down=True, right=False),
          stroke([(W - st * 0.2, H - s.AR, st * 0.5), (W * 0.62, H * 0.55, st * 1.05), (W * 0.38, H * 0.16, st),
                  (W * 0.32, 0, st * 0.9)], n=6, end_dir=(0, -1)))
    return Glyph(p, fl=0.6, fr=0.6)


def g_eight(s):
    H, st, th = _fig(s)
    W = H * 0.62
    yu, yl = H * 0.765, H * 0.285
    ru, rl = H * 0.235, H * 0.285
    up = D(ellipse(W / 2, yu, W * 0.43, ru), ellipse(W / 2, yu, W * 0.43 - st * 0.85, ru - th))
    lo = D(ellipse(W / 2, yl, W / 2, rl), ellipse(W / 2, yl, W / 2 - st, rl - th * 1.1))
    return Glyph(U(up, lo), fl=0.8, fr=0.8)


# ---------------------------------------------------------------- punctuation
def _dot(s, cx=None, y=0):
    w = s.ST * 1.05
    cx = w / 2 if cx is None else cx
    return diamond(cx, y + w * 0.62, w, w * 1.24)


def g_period(s):
    return Glyph(_dot(s), fl=0.8, fr=0.8)


def _comma(s, cx, y):
    w = s.ST * 1.05
    head = diamond(cx, y + w * 0.62, w, w * 1.24)
    tail = blade((cx - w * 0.3, y + w * 0.4), (cx + w * 0.5, y + w * 0.62), (cx - w * 0.55, y - s.H * 0.20),
                 bulge_l=-w * 0.05, bulge_r=w * 0.18)
    return U(head, tail)


def g_comma(s):
    return Glyph(_comma(s, s.ST * 0.55, 0), fl=0.8, fr=0.8)


def g_colon(s):
    return Glyph(U(_dot(s), _dot(s, y=s.H * 0.42)), fl=0.8, fr=0.8)


def g_semicolon(s):
    w = s.ST * 1.05
    return Glyph(U(_comma(s, w / 2, 0), _dot(s, cx=w / 2, y=s.H * 0.42)), fl=0.8, fr=0.8)


def g_exclam(s):
    w = s.ST * 1.05
    cx = w / 2
    p = U(_dot(s), blade((cx - w * 0.5, s.H), (cx + w * 0.5, s.H), (cx, s.H * 0.24), bulge_l=w * 0.08, bulge_r=w * 0.08))
    return Glyph(p, fl=0.9, fr=0.9)


def g_question(s):
    H = s.H
    W = H * 0.56
    cx = W * 0.47
    p = U(stroke([(s.TH * 0.6, H * 0.76, 0.6), (W * 0.30, H - s.TH * 0.55, 1.0), (W * 0.70, H - s.TH * 0.6, 1.0),
                  (W - s.ST * 0.45, H * 0.76, 1.0), (W * 0.70, H * 0.52, 1.0), (cx, H * 0.40, 1.1),
                  (cx, H * 0.25, 0.0)],
                 stress=(s.TH * 1.05, s.ST * 0.9), n=6, end_dir=(0, -1), start_dir=(0, 1),
                 spur_start=(H * 0.10, -1)),
          _dot(s, cx=cx))
    return Glyph(p, fl=0.8, fr=0.8)


def _tick(s, cx, top):
    w = s.ST * 0.85
    return blade((cx - w / 2, top), (cx + w / 2, top), (cx, top - s.H * 0.30), bulge_l=w * 0.08, bulge_r=w * 0.08)


def g_quotesingle(s):
    return Glyph(_tick(s, s.ST * 0.45, s.H), fl=0.9, fr=0.9)


def g_quotedbl(s):
    return Glyph(U(_tick(s, s.ST * 0.45, s.H), _tick(s, s.ST * 1.55, s.H)), fl=0.9, fr=0.9)


def _hook(s, cx, y, up=False):
    c = T(_comma(s, cx, 0), sx=0.82, sy=0.82, about=(cx, 0))
    if up:
        c = T(c, sx=-1, sy=-1, about=(cx, s.ST * 0.52))
    return T(c, dy=y)


def g_quoteright(s):
    return Glyph(_hook(s, s.ST * 0.5, s.H * 0.78), fl=0.8, fr=0.8)


def g_quoteleft(s):
    return Glyph(_hook(s, s.ST * 0.5, s.H * 0.70, up=True), fl=0.8, fr=0.8)


def g_quotedblright(s):
    return Glyph(U(_hook(s, s.ST * 0.5, s.H * 0.78), _hook(s, s.ST * 1.6, s.H * 0.78)), fl=0.8, fr=0.8)


def g_quotedblleft(s):
    return Glyph(U(_hook(s, s.ST * 0.5, s.H * 0.70, up=True), _hook(s, s.ST * 1.6, s.H * 0.70, up=True)), fl=0.8, fr=0.8)


def g_quotesinglbase(s):
    return Glyph(_hook(s, s.ST * 0.5, 0), fl=0.8, fr=0.8)


def g_quotedblbase(s):
    return Glyph(U(_hook(s, s.ST * 0.5, 0), _hook(s, s.ST * 1.6, 0)), fl=0.8, fr=0.8)


def g_hyphen(s):
    return Glyph(bar(0, s.H * 0.46, s.H * 0.38, s.TH * 1.5), fl=0.6, fr=0.6)


def g_endash(s):
    return Glyph(bar(0, s.H * 0.78, s.H * 0.38, s.TH * 1.4), fl=0.5, fr=0.5)


def g_emdash(s):
    return Glyph(bar(0, s.H * 1.40, s.H * 0.38, s.TH * 1.4), fl=0.5, fr=0.5)


def g_underscore(s):
    return Glyph(bar(0, s.H * 0.80, -s.H * 0.16, s.TH * 1.3), fl=0.1, fr=0.1)


def _paren(s):
    top, bot = s.H * 1.08, -s.H * 0.16
    cy = (top + bot) / 2
    h = top - bot
    return stroke([(s.H * 0.30, top, 0), (s.H * 0.08 + s.ST * 0.1, cy + h * 0.25, s.ST * 0.75),
                   (s.ST * 0.42, cy, s.ST * 0.88), (s.H * 0.08 + s.ST * 0.1, cy - h * 0.25, s.ST * 0.75),
                   (s.H * 0.30, bot, 0)], n=8)


def g_parenleft(s):
    return Glyph(_paren(s), fl=0.9, fr=0.6)


def g_parenright(s):
    p = _paren(s)
    b = p.bounds
    return Glyph(mirror_x(p, (b[0] + b[2]) / 2), fl=0.6, fr=0.9)


def _bracket(s):
    top, bot = s.H * 1.08, -s.H * 0.16
    w = s.ST * 0.72
    x1 = s.H * 0.30
    return U(stem(w / 2, bot, top, w, waist=0.94),
             rect(0, top - s.AR, x1, top), beak(x1, top - s.AR, s.AR, s, s.H * 0.08, down=True, width=w * 0.5),
             rect(0, bot, x1, bot + s.AR), beak(x1, bot + s.AR, s.AR, s, s.H * 0.08, down=False, width=w * 0.5))


def g_bracketleft(s):
    return Glyph(_bracket(s), fl=1.0, fr=0.5)


def g_bracketright(s):
    p = _bracket(s)
    b = p.bounds
    return Glyph(mirror_x(p, (b[0] + b[2]) / 2), fl=0.5, fr=1.0)


def g_slash(s):
    tw = s.TH * 1.9
    return Glyph(diag((0, -s.H * 0.14), (s.H * 0.52, s.H * 1.06), 2, tw * 1.0, bulge=0.6), fl=0.4, fr=0.4)


def g_asterisk(s):
    c = (0, s.H * 0.78)
    L = s.H * 0.20
    spokes = [T(blade((-s.TH * 0.6, 0), (s.TH * 0.6, 0), (0, L)), rot=a, dx=c[0], dy=c[1]) for a in range(0, 360, 60)]
    return Glyph(U(*spokes, diamond(c[0], c[1], s.TH * 2.2, s.TH * 2.2)), fl=0.7, fr=0.7)


def g_plus(s):
    cx, cy, r = s.H * 0.28, s.H * 0.36, s.H * 0.28
    return Glyph(U(bar(cx - r, cx + r, cy, s.TH * 1.4), T(bar(-r, r, 0, s.TH * 1.4), rot=90, dx=cx, dy=cy)), fl=0.6, fr=0.6)


def g_equal(s):
    r = s.H * 0.28
    return Glyph(U(bar(0, 2 * r, s.H * 0.27, s.TH * 1.3), bar(0, 2 * r, s.H * 0.47, s.TH * 1.3)), fl=0.6, fr=0.6)


def g_numbersign(s):
    H = s.H
    w = s.TH * 1.4
    p = U(diag((H * 0.28, H * 0.92), (H * 0.18, -H * 0.02), w, w), diag((H * 0.54, H * 0.92), (H * 0.44, -H * 0.02), w, w),
          bar(H * 0.02, H * 0.74, H * 0.62, w), bar(-H * 0.02, H * 0.70, H * 0.28, w))
    return Glyph(p, fl=0.5, fr=0.5)


def _small_ring(cx, cy, rx, ry, s):
    return D(ellipse(cx, cy, rx, ry), ellipse(cx, cy, rx - s.ST * 0.62, ry - s.TH * 0.9))


def g_percent(s):
    H = s.H
    p = U(_small_ring(H * 0.16, H * 0.76, H * 0.16, H * 0.24, s), _small_ring(H * 0.72, H * 0.24, H * 0.16, H * 0.24, s),
          diag((H * 0.78, H * 1.0), (H * 0.10, 0), s.TH * 1.5, s.TH * 1.5))
    return Glyph(p, fl=0.6, fr=0.6)


def g_at(s):
    H = s.H
    cx, cy = H * 0.50, H * 0.38
    R = H * 0.52
    bowl_ = _small_ring(cx - H * 0.03, cy, H * 0.20, H * 0.24, s)
    st = H * 0.17 + s.ST * 0.2
    outer = stroke([(cx + st, cy + H * 0.25, 1.0), (cx + st, cy - H * 0.14, 1.0), (cx + H * 0.33, cy - H * 0.22, 1)]
                   + arc(cx, cy, R, R * 0.95, -5, 300, 14, w=1.0)[1:],
                   stress=(s.TH * 1.0, s.ST * 0.75), n=5)
    return Glyph(U(bowl_, outer), fl=0.7, fr=0.7)


def g_ampersand(s):
    H = s.H
    W = H * 0.84
    st = (s.TH * 1.05, s.ST * 1.0)
    pts = [(W * 0.98, -H * 0.02, 0.6), (W * 0.62, H * 0.30, 0.9), (W * 0.30, H * 0.62, 1.0),
           (W * 0.30, H * 0.86, 0.9), (W * 0.46, H - s.TH * 0.5, 1.0), (W * 0.62, H * 0.86, 0.9),
           (W * 0.52, H * 0.66, 0.9), (W * 0.16, H * 0.42, 1.05), (s.ST * 0.5, H * 0.20, 1.0),
           (W * 0.30, s.TH * 0.55, 1.0), (W * 0.62, H * 0.12, 1.0), (W * 0.86, H * 0.40, 0.85)]
    p = U(stroke(pts, stress=st, n=6),
          T(bar(-H * 0.12, H * 0.12, 0, s.TH * 1.2), dx=W * 0.86, dy=H * 0.42))
    return Glyph(p, fl=0.6, fr=0.4)


def g_sterling(s):
    H = s.H
    W = H * 0.66
    xs = W * 0.36
    p = U(stroke([(W * 0.84, H * 0.80, 0.6), (W * 0.66, H - s.TH * 0.5, 1.0), (xs + s.ST * 0.1, H * 0.80, 1.0),
                  (xs, H * 0.45, 1.0), (xs - s.ST * 0.1, H * 0.14, 1.0), (W * 0.08, s.AR, 0.6)],
                 stress=(s.TH * 1.05, s.ST * 0.95), n=6, start_dir=(0, 1), spur_start=(H * 0.10, 1)),
          rect(0, 0, W, s.AR), beak(W, s.AR, s.AR, s, H * 0.15, down=False),
          bar(W * 0.02, W * 0.72, H * 0.45, s.TH * 1.3))
    return Glyph(p, fl=0.6, fr=0.6)


def g_dollar(s):
    g = g_S(s)
    b = g.path.bounds
    cx = (b[0] + b[2]) / 2
    p = U(g.path, T(bar(-s.H * 0.13, s.H * 1.13, 0, s.TH * 1.1), rot=90, dx=cx))
    return Glyph(p, fl=0.85, fr=0.85)


def g_euro(s):
    g = g_C(s)
    b = g.path.bounds
    x0 = b[0] - s.H * 0.08
    p = U(g.path, bar(x0, b[0] + s.H * 0.55, s.H * 0.40, s.TH * 1.2), bar(x0, b[0] + s.H * 0.60, s.H * 0.58, s.TH * 1.2))
    return Glyph(p, fl=0.6, fr=0.5)


def g_notdef(s):
    return Glyph(D(rect(0, 0, s.H * 0.6, s.H), rect(s.TH * 1.5, s.TH * 1.5, s.H * 0.6 - s.TH * 1.5, s.H - s.TH * 1.5)))


# ---------------------------------------------------------------- marks
# Drawn with the attachment point at (0, 0): marks above sit on it, marks below hang from it.
def _m(s):
    return s.H * 0.22


def m_acute(s):
    m = _m(s)
    return blade((m * 0.10, m), (m * 0.48, m * 0.86), (-m * 0.25, 0), bulge_l=-2, bulge_r=4)


def m_grave(s):
    return mirror_x(m_acute(s), 0)


def m_circumflex(s):
    m = _m(s)
    w = s.TH * 1.3
    return U(diag((0, m), (-m * 0.62, 0), w, 2), diag((0, m), (m * 0.62, 0), w * 1.4, 2),
             shape((-w * 0.6, m - w * 0.3), (0, m + w * 0.4), (w * 0.7, m - w * 0.3)))


def m_caron(s):
    return mirror_y(m_circumflex(s), _m(s) / 2)


def m_dieresis(s):
    m = _m(s)
    w = s.ST * 0.80
    return U(diamond(-m * 0.42, m * 0.45, w, w * 1.2), diamond(m * 0.42, m * 0.45, w, w * 1.2))


def m_dotaccent(s):
    m = _m(s)
    w = s.ST * 0.85
    return diamond(0, m * 0.45, w, w * 1.2)


def m_ring(s):
    m = _m(s)
    return D(ellipse(0, m * 0.55, m * 0.40, m * 0.55), ellipse(0, m * 0.55, m * 0.40 - s.TH * 1.3, m * 0.55 - s.TH * 0.85))


def m_tilde(s):
    m = _m(s)
    return stroke([(-m * 0.62, m * 0.15, 0), (-m * 0.30, m * 0.70, s.TH * 1.5), (m * 0.25, m * 0.25, s.TH * 1.5),
                   (m * 0.62, m * 0.82, 0)], n=8)


def m_macron(s):
    m = _m(s)
    return bar(-m * 0.62, m * 0.62, m * 0.35, s.TH * 1.3)


def m_breve(s):
    m = _m(s)
    return stroke([(-m * 0.55, m * 0.85, 0), (-m * 0.35, m * 0.25, s.TH * 1.4), (0, 0.02 * m + s.TH * 0.6, s.TH * 1.3),
                   (m * 0.35, m * 0.25, s.TH * 1.4), (m * 0.55, m * 0.85, 0)], n=8)


def m_hungarumlaut(s):
    a = T(m_acute(s), sx=0.85, sy=0.95)
    m = _m(s)
    return U(T(a, dx=-m * 0.32), T(a, dx=m * 0.32))


def m_cedilla(s):
    m = _m(s)
    return stroke([(0, s.TH, s.TH * 1.1), (m * 0.05, -m * 0.30, s.TH * 1.2), (m * 0.40, -m * 0.55, s.TH * 1.4),
                   (m * 0.10, -m * 0.92, s.TH * 1.0), (-m * 0.40, -m * 0.88, 0)], n=8)


def m_ogonek(s):
    m = _m(s)
    return stroke([(0, s.TH * 0.5, s.ST * 0.55), (-m * 0.25, -m * 0.38, s.ST * 0.45), (-m * 0.05, -m * 0.80, s.TH),
                   (m * 0.40, -m * 0.78, 0)], n=8)


def m_commaaccent(s):
    m = _m(s)
    return T(_comma(s, 0, 0), sx=0.75, sy=0.75, dy=-m * 0.95)


MARKS = {"acute": 0xB4, "grave": 0x60, "circumflex": 0x5E, "caron": 0x2C7, "dieresis": 0xA8,
         "dotaccent": 0x2D9, "ring": 0x2DA, "tilde": 0x2DC, "macron": 0xAF, "breve": 0x2D8,
         "hungarumlaut": 0x2DD, "cedilla": 0xB8, "ogonek": 0x2DB, "commaaccent": None}
BELOW = {"cedilla", "ogonek", "commaaccent"}


# ---------------------------------------------------------------- remaining ASCII and extras
def g_ellipsis(s):
    w = s.ST * 1.05
    step = w + s.SB * 0.9
    return Glyph(U(*[_dot(s, cx=w / 2 + i * step) for i in range(3)]), fl=0.8, fr=0.8)


def g_periodcentered(s):
    return Glyph(_dot(s, y=s.H * 0.30), fl=0.8, fr=0.8)


def _chev(s, h=None, x=0):
    h = s.H * 0.36 if h is None else h
    w = s.TH * 1.5
    cy = s.H * 0.38
    return U(diag((x + h * 0.55, cy + h / 2), (x, cy), w, w * 1.5), diag((x, cy), (x + h * 0.55, cy - h / 2), w * 1.5, w))


def g_guilsinglleft(s):
    return Glyph(_chev(s), fl=0.6, fr=0.6)


def g_guilsinglright(s):
    p = _chev(s)
    return Glyph(mirror_x(p, sum(p.bounds[::2]) / 2), fl=0.6, fr=0.6)


def g_guillemotleft(s):
    return Glyph(U(_chev(s), _chev(s, x=s.H * 0.26)), fl=0.6, fr=0.6)


def g_guillemotright(s):
    p = U(_chev(s), _chev(s, x=s.H * 0.26))
    return Glyph(mirror_x(p, sum(p.bounds[::2]) / 2), fl=0.6, fr=0.6)


def g_less(s):
    return Glyph(_chev(s, h=s.H * 0.56), fl=0.6, fr=0.6)


def g_greater(s):
    p = _chev(s, h=s.H * 0.56)
    return Glyph(mirror_x(p, sum(p.bounds[::2]) / 2), fl=0.6, fr=0.6)


def g_backslash(s):
    p = g_slash(s).path
    return Glyph(mirror_x(p, sum(p.bounds[::2]) / 2), fl=0.4, fr=0.4)


def g_bar(s):
    return Glyph(stem(s.TH * 0.75, -s.H * 0.18, s.H * 1.10, s.TH * 1.5, waist=0.85), fl=1.0, fr=1.0)


def g_asciitilde(s):
    m = s.H * 0.30
    return Glyph(T(stroke([(0, m * 0.15, 0), (m * 0.45, m * 0.75, s.TH * 1.5), (m * 1.15, m * 0.20, s.TH * 1.5),
                           (m * 1.6, m * 0.85, 0)], n=8), dy=s.H * 0.24), fl=0.6, fr=0.6)


def _brace(s):
    top, bot = s.H * 1.08, -s.H * 0.16
    cy = (top + bot) / 2
    x = s.H * 0.14
    w = s.ST * 0.62
    up = stroke([(x + s.H * 0.16, top - s.TH * 0.5, 0), (x + s.H * 0.02, top - s.H * 0.08, w),
                 (x, cy + s.H * 0.12, w * 0.9), (0, cy, 0)], n=8)
    return U(up, mirror_y(up, cy))


def g_braceleft(s):
    return Glyph(_brace(s), fl=0.9, fr=0.6)


def g_braceright(s):
    p = _brace(s)
    return Glyph(mirror_x(p, sum(p.bounds[::2]) / 2), fl=0.6, fr=0.9)


# ---------------------------------------------------------------- registry
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FIGS = "zero one two three four five six seven eight nine".split()
PUNCT = {
    "period": ".", "comma": ",", "colon": ":", "semicolon": ";", "exclam": "!", "question": "?",
    "quotesingle": "'", "quotedbl": '"', "hyphen": "-", "endash": "\u2013", "emdash": "\u2014",
    "parenleft": "(", "parenright": ")", "bracketleft": "[", "bracketright": "]", "ampersand": "&",
    "at": "@\uff20", "numbersign": "#", "percent": "%", "slash": "/", "asterisk": "*", "plus": "+",
    "equal": "=", "underscore": "_", "sterling": "\u00a3", "dollar": "$", "euro": "\u20ac",
    "quoteleft": "\u2018", "quoteright": "\u2019", "quotedblleft": "\u201c", "quotedblright": "\u201d",
    "quotesinglbase": "\u201a", "quotedblbase": "\u201e", "ellipsis": "\u2026", "periodcentered": "\u00b7",
    "guilsinglleft": "\u2039", "guilsinglright": "\u203a", "guillemotleft": "\u00ab", "guillemotright": "\u00bb",
    "less": "<", "greater": ">", "backslash": "\\", "bar": "|", "asciitilde": "~",
    "braceleft": "{", "braceright": "}",
}
SPECIAL = {  # drawn accented letters: cap name, cap code points, lowercase name, lowercase code points
    "AE": ([0xC6], "ae", [0xE6]), "OE": ([0x152], "oe", [0x153]), "Oslash": ([0xD8], "oslash", [0xF8]),
    "Lslash": ([0x141], "lslash", [0x142]), "Eth": ([0xD0, 0x110], "eth", [0xF0, 0x111]),
    "Thorn": ([0xDE], "thorn", [0xFE]),
}
ACCENTED = """
Agrave C0 E0 A grave; Aacute C1 E1 A acute; Acircumflex C2 E2 A circumflex; Atilde C3 E3 A tilde
Adieresis C4 E4 A dieresis; Aring C5 E5 A ring; Ccedilla C7 E7 C cedilla; Egrave C8 E8 E grave
Eacute C9 E9 E acute; Ecircumflex CA EA E circumflex; Edieresis CB EB E dieresis; Igrave CC EC I grave
Iacute CD ED I acute; Icircumflex CE EE I circumflex; Idieresis CF EF I dieresis; Ntilde D1 F1 N tilde
Ograve D2 F2 O grave; Oacute D3 F3 O acute; Ocircumflex D4 F4 O circumflex; Otilde D5 F5 O tilde
Odieresis D6 F6 O dieresis; Ugrave D9 F9 U grave; Uacute DA FA U acute; Ucircumflex DB FB U circumflex
Udieresis DC FC U dieresis; Yacute DD FD Y acute; Ydieresis 178 FF Y dieresis
Amacron 100 101 A macron; Abreve 102 103 A breve; Aogonek 104 105 A ogonek; Cacute 106 107 C acute
Ccaron 10C 10D C caron; Dcaron 10E 10F D caron; Emacron 112 113 E macron; Edotaccent 116 117 E dotaccent
Eogonek 118 119 E ogonek; Ecaron 11A 11B E caron; Gbreve 11E 11F G breve; Imacron 12A 12B I macron
Iogonek 12E 12F I ogonek; Idotaccent 130 - I dotaccent; Nacute 143 144 N acute; Ncaron 147 148 N caron
Omacron 14C 14D O macron; Ohungarumlaut 150 151 O hungarumlaut; Racute 154 155 R acute; Rcaron 158 159 R caron
Sacute 15A 15B S acute; Scedilla 15E 15F S cedilla; Scaron 160 161 S caron; Tcedilla 162 163 T cedilla
Tcaron 164 165 T caron; Umacron 16A 16B U macron; Uring 16E 16F U ring; Uhungarumlaut 170 171 U hungarumlaut
Uogonek 172 173 U ogonek; Zacute 179 17A Z acute; Zdotaccent 17B 17C Z dotaccent; Zcaron 17D 17E Z caron
Scommaaccent 218 219 S commaaccent; Tcommaaccent 21A 21B T commaaccent
"""


def _accented():
    for item in ACCENTED.replace("\n", ";").split(";"):
        if item.strip():
            name, cu, cl, base, mark = item.split()
            yield name, int(cu, 16), (None if cl == "-" else int(cl, 16)), base, mark


def mark_y(s, mark):
    return 0 if mark in BELOW else s.H + s.H * 0.075


def registry():
    """(glyph name, code points, function, spec) for every drawn glyph."""
    g = globals()
    out = [(".notdef", [], g_notdef, CAP)]
    for L in LETTERS:
        out.append((L, [ord(L)], g["g_" + L], CAP))
        lc = [ord(L.lower())] + ([0x131] if L == "I" else [])
        out.append((L.lower(), lc, g["g_" + L], SC))
    out += [("A.ss01", [], g_A_bar, CAP), ("a.ss01", [], g_A_bar, SC)]
    for name, (cu, lname, cl) in SPECIAL.items():
        out.append((name, cu, g["g_" + name], CAP))
        out.append((lname, cl, g["g_" + name], SC))
    out.append(("germandbls", [0xDF], g_germandbls, SC))
    for i, f in enumerate(FIGS):
        out.append((f, [0x30 + i], g["g_" + f], CAP))
    for name, chars in PUNCT.items():
        out.append((name, [ord(c) for c in chars], g["g_" + name], CAP))
    for mark, cp in MARKS.items():
        for suffix, spec, uni in (("", SC, [cp] if cp else []), (".case", CAP, [])):
            out.append((mark + suffix, uni, _mark_fn(mark), spec))
    return out


def _mark_fn(mark):
    fn = globals()["m_" + mark]

    def draw(s):
        y = mark_y(s, mark)
        key = "_ogonek" if mark == "ogonek" else ("_bottom" if mark in BELOW else "_top")
        return Glyph(T(fn(s), dy=y), fl=0.5, fr=0.5, anchors={key: (0, 0 if mark in BELOW else s.H)})
    return draw


def composites():
    """(name, code points, base glyph, [mark glyphs])."""
    out = []
    for name, cu, cl, base, mark in _accented():
        out.append((name, [cu], base, [mark + ".case"]))
        if cl is not None:
            out.append((name[0].lower() + name[1:], [cl], base.lower(), [mark]))
        if base == "A":
            out.append((name + ".ss01", [], "A.ss01", [mark + ".case"]))
            out.append(("a" + name[1:] + ".ss01", [], "a.ss01", [mark]))
    return out


def spaces():
    return [("space", [0x20], 260), ("nbspace", [0xA0], 260)]


def features(names):
    dag = sorted(n for n in names if n + ".ss01" in names)
    bar_ = [n + ".ss01" for n in dag]
    uc = sorted(n for n in names if n[0].isupper() and n.lower() in names and n.lower() != n)
    sc = [n.lower() for n in uc]
    return f"""languagesystem DFLT dflt;
languagesystem latn dflt;

@A_dagger = [{' '.join(dag)}];
@A_crossbar = [{' '.join(bar_)}];
@UC = [{' '.join(uc)}];
@SC = [{' '.join(sc)}];

feature ss01 {{
    featureNames {{ name "Crossbar A"; }};
    sub @A_dagger by @A_crossbar;
}} ss01;

feature salt {{
    sub @A_dagger by @A_crossbar;
}} salt;

feature c2sc {{
    sub @UC by @SC;
}} c2sc;
"""
