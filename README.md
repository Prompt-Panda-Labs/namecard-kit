# namecard-kit

**Professional name cards for your whole team, printed and on the phone, from one chat with Claude.**

![Team name cards, print + phone, in one go](docs/images/hero.png)

You run a café, a bubble tea or matcha bar, a nail or lash studio, a hair salon, a spa, a gym, a padel or pickleball club, a tuition centre, a swim school, a pet groomer, a boutique, a luxury consignment store, a renovation firm, a property agency or a one-person consultancy. You need name cards that look like a design agency made them, and a digital card people can save to their phone in one scan. You don't want to fight with design software or pay per card.

`namecard-kit` is a free [Claude skill] with **44 ready-made templates for popular Singapore small businesses** ([see them all](docs/templates.md)). Its first question is what kind of business you run. If yours isn't listed, Claude asks for a reference link or researches businesses like yours. It(https://support.claude.com/en/articles/12512180-use-skills-in-claude). interviews you like a designer would (what's your business? one- or two-sided? what goes on the front and back? your brand kit, any style references?), shows you the design for sign-off, then delivers three things for every person on your team:

1. **Printable name cards** in your brand: print-ready PDFs (2 mm bleed, 600 dpi) in three themes built from your brand kit, one- or two-sided, with optional QR codes on the front.
2. **A digital name card to carry around**: phone wallpapers sized for iPhone and Android, plus a scan-to-save QR card. Anyone's camera, on iPhone or Android, adds you to their contacts. No app needed.
3. **A live digital card** hosted where you want (your company domain, Netlify, GitHub Pages...): WhatsApp, Call, Email and Website buttons, Save contact, a scan-to-save QR and the socials you choose (LinkedIn, Instagram, YouTube, TikTok...).

Files are saved where you want them: Google Drive, your Downloads folder, or both.

