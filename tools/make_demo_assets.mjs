// Draws the fictional demo brand (Kettlebloom Coffee Co.) and two illustrated team portraits.
// Everything here is invented: no real people, photos or businesses.
// Usage: node tools/make_demo_assets.mjs namecard-kit/examples/kettlebloom/assets
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

const out = path.resolve(process.argv[2] || "namecard-kit/examples/kettlebloom/assets");
fs.mkdirSync(out, { recursive: true });
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.resolve('namecard-kit/assets/fonts', f)).toString('base64');
const FONTS = `@font-face{font-family:H;src:url(${font('SpaceGrotesk-Bold.woff2')});font-weight:700}
@font-face{font-family:M;src:url(${font('JetBrainsMono-Bold.woff2')});font-weight:700}`;

const AMBER = '#D97706', EMBER = '#B45309', PLUM = '#7C2D12', CREAM = '#FBF6EF', ESPRESSO = '#1C1310';

// mark: a coffee bean bloom (five bean-shaped petals around a dot), circle-safe
const mark = (c1, c2, bg) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs>
${bg ? `<circle cx="100" cy="100" r="100" fill="${bg}"/>` : ''}
<g transform="translate(100 104)">
${[0, 72, 144, 216, 288].map((a) => `<g transform="rotate(${a})"><ellipse cx="0" cy="-42" rx="20" ry="30" fill="url(#g)"/><path d="M0,-70 C-8,-52 8,-34 0,-14" stroke="${bg || CREAM}" stroke-width="5" fill="none" stroke-linecap="round"/></g>`).join('')}
<circle r="11" fill="${bg || CREAM}"/><circle r="6" fill="url(#g)"/>
</g></svg>`;

const logo = (ink, sub) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 200" width="760" height="200">
<style>${FONTS}</style>
<g transform="translate(0 0)">${mark(AMBER, PLUM, null).replace(/<\/?svg[^>]*>/g, '')}</g>
<text x="220" y="112" font-family="H" font-weight="700" font-size="96" letter-spacing="-3" fill="${ink}">Kettlebloom</text>
<text x="224" y="166" font-family="M" font-weight="700" font-size="30" letter-spacing="9" fill="${sub}">COFFEE CO.</text></svg>`;

// flat illustrated bust (not a real person)
function bust({ skin, hair, shirt, apron, hairStyle, bg }) {
  const hairBack = hairStyle === 'long'
    ? `<ellipse cx="400" cy="300" rx="140" ry="170" fill="${hair}"/><path d="M265,250 C240,420 250,560 300,640 L500,640 C550,560 560,420 535,250 Z" fill="${hair}"/>`
    : '';
  const hairFront = hairStyle === 'long'
    ? `<path d="M268,300 C262,190 330,135 402,135 C480,135 545,190 532,305 C505,245 450,215 392,222 C345,228 300,255 268,300 Z" fill="${hair}"/>`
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
await shot(logo(CREAM, '#F5C58A'), 'logo-light.png', 760, 200);
await shot(logo(ESPRESSO, EMBER), 'logo-dark.png', 760, 200);
await shot(bust({ skin: '#E9B48C', hair: '#3B2418', shirt: '#F3E8D8', apron: EMBER, hairStyle: 'long' }), 'maya-cutout.png', 800, 900);
const cafe = `<defs><linearGradient id="bgk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4D9B5"/><stop offset="1" stop-color="#C98B5B"/></linearGradient></defs>
<rect width="800" height="900" fill="url(#bgk)"/>${[[120, 160, 70], [660, 120, 90], [700, 420, 50], [90, 520, 60], [560, 260, 30]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" opacity=".22"/>`).join('')}`;
await shot(bust({ skin: '#7B4A2C', hair: '#16100D', shirt: '#0F766E', hairStyle: 'curly', bg: cafe }), 'daniel-photo.jpg', 800, 900, false, 'jpeg');
await browser.close();
console.log('demo assets ->', out);
