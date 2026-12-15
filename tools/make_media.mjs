// Builds the README media (stills, GIF frames, demo videos) from rendered example output.
// Usage: node tools/make_media.mjs <sg-coffee-output> <aircon-output> <florist-output> <docsDir> <workDir>
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';

const [KB, TW, PP, DOCS, WORK] = process.argv.slice(2).map((p) => path.resolve(p));
for (const d of ['images', 'frames', 'video']) fs.mkdirSync(path.join(d === 'images' ? DOCS : WORK, d), { recursive: true });
const img = (p) => 'data:image/png;base64,' + fs.readFileSync(p).toString('base64');
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.resolve('namecard-kit/assets/fonts', f)).toString('base64');
const FONTS = `@font-face{font-family:H;src:url(${font('SpaceGrotesk-Bold.woff2')});font-weight:700}
@font-face{font-family:H;src:url(${font('SpaceGrotesk-Medium.woff2')});font-weight:500}
@font-face{font-family:B;src:url(${font('Inter-Regular.woff2')});font-weight:400}
@font-face{font-family:B;src:url(${font('Inter-SemiBold.woff2')});font-weight:600}
@font-face{font-family:M;src:url(${font('JetBrainsMono-Regular.woff2')});font-weight:400}
@font-face{font-family:M;src:url(${font('JetBrainsMono-Bold.woff2')});font-weight:700}`;
const DESK = 'background:radial-gradient(90% 100% at 50% 0%,#232a45,#0b0f1c)';
const P = JSON.parse(fs.readFileSync(path.join(KB, 'manifest.json'), 'utf8')).people;
const BRAND = JSON.parse(fs.readFileSync(path.resolve('tools/demo_brand.json'), 'utf8'));
const TWS = JSON.parse(fs.readFileSync(path.join(TW, 'manifest.json'), 'utf8')).people[0];
const PPS = JSON.parse(fs.readFileSync(path.join(PP, 'manifest.json'), 'utf8')).people[0];
const png = (root, slug, n) => img(path.join(root, slug, 'png', `${n}.png`));
const prev = (root, slug, n) => img(path.join(root, slug, 'preview', `${n}.png`));
const card = (src, w, extra = '') => `<img src="${src}" style="width:${w}px;border-radius:${w / 50}px;box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06);${extra}">`;
const label = (t) => `<div style="font:700 15px M;letter-spacing:.16em;color:#94a3b8;text-transform:uppercase;margin-top:18px;text-align:center">${t}</div>`;
const phone = (src, w, extra = '') => `<div style="width:${w}px;padding:${w * .035}px;border-radius:${w * .16}px;background:#05070d;box-shadow:0 40px 80px rgba(0,0,0,.6),0 0 0 2px #2a3150 inset;${extra}">
  <div style="border-radius:${w * .13}px;overflow:hidden;aspect-ratio:390/844;background:#000"><img src="${src}" style="width:100%;display:block"></div></div>`;

// static file server for the demo recordings (iframes need http, not file://)
const server = http.createServer((req, res) => {
  const f = path.join(KB, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(KB) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8765);

const browser = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined });
const page = await browser.newPage({ deviceScaleFactor: 1 });
async function still(file, w, h, body, dsf = 1) {
  const p = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dsf });
  await p.setContent(`<html><head><style>${FONTS}*{box-sizing:border-box}body{margin:0;width:${w}px;height:${h}px;${DESK};color:#F8FAFC;font-family:B;overflow:hidden}</style></head><body>${body}</body></html>`);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: file });
  await p.close();
}

// 1) hero banner
await still(path.join(DOCS, 'images', 'hero.png'), 1600, 800, `
 <div style="position:absolute;left:70px;top:90px;width:620px">
  <div style="font:700 15px M;letter-spacing:.22em;color:#F5C58A">A FREE CLAUDE SKILL</div>
  <div style="font:700 64px/1.02 H;letter-spacing:-.03em;margin-top:18px">Team name cards,<br>print + phone,<br>in one go.</div>
  <div style="font:400 21px/1.5 B;color:#CBD5E1;margin-top:22px;max-width:560px">Give it a name, title, email, phone and website for each person. Get print-ready PDFs, a scan-to-save QR card and a digital card that lives on your phone.</div>
 </div>
 <div style="position:absolute;left:690px;top:120px;transform:rotate(-7deg)">${card(png(KB, P[2], 'paper-front'), 480)}</div>
 <div style="position:absolute;left:740px;top:330px;transform:rotate(4deg)">${card(png(KB, P[1], 'gradient-front'), 480)}</div>
 <div style="position:absolute;left:640px;top:500px;transform:rotate(-2deg)">${card(png(KB, P[0], 'midnight-front'), 480)}</div>
 <div style="position:absolute;right:60px;top:70px">${phone(prev(KB, P[0], 'wallpaper-iphone'), 300)}</div>`, 1.5);

