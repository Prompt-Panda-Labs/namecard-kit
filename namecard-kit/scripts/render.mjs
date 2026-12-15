// Render every built card kit: 600 dpi PNGs, print-ready PDFs (trim + bleed), spot-gloss and emboss masks,
// preview sheets, phone screenshots and a phone wallpaper.
// Usage: node scripts/render.mjs [outputDir] [--preview]   Needs: npm i playwright  (uses local Chrome if present)
// --preview: quick design check (150 dpi previews + digital card screenshots, no print files) to show before the final render.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const args = process.argv.slice(2);
const PREVIEW = args.includes('--preview');
const root = path.resolve(args.find((a) => !a.startsWith('--')) || 'output');
const here = path.dirname(fileURLToPath(import.meta.url));
const people = JSON.parse(fs.readFileSync(path.join(root, 'manifest.json'), 'utf8')).people;
const exe = ['/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'].find((p) => fs.existsSync(p));
const browser = await chromium.launch(exe ? { executablePath: exe } : {});

// Spot-UV / spot-gloss mask: 100% black = gloss, white = none. Name, alias and the pop-out figure.
const MASK_CSS = `.card *{visibility:hidden}
  .card{background:#fff!important}
  .name,.alias,.popout{visibility:visible!important}
  .name{color:#000!important}
  .alias{background:none!important;-webkit-text-fill-color:#000!important;color:#000!important}
  .popout{filter:brightness(0)!important}`;
// Emboss / raised-print mask: 100% black = raised. The gradient window behind the person plus the pop-out figure.
const EMBOSS_CSS = `.card *{visibility:hidden}
  .card{background:#fff!important}
  .cwin,.cwin *,.popout{visibility:visible!important}
  .cwin,.popout{filter:brightness(0)!important}`;
const DESK = 'background:radial-gradient(80% 90% at 50% 0%,#1b2340,#0b0f1c);font-family:sans-serif';
const cap = 'color:#94a3b8;font:13px monospace;margin-top:14px;letter-spacing:.15em';

