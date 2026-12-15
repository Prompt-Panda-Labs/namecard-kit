"""Build + render one fictional sample card per business template and make the gallery images.
Usage: python3 tools/make_template_gallery.py /tmp/tg   (needs node + playwright like render.mjs)"""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "namecard-kit"
work = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/tg")
cfgdir, outdir = work / "configs", work / "out"
cfgdir.mkdir(parents=True, exist_ok=True)

tpls = [json.loads(f.read_text()) for f in sorted((KIT / "templates").glob("*.json"))]
order = json.loads((KIT / "templates" / "order.json").read_text()) if (KIT / "templates" / "order.json").exists() else None
slug = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
for i, t in enumerate(tpls):
    d = t["demo"]
    words = [slug(x) for x in d["business"].split() if slug(x) not in ("", "the", "and")]
    dom = (words[0] if len(words[0]) >= 6 or len(words) == 1 else words[0] + words[1])[:12] + ".example"
    first = d["person"].split()[1].lower() if d["person"].startswith(("Mr ", "Ms ", "Dr ")) else d["person"].split()[0].lower()
    q = [x for x in t["suggest"]["qr_and_links"] if x["icon"] != "whatsapp"][:3]
    cfg = {
        "template": t["id"],
        "brand": {"name": d["business"], "website": f"https://{dom}"},
        "people": [{"name": d["person"], "title": d["title"], "email": f"{first}@{dom}", "phone": f"+65 8000 {200 + i:04d}"}],
        "links": [{"label": x["label"], "icon": x["icon"], "url": f"https://{dom}/{slug(x['label'])}"} for x in q],
        "design": {"themes": t["design"]["themes"][:1]},
        "digital": {"base_url": f"https://{dom}/card"},
    }
    (cfgdir / f"{t['id']}.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False))
    subprocess.run([sys.executable, str(KIT / "scripts/build.py"), "--config", str(cfgdir / f"{t['id']}.json"),
                    "--out", str(outdir / t["id"])], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["node", str(KIT / "scripts/render.mjs"), str(outdir / t["id"]), "--preview"], check=True, stdout=subprocess.DEVNULL)
    print("rendered", t["id"])
