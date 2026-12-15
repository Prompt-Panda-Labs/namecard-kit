#!/usr/bin/env python3
"""Bundle the finished card kits into tidy download zips (and optionally copy them somewhere).

Usage: python3 scripts/package.py output [--copy-to ~/Downloads/namecards]
Makes:  output/downloads/<slug>-namecards.zip   print PDFs, PNGs, previews, wallpapers, digital card + .vcf
        output/downloads/team-website.zip      the website folder (card/<slug>/ + _headers + .htaccess)
        output/downloads/team-all.zip          everything above in one file
"""
import argparse, json, shutil, zipfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default="output")
ap.add_argument("--copy-to", help="also copy the zips into this folder (e.g. ~/Downloads/namecards)")
a = ap.parse_args()
out = Path(a.out)
dl = out / "downloads"
dl.mkdir(parents=True, exist_ok=True)
people = json.loads((out / "manifest.json").read_text())["people"]


def add_tree(z, folder, arc_root, skip=(), drop_suffixes=()):
    for f in sorted(Path(folder).rglob("*")):
        if f.is_file() and not any(part in skip for part in f.relative_to(folder).parts) \
                and not f.name.endswith(drop_suffixes):
            z.write(f, f"{arc_root}/{f.relative_to(folder)}")


made = []
for slug in people:
    zp = dl / f"{slug}-namecards.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        # print/ holds HTML sources, and the bleed / mask PNGs duplicate the PDFs: leave them out to keep the zip small
        add_tree(z, out / slug, slug, skip=("print",), drop_suffixes=("-bleed.png", "-spot-gloss-mask.png", "-emboss-mask.png"))
    made.append(zp)
site = out / "site"
if site.exists():
    zp = dl / "team-website.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        add_tree(z, site, "site")
    made.append(zp)
zp = dl / "team-all.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for m in made:
        z.write(m, m.name)
made.append(zp)
for m in made:
    print(f"{m}  ({m.stat().st_size / 1e6:.1f} MB)")
if a.copy_to:
    dest = Path(a.copy_to).expanduser()
    dest.mkdir(parents=True, exist_ok=True)
    for m in made:
        shutil.copy2(m, dest / m.name)
    print("copied to", dest)
