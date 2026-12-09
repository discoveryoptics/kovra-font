#!/usr/bin/env python3
"""Build the Kovra family: OTF (CFF), TTF and WOFF2 for each weight."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from glyphs import make_glyphs, Params

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "fonts")
FAMILY = "Kovra"
VERSION = "1.000"

METRICS = dict(XH=520, CAP=700, ASC=740, DESC=-205, O=10, OC=12, K=0.585, KI=0.605)


def weight_params(V):
    """Derive all stroke and spacing parameters from the lowercase stem V."""
    f = (V - 84) / 84.0
    return Params(
        V=V,
        H=round(V * 0.86),
        C=round(V * 1.07),
        VC=round(V * 1.09),
        HC=round(V * 0.96),
        CC=round(V * 1.16),
        DOT=round(V * 1.12 + 6),
        WS=1.0,
        WG=0.95,
        sbS=round(64 - f * 10), sbR=round(40 - f * 6), sbD=round(14 - f * 2),
        cbS=round(84 - f * 12), cbR=round(46 - f * 6), cbD=round(12 - f * 2),
        **METRICS,
    )


WEIGHTS = [
    # style, stem, usWeightClass
    ("Light", 60, 300),
    ("Regular", 84, 400),
    ("Medium", 102, 500),
    ("Bold", 128, 700),
]

KERN = """
@UC_A = [A Agrave Aacute Acircumflex Atilde Adieresis Aring];
@UC_O = [O C G Q D Oslash Ograve Oacute Ocircumflex Otilde Odieresis Ccedilla];
@UC_T = [T];
@UC_V = [V W];
@UC_Y = [Y Yacute Ydieresis];
@UC_L = [L];
@UC_P = [P];
@UC_F = [F];
@UC_R = [R K X];
@lc_o = [o e c d q g a oslash ograve oacute ocircumflex otilde odieresis egrave eacute ecircumflex edieresis ccedilla agrave aacute acircumflex atilde adieresis aring];
@lc_u = [u r n m p s z ugrave uacute ucircumflex udieresis ntilde scaron zcaron];
@lc_v = [v w y yacute ydieresis];
@punct = [period comma ellipsis quotesinglbase quotedblbase];
@quote = [quoteright quotedblright quotesingle quotedbl quoteleft quotedblleft];

