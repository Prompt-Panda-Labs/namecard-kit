# Putting the digital cards online

`output/site/` is a ready-to-upload folder:

```
site/
  _headers           (Netlify, Cloudflare Pages: no indexing, .vcf downloads)
  index.html         (redirects to your main website)
  card/
    .htaccess        (Apache, cPanel, most WordPress hosts: same rules)
    maya-lindqvist/
      index.html     (the live digital card)
      maya-lindqvist.vcf
    ...
```

Tell Claude where it will live before building, and it sets `digital.base_url` (for example `https://yourdomain.com/card`) so QR codes can point at the live card.

Each card is a single self-contained HTML file (fonts and images are inlined), about 1 MB.

## Options

- **Your company domain (cPanel / WordPress / any Apache host):** upload the `card` folder to your site's root (`public_html/card`). The cards are at `https://yourdomain.com/card/<name>/`. They don't touch your WordPress pages or menus.
- **Netlify:** drag the `site` folder onto app.netlify.com/drop, or run `npx netlify-cli deploy --dir output/site --prod`. Cards are at `https://<your-site>.netlify.app/card/<name>/` (or your own domain once connected).
- **Cloudflare Pages or GitHub Pages:** publish the `site` folder as a static site.

## Share it

- Put the link in your email signature, Instagram bio or WhatsApp Business profile.
- Write the link to an NFC tag or NFC card so a tap on a phone opens it.
- Set `preview/wallpaper-iphone.png` or `preview/wallpaper-android.png` as a lock-screen image: people can scan your contact straight off your phone.

## Before hosting

`digital/index.html` already works on its own: AirDrop it, email it or open it from Files. The Save contact button uses an embedded vCard there; on a website it links to the real `.vcf` file, which works better inside in-app browsers (Instagram, LinkedIn, WhatsApp).
