#!/usr/bin/env python3
"""Make every print PDF exactly trim + bleed, with the artwork covering the whole page.
Chrome clips PDF content to whole CSS px and pads the page by a fraction of a point, which leaves a
thin white sliver on the right and bottom edges. This maps the drawn area onto the exact page size.
Usage: python3 scripts/fix_pdfs.py output/<person>      Needs: pip install pypdf"""
import json, sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject

out = Path(sys.argv[1] if len(sys.argv) > 1 else "output")
m = json.loads((out / "manifest.json").read_text())
tw, th = m["trim_mm"][0] + 2 * m["bleed_mm"], m["trim_mm"][1] + 2 * m["bleed_mm"]
W, H = tw * 72 / 25.4, th * 72 / 25.4
pw, ph = int(tw * 96 / 25.4), int(th * 96 / 25.4)
dw, dh = pw * 0.75, ph * 0.75  # area Chrome draws, in pt (whole CSS px)
for f in sorted((out / "pdf").glob("*.pdf")):
    r = PdfReader(f); w = PdfWriter()
    for p in r.pages:
        top = float(p.mediabox.top)
        p.add_transformation(Transformation().translate(0, -(top - dh)).scale(W / dw, H / dh))
        box = RectangleObject([0, 0, W, H])
        p.mediabox = box; p.cropbox = box; p.trimbox = box; p.bleedbox = box
        w.add_page(p)
    with open(f, "wb") as fh:
        w.write(fh)
print("fixed pdf page boxes ->", out / "pdf")