// 2) photo modes
await still(path.join(DOCS, 'images', 'photo-modes.png'), 1800, 520, `<div style="display:flex;gap:40px;justify-content:center;align-items:center;height:100%">
 ${[[P[0], 'Cut-out photo → pops out'], [P[1], 'Ordinary photo → framed'], [P[2], 'No photo → monogram']].map(([s, t]) => `<div>${card(png(KB, s, 'midnight-front'), 540)}${label(t)}</div>`).join('')}</div>`, 1.5);

// 3) themes
await still(path.join(DOCS, 'images', 'themes.png'), 1800, 520, `<div style="display:flex;gap:40px;justify-content:center;align-items:center;height:100%">
 ${['midnight', 'gradient', 'paper'].map((t) => `<div>${card(png(KB, P[0], `${t}-front`), 540)}${label(t)}</div>`).join('')}</div>`, 1.5);

// 4) brand swap
const BS = [[KB, P[0], 'midnight', BRAND.name], [TW, TWS, 'gradient', 'Breezeway Aircon'], [PP, PPS, 'paper', 'Orchid Lane Florist']];
await still(path.join(DOCS, 'images', 'brand-swap.png'), 1800, 520, `<div style="display:flex;gap:40px;justify-content:center;align-items:center;height:100%">
 ${BS.map(([r, s, t, n]) => `<div>${card(png(r, s, `${t}-front`), 540)}${label(n)}</div>`).join('')}</div>`, 1.5);

// 5) backs + save-contact QR card
await still(path.join(DOCS, 'images', 'backs.png'), 1800, 520, `<div style="display:flex;gap:40px;justify-content:center;align-items:center;height:100%">
 <div>${card(png(KB, P[0], 'midnight-back'), 540)}${label('Back: QR to your links')}</div>
 <div>${card(png(KB, P[0], 'gradient-contact-qr'), 540)}${label('Scan-to-save contact card')}</div>
 <div>${card(png(KB, P[2], 'paper-back'), 540)}${label('Per-person links')}</div></div>`, 1.5);

// 5b) one-sided vs two-sided, front QR codes, logo-led back
await still(path.join(DOCS, 'images', 'card-options.png'), 1800, 520, `<div style="display:flex;gap:40px;justify-content:center;align-items:center;height:100%">
 <div>${card(png(PP, PPS, 'paper-front'), 540)}${label('One-sided, QR codes on the front')}</div>
 <div>${card(png(TW, TWS, 'gradient-back'), 540)}${label('Back with services, no QR')}</div>
 <div>${card(png(KB, P[1], 'paper-back'), 540)}${label('Back with QR codes + opening hours')}</div></div>`, 1.5);

// 6) phones
await still(path.join(DOCS, 'images', 'digital-cards.png'), 1800, 1000, `<div style="display:flex;gap:70px;justify-content:center;align-items:center;height:100%">
 ${phone(prev(KB, P[0], 'wallpaper-iphone'), 380)}${phone(prev(KB, P[1], 'wallpaper-iphone'), 380)}${phone(prev(TW, TWS, 'wallpaper-iphone'), 380)}</div>`);

// 7) workflow diagram
const box = (x, y, w, h, title, sub, c) => `<g transform="translate(${x} ${y})"><rect width="${w}" height="${h}" rx="18" fill="#111a33" stroke="${c}" stroke-width="2"/>
 <text x="${w / 2}" y="${h / 2 - (sub ? 8 : -6)}" text-anchor="middle" font-family="H" font-weight="700" font-size="22" fill="#F8FAFC">${title}</text>
 ${sub ? `<text x="${w / 2}" y="${h / 2 + 22}" text-anchor="middle" font-family="M" font-size="14" fill="#94a3b8">${sub}</text>` : ''}</g>`;
