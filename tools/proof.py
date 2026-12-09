#!/usr/bin/env python3
"""Render proof sheets (PNG) from the built TTFs with FreeType."""
import os
import sys
import freetype
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def render_line(face, text, size, kern=True):
    face.set_char_size(size * 64)
    pen_x = 0
    prev = None
    glyphs = []
    for ch in text:
        idx = face.get_char_index(ch)
        if prev is not None and kern:
            k = face.get_kerning(prev, idx)
            pen_x += k.x >> 6
        face.load_glyph(idx, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        bm = face.glyph.bitmap
        img = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer)) if bm.width else None
        glyphs.append((pen_x + face.glyph.bitmap_left, face.glyph.bitmap_top, img))
        pen_x += face.glyph.advance.x >> 6
        prev = idx
    return glyphs, pen_x


def sheet(ttf_paths, lines, out, width=2200, margin=40):
    rows = []
    for path, size, text in lines:
        face = freetype.Face(path)
        rows.append((face, size, text))
    total_h = sum(int(s * 1.35) for _, s, _ in rows) + margin * 2
    im = Image.new("L", (width, total_h), 255)
    y = margin
    for face, size, text in rows:
        glyphs, _ = render_line(face, text, size)
        base = y + int(size * 0.95)
        for gx, top, img in glyphs:
            if img is None:
                continue
            im.paste(0, (margin + gx, base - top), Image.eval(img, lambda v: v))
        y += int(size * 1.35)
    im.save(out)
    return out


if __name__ == "__main__":
    style = sys.argv[1] if len(sys.argv) > 1 else "Regular"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "proofs", f"proof-{style}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = os.path.join(ROOT, "fonts", "ttf", f"Kovra-{style}.ttf")
    lines = [
        (p, 120, "ABCDEFGHIJKLM"),
        (p, 120, "NOPQRSTUVWXYZ"),
        (p, 120, "abcdefghijklm"),
        (p, 120, "nopqrstuvwxyz"),
        (p, 120, "0123456789&@$€"),
        (p, 120, ".,:;!?-–—'\"()[]/\\*#%+=<>«»"),
        (p, 120, "®™±µ→×÷°"),
        (p, 64, "àáâãäåçèéêëìíîïñòóôõöùúûüýÿšž ß øØ"),
        (p, 64, "ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŠŽ"),
        (p, 56, "Hamburgefonstiv. The quick brown fox jumps over the lazy dog."),
        (p, 36, "Kovra is a neo-grotesk typeface: rational, compact and calm, with horizontal terminals."),
        (p, 24, "AVATAR Typography LTV, Wolf, Yacht, Tokyo — “quoted” ‘text’ (2026) 98% #1 kerning test."),
    ]
    print(sheet([p], lines, out))
