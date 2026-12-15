"""docs/templates.md + docs/templates/<id>.jpg (front + back) from tools/make_template_gallery.py output.
Usage: python3 tools/make_template_docs.py /tmp/tg"""
import json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/tg") / "out"
DOC = ROOT / "docs" / "templates"
DOC.mkdir(parents=True, exist_ok=True)
tpls = [json.loads(f.read_text()) for f in sorted((ROOT / "namecard-kit" / "templates").glob("*.json"))]
groups = []
for t in tpls:
    groups.append(t["group"]) if t["group"] not in groups else None
md = ["# Business templates", "",
      f"{len(tpls)} starting points for popular Singapore small businesses. Tell Claude what kind of business you run and it picks the",
      "closest one, or set `\"template\": \"<id>\"` in `card.config.json` yourself. A template sets colours, theme order, the back of the card",
      "and the WhatsApp opener, and suggests QR codes, links and job titles. Your own brand colours and text always win.", "",
      "Not listed? Claude asks for a reference link (your socials, or a business whose look you like) or, with your OK, researches",
      "businesses like yours and proposes a palette and card back before building from the closest template.", "",
      "Every business, person, phone number and website below is fictional (websites use the reserved `.example` domain).", ""]
for g in groups:
    md += [f"## {g}", ""]
    for t in [x for x in tpls if x["group"] == g]:
        th = t["design"]["themes"][0]
        d = next(p for p in (OUT / t["id"]).iterdir() if (p / "png").is_dir())
        f, b = Image.open(d / "png" / f"{th}-front.png").convert("RGB"), Image.open(d / "png" / f"{th}-back.png").convert("RGB")
        gap = 24
        c = Image.new("RGB", (f.width + b.width + gap, f.height), "#ffffff")
        c.paste(f, (0, 0)); c.paste(b, (f.width + gap, 0))
        c.thumbnail((900, 900)); c.save(DOC / f"{t['id']}.jpg", quality=84)
        qr = " · ".join(q["label"] for q in t["suggest"]["qr_and_links"])
        md += [f"### {t['name']} · `{t['id']}`", "", f"![{t['name']}](templates/{t['id']}.jpg)", "",
               f"*{t['mood']}* · back: “{t['back']['heading']}” · QR / links: {qr}" + (f" · {t['suggest']['tips']}" if t["suggest"]["tips"] else ""), ""]
(ROOT / "docs" / "templates.md").write_text("\n".join(md))
print(len(tpls), "templates documented")