const arrow = (x1, y1, x2, y2) => `<path d="M${x1},${y1} L${x2},${y2}" stroke="#64748b" stroke-width="2.5" marker-end="url(#a)" fill="none"/>`;
const diagram = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 640" width="1600" height="640">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#64748b"/></marker></defs>
<rect width="1600" height="640" fill="#0b0f1c"/>
<text x="60" y="70" font-family="M" font-weight="700" font-size="16" letter-spacing="3" fill="#F5C58A">HOW NAMECARD-KIT WORKS</text>
${box(60, 120, 300, 110, 'You tell Claude', 'names, titles, contacts', '#B45309')}
${box(60, 270, 300, 110, 'Your brand', 'colours, logo, links', '#B45309')}
${box(60, 420, 300, 110, 'Photos (optional)', 'cut-out, photo or none', '#B45309')}
${box(470, 270, 300, 110, 'card.config.json', 'one file for the team', '#7C2D12')}
${box(880, 200, 280, 110, 'build.py', 'HTML + vCard + QR', '#2563EB')}
${box(880, 350, 280, 110, 'render.mjs', 'Chrome → PNG + PDF', '#2563EB')}
${box(1270, 90, 290, 100, 'Print PDFs', 'front, back, bleed', '#0D9488')}
${box(1270, 210, 290, 100, 'Save-contact QR', 'card + vCard 3.0', '#0D9488')}
${box(1270, 330, 290, 100, 'Digital card', 'phone page + .vcf', '#0D9488')}
${box(1270, 450, 290, 100, 'Website package', 'upload to any host', '#0D9488')}
${arrow(360, 175, 470, 300)}${arrow(360, 325, 470, 325)}${arrow(360, 475, 470, 350)}
${arrow(770, 325, 880, 255)}${arrow(1020, 310, 1020, 350)}
${arrow(1160, 380, 1270, 140)}${arrow(1160, 395, 1270, 260)}${arrow(1160, 405, 1270, 380)}${arrow(1160, 420, 1270, 500)}
<text x="1560" y="600" text-anchor="end" font-family="M" font-size="14" fill="#64748b">+ spot-gloss masks · previews · phone wallpaper</text>
</svg>`;
fs.writeFileSync(path.join(DOCS, 'images', 'workflow.svg'), diagram.replace('<defs>', `<defs><style>${FONTS.replace(/url\(data:[^)]+\)/g, 'local(x)')}</style>`).replace(/font-family="H"/g, 'font-family="Space Grotesk, Arial, sans-serif"').replace(/font-family="M"/g, 'font-family="JetBrains Mono, Menlo, monospace"'));
await still(path.join(DOCS, 'images', 'workflow.png'), 1600, 640, diagram, 1.25);

// ---------- GIF frames ----------
// brand swap: hold each brand, cross-fade by ffmpeg later
const frames = path.join(WORK, 'frames');
for (const [i, [r, s, t, n]] of BS.entries()) {
  await still(path.join(frames, `brand-${i}.png`), 960, 600, `<div style="display:flex;flex-direction:column;justify-content:center;align-items:center;height:100%">${card(png(r, s, `${t}-front`), 760)}${label(n)}</div>`);
}
for (const [i, s] of P.entries()) {
  await still(path.join(frames, `mode-${i}.png`), 960, 600, `<div style="display:flex;flex-direction:column;justify-content:center;align-items:center;height:100%">${card(png(KB, s, 'midnight-front'), 760)}${label(['Cut-out photo → pops out', 'Ordinary photo → framed', 'No photo → monogram'][i])}</div>`);
}

// ---------- videos ----------
async function record(name, w, h, html, run) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, recordVideo: { dir: path.join(WORK, 'video', name), size: { width: w, height: h } } });
  const p = await ctx.newPage();
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await run(p);
  const v = p.video(); await ctx.close();
  fs.renameSync(await v.path(), path.join(WORK, 'video', `${name}.webm`));
}
// card flip frames (the digital card's own flip, stepped for a crisp GIF)
{
  const ctx = await browser.newContext({ viewport: { width: 430, height: 844 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8765/' + P[0] + '/digital/index.html');
  await p.evaluate(() => document.fonts.ready);
  await p.addStyleTag({ content: '.flip{transition:none!important}.stage{padding:28px 0}' });
  await p.evaluate(() => document.getElementById('stage').scrollIntoView({ block: 'center' }));
  const ease = (k) => (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  const angles = [...Array(14).fill(0), ...Array.from({ length: 22 }, (_, i) => 180 * ease((i + 1) / 22)), ...Array(16).fill(180),
    ...Array.from({ length: 22 }, (_, i) => 180 + 180 * ease((i + 1) / 22))];
  for (const [i, a] of angles.entries()) {
    await p.evaluate((a) => { document.querySelector('.flip').style.transform = `rotateY(${a}deg)`; }, a);
    await p.locator('#stage').screenshot({ path: path.join(frames, `flip-${String(i).padStart(3, '0')}.png`) });
  }
  await ctx.close();
}

// phone scroll-through demo
await record('digital-card-demo', 1280, 720, `<html><head><style>${FONTS}body{margin:0;${DESK};height:720px;overflow:hidden;font-family:B;color:#F8FAFC}
 .ph{position:absolute;left:740px;top:30px;width:330px;height:660px;border-radius:52px;background:#05070d;padding:12px;box-shadow:0 40px 80px rgba(0,0,0,.6),0 0 0 2px #2a3150 inset}
 .sc{width:306px;height:636px;border-radius:42px;overflow:hidden;position:relative}
 iframe{border:0;width:390px;height:810px;transform:scale(.7846);transform-origin:0 0}
 .cap{position:absolute;left:90px;top:200px;width:560px}.k{font:700 14px M;letter-spacing:.2em;color:#F5C58A}.t{font:700 46px/1.05 H;margin-top:14px;letter-spacing:-.02em}
 .s{font:400 19px/1.5 B;color:#CBD5E1;margin-top:16px}.cap div{transition:opacity .5s}</style></head><body>
 <div class="cap"><div class="k">DIGITAL NAME CARD</div><div class="t" id="t">Lives on your phone.</div><div class="s" id="s">One link or QR. Opens instantly, no app.</div></div>
 <div class="ph"><div class="sc"><iframe id="f" src="http://localhost:8765/${P[0]}/digital/index.html"></iframe></div></div></body></html>`, async (p) => {
  await p.waitForTimeout(1500);
  const fr = p.frames().find((x) => x.url().includes('digital'));
  const say = (t, s) => p.evaluate(([t, s]) => { document.getElementById('t').textContent = t; document.getElementById('s').textContent = s; }, [t, s]);
  const glide = async (to, ms) => { await fr.evaluate(([to, ms]) => new Promise((r) => { const y0 = scrollY, t0 = performance.now();
    const st = (n) => { const k = Math.min(1, (n - t0) / ms), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; scrollTo(0, y0 + (to - y0) * e); k < 1 ? requestAnimationFrame(st) : r(); }; requestAnimationFrame(st); }), [to, ms]); };
  await p.waitForTimeout(1500);
  await say('Call, WhatsApp, email, website.', 'One tap each. WhatsApp opens with a friendly opener already typed.');
  await glide(330, 1400); await p.waitForTimeout(1800);
  await say('Scan to save the contact.', 'Any iPhone or Android camera reads it. No app, no typing.');
  await glide(720, 1600); await p.waitForTimeout(2200);
  await say('All your links in one place.', 'Instagram, online orders, bookings, maps: whatever your business uses.');
  await glide(1200, 1500); await p.waitForTimeout(1800);
  await say('And the printed card, too.', 'Tap to flip it. Same design as the PDF you send to the printer.');
  const H = await fr.evaluate(() => document.body.scrollHeight - innerHeight);
  await glide(H, 1500); await p.waitForTimeout(900);
  await fr.click('#stage'); await p.waitForTimeout(1800); await fr.click('#stage'); await p.waitForTimeout(1500);
  await say('Lives on your phone.', 'One link or QR. Opens instantly, no app.');
  await glide(0, 1800); await p.waitForTimeout(1500);
});

// "how it works" mock-up: chat request -> cards appear -> print + phone
const chat = [
  ['you', `Make name cards for my team at ${BRAND.name}. Brand kit attached.`],
  ['claude', 'Happy to! First: what kind of business is it?'],
  ['you', 'A kopi roastery and café.'],
  ['claude', "I'll start from the Café template (roasted browns, menu + order QR codes). Two-sided, or one side only?"],
  ['you', `Two-sided: tagline, hours, QR codes for Instagram, bean orders and Maps. Lim Jia Hui, Founder & Head Roaster, jiahui@${BRAND.domain}, +65 8000 0142, photo attached.`],
  ['claude', 'Here is the preview: 3 people × 3 themes, print PDFs, iPhone + Android wallpapers and live cards. Happy with it?'],
];
await record('how-it-works', 1280, 720, `<html><head><style>${FONTS}body{margin:0;${DESK};height:720px;overflow:hidden;font-family:B;color:#F8FAFC}
 .chat{position:absolute;left:50px;top:56px;width:520px;display:flex;flex-direction:column;gap:11px}
 .m{padding:11px 16px;border-radius:18px;font:400 15.5px/1.42 B;opacity:0;transform:translateY(12px);transition:all .45s}
 .m.you{background:#1e2742;align-self:flex-end;border-bottom-right-radius:6px;max-width:470px}
 .m.claude{background:linear-gradient(135deg,#B45309,#7C2D12);border-bottom-left-radius:6px;max-width:480px}
 .m.on{opacity:1;transform:none}
 .hd{position:absolute;left:50px;top:22px;font:700 13px M;letter-spacing:.2em;color:#94a3b8}
 .c{position:absolute;opacity:0;transition:all .8s cubic-bezier(.2,.7,.2,1);border-radius:10px;box-shadow:0 26px 50px rgba(0,0,0,.55)}
 .c.on{opacity:1}
 .ph{position:absolute;left:1000px;top:110px;width:230px;padding:9px;border-radius:38px;background:#05070d;box-shadow:0 30px 60px rgba(0,0,0,.6),0 0 0 2px #2a3150 inset;opacity:0;transform:translateY(40px);transition:all .8s}
 .ph.on{opacity:1;transform:none}.ph img{width:100%;border-radius:30px;display:block}
 .tag{position:absolute;font:700 12px M;letter-spacing:.16em;color:#F5C58A;opacity:0;transition:opacity .6s}.tag.on{opacity:1}
 .cur{display:inline-block;width:9px;height:18px;background:#F8FAFC;vertical-align:-3px;animation:b 1s steps(2) infinite}@keyframes b{50%{opacity:0}}
 </style></head><body><div class="hd">CLAUDE · NAMECARD-KIT SKILL</div><div class="chat" id="chat"></div>
 <img class="c" id="c1" src="${png(KB, P[0], 'midnight-front')}" style="left:610px;top:90px;width:360px;transform:translateY(30px) rotate(-4deg)">
 <img class="c" id="c2" src="${png(KB, P[1], 'gradient-front')}" style="left:630px;top:300px;width:360px;transform:translateY(30px) rotate(3deg)">
 <img class="c" id="c3" src="${png(KB, P[2], 'paper-front')}" style="left:600px;top:500px;width:360px;transform:translateY(30px) rotate(-2deg)">
 <div class="ph" id="ph"><img src="${prev(KB, P[0], 'wallpaper-iphone')}"></div>
 <div class="tag" id="t1" style="left:640px;top:58px">PRINT-READY PDF</div><div class="tag" id="t2" style="left:1040px;top:80px">DIGITAL CARD</div></body></html>`, async (p) => {
  await p.waitForTimeout(600);
  for (const [who, text] of chat) {
    await p.evaluate(([who, text]) => { const d = document.createElement('div'); d.className = 'm ' + who; d.id = 'cur'; document.getElementById('chat').append(d);
      requestAnimationFrame(() => d.classList.add('on')); }, [who, text]);
    for (let i = 0; i <= text.length; i += 3) { await p.evaluate((t) => { document.getElementById('cur').innerHTML = t + '<span class="cur"></span>'; }, text.slice(0, i)); await p.waitForTimeout(who === 'you' ? 28 : 22); }
    await p.evaluate((t) => { const c = document.getElementById('cur'); c.textContent = t; c.removeAttribute('id'); }, text);
    await p.waitForTimeout(who === 'you' ? 500 : 300);
    if (who === 'you' && text.startsWith('Two-sided')) await p.waitForTimeout(700);
  }
  for (const id of ['t1', 'c1', 'c2', 'c3', 't2', 'ph']) {
    await p.evaluate((id) => { const el = document.getElementById(id); el.classList.add('on'); if (el.tagName === 'IMG') el.style.transform = el.style.transform.replace('translateY(30px) ', ''); }, id);
    await p.waitForTimeout(650);
  }
  await p.waitForTimeout(3500);
});

await browser.close();
server.close();
console.log('media ->', DOCS, WORK);
