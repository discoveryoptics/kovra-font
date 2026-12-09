# Kovra

A neo-grotesk sans serif in the Akzidenz tradition: tall x-height (520/700), low contrast,
level-cut terminals, double-storey a, single-storey g. Four weights: Light 300, Regular 400,
Medium 500, Bold 700. 190 glyphs per weight (Basic Latin, Latin-1 letters, Š Ž, common symbols incl. ® ™ ± µ →),
with kerning.

All outlines are generated from code (`tools/`), driven by one stem-width parameter per weight.

```
fonts/otf/    CFF OpenType  (desktop)
fonts/ttf/    TrueType      (desktop / apps)
fonts/woff2/  web fonts
specimen/     type specimen page (index.html, fonts embedded)
proofs/       PNG proof sheets
```

## Rebuild

```
python3 -m venv .venv && .venv/bin/pip install fonttools skia-pathops brotli pillow freetype-py
.venv/bin/python tools/build.py          # all weights (or: build.py Regular Bold)
.venv/bin/python tools/proof.py Regular  # proofs/proof-Regular.png
.venv/bin/python tools/specimen.py       # specimen/index.html
```

To add a weight, add a row to `WEIGHTS` in `tools/build.py`. Every metric and stroke derives
from the stem width `V`. Glyph shapes live in `tools/glyphs.py`.

## License

MIT, see [LICENSE](LICENSE).
