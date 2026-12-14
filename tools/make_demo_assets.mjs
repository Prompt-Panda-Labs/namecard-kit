// Draws the fictional Singapore demo brand (name in tools/demo_brand.json) and two illustrated team portraits.
// Everything here is invented: no real people, photos or businesses.
// Usage: node tools/make_demo_assets.mjs namecard-kit/examples/sg-coffee/assets
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const out = path.resolve(process.argv[2] || "namecard-kit/examples/sg-coffee/assets");
const BRAND = JSON.parse(fs.readFileSync(path.resolve('tools/demo_brand.json'), 'utf8'));
fs.mkdirSync(out, { recursive: true });
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.resolve('namecard-kit/assets/fonts', f)).toString('base64');
const FONTS = `@font-face{font-family:H;src:url(${font('SpaceGrotesk-Bold.woff2')});font-weight:700}
@font-face{font-family:M;src:url(${font('JetBrainsMono-Bold.woff2')});font-weight:700}`;

const AMBER = '#DC2626', EMBER = '#B91C1C', PLUM = '#78350F', CREAM = '#FBF5EC', ESPRESSO = '#1A1210';

// mark: a kopi cup on a saucer with steam, circle-safe
const mark = (c1, c2, bg) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
${bg ? `<circle cx="100" cy="100" r="100" fill="${bg}"/>` : ''}
<path d="M70,62 C60,50 80,42 70,28 M100,60 C90,46 112,38 100,22 M130,62 C120,50 140,42 130,28" stroke="url(#g)" stroke-width="8" fill="none" stroke-linecap="round"/>
<path d="M44,78 H156 L146,140 C143,156 130,164 116,164 H84 C70,164 57,156 54,140 Z" fill="url(#g)"/>
<path d="M154,90 C180,90 182,128 150,130" stroke="url(#g)" stroke-width="10" fill="none" stroke-linecap="round"/>
<rect x="30" y="168" width="140" height="12" rx="6" fill="url(#g)"/>
<path d="M60,96 H140" stroke="${bg || CREAM}" stroke-width="6" stroke-linecap="round" opacity=".85"/>
</svg>`;

const logo = (ink, sub) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 200" width="760" height="200">
<style>${FONTS}</style>
<g transform="translate(0 0)">${mark(AMBER, PLUM, null).replace(/<\/?svg[^>]*>/g, '')}</g>
<text x="220" y="112" font-family="H" font-weight="700" font-size="${Math.min(96, Math.round(540 / (0.56 * BRAND.wordmark.length)))}" letter-spacing="-3" fill="${ink}">${BRAND.wordmark}</text>
<text x="224" y="166" font-family="M" font-weight="700" font-size="26" letter-spacing="6" fill="${sub}">${BRAND.sub}</text></svg>`;

// flat illustrated bust (not a real person)
function bust({ skin, hair, shirt, apron, hairStyle, bg }) {
  const hairBack = hairStyle === 'long'
    ? `<ellipse cx="400" cy="300" rx="140" ry="170" fill="${hair}"/><path d="M265,250 C240,420 250,560 300,640 L500,640 C550,560 560,420 535,250 Z" fill="${hair}"/>`
    : '';
  const hairFront = hairStyle === 'long'
    ? `<path d="M268,300 C262,190 330,135 402,135 C480,135 545,190 532,305 C505,245 450,215 392,222 C345,228 300,255 268,300 Z" fill="${hair}"/>`
    : hairStyle === 'short'
    ? `<path d="M280,300 C262,190 330,150 400,150 C478,150 540,195 520,300 C512,250 480,226 440,222 C400,218 360,214 330,232 C300,248 288,270 280,300 Z" fill="${hair}"/>`
    : `<path d="M282,290 C270,200 330,150 400,150 C472,150 532,200 520,290 C512,262 500,240 480,228 C450,212 350,212 320,228 C300,240 288,262 282,290 Z" fill="${hair}"/>
       ${Array.from({ length: 9 }, (_, i) => `<circle cx="${300 + i * 25}" cy="${205 - Math.sin(i / 8 * Math.PI) * 42}" r="24" fill="${hair}"/>`).join('')}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 900" width="800" height="900">
${bg || ''}
${hairBack}
<path d="M120,900 C130,720 230,640 400,640 C570,640 670,720 680,900 Z" fill="${shirt}"/>
${apron ? `<path d="M270,900 L285,700 C330,720 470,720 515,700 L530,900 Z" fill="${apron}"/><path d="M285,700 L250,660 M515,700 L550,660" stroke="${apron}" stroke-width="14"/>` : ''}
<path d="M352,560 L448,560 L452,660 C420,690 380,690 348,660 Z" fill="${skin}"/>
<path d="M348,640 C380,672 420,672 452,640 L452,660 C420,690 380,690 348,660 Z" fill="#000" opacity=".12"/>
<ellipse cx="282" cy="390" rx="24" ry="38" fill="${skin}"/><ellipse cx="518" cy="390" rx="24" ry="38" fill="${skin}"/>
<ellipse cx="400" cy="380" rx="122" ry="160" fill="${skin}"/>
${hairFront}
<path d="M335,345 q22,-14 44,0 M421,345 q22,-14 44,0" stroke="#2A1A14" stroke-width="8" fill="none" stroke-linecap="round"/>
<ellipse cx="357" cy="382" rx="10" ry="13" fill="#2A1A14"/><ellipse cx="443" cy="382" rx="10" ry="13" fill="#2A1A14"/>
<path d="M400,395 q-10,40 4,48" stroke="#000" stroke-opacity=".22" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M360,465 q40,32 80,0" stroke="#7A2E22" stroke-width="9" fill="none" stroke-linecap="round"/>
<ellipse cx="330" cy="440" rx="22" ry="12" fill="#F472B6" opacity=".18"/><ellipse cx="470" cy="440" rx="22" ry="12" fill="#F472B6" opacity=".18"/>
</svg>`;
}

const browser = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined });
const page = await browser.newPage();
async function shot(svg, file, w, h, transparent = true, type = 'png') {
  await page.setViewportSize({ width: w, height: h });
  await page.setContent(`<html><head><style>${FONTS}html,body{margin:0;background:transparent}</style></head><body>${svg}</body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.locator('svg').first().screenshot({ path: path.join(out, file), omitBackground: transparent, type, ...(type === 'jpeg' ? { quality: 90 } : {}) });
}
await shot(mark(AMBER, PLUM, null), 'mark.png', 200, 200);
await shot(logo(CREAM, '#F5B7A0'), 'logo-light.png', 760, 200);
await shot(logo(ESPRESSO, EMBER), 'logo-dark.png', 760, 200);
await shot(bust({ skin: '#F1CBA6', hair: '#15100E', shirt: '#F3E8D8', apron: EMBER, hairStyle: 'long' }), 'jiahui-cutout.png', 800, 900);
// kopitiam-style mint tiles behind the second portrait
const tiles = `<rect width="800" height="900" fill="#CFE8DC"/>${Array.from({ length: 10 }, (_, r) => Array.from({ length: 9 }, (_, c) =>
  `<rect x="${c * 92 + 4}" y="${r * 92 + 4}" width="84" height="84" rx="4" fill="${(r + c) % 2 ? '#BFE0D1' : '#DDF0E6'}"/>`).join('')).join('')}
<rect width="800" height="900" fill="#000" opacity=".04"/>`;
await shot(bust({ skin: '#B07A55', hair: '#120D0B', shirt: '#0F766E', hairStyle: 'short', bg: tiles }), 'faris-photo.jpg', 800, 900, false, 'jpeg');
await browser.close();
console.log('demo assets ->', out);
