# Putting the digital cards online

`output/site/card/` is a ready-to-upload folder:

```
card/
  _headers         (Netlify, Cloudflare Pages: no indexing, .vcf downloads)
  .htaccess        (Apache, cPanel, most WordPress hosts: same rules)
  maya-lindqvist/
    index.html     (the digital card)
    maya-lindqvist.vcf
  ...
```

Each card is a single self-contained HTML file (fonts and images are inlined), about 1 MB.

## Options

- **Your existing website (cPanel / WordPress / any Apache host):** upload the `card` folder to your site's root (`public_html/card`). The cards are at `https://yourdomain.com/card/<name>/`. They don't touch your WordPress pages or menus.
- **Netlify Drop (free, no account needed to try):** drag the `card` folder onto app.netlify.com/drop.
- **Cloudflare Pages or GitHub Pages:** publish the folder as a static site.

## Share it

- Put the link in your email signature, Instagram bio or WhatsApp Business profile.
- Write the link to an NFC tag or NFC card so a tap on a phone opens it.
- Set `preview/phone-wallpaper.png` as a lock-screen image: people can scan your contact straight off your phone.

## Before hosting

`digital/index.html` already works on its own: AirDrop it, email it or open it from Files. The Save contact button uses an embedded vCard there; on a website it links to the real `.vcf` file, which works better inside in-app browsers (Instagram, LinkedIn, WhatsApp).
