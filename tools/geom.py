"""Geometry primitives for the Kovra generator (boolean shapes on skia-pathops)."""
import math
import pathops
from pathops import Path, PathOp, LineCap, LineJoin
from fontTools.pens.transformPen import TransformPen

INF = 4000


class Sh:
    """A filled shape. | union, - difference, & intersection."""
    __slots__ = ("p",)

    def __init__(self, p=None):
        self.p = p if p is not None else Path()

    def __or__(self, o):
        return Sh(pathops.op(self.p, o.p, PathOp.UNION))

    def __sub__(self, o):
        return Sh(pathops.op(self.p, o.p, PathOp.DIFFERENCE))

    def __and__(self, o):
        return Sh(pathops.op(self.p, o.p, PathOp.INTERSECTION))

    def bounds(self):
        return self.p.bounds

    def empty(self):
        return len(list(self.p.contours)) == 0


def U(*shapes):
    out = Sh()
    for s in shapes:
        if s is None:
            continue
        out = out | s
    return out


def rect(x0, y0, x1, y1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    p = Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y0)
    p.lineTo(x1, y1)
    p.lineTo(x0, y1)
    p.close()
    return Sh(p)


def clip(s, x0=-INF, y0=-INF, x1=INF, y1=INF):
    return s & rect(x0, y0, x1, y1)


def poly(pts):
    p = Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return Sh(pathops.simplify(p))


def blob(top, right, bottom, left, k=0.585):
    """Smooth closed curve through four extreme points (tangent horizontal at
    top/bottom, vertical at left/right). k is the 'superness' of each quadrant."""
    (xt, yt), (xr, yr), (xb, yb), (xl, yl) = top, right, bottom, left
    p = Path()
    p.moveTo(xr, yr)
    p.cubicTo(xr, yr + k * (yt - yr), xt + k * (xr - xt), yt, xt, yt)
    p.cubicTo(xt - k * (xt - xl), yt, xl, yl + k * (yt - yl), xl, yl)
    p.cubicTo(xl, yl - k * (yl - yb), xb - k * (xb - xl), yb, xb, yb)
    p.cubicTo(xb + k * (xr - xb), yb, xr, yr - k * (yr - yb), xr, yr)
    p.close()
    return Sh(p)


def ell(x0, y0, x1, y1, k=0.585):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return blob((cx, y1), (x1, cy), (cx, y0), (x0, cy), k)


def ring(x0, y0, x1, y1, l, b, r, t, k=0.585, ki=None):
    ki = k + 0.02 if ki is None else ki
    return ell(x0, y0, x1, y1, k) - ell(x0 + l, y0 + b, x1 - r, y1 - t, ki)


def dshape(x0, y0, x1, y1, rx, k=0.585):
    """Straight left side, flat top/bottom, rounded right side."""
    rx = min(rx, x1 - x0)
    xc = x1 - rx
    cy = (y0 + y1) / 2
    ry = (y1 - y0) / 2
    p = Path()
    p.moveTo(x0, y0)
    p.lineTo(xc, y0)
    p.cubicTo(xc + k * rx, y0, x1, cy - k * ry, x1, cy)
    p.cubicTo(x1, cy + k * ry, xc + k * rx, y1, xc, y1)
    p.lineTo(x0, y1)
    p.close()
    return Sh(p)


_OFF = {"l": 0.5, "c": 0.0, "r": -0.5}


def seg(xb, yb, xt, yt, w, ab="c", at="c"):
    """Diagonal stroke with horizontal cuts at yb and yt. w = perpendicular
    thickness. xb/xt give the left ('l'), centre ('c') or right ('r') of the
    horizontal cut at each end."""
    if yt < yb:
        xb, yb, xt, yt, ab, at = xt, yt, xb, yb, at, ab
    wh = w
    for _ in range(12):
        cb = xb + _OFF[ab] * wh
        ct = xt + _OFF[at] * wh
        L = math.hypot(ct - cb, yt - yb)
        wh = w * L / (yt - yb)
    cb = xb + _OFF[ab] * wh
    ct = xt + _OFF[at] * wh
    return poly([(cb - wh / 2, yb), (cb + wh / 2, yb), (ct + wh / 2, yt), (ct - wh / 2, yt)])


def seg_wh(xb, yb, xt, yt, w, ab="c", at="c"):
    """Horizontal width of the stroke made by seg()."""
    wh = w
    for _ in range(12):
        cb = xb + _OFF[ab] * wh
        ct = xt + _OFF[at] * wh
        wh = w * math.hypot(ct - cb, yt - yb) / abs(yt - yb)
    return wh


def stroke(cmds, w, join="miter"):
    """Stroke an open skeleton. cmds: ('m',x,y) ('l',x,y) ('c',x1,y1,x2,y2,x3,y3)."""
    p = Path()
    for c in cmds:
        if c[0] == "m":
            p.moveTo(c[1], c[2])
        elif c[0] == "l":
            p.lineTo(c[1], c[2])
        elif c[0] == "c":
            p.cubicTo(*c[1:])
    j = LineJoin.MITER_JOIN if join == "miter" else LineJoin.ROUND_JOIN
    r = p.stroke(w, LineCap.BUTT_CAP, j, 6)
    if r is not None:
        p = r
    p.convertConicsToQuads()
    return Sh(pathops.simplify(p))


def xf(s, a=1, b=0, c=0, d=1, e=0, f=0):
    p = Path()
    s.p.draw(TransformPen(p.getPen(), (a, b, c, d, e, f)))
    return Sh(pathops.simplify(p))


def move(s, dx=0, dy=0):
    return xf(s, 1, 0, 0, 1, dx, dy)


def mirror(s, W):
    return xf(s, -1, 0, 0, 1, W, 0)


def flipv(s, H):
    return xf(s, 1, 0, 0, -1, 0, H)


def rot180(s, W, H):
    return xf(s, -1, 0, 0, -1, W, H)


def rotate(s, deg, cx, cy):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return xf(s, ca, sa, -sa, ca, cx - ca * cx + sa * cy, cy - sa * cx - ca * cy)


def shear(s, slant_deg):
    return xf(s, 1, 0, math.tan(math.radians(slant_deg)), 1, 0, 0)


def embolden(s, w):
    """Grow a shape outward by w/2 on every side (miter joins keep corners square)."""
    if w <= 0:
        return s
    p = Path()
    s.p.draw(p.getPen())
    r = p.stroke(w, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, 4)
    if r is not None:
        p = r
    p.convertConicsToQuads()
    return s | Sh(pathops.simplify(p))
