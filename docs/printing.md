# Printing your cards

Each person's folder has everything a print shop needs.

| File | What it is |
| --- | --- |
| `pdf/<theme>-front.pdf` | Front, one page, trim + 2 mm bleed on every side (94 x 58 mm for the default 90 x 54 mm card). |
| `pdf/<theme>-back.pdf` | Back, same size. |
| `pdf/<theme>-front-spot-gloss-mask.pdf` | Optional spot-gloss / spot-UV layer: 100% black = gloss (name and pop-out figure). |
| `pdf/<theme>-front-emboss-mask.pdf` | Optional emboss / raised-print layer: 100% black = raised (the gradient window and the figure in it). Ask the printer for a blind or registered emboss die from this file. |
| `pdf/<theme>-contact-qr.pdf` | Optional extra card with one big scan-to-save QR (handy as a counter card or a sticker). |
| `png/*.png` | The same artwork as 600 dpi PNGs, with and without bleed. |

## What to tell the printer

- **Size:** the trim size from your config (default 90 x 54 mm, Singapore / Asia standard; `us`, `eu`, `jp` and `au` sizes are built in).
- **Bleed:** 2 mm on every side is already in the PDF. No crop marks are added, because most online printers ask for none.
- **Colour:** files are RGB. Ask for a **CMYK proof**: saturated blues, purples and bright greens shift in CMYK.
- **Paper:** 350 gsm or heavier. Matte with spot gloss looks premium, and an emboss on the gradient window makes the person stand out to the touch; the `paper` theme is the most ink-friendly.
- **Double-sided:** front PDF = side 1, back PDF = side 2.

## Before you send

- Open `preview/<theme>.png` and check every name, title, phone and email.
- Scan each QR on screen with your phone's camera: the back QRs open your links, the contact QR offers "Add contact".
- If a name or title is very long, use a shorter title or set an `alias`; the layout shrinks long text, but shorter reads better.