for (const slug of people) {
  const out = path.join(root, slug);
  const m = JSON.parse(fs.readFileSync(path.join(out, 'manifest.json'), 'utf8'));
  const [W, H] = m.trim_mm, b = m.bleed_mm;
  const mm2px = (mm) => (mm * 96) / 25.4;
  const dpi = PREVIEW ? 150 : m.dpi;
  const scale = dpi / 96;
  const double = m.sides !== 'single';
  // 2 device px inside the card's fractional edge so no page background or anti-aliased edge row is captured
  const devW = Math.floor(((W + 2 * b) * dpi) / 25.4) - 2, devH = Math.floor(((H + 2 * b) * dpi) / 25.4) - 2;
  for (const d of ['png', 'pdf', 'preview']) fs.mkdirSync(path.join(out, d), { recursive: true });

  const ctx = await browser.newContext({ viewport: { width: Math.ceil(mm2px(W + 2 * b)), height: Math.ceil(mm2px(H + 2 * b)) }, deviceScaleFactor: scale });
  const page = await ctx.newPage();
  const bp = mm2px(b);
  const shots = [];
  for (const t of m.themes) {
    for (const side of ['front', 'back', 'contact-qr']) {
      const f = path.join(out, 'print', `${t}-${side}.html`);
      if (!fs.existsSync(f)) continue;
      await page.goto(pathToFileURL(f).href);
      await page.evaluate(() => document.fonts.ready);
      const box = await page.locator('.card').boundingBox();
      const full = { x: box.x, y: box.y, width: devW / scale, height: devH / scale };
      const bleedPng = path.join(out, 'png', `${t}-${side}-bleed.png`);
      await page.screenshot({ path: bleedPng, clip: full });
      await page.screenshot({ path: path.join(out, 'png', `${t}-${side}.png`),
        clip: { x: box.x + bp, y: box.y + bp, width: box.width - 2 * bp, height: box.height - 2 * bp } });
      shots.push([`${t}-${side}`, bleedPng]);
      if (side === 'front' && !PREVIEW) {
        await page.addStyleTag({ content: MASK_CSS });
        const maskPng = path.join(out, 'png', `${t}-front-spot-gloss-mask.png`);
        await page.screenshot({ path: maskPng, clip: full });
        shots.push([`${t}-front-spot-gloss-mask`, maskPng]);
        await page.reload();
        await page.evaluate(() => document.fonts.ready);
        await page.addStyleTag({ content: EMBOSS_CSS });
        const embPng = path.join(out, 'png', `${t}-front-emboss-mask.png`);
        await page.screenshot({ path: embPng, clip: full });
        shots.push([`${t}-front-emboss-mask`, embPng]);
      }
    }
  }
  await ctx.close();

  // Print PDFs: one page at trim + bleed built from the 600 dpi render (gradients, shadows and blends print as previewed).
  const pagePxW = Math.ceil(mm2px(W + 2 * b)), pagePxH = Math.ceil(mm2px(H + 2 * b));
  if (!PREVIEW) {
  const pctx0 = await browser.newContext();
  const pdfPage = await pctx0.newPage();
  for (const [name, png] of shots) {
    const data = fs.readFileSync(png).toString('base64');
    await pdfPage.setContent(`<html><body style="margin:0;overflow:hidden"><img src="data:image/png;base64,${data}" style="position:fixed;left:0;top:0;width:${pagePxW}px;height:${pagePxH}px;display:block"></body></html>`);
    await pdfPage.pdf({ path: path.join(out, 'pdf', `${name}.pdf`), width: `${pagePxW}px`, height: `${pagePxH}px`,
      printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
  }
  await pctx0.close();
  execFileSync('python3', [path.join(here, 'fix_pdfs.py'), out], { stdio: 'inherit' });
  }

  // Preview sheets: front + back per theme, and every save-contact QR card on one sheet
  const pctx = await browser.newContext({ viewport: { width: 1600, height: 560 }, deviceScaleFactor: 1.5 });
  const pp = await pctx.newPage();
  const src = (n) => 'data:image/png;base64,' + fs.readFileSync(path.join(out, 'png', `${n}.png`)).toString('base64');
  for (const t of m.themes) {
    await pp.setContent(`<body style="margin:0;height:560px;display:flex;gap:56px;align-items:center;justify-content:center;${DESK}">
      ${(double ? ['front', 'back'] : ['front']).map((s) => `<figure style="margin:0;text-align:center"><img src="${src(`${t}-${s}`)}" style="width:690px;border-radius:14px;
        box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06)"><figcaption style="${cap}">${t.toUpperCase()} · ${s.toUpperCase()}</figcaption></figure>`).join('')}</body>`);
    await pp.screenshot({ path: path.join(out, 'preview', `${t}.png`) });
  }
  await pp.setViewportSize({ width: 560 * m.themes.length + 120, height: 520 });
  await pp.setContent(`<body style="margin:0;height:520px;display:flex;gap:40px;align-items:center;justify-content:center;${DESK}">
    ${m.themes.map((t) => `<figure style="margin:0;text-align:center"><img src="${src(`${t}-contact-qr`)}" style="width:520px;border-radius:12px;
      box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06)"><figcaption style="${cap}">${t.toUpperCase()} · SAVE-CONTACT QR</figcaption></figure>`).join('')}</body>`);
  await pp.screenshot({ path: path.join(out, 'preview', 'contact-qr.png') });
  await pctx.close();

  // Digital card on a phone: full page, the flipped card, and a 1170 x 2532 wallpaper (#wall)
  const dctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  const dp = await dctx.newPage();
  const durl = pathToFileURL(path.join(out, 'digital', 'index.html')).href;
  await dp.goto(durl);
  await dp.evaluate(() => document.fonts.ready);
  await dp.screenshot({ path: path.join(out, 'preview', 'digital-full.png'), fullPage: true });
  if (double) {
    await dp.tap('#stage');
    await dp.waitForTimeout(1000);
    await dp.locator('#stage').screenshot({ path: path.join(out, 'preview', 'digital-back.png') });
  }
  await dctx.close();
  // Phone wallpapers (lock-screen card people can scan): iPhone 1170 x 2532 and Android 1080 x 2400
  for (const [file, vp, dsf] of [['wallpaper-iphone.png', { width: 390, height: 844 }, 3], ['wallpaper-android.png', { width: 411, height: 914 }, 2.628]]) {
    const wctx = await browser.newContext({ viewport: vp, deviceScaleFactor: dsf, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
    const wp = await wctx.newPage();
    await wp.goto(durl + '#wall'); await wp.evaluate(() => document.fonts.ready); await wp.waitForTimeout(300);
    await wp.screenshot({ path: path.join(out, 'preview', file) });
    await wctx.close();
  }
  console.log('rendered', slug);
}
await browser.close();
console.log('done ->', root);
