#!/usr/bin/env python3
"""Optional: turn an ordinary photo into a transparent cut-out so it "pops out" of the card window.
Usage: python3 scripts/cutout.py photo.jpg photo-cutout.png        Needs: pip install "rembg[cpu]"
(The first run downloads a small background-removal model.) Any PNG with a transparent background works too,
e.g. from your phone's "lift subject" feature or remove.bg."""
import sys
from pathlib import Path
from PIL import Image

try:
    from rembg import remove
except ImportError:
    sys.exit('rembg is not installed: pip install "rembg[cpu]"  (or use a PNG that already has a transparent background)')

src, dst = Path(sys.argv[1]), Path(sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).with_suffix(".cutout.png"))
im = remove(Image.open(src).convert("RGB"))
bbox = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
(im.crop(bbox) if bbox else im).save(dst)
print("cut-out ->", dst)