feature kern {
  pos @UC_A @UC_T -72;
  pos @UC_A @UC_V -64;
  pos @UC_A @UC_Y -78;
  pos @UC_A @UC_O -18;
  pos @UC_A @lc_v -36;
  pos @UC_A @quote -80;
  pos @UC_T @UC_A -72;
  pos @UC_V @UC_A -64;
  pos @UC_Y @UC_A -78;
  pos @UC_O @UC_A -18;
  pos @UC_O @UC_T -22;
  pos @UC_O @UC_V -24;
  pos @UC_O @UC_Y -32;
  pos @UC_O [X] -24;
  pos @UC_T @UC_O -22;
  pos @UC_V @UC_O -24;
  pos @UC_Y @UC_O -32;
  pos [X] @UC_O -24;
  pos @UC_T @lc_o -96;
  pos @UC_T @lc_u -84;
  pos @UC_T @lc_v -70;
  pos @UC_T @punct -90;
  pos @UC_T hyphen -70;
  pos @UC_V @lc_o -62;
  pos @UC_V @lc_u -44;
  pos @UC_V @punct -86;
  pos @UC_Y @lc_o -92;
  pos @UC_Y @lc_u -66;
  pos @UC_Y @punct -96;
  pos @UC_Y hyphen -66;
  pos @UC_L @UC_T -96;
  pos @UC_L @UC_V -84;
  pos @UC_L @UC_Y -100;
  pos @UC_L @quote -110;
  pos @UC_L @lc_v -40;
  pos @UC_L @UC_O -24;
  pos @UC_P @UC_A -54;
  pos @UC_P @punct -120;
  pos @UC_P @lc_o -26;
  pos @UC_F @UC_A -46;
  pos @UC_F @punct -100;
  pos @UC_F @lc_o -30;
  pos @UC_R @UC_O -14;
  pos [K X] @lc_o -28;
  pos [J] @UC_A -18;
  pos [r] @punct -70;
  pos [r] @lc_o -14;
  pos @lc_v @punct -64;
  pos @lc_v @lc_o -14;
  pos @lc_o @lc_v -14;
  pos [f] @lc_o -14;
  pos [f] @quote 40;
  pos [k] @lc_o -18;
  pos [x] @lc_o -14;
  pos @lc_o [x] -14;
  pos @punct @quote -90;
  pos @punct @UC_T -90;
  pos @punct @UC_V -86;
  pos @punct @UC_Y -96;
  pos @punct @lc_v -56;
  pos @quote @UC_A -80;
  pos @quote @lc_o -40;
  pos [one] [one] -30;
  pos [seven] [comma period] -60;
} kern;
"""


def shape_records(path):
    """Round the outline to integers and remove any overlap it creates."""
    rec = RecordingPen()
    path.draw(RoundingPen(rec))
    p = pathops.Path()
    rec.replay(p.getPen())
    try:
        p = pathops.simplify(p, clockwise=False)
    except TypeError:
        p = pathops.simplify(p)
    rec2 = RecordingPen()
    p.draw(rec2)
    return rec2


def build_weight(style, V, wclass):
    P = weight_params(V)
    g = make_glyphs(P)

    order = [".notdef"] + list(g.keys())
    cmap = {}
    metrics = {}
    records = {}

    # .notdef
    nd = pathops.Path()
    from geom import rect
    nd_shape = rect(60, 0, 440, P.CAP) - rect(60 + P.H * 0.6, P.H * 0.6, 440 - P.H * 0.6, P.CAP - P.H * 0.6)
    records[".notdef"] = shape_records(nd_shape.p)
    metrics[".notdef"] = (500, 60)

    for name, gd in g.items():
        for u in gd["u"]:
            cmap[u] = name
        s = gd["s"]
        if s.empty():
            records[name] = RecordingPen()
            metrics[name] = (int(round(gd["adv"])), 0)
            continue
        x0, y0, x1, y1 = s.bounds()
        lsb = gd["l"]
        from geom import move
        moved = move(s, lsb - x0, 0)
        rec = shape_records(moved.p)
        bp = BoundsPen(None)
        rec.replay(bp)
        bx0, by0, bx1, by1 = bp.bounds
        if gd["adv"] is not None:
            adv = gd["adv"]
        else:
            adv = bx1 + gd["r"]
        records[name] = rec
        metrics[name] = (int(round(adv)), int(round(bx0)))

    # vertical metrics
    ymax = 0
    ymin = 0
    for rec in records.values():
        bp = BoundsPen(None)
        rec.replay(bp)
        if bp.bounds:
            ymax = max(ymax, bp.bounds[3])
            ymin = min(ymin, bp.bounds[1])

    is_rib = style in ("Regular", "Bold")
    fam = FAMILY if is_rib else f"{FAMILY} {style}"
    sub = style if is_rib else "Regular"
    ps = f"{FAMILY}-{style}"
    names = dict(
        familyName=fam,
        styleName=sub,
        uniqueFontIdentifier=f"{VERSION};NONE;{ps}",
        fullName=f"{FAMILY} {style}",
        psName=ps,
        version=f"Version {VERSION}",
        copyright="Copyright (c) 2026 深圳发现者光电科技有限公司",
        licenseDescription="Licensed under the MIT License.",
        licenseInfoURL="https://github.com/discoveryoptics/kovra-font/blob/main/LICENSE",
        vendorURL="https://github.com/discoveryoptics/kovra-font",
        description="Kovra is a neo-grotesk sans serif in the Akzidenz tradition: tall x-height, low contrast, horizontal terminals.",
        typographicFamily=FAMILY,
        typographicSubfamily=style,
    )
    fs_sel = 0x80  # USE_TYPO_METRICS
    if style == "Regular":
        fs_sel |= 0x40
    elif style == "Bold":
        fs_sel |= 0x20
    else:
        fs_sel |= 0x00

    def setup_common(fb):
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=int(P.ASC + 210), descent=int(P.DESC - 45), lineGap=0)
        fb.setupNameTable(names)
        fb.setupOS2(
            sTypoAscender=int(P.ASC + 210), sTypoDescender=int(P.DESC - 45), sTypoLineGap=0,
            usWinAscent=int(max(ymax, P.ASC + 210)), usWinDescent=int(max(-ymin, -(P.DESC - 45))),
            sxHeight=P.XH, sCapHeight=P.CAP, usWeightClass=wclass, usWidthClass=5,
            fsSelection=fs_sel, achVendID="NONE", version=4,
            ulUnicodeRange1=0b11,  # Basic Latin + Latin-1 Supplement
            ulCodePageRange1=1,
        )
        fb.setupPost(isFixedPitch=0, underlinePosition=-120, underlineThickness=int(P.H * 0.8))
        fb.updateHead(macStyle=(1 if style == "Bold" else 0), fontRevision=float(VERSION))

    os.makedirs(OUT, exist_ok=True)

    # --- OTF (CFF) ---
    fb = FontBuilder(1000, isTTF=False)
    fbm = fb
    charstrings = {}
    for name in order:
        pen = T2CharStringPen(metrics[name][0], None)
        records[name].replay(pen)
        charstrings[name] = pen.getCharString()
    setup_common(fb)
    fb.setupCFF(ps, {"FullName": f"{FAMILY} {style}", "FamilyName": FAMILY, "Weight": style}, charstrings, {})
    fb.setupHorizontalMetrics(metrics)
    addOpenTypeFeaturesFromString(fb.font, KERN)
    otf_path = os.path.join(OUT, "otf", f"{ps}.otf")
    os.makedirs(os.path.dirname(otf_path), exist_ok=True)
    fb.save(otf_path)

    # --- TTF (quadratic) ---
    fb = FontBuilder(1000, isTTF=True)
    glyphs = {}
    for name in order:
        tp = TTGlyphPen(None)
        records[name].replay(Cu2QuPen(ReverseContourPen(tp), max_err=0.6, reverse_direction=False))
        glyphs[name] = tp.glyph()
    setup_common(fb)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupMaxp() if hasattr(fb, "setupMaxp") else None
    addOpenTypeFeaturesFromString(fb.font, KERN)
    ttf_path = os.path.join(OUT, "ttf", f"{ps}.ttf")
    os.makedirs(os.path.dirname(ttf_path), exist_ok=True)
    fb.save(ttf_path)

    # --- WOFF2 ---
    f = TTFont(ttf_path)
    f.flavor = "woff2"
    w2 = os.path.join(OUT, "woff2", f"{ps}.woff2")
    os.makedirs(os.path.dirname(w2), exist_ok=True)
    f.save(w2)
    return otf_path, ttf_path, w2, len(order)


if __name__ == "__main__":
    only = sys.argv[1:]
    for style, V, wc in WEIGHTS:
        if only and style not in only:
            continue
        paths = build_weight(style, V, wc)
        print(style, "->", paths[0], f"({paths[3]} glyphs)")
