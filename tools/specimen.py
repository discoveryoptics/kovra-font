#!/usr/bin/env python3
"""Generate specimen/index.html with the WOFF2 fonts embedded."""
import base64
import json
import os
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = [("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)]

faces = []
for style, w in WEIGHTS:
    data = open(os.path.join(ROOT, "fonts", "woff2", f"Kovra-{style}.woff2"), "rb").read()
    b64 = base64.b64encode(data).decode()
    faces.append("@font-face{font-family:Kovra;font-weight:%d;font-style:normal;font-display:block;"
                 "src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, b64))

f = TTFont(os.path.join(ROOT, "fonts", "ttf", "Kovra-Regular.ttf"))
cmap = f.getBestCmap()
skip = {0x20, 0xA0}
chars = [chr(c) for c in sorted(cmap) if c not in skip]
glyph_count = len(f.getGlyphOrder())

tpl = open(os.path.join(ROOT, "specimen", "template.html"), encoding="utf-8").read()
html = (tpl.replace("__FONTFACES__", "\n".join(faces))
           .replace("__CHARS__", json.dumps(chars, ensure_ascii=False))
           .replace("__GLYPHCOUNT__", str(glyph_count)))
out = os.path.join(ROOT, "specimen", "index.html")
open(out, "w", encoding="utf-8").write(html)
print(out, len(html), "bytes")
