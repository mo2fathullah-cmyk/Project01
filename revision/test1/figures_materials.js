// Line drawings for the Sustainable Materials study notes (own drawings, editable as SVG).
//   NODE_PATH=<dir with sharp> node figures_materials.js   -> writes fig_*.png next to this file
const sharp = require('sharp');
const path = require('path');
const fs = require('fs');

const INK = '#1F2A44', GREY = '#8A93A6', FONT = 'Carlito, Liberation Sans, sans-serif';
let FS = 28;
const label = (x, y, t, anchor = 'start') => t.split('\n').map((l, i) =>
  `<text x="${x}" y="${y + i * Math.round(FS * 1.1)}" font-family="${FONT}" font-size="${FS}" font-weight="bold" fill="${INK}" text-anchor="${anchor}">${l.replace(/&/g, "&amp;")}</text>`).join('');
const leader = (pts) => `<polyline points="${pts}" fill="none" stroke="${INK}" stroke-width="2"/>` +
  `<circle cx="${pts.split(' ').pop().split(',')[0]}" cy="${pts.split(' ').pop().split(',')[1]}" r="5" fill="${INK}"/>`;
const dashed = (x1, y1, x2, y2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${GREY}" stroke-width="2" stroke-dasharray="8 7"/>`;
const S = 'stroke="#1F2A44" stroke-width="3" stroke-linejoin="round"';

function wheel(cx, cy, r, hubR, hubFill = '#C9D2DF') {
  return `<circle cx="${cx}" cy="${cy}" r="${r}" fill="#3B4458" ${S}/>` +
    `<circle cx="${cx}" cy="${cy}" r="${r - 18}" fill="#E8ECF2" ${S}/>` +
    `<circle cx="${cx}" cy="${cy}" r="${hubR}" fill="${hubFill}" ${S}/>` +
    `<circle cx="${cx}" cy="${cy}" r="6" fill="${INK}"/>`;
}

// ---------------------------------------------------------------- e-scooter (side view, exploded)
function scooter() {
  const W = 1400, H = 900; FS = 38;
  let g = '';
  // explode guide lines
  g += dashed(560, 470, 560, 545) + dashed(900, 470, 900, 545);          // deck -> frame
  g += dashed(600, 600, 600, 690) + dashed(860, 600, 860, 690);          // frame -> battery
  g += dashed(300, 470, 360, 470);                                        // stem -> head tube
  g += dashed(1040, 580, 1080, 580);                                      // frame -> bracket
  g += dashed(275, 560, 275, 520);                                        // fender -> wheel
  // Handlebar & Stem (with fork and front wheel), shifted left
  g += wheel(275, 690, 95, 26);
  g += `<path d="M 268 690 L 300 470 L 318 470 L 286 690 Z" fill="#C9D2DF" ${S}/>`;            // fork
  g += `<path d="M 300 470 L 340 150 L 362 150 L 322 470 Z" fill="#9AA8BC" ${S}/>`;             // stem tube
  g += `<rect x="250" y="120" width="210" height="34" rx="14" fill="#9AA8BC" ${S}/>`;           // bar
  g += `<rect x="238" y="116" width="58" height="42" rx="14" fill="#3B4458" ${S}/>`;            // grip
  g += `<rect x="414" y="116" width="58" height="42" rx="14" fill="#3B4458" ${S}/>`;            // grip
  g += `<rect x="330" y="235" width="26" height="70" rx="6" fill="#C9D2DF" ${S}/>`;             // clamp
  // Front Fender (exploded up)
  g += `<path d="M 160 560 A 125 125 0 0 1 390 560 L 372 568 A 105 105 0 0 0 178 568 Z" fill="#2F6DB5" ${S}/>`;
  // Main Frame
  g += `<path d="M 370 520 L 400 470 L 430 470 L 420 560 L 1040 560 L 1040 600 L 420 600 Z" fill="#9AA8BC" ${S}/>`;
  g += `<rect x="360" y="440" width="62" height="40" rx="8" fill="#C9D2DF" ${S}/>`;             // head tube
  g += [520, 640, 760, 880].map(x => `<line x1="${x}" y1="568" x2="${x}" y2="592" stroke="${INK}" stroke-width="2"/>`).join('');
  // Foot Deck (exploded up)
  g += `<rect x="470" y="430" width="540" height="38" rx="12" fill="#3E4A61" ${S}/>`;
  g += Array.from({ length: 16 }, (_, i) => `<line x1="${500 + i * 31}" y1="440" x2="${512 + i * 31}" y2="458" stroke="#8A93A6" stroke-width="3"/>`).join('');
  // Battery Case (exploded down)
  g += `<rect x="540" y="690" width="390" height="80" rx="12" fill="#D6E9FA" ${S}/>`;
  g += [620, 700, 780, 860].map(x => `<line x1="${x}" y1="700" x2="${x}" y2="760" stroke="${GREY}" stroke-width="3"/>`).join('');
  g += `<path d="M 720 712 L 704 736 L 722 736 L 710 758 L 742 728 L 724 728 L 736 712 Z" fill="#D9A400" stroke="${INK}" stroke-width="2"/>`;
  // Motor Hub Bracket (exploded right) + rear wheel with hub motor
  g += `<path d="M 1080 548 L 1150 548 L 1235 650 L 1205 672 L 1120 610 L 1080 610 Z" fill="#C9D2DF" ${S}/>`;
  g += `<circle cx="1110" cy="579" r="9" fill="#FFFFFF" ${S}/>`;
  g += wheel(1220, 690, 95, 40, '#FFE45C');
  // labels + leaders
  g += label(30, 55, 'Handlebar & Stem') + leader('200,72 240,72 300,128');
  g += label(30, 435, 'Front Fender') + leader('120,452 150,452 190,540');
  g += label(540, 385, 'Foot Deck') + leader('620,400 640,400 680,432');
  g += label(600, 525, 'Main Frame') + leader('815,514 845,514 860,560');
  g += label(1048, 835, 'Battery Case') + leader('1035,822 990,822 920,750');
  g += label(1110, 420, 'Motor Hub\nBracket') + leader('1190,475 1190,520 1185,600');
  return { W, H, svg: g };
}

// ---------------------------------------------------------------- car door (exploded stack)
function door() {
  const W = 1800, H = 900; FS = 44;
  const DOOR = 'M 20 210 L 95 40 Q 105 20 130 20 L 360 20 L 390 210 L 390 470 Q 390 490 370 490 L 40 490 Q 20 490 20 470 Z';
  const WIN = 'M 55 200 L 115 55 L 345 55 L 365 200 Z';
  const layer = (dx, dy, inner) => `<g transform="translate(${dx},${dy}) skewY(-6)">${inner}</g>`;
  let g = '';
  // back to front: trim (right) ... skin (left, on top)
  const XS = [200, 420, 660, 1080, 1380], Y0 = 250, DY = -28;
  // 5 Interior Trim Panel
  g += layer(XS[4], Y0 + 4 * DY,
    `<path d="M 25 215 L 385 215 L 385 470 Q 385 485 370 485 L 45 485 Q 25 485 25 470 Z" fill="#E9D8B9" ${S}/>` +
    `<rect x="60" y="300" width="250" height="38" rx="14" fill="#B79B6E" ${S}/>` +
    `<rect x="250" y="245" width="70" height="26" rx="10" fill="#C9D2DF" ${S}/>` +
    `<circle cx="120" cy="410" r="40" fill="#5B6478" ${S}/>` +
    Array.from({ length: 4 }, (_, i) => `<circle cx="120" cy="410" r="${8 + i * 8}" fill="none" stroke="#8A93A6" stroke-width="2"/>`).join(''));
  // 4 Window Regulator Bracket
  g += layer(XS[3], Y0 + 3 * DY,
    `<rect x="120" y="120" width="22" height="330" rx="8" fill="#C9D2DF" ${S}/>` +
    `<rect x="270" y="120" width="22" height="330" rx="8" fill="#C9D2DF" ${S}/>` +
    `<rect x="110" y="200" width="192" height="26" rx="8" fill="#9AA8BC" ${S}/>` +
    `<circle cx="206" cy="380" r="34" fill="#FFE45C" ${S}/>` +
    `<line x1="142" y1="230" x2="206" y2="350" stroke="${INK}" stroke-width="3"/><line x1="270" y1="230" x2="206" y2="350" stroke="${INK}" stroke-width="3"/>`);
  // 3 Inner Door Frame
  g += layer(XS[2], Y0 + 2 * DY,
    `<path d="${DOOR}" fill="#9AA8BC" ${S}/><path d="${WIN}" fill="#FFFFFF" ${S}/>` +
    `<rect x="70" y="250" width="130" height="150" rx="30" fill="#FFFFFF" ${S}/>` +
    `<rect x="225" y="250" width="120" height="110" rx="26" fill="#FFFFFF" ${S}/>` +
    `<circle cx="285" cy="420" r="28" fill="#FFFFFF" ${S}/>`);
  // 2 Side-Impact Beam
  g += layer(XS[1], Y0 + DY,
    `<rect x="30" y="330" width="350" height="34" rx="17" fill="#2F6DB5" ${S}/>` +
    `<rect x="18" y="318" width="40" height="58" rx="6" fill="#C9D2DF" ${S}/><rect x="352" y="318" width="40" height="58" rx="6" fill="#C9D2DF" ${S}/>`);
  // 1 Outer Door Skin
  g += layer(XS[0], Y0,
    `<path d="${DOOR}" fill="#D6E9FA" ${S}/><path d="${WIN}" fill="#FFFFFF" ${S}/>` +
    `<rect x="270" y="245" width="70" height="20" rx="8" fill="#9AA8BC" ${S}/>` +
    `<line x1="25" y1="300" x2="385" y2="300" stroke="#8A93A6" stroke-width="3"/>`);
  // Hinge Brackets (left of the stack)
  const hinge = (y) => `<path d="M 60 ${y} L 140 ${y} L 140 ${y + 18} L 82 ${y + 18} L 82 ${y + 70} L 60 ${y + 70} Z" fill="#C9D2DF" ${S}/>` +
    `<circle cx="71" cy="${y + 50}" r="6" fill="#FFFFFF" ${S}/><circle cx="118" cy="${y + 9}" r="5" fill="#FFFFFF" stroke="${INK}" stroke-width="2"/>`;
  g += hinge(380) + hinge(560) + dashed(140, 398, 215, 398) + dashed(140, 578, 215, 572);
  // labels
  g += label(30, 110, 'Outer Door Skin') + leader('170,128 220,128 330,470');
  g += label(30, 800, 'Hinge Brackets') + leader('130,762 130,700 100,650');
  g += label(430, 850, 'Side-Impact Beam') + leader('620,812 620,740 630,548');
  g += label(600, 60, 'Inner Door Frame') + leader('800,74 830,74 860,200');
  g += label(1060, 800, 'Window Regulator\nBracket') + leader('1250,762 1250,700 1286,560');
  g += label(1500, 60, 'Interior Trim\nPanel') + leader('1580,116 1580,430');
  return { W, H, svg: g };
}

// ---------------------------------------------------------------- polymer chains
function chains() {
  const W = 1000, H = 420;
  const wave = (x, y, len, c) => {
    let d = `M ${x} ${y}`;
    for (let i = 1; i <= 8; i++) d += ` Q ${x + (i - 0.5) * len / 8} ${y + (i % 2 ? -18 : 18)} ${x + i * len / 8} ${y}`;
    return `<path d="${d}" fill="none" stroke="${c}" stroke-width="6" stroke-linecap="round"/>`;
  };
  let g = '';
  [0, 1].forEach(p => {
    const ox = p * 510;
    g += `<rect x="${ox + 10}" y="10" width="470" height="400" rx="24" fill="${p ? '#FDE9E6' : '#E6F3EC'}" stroke="${INK}" stroke-width="3"/>`;
    [90, 150, 210, 270].forEach((y, i) => { g += wave(ox + 60 + (i % 2) * 20, y, 340, '#2F6DB5'); });
    if (p) [[130, 90, 150], [260, 150, 210], [190, 210, 270], [330, 90, 150], [100, 210, 270], [380, 150, 210]].forEach(([x, a, b]) =>
      { g += `<line x1="${ox + x}" y1="${a + 4}" x2="${ox + x}" y2="${b - 4}" stroke="#D94F3D" stroke-width="7" stroke-linecap="round"/>`; });
    g += `<text x="${ox + 245}" y="335" font-family="${FONT}" font-size="34" font-weight="bold" fill="${INK}" text-anchor="middle">${p ? 'Thermoset' : 'Thermoplastic'}</text>`;
    g += `<text x="${ox + 245}" y="380" font-family="${FONT}" font-size="26" fill="${INK}" text-anchor="middle">${p ? 'chains tied into a net (red links)' : 'chains free, not tied'}</text>`;
  });
  return { W, H, svg: g };
}

async function render(name, f) {
  const { W, H, svg } = f();
  const doc = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="#FFFFFF"/>${svg}</svg>`;
  const out = path.join(__dirname, `fig_${name}.png`);
  await sharp(Buffer.from(doc), { density: 144 }).png().toFile(out);
  return out;
}
module.exports = { render, scooter, door, chains };
if (require.main === module) (async () => {
  for (const [n, f] of [['escooter', scooter], ['cardoor', door], ['chains', chains]]) console.log(await render(n, f));
})();