[**⬇ Download the skill (namecard-kit.zip)**](dist/namecard-kit.zip) · [See how it works](#how-it-works) · [Try it in 5 minutes](#try-it-in-5-minutes)

---

## See it

### Watch: from a chat message to finished cards

![Chat to cards demo](docs/gifs/how-it-works.gif)

▶ Full-quality video: [how-it-works.mp4](docs/videos/how-it-works.mp4)

### Built for your industry, whatever it is

![44 business templates](docs/images/templates.png)

Claude's first question is **"What kind of business is it?"**. Then:

1. **Your trade is on the list** (44 templates across food & drink, retail, pets, beauty, fitness, education, events, home services and professional services): Claude starts from that template. It sets colours, theme order, the back of the card (heading, services, hours), the QR codes your customers expect (menu, booking, shop, Maps) and a WhatsApp opener that suits your trade. Your own brand kit always wins.
2. **It's close** ("durian delivery", "kids' coding class"): Claude suggests the nearest one or two templates and you pick.
3. **It's something new**: Claude asks you to either share 1-3 reference links (your Instagram, your website, or businesses whose look you like), or let it research businesses like yours. It comes back with a short style brief (palette, mood, card back, QR codes) for you to approve before it builds anything. It never copies another business's logo or artwork.

![Templates tour](docs/gifs/templates-tour.gif)

▶ Full-quality video: [templates-tour.mp4](docs/videos/templates-tour.mp4) · Every template with its front and back: [docs/templates.md](docs/templates.md)

| Group | Templates |
| --- | --- |
| Food & drink | Café, bakery, mini mart, bubble tea, matcha bar, açaí bowls, ice cream & gelato, healthy meal prep / protein delivery, fast food, hawker & zi char, catering |
| Retail | Fashion boutique, cosmetics & skincare, luxury pre-loved consignment, florist, phone & gadget repair |
| Pets | Pet grooming, pet accessories & supplies, boarding / training / daycare, designer pets & breeders |
| Beauty & wellness | Nail salon, lash & brow studio, hair salon / barber, spa & massage, aesthetics clinic, TCM / physio |
| Fitness & sport | Gym / personal trainer, yoga & pilates, bouldering, pickleball, padel |
| Education | Tuition & enrichment, swimming school, dance studio, music & art school |
| Events | Social mixers, wedding & event planners, photography |
| Home & professional services | Renovation & interior design, aircon & home services, cleaning & laundry, car detailing, property agents, consultants & freelancers |

### No photo? No problem.

The design adapts to what you have, so every card looks intentional:

![Cut-out photo, ordinary photo, or no photo](docs/images/photo-modes.png)

| You give | The card shows |
| --- | --- |
| A photo with the background removed (PNG) | The person **pops out** of the coloured window |
| An ordinary photo | The photo **fills the window** |
| No photo | A bold **monogram** of their initials, as if it was always meant to be that way |

![Photo modes cycling](docs/gifs/photo-modes.gif)

### Made for Singapore (and anywhere else)

The walkthrough demo uses one fictional business, a Singapore kopi roastery called Kopi Kettle Roasters, so you can follow one team from start to finish. The same steps work for any of the 44 templates above. The demo shows +65 numbers, a 90 x 54 mm card (the local standard), opening hours and a unit number on the back, and a WhatsApp button that opens a chat with a friendly opener already typed. US, EU, Japan and Australia sizes are built in too.

### Your brand, not ours

Two colours and (optionally) a logo. Everything else, from the three card designs to the phone page, is generated from them. No logo yet? Your business name becomes a clean wordmark.

![The same layout for a kopi roastery, an aircon service and a florist](docs/gifs/brand-swap.gif)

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

## How the conversation goes

```mermaid
flowchart TD
  BT[What kind of business is it?] -->|on the list| TP[Start from that template]
  BT -->|not on the list| RF[Share reference links, or let Claude research your trade]
  RF --> TP
  TP --> S[One-sided or two-sided?] --> P[Each person: name, title, email, phone, WhatsApp?, photo optional]
  P --> F[Front extras: website, address, QR codes on the front?]
  F --> B[Back: tagline, QR codes, services, hours, or just the logo]
  B --> K[Brand kit: logo, colours, fonts, card size]
  K --> R[Style references? images, PDFs, links to documents]
  R --> SO[Socials for the live card: LinkedIn, Instagram, YouTube, TikTok...]
  SO --> H[Hosting: company domain, Netlify, GitHub Pages]
  H --> SV[Save to: Google Drive, Downloads, or both]
  SV --> PV[Preview the design]
  PV -->|changes| PV
  PV -->|you're happy| D[Final files: print PDFs, wallpapers + QR card, live card, zips]
```

Claude only asks for what it doesn't already know, and nothing final is generated until you've approved the preview.

### One-sided or two-sided, your call

![One-sided card with front QR codes, a services back, a QR back](docs/images/card-options.png)

## How it works

![How namecard-kit works](docs/images/workflow.png)

```mermaid
flowchart LR
  A[You tell Claude<br/>names, titles, contacts] --> C[card.config.json]
  B[Your brand<br/>colours, logo, links] --> C
  P[Photos, optional] --> C
  C --> D[build.py<br/>HTML + vCard + QR]
  D --> E[render.mjs<br/>Chrome to PNG + PDF]
  E --> F[Print PDFs + gloss and emboss masks]
  E --> G[Save-contact QR card]
  E --> H[Digital card + .vcf + wallpaper]
  D --> I[Website folder]
```

1. **You chat.** Claude asks for anything missing, one team member at a time.
2. **Claude writes one config file** for the whole team.
3. **`build.py`** lays out every card as HTML, makes the vCards and QR codes, and the website folder.
4. **`render.mjs`** uses Chrome to turn them into 600 dpi PNGs, print PDFs, previews and phone images.
5. **Claude checks its work**: it looks at the previews and decodes every QR code, then shows you a preview to approve.
6. **`package.py`** zips everything per person for Google Drive or your Downloads folder.

## Try it in 5 minutes

### In Claude (claude.ai or the desktop app)

1. [Download `namecard-kit.zip`](dist/namecard-kit.zip).
2. Add it as a skill: see [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) (Skills must be turned on, along with code execution).
3. Start a chat and say something like:

> Make name cards for my team at our bubble tea shop. Brand kit attached.

> I run a nail studio and need cards for me and two artists.

> We're a pickleball club. Cards for our three coaches, with a court booking QR on the back.

Claude takes it from there: it confirms your type of business and picks a template (or asks for a reference link, or offers to research your trade), asks whether the card is one- or two-sided, collects each person's details, checks what you want on the front and back, looks at your brand kit and any style references, asks which socials to show, where to host the live card and where to save the files, and shows you a preview before making the final files.

### In Claude Code

```bash
git clone https://github.com/Prompt-Panda-Labs/namecard-kit.git
mkdir -p ~/.claude/skills && cp -r namecard-kit/namecard-kit ~/.claude/skills/
```

Then ask Claude Code to make name cards for your team.

### Without Claude (just the scripts)

```bash
cd namecard-kit
pip install segno pypdf pillow
npm i playwright            # uses your installed Chrome; otherwise: npx playwright install chromium
python3 scripts/build.py --config examples/sg-coffee/card.config.json --out output
node scripts/render.mjs output --preview     # quick look
node scripts/render.mjs output               # final print files
python3 scripts/package.py output            # zips in output/downloads/
open output/lim-jia-hui/preview/midnight.png
```

Copy `card.config.example.json`, fill in your details and run the same two commands. To start from a business template, add one line, for example `"template": "bubble-tea"` (ids are in [namecard-kit/templates/INDEX.md](namecard-kit/templates/INDEX.md)).

## What you need to provide

| The card | |
| --- | --- |
| Your type of business | Claude asks first and picks a template (or asks for references / researches it) |
| One-sided or two-sided | Yes |
| Front extras (website, address, QR codes) | Optional |
| Back content (tagline, QR codes, services, hours, logo only) | Two-sided cards |
| Style references (images, PDFs, links) | Optional; Claude emulates them |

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
  templates/                    44 business templates + INDEX.md (colours, card backs, QR ideas)
  scripts/build.py              layout, themes, vCards, QR codes, website folder
  scripts/render.mjs            PNG, PDF, previews, phone images (Chrome via Playwright)
  scripts/fix_pdfs.py           makes PDFs exactly trim + bleed (no white edges)
  scripts/cutout.py             optional: remove a photo's background
  scripts/package.py            zips per person + website folder, optional copy to Downloads
  assets/fonts/                 Space Grotesk, Inter, JetBrains Mono (SIL OFL)
  examples/sg-coffee/           full sample: fictional Singapore coffee roastery, 3 people
  examples/brand-swap/          a Singapore aircon service and florist: one-sided card, logo-led back, no logo
examples/sample-output/         what the sample produces (PDFs, previews, digital card)
docs/                           printing and hosting guides, images, GIFs, videos
tools/                          scripts that made the demo assets and media
dist/namecard-kit.zip           the downloadable skill
```

## Details that matter when you hand out cards

- **Print shops accept the files as they are:** exact trim + bleed PDFs, artwork to the edge, no white slivers. See [docs/printing.md](docs/printing.md).
- **Glossy finishes:** a spot-gloss mask is included for "matte card, glossy name" printing.
- **Embossing:** the person stands on a smooth brand gradient (no fine lines that get lost in print), and an emboss mask is included so the printer can raise the gradient window and figure.
- **Contacts save properly on iPhone and Android:** vCard 3.0, with the photo and links in the downloadable `.vcf`.
- **Long names and titles fit:** text wraps or shrinks; the business name drops off long titles automatically.
- **Any logo shape:** wide, tall or square logos keep their proportions.
- **Fits every phone:** wallpapers at 1170 x 2532 (iPhone) and 1080 x 2400 (Android); the live card is built for phone screens first.
- **Five card sizes:** Singapore/Asia 90x54, US 3.5x2 in, EU 85x55, Japan 91x55, Australia 90x55, or your own.
- **Private by default:** hosted cards include `noindex` so they don't show up in Google. See [docs/hosting.md](docs/hosting.md).

## Ideas for small businesses and solopreneurs

- Print a **save-contact QR card** and stand it by your till, your kopi counter or your pasar malam stall.
- Put your digital card link in your **Instagram bio** and **email signature**.
- Write it to an **NFC sticker** on the back of your phone.
- Onboarding someone new? Add one line to the config and rebuild: same look, ready on day one.

## Credits

- Layout ideas and inspiration from the `business-card` skill in [lovstudio/skills](https://github.com/lovstudio/skills) (MIT). Thank you!
- QR codes by [segno](https://github.com/heuer/segno); PDFs tidied with [pypdf](https://github.com/py-pdf/pypdf); rendering by [Playwright](https://playwright.dev).
- Fonts: [Space Grotesk](https://github.com/floriankarsten/space-grotesk), [Inter](https://github.com/rsms/inter), [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), all under the SIL Open Font License 1.1.
- The demos are set in Singapore: **Kopi Kettle Roasters** (a small-batch kopi roastery and café), **Breezeway Aircon** and **Orchid Lane Florist**. The 44 template samples are fictional too. All people, businesses, addresses, phone numbers, emails and illustrations are fictional; the +65 numbers are made up for the demo and must not be dialled, and the websites use the reserved `.example` domain.

## License

[MIT](LICENSE). Use it for your business, change it, share it. If it helps you, a ⭐ helps other small businesses find it.
