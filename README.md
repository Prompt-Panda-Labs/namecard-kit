# namecard-kit

**Professional name cards for your whole team, printed and on the phone, from one chat with Claude.**

![Team name cards, print + phone, in one go](docs/images/hero.png)

You run a café, a studio, a plumbing business or a one-person consultancy. You need name cards that look like a design agency made them, and a digital card people can save to their phone in one scan. You don't want to fight with design software or pay per card.

`namecard-kit` is a free [Claude skill](https://support.claude.com/en/articles/12512180-use-skills-in-claude). Tell Claude each person's **name, title, email, phone and website** (plus socials and a photo if you have them), give it your brand colours and logo, and it builds:

- **Print-ready PDFs** (front + back, 2 mm bleed, 600 dpi) in three designs, ready for any print shop
- **A scan-to-save QR card**: any iPhone or Android camera adds the contact, no app needed
- **A digital card for your phone**: Call, WhatsApp, Email and Website buttons, Save contact, your links, and the card itself flipping on tap
- **A phone wallpaper** so people can scan your contact straight off your lock screen
- **A website folder** you can upload to your existing site, Netlify or GitHub Pages

[**⬇ Download the skill (namecard-kit.zip)**](dist/namecard-kit.zip) · [See how it works](#how-it-works) · [Try it in 5 minutes](#try-it-in-5-minutes)

---

## See it

### Watch: from a chat message to finished cards

![Chat to cards demo](docs/gifs/how-it-works.gif)

▶ Full-quality video: [how-it-works.mp4](docs/videos/how-it-works.mp4)

### No photo? No problem.

The design adapts to what you have, so every card looks intentional:

![Cut-out photo, ordinary photo, or no photo](docs/images/photo-modes.png)

| You give | The card shows |
| --- | --- |
| A photo with the background removed (PNG) | The person **pops out** of the coloured window |
| An ordinary photo | The photo **fills the window** |
| No photo | A bold **monogram** of their initials, as if it was always meant to be that way |

![Photo modes cycling](docs/gifs/photo-modes.gif)

### Your brand, not ours

Two colours and (optionally) a logo. Everything else, from the three card designs to the phone page, is generated from them. No logo yet? Your business name becomes a clean wordmark.

![The same layout for a coffee shop, a plumber and a florist](docs/gifs/brand-swap.gif)

![Three businesses side by side](docs/images/brand-swap.png)

### Three designs per person

`midnight` (dark with glows), `gradient` (your brand gradient) and `paper` (light, cheapest to print). Pick one for the printer or print a few to see in hand.

![Midnight, gradient and paper themes](docs/images/themes.png)

### Backs that work for your business

Up to four QR codes (your website first, then Instagram, booking page, online shop, Google Maps...), plus a separate scan-to-save contact card.

![Card backs and the save-contact QR card](docs/images/backs.png)

### The digital card

A phone-first page for each person. One row of buttons (Call · WhatsApp · Email · Website), a big **Save my contact** button, a scan-to-save QR for the person standing in front of you, your links and the printed card that flips on tap. WhatsApp opens with a friendly opener already typed ("Hi! I'm enquiring about ..."), never sent until your customer presses send.

| Scroll-through | Flip the card |
| --- | --- |
| ![Digital card scroll-through](docs/gifs/digital-card-demo.gif) | ![Card flip](docs/gifs/card-flip.gif) |

▶ Full-quality video: [digital-card-demo.mp4](docs/videos/digital-card-demo.mp4)

![Phone wallpapers](docs/images/digital-cards.png)

---

## How it works

![How namecard-kit works](docs/images/workflow.png)

```mermaid
flowchart LR
  A[You tell Claude<br/>names, titles, contacts] --> C[card.config.json]
  B[Your brand<br/>colours, logo, links] --> C
  P[Photos, optional] --> C
  C --> D[build.py<br/>HTML + vCard + QR]
  D --> E[render.mjs<br/>Chrome to PNG + PDF]
  E --> F[Print PDFs + spot-gloss masks]
  E --> G[Save-contact QR card]
  E --> H[Digital card + .vcf + wallpaper]
  D --> I[Website folder]
```

1. **You chat.** Claude asks for anything missing, one team member at a time.
2. **Claude writes one config file** for the whole team.
3. **`build.py`** lays out every card as HTML, makes the vCards and QR codes, and the website folder.
4. **`render.mjs`** uses Chrome to turn them into 600 dpi PNGs, print PDFs, previews and phone images.
5. **Claude checks its work**: it looks at the previews and decodes every QR code before handing over.

## Try it in 5 minutes

### In Claude (claude.ai or the desktop app)

1. [Download `namecard-kit.zip`](dist/namecard-kit.zip).
2. Add it as a skill: see [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) (Skills must be turned on, along with code execution).
3. Start a chat and say something like:

> Make name cards for my team at *Your Business*. Brand colours #0F766E and #F59E0B, logo attached.
> Jane Tan, Founder, jane@yourbusiness.com, +65 9123 4567, photo attached.
> Ali Rahman, Operations Lead, ali@yourbusiness.com, +65 9876 5432, no photo.

### In Claude Code

```bash
git clone https://github.com/<owner>/namecard-kit.git
mkdir -p ~/.claude/skills && cp -r namecard-kit/namecard-kit ~/.claude/skills/
```

Then ask Claude Code to make name cards for your team.

### Without Claude (just the scripts)

```bash
cd namecard-kit
pip install segno pypdf pillow
npm i playwright            # uses your installed Chrome; otherwise: npx playwright install chromium
python3 scripts/build.py --config examples/kettlebloom/card.config.json --out output
node scripts/render.mjs output
open output/maya-lindqvist/preview/midnight.png
```

Copy `card.config.example.json`, fill in your details and run the same two commands.

## What you need to provide

| Per person | Required? |
| --- | --- |
| Name, title, email, phone | Yes |
| Website | Uses the business website unless you set one |
| Socials / links (Instagram, LinkedIn, booking page...) | Optional, per person or for the whole team |
| Photo | Optional (cut-out, ordinary photo, or none) |
| WhatsApp | On by default (uses their phone number); can be turned off or set to another number |

| For the business | Required? |
| --- | --- |
| Business name, website | Yes |
| Two brand colours (hex) | Recommended (a default blue/violet is used otherwise) |
| Logo for dark and/or light backgrounds | Optional (falls back to a wordmark) |
| Square icon / mark | Optional |
| One-line message for the back | Optional |

Full config reference: [namecard-kit/SKILL.md](namecard-kit/SKILL.md#config-reference).

## What's in the box

```
namecard-kit/                   <- the skill (this folder is what the zip contains)
  SKILL.md                      instructions Claude follows
  card.config.example.json      a blank config to copy
  scripts/build.py              layout, themes, vCards, QR codes, website folder
  scripts/render.mjs            PNG, PDF, previews, phone images (Chrome via Playwright)
  scripts/fix_pdfs.py           makes PDFs exactly trim + bleed (no white edges)
  scripts/cutout.py             optional: remove a photo's background
  assets/fonts/                 Space Grotesk, Inter, JetBrains Mono (SIL OFL)
  examples/kettlebloom/         full sample: fictional coffee shop, 3 people
  examples/brand-swap/          two more fictional brands (no logo)
examples/sample-output/         what the sample produces (PDFs, previews, digital card)
docs/                           printing and hosting guides, images, GIFs, videos
tools/                          scripts that made the demo assets and media
dist/namecard-kit.zip           the downloadable skill
```

## Details that matter when you hand out cards

- **Print shops accept the files as they are:** exact trim + bleed PDFs, artwork to the edge, no white slivers. See [docs/printing.md](docs/printing.md).
- **Glossy finishes:** a spot-gloss mask is included for "matte card, glossy name" printing.
- **Contacts save properly on iPhone and Android:** vCard 3.0, with the photo and links in the downloadable `.vcf`.
- **Long names and titles fit:** text wraps or shrinks; the business name drops off long titles automatically.
- **Any logo shape:** wide, tall or square logos keep their proportions.
- **Five card sizes:** Singapore/Asia 90x54, US 3.5x2 in, EU 85x55, Japan 91x55, Australia 90x55, or your own.
- **Private by default:** hosted cards include `noindex` so they don't show up in Google. See [docs/hosting.md](docs/hosting.md).

## Ideas for small businesses and solopreneurs

- Print a **save-contact QR card** and stand it by your till or on your market stall.
- Put your digital card link in your **Instagram bio** and **email signature**.
- Write it to an **NFC sticker** on the back of your phone.
- Onboarding someone new? Add one line to the config and rebuild: same look, ready on day one.

## Credits

- Layout ideas and inspiration from the `business-card` skill in [lovstudio/skills](https://github.com/lovstudio/skills) (MIT). Thank you!
- QR codes by [segno](https://github.com/heuer/segno); PDFs tidied with [pypdf](https://github.com/py-pdf/pypdf); rendering by [Playwright](https://playwright.dev).
- Fonts: [Space Grotesk](https://github.com/floriankarsten/space-grotesk), [Inter](https://github.com/rsms/inter), [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), all under the SIL Open Font License 1.1.
- All people, businesses, phone numbers, emails and illustrations in the examples are fictional. Phone numbers use the 555-01xx range reserved for fiction and websites use the reserved `.example` domain.

## License

[MIT](LICENSE). Use it for your business, change it, share it. If it helps you, a ⭐ helps other small businesses find it.
