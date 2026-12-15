---
name: namecard-kit
description: Create name cards for a business owner's team in their own brand - printable cards (one- or two-sided, several themes from their brand kit), a phone-sized digital card people can scan to save the contact on iPhone and Android, and a live digital card with WhatsApp, call, email, website, save-contact and social buttons hosted where they choose. Use for business cards, name cards, digital cards, vCards or e-cards.
license: MIT
---

# namecard-kit

Works for any small business: cafés, bakeries, bubble tea and matcha bars, salons, nail and lash studios, spas, gyms, padel and pickleball clubs, swim and tuition schools, pet groomers and breeders, boutiques, luxury consignment, property agents, contractors, freelancers and more. `templates/` holds 44 starting points for popular Singapore small-business categories (`templates/INDEX.md`).

Builds three deliverables per person, in the user's brand:

1. **Printable name cards**: one-sided or front + back, in three themes generated from the brand kit (`midnight`, `gradient`, `paper`), as print-ready PDFs (trim + 2 mm bleed, 600 dpi), PNGs and an optional spot-gloss mask.
2. **Digital name card to carry around**: phone wallpapers (iPhone 1170 x 2532, Android 1080 x 2400) and a printable save-contact QR card. The QR holds a vCard 3.0, which the plain camera on iPhone and Android offers to add to Contacts.
3. **Live digital card**: a phone-first web page with WhatsApp (chat opens with a pre-filled, unsent message), Call, Email and Website buttons, a Save contact button (.vcf), a scan-to-save QR, the chosen social links and the printed card that flips on tap. Hosted where the user chooses.

## Conversation flow

Ask in this order. Group questions into short messages (use AskUserQuestion or a numbered list where available), ask only for what you don't already have, and repeat the answers back in one line before moving on. Never invent contact details.

0. **Business type.** First ask: "What kind of business is this?" (e.g. café, bubble tea, nail salon, tuition centre, pet grooming, padel club). Match the answer against `templates/INDEX.md` (names and keywords; read the matching `templates/<id>.json`).
   - **Match:** say which template you'll start from (name, mood, palette in words) and set `"template": "<id>"` in the config. It fills in colours, theme order, the back heading and lines and the WhatsApp opener; anything the owner gives you later (their own brand colours, their own back text) wins. Use its `suggest` block to offer QR codes, links and job titles in steps 3, 4 and 7, and follow its `tips`.
   - **Close but not exact** (e.g. "durian delivery" -> `fast-food` or `ice-cream`): suggest the nearest one or two templates and let them pick.
   - **No match** (a business you have no template or context for): don't guess the style. Ask them to choose:
     a) share 1-3 reference links: their own website or socials, or businesses in the same trade whose look they like; or
     b) let you research it: with their OK, search the web for that kind of business (in their city), look at a handful of real examples, and come back with a short style brief: 2-3 palette options as hex, mood words, theme order, a back heading and lines, and the QR codes and socials that trade relies on. Don't copy any one business's logo, name or artwork; take only general style cues.
     Then use the closest template (or `consultant`) as the base and override `brand.colors`, `design.themes` and `back` from the brief, and confirm it with them.
1. **Sides.** "Is this a two-sided card (front and back) or a one-sided card?" -> `print.sides`: `double` | `single`.
2. **The people.** For each employee: full name as it should be printed, job title, email, phone number with country code. Ask if the number takes WhatsApp (if not, the WhatsApp button is hidden). Optional: a photo (see "Photos" below) and a nickname/alias.
3. **Front of the card.** Check what else goes on the front: the website (default yes), extra lines such as an address or licence number (`front.extra`), and whether any QR codes should be printed on the front (`front.qr`, up to 2), e.g. "save my contact", the live digital card, the website, a menu or booking link. On one-sided cards suggest a save-contact QR on the front (it is added by default unless they say no).
4. **Back of the card** (two-sided only). Ask what they want there. Options to offer: a line about the business (`back.heading`), up to 4 QR codes (website, socials, booking, shop, map, save-contact), a few text lines such as services, opening hours or an address (`back.lines`), or a logo-led back with no QR codes (`back.qr: []`).
5. **Brand kit.** Logo files (a version for dark and for light backgrounds if they have them, any shape), an optional square icon/mark, brand colours (at least primary + secondary as hex; if they only have a logo, read the colours from it and confirm), fonts if they have brand font files, card size/country (default Singapore 90 x 54 mm; `us`, `eu`, `jp`, `au` or custom), and a one-line tagline.
6. **Style references (optional).** Ask whether they want to share style references: attached images or PDFs, existing cards, brand guidelines, or links to documents or websites. Study them and emulate the style as closely as the template allows, then say which settings you chose and why:
   - colours -> `brand.colors` (primary, secondary, dark, light); typography -> `brand.fonts` (if they supply files) and theme choice
   - calm, minimal or corporate -> `paper` theme first; techy, bold or nightlife -> `midnight` first; colourful or playful -> `gradient` first
   - the stage behind the person is always a smooth brand gradient (no target rings or HUD graphics); set `brand.colors.accent` to choose its warm corner glow
   - order of `design.themes` = order of preference; drop themes that clash with the references
   If a reference needs something the template can't do (e.g. a vertical card or a foil pattern), say so plainly and offer the closest option.
