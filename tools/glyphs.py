"""Kovra glyph construction. Every glyph is drawn from the weight parameters P."""
from geom import (INF, Sh, U, rect, clip, poly, blob, ell, ring, dshape, seg, seg_wh,
                  stroke, move, mirror, flipv, rot180, rotate, xf, embolden)


class Params:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def make_glyphs(P):
    V, H, C = P.V, P.H, P.C            # lowercase stem, horizontal, curve
    VC, HC, CC = P.VC, P.HC, P.CC      # caps stem, horizontal, curve
    XH, CAP, ASC, DESC = P.XH, P.CAP, P.ASC, P.DESC
    O, OC = P.O, P.OC
    K, KI = P.K, P.KI
    d = P.DOT                          # dot size

    def wd(x):
        return x * P.WS + (V - 84) * P.WG

    # spacing units
    sS, sR, sD = P.sbS, P.sbR, P.sbD          # lowercase straight / round / diagonal
    cS, cR, cD = P.cbS, P.cbR, P.cbD          # caps

    g = {}  # name -> dict(u=[codepoints], s=shape, l=lsb, r=rsb) or adv=fixed

    def put(name, u, s, l, r, adv=None):
        g[name] = dict(u=u if isinstance(u, list) else ([u] if u is not None else []),
                       s=s, l=l, r=r, adv=adv)

    # ---------- shared builders ----------
    def arch(x0, x1, cy, top, t, rt, v=V, ox=0.25, ix=0.55):
        ry = top - cy
        outer = ell(x0 + v * ox, cy - ry, x1, top, K)
        ryi = top - t - cy
        inner = ell(x0 + v * ix, cy - ryi, x1 - rt, top - t, KI)
        return clip(outer - inner, y0=cy)

    def bowl_right(x0, W, bot, top, v, h, c, ox=0.25, ix=0.55):
        """Bowl attached to a stem whose left edge is x0 (stem width v)."""
        outer = ell(x0 + v * ox, bot, W, top, K)
        inner = ell(x0 + v * ix, bot + h, W - c, top - h, KI)
        return clip(outer - inner, x0=x0 + v * 0.5)

    def hook_down(x0, x1, y0, cy, t_b, t_l, t_r, term_y, side="left"):
        """Bottom half of a ring (box x0..x1, y0..2cy-y0) whose open end is cut
        horizontally at term_y on `side`; the other side continues upward."""
        y1 = 2 * cy - y0
        r = ring(x0, y0, x1, y1, t_l, t_b, t_r, t_b, K)
        h = clip(r, y1=cy + 0.5)
        cx = (x0 + x1) / 2
        if side == "left":
            h = h - rect(-INF, term_y, cx, INF)
        else:
            h = h - rect(cx, term_y, INF, INF)
        return h

    def hook_up(x0, x1, y1, cy, t_t, t_l, t_r, term_y, side="left"):
        y0 = 2 * cy - y1
        r = ring(x0, y0, x1, y1, t_l, t_t, t_r, t_t, K)
        h = clip(r, y0=cy - 0.5)
        cx = (x0 + x1) / 2
        if side == "left":
            h = h - rect(-INF, -INF, cx, term_y)
        else:
            h = h - rect(cx, -INF, INF, term_y)
        return h

    def above_line(x0, y0, x1, y1, shift=0):
        """Region left/above the line through (x0,y0)-(x1,y1) shifted left by `shift`."""
        sl = (x1 - x0) / (y1 - y0)
        def xat(y):
            return x0 - shift + sl * (y - y0)
        return poly([(xat(-3000), -3000), (xat(3000), 3000), (-INF, 3000), (-INF, -3000)])

    def make_s(W, top, o, v, h, c, top_inset, mid_frac, tu, tl):
        ym = top * mid_frac
        S = v * 0.97
        # upper ring
        ux0, ux1 = top_inset * 0.45, W - top_inset
        uy0, uy1 = ym - S / 2, top + o
        ru = ring(ux0, uy0, ux1, uy1, c * 0.96, S, c * 0.9, h, K, KI)
        ucx, ucy = (ux0 + ux1) / 2, (uy0 + uy1) / 2
        ut = ucy + tu * (uy1 - ucy)
        lcx = W / 2
        xs = (ucx + lcx) / 2
        up = U(clip(ru, y0=ucy) - rect(ucx, ucy - 1, INF, ut),
               clip(ru, x1=xs + 0.5, y1=ucy + 0.5))
        # lower ring
        lx0, lx1 = 0, W
        ly0, ly1 = -o, ym + S / 2
        rl = ring(lx0, ly0, lx1, ly1, c * 0.9, h, c, S, K, KI)
        lcy = (ly0 + ly1) / 2
        lt = lcy - tl * (lcy - ly0)
        lo = U(clip(rl, y1=lcy) - rect(-INF, lt, lcx, lcy + 1),
               clip(rl, x0=xs - 0.5, y0=lcy - 0.5))
        return up | lo

    def cring_open(W, bot, top, l, b, r, t, yb, yt):
        rr = ring(0, bot, W, top, l, b, r, t, K, KI)
        return rr - rect(W / 2, yb, W + 50, yt)

    # =========================================================
    # LOWERCASE
    # =========================================================
    # o
    Wo = wd(488)
    o_shape = ring(0, -O, Wo, XH + O, C, H, C, H, K, KI)
    put("o", 0x6F, o_shape, sR, sR)

    # n h m u
    Wn = wd(448)
    ncy = XH * 0.53
    def n_shape(top_stem=XH, bot_stem=0, W=Wn):
        return U(rect(0, bot_stem, V, top_stem),
                 arch(0, W, ncy, XH + O, H, V),
                 rect(W - V, 0, W, ncy + 1))
    put("n", 0x6E, n_shape(), sS, sS - 4)
    put("h", 0x68, n_shape(top_stem=ASC), sS, sS - 4)

    Wm = wd(742)
    xm = (Wm - V) / 2
    m_shape = U(rect(0, 0, V, XH), arch(0, xm + V, ncy, XH + O, H, V),
                rect(xm, 0, xm + V, ncy + 1), arch(xm, Wm, ncy, XH + O, H, V),
                rect(Wm - V, 0, Wm, ncy + 1))
    put("m", 0x6D, m_shape, sS, sS - 4)

    u_shape = rot180(n_shape(), Wn, XH)
    put("u", 0x75, u_shape, sS - 4, sS)

    # b d p q
    Wb = wd(494)
    def b_shape(stem_bot=0, stem_top=ASC):
        return U(rect(0, stem_bot, V, stem_top),
                 bowl_right(0, Wb, -O, XH + O, V, H, C))
    put("b", 0x62, b_shape(), sS, sR)
    put("d", 0x64, mirror(b_shape(), Wb), sR, sS)
    put("p", 0x70, b_shape(DESC, XH), sS, sR)
    put("q", 0x71, mirror(b_shape(DESC, XH), Wb), sR, sS)

    # c e
    Wc = wd(448)
    c_shape = cring_open(Wc, -O, XH + O, C, H, C * 0.94, H, XH * 0.31, XH * 0.67)
    put("c", 0x63, c_shape, sR, sR - 12)

    We = wd(472)
    ebar = XH * 0.465
    Hb = H * 0.92
    e_ring = ring(0, -O, We, XH + O, C, H, C * 0.97, H, K, KI)
    e_shape = U(e_ring - rect(We / 2, XH * 0.27, We + 50, ebar),
                rect(C * 0.5, ebar, We, ebar + Hb))
    e_shape = e_shape & ell(-1, -O - 1, We + 1, XH + O + 1, K)
    put("e", 0x65, e_shape, sR, sR - 6)

    # a (double storey)
    Wa = wd(452)
    yh = XH - 205
    hook_box_bot = 2 * yh - (XH + O)
    a_ring = ring(14, hook_box_bot, Wa, XH + O, C * 0.9, H, V, H, K, KI)
    a_cx = (14 + Wa) / 2
    a_hook = clip(a_ring, y0=yh) - rect(-INF, yh - 1, a_cx, yh + 46)
    yBT = XH * 0.585
    a_bowl_o = ell(0, -O, Wa - V * 0.3, yBT, K)
    a_bowl_i = ell(C * 0.95, -O + H * 0.95, Wa - V + V * 0.45, yBT - H * 0.9, KI)
    a_bowl = clip(a_bowl_o - a_bowl_i, x1=Wa - V * 0.5)
    a_shape = U(a_hook, a_bowl, rect(Wa - V, 0, Wa, yh + 1))
    put("a", 0x61, a_shape, sR + 2, sS - 2)

    # g (single storey)
    Wg = Wb
    g_bowl = mirror(bowl_right(0, Wb, -O + 6, XH + O, V, H, C), Wb)
    gcy = DESC - O + 172
    g_hook = hook_down(22, Wg, DESC - O, gcy, H, C * 0.9, V, gcy - 56, "left")
    g_shape = U(g_bowl, g_hook, rect(Wg - V, gcy - 1, Wg, XH))
    put("g", 0x67, g_shape, sR, sS)

    # i j l dotless
    def dot_at(x, y, s=d):
        return rect(x, y, x + s, y + s)
    idot_y = XH + 96 + (V - 84) * 0.15
    dotw = max(d, V)
    put("dotlessi", 0x131, rect(0, 0, V, XH), sS, sS)
    put("i", 0x69, U(rect(0, 0, V, XH), dot_at((V - dotw) / 2, idot_y, dotw)), sS, sS)
    jx = 150
    j_hook = hook_down(jx + V - 236, jx + V, DESC - O, DESC - O + 150, H, C * 0.8, V,
                       DESC - O + 100, "left")
    j_stem = rect(jx, DESC - O + 149, jx + V, XH)
    put("dotlessj", 0x237, U(j_hook, j_stem), sD - 10, sS)
    put("j", 0x6A, U(j_hook, j_stem, dot_at(jx + (V - dotw) / 2, idot_y, dotw)), sD - 10, sS)
    put("l", 0x6C, rect(0, 0, V, ASC), sS, sS)

    # k
    Wk = wd(432)
    ya = XH * 0.18
    k_arm = clip(seg(V + 2, ya, Wk - 4, XH, V * 0.9, "r", "r"), x0=0, y0=ya, y1=XH)
    jy = ya + 0.43 * (XH - ya)
    # point on the arm's right edge at height jy
    t = (jy - ya) / (XH - ya)
    jxr = (V + 2) + t * ((Wk - 4) - (V + 2))
    k_leg = clip(seg(Wk, 0, jxr - 12, jy + 40, V * 0.97, "r", "r"), y0=0, y1=jy + 40)
    k_leg = k_leg - above_line(V + 2, ya, Wk - 4, XH, seg_wh(V + 2, ya, Wk - 4, XH, V * 0.9, "r", "r") - 1)
    k_shape = U(rect(0, 0, V, ASC), k_arm, k_leg)
    put("k", 0x6B, k_shape, sS, sD)

    # v w x y z
    Wv = wd(472)
    def vee(W, top, w1, w2, ap):
        xa = (W - ap) / 2
        return U(seg(xa, 0, 0, top, w1, "l", "l"), seg(xa + ap, 0, W, top, w2, "r", "r"))
    put("v", 0x76, vee(Wv, XH, V * 0.97, V * 0.86, V * 1.22), sD, sD)

    Ww = wd(708)
    def wee(W, top, wt, wn, ap, apm, b1f=0.265):
        b1, b2, m = W * b1f, W * (1 - b1f), W / 2
        return U(seg(b1 - ap / 2, 0, 0, top, wt, "l", "l"),
                 seg(b1 + ap / 2, 0, m + apm / 2, top, wn, "r", "r"),
                 seg(b2 - ap / 2, 0, m - apm / 2, top, wt, "l", "l"),
                 seg(b2 + ap / 2, 0, W, top, wn, "r", "r"))
    put("w", 0x77, wee(Ww, XH, V * 0.95, V * 0.8, V * 1.05, V * 1.0), sD, sD)

    Wx = wd(452)
    x_shape = U(seg(Wx, 0, 6, XH, V * 0.95, "r", "l"), seg(0, 0, Wx - 6, XH, V * 0.84, "l", "r"))
    put("x", 0x78, x_shape, sD, sD)

    Wy = Wv
    ap = V * 1.22
    xa = (Wy - ap) / 2
    y_left = clip(seg(xa, 0, 0, XH, V * 0.97, "l", "l"), y0=0)
    whr = seg_wh(xa + ap, 0, Wy, XH, V * 0.86, "r", "r")
    slope = (Wy - (xa + ap)) / XH
    y_right = seg(xa + ap + slope * (DESC - 0), DESC, Wy, XH, V * 0.86, "r", "r")
    y_shape = U(y_left, y_right)
    put("y", 0x79, y_shape, sD, sD)

    Wz = wd(408)
    z_shape = U(rect(16, XH - H, Wz - 6, XH), rect(0, 0, Wz, H),
                clip(seg(0, H - 2, Wz - 6, XH - H + 2, V * 1.0, "l", "r"), y0=H - 2, y1=XH - H + 2))
    put("z", 0x7A, z_shape, sD + 8, sD + 8)

    # r
    Wr_box = wd(372)
    r_arch = arch(0, Wr_box, ncy, XH + O, H * 0.97, V)
    r_end = wd(282)
    r_shape = U(rect(0, 0, V, XH), clip(r_arch, x1=r_end, y0=XH * 0.62))
    put("r", 0x72, r_shape, sS, sD - 18)

    # f
    fx = 0
    fW = wd(262)
    fry = 168
    fcy = ASC + O - fry
    f_ring = ring(fx, fcy - fry, fx + fW, ASC + O, V, H, V * 0.9, H, K, KI)
    f_hook = clip(f_ring, y0=fcy) - rect(fx + fW / 2, fcy - 1, INF, ASC - 96)
    f_bar = rect(fx - 84 - (V - 84) * 0.3, XH - H * 0.96, fx + V + 128, XH)
    f_shape = U(rect(fx, 0, fx + V, fcy + 1), f_hook, f_bar)
    put("f", 0x66, f_shape, sD - 2, sD - 30)

    # t
    tx = 0
    t_top = XH + 118
    tW = wd(246)
    tcy = 150
    t_stem = poly([(tx, tcy - 1), (tx + V, tcy - 1), (tx + V, t_top), (tx, t_top - 46)])
    t_hook = hook_down(tx, tx + tW, -O, tcy - O * 0 + 0, H, V, V * 0.88, 78, "right")
    t_hook = hook_down(tx, tx + tW, -O, tcy, H, V, V * 0.88, 80, "right")
    t_bar = rect(tx - 78 - (V - 84) * 0.3, XH - H * 0.96, tx + V + 122, XH)
    t_shape = U(t_stem, t_hook, t_bar)
    put("t", 0x74, t_shape, sD - 6, sD - 14)

    # s
    Ws = wd(418)
    s_shape = make_s(Ws, XH, O, V, H, C * 0.95, 14, 0.505, 0.22, 0.24)
    put("s", 0x73, s_shape, sR + 2, sR + 2)

    # =========================================================
    # UPPERCASE
    # =========================================================
    WH = wd(560)
    hb = CAP * 0.505 - HC / 2
    put("H", 0x48, U(rect(0, 0, VC, CAP), rect(WH - VC, 0, WH, CAP),
                    rect(VC / 2, hb, WH - VC / 2, hb + HC)), cS, cS)
    put("I", 0x49, rect(0, 0, VC, CAP), cS, cS)

    WE = wd(456)
    em = CAP * 0.505 - HC / 2
    put("E", 0x45, U(rect(0, 0, VC, CAP), rect(0, CAP - HC, WE - 10, CAP),
                    rect(0, em, WE - 34, em + HC * 0.97), rect(0, 0, WE, HC)), cS, cD + 20)
    WF = wd(434)
    put("F", 0x46, U(rect(0, 0, VC, CAP), rect(0, CAP - HC, WF, CAP),
                    rect(0, em, WF - 30, em + HC * 0.97)), cS, cD + 14)
    WL = wd(428)
    put("L", 0x4C, U(rect(0, 0, VC, CAP), rect(0, 0, WL, HC)), cS, cD)
    WT = wd(540)
    put("T", 0x54, U(rect(0, CAP - HC, WT, CAP), rect((WT - VC) / 2, 0, (WT + VC) / 2, CAP)), cD, cD)

    WO = wd(652)
    O_shape = ring(0, -OC, WO, CAP + OC, CC, HC, CC, HC, K, KI)
    put("O", 0x4F, O_shape, cR, cR)
    Q_tail = clip(seg(WO * 0.80, -118, WO * 0.555, 132, VC * 0.92, "c", "c"), y0=-118)
    put("Q", 0x51, O_shape | Q_tail, cR, cR)

    WC = wd(604)
    C_shape = cring_open(WC, -OC, CAP + OC, CC, HC, CC * 0.93, HC, CAP * 0.33, CAP * 0.665)
    put("C", 0x43, C_shape, cR, cR - 10)

    WG = wd(630)
    G_ring = ring(0, -OC, WG, CAP + OC, CC, HC, CC * 0.98, HC, K, KI)
    gy = CAP * 0.452
    G_shape = U(G_ring - rect(WG / 2, gy - HC, WG + 50, CAP * 0.665),
                rect(WG * 0.52, gy - HC, WG, gy),
                rect(WG - CC * 0.98, CAP * 0.18, WG, gy))
    G_shape = G_shape & ell(-1, -OC - 1, WG + 1, CAP + OC + 1, K)
    G_shape = G_shape | rect(WG * 0.52, gy - HC, WG - CC * 0.98 + 2, gy)
    put("G", 0x47, G_shape, cR, cS - 18)

    WD = wd(604)
    rxD = WD * 0.56
    D_shape = U(rect(0, 0, VC, CAP),
                dshape(0, 0, WD, CAP, rxD, K + 0.02) - dshape(VC, HC, WD - CC, CAP - HC, rxD - CC * 0.95, K + 0.04))
    put("D", 0x44, D_shape, cS, cR)

    WB = wd(560)
    ymB = CAP * 0.54
    WBu = WB - 38
    up_h = CAP - (ymB - HC / 2)
    lo_h = ymB + HC / 2
    B_up = dshape(0, ymB - HC / 2, WBu, CAP, up_h * 0.56, K + 0.03) - \
        dshape(VC, ymB + HC / 2, WBu - CC * 0.94, CAP - HC, up_h * 0.56 - CC * 0.9, K + 0.05)
    B_lo = dshape(0, 0, WB, lo_h, lo_h * 0.56, K + 0.03) - \
        dshape(VC, HC, WB - CC, ymB - HC / 2, lo_h * 0.56 - CC * 0.95, K + 0.05)
    put("B", 0x42, U(rect(0, 0, VC, CAP), B_up, B_lo), cS, cR + 6)

    WP = wd(548)
    yP = CAP * 0.385
    ph = CAP - yP
    def P_bowl(W, y0):
        h_ = CAP - y0
        return dshape(0, y0, W, CAP, h_ * 0.58, K + 0.03) - \
            dshape(VC, y0 + HC, W - CC, CAP - HC, h_ * 0.58 - CC * 0.92, K + 0.05)
    put("P", 0x50, U(rect(0, 0, VC, CAP), P_bowl(WP, yP)), cS, cR)

    WR = wd(572)
    yR = CAP * 0.405
    WRb = WR - 34
    R_leg = clip(seg(WR, 0, WRb * 0.5, yR + HC * 0.6, VC * 1.0, "r", "l"), y0=0, y1=yR + HC * 0.6)
    put("R", 0x52, U(rect(0, 0, VC, CAP), P_bowl(WRb, yR), R_leg), cS, cD)

    WS = wd(560)
    S_shape = make_s(WS, CAP, OC, VC, HC, CC * 0.96, 22, 0.52, 0.2, 0.22)
    put("S", 0x53, S_shape, cR + 2, cR + 2)

    WJ = wd(458)
    jcy = 214
    J_hook = hook_down(0, WJ, -OC, jcy, HC, CC * 0.92, VC, jcy - 40, "left")
    put("J", 0x4A, U(J_hook, rect(WJ - VC, jcy - 1, WJ, CAP)), cR - 14, cS)

    WU = wd(574)
    ucy = 262
    U_bot = clip(ring(0, -OC, WU, 2 * ucy + OC, VC, HC, VC, HC, K + 0.02, KI + 0.02), y1=ucy + 0.5)
    put("U", 0x55, U(U_bot, rect(0, ucy, VC, CAP), rect(WU - VC, ucy, WU, CAP)), cS - 4, cS - 4)

    WK = wd(578)
    yaK = CAP * 0.205
    K_arm = clip(seg(VC + 4, yaK, WK - 6, CAP, VC * 0.92, "r", "r"), x0=0, y0=yaK, y1=CAP)
    jyK = yaK + 0.42 * (CAP - yaK)
    tK = (jyK - yaK) / (CAP - yaK)
    jxK = (VC + 4) + tK * ((WK - 6) - (VC + 4))
    K_leg = clip(seg(WK, 0, jxK - 14, jyK + 50, VC * 1.02, "r", "r"), y0=0, y1=jyK + 50)
    K_leg = K_leg - above_line(VC + 4, yaK, WK - 6, CAP, seg_wh(VC + 4, yaK, WK - 6, CAP, VC * 0.92, "r", "r") - 1)
    put("K", 0x4B, U(rect(0, 0, VC, CAP), K_arm, K_leg), cS, cD)

    WM = wd(708)
    mw = VC * 0.84
    apM = VC * 1.05
    M_shape = U(rect(0, 0, VC, CAP), rect(WM - VC, 0, WM, CAP),
                seg(WM / 2 - apM / 2, 0, 0, CAP, mw, "l", "l"),
                seg(WM / 2 + apM / 2, 0, WM, CAP, mw, "r", "r"))
    M_shape = clip(M_shape, y0=0)
    put("M", 0x4D, M_shape, cS, cS)

    WN = wd(586)
    NV = VC * 0.9
    N_shape = U(rect(0, 0, NV, CAP), rect(WN - NV, 0, WN, CAP),
                seg(WN, 0, 0, CAP, VC * 1.0, "r", "l"))
    put("N", 0x4E, N_shape, cS, cS)

    WV = wd(612)
    put("V", 0x56, vee(WV, CAP, VC * 0.98, VC * 0.84, VC * 1.2), cD, cD)

    WA = wd(628)
    apA = VC * 1.08
    xaA = (WA - apA) / 2
    A_out = U(seg(0, 0, xaA, CAP, VC * 0.84, "l", "l"), seg(WA, 0, xaA + apA, CAP, VC * 0.98, "r", "r"))
    A_hull = poly([(0, 0), (xaA, CAP), (xaA + apA, CAP), (WA, 0)])
    ybA = CAP * 0.235
    A_shape = U(A_out, rect(0, ybA, WA, ybA + HC) & A_hull)
    put("A", 0x41, A_shape, cD, cD)

    WW = wd(904)
    put("W", 0x57, wee(WW, CAP, VC * 0.95, VC * 0.8, VC * 1.0, VC * 1.0, 0.26), cD, cD)

    WX = wd(600)
    X_shape = U(seg(WX, 0, 12, CAP, VC * 0.98, "r", "l"), seg(0, 0, WX - 12, CAP, VC * 0.86, "l", "r"))
    put("X", 0x58, X_shape, cD, cD)

    WY = wd(600)
    yjY = CAP * 0.43
    Y_arms = U(seg(WY / 2 - VC / 2, yjY, 0, CAP, VC * 0.98, "l", "l"),
               seg(WY / 2 + VC / 2, yjY, WY, CAP, VC * 0.86, "r", "r"))
    Y_hull = poly([(0, CAP), (WY / 2 - VC / 2, yjY), (WY / 2 - VC / 2, -1), (WY / 2 + VC / 2, -1),
                   (WY / 2 + VC / 2, yjY), (WY, CAP)])
    Y_shape = U(Y_arms, rect(WY / 2 - VC / 2, 0, WY / 2 + VC / 2, yjY + 2)) & Y_hull
    put("Y", 0x59, Y_shape, cD, cD)

    WZ = wd(548)
    Z_shape = U(rect(18, CAP - HC, WZ - 8, CAP), rect(0, 0, WZ, HC),
                clip(seg(0, HC - 2, WZ - 8, CAP - HC + 2, VC * 1.04, "l", "r"), y0=HC - 2, y1=CAP - HC + 2))
    put("Z", 0x5A, Z_shape, cD + 10, cD + 10)

    # =========================================================
    # FIGURES (tabular)
    # =========================================================
    FIG = wd(590)
    figs = {}
    W0 = wd(492)
    figs["zero"] = ring(0, -OC, W0, CAP + OC, CC * 0.95, HC, CC * 0.95, HC, K, KI)

    s1 = 0
    one = U(rect(s1, 0, s1 + VC, CAP),
            clip(seg(s1 - 156, CAP - 204, s1 + VC * 0.6, CAP, HC * 1.05, "l", "r"), y1=CAP, y0=CAP - 204))
    figs["one"] = one

    W2 = wd(468)
    y2 = CAP - 206
    r2 = ring(6, 2 * y2 - (CAP + OC), W2 - 4, CAP + OC, CC * 0.9, HC, CC, HC, K, KI)
    cx2 = (6 + W2 - 4) / 2
    top2 = clip(r2, y0=y2) - rect(-INF, y2 - 1, cx2, y2 + 34)
    xs2 = W2 - 4 - CC / 2
    spine2 = stroke([("m", xs2, y2 + 1), ("c", xs2, y2 - 150, CC * 0.6 + 30, 250, CC * 0.55, HC * 0.4)],
                    CC * 0.98)
    figs["two"] = clip(U(top2, spine2, rect(0, 0, W2, HC)), x0=0, y0=0)

    W3 = wd(468)
    def three(W):
        ym3 = CAP * 0.56
        ux0, ux1 = 20, W - 18
        ru = ring(ux0, ym3 - HC / 2, ux1, CAP + OC, CC * 0.9, HC, CC * 0.94, HC, K, KI)
        ucx, ucy_ = (ux0 + ux1) / 2, (ym3 - HC / 2 + CAP + OC) / 2
        xbar = W * 0.31
        up = U(clip(ru, y0=ucy_) - rect(-INF, ucy_ - 1, ucx, ucy_ + 24),
               clip(ru, x0=xbar, y1=ucy_ + 0.5) - rect(-INF, -INF, ucx, ym3 - HC / 2 - 0) * 0 if False else
               clip(ru, x0=xbar, y1=ucy_ + 0.5))
        rl = ring(0, -OC, W, ym3 + HC / 2, CC * 0.9, HC, CC, HC, K, KI)
        lcx, lcy_ = W / 2, (ym3 + HC / 2 - OC) / 2
        lo = U(clip(rl, y1=lcy_) - rect(-INF, lcy_ - 34, lcx, lcy_ + 1),
               clip(rl, x0=xbar, y0=lcy_ - 0.5))
        return up | lo
    figs["three"] = three(W3)

    W4 = wd(520)
    sx4 = W4 - VC - 62
    yb4 = CAP * 0.235
    diag4 = clip(seg(0, yb4 + HC - 2, sx4 + VC, CAP, VC * 0.86, "l", "r"), y0=yb4, y1=CAP)
    figs["four"] = U(rect(sx4, 0, sx4 + VC, CAP), rect(0, yb4, W4, yb4 + HC), diag4)

    W5 = wd(472)
    yt5 = CAP * 0.62
    r5 = ring(0, -OC, W5, yt5, CC * 0.9, HC, CC, HC * 0.96, K, KI)
    cx5, cy5 = W5 / 2, (yt5 - OC) / 2
    sx5 = 30
    sw5 = VC * 0.96
    bowl5 = U(clip(r5, y1=cy5) - rect(-INF, cy5 - 40, cx5, cy5 + 1),
              clip(r5, x0=sx5 + sw5 - 1, y0=cy5 - 0.5))
    stem5 = rect(sx5, cy5 + 0.22 * (yt5 - cy5), sx5 + sw5, CAP)
    figs["five"] = U(bowl5, stem5, rect(sx5, CAP - HC, W5 - 18, CAP))

    W6 = wd(488)
    def six(W):
        yt6 = CAP * 0.635
        lr = ring(0, -OC, W, yt6, CC * 0.94, HC, CC, HC, K, KI)
        cyl = (yt6 - OC) / 2
        topc = W * 0.54
        yr = (CAP + OC + cyl) / 2 + 40
        outer = blob((topc, CAP + OC), (W - 6, yr), (topc, 2 * cyl - (CAP + OC)), (0, cyl), K)
        inner = blob((topc + 4, CAP + OC - HC), (W - 6 - CC * 0.9, yr), (topc, 2 * cyl - (CAP + OC) + HC),
                     (CC * 0.94, cyl), KI)
        big = clip(outer - inner, y0=cyl)
        big = big - rect(topc, cyl - 1, INF, CAP - 168)
        return lr | big
    figs["six"] = six(W6)
    figs["nine"] = rot180(six(W6), W6, CAP)

    W7 = wd(466)
    figs["seven"] = U(rect(0, CAP - HC, W7, CAP),
                      clip(seg(W7 * 0.2, 0, W7, CAP - HC + 2, VC * 0.98, "l", "r"), y1=CAP - HC + 2))

    W8 = wd(500)
    ym8 = CAP * 0.555
    figs["eight"] = U(ring(0, -OC, W8, ym8 + HC / 2, CC, HC, CC, HC, K, KI),
                      ring(22, ym8 - HC / 2, W8 - 22, CAP + OC, CC * 0.92, HC, CC * 0.92, HC, K, KI))

    fig_codes = dict(zero=0x30, one=0x31, two=0x32, three=0x33, four=0x34, five=0x35, six=0x36,
                     seven=0x37, eight=0x38, nine=0x39)
    for n, s in figs.items():
        x0, _, x1, _ = s.bounds()
        w = x1 - x0
        off = (FIG - w) / 2
        if n == "one":
            off += 28
        put(n, fig_codes[n], s, off, FIG - w - off, adv=FIG)

    # =========================================================
    # PUNCTUATION & SYMBOLS
    # =========================================================
    put("space", 0x20, Sh(), 0, 0, adv=wd(232))
    put("nbspace", 0xA0, Sh(), 0, 0, adv=wd(232))

    period = rect(0, 0, d, d)
    put("period", 0x2E, period, sS - 4, sS - 4)
    comma = poly([(0, d), (d, d), (d, d * 0.1), (d * 0.42, -d * 1.42), (-d * 0.12, -d * 1.42), (d * 0.3, 0), (0, 0)])
    put("comma", 0x2C, comma, sS - 4, sS - 4)
    put("colon", 0x3A, U(period, rect(0, XH - d, d, XH)), sS - 4, sS - 4)
    put("semicolon", 0x3B, U(comma, rect(0, XH - d, d, XH)), sS - 4, sS - 4)
    put("ellipsis", 0x2026, U(period, move(period, d * 2.45), move(period, d * 4.9)), sS - 4, sS - 4)

    ew = V * 1.02
    put("exclam", 0x21, U(poly([(0, CAP), (ew, CAP), (ew * 0.82, 210), (ew * 0.18, 210)]),
                          rect((ew - d) / 2, 0, (ew + d) / 2, d)), sS, sS)

    Wq = wd(410)
    yq = CAP - 180
    rq = ring(0, 2 * yq - (CAP + OC), Wq, CAP + OC, C, H, V * 1.02, H, K, KI)
    q_top = clip(rq, y0=yq) - rect(-INF, yq - 1, Wq / 2, yq + 28)
    cxq = Wq * 0.47
    xs = Wq - V * 1.02 / 2
    q_neck = stroke([("m", xs, yq + 1), ("c", xs, yq - 100, cxq, yq - 70, cxq, yq - 190),
                     ("l", cxq, 205)], V * 0.98)
    put("question", 0x3F, U(q_top, q_neck, rect(cxq - d / 2, 0, cxq + d / 2, d)), sR, sR)

    hy = XH * 0.5 - H / 2 + 22
    put("hyphen", 0x2D, rect(0, hy, wd(236), hy + H * 1.02), sD + 20, sD + 20)
    put("endash", 0x2013, rect(0, hy, 500, hy + H * 1.02), 0, 0, adv=500)
    put("emdash", 0x2014, rect(0, hy, 1000, hy + H * 1.02), 0, 0, adv=1000)
    put("underscore", 0x5F, rect(0, -150, 500, -150 + H), 0, 0, adv=500)

    qh = 214
    qs = poly([(0, CAP), (V * 0.92, CAP), (V * 0.80, CAP - qh), (V * 0.12, CAP - qh)])
    put("quotesingle", 0x27, qs, sS, sS)
    put("quotedbl", 0x22, U(qs, move(qs, V * 0.92 + 70)), sS, sS)
    qr = move(comma, 0, CAP - d)
    put("quoteright", 0x2019, qr, sS, sS)
    ql = rot180(comma, d, d)
    ql = move(ql, 0, CAP - d)
    put("quoteleft", 0x2018, ql, sS, sS)
    gap = d + 46
    put("quotedblright", 0x201D, U(qr, move(qr, gap)), sS, sS)
    put("quotedblleft", 0x201C, U(ql, move(ql, gap)), sS, sS)
    put("quotesinglbase", 0x201A, comma, sS, sS)
    put("quotedblbase", 0x201E, U(comma, move(comma, gap)), sS, sS)

    pr = 300
    pb, pt = DESC + 50, ASC + 30
    ph_ = pt - pb
    xe = 190 + (V - 84) * 0.6
    paren = stroke([("m", xe, pt + 40), ("c", -xe * 0.32, pt - ph_ * 0.22, -xe * 0.32, pb + ph_ * 0.22, xe, pb - 40)],
                   V * 0.9)
    paren = clip(paren, y0=pb, y1=pt)
    put("parenleft", 0x28, paren, sR + 12, sD)
    pw = paren.bounds()[2]
    put("parenright", 0x29, mirror(paren, pw), sD, sR + 12)
    bw = wd(218)
    br = U(rect(0, pb, V * 0.92, pt), rect(0, pb, bw, pb + H), rect(0, pt - H, bw, pt))
    put("bracketleft", 0x5B, br, sS, sD)
    put("bracketright", 0x5D, mirror(br, bw), sD, sS)
    put("bar", 0x7C, rect(0, DESC, V * 0.88, ASC + 20), sS + 10, sS + 10)
    put("slash", 0x2F, seg(0, DESC + 40, wd(318), ASC + 20, V * 0.88, "l", "r"), sD - 6, sD - 6)
    put("backslash", 0x5C, seg(wd(318), DESC + 40, 0, ASC + 20, V * 0.88, "r", "l"), sD - 6, sD - 6)

    MA = CAP * 0.47
    Wp = wd(500)
    sw = V * 0.9
    put("plus", 0x2B, U(rect(0, MA - sw / 2, Wp, MA + sw / 2),
                        rect(Wp / 2 - sw / 2, MA - Wp / 2, Wp / 2 + sw / 2, MA + Wp / 2)), sD + 30, sD + 30)
    put("minus", 0x2212, rect(0, MA - sw / 2, Wp, MA + sw / 2), sD + 30, sD + 30)
    eqg = 66 + sw * 0.3
    put("equal", 0x3D, U(rect(0, MA + eqg / 2, Wp, MA + eqg / 2 + sw),
                         rect(0, MA - eqg / 2 - sw, Wp, MA - eqg / 2)), sD + 30, sD + 30)
    xl = Wp * 0.36
    cross = U(stroke([("m", -xl, -xl), ("l", xl, xl)], sw), stroke([("m", -xl, xl), ("l", xl, -xl)], sw))
    put("multiply", 0xD7, move(cross, 0, MA), sD + 40, sD + 40)
    put("divide", 0xF7, U(rect(0, MA - sw / 2, Wp, MA + sw / 2),
                          rect(Wp / 2 - d / 2, MA + sw / 2 + 50, Wp / 2 + d / 2, MA + sw / 2 + 50 + d),
                          rect(Wp / 2 - d / 2, MA - sw / 2 - 50 - d, Wp / 2 + d / 2, MA - sw / 2 - 50)), sD + 30, sD + 30)
    lt_h = 196
    less = clip(stroke([("m", Wp + 40, MA + lt_h + 40), ("l", 40, MA), ("l", Wp + 40, MA - lt_h - 40)], sw),
                x1=Wp - 40)
    put("less", 0x3C, less, sD + 30, sD + 30)
    lb = less.bounds()
    put("greater", 0x3E, mirror(less, lb[0] + lb[2]), sD + 30, sD + 30)

    # asterisk: six spokes
    ac = CAP - 158
    spoke = rect(-H * 0.46, 0, H * 0.46, 150)
    ast = U(*[rotate(move(spoke, 0, 0), a, 0, 0) for a in (0, 60, 120, 180, 240, 300)])
    put("asterisk", 0x2A, move(ast, 0, ac), sD + 10, sD + 10)

    # numbersign
    Wn_ = wd(560)
    nsw = H * 0.98
    ns = U(rect(0, 418, Wn_, 418 + nsw), rect(0, 210, Wn_, 210 + nsw),
           seg(Wn_ * 0.18, 0, Wn_ * 0.34, CAP, V * 0.9, "c", "c"),
           seg(Wn_ * 0.60, 0, Wn_ * 0.76, CAP, V * 0.9, "c", "c"))
    put("numbersign", 0x23, ns, sD, sD)

    # percent
    rw, rh = wd(236), 300
    pc_r = ring(0, 0, rw, rh, V * 0.9, H * 0.9, V * 0.9, H * 0.9, K, KI)
    Wpc = wd(720)
    pct = U(move(pc_r, 0, CAP - rh + OC), move(pc_r, Wpc - rw, -OC),
            seg(Wpc * 0.22, 0, Wpc * 0.78, CAP, V * 0.88, "c", "c"))
    put("percent", 0x25, pct, sR, sR)

    # degree
    put("degree", 0xB0, move(ring(0, 0, 214, 214, H * 0.95, H * 0.95, H * 0.95, H * 0.95, 0.56, 0.56), 0, CAP - 214 + OC),
        sR + 10, sR + 10)

    # middle dot, bullet
    put("periodcentered", 0xB7, rect(0, XH * 0.5 - d / 2 + 10, d, XH * 0.5 + d / 2 + 10), sS, sS)
    bd = d * 1.75
    put("bullet", 0x2022, move(ell(0, 0, bd, bd, 0.56), 0, XH * 0.5 - bd / 2 + 16), sR + 20, sR + 20)

    # guillemets
    gh = 166
    gw = 190
    chev = stroke([("m", gw, XH * 0.5 + 18 + gh), ("l", 0, XH * 0.5 + 18), ("l", gw, XH * 0.5 + 18 - gh)], V * 0.9)
    chev = clip(chev, x1=gw - 20)
    cb = chev.bounds()
    put("guilsinglleft", 0x2039, chev, sD, sD)
    put("guilsinglright", 0x203A, mirror(chev, cb[0] + cb[2]), sD, sD)
    dbl = U(chev, move(chev, gw * 0.55 + V * 1.25))
    db_ = dbl.bounds()
    put("guillemotleft", 0xAB, dbl, sD, sD)
    put("guillemotright", 0xBB, mirror(dbl, db_[0] + db_[2]), sD, sD)

    # dollar, euro
    WSd = WS
    sb_ = S_shape.bounds()
    dcx = (sb_[0] + sb_[2]) / 2
    dw = VC * 0.84
    dollar = U(S_shape, rect(dcx - dw / 2, -116, dcx + dw / 2, 30), rect(dcx - dw / 2, CAP - 30, dcx + dw / 2, CAP + 116))
    put("dollar", 0x24, dollar, cR, cR)

    Ce = cring_open(WC, -OC, CAP + OC, CC, HC, CC * 0.93, HC, CAP * 0.30, CAP * 0.69)
    ce = move(Ce, 70)
    ebw = HC * 0.9
    euro = U(ce, rect(0, CAP * 0.56, WC * 0.66, CAP * 0.56 + ebw), rect(0, CAP * 0.36, WC * 0.62, CAP * 0.36 + ebw))
    put("Euro", 0x20AC, euro, cD, cR - 14)

    # ampersand (skeleton-stroked, then trimmed)
    Wam = wd(626)
    aw = VC * 0.98
    amp = stroke([
        ("m", Wam - 12 + 0.70 * 70, -70),
        ("l", Wam * 0.3, CAP * 0.56),
        ("c", Wam * 0.18, CAP * 0.66, Wam * 0.15, CAP * 0.73, Wam * 0.15, CAP * 0.8),
        ("c", Wam * 0.15, CAP * 0.93, Wam * 0.27, CAP + OC - aw / 2, Wam * 0.39, CAP + OC - aw / 2),
        ("c", Wam * 0.52, CAP + OC - aw / 2, Wam * 0.62, CAP * 0.92, Wam * 0.62, CAP * 0.8),
        ("c", Wam * 0.62, CAP * 0.66, Wam * 0.48, CAP * 0.6, Wam * 0.34, CAP * 0.51),
        ("c", Wam * 0.16, CAP * 0.40, aw * 0.5, CAP * 0.30, aw * 0.5, CAP * 0.2),
        ("c", aw * 0.5, CAP * 0.06, Wam * 0.2, -OC + aw / 2, Wam * 0.4, -OC + aw / 2),
        ("c", Wam * 0.62, -OC + aw / 2, Wam * 0.78, CAP * 0.14, Wam * 0.86, CAP * 0.40),
    ], aw * 0.9, join="round")
    amp = clip(amp, y0=0, x1=Wam)
    put("ampersand", 0x26, amp, cR, cD)

    # at
    Wat = wd(820)
    at_o = ring(0, -170, Wat, Wat - 170 - 40, V * 0.9, H * 0.9, V * 0.9, H * 0.9, K, KI)
    acy = (-170 + Wat - 210) / 2
    at_o = at_o - poly([(Wat * 0.5, acy), (Wat + 50, acy - 40), (Wat + 50, -220), (Wat * 0.70, -220)])
    ib_w = Wat * 0.40
    ix0 = Wat * 0.25
    at_bowl = mirror(bowl_right(0, ib_w, 80, 80 + 390, V * 0.9, H * 0.9, V * 0.9), ib_w)
    at_bowl = move(at_bowl, ix0)
    sxa = ix0 + ib_w - V * 0.9
    tail_r = ring(sxa, 0, Wat - V * 0.0, acy * 2 + 0, V * 0.9, H * 0.9, V * 0.9, H * 0.9, K, KI)
    tail = clip(tail_r, y1=acy, x0=sxa + V * 0.45)
    at = U(at_o, at_bowl, rect(sxa, acy, sxa + V * 0.9, 80 + 390), tail)
    put("at", 0x40, at, sR, sR)

    # braces (simple)
    put("braceleft", 0x7B, U(
        stroke([("m", 200, pt - H / 2), ("c", 100, pt - H / 2, 100, pt - 100, 100, pt - 180),
                ("l", 100, (pt + pb) / 2 + 120), ("c", 100, (pt + pb) / 2 + 40, 60, (pt + pb) / 2, 0, (pt + pb) / 2)], H * 1.1),
        stroke([("m", 200, pb + H / 2), ("c", 100, pb + H / 2, 100, pb + 100, 100, pb + 180),
                ("l", 100, (pt + pb) / 2 - 120), ("c", 100, (pt + pb) / 2 - 40, 60, (pt + pb) / 2, 0, (pt + pb) / 2)], H * 1.1)),
        sD + 10, sD)

    # plusminus: plus above, bar below, stack centred on the math axis
    pm_g = 60 + sw * 0.2
    pm_h = Wp + pm_g + sw
    pm_b = MA - pm_h / 2
    pm_c = pm_b + sw + pm_g + Wp / 2
    put("plusminus", 0xB1, U(rect(0, pm_c - sw / 2, Wp, pm_c + sw / 2),
                             rect(Wp / 2 - sw / 2, pm_c - Wp / 2, Wp / 2 + sw / 2, pm_c + Wp / 2),
                             rect(0, pm_b, Wp, pm_b + sw)), sD + 30, sD + 30)

    # arrowright: shaft on the math axis, 90-degree head with a square-cut tip
    War = wd(700)
    ah = wd(232)
    head = stroke([("m", War - ah, MA + ah), ("l", War, MA), ("l", War - ah, MA - ah)], sw)
    head = clip(head, x1=War)
    put("arrowright", 0x2192, U(rect(0, MA - sw / 2, War - sw * 0.5, MA + sw / 2), head), sD + 20, sD + 20)

    # mu / micro: u with the left stem carried down to the descender
    put("mu", 0xB5, U(u_shape, rect(0, DESC, V, XH - ncy + 1)), sS, sS)

    # small-cap marks: scale cap glyphs, then embolden back to a text-like stem
    def mark(name, sc, stem):
        sh = xf(g[name]["s"], sc, 0, 0, sc, 0, 0)
        return embolden(sh, max(0, stem - VC * sc))

    # registered: full cap-height circle with a reduced R inside
    rD = CAP + 2 * OC
    rt = V * 0.8
    r_ring = ring(0, -OC, rD, CAP + OC, rt, rt, rt, rt, 0.56, 0.56)
    rsc = 0.50
    rR = mark("R", rsc, V * (0.80 - (V - 84) * 0.0025))
    rb = rR.bounds()
    rR = move(rR, rD / 2 - (rb[0] + rb[2]) / 2 + 6, CAP / 2 - (rb[1] + rb[3]) / 2)
    put("registered", 0xAE, U(r_ring, rR), cR, cR)

    # trademark: superior T and M sitting on the cap height
    tsc = 0.42
    tst = V * (0.80 - (V - 84) * 0.0030)
    tT = mark("T", tsc, tst)
    tM = mark("M", tsc * 1.04, tst)
    tb, mb = tT.bounds(), tM.bounds()
    ty = CAP - tb[3]
    tT = move(tT, -tb[0], ty)
    tM = move(tM, (tb[2] - tb[0]) + 36 + V * 0.3 - mb[0], CAP - mb[3])
    put("trademark", 0x2122, U(tT, tM), sD + 10, sD + 10)

    # =========================================================
    # ACCENTS and composites
    # =========================================================
    aH = 150
    acute = seg(-30, 0, 70, aH, H * 1.12, "c", "c")
    grave = mirror(acute, 0)
    cw = 236 + (V - 84) * 0.8
    cap_ = H * 0.95
    circ = U(seg(-cw / 2, 0, -cap_ * 0.62, aH - 10, H * 0.98, "l", "l"),
             seg(cw / 2, 0, cap_ * 0.62, aH - 10, H * 0.98, "r", "r"))
    circ = clip(circ, y1=aH - 10)
    caron = flipv(circ, aH - 10)
    dd = max(d * 0.95, V * 0.95)
    dg = dd / 2 + 34
    diaer = U(rect(-dg - dd / 2 - 0, 6, -dg + dd / 2 - 0, 6 + dd), rect(dg - dd / 2, 6, dg + dd / 2, 6 + dd))
    diaer = move(diaer, 0, 0)
    tl_w = 220
    tilde = stroke([("m", -tl_w / 2, 30), ("c", -tl_w / 2 + 20, 100, -tl_w / 4, 108, 0, 70),
                    ("c", tl_w / 4, 32, tl_w / 2 - 20, 40, tl_w / 2, 110)], H * 0.95)
    tilde = move(tilde, 0, 0)
    rr = 170
    ringa = move(ring(-rr / 2, 0, rr / 2, rr, H * 0.9, H * 0.9, H * 0.9, H * 0.9, 0.56, 0.56), 0, 0)
    macron = rect(-120, 30, 120, 30 + H)
    ced = U(rect(-V * 0.42, -90, V * 0.42, 6),
            clip(ring(-V * 0.42 - 20, -235, 110, -70, H, H * 0.9, H * 1.05, H * 0.9, 0.56, 0.58), x0=-40, y1=-120) |
            clip(ring(-V * 0.42 - 20, -235, 110, -70, H, H * 0.9, H * 1.05, H * 0.9, 0.56, 0.58), x0=10))
    ced = clip(ced, y0=-235, y1=6)

    accents = dict(acute=acute, grave=grave, circumflex=circ, caron=caron, dieresis=diaer,
                   tilde=tilde, ring=ringa, macron=macron)
    acc_codes = dict(acute=0xB4, grave=0x60, circumflex=0x5E, caron=0x2C7, dieresis=0xA8, tilde=0x7E,
                     ring=0x2DA, macron=0xAF)
    for n_, s_ in accents.items():
        bx = s_.bounds()
        put(n_, acc_codes[n_], move(s_, -bx[0], XH + 96 - bx[1]), sD + 20, sD + 20)
    put("cedilla", 0xB8, ced, sD + 20, sD + 20)

    lc_y = XH + 100
    uc_y = CAP + 64

    def center_of(name):
        x0, y0, x1, y1 = g[name]["s"].bounds()
        return (x0 + x1) / 2

    def accent_shape(acc, base, y, dx=0):
        a = accents[acc]
        ab = a.bounds()
        cx = center_of(base) + dx
        sh = a
        if base[0].isupper():
            # flatter accents for capitals
            from geom import xf
            sh = xf(a, 1, 0, 0, 0.86, 0, 0)
            ab = sh.bounds()
        return move(sh, cx - (ab[0] + ab[2]) / 2, y - ab[1])

    def compose(newname, u, base, acc, dx=0):
        src = g[base]
        if acc == "cedilla":
            x0, y0, x1, y1 = src["s"].bounds()
            cx = (x0 + x1) / 2 + dx
            sh = src["s"] | move(ced, cx, 0)
        else:
            y = uc_y if base[0].isupper() else lc_y
            sh = src["s"] | accent_shape(acc, base, y, dx)
        g[newname] = dict(u=[u], s=sh, l=src["l"], r=src["r"], adv=src["adv"])

    comp = [
        ("Agrave", 0xC0, "A", "grave"), ("Aacute", 0xC1, "A", "acute"), ("Acircumflex", 0xC2, "A", "circumflex"),
        ("Atilde", 0xC3, "A", "tilde"), ("Adieresis", 0xC4, "A", "dieresis"), ("Aring", 0xC5, "A", "ring"),
        ("Ccedilla", 0xC7, "C", "cedilla"),
        ("Egrave", 0xC8, "E", "grave"), ("Eacute", 0xC9, "E", "acute"), ("Ecircumflex", 0xCA, "E", "circumflex"),
        ("Edieresis", 0xCB, "E", "dieresis"),
        ("Igrave", 0xCC, "I", "grave"), ("Iacute", 0xCD, "I", "acute"), ("Icircumflex", 0xCE, "I", "circumflex"),
        ("Idieresis", 0xCF, "I", "dieresis"),
        ("Ntilde", 0xD1, "N", "tilde"),
        ("Ograve", 0xD2, "O", "grave"), ("Oacute", 0xD3, "O", "acute"), ("Ocircumflex", 0xD4, "O", "circumflex"),
        ("Otilde", 0xD5, "O", "tilde"), ("Odieresis", 0xD6, "O", "dieresis"),
        ("Ugrave", 0xD9, "U", "grave"), ("Uacute", 0xDA, "U", "acute"), ("Ucircumflex", 0xDB, "U", "circumflex"),
        ("Udieresis", 0xDC, "U", "dieresis"), ("Yacute", 0xDD, "Y", "acute"),
        ("Scaron", 0x160, "S", "caron"), ("Zcaron", 0x17D, "Z", "caron"), ("Ydieresis", 0x178, "Y", "dieresis"),
        ("agrave", 0xE0, "a", "grave"), ("aacute", 0xE1, "a", "acute"), ("acircumflex", 0xE2, "a", "circumflex"),
        ("atilde", 0xE3, "a", "tilde"), ("adieresis", 0xE4, "a", "dieresis"), ("aring", 0xE5, "a", "ring"),
        ("ccedilla", 0xE7, "c", "cedilla"),
        ("egrave", 0xE8, "e", "grave"), ("eacute", 0xE9, "e", "acute"), ("ecircumflex", 0xEA, "e", "circumflex"),
        ("edieresis", 0xEB, "e", "dieresis"),
        ("igrave", 0xEC, "dotlessi", "grave"), ("iacute", 0xED, "dotlessi", "acute"),
        ("icircumflex", 0xEE, "dotlessi", "circumflex"), ("idieresis", 0xEF, "dotlessi", "dieresis"),
        ("ntilde", 0xF1, "n", "tilde"),
        ("ograve", 0xF2, "o", "grave"), ("oacute", 0xF3, "o", "acute"), ("ocircumflex", 0xF4, "o", "circumflex"),
        ("otilde", 0xF5, "o", "tilde"), ("odieresis", 0xF6, "o", "dieresis"),
        ("ugrave", 0xF9, "u", "grave"), ("uacute", 0xFA, "u", "acute"), ("ucircumflex", 0xFB, "u", "circumflex"),
        ("udieresis", 0xFC, "u", "dieresis"), ("yacute", 0xFD, "y", "acute"), ("ydieresis", 0xFF, "y", "dieresis"),
        ("scaron", 0x161, "s", "caron"), ("zcaron", 0x17E, "z", "caron"),
    ]
    for nn, u, base, acc in comp:
        dx = 0
        if base == "a":
            dx = 8
        if base == "u":
            dx = -4
        if base == "y":
            dx = 6
        compose(nn, u, base, acc, dx)

    # Oslash / oslash
    def slashed(base, ext):
        x0, y0, x1, y1 = g[base]["s"].bounds()
        sl = seg(x0 - ext * 0.2, y0 - ext, x1 + ext * 0.2, y1 + ext, (V if base.islower() else VC) * 0.8, "l", "r")
        return g[base]["s"] | sl
    g["Oslash"] = dict(u=[0xD8], s=slashed("O", 30), l=cR, r=cR, adv=None)
    g["oslash"] = dict(u=[0xF8], s=slashed("o", 24), l=sR, r=sR, adv=None)

    # germandbls
    Wss = wd(520)
    ss_top = ASC + O
    ymss = XH * 0.64
    x1a = Wss * 0.84
    cyA = (ymss - H / 2 + ss_top) / 2
    R1 = ell(0, ymss - H / 2, x1a, ss_top, K) - ell(V, ymss + H / 2, x1a - V * 0.96, ss_top - H, KI)
    cx1 = x1a / 2
    x2a = Wss * 0.10
    R2 = ring(x2a, -O, Wss, ymss + H / 2, C, H, C, H, K, KI)
    cx2 = (x2a + Wss) / 2
    cy2 = (ymss + H / 2 - O) / 2
    xw = V + 44
    germ = U(rect(0, 0, V, cyA + 1),
             clip(R1, y0=cyA),
             clip(R1, x0=cx1, y1=cyA + 0.5),
             rect(xw, ymss - H / 2, max(cx1, cx2) + 1, ymss + H / 2),
             clip(R2, x0=cx2 - 0.5),
             clip(R2, x0=V + 40, y1=cy2 + 0.5) - rect(-INF, H + 1, cx2 - 1, cy2 + 1))
    put("germandbls", 0xDF, germ, sS, sR)

    return g
