#!/usr/bin/env python3
"""namecard-kit: build print-ready name cards, a save-contact QR card, a phone-first digital card,
a vCard and a static-site package for every person in a team, from one JSON config.

Usage:  python3 scripts/build.py [--config card.config.json] [--out output] [--only <slug>]
Then:   node scripts/render.mjs output        (PNG + print PDFs + previews + phone wallpaper)
Needs:  pip install segno pypdf pillow
"""
import argparse, base64, html, io, json, re, shutil, urllib.parse
from pathlib import Path

import segno
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

SIZES = {  # trim size in mm
    "sg": (90, 54),      # Singapore, Malaysia, much of Asia
    "us": (88.9, 50.8),  # US / Canada 3.5 x 2 in
    "eu": (85, 55),      # Europe (ISO 7810-ish)
    "jp": (91, 55),      # Japan
    "au": (90, 55),      # Australia / NZ
}

# ---------- colour helpers ----------
def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


def mix(a, b, t):
    """t=0 -> a, t=1 -> b."""
    ra, rb = _rgb(a), _rgb(b)
    return _hex([ra[i] + (rb[i] - ra[i]) * t for i in range(3)])


def rgba(h, a):
    r, g, b = _rgb(h)
    return f"rgba({r},{g},{b},{a})"


def lum(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------- themes, generated from the four brand colours ----------
def make_themes(c):
    P, S, D, L = c["primary"], c["secondary"], c["dark"], c["light"]
    pl, sl = mix(P, "#FFFFFF", .45), mix(S, "#FFFFFF", .45)
    grad_mid = mix(P, S, .5)
    # gradient theme: white ink unless the brand gradient is too light for it
    g_ink = "#FFFFFF" if min(contrast("#FFFFFF", P), contrast("#FFFFFF", S)) >= 2.6 else D
    return {
        "midnight": {
            "label": "Midnight",
            "front_bg": f"radial-gradient(120% 90% at 0% 0%, {rgba(P,.55)} 0%, transparent 55%),"
                        f"radial-gradient(90% 90% at 100% 100%, {rgba(S,.55)} 0%, transparent 60%), {D}",
            "back_bg": f"linear-gradient(135deg, {P} 0%, {S} 100%)",
            "ink": L, "ink_soft": mix(L, D, .22), "ink_back": g_ink,
            "accent": f"linear-gradient(90deg,{pl},{sl})", "rule": f"linear-gradient(90deg,{P},{S})",
            "grid": rgba(L, .045), "logo": "light", "qr_dark": D, "tile_bg": "#FFFFFF",
            "glow": f"0 0 6mm {rgba(S,.5)}", "win": (P, S), "page_bg": D, "back_logo": "light" if g_ink == "#FFFFFF" else "dark",
        },
        "gradient": {
            "label": "Brand Gradient",
            "front_bg": f"linear-gradient(135deg, {P} 0%, {grad_mid} 55%, {S} 100%)",
            "back_bg": f"radial-gradient(100% 80% at 100% 0%, {rgba(S,.45)}, transparent 60%), {D}",
            "ink": g_ink, "ink_soft": rgba(g_ink, .84) if g_ink == "#FFFFFF" else mix(D, P, .3), "ink_back": L,
            "accent": f"linear-gradient(90deg,{g_ink},{mix(S, g_ink, .75)})",
            "rule": f"linear-gradient(90deg,{rgba(g_ink,.9)},{rgba(g_ink,.2)})",
            "grid": rgba(g_ink, .06), "logo": "light" if g_ink == "#FFFFFF" else "dark", "qr_dark": D, "tile_bg": "#FFFFFF",
            "glow": f"0 0 5mm {rgba(D,.35)}", "win": (mix(D, P, .25), mix(D, S, .45)), "page_bg": D, "back_logo": "light",
        },
        "paper": {
            "label": "Paper",
            "front_bg": f"radial-gradient(80% 80% at 100% 100%, {rgba(S,.12)}, transparent 60%), {L}",
            "back_bg": L,
            "ink": mix(D, P, .08), "ink_soft": mix(D, L, .38), "ink_back": mix(D, P, .08),
            "accent": f"linear-gradient(90deg,{P},{S})", "rule": f"linear-gradient(90deg,{P},{S})",
            "grid": rgba(P, .06), "logo": "dark", "qr_dark": D, "tile_bg": "#FFFFFF",
            "glow": f"0 0 0 .25mm {rgba(P,.28)}", "win": (P, S), "page_bg": L, "back_logo": "dark",
        },
    }


# ---------- small inline icons (currentColor) ----------
ICONS = {
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>',
    "github": '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.640-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12 31 31 0 0 0 1 16.8a3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15.1V8.9L15.5 12z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M14 8.5V6.6c0-.9.6-1.1 1-1.1h2.6V1.6L14 1.6c-4 0-4.9 3-4.9 4.9v2H6.5v4h2.6V22h4.9v-9.5h3.3l.5-4z"/></svg>',
    "tiktok": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.6 2h-3.5v13.4a3 3 0 1 1-3-3c.3 0 .6 0 .9.1V8.9a6.6 6.6 0 1 0 5.6 6.5V8.6a8.3 8.3 0 0 0 4.8 1.5V6.6a4.8 4.8 0 0 1-4.8-4.6z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.8 2.5h3.3l-7.2 8.2 8.5 10.8h-6.6l-5.2-6.7-5.9 6.7H1.4l7.7-8.8L1 2.5h6.8l4.7 6.1zm-1.2 17h1.8L7.1 4.3H5.1z"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4.5" width="18" height="16" rx="2"/><path d="M3 9.5h18M8 2.5v4M16 2.5v4"/></svg>',
    "map": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "shop": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 7h16l-1.5 12.5a1.7 1.7 0 0 1-1.7 1.5H7.2a1.7 1.7 0 0 1-1.7-1.5zM8.5 7a3.5 3.5 0 0 1 7 0"/></svg>',
    "link": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7a2.8 2.8 0 0 0 1.8-1.3 2.3 2.3 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>',
}
ICONS["github"] = ICONS["github"].replace("-3.640-3.95", "-3.64-3.95")


def guess_icon(url, label=""):
    s = (url + " " + label).lower()
    for k in ("github", "youtube", "instagram", "linkedin", "facebook", "tiktok", "whatsapp"):
        if k in s:
            return k
    if "x.com" in s or "twitter" in s:
        return "x"
    if "calendly" in s or "cal.com" in s or "booking" in s:
        return "calendar"
    if "maps." in s or "goo.gl/maps" in s:
        return "map"
    if "shop" in s or "store" in s:
        return "shop"
    return "link"


# ---------- assets ----------
MIME = {"png": "image/png", "webp": "image/webp", "jpg": "image/jpeg", "jpeg": "image/jpeg", "svg": "image/svg+xml",
        "ttf": "font/ttf", "otf": "font/otf", "woff2": "font/woff2", "woff": "font/woff"}


def b64(path: Path) -> str:
    return f"data:{MIME[path.suffix[1:].lower()]};base64," + base64.b64encode(path.read_bytes()).decode()


def img_b64(im: Image.Image, fmt="PNG", **kw) -> str:
    buf = io.BytesIO(); im.save(buf, fmt, **kw)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def font_css(cfg_dir: Path, brand) -> str:
    f = ROOT / "assets" / "fonts"
    faces = [("H", "SpaceGrotesk-Medium.woff2", 500), ("H", "SpaceGrotesk-Bold.woff2", 700),
             ("B", "Inter-Regular.woff2", 400), ("B", "Inter-Medium.woff2", 500), ("B", "Inter-SemiBold.woff2", 600),
             ("B", "Inter-Bold.woff2", 700), ("M", "JetBrainsMono-Regular.woff2", 400), ("M", "JetBrainsMono-Bold.woff2", 700)]
    custom = brand.get("fonts", {})  # optional: {"heading": "fonts/MyFont-Bold.ttf", "body": ..., "mono": ...}
    css = []
    for fam, key in (("H", "heading"), ("B", "body"), ("M", "mono")):
        if custom.get(key):
            css.append(f"@font-face{{font-family:'{fam}';src:url({b64(cfg_dir / custom[key])});}}")
        else:
            css += [f"@font-face{{font-family:'{n}';src:url({b64(f/file)});font-weight:{w};}}" for n, file, w in faces if n == fam]
    return "\n".join(css)


def qr_svg(data: str, dark: str, error="m", border=0, light=None) -> str:
    return segno.make(data, error=error, micro=False).svg_inline(dark=dark, light=light, scale=1, border=border, omitsize=True)


def e(s):
    return html.escape(str(s))


def pretty_url(u):
    return re.sub(r"^https?://(www\.)?", "", u).rstrip("/")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "card"


def initials(name):
    w = [x for x in re.split(r"\s+", name.strip()) if x]
    return (w[0][0] + (w[-1][0] if len(w) > 1 else "")).upper() if w else "?"


def load_photo(path: Path):
    """Return (mode, PIL image). mode = 'popout' for a transparent cutout, 'framed' for an ordinary photo."""
    im = Image.open(path)
    im.load()
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        a = im.getchannel("A")
        w, h = im.size
        corners = [a.getpixel((0, 0)), a.getpixel((w - 1, 0)), a.getpixel((0, h // 2)), a.getpixel((w - 1, h // 2))]
        if max(corners) < 16:
            bbox = a.point(lambda v: 255 if v > 8 else 0).getbbox()
            if bbox:
                im = im.crop(bbox)
            return "popout", im
    return "framed", im.convert("RGB")


def shrink(im, max_px):
    im = im.copy(); im.thumbnail((max_px, max_px), Image.LANCZOS)
    return im


# ---------- vCard 3.0 (the version iPhone Contacts and Android Contacts both import cleanly) ----------
def name_parts(p):
    if p.get("given_name") or p.get("family_name"):
        return p.get("family_name", ""), p.get("given_name", "")
    w = p["name"].split()
    return (w[-1], " ".join(w[:-1])) if len(w) > 1 else ("", p["name"])


def _esc(v):
    return str(v).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


def _fold(lines):
    out = []
    for ln in lines:  # fold at 75 octets, never inside a UTF-8 sequence
        b = ln.encode()
        if len(b) <= 75:
            out.append(ln); continue
        first = True
        while b:
            cut = 75 if first else 74
            while 0 < cut < len(b) and (b[cut] & 0xC0) == 0x80:
                cut -= 1
            out.append(("" if first else " ") + b[:cut].decode()); b = b[cut:]; first = False
    return "\r\n".join(out) + "\r\n"


def _core_lines(p):
    fam, giv = name_parts(p)
    return (["BEGIN:VCARD", "VERSION:3.0", f"N:{_esc(fam)};{_esc(giv)};;;", f"FN:{_esc(p['name'])}"]
            + ([f"NICKNAME:{_esc(p['alias'])}"] if p.get("alias") else [])
            + [f"ORG:{_esc(p['contact_org'])}", f"TITLE:{_esc(p['title'])}",
               f"TEL;TYPE=CELL:{re.sub(r'[^0-9+]', '', p['phone'])}"])


def vcard(p, links, photo_uri=None):
    """Full .vcf for the Save contact button: core fields + email, website, socials and a photo."""
    lines = _core_lines(p) + [f"EMAIL;TYPE=INTERNET,WORK:{p['email']}", f"URL:{p['website']}"]
    for s in links:
        if s["url"].rstrip("/") != p["website"].rstrip("/"):
            lines.append(f"X-SOCIALPROFILE;TYPE={s['label'].lower()}:{s['url']}")
    if photo_uri:
        kind = "PNG" if photo_uri.startswith("data:image/png") else "JPEG"
        lines.append(f"PHOTO;ENCODING=b;TYPE={kind}:" + photo_uri.split(",", 1)[1])
    lines.append("END:VCARD")
    return _fold(lines)


def vcard_min(p):
    """Compact vCard for the save-contact QR (no photo, no socials) so the code stays low-density and easy to scan.
    The iPhone Camera app and Android camera / Google Lens both offer "Add contact"."""
    return "\r\n".join(_core_lines(p) + [f"EMAIL:{p['email']}", f"URL:{p['website']}", "END:VCARD"]) + "\r\n"


# ---------- print card CSS ----------
CARD_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
.card{position:relative;width:var(--W);height:var(--H);overflow:hidden;color:var(--ink);font-family:'B',sans-serif;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}
.card .bg{position:absolute;inset:0}
.card .grid{position:absolute;inset:0;background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:3mm 3mm}
.safe{position:absolute;inset:calc(var(--bleed) + var(--safe));display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;max-width:44mm}
.logo{height:var(--logo_h);width:auto;max-width:40mm;display:block;object-fit:contain}
.wordmark{font-family:'H';font-weight:700;font-size:8.4pt;letter-spacing:-.01em;line-height:1;white-space:nowrap}
.who{margin-top:auto;margin-bottom:auto;padding-top:1.5mm;max-width:43mm}
.name{font-family:'H';font-weight:700;font-size:var(--name_pt);line-height:1.02;letter-spacing:-.02em}
.alias{font-family:'H';font-weight:500;font-size:10pt;line-height:1.1;margin-top:1.2mm;background:var(--accent);-webkit-background-clip:text;background-clip:text;color:transparent;display:inline-block}
.role{font-family:'H';font-weight:500;font-size:7.6pt;margin-top:1.4mm;color:var(--ink_soft);line-height:1.2}
.tagline{font-family:'H';font-size:6.4pt;color:var(--ink_soft);margin-top:1.4mm}
.rule{height:.3mm;background:var(--rule);border-radius:1mm;margin-bottom:1.8mm;width:48%}
.contacts{display:flex;flex-direction:column;gap:.9mm;font-family:'M';font-size:var(--ct_pt);color:var(--ink)}
.contacts div{display:flex;align-items:center;gap:1.4mm;white-space:nowrap}
.contacts svg{width:2.6mm;height:2.6mm;flex:none;color:var(--ink_soft)}
.cwin{position:absolute;right:0;bottom:0;width:42mm;height:calc(var(--bleed) + var(--win_h));filter:drop-shadow(var(--glow))}
.scanline{position:absolute;right:var(--bleed);width:39mm;bottom:calc(var(--bleed) + 14mm);height:2.4mm;pointer-events:none;
  background:linear-gradient(180deg,transparent,rgba(255,255,255,.25) 45%,rgba(255,255,255,.95) 50%,rgba(255,255,255,.25) 55%,transparent);mix-blend-mode:screen}
.popwrap{position:absolute;right:0;bottom:0;width:42mm;height:100%;display:flex;justify-content:center;align-items:flex-end;pointer-events:none}
.popout{height:calc(var(--bleed) + var(--pop_h));width:auto;max-width:48mm;object-fit:contain;object-position:bottom;display:block;
  filter:drop-shadow(0 1.2mm 1.2mm rgba(0,0,0,.45)) drop-shadow(0 0 3mm var(--pop_glow))}
/* back */
.back{color:var(--ink_back)}
.back .safe{align-items:center;justify-content:space-between}
.bh{font-family:'H';font-weight:700;font-size:8.6pt;letter-spacing:-.005em;display:flex;align-items:center;gap:2mm;line-height:1.15;text-align:center;max-width:76mm}
.bh img{height:5.4mm;width:auto;object-fit:contain}
.qrs{display:flex;gap:var(--qgap);justify-content:center}
.q{display:flex;flex-direction:column;align-items:center;gap:1.2mm}
.tile{background:var(--tile_bg);border-radius:2.2mm;padding:1.2mm;box-shadow:var(--glow)}
.tile svg{width:var(--qr);height:var(--qr);display:block}
.ql{display:flex;align-items:center;gap:1mm;font-family:'H';font-weight:700;font-size:6.4pt}
.ql svg{width:2.4mm;height:2.4mm}
.foot{font-family:'M';font-size:6.2pt;letter-spacing:.06em}
/* save-contact QR card */
.cq .safe{flex-direction:row;align-items:stretch;gap:3mm}
.cq .l{flex:1;min-width:0;display:flex;flex-direction:column}
.cq .logo{align-self:flex-start}
.cq .kick{font-family:'M';font-weight:700;font-size:5.6pt;letter-spacing:.14em;text-transform:uppercase;margin-top:auto;
  background:var(--accent);-webkit-background-clip:text;background-clip:text;color:transparent;display:inline-block}
.cq .name{font-size:calc(var(--name_pt) * .85);margin-top:1.6mm}
.cq .alias{font-size:8.4pt;margin-top:.9mm}
.cq .role{font-size:6.6pt;margin-top:1.2mm;line-height:1.25}
.cq .org{font-family:'H';font-weight:700;font-size:6.8pt;margin-top:.7mm;color:var(--ink)}
.cq .rule{margin:2.2mm 0 1.8mm;width:70%}
.cq .web{display:flex;align-items:center;gap:1.4mm;font-family:'M';font-weight:700;font-size:7pt;white-space:nowrap;margin-bottom:auto}
.cq .web svg{width:3mm;height:3mm;flex:none;color:var(--ink_soft)}
.cq .r{flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.4mm}
.cq .vf{position:relative;padding:1.5mm}
.cq .vf i{position:absolute;width:4.2mm;height:4.2mm;border:0 solid;border-image:var(--rule) 1}
.cq .vf i:nth-child(1){top:0;left:0;border-top-width:.5mm;border-left-width:.5mm}
.cq .vf i:nth-child(2){top:0;right:0;border-top-width:.5mm;border-right-width:.5mm}
.cq .vf i:nth-child(3){bottom:0;left:0;border-bottom-width:.5mm;border-left-width:.5mm}
.cq .vf i:nth-child(4){bottom:0;right:0;border-bottom-width:.5mm;border-right-width:.5mm}
.cq .qt{background:#fff;border-radius:2mm;padding:.3mm;box-shadow:var(--glow)}
.cq .qt svg{width:32mm;height:32mm;display:block}
.cq .cap{font-family:'M';font-weight:700;font-size:4.8pt;letter-spacing:.1em;color:var(--ink_soft);text-transform:uppercase}
/* QR codes on the front (one-sided cards, or by request) */
.fqr{position:absolute;right:calc(var(--bleed) + var(--safe) - 1mm);bottom:calc(var(--bleed) + var(--safe) - 1.5mm);display:flex;gap:2mm}
.fqr .q{gap:.8mm}
.fqr .tile{padding:.9mm;border-radius:1.6mm;box-shadow:0 .6mm 2mm rgba(0,0,0,.35)}
.fqr .tile svg{width:var(--fqr);height:var(--fqr)}
.fqr .ql{font-size:5.4pt;color:#fff;text-shadow:0 0 1.2mm rgba(0,0,0,.6)}
.fqr .ql svg{width:2mm;height:2mm}
/* back: optional text lines and logo-only layout */
.blines{display:flex;flex-direction:column;align-items:center;gap:.7mm;font-family:'B';font-size:6.6pt;line-height:1.3;text-align:center;opacity:.92;max-width:76mm}
.bbig{display:flex;flex-direction:column;align-items:center;gap:2.6mm;margin:auto 0}
.bbig .blogo{height:11mm;width:auto;max-width:60mm;object-fit:contain}
.bbig .bwm{font-family:'H';font-weight:700;font-size:16pt;letter-spacing:-.02em}
.nogrid .grid{display:none}
"""


def fit_pt(text, base, max_chars, floor):
    n = len(text)
    return base if n <= max_chars else max(floor, round(base * max_chars / n, 2))


def theme_vars(t, W, H, bleed, safe, n_qr, p):
    n_qr = max(1, n_qr)
    usable_w = W - 2 * safe - 1
    gap = 5 if n_qr <= 3 else 3
    qr = min(18.0, (usable_w - (n_qr - 1) * gap) / n_qr - 2.4)
    longest = max(len(p["email"]), len(p["phone"]), len(pretty_url(p["website"])))
    v = {"--W": f"{W + 2*bleed}mm", "--H": f"{H + 2*bleed}mm", "--bleed": f"{bleed}mm", "--safe": f"{safe}mm",
         "--qr": f"{qr:.2f}mm", "--qgap": f"{gap}mm", "--win_h": f"{H - 8}mm", "--pop_h": f"{H - 8}mm",
         "--name_pt": f"{fit_pt(p['name'], 20, 14, 13)}pt",
         "--ct_pt": f"{fit_pt('x' * longest, 6.4, 31, 5.2)}pt", "--fqr": "17mm" if len(p.get("_front_qr", [])) == 1 else "15mm", "--logo_h": "4.6mm",
         "--pop_glow": rgba(t["win"][1] if t["win"][1].startswith("#") else "#000000", .35)}
    for k in ("ink", "ink_soft", "ink_back", "accent", "rule", "grid", "tile_bg", "glow"):
        v[f"--{k}"] = t[k]
    return ";".join(f"{k}:{val}" for k, val in v.items())


def window_svg(t, uid, H, mode, label, mark_html, photo_uri=None, mono="", hud=True, lift=False):
    """The coloured window on the right of the front. Card geometry: 42 mm wide, (H - 8) mm tall plus bleed,
    SVG units are 0.1 mm. Holds the pop-out cutout (popout), the photo itself (framed) or a monogram (monogram)."""
    wh = int((H - 8 + 2) * 10)  # window height incl. 2 mm bleed, in 0.1 mm
    a, b = t["win"]
    hud1, hud2 = "#FFFFFF", "rgba(255,255,255,.62)"
    cx, cy = 200, int(wh * .42)
    path = f"M40,0 H420 V{wh} H90 L0,{wh-90} V40 Z"
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{hud2}" stroke-width="{w}" stroke-dasharray="{d}"/>'
                    for r, w, d in ((80, 1.4, "none"), (130, 1.2, "6 5"), (185, 1.3, "none"), (240, 1.1, "2 6")))
    extra = ""
    if hud:
        extra += "".join(f'<line x1="{cx}" y1="{cy-250}" x2="{cx}" y2="{cy-238}" stroke="{hud1}" stroke-width="1.5" transform="rotate({k*10} {cx} {cy})"/>' for k in range(36))
        extra += (f'<path d="M{cx},{cy} L{cx+250},{cy} A250,250 0 0 0 {cx+177},{cy-177} Z" fill="url(#sw{uid})" transform="rotate(-20 {cx} {cy})"/>'
                  f'<line x1="0" y1="{cy}" x2="420" y2="{cy}" stroke="{hud2}" stroke-width="1"/><line x1="{cx}" y1="0" x2="{cx}" y2="{wh}" stroke="{hud2}" stroke-width="1"/>')
    body = ""
    if mode == "framed" and photo_uri:
        body = (f'<image href="{photo_uri}" x="0" y="0" width="420" height="{wh}" preserveAspectRatio="xMidYMid slice"/>'
                f'<rect width="420" height="{wh}" fill="url(#ph{uid})"/>')
        rings = extra = ""
    elif mode == "monogram":
        fs = (150 if len(mono) <= 2 else 118) if not lift else 104
        my = cy if not lift else int(wh * .3)
        body = (f'<text x="{cx}" y="{my}" text-anchor="middle" dominant-baseline="central" font-family="H" font-weight="700" '
                f'font-size="{fs}" letter-spacing="-4" fill="#FFFFFF" fill-opacity=".96">{e(mono)}</text>')
    lbl = (f'<circle cx="34" cy="35" r="3.6" fill="#FFFFFF"/><text x="44" y="40" font-family="M" font-weight="700" font-size="17" '
           f'fill="{hud1}" letter-spacing="1">{e(label)}</text>') if label else ""
    return f"""<svg class="cwin" viewBox="0 0 420 {wh}" xmlns="http://www.w3.org/2000/svg">
<defs>
 <linearGradient id="wg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
 <radialGradient id="rg{uid}" cx="{cx}" cy="{cy}" r="260" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
 <pattern id="gp{uid}" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" fill="none" stroke="#fff" stroke-opacity=".10" stroke-width="1"/></pattern>
 <linearGradient id="sw{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".3"/></linearGradient>
 <linearGradient id="ph{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="{b}" stop-opacity="0"/><stop offset="1" stop-color="{b}" stop-opacity=".55"/></linearGradient>
 <clipPath id="cp{uid}"><path d="{path}"/></clipPath>
</defs>
<path d="{path}" fill="url(#wg{uid})"/>
<g clip-path="url(#cp{uid})">
 <rect width="420" height="{wh}" fill="url(#gp{uid})"/><circle cx="{cx}" cy="{cy}" r="260" fill="url(#rg{uid})"/>
 {rings}{extra}{body}
</g>
<path d="{path}" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2.4"/>
{lbl}{mark_html}
</svg>"""


def mark_badge(mark_uri, brand_initials, rx=318, ry=58):
    """Small round badge in the window's top-right corner: the brand mark, or the brand's initials."""
    inner = (f'<image href="{mark_uri}" x="{rx-24}" y="{ry-24}" width="48" height="48" preserveAspectRatio="xMidYMid meet"/>' if mark_uri else
             f'<text x="{rx}" y="{ry}" text-anchor="middle" dominant-baseline="central" font-family="H" font-weight="700" font-size="24" fill="#fff">{e(brand_initials)}</text>')
    return (f'<circle cx="{rx}" cy="{ry}" r="36" fill="rgba(0,0,0,.28)"/><circle cx="{rx}" cy="{ry}" r="36" fill="none" stroke="#fff" stroke-width="2"/>{inner}')


def logo_html(ctx, t, cls="logo", key="logo", wm="wordmark"):
    uri = ctx["logo_light"] if t[key] == "light" else ctx["logo_dark"]
    return f'<img class="{cls}" src="{uri}" alt="">' if uri else f'<span class="{wm}">{e(ctx["brand"]["name"])}</span>'


def front_html(ctx, p, t, uid, H):
    d = ctx["design"]
    mode = p["_mode"]
    label = d.get("window_label", "No. {n}").replace("{n}", f"{p['_n']:02d}").upper() if d.get("window_label", "No. {n}") else ""
    badge = "" if mode == "popout" else mark_badge(ctx["mark"], ctx["brand_initials"])  # never cover the person
    win = window_svg(t, uid, H, mode, label, badge,
                     p.get("_photo_uri") if mode == "framed" else None, initials(p["name"]), hud=d.get("window_style", "hud") == "hud",
                     lift=bool(p["_front_qr"]))
    art = win
    if mode == "popout":
        art += f'<div class="popwrap"><img class="popout" src="{p["_photo_uri"]}" alt=""></div>'
    if d.get("window_style", "hud") == "hud" and mode != "framed":
        art += '<div class="scanline"></div>'
    title = p["title"]
    role = e(title) if len(title) + len(ctx['brand']['name']) > 30 or not d.get("org_in_role", True) else f"{e(title)} · {e(ctx['brand']['name'])}"
    tagline = f'<div class="tagline">{e(p["tagline"])}</div>' if p.get("tagline") else ""
    rows = [("mail", p["email"]), ("phone", p["phone"])]
    if p["_front"].get("show_website", True) and p.get("website"):
        rows.append(("globe", pretty_url(p["website"])))
    rows += [(x.get("icon", "link"), x["text"]) for x in p["_front"].get("extra", [])]
    contacts = "".join(f'<div>{ICONS.get(k, ICONS["link"])}{e(v)}</div>' for k, v in rows)
    fqr = ""
    if p["_front_qr"]:
        fqr = '<div class="fqr">' + "".join(
            f'<div class="q"><div class="tile">{qr_svg(s["data"], ctx["colors"]["dark"])}</div>'
            f'<div class="ql">{ICONS.get(s["icon"], ICONS["link"])}{e(s["label"])}</div></div>' for s in p["_front_qr"]) + "</div>"
    return f"""
  <div class="bg" style="background:{t['front_bg']}"></div><div class="grid"></div>{art}
  <div class="safe">
    <div class="top">{logo_html(ctx, t)}</div>
    <div class="who">
      <div class="name">{e(p['name'])}</div>
      {f'<div class="alias">{e(p["alias"])}</div>' if p.get('alias') else ''}
      <div class="role">{role}</div>{tagline}
    </div>
    <div class="rule"></div>
    <div class="contacts">{contacts}</div>
  </div>{fqr}"""


def back_html(ctx, p, t):
    b = p["_back"]
    tiles = "".join(
        f'<div class="q"><div class="tile">{qr_svg(s["data"], t["qr_dark"])}</div>'
        f'<div class="ql">{ICONS.get(s["icon"], ICONS["link"])}{e(s["label"])}</div></div>'
        for s in p["_qr_links"])
    mark = f'<img src="{ctx["mark"]}" alt="">' if ctx["mark"] else ""
    heading = b.get("heading", ctx["brand"].get("back_heading") or ctx["brand"].get("tagline") or "")
    lines = "".join(f"<div>{e(x)}</div>" for x in b.get("lines", []))
    lines_html = f'<div class="blines">{lines}</div>' if lines else ""
    foot = f'<div class="foot">{e(pretty_url(p["website"]))}</div>' if b.get("show_website", True) and p.get("website") else "<div></div>"
    if not tiles:  # logo-led back: big logo, heading and text lines, centred
        return f"""
  <div class="bg" style="background:{t['back_bg']}"></div><div class="grid"></div>
  <div class="safe"><div></div>
    <div class="bbig">{logo_html(ctx, t, "blogo", "back_logo", "bwm")}{f'<div class="bh">{e(heading)}</div>' if heading else ''}{lines_html}</div>
    {foot}
  </div>"""
    return f"""
  <div class="bg" style="background:{t['back_bg']}"></div><div class="grid"></div>
  <div class="safe">
    {f'<div class="bh">{mark}{e(heading)}</div>' if heading else '<div></div>'}
    {lines_html}
    <div class="qrs">{tiles}</div>
    {foot}
  </div>"""


def contact_qr_html(ctx, p, t):
    qr = qr_svg(vcard_min(p), ctx["colors"]["dark"], "m", border=4, light="#FFFFFF")
    return f"""
  <div class="bg" style="background:{t['front_bg']}"></div><div class="grid"></div>
  <div class="safe">
    <div class="l">
      {logo_html(ctx, t)}
      <div class="kick">Scan to save my contact</div>
      <div class="name">{e(p['name'])}</div>
      {f'<div class="alias">{e(p["alias"])}</div>' if p.get('alias') else ''}
      <div class="role">{e(p['title'])}</div>
      <div class="org">{e(p['contact_org'])}</div>
      <div class="rule"></div>
      <div class="web">{ICONS['globe']}{e(pretty_url(p['website']))}</div>
    </div>
    <div class="r">
      <div class="vf"><i></i><i></i><i></i><i></i><div class="qt">{qr}</div></div>
      <div class="cap">iPhone &amp; Android · camera</div>
    </div>
  </div>"""


def card_page(inner, cls, style, fonts):
    cls += " nogrid" if not GRID[0] else ""
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{fonts}\n{CARD_CSS}\n"
            f"html,body{{background:transparent}}</style></head><body>"
            f"<div class='card {cls}' style=\"{style}\">{inner}</div></body></html>")


GRID = [True]


# ---------- digital card (phone-first, one theme) ----------
def hero_svg(ctx, p, mode, hud=True):
    """Landscape window behind the person on the digital card (viewBox 360 x 250)."""
    P, S = ctx["colors"]["primary"], ctx["colors"]["secondary"]
    cx, cy = 180, 140
    hud1, hud2 = "#FFFFFF", "rgba(255,255,255,.6)"
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{hud2}" stroke-width="{w}" stroke-dasharray="{d}"/>'
                    for r, w, d in ((70, 1.2, "none"), (115, 1.1, "5 5"), (160, 1.2, "none"), (205, 1, "2 6")))
    extra = ""
    if hud:
        extra = ("".join(f'<line x1="{cx}" y1="{cy-215}" x2="{cx}" y2="{cy-205}" stroke="{hud1}" stroke-opacity=".7" stroke-width="1.4" transform="rotate({k*10} {cx} {cy})"/>' for k in range(36))
                 + f'<g class="sweep"><path d="M{cx},{cy} L{cx+215},{cy} A215,215 0 0 0 {cx+152},{cy-152} Z" fill="url(#hs)"/></g>'
                 + f'<line x1="0" y1="{cy}" x2="360" y2="{cy}" stroke="{hud2}" stroke-width=".8"/><line x1="{cx}" y1="0" x2="{cx}" y2="250" stroke="{hud2}" stroke-width=".8"/>')
    body = ""
    if mode == "framed":
        body = (f'<image href="{p["_photo_uri"]}" x="0" y="0" width="360" height="250" preserveAspectRatio="xMidYMid slice"/>'
                f'<rect width="360" height="250" fill="url(#hp)"/>')
        rings = extra = ""
    elif mode == "monogram":
        body = (f'<text x="{cx}" y="{cy-6}" text-anchor="middle" dominant-baseline="central" font-family="H" font-weight="700" '
                f'font-size="118" letter-spacing="-3" fill="#fff" fill-opacity=".96">{e(initials(p["name"]))}</text>')
    return f"""<svg class="hud" viewBox="0 0 360 250" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs>
 <linearGradient id="hw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P}"/><stop offset="1" stop-color="{S}"/></linearGradient>
 <radialGradient id="hr" cx="{cx}" cy="{cy}" r="230" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
 <pattern id="hg" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="1"/></pattern>
 <linearGradient id="hs" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></linearGradient>
 <linearGradient id="hp" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="{S}" stop-opacity="0"/><stop offset="1" stop-color="{S}" stop-opacity=".5"/></linearGradient>
</defs>
<rect width="360" height="250" fill="url(#hw)"/><rect width="360" height="250" fill="url(#hg)"/><circle cx="{cx}" cy="{cy}" r="230" fill="url(#hr)"/>
{rings}{extra}{body}
</svg>"""


DIGITAL_CSS = """
html{background:var(--d)}
body{min-height:100vh;color:var(--l);font-family:B,sans-serif;background:var(--d);overflow-x:hidden;-webkit-font-smoothing:antialiased}
.fx{position:fixed;inset:0;pointer-events:none;z-index:0;
 background:radial-gradient(90% 45% at 0% 0%,color-mix(in srgb,var(--p) 55%,transparent),transparent 70%),radial-gradient(80% 50% at 100% 35%,color-mix(in srgb,var(--s) 45%,transparent),transparent 70%),radial-gradient(80% 40% at 30% 100%,color-mix(in srgb,var(--p) 35%,transparent),transparent 70%)}
.fx::after{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:22px 22px;
 -webkit-mask-image:linear-gradient(180deg,#000,transparent 85%);mask-image:linear-gradient(180deg,#000,transparent 85%)}
main{position:relative;z-index:1;width:min(430px,100%);margin:0 auto;padding:calc(env(safe-area-inset-top) + 18px) 20px calc(env(safe-area-inset-bottom) + 32px);display:flex;flex-direction:column;gap:22px}
header{display:flex;justify-content:center;align-items:center;min-height:24px}
header img{height:24px;width:auto;max-width:200px;object-fit:contain}
header .wm{font:700 17px H;letter-spacing:-.01em}
.hero{position:relative;margin-top:var(--hero_top);aspect-ratio:360/250}
.win{position:absolute;inset:0;border-radius:28px;overflow:hidden;box-shadow:0 0 0 1px rgba(255,255,255,.35) inset,0 24px 60px rgba(0,0,0,.55),0 0 60px color-mix(in srgb,var(--s) 45%,transparent)}
.hud{width:100%;height:100%;display:block}
.sweep{transform-origin:180px 140px;animation:spin 6s linear infinite}
.pop{position:absolute;left:50%;bottom:0;transform:translateX(-50%);height:122%;width:auto;max-width:none;
 filter:drop-shadow(0 10px 14px rgba(0,0,0,.5)) drop-shadow(0 0 22px color-mix(in srgb,var(--s) 45%,transparent));-webkit-mask-image:linear-gradient(180deg,#000 92%,transparent);mask-image:linear-gradient(180deg,#000 92%,transparent)}
.beam{position:absolute;left:0;right:0;height:18px;top:30%;border-radius:28px;pointer-events:none;mix-blend-mode:screen;
 background:linear-gradient(180deg,transparent,rgba(255,255,255,.3) 45%,rgba(255,255,255,.95) 50%,rgba(255,255,255,.3) 55%,transparent);animation:scan 3.6s ease-in-out infinite alternate}
.corner{position:absolute;width:26px;height:26px;border:0 solid #fff;opacity:.85}
.c1{top:-10px;left:-10px;border-top-width:2px;border-left-width:2px;border-top-left-radius:10px} .c2{top:-10px;right:-10px;border-top-width:2px;border-right-width:2px;border-top-right-radius:10px}
.c3{bottom:-10px;left:-10px;border-bottom-width:2px;border-left-width:2px;border-bottom-left-radius:10px} .c4{bottom:-10px;right:-10px;border-bottom-width:2px;border-right-width:2px;border-bottom-right-radius:10px}
.id{text-align:center;display:flex;flex-direction:column;align-items:center;gap:6px}
h1{font:700 var(--h1) / 1.02 H;letter-spacing:-.03em;text-shadow:0 0 30px color-mix(in srgb,var(--s) 45%,transparent)}
.al{font:500 18px H;background:linear-gradient(90deg,var(--pl),var(--sl));-webkit-background-clip:text;background-clip:text;color:transparent}
.rl{font:500 15px H;color:var(--soft);margin-top:2px}
.og{font:600 12px B;color:var(--l);padding:5px 12px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid color-mix(in srgb,var(--s) 45%,transparent);margin-top:4px}
.quick{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:8px}
.qa{min-width:0;white-space:nowrap;display:flex;flex-direction:column;align-items:center;gap:7px;font:600 11.5px B;color:var(--soft);text-decoration:none}
.qa span{width:56px;height:56px;border-radius:18px;display:grid;place-items:center;color:#fff;background:rgba(255,255,255,.06);border:1px solid color-mix(in srgb,var(--pl) 30%,transparent);box-shadow:0 0 20px color-mix(in srgb,var(--p) 25%,transparent) inset}
.qa svg{width:22px;height:22px}
@media(max-width:370px){.qa span{width:48px;height:48px;border-radius:15px}.qa{font-size:10.5px}}
.save{display:flex;align-items:center;justify-content:center;gap:10px;padding:17px;border-radius:18px;font:700 16px H;letter-spacing:.01em;color:var(--on_grad);text-decoration:none;
 background:linear-gradient(135deg,var(--p),var(--s));box-shadow:0 10px 34px color-mix(in srgb,var(--s) 50%,transparent),0 0 0 1px rgba(255,255,255,.18) inset}
.save svg{width:20px;height:20px}
.box{background:rgba(255,255,255,.045);border:1px solid color-mix(in srgb,var(--s) 32%,transparent);border-radius:26px;padding:20px 18px;box-shadow:0 0 40px color-mix(in srgb,var(--s) 15%,transparent)}
.share{display:flex;flex-direction:column;align-items:center;gap:12px;text-align:center}
.sk{font:700 11px M;letter-spacing:.18em;text-transform:uppercase;background:linear-gradient(90deg,var(--pl),var(--sl));-webkit-background-clip:text;background-clip:text;color:transparent}
.vf{position:relative;padding:11px}
.vf i{position:absolute;width:28px;height:28px;border:0 solid;border-image:linear-gradient(135deg,var(--pl),var(--sl)) 1}
.vf i:nth-child(1){top:0;left:0;border-top-width:3px;border-left-width:3px} .vf i:nth-child(2){top:0;right:0;border-top-width:3px;border-right-width:3px}
.vf i:nth-child(3){bottom:0;left:0;border-bottom-width:3px;border-left-width:3px} .vf i:nth-child(4){bottom:0;right:0;border-bottom-width:3px;border-right-width:3px}
.qr{background:#fff;border-radius:16px;padding:2px;box-shadow:0 0 34px color-mix(in srgb,var(--s) 45%,transparent)}
.qr svg{width:min(60vw,236px);height:min(60vw,236px);display:block}
.share p{font-size:12.5px;color:var(--muted);line-height:1.5;max-width:300px}
.h2{font:700 11px M;letter-spacing:.18em;color:var(--muted);text-transform:uppercase;margin:0 4px -10px}
.links{display:flex;flex-direction:column;padding:6px}
.row{display:flex;align-items:center;gap:14px;padding:12px;border-radius:16px;color:var(--l);text-decoration:none}
.row+.row{border-top:1px solid rgba(255,255,255,.09)}
.row .ic{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(135deg,color-mix(in srgb,var(--p) 55%,transparent),color-mix(in srgb,var(--s) 55%,transparent));flex:none}
.row .ic svg{width:19px;height:19px}
.row .tx{display:flex;flex-direction:column;min-width:0;flex:1} .row b{font:600 15px H}
.row small{font:11px M;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.row .go{color:var(--sl);font-size:18px}
.stage{width:100%;perspective:1400px;cursor:pointer}
.scaler{transform-origin:top left}
.flip{position:relative;transition:transform .8s cubic-bezier(.2,.7,.2,1);transform-style:preserve-3d}
.flip.turned{transform:rotateY(180deg)}
.face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;border-radius:3.2mm;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.55),0 0 40px color-mix(in srgb,var(--s) 25%,transparent)}
.face.b{transform:rotateY(180deg)}
.hint{font:10.5px M;color:var(--muted);letter-spacing:.12em;text-align:center;margin-top:-8px}
footer{font:10.5px M;color:var(--muted);text-align:center;letter-spacing:.06em}
@keyframes spin{to{transform:rotate(360deg)}} @keyframes scan{from{top:8%}to{top:88%}}
@media (prefers-reduced-motion:reduce){.sweep,.beam{animation:none}}
/* phone wallpaper mode (#wall): one screen, no buttons */
.wall main{height:100vh;gap:12px;padding-top:26px;padding-bottom:18px;justify-content:space-between}
.wall .quick,.wall .save,.wall .h2,.wall .links,.wall .stage,.wall .hint,.wall .share p{display:none}
.wall .hero{margin-top:calc(var(--hero_top) - 14px);width:88%;align-self:center}
.wall .id{gap:4px} .wall .box{padding:12px 18px 14px;gap:8px} .wall .qr svg{width:188px;height:188px}
.wall .beam{top:46%;animation:none} .wall .sweep{animation:none;transform:rotate(-25deg)}
"""


def digital_html(ctx, p, front, back, vcf_href, fonts, W, H, bleed):
    c = ctx["colors"]
    t = ctx["themes"][ctx["digital_theme"]]
    mode = p["_mode"]
    hud = ctx["design"].get("window_style", "hud") == "hud"
    qr = qr_svg(vcard_min(p), c["dark"], "m", border=4, light="#FFFFFF")
    wa = re.sub(r"\D", "", str(p.get("whatsapp") if isinstance(p.get("whatsapp"), str) else p["phone"]))
    wa_text = urllib.parse.quote(p.get("whatsapp_text") or ctx["digital"].get("whatsapp_text", "Hi, I'm enquiring about "))
    quick = [("tel:" + re.sub(r"[^0-9+]", "", p["phone"]), "phone", "Call", "")]
    if p.get("whatsapp", ctx["digital"].get("whatsapp", True)):
        quick.append((f"https://wa.me/{wa}?text={wa_text}", "whatsapp", "WhatsApp", ' target="_blank" rel="noopener"'))
    quick += [("mailto:" + p["email"], "mail", "Email", ""), (p["website"], "globe", "Website", ' target="_blank" rel="noopener"')]
    quick_html = "".join(f'<a class="qa" href="{e(h)}"{x}><span>{ICONS[k]}</span>{lbl}</a>' for h, k, lbl, x in quick)
    links = "".join(f'<a class="row" href="{e(s["url"])}" target="_blank" rel="noopener"><span class="ic">{ICONS.get(s["icon"], ICONS["link"])}</span>'
                    f'<span class="tx"><b>{e(s["label"])}</b><small>{e(pretty_url(s["url"]).split("?")[0])}</small></span><span class="go">↗</span></a>'
                    for s in p["_links"])
    links_block = f'<div class="h2">Find us</div><section class="box links">{links}</section>' if links else ""
    head_logo = (f'<img src="{ctx["logo_light"]}" alt="{e(ctx["brand"]["name"])}">' if ctx["logo_light"]
                 else f'<span class="wm">{e(ctx["brand"]["name"])}</span>')
    pop = f'<img class="pop" src="{p["_photo_uri"]}" alt="">' if mode == "popout" else ""
    beam = '<div class="beam"></div>' if hud and mode != "framed" else ""
    icon = ctx["mark"] or ctx["logo_light"] or ""
    cw, ch = W + 2 * bleed, H + 2 * bleed
    flip = (f'<div class="flip" style="width:{cw}mm;height:{ch}mm"><div class="face f">{front}</div>'
            + (f'<div class="face b">{back}</div>' if back else '') + '</div>')
    pl, sl = mix(c["primary"], "#FFFFFF", .45), mix(c["secondary"], "#FFFFFF", .45)
    on_grad = "#FFFFFF" if min(contrast("#FFFFFF", c["primary"]), contrast("#FFFFFF", c["secondary"])) >= 2.6 else c["dark"]
    h1 = 44 if len(p["name"]) <= 14 else max(30, int(44 * 14 / len(p["name"])))
    root = (f"--p:{c['primary']};--s:{c['secondary']};--d:{c['dark']};--l:{c['light']};--pl:{pl};--sl:{sl};"
            f"--soft:{mix(c['light'], c['dark'], .2)};--muted:{mix(c['light'], c['dark'], .45)};--on_grad:{on_grad};"
            f"--h1:{h1}px;--hero_top:{58 if mode == 'popout' else 10}px")
    org = p["contact_org"]
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(p['name'])} · {e(org)}</title>
<meta name="description" content="{e(p['title'])}, {e(org)}. Tap to save contact.">
<meta property="og:title" content="{e(p['name'])} · {e(org)}">
<meta name="robots" content="noindex">{f'<link rel="canonical" href="{e(p["_card_url"])}"><meta property="og:url" content="{e(p["_card_url"])}">' if p.get("_card_url") else ''}
<meta name="theme-color" content="{c['dark']}">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
{f'<link rel="icon" href="{icon}"><link rel="apple-touch-icon" href="{icon}">' if icon else ''}
<style>{fonts}
{CARD_CSS}
:root{{{root}}}
{DIGITAL_CSS}
</style></head><body><div class="fx"></div><main>
<header>{head_logo}</header>
<section class="hero"><div class="win">{hero_svg(ctx, p, mode, hud)}</div>{pop}{beam}
<i class="corner c1"></i><i class="corner c2"></i><i class="corner c3"></i><i class="corner c4"></i></section>
<section class="id"><h1>{e(p['name'])}</h1>
{f'<div class="al">{e(p["alias"])}</div>' if p.get('alias') else ''}<div class="rl">{e(p['title'])}</div><div class="og">{e(org)}</div></section>
<nav class="quick">{quick_html}</nav>
<a class="save" download="{e(slugify(p['name']))}.vcf" href="{vcf_href}">{ICONS['phone']}Save my contact</a>
<section class="box share" id="qr"><div class="sk">Scan to save my contact</div>
<div class="vf"><i></i><i></i><i></i><i></i><div class="qr">{qr}</div></div>
<p>Open the camera on any iPhone or Android phone, point it here and tap the contact that pops up. No app needed.</p></section>
{links_block}
<div class="h2">Name card</div>
<div class="stage" id="stage"><div class="scaler" id="scaler">{flip}</div></div>
{'<div class="hint">TAP THE CARD TO FLIP ↻</div>' if back else ''}
<footer>{e(org)} · {e(pretty_url(p['website']))}</footer>
</main>
<script>
if(location.hash==='#wall')document.body.classList.add('wall');
const stage=document.getElementById('stage'),scaler=document.getElementById('scaler');
function fit(){{const w={cw}*96/25.4,s=stage.clientWidth/w;scaler.style.transform='scale('+s+')';stage.style.height=({ch}*96/25.4*s)+'px'}}
addEventListener('resize',fit);fit();
if(document.querySelector('.face.b'))stage.addEventListener('click',()=>document.querySelector('.flip').classList.toggle('turned'));
</script></body></html>"""


# ---------- static-site package (upload to any web host) ----------
HEADERS = """/*
  X-Robots-Tag: noindex
/card/*.vcf
  Content-Type: text/vcard; charset=utf-8
  Content-Disposition: attachment
/*.vcf
  Content-Type: text/vcard; charset=utf-8
  Content-Disposition: attachment
"""
HTACCESS = """# Digital name cards: keep out of search engines, serve vCards as downloads
<IfModule mod_headers.c>
  Header set X-Robots-Tag "noindex, nofollow"
</IfModule>
AddType text/vcard .vcf
<FilesMatch "\\.vcf$">
  <IfModule mod_headers.c>
    Header set Content-Disposition "attachment"
  </IfModule>
</FilesMatch>
DirectoryIndex index.html
Options -Indexes
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="card.config.json")
    ap.add_argument("--out", default="output")
    ap.add_argument("--only", help="build just this person (slug or name)")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg_dir = cfg_path.parent
    cfg = json.loads(cfg_path.read_text())
    out = Path(a.out)

    def asset(rel):
        if not rel:
            return None
        pth = (cfg_dir / rel) if (cfg_dir / rel).exists() else (ROOT / rel)
        if not pth.exists():
            raise SystemExit(f"missing file: {rel}")
        return pth

    brand = cfg["brand"]
    colors = {"primary": "#2563EB", "secondary": "#7C3AED", "dark": "#0B1020", "light": "#F8FAFC", **brand.get("colors", {})}
    logo_l = asset(brand.get("logo_light") or brand.get("logo"))
    logo_d = asset(brand.get("logo_dark") or brand.get("logo"))
    mark = asset(brand.get("mark"))
    design = {"themes": ["midnight", "gradient", "paper"], **cfg.get("design", {})}
    GRID[0] = design.get("grid", True)
    digital = cfg.get("digital", {})
    themes = make_themes(colors)
    ctx = {"brand": brand, "colors": colors, "design": design, "digital": digital, "themes": themes,
           "logo_light": b64(logo_l) if logo_l else None, "logo_dark": b64(logo_d) if logo_d else None,
           "mark": b64(mark) if mark else None, "brand_initials": initials(brand["name"]),
           "digital_theme": digital.get("theme", design["themes"][0])}
    fonts = font_css(cfg_dir, brand)
    pr = cfg.get("print", {})
    W, H = pr.get("trim_mm") or SIZES[pr.get("size", "sg")]
    bleed, safe = pr.get("bleed_mm", 2), pr.get("safe_mm", 4)

    team_links = cfg.get("links", [])
    people = cfg["people"]
    built = []
    site = out / "site" / "card"
    for n, person in enumerate(people, 1):
        p = dict(person)
        p.setdefault("website", brand.get("website", ""))
        p["contact_org"] = p.get("contact_org") or brand.get("contact_org") or brand["name"]
        p["_n"] = n
        slug = p.get("slug") or slugify(p["name"])
        if a.only and a.only not in (slug, p["name"]):
            continue
        # photo -> popout (transparent cutout) | framed (ordinary photo) | monogram (no photo)
        style = p.get("photo_style") or design.get("photo_style", "auto")
        if p.get("photo"):
            mode, im = load_photo(asset(p["photo"]))
            if style in ("popout", "framed"):
                mode = style if (style == "framed" or im.mode == "RGBA") else mode
            if mode == "popout":
                p["_photo_uri"] = img_b64(shrink(im, 900), "WEBP", quality=88)
            else:
                p["_photo_uri"] = img_b64(shrink(im, 1000), "JPEG", quality=86)
        else:
            mode, im = "monogram", None
        p["_mode"] = mode
        links = [dict(s) for s in (p.get("links") if p.get("links") is not None else team_links)]
        for s in links:
            s.setdefault("icon", guess_icon(s["url"], s.get("label", "")))
            s.setdefault("label", s["icon"].title())
        p["_links"] = links
        qr_links = [{"label": "Website", "icon": "globe", "url": p["website"]}] + \
                   [s for s in links if s["url"].rstrip("/") != p["website"].rstrip("/")]
        sides = pr.get("sides", "double")
        front_cfg = {**cfg.get("front", {}), **p.get("front", {})}
        back_cfg = {**cfg.get("back", {}), **p.get("back", {})}
        p["_front"], p["_back"] = front_cfg, back_cfg
        card_url = (digital.get("base_url", "").rstrip("/") + f"/{slug}/") if digital.get("base_url") else ""

        def qr_items(items):
            res = []
            for s in items:
                s = dict(s)
                u = s.get("url", "")
                if u == "contact":
                    s.setdefault("label", "Save contact"); s.setdefault("icon", "phone"); s["data"] = vcard_min(p)
                elif u == "card":
                    if not card_url:
                        print(f"  ! {slug}: a QR asks for the live card but digital.base_url is not set; skipped")
                        continue
                    s.setdefault("label", "Digital card"); s.setdefault("icon", "link"); s["data"] = card_url
                elif u == "website":
                    s.setdefault("label", "Website"); s.setdefault("icon", "globe"); s["data"] = p["website"]
                else:
                    s.setdefault("icon", guess_icon(u, s.get("label", ""))); s.setdefault("label", s["icon"].title()); s["data"] = u
                res.append(s)
            return res
        # back QRs: explicit list, else website + links (max 4)
        if "qr" in back_cfg:
            p["_qr_links"] = qr_items(back_cfg["qr"])[:4]
        else:
            p["_qr_links"] = [dict(s, data=s["url"]) for s in qr_links[:4]]
        # front QRs: explicit list; one-sided cards default to a save-contact QR (max 2)
        fq = front_cfg.get("qr", [{"url": "contact"}] if sides == "single" else [])
        p["_front_qr"] = qr_items(fq)[:2]
        p["_card_url"] = card_url

        po = out / slug
        for sub in ("print", "digital"):
            (po / sub).mkdir(parents=True, exist_ok=True)
        manifest = {"name": p["name"], "slug": slug, "trim_mm": [W, H], "bleed_mm": bleed, "sides": sides, "card_url": card_url,
                    "dpi": pr.get("png_dpi", 600), "themes": [], "mode": mode}
        front_d = back_d = None
        for name in design["themes"]:
            t = themes[name]
            sty = theme_vars(t, W, H, bleed, safe, len(p["_qr_links"]), p)
            f_in = front_html(ctx, p, t, f"{name}{n}", H)
            b_in, q_in = back_html(ctx, p, t), contact_qr_html(ctx, p, t)
            for side, inner, cls in (("front", f_in, "front"), ("back", b_in, "back"), ("contact-qr", q_in, "cq")):
                if side == "back" and sides == "single":
                    continue
                (po / "print" / f"{name}-{side}.html").write_text(card_page(inner, cls, sty, fonts))
            manifest["themes"].append(name)
            if name == ctx["digital_theme"]:
                ng = "" if GRID[0] else " nogrid"
                front_d = f"<div class='card front{ng}' style=\"{sty}\">{f_in}</div>"
                back_d = f"<div class='card back{ng}' style=\"{sty}\">{b_in}</div>" if sides == "double" else None
        if front_d is None:
            raise SystemExit(f"digital.theme '{ctx['digital_theme']}' is not in design.themes")

        # picture saved with the contact: the person's photo, else the brand mark / logo
        cp = digital.get("contact_photo", "auto")
        photo_uri = None
        if cp not in ("none", None):
            src = None
            if cp == "auto":
                src = im if im is not None else (Image.open(mark) if mark else None)
            elif cp == "brand" and mark:
                src = Image.open(mark)
            elif cp not in ("auto", "brand"):
                src = Image.open(asset(cp))
            if src is not None:
                sq = src.convert("RGBA")
                side = max(sq.size)
                canvas = Image.new("RGB", (side, side), colors["primary"] if im is None else colors["light"])
                canvas.paste(sq, ((side - sq.width) // 2, (side - sq.height) // 2), sq)
                photo_uri = img_b64(canvas.resize((400, 400), Image.LANCZOS), "JPEG", quality=82)
        vcf = vcard(p, links, photo_uri)
        (po / "digital" / f"{slug}.vcf").write_text(vcf)
        data_href = "data:text/vcard;charset=utf-8;base64," + base64.b64encode(vcf.encode()).decode()
        (po / "digital" / "index.html").write_text(digital_html(ctx, p, front_d, back_d, data_href, fonts, W, H, bleed))
        # site copy: the Save button points at the real .vcf file (data: downloads are blocked in some in-app browsers)
        (site / slug).mkdir(parents=True, exist_ok=True)
        (site / slug / "index.html").write_text(digital_html(ctx, p, front_d, back_d, f"{slug}.vcf", fonts, W, H, bleed))
        (site / slug / f"{slug}.vcf").write_text(vcf)
        (po / "manifest.json").write_text(json.dumps(manifest, indent=2))
        built.append({"slug": slug, "name": p["name"], "title": p["title"]})
        print(f"built {slug} ({mode}) -> {po}")

    (site.parent / "_headers").write_text(HEADERS)
    (site / ".htaccess").write_text(HTACCESS)
    (site.parent / "index.html").write_text(
        '<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0;url={e(brand.get("website", "/"))}"><title>{e(brand["name"])}</title></head>'
        f'<body><a href="{e(brand.get("website", "/"))}">{e(brand["name"])}</a></body></html>')
    (out / "manifest.json").write_text(json.dumps({"people": [b["slug"] for b in built]}, indent=2))
    print(f"built {len(built)} card kit(s) -> {out}")


if __name__ == "__main__":
    main()