7. **Socials for the live card.** Ask which to include: LinkedIn (personal or company), Instagram, YouTube, TikTok, Facebook, X, booking link, online shop, Google Maps. Include only the ones they pick (`links`, or per-person `links`).
8. **Hosting the live card.** Ask where it should live:
   - their company domain (e.g. `https://theirdomain.com/card/<name>/`): upload `output/site/card/` to the site root (cPanel/WordPress/Apache use the included `.htaccess`)
   - Netlify: drag `output/site/` onto Netlify Drop, or `npx netlify-cli deploy --dir output/site --prod` if they have an account
   - GitHub Pages or Cloudflare Pages: publish `output/site/`
   Set `digital.base_url` to the folder URL that will hold the cards (e.g. `https://theirdomain.com/card`) so QR codes can point at the live card (`"url": "card"`). Only publish or upload yourself if you have the access and they confirm; otherwise give them the folder and the steps.
9. **Where to save the files.** Google Drive, their computer's Downloads folder, or both? Note the Drive folder name if they have one.
10. **Design sign-off.** Build and render in preview mode (below), show the previews (each theme's front/back, the digital card and the wallpaper) and ask: "Are you happy with this design?" Apply changes and show again until they say yes. Only then render the final assets and deliver.

## Photos

Optional. The front adapts so it never looks like something is missing:

- transparent PNG cut-out -> the person pops out of the coloured window. Make one with `python3 scripts/cutout.py photo.jpg photo.png` (needs `rembg`) or any background remover; check it on a dark background.
- ordinary photo -> the photo fills the window.
- no photo -> a large monogram of their initials fills the window.
Force a style with `"photo_style": "popout" | "framed"`.

## Build steps

```bash
pip install segno pypdf pillow zxing-cpp
npm i playwright                    # uses installed Google Chrome; otherwise: npx playwright install chromium
python3 scripts/build.py --config card.config.json --out output       # add --only <slug> for one person
node scripts/render.mjs output --preview                               # quick previews for sign-off (no print files)
node scripts/render.mjs output                                         # final: PDFs, 600 dpi PNGs, masks, wallpapers
python3 scripts/package.py output [--copy-to ~/Downloads/namecards]    # zips for download
```

Write `card.config.json` next to the logo and photos (paths are relative to it). Start from `card.config.example.json`; a full working sample is `examples/sg-coffee/` (two-sided, a Singapore coffee roastery), and `examples/brand-swap/` has a one-sided card with front QR codes and a logo-led back.

**Check before showing anything:** look at every `output/*/preview/*.png`; nothing may run into the window or past the safe area (shorten a title or use an alias if needed). Decode every QR with `zxingcpp.read_barcodes` on `png/*-front.png`, `png/*-back.png` and `png/*-contact-qr.png`: each must decode to its URL or to the compact vCard.

## Delivering

Per person in `output/<slug>/`:

| Deliverable | Files |
| --- | --- |
| Printable cards | `pdf/<theme>-front.pdf` (+ `-back.pdf` when two-sided), `pdf/<theme>-front-spot-gloss-mask.pdf`, `pdf/<theme>-front-emboss-mask.pdf`, `png/` |
| Digital card to carry | `preview/wallpaper-iphone.png`, `preview/wallpaper-android.png`, `pdf/<theme>-contact-qr.pdf` |
| Live digital card | `digital/index.html` + `<slug>.vcf` (works offline), and the hosting copy in `output/site/card/<slug>/` |

`output/downloads/` (from `package.py`) has one zip per person, `team-website.zip` and `team-all.zip`.

- **Google Drive:** create or reuse the folder they named, one subfolder per person, and upload the PDFs, wallpapers, `.vcf` and `digital/index.html` (keep file types; don't convert). Per-person zips are often 15-25 MB because of the 600 dpi PNGs, so upload individual files when a connector has a per-file size limit.
- **Downloads folder:** if you can reach their computer, copy `output/downloads/` there (`--copy-to`); otherwise attach the zips for them to download.
- Tell them: send `<theme>-front.pdf` (+ `-back.pdf`) to the printer and ask for a CMYK proof (files are RGB); add the spot-gloss mask only for gloss-on-matte printing and the emboss mask only if they want the gradient window raised; set the wallpaper as a lock screen so people can scan it; put the live card link in their email signature or on an NFC tag.

## Config reference

| Key | What it does |
| --- | --- |
| `brand.name`, `brand.website` | Business name (also the wordmark when there is no logo) and default website. |
| `brand.contact_org` | Organisation saved into phone contacts (defaults to `brand.name`). |
| `brand.logo_light` / `brand.logo_dark` / `brand.logo` | Logo for dark / light backgrounds, or one for both. Any aspect ratio. Leave out for a wordmark. |
| `brand.mark` | Optional square icon: back heading, window badge, saved-contact picture when there's no photo. |
| `brand.colors` | `primary`, `secondary` (gradient pair), `dark` (night background, QR ink), `light` (paper background). |
| `brand.fonts` | Optional font files: `{"heading": ..., "body": ..., "mono": ...}`. Default Space Grotesk, Inter, JetBrains Mono (OFL). |
| `links` | Team links for the back QRs and the live card: `label`, `url`, optional `icon` (globe, instagram, linkedin, facebook, tiktok, x, youtube, github, whatsapp, calendar, map, shop, link; guessed from the URL when left out). |
| `people[]` | `name`, `title`, `email`, `phone`; optional `website`, `alias`, `tagline`, `photo`, `photo_style`, `links`, `whatsapp` (true / false / other number), `whatsapp_text`, `given_name` + `family_name`, `slug`, and per-person `front` / `back` overrides. |
| `print.sides` | `double` (default) or `single`. |
| `print.size` | `sg` 90x54 (default), `us` 3.5x2 in, `eu` 85x55, `jp` 91x55, `au` 90x55, or `trim_mm: [w, h]`; `bleed_mm` (2), `safe_mm` (4), `png_dpi` (600). |
| `front.show_website` | Print the website on the front (default true). |
| `front.extra` | Extra front lines: `[{"icon": "map", "text": "7 Garden Row"}]`. |
| `front.qr` | Up to 2 QR codes on the front. Each `{"label", "url"}`; `url` may be a link or `contact` (vCard), `card` (live card, needs `digital.base_url`) or `website`. One-sided cards default to `[{"url": "contact"}]`. |
| `back.heading`, `back.lines` | Heading line and extra text lines (services, hours, address). |
| `back.qr` | Up to 4 QR codes (same forms as `front.qr`). Default: website + `links`. `[]` = logo-led back. |
| `back.show_website` | Website footer on the back (default true). |
| `template` | Business template id from `templates/INDEX.md` (e.g. `bubble-tea`, `nails`, `tuition`). Fills in colours, theme order, back text and the WhatsApp opener; the config's own values win. |
| `design.themes` | Order of preference of `midnight`, `gradient`, `paper`. |
| `brand.colors.accent` | Optional glow colour in the corner of the gradient stage (default: secondary mixed with a warm pink). |
| `design.grid` | Faint background grid on the card on/off (default off). |
| `design.window_label` | Optional small label in the gradient window, `{n}` = team position (default none). |
| `design.org_in_role` | Add " · Business" after short titles (default true). |
| `digital.theme` | Theme of the live card (default: first theme). |
| `digital.base_url` | Where the live cards will be hosted, e.g. `https://theirdomain.com/card`. |
| `digital.whatsapp`, `digital.whatsapp_text` | WhatsApp button on/off and its pre-filled, unsent message. |
| `digital.contact_photo` | Picture in the saved contact: `auto` (photo, else brand mark), `brand`, `none` or a file. |

## Rules

- Text stays inside the safe area; backgrounds run to the bleed edge. Long names wrap or shrink, long emails shrink, and long titles drop the " · Business" suffix.
- Glossy print: body text 6 pt or more, hairlines at least 0.25 pt, no faint low-contrast text.
- Output is RGB: always tell the user to ask the printer for a CMYK proof.
- Save-contact QR: plain vCard 3.0 (CRLF, no photo or socials, error level M, 4-module quiet zone, dark on white whatever the theme). Back QR tiles stay at least 15 mm wide. The `.vcf` from the Save contact button carries the photo and links; a QR can't.
- The live cards carry `noindex`; don't submit them to search engines.
- Employee photos and phone numbers are personal data: save them only where the user said to.
- To add a theme, add an entry in `make_themes()` in `scripts/build.py`; every colour the templates use is a key there.
