// Template gallery + "templates tour" frames from tools/make_template_gallery.py output.
// Usage: node tools/make_template_media.mjs <galleryOut> <docsDir> <workDir>
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const [OUT, DOCS, WORK] = process.argv.slice(2).map((p) => path.resolve(p));
fs.mkdirSync(path.join(WORK, 'tpl'), { recursive: true });
fs.mkdirSync(path.join(DOCS, 'images'), { recursive: true });
const img = (p) => 'data:image/png;base64,' + fs.readFileSync(p).toString('base64');
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.resolve('namecard-kit/assets/fonts', f)).toString('base64');
const FONTS = `@font-face{font-family:H;src:url(${font('SpaceGrotesk-Bold.woff2')});font-weight:700}
@font-face{font-family:H;src:url(${font('SpaceGrotesk-Medium.woff2')});font-weight:500}
@font-face{font-family:B;src:url(${font('Inter-Regular.woff2')});font-weight:400}
@font-face{font-family:M;src:url(${font('JetBrainsMono-Bold.woff2')});font-weight:700}`;
const DESK = 'background:radial-gradient(90% 100% at 50% 0%,#232a45,#0b0f1c)';
const TDIR = path.resolve('namecard-kit/templates');
const tpls = fs.readdirSync(TDIR).filter((f) => f.endsWith('.json')).map((f) => JSON.parse(fs.readFileSync(path.join(TDIR, f), 'utf8')));
const groups = [...new Set(tpls.map((t) => t.group))];
tpls.sort((a, b) => groups.indexOf(a.group) - groups.indexOf(b.group));
const shot = (t, side) => {
  const dir = path.join(OUT, t.id); const slug = fs.readdirSync(dir).find((d) => fs.existsSync(path.join(dir, d, 'png')));
  return img(path.join(dir, slug, 'png', `${t.design.themes[0]}-${side}.png`));
};
const browser = await chromium.launch(fs.existsSync('/usr/bin/google-chrome') ? { executablePath: '/usr/bin/google-chrome' } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });

// tour frames: one per template
const pick = ['cafe', 'bubble-tea', 'matcha', 'ice-cream', 'meal-prep', 'bakery', 'fashion', 'cosmetics', 'luxury-consignment', 'nails', 'lashes',
  'hair-salon', 'spa', 'pet-grooming', 'designer-pets', 'tuition', 'swim-school', 'dance', 'bouldering', 'pickleball', 'padel', 'social-mixer', 'real-estate'];
let n = 0;
const intro = `<div style="font:700 15px M;letter-spacing:.2em;color:#94a3b8">NAMECARD-KIT · BUSINESS TEMPLATES</div>
  <div style="font:700 64px/1.02 H;margin-top:18px;letter-spacing:-.02em">${tpls.length} starting points for<br>Singapore small businesses</div>
  <div style="font:400 22px/1.5 B;color:#cbd5e1;margin-top:22px;max-width:900px">Claude asks what kind of business you run, then starts from the matching template:
  colours, card backs, QR codes and the WhatsApp opener. Your own brand kit always wins.</div>`;
const frame = async (html) => {
  await page.setContent(`<html><head><style>${FONTS}body{margin:0;width:1280px;height:720px;overflow:hidden;${DESK};color:#F8FAFC;font-family:B}</style></head><body>${html}</body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(WORK, 'tpl', `f-${String(n++).padStart(3, '0')}.png`) });
};
await frame(`<div style="position:absolute;left:80px;top:150px">${intro}</div>`);
for (const id of pick) {
  const t = tpls.find((x) => x.id === id); const c = t.brand.colors;
  const sw = ['primary', 'secondary', 'dark', 'light'].map((k) => `<i style="display:inline-block;width:34px;height:34px;border-radius:10px;margin-right:8px;background:${c[k]};box-shadow:0 0 0 1px rgba(255,255,255,.2)"></i>`).join('');
  await frame(`<div style="position:absolute;left:70px;top:120px;width:430px">
    <div style="font:700 14px M;letter-spacing:.2em;color:#94a3b8;text-transform:uppercase">${t.group}</div>
    <div style="font:700 46px/1.05 H;margin-top:14px;letter-spacing:-.02em">${t.name}</div>
    <div style="font:500 21px H;color:#cbd5e1;margin-top:14px">${t.mood}</div>
    <div style="margin-top:26px">${sw}</div>
    <div style="font:400 17px/1.5 B;color:#94a3b8;margin-top:24px">Back: “${t.back.heading}”<br>QR: ${t.suggest.qr_and_links.map((q) => q.label).slice(0, 3).join(' · ')}</div>
    <div style="font:700 15px M;color:#F5C58A;margin-top:24px">"template": "${t.id}"</div></div>
    <img src="${shot(t, 'front')}" style="position:absolute;left:560px;top:70px;width:560px;border-radius:12px;box-shadow:0 30px 60px rgba(0,0,0,.55);transform:rotate(-2deg)">
    <img src="${shot(t, 'back')}" style="position:absolute;left:690px;top:380px;width:500px;border-radius:12px;box-shadow:0 30px 60px rgba(0,0,0,.55);transform:rotate(2deg)">`);
}
await frame(`<div style="position:absolute;left:80px;top:170px">
  <div style="font:700 15px M;letter-spacing:.2em;color:#94a3b8">NOT ON THE LIST?</div>
  <div style="font:700 56px/1.05 H;margin-top:18px;letter-spacing:-.02em">Share a reference link,<br>or let Claude research your trade.</div>
  <div style="font:400 22px/1.5 B;color:#cbd5e1;margin-top:22px;max-width:960px">Claude looks at a few businesses like yours, proposes a palette, a card back and the QR codes
  your customers use, and builds from the closest template. You approve the preview before anything is final.</div></div>`);
fs.writeFileSync(path.join(WORK, 'tpl', 'count.txt'), String(n));

// gallery still: every template's front, grouped
const gp = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const cells = tpls.map((t) => `<figure style="margin:0"><img src="${shot(t, 'front')}" style="width:100%;border-radius:8px;display:block;box-shadow:0 14px 30px rgba(0,0,0,.5)">
  <figcaption style="font:700 12px M;letter-spacing:.08em;color:#cbd5e1;margin-top:9px;text-transform:uppercase">${t.name}</figcaption></figure>`).join('');
await gp.setContent(`<html><head><style>${FONTS}body{margin:0;${DESK};color:#F8FAFC;font-family:B;padding:56px 60px 60px}</style></head><body>
  <div style="font:700 15px M;letter-spacing:.2em;color:#94a3b8">NAMECARD-KIT · BUSINESS TEMPLATES</div>
  <div style="font:700 44px H;margin:12px 0 36px">${tpls.length} templates for Singapore small businesses</div>
  <div style="display:grid;grid-template-columns:repeat(6,1fr);gap:28px 22px">${cells}</div></body></html>`);
await gp.evaluate(() => document.fonts.ready);
await gp.screenshot({ path: path.join(DOCS, 'images', 'templates.png'), fullPage: true });
await browser.close();
console.log('template media ->', n, 'frames');
