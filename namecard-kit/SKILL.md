---
name: namecard-kit
description: Make branded name cards for a whole team from a few details per person (name, title, email, phone, website, optional socials and photo) - print-ready front/back PDFs with bleed, a scan-to-save contact QR card, a phone-first digital card with vCard, a phone wallpaper and a ready-to-upload website folder. Use for business cards, name cards, digital cards, vCards or e-cards for any business.
license: MIT
---

# namecard-kit

One JSON file in, a complete card kit per person out. Works for any business: colours, logo and links come from the config.

Per person, in `output/<person-slug>/`:

- **Print** (`pdf/`, `png/`): front + back for each theme as one-page PDFs at trim + bleed, built from a 600 dpi render so gradients and shadows print as previewed. Plus a spot-gloss / spot-UV mask for the front (black = gloss).
- **Save-contact QR card** (`pdf/<theme>-contact-qr.pdf`): a printable card built around one big QR that adds the contact (name, title, organisation, phone, email, website) with the plain camera on iPhone and Android.
- **Digital card** (`digital/index.html` + `.vcf`): phone-first page with Call / WhatsApp / Email / Website on one row, Save contact, a big scan-to-save QR, links, and the printed card that flips on tap.
- **Previews** (`preview/`): front/back sheets per theme, the QR card sheet, the full digital card, the flipped card and `phone-wallpaper.png` (1170 x 2532, for a lock screen people can show to be scanned).

And for the whole team, `output/site/card/<slug>/` (one folder per person with `index.html` + `.vcf`), plus `_headers` (Netlify / Cloudflare Pages) and `.htaccess` (Apache, cPanel, most WordPress hosts) that keep the cards out of search engines and make `.vcf` files download properly.

## Workflow

1. **Collect details.** Ask only for what is missing. Per person: name, title, email, phone; optional website (defaults to the brand's), alias, WhatsApp (on by default, `false` to hide, or a different number), personal links, and a photo. For the business: name, website, brand colours (primary + secondary are enough; ask for a hex code or pick from their logo), logo files, an optional square mark/icon, team links (Instagram, booking page, shop, map...) and a one-line back-of-card heading. Up to 4 QR codes print on the back (the website first, then links).
2. **Photos are optional.** The design adapts on its own:
   - transparent PNG cut-out -> the person **pops out** of the coloured window (best look). Make one with `python3 scripts/cutout.py photo.jpg photo.png` (needs `rembg`) or any background remover.
   - ordinary photo (JPG/PNG with a background) -> the photo **fills the window**.
   - no photo -> a large **monogram** of their initials fills the window, so the card looks designed that way.
   Force a style with `"photo_style": "popout" | "framed"` on a person or in `design`.
3. **Write `card.config.json`** next to the logo and photos (start from `card.config.example.json`; a full working sample is in `examples/kettlebloom/`). File paths are relative to the config file.
4. **Build:** `pip install segno pypdf pillow && python3 scripts/build.py --config card.config.json --out output`
   (add `--only <slug>` to rebuild one person).
5. **Render:** `npm i playwright && node scripts/render.mjs output` (uses an installed Google Chrome when found; otherwise run `npx playwright install chromium` once).
6. **Check** `output/*/preview/*.png` yourself before handing over. Decode every QR (`pip install zxing-cpp`; read `png/*-back.png` and `png/*-contact-qr.png`): the contact QR must decode to the compact vCard and each back QR to its URL. Fix any text that runs into the window (shorten the title, or use `alias`).
7. **Deliver:** send `pdf/<theme>-front.pdf` + `pdf/<theme>-back.pdf` to the printer (add the spot-gloss mask if they print gloss on matte). Host `output/site/card/` on any static host (see the repo's docs/hosting.md) and share each person's link or put it on an NFC tag. Before hosting, `digital/index.html` still works on its own: open it from a phone or AirDrop it.

## Config reference

| Key | What it does |
| --- | --- |
| `brand.name` | Business name shown on the card (also the wordmark when there is no logo). |
| `brand.contact_org` | Organisation saved into phone contacts (defaults to `brand.name`), e.g. the legal name. |
| `brand.website` | Default website for everyone. |
| `brand.logo_light` / `brand.logo_dark` / `brand.logo` | Logo for dark backgrounds / for light backgrounds / one logo for both. PNG, SVG, JPG or WEBP; any aspect ratio (it keeps its shape). Leave out to print the name as a wordmark. |
| `brand.mark` | Optional square icon: shown on the back, as the window badge and as the saved-contact picture when a person has no photo. |
| `brand.colors` | `primary`, `secondary` (gradient pair), `dark` (night background and QR ink), `light` (paper background). All themes are generated from these. |
| `brand.back_heading` | One line printed above the back QR codes. |
| `brand.fonts` | Optional own fonts: `{"heading": "fonts/X.ttf", "body": ..., "mono": ...}` (otherwise Space Grotesk, Inter and JetBrains Mono, all OFL). |
| `links` | Team links for the back QRs and the digital card: `label`, `url`, optional `icon` (globe, instagram, linkedin, facebook, tiktok, x, youtube, github, whatsapp, calendar, map, shop, link; guessed from the URL when left out). |
| `people[]` | `name`, `title`, `email`, `phone`, optional `website`, `alias`, `tagline`, `photo`, `photo_style`, `links` (replaces team links for that person), `whatsapp` (true/false/number), `whatsapp_text`, `given_name` + `family_name`, `slug`. |
| `design.themes` | Any of `midnight` (dark with glows), `gradient` (brand gradient), `paper` (light, ink-friendly). |
| `design.window_style` | `hud` (rings, ticks and scan line, techy) or `clean` (rings only, calmer). |
| `design.window_label` | Small label in the window, `{n}` = position in the team (default `No. {n}`; `""` hides it). |
| `design.org_in_role` | Add " · Business" after short titles (default true). |
| `print.size` | `sg` 90x54 (default), `us` 3.5x2 in, `eu` 85x55, `jp` 91x55, `au` 90x55, or `trim_mm: [w, h]`. Also `bleed_mm` (2), `safe_mm` (4), `png_dpi` (600). |
| `digital.theme` | Which theme the digital card uses (default: the first theme). |
| `digital.whatsapp` / `digital.whatsapp_text` | WhatsApp button on/off and the pre-filled (unsent) opening message. |
| `digital.contact_photo` | Picture saved with the contact: `auto` (person photo, else brand mark), `brand`, `none` or a file. |

## Rules

- Keep every text element inside the safe area; backgrounds run to the bleed edge. Long names wrap or shrink, long emails shrink to fit; titles over ~30 characters with the business name drop the " · Business" suffix automatically.
- Glossy print: body text stays at 6 pt or more, hairlines at least 0.25 pt; avoid low-contrast text (gloss glare washes it out).
- Output is RGB. Tell the user to ask the printer for a CMYK proof: saturated blues, purples and greens shift in CMYK.
- QR codes: the save-contact QR is a plain vCard 3.0 (CRLF, no photo or socials, error level M, 4-module quiet zone, dark ink on white whatever the theme) so it stays low-density and scans fast. Back QR tiles stay at least 15 mm wide.
- The `.vcf` from Save contact carries the photo and all links; a QR cannot carry a photo.
- Never invent contact details. If something is missing, ask or leave it out.
- To add a theme, add an entry in `make_themes()` in `scripts/build.py`; every colour the templates use is a key there.
