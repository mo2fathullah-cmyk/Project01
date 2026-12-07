// Study notes (12 slides): evaluating sustainable material options for product sub-assemblies,
// with 2 practice problems (e-scooter, car door) and answer schemes. Same "Study Notes" look as the revision deck.
//   NODE_PATH=<dir with pptxgenjs, react-icons, react, react-dom, sharp> PPTX_SKILL=<pptx skill dir> \
//     node build_materials_notes.js <logo.png> <out.pptx>
// Figures come from figures_materials.js (run it first: writes fig_escooter.png, fig_cardoor.png, fig_chains.png).
const pptxgen = require('pptxgenjs');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');
const path = require('path');

const [LOGO, OUT] = process.argv.slice(2);
const HERE = f => path.join(__dirname, f);

const THEME = {
  name: 'Study Notes', headFontFace: 'Bookman Old Style', bodyFontFace: 'Calibri',
  colors: { dk1: '1F2A44', lt1: 'FFFFFF', dk2: '5B6478', lt2: 'FBFAF5',
            accent1: 'FFE45C', accent2: 'D94F3D', accent3: '2E8B57', accent4: '2F6DB5',
            accent5: 'FFF0A0', accent6: 'D6E9FA', hlink: '2F6DB5', folHlink: '6B4FA0' },
};
const HEX = THEME.colors;
const AMBER = '9A6700';
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Sustainable Materials: Evaluating Material Options for a Product';
pres.subject = 'MMJ46102 Design for Sustainability';
const C = pres.SchemeColor;
const INK = C.text1, PENCIL = C.text2, WHITE = C.background1, PAPERC = C.background2;
const RED = C.accent2, GREEN = C.accent3, BLUE = C.accent4, STY = C.accent5, STB = C.accent6;

pres.defineSlideMaster({
  title: 'CONTENT', background: { path: HERE('paper.png') },
  objects: [
    { image: { x: 11.7, y: 0.28, w: 1.05, h: 0.49, path: LOGO } },
    { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.3, w: 10.8, h: 0.32, fontSize: 12, bold: true,
                                color: RED, margin: 0, valign: 'top', charSpacing: 1 }, text: '' } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.64, w: 11.0, h: 0.72, fontSize: 28, bold: true,
                                color: INK, margin: 0, valign: 'top', align: 'left' }, text: '' } },
    { text: { text: 'MMJ46102 Design for Sustainability  ·  Study Notes: Sustainable Materials',
              options: { x: 0.6, y: 7.05, w: 8.0, h: 0.28, fontSize: 10, color: PENCIL, margin: 0 } } },
  ],
  slideNumber: { x: 12.25, y: 7.05, w: 0.5, h: 0.28, fontSize: 10, color: HEX.dk2, align: 'right' },
});

// ------------------------------------------------------------------ helpers
const ICON = {};
async function loadIcons(spec) {
  for (const [key, name, color] of spec) {
    const svg = renderToStaticMarkup(React.createElement(fa[name], { color: '#' + color, size: 256 }));
    ICON[key] = 'image/png;base64,' + (await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer()).toString('base64');
  }
}
const shadow = () => ({ type: 'outer', color: '000000', opacity: 0.16, blur: 5, offset: 2.5, angle: 70 });
let N = 0;
const oname = p => `${p}-${++N}`;
function slide(kicker, title, section) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: section });
  s.addText(kicker, { placeholder: 'kicker' });
  s.addText(title, { placeholder: 'title' });
  return s;
}
function T(s, paras, o) {
  const runs = [];
  const P = Array.isArray(paras) ? paras : [paras];
  P.forEach((p, i) => {
    const rr = typeof p === 'string' ? [[p, {}]] : p;
    rr.forEach((r, j) => {
      const [t, ro] = typeof r === 'string' ? [r, {}] : r;
      const opt = { ...ro };
      if (j === rr.length - 1 && i < P.length - 1) opt.breakLine = true;
      if (o.bullet && j === 0) opt.bullet = { indent: 15 };
      if (o.para) opt.paraSpaceAfter = o.para;
      runs.push({ text: t, options: opt });
    });
  });
  s.addText(runs, { x: o.x, y: o.y, w: o.w, h: o.h, fontSize: o.size || 14, color: o.color || INK, bold: !!o.bold,
                    align: o.align || 'left', valign: o.valign || 'top', margin: o.margin ?? 0, isTextBox: true,
                    fontFace: o.font, objectName: oname('text') });
}
const B = t => [t, { bold: true }];
const HL = t => [t, { highlight: HEX.accent1, bold: true }];
const RD = t => [t, { color: RED, bold: true }];
const GR = t => [t, { color: GREEN, bold: true }];
const BL = t => [t, { color: BLUE, bold: true }];
const IT = t => [t, { italic: true }];
function card(s, x, y, w, h, fill = WHITE, o = {}) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: o.line ? { color: o.line, width: o.lw || 1.5 } : { type: 'none' },
    rotate: o.rot || 0, shadow: o.noShadow ? undefined : shadow(), objectName: oname(o.name || 'card') });
}
function icon(s, key, x, y, d) { s.addImage({ data: ICON[key], x, y, w: d, h: d, objectName: oname('icon-' + key) }); }
function dot(s, x, y, d, label, fill = INK, size = 14) {
  s.addText(String(label), { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: fill }, color: WHITE, fontSize: size, bold: true,
                             align: 'center', valign: 'middle', margin: 0, objectName: oname('dot') });
}
function head(s, ic, text, x, y, w, color = INK, size = 16) {
  icon(s, ic, x, y + 0.02, 0.36);
  T(s, [[[text, { bold: true, color, fontFace: THEME.headFontFace }]]], { x: x + 0.48, y, w: w - 0.48, h: 0.4, size, valign: 'middle' });
}
function table(s, rows, o) {
  const data = rows.map((r, i) => r.map((c, j) => {
    const runs = (Array.isArray(c) ? c : [c]).map(x => typeof x === 'string' ? { text: x } : { text: x[0], options: x[1] });
    return { text: runs, options: {
      bold: i === 0 || (o.col0 && j === 0), color: i === 0 ? WHITE : (o.col0 && j === 0 ? o.col0 : INK),
      fill: { color: i === 0 ? (o.headFill || INK) : (i % 2 ? WHITE : PAPERC) },
      fontSize: i === 0 ? (o.hsize || 13) : (o.size || 13), valign: 'middle', margin: [3, 5, 3, 5] } };
  }));
  s.addTable(data, { x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH, border: { type: 'solid', color: 'D5DCE6', pt: 0.75 },
                     objectName: oname('table'), autoPage: false });
}
const notes = (s, t) => s.addNotes(t);

// ------------------------------------------------------------------ option slide (slides 4-7)
function optionSlide(n, title, o) {
  const s = slide(`OPTION ${n} OF 6  ·  WHAT TO WRITE IN YOUR ANSWER`, title, 'Notes');
  // left column
  card(s, 0.6, 1.6, 3.95, 1.95, STY, { rot: -0.8 });
  head(s, o.icon, 'What is it?', 0.8, 1.72, 3.6);
  T(s, o.what, { x: 0.82, y: 2.2, w: 3.55, h: 1.3, size: 14 });
  card(s, 0.6, 3.75, 3.95, 1.95, WHITE);
  head(s, 'pen', 'Sample sentence', 0.8, 3.85, 3.6, BLUE, 15);
  T(s, [o.sample], { x: 0.82, y: 4.3, w: 3.55, h: 1.35, size: 12.5 });
  card(s, 0.6, 5.9, 3.95, 0.95, WHITE, { line: HEX.accent2 });
  icon(s, 'cross', 0.78, 6.02, 0.34);
  T(s, [[RD("Don't write: ")], ...o.dont.map(d => [[d, {}]])], { x: 1.22, y: 5.98, w: 3.25, h: 0.82, size: 12.5 });
  // right column: benefits
  const bh = o.benefitH || 1.4;
  card(s, 4.8, 1.6, 7.93, bh, WHITE, { line: HEX.accent3 });
  head(s, 'leaf', 'Environmental benefits (pick 1 per point)', 5.0, 1.68, 7.5, GREEN, 15);
  T(s, o.benefits, { x: 5.05, y: 2.1, w: 7.5, h: bh - 0.55, size: 13.5, para: 2 });
  // limitations
  const ly = 1.6 + bh + 0.15;
  head(s, 'warn', 'Engineering limitations: the 3 main ones, and WHY they happen', 4.8, ly, 7.9, RED, 15);
  const rows = [['Limitation', 'Cause  →', 'What happens  →', 'Effect on the part'], ...o.lims];
  const rh = (6.85 - (ly + 0.5) - 0.38) / 3;
  table(s, rows, { x: 4.8, y: ly + 0.5, w: 7.93, colW: [1.75, 2.1, 2.08, 2.0], rowH: [0.38, rh, rh, rh], col0: HEX.accent2, size: 13 });
  notes(s, o.notes);
  return s;
}

// ------------------------------------------------------------------ build
(async () => {
  await loadIcons([
    ['pen', 'FaPenToSquare', HEX.accent4], ['cross', 'FaCircleXmark', HEX.accent2], ['warn', 'FaTriangleExclamation', HEX.accent2],
    ['leaf', 'FaLeaf', HEX.accent3], ['seedling', 'FaSeedling', HEX.accent3], ['recycle', 'FaRecycle', HEX.accent3],
    ['bottle', 'FaBottleWater', HEX.dk1], ['industry', 'FaIndustry', HEX.dk1], ['cube', 'FaCubes', HEX.dk1], ['screw', 'FaScrewdriverWrench', HEX.dk1],
    ['weight', 'FaWeightHanging', HEX.dk1], ['sun', 'FaSun', 'D9A400'], ['shield', 'FaUserShield', HEX.dk1], ['gears', 'FaGears', HEX.dk1],
    ['book', 'FaBookOpen', HEX.dk1], ['search', 'FaMagnifyingGlass', HEX.dk1], ['pencil', 'FaPencil', HEX.dk1], ['check', 'FaCircleCheck', HEX.accent3],
    ['bulb', 'FaLightbulb', 'D9A400'], ['list', 'FaListCheck', HEX.dk1], ['flame', 'FaFire', HEX.accent2],
  ]);

  // ============================================================ 1 · FORMULA
  pres.addSection({ title: 'Notes' });
  let s = slide('STUDY NOTES  ·  SUSTAINABLE MATERIALS', 'Evaluating material options: the answer formula', 'Notes');
  const F = [['PART', 'Name the sub-assembly from the figure.', STY], ['OPTION', 'Name the material or strategy.', STB],
             ['BENEFIT', 'What goes DOWN? energy, CO₂, waste, virgin material, mass.', STY],
             ['LIMITATION', 'What can go wrong, AND why ("because…").', STB], ['VERDICT', 'Is it right for THIS part? Yes or no + reason.', STY]];
  F.forEach(([h, d, f], i) => {
    const x = 0.6 + i * 2.43;
    s.addText(h, { shape: i ? pres.shapes.CHEVRON : pres.shapes.PENTAGON, x, y: 1.6, w: 2.4, h: 0.85, fill: { color: f }, color: INK, bold: true,
                   fontSize: 16, fontFace: THEME.headFontFace, align: 'center', valign: 'middle', objectName: oname('step') });
    dot(s, x + 0.05, 2.6, 0.38, i + 1, i === 3 ? RED : INK, 13);
    T(s, d, { x: x + 0.5, y: 2.58, w: 1.8, h: 0.85, size: 13 });
  });
  card(s, 0.6, 3.6, 7.75, 3.25, WHITE);
  head(s, 'pen', 'One full point, written with the formula', 0.8, 3.72, 7.4, BLUE, 16);
  const tag = (t, c) => [t + '  ', { bold: true, color: c, fontSize: 11 }];
  T(s, [
    [tag('PART', RED), ['The ', {}], B('machine cover'), [' ', {}], tag('OPTION', RED), ['can be made from a ', {}], B('kenaf-fibre composite'), ['. ', {}]],
    [tag('BENEFIT', GREEN), ['Kenaf is a renewable crop and the cover becomes lighter, so ', {}], HL('less fossil-based material'), [' is used. ', {}]],
    [tag('LIMITATION', RED), ['However, plant fibres absorb water ', {}], HL('because'), [' they are full of tiny hollow tubes, so the cover may swell and lose strength in a wet area. ', {}]],
    [tag('VERDICT', BLUE), ['It is suitable, because the cover stays indoors and carries no load.', {}]],
  ], { x: 0.85, y: 4.2, w: 7.3, h: 2.0, size: 14, para: 5 });
  T(s, [[GR('Marks: '), ['usually 1 mark for a benefit + 1 mark for a limitation in each point. ', {}], RD('No part named = no mark.')]],
    { x: 0.85, y: 6.3, w: 7.3, h: 0.45, size: 13 });
  card(s, 8.6, 3.6, 4.13, 3.25, STB, { rot: 1 });
  head(s, 'book', 'How to use these notes', 8.8, 3.75, 3.8);
  T(s, [[B('1  '), ['Learn the key words (slide 2).', {}]], [B('2  '), ['Read the part before you choose (slide 3).', {}]],
        [B('3  '), ['Learn the 6 options: 3 benefits + 3 limitations ', {}], HL('with the reason'), [' (slides 4–8).', {}]],
        [B('4  '), ['Do Practice Problems 1 and 2 on paper, then mark yourself with the scheme (slides 9–12).', {}]]],
    { x: 8.85, y: 4.25, w: 3.7, h: 2.55, size: 13.5, para: 5 });
  notes(s, 'Purpose: students should know exactly what to write when a question asks them to evaluate sustainable material options for parts of a product. ' +
    'Every point follows the same five steps: part, option, benefit, limitation with a reason, verdict. The example uses the kenaf machine cover from the course notes (Chapter 3 case study).');

  // ============================================================ 2 · WORDS
  s = slide('KEY WORDS', 'Words you must get right', 'Notes');
  table(s, [
    ['Word', 'Simple meaning', 'Example'],
    ['Renewable', 'Grows back naturally in a short time (if managed well)', 'Kenaf, flax, wood'],
    ['Recycled', 'Made from waste or used products', 'Aluminium from old cans'],
    ['Recyclable', 'CAN be recycled after use, if a recycling system exists', 'Steel, PP plastic'],
    ['Bio-based', 'Made from plants: tells you the ORIGIN only', 'Plastic from sugar cane'],
    ['Biodegradable', 'Broken down by microbes, only under certain conditions', 'PLA (needs industrial compost)'],
    ['Pre- / post-consumer scrap', 'Waste from the factory / waste after people used the product', 'Machining chips / old car parts'],
    ['Embodied energy', 'Energy used to make the material', 'Primary aluminium ≫ recycled'],
    ['Material utilisation', '% of the raw material that ends up in the good part', '1 kg part from 5 kg bar = 20%'],
  ], { x: 0.6, y: 1.6, w: 7.9, colW: [1.85, 3.6, 2.45], rowH: 0.5, col0: HEX.dk1, size: 13 });
  card(s, 0.6, 6.25, 7.9, 0.6, WHITE, { line: HEX.accent2 });
  T(s, [[RD('Renewable ≠ biodegradable ≠ recyclable. '), ['A bio-based plastic may NOT biodegrade; a renewable fibre in plastic may NOT be recyclable.', {}]]],
    { x: 0.8, y: 6.25, w: 7.55, h: 0.6, size: 13, valign: 'middle' });
  card(s, 8.75, 1.6, 3.98, 5.25, WHITE);
  s.addImage({ path: HERE('fig_chains.png'), x: 8.9, y: 1.72, w: 3.68, h: 1.55, objectName: oname('chains') });
  T(s, [
    [GR('Thermoplastic'), [' (PP, PE, PA, PET): chains are free. Heat lets them slide apart → it ', {}], B('melts'), [' → mould it again. ', {}], GR('Recyclable by remelting.')],
    [RD('Thermoset'), [' (epoxy, polyester in fibreglass): chains are tied into a net. Heat cannot free them → it ', {}], B('burns, it does not melt'), ['. ', {}], RD('Hard to recycle'), [' (only ground into filler).', {}]],
  ], { x: 8.95, y: 3.45, w: 3.6, h: 3.3, size: 13.5, para: 8 });
  notes(s, 'Markers look for these exact words. The most common mistakes: using renewable and biodegradable as if they mean the same, and saying all plastics can be recycled. ' +
    'The picture shows why thermoplastics can be remelted (free chains) and thermosets cannot (cross-linked network).');

  // ============================================================ 3 · READ THE PART
  s = slide('BEFORE YOU CHOOSE', 'Read the part first, then match the option', 'Notes');
  const Q = [['weight', 'Load', 'Does it carry a big or repeated load (rider, crash, vibration)?'],
             ['sun', 'Environment', 'Is it wet, in the sun (UV) or hot (near a motor)?'],
             ['shield', 'Safety', 'If it breaks, can someone get hurt?'],
             ['industry', 'Production & end of life', 'Lots of scrap when made? Needs repair or separation later?']];
  Q.forEach(([ic, h, d], i) => {
    const y = 1.6 + i * 1.12;
    card(s, 0.6, y, 4.3, 1.0, i % 2 ? STB : STY);
    icon(s, ic, 0.78, y + 0.25, 0.48);
    T(s, [[[h, { bold: true, fontFace: THEME.headFontFace }]], [[d, {}]]], { x: 1.42, y: y + 0.08, w: 3.4, h: 0.88, size: 13 });
  });
  const Y = t => [['YES', { bold: true, color: GREEN }], ...(t ? [['  ' + t, {}]] : [])];
  const Cr = t => [['CARE', { bold: true, color: AMBER }], ['  ' + t, {}]];
  const No = t => [['NO', { bold: true, color: RED }], ...(t ? [['  ' + t, {}]] : [])];
  table(s, [
    ['Option', 'Light cover / trim', 'Load-bearing frame or bracket', 'Wet / outdoor', 'Hot area'],
    ['Natural-fibre composite', Y(), No(), Cr('seal it'), No()],
    ['Recycled thermoplastic', Y(), Cr('light loads only'), Cr('add UV stabiliser'), No('creeps')],
    ['Recycled aluminium / steel', Y(), Cr('test + certify'), Cr('check corrosion'), Y()],
    ['Near-net-shape / 3D print', Cr('costly for simple parts'), Cr('check fatigue'), Y(), Y()],
  ], { x: 5.15, y: 1.6, w: 7.58, colW: [2.1, 1.4, 1.5, 1.38, 1.2], rowH: [0.6, 0.62, 0.62, 0.62, 0.62], col0: HEX.dk1, size: 12.5 });
  T(s, [[GR('YES'), [' = good match   ', {}], [['CARE'][0], { bold: true, color: AMBER }], [' = only with care or testing   ', {}], RD('NO'), [' = avoid', {}]]],
    { x: 5.15, y: 4.75, w: 7.58, h: 0.3, size: 12.5 });
  card(s, 5.15, 5.15, 7.58, 0.95, WHITE);
  T(s, [[B('Closed-loop scrap recovery'), [' → any part that makes many chips or offcuts (machined or stamped parts).', {}]],
        [B('Design for disassembly'), [' → any part that needs repair, a battery change or separation at end of life.', {}]]],
    { x: 5.35, y: 5.22, w: 7.25, h: 0.85, size: 13, para: 3 });
  card(s, 0.6, 6.12, 12.13, 0.73, STY, { rot: 0 });
  icon(s, 'list', 0.78, 6.27, 0.42);
  T(s, [[B('Before you finish each point:  '), ['☐ part named   ☐ option named   ☐ benefit   ☐ limitation ', {}], HL('+ because'), ['   ☐ verdict', {}]]],
    { x: 1.35, y: 6.12, w: 11.2, h: 0.73, size: 15, valign: 'middle' });
  notes(s, 'The same material can be a good or a bad answer depending on the part. Teach students to check load, environment and safety first. ' +
    'A safety-critical, load-bearing part should not get a natural-fibre composite or recycled thermoplastic. Strategies 5 and 6 are about the process and the joints, so they fit almost any part.');

  // ============================================================ 4-7 · OPTION CARDS
  optionSlide(1, 'Natural-fibre composite', {
    icon: 'seedling',
    what: [[['Plant fibres (kenaf, jute, flax, hemp) held together by a plastic. Like fibreglass, but the glass is replaced by plant fibre.', {}]],
           [B('Best for: '), ['light, indoor, non-load-bearing covers, trim and panels.', {}]]],
    benefits: [[B('Renewable fibre: '), ['it grows again, so less glass fibre and fossil-based material is used.', {}]],
               [B('Light (low density): '), ['a lighter part needs less energy to move, e.g. in a vehicle.', {}]],
               [B('Uses farm crops and residues: '), ['adds value to agricultural resources.', {}]]],
    lims: [['Absorbs water', 'Plant fibres are full of tiny hollow tubes that pull in water', 'The fibre swells and the fibre–plastic bond breaks', 'Part loses strength and changes shape when wet'],
           ['Lower and uneven strength', 'Every crop grows differently (soil, rain, season)', 'Fibre length and strength change from batch to batch', 'Cannot be trusted for big or repeated loads'],
           ['Hard to recycle', 'Fibre and plastic are locked together', 'They cannot be separated at end of life', 'Often ends in landfill or is burned']],
    dont: ['"It is renewable, so it is biodegradable."'],
    sample: [['The ', {}], B('interior panel'), [' can use a flax-fibre composite because flax is renewable and light, so less fossil material is used. However, the fibres absorb water, which weakens the fibre–plastic bond, so the panel must stay dry and carry no load.', {}]],
    notes: 'Course notes 3.3.1 and C1.1. Three limitations to remember, each with its reason: water absorption (hollow fibres), uneven strength (natural variation), hard to recycle (fibre and matrix locked together). Renewable does not mean biodegradable: the plastic matrix may not break down.',
  });
  optionSlide(2, 'Recycled thermoplastic', {
    icon: 'bottle',
    what: [[['Plastic that softens when heated (PP, PE, PA, PET). Waste plastic is sorted, cleaned, shredded, melted and moulded again.', {}]],
           [B('Best for: '), ['covers, housings, fenders, clips and trim with light loads at normal temperature.', {}]]],
    benefits: [[B('Can be remelted: '), ['moulded again and again, so less new plastic is made from oil.', {}]],
               [B('Less landfill: '), ['plastic waste, factory offcuts and rejects are reground and reused.', {}]],
               [B('Recyclable again: '), ['a one-plastic part can be recycled again at end of life (a thermoset cannot).', {}]]],
    lims: [['Weaker after each recycling', 'Each melting cuts the long chains into shorter ones', 'Short chains hold each other less', 'Part becomes weaker and more brittle'],
           ['Dirty or mixed waste', 'Waste has dirt, paint and other plastic types', 'Different plastics do not mix well', 'Weak spots and uneven quality between batches'],
           ['Weak when hot or under long load', 'Chains are not tied, so they slide when warm; sunlight (UV) attacks them', 'Part slowly bends (creep) and turns brittle', 'Not for hot, high-load or safety parts']],
    dont: ['"All plastics can be recycled." / "Thermosets can be remelted."'],
    sample: [['The ', {}], B('bin lid'), [' can be moulded from recycled PP because it can be remelted, which cuts virgin plastic and landfill waste. However, each melting shortens the polymer chains, so it is weaker; this is acceptable because the lid carries almost no load.', {}]],
    notes: 'Course notes 3.3.5 and C5.1. The key contrast is thermoplastic (remeltable) versus thermoset (cross-linked, not remeltable). Limitations with reasons: chain shortening, contamination and mixing, creep and UV ageing.',
  });
  optionSlide(3, 'Recycled aluminium and steel', {
    icon: 'recycle', benefitH: 1.75,
    what: [[['Metal made from scrap (old cans, car parts, machining chips) instead of from ore: sorted, melted, cleaned, then cast or rolled.', {}]],
           [B('Best for: '), ['frames, brackets and housings, if the grade is tested.', {}]]],
    benefits: [[B('Much less energy and CO₂: '), ['no mining and no making metal from ore.', {}]],
               [B('Light (aluminium): '), ['a lighter product uses less energy in use, e.g. fuel or battery.', {}]],
               [B('Recycled again and again: '), ['metal keeps its value in the loop.', {}]],
               [IT('Notes example: recycled aluminium used about 7.5% of the fossil energy and 5.3% of the GHG of primary aluminium (one study, China 2020). Not a fixed value for every country.')]],
    lims: [['Unwanted elements', 'Scrap comes from many different alloys', 'Iron, copper or zinc mix into the melt', 'Lower corrosion resistance and weldability'],
           ['More defects', 'Dirty scrap brings oil, oxide and gas', 'Small holes (porosity) form in castings', 'Cracks start there, so fatigue life is shorter'],
           ['Needs sorting and testing', 'We must know exactly what is in the metal', 'Scrap is sorted; every batch is tested and certified', 'Extra cost and time']],
    dont: ['"Recycled metal is always as good as new metal."'],
    sample: [['The ', {}], B('motor bracket'), [' can be cast from recycled aluminium because it needs far less energy than primary aluminium. However, mixed scrap brings unwanted elements and porosity, which lower fatigue strength, so each batch must be tested.', {}]],
    notes: 'Course notes 3.3.3, C3.2 and 3.3.4. The 7.5% and 5.3% values are from one life-cycle study; students should not quote them as universal. Limitations with reasons: tramp elements, porosity from dirty scrap, sorting and certification cost.',
  });
  optionSlide(4, 'Near-net-shape and additive manufacturing (3D printing)', {
    icon: 'cube',
    what: [[['Make the part close to its final shape first (casting, forging, 3D printing), so little metal is cut away. A 1 kg part machined from a 5 kg bar = 4 kg of chips.', {}]],
           [B('Best for: '), ['complex brackets and mounts.', {}]]],
    benefits: [[B('High material utilisation: '), ['little scrap and swarf.', {}]],
               [B('Less machining: '), ['less machining energy, coolant and tool wear.', {}]],
               [B('Light shapes (3D printing): '), ['optimised, hollow or lattice shapes with no special tooling.', {}]]],
    lims: [['Slow, high energy per part (3D print)', 'The part is built layer by layer, often with a laser or arc', 'One part can take hours', 'High energy and cost per part'],
           ['Not equally strong in all directions (3D print)', 'Layers bond to each other less strongly than inside a layer', 'A weak plane forms between layers', 'Risky under repeated (fatigue) load; must be tested'],
           ['Costly tooling (casting / forging)', 'A mould or die must be made first', 'High start-up cost', 'Only pays off for large production numbers']],
    dont: ['"3D printing is always greener." Compare energy per GOOD part.'],
    sample: [['The ', {}], B('mounting bracket'), [' can be made near-net-shape by casting, because little metal is machined away, which cuts scrap and machining energy. However, the die is expensive, so it only pays off at high volume.', {}]],
    notes: 'Course notes 3.2 (manufacturing route), 4.2.5 and 5.3.5 (additive manufacturing limitations). The fair comparison is energy per good part, not machine power. Surface finish and support or powder removal are extra limitations students may add.',
  });

  // ============================================================ 8 · OPTIONS 5 & 6
  s = slide('OPTIONS 5 AND 6 OF 6  ·  STRATEGIES, NOT MATERIALS', 'Closed-loop scrap recovery and design for disassembly', 'Notes');
  const half = (x, ic, title, what, ben, lims, fill) => {
    card(s, x, 1.6, 5.95, 5.25, WHITE);
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.6, w: 5.95, h: 0.6, fill: { color: fill }, line: { type: 'none' }, objectName: oname('band') });
    head(s, ic, title, x + 0.2, 1.7, 5.6, INK, 16);
    T(s, what, { x: x + 0.25, y: 2.32, w: 5.5, h: 0.95, size: 13 });
    T(s, [[GR('Benefits')]], { x: x + 0.25, y: 3.28, w: 5.5, h: 0.3, size: 14 });
    T(s, ben, { x: x + 0.25, y: 3.6, w: 5.5, h: 1.0, size: 13, bullet: true, para: 1 });
    T(s, [[RD('Limitations: cause → effect')]], { x: x + 0.25, y: 4.65, w: 5.5, h: 0.3, size: 14 });
    T(s, lims.map(([h, d]) => [B(h + ': '), [d, {}]]), { x: x + 0.25, y: 4.97, w: 5.5, h: 1.85, size: 13, bullet: true, para: 3 });
  };
  half(0.6, 'industry', '5 · Closed-loop scrap recovery',
    [[['Factory scrap (chips, offcuts, rejects) is collected, cleaned and fed back into production. E.g. aluminium chips → feedstock for 3D printing (WAAM) or solid-state recycling.', {}]]],
    [[B('Clean pre-consumer scrap: '), ['known alloy, so high-quality recycled metal', {}]], [B('Less new material '), ['bought from mining', {}]],
     [B('Less waste '), ['sent out, and lower material cost', {}]]],
    [['Dirty scrap', 'chips carry cutting oil and coolant → must be cleaned → cleaning uses energy, water and chemicals'],
     ['Oxidation', 'small chips have a large surface that oxidises → oxide enters the new metal → lower quality'],
     ['Must pay off', 'collecting and cleaning cost money → with little scrap it can cost more than new material']], STY);
  half(6.78, 'screw', '6 · Design for disassembly (DfD)',
    [[['Join parts with screws, bolts and clips instead of glue or welds; use fewer material types and label the plastics, so parts can be repaired, reused or recycled.', {}]]],
    [[B('Easy repair: '), ['change one part, so the product lasts longer', {}]], [B('Clean separation: '), ['higher-quality recycling', {}]],
     [B('Modules '), ['can be remanufactured and reused', {}]]],
    [['Taking apart ≠ recycled', 'if no collection system or recycler exists → the parts still go to landfill'],
     ['More parts and weight', 'screws and clips add parts and need space → heavier, longer assembly'],
     ['Joints can loosen or leak', 'screws loosen with vibration and glue no longer seals → water gets in, the part is less stiff']], STB);
  notes(s, 'Course notes C2.1 and 4.4.1 (aluminium chips to additive manufacturing feedstock), 5.2.4 and 5.2.5 (design for disassembly and recycling). ' +
    'These two are strategies, so students should still name the specific part they apply to. Key warning: disassembly does not guarantee recycling.');

  // ============================================================ 9-10 · PRACTICE 1
  pres.addSection({ title: 'Practice' });
  s = slide('PRACTICE PROBLEM 1  ·  6 MARKS  ·  ABOUT 12 MINUTES', 'E-scooter sub-assemblies', 'Practice');
  card(s, 0.6, 1.6, 7.1, 5.25, WHITE);
  s.addImage({ path: HERE('fig_escooter.png'), x: 0.7, y: 1.68, w: 6.9, h: 4.44, objectName: oname('fig-p1') });
  T(s, [[B('Figure P1: '), ['Exploded view of an electric scooter', {}]]], { x: 0.8, y: 6.3, w: 6.7, h: 0.4, size: 13, align: 'center' });
  card(s, 7.95, 1.6, 4.78, 4.15, STY, { rot: 0.6 });
  T(s, [[['Figure P1 shows the exploded view of the main sub-assemblies of a commercial electric scooter. To reduce the carbon footprint of urban transport, scooter makers are replacing virgin plastics and primary aluminium with recycled thermoplastics, natural-fibre composites and recycled aluminium alloys, and are using screw-and-clip joints instead of adhesives, to cut battery energy use and factory waste. ', {}],
          HL('Evaluate THREE (3)'), [' sustainable material applications or recovery strategies that can be implemented on specific sub-assemblies shown in Figure P1 in terms of their environmental benefits and engineering limitations.', {}]],
        [['(6 marks)', { bold: true, color: RED }]]],
    { x: 8.2, y: 1.78, w: 4.3, h: 3.85, size: 14 });
  card(s, 7.95, 5.95, 4.78, 0.9, WHITE);
  icon(s, 'bulb', 8.1, 6.1, 0.4);
  T(s, [[B('Tip: '), ['3 different parts. Which parts carry the rider? Check slide 3 before you choose.', {}]]], { x: 8.62, y: 5.98, w: 4.0, h: 0.84, size: 13, valign: 'middle' });
  notes(s, 'Give 12 minutes. Students write three points with the formula: part, option, benefit, limitation with a reason, verdict. Then they mark themselves with the next slide.');

  s = slide('ANSWER SCHEME  ·  PRACTICE PROBLEM 1', 'Three model points (2 marks each)', 'Practice');
  card(s, 0.6, 1.55, 12.13, 0.62, STB);
  T(s, [[B('Per point: '), GR('1 m environmental benefit'), [' + ', {}], RD('1 m engineering limitation with a reason'), ['.  The sub-assembly must be named, or no mark.  Limitation with no reason: ½ m.', {}]]],
    { x: 0.8, y: 1.55, w: 11.8, h: 0.62, size: 13.5, valign: 'middle' });
  table(s, [
    ['Sub-assembly', 'Option', 'Environmental benefit (1 m)', 'Engineering limitation + why (1 m)'],
    ['Front Fender', 'Recycled thermoplastic (PP)', 'Can be remelted and moulded again, so less virgin plastic from oil and less plastic waste to landfill.',
     'Each melting shortens the polymer chains and sunlight makes it brittle, so impact strength drops. OK here: the fender carries almost no load.'],
    ['Main Frame', 'Recycled aluminium alloy', 'Needs only a small part of the energy and CO₂ of primary aluminium; a light frame also uses less battery energy per km.',
     'Mixed scrap adds unwanted elements and porosity, which lower fatigue strength and weldability. The frame carries the rider, so every batch must be tested.'],
    ['Battery Case', 'Design for disassembly (screws and clips, no glue)', 'The battery can be removed, replaced and recycled, so the scooter lasts longer and battery metals are recovered.',
     'Screwed joints can loosen with vibration and let rain in, because there is no glue seal; it needs gaskets and more parts.'],
  ], { x: 0.6, y: 2.32, w: 12.13, colW: [1.6, 2.15, 4.0, 4.38], rowH: [0.4, 0.85, 0.85, 0.85], col0: HEX.dk1, size: 13 });
  card(s, 0.6, 5.55, 7.6, 1.3, WHITE);
  head(s, 'check', 'Also accept (examples)', 0.78, 5.62, 7.3, GREEN, 14);
  T(s, [[B('Foot Deck'), [' → natural-fibre top layer on an aluminium base (renewable / absorbs water, must be sealed) · ', {}],
         B('Motor Hub Bracket'), [' → near-net-shape casting or 3D print (less machining scrap / weaker between layers) · ', {}],
         B('Handlebar & Stem'), [' → recycled aluminium · frame tube offcuts → closed-loop scrap recovery.', {}]]],
    { x: 0.8, y: 6.02, w: 7.25, h: 0.8, size: 12 });
  card(s, 8.4, 5.55, 4.33, 1.3, WHITE, { line: HEX.accent2 });
  icon(s, 'warn', 8.55, 5.68, 0.36);
  T(s, [[RD("Marker's note: "), ['Main Frame and Handlebar & Stem carry the rider. Do NOT accept natural-fibre or recycled thermoplastic there.', {}]]],
    { x: 9.0, y: 5.62, w: 3.6, h: 1.18, size: 12.5 });
  notes(s, 'Each model point follows the formula. Marks: 1 benefit + 1 limitation per point, 3 points, maximum 6. A point is not credited if the sub-assembly is not named. ' +
    'A limitation without a reason gets half a mark. Safety-critical parts must not get weak materials: this checks that students read the part first.');

  // ============================================================ 11-12 · PRACTICE 2
  s = slide('PRACTICE PROBLEM 2  ·  10 MARKS  ·  ABOUT 20 MINUTES', 'Car front door sub-assemblies', 'Practice');
  card(s, 0.6, 1.6, 7.55, 4.15, WHITE);
  s.addImage({ path: HERE('fig_cardoor.png'), x: 0.72, y: 1.66, w: 7.3, h: 3.65, objectName: oname('fig-p2') });
  T(s, [[B('Figure P2: '), ['Exploded view of a car front door', {}]]], { x: 0.8, y: 5.34, w: 7.2, h: 0.36, size: 13, align: 'center' });
  card(s, 0.6, 5.95, 7.55, 0.9, WHITE);
  icon(s, 'bulb', 0.78, 6.1, 0.4);
  T(s, [[B('Tip: '), ['use 5 different parts. Two of these parts protect people in a crash: check slide 3.', {}]]], { x: 1.3, y: 5.98, w: 6.7, h: 0.84, size: 13, valign: 'middle' });
  card(s, 8.4, 1.6, 4.33, 5.25, STY, { rot: 0.6 });
  T(s, [[['Figure P2 shows the exploded view of a passenger car front door and its sub-assemblies. To meet vehicle emission targets, car makers are replacing stamped steel and glass-fibre thermoset panels with recycled aluminium, recyclable thermoplastic composites, natural-fibre trim panels and near-net-shape cast or 3D-printed brackets, to reduce vehicle mass and press-shop scrap. ', {}],
          HL('Evaluate FIVE (5)'), [' sustainable material applications or recovery strategies that can be implemented on specific sub-assemblies shown in Figure P2 in terms of their environmental benefits and engineering limitations.', {}]],
        [['(10 marks)', { bold: true, color: RED }]]],
    { x: 8.62, y: 1.78, w: 3.9, h: 4.95, size: 14 });
  notes(s, 'Give 20 minutes. Five points, each on a different sub-assembly. The side-impact beam and hinge brackets are safety-critical.');

  s = slide('ANSWER SCHEME  ·  PRACTICE PROBLEM 2', 'Five model points (2 marks each)', 'Practice');
  card(s, 0.6, 1.55, 7.3, 0.7, STB);
  T(s, [[B('Per point: '), GR('1 m benefit'), [' + ', {}], RD('1 m limitation with a reason'), ['. Part must be named. No reason: ½ m.', {}]]],
    { x: 0.8, y: 1.55, w: 7.0, h: 0.7, size: 13, valign: 'middle' });
  card(s, 8.1, 1.55, 4.63, 0.7, WHITE, { line: HEX.accent2 });
  T(s, [[RD("Marker's note: "), ['beam and hinges are safety parts: no natural fibre or recycled thermoplastic there.', {}]]],
    { x: 8.25, y: 1.55, w: 4.4, h: 0.7, size: 12, valign: 'middle' });
  table(s, [
    ['Sub-assembly', 'Option', 'Environmental benefit (1 m)', 'Engineering limitation + why (1 m)'],
    ['Outer Door Skin', 'Recycled aluminium sheet (instead of steel)', 'Lighter door → less fuel or battery energy per km; recycled aluminium needs far less energy than primary.',
     'Unwanted elements from mixed scrap lower formability and corrosion resistance, so the sheet may crack when pressed; scrap must be sorted by grade.'],
    ['Inner Door Frame', 'Recyclable thermoplastic composite (e.g. glass-fibre PP) instead of thermoset', 'Can be remelted and recycled at end of life; trimming scrap is reground and moulded again.',
     'Chains are not tied, so it softens and creeps when hot (car parked in the sun); stiffness also drops after each recycling.'],
    ['Interior Trim Panel', 'Natural-fibre (kenaf or flax) composite', 'Renewable fibre and a lighter panel → less fossil material and lower vehicle mass.',
     'Fibres absorb moisture in a humid car interior, which weakens the fibre–plastic bond; fibre and plastic are hard to separate at end of life.'],
    ['Hinge Brackets', 'Near-net-shape forging or casting', 'Little metal is cut away, so less machining scrap, coolant and machining energy.',
     'The die is costly, so it needs high volume; a 3D-printed hinge would be weaker between layers, so fatigue must be tested.'],
    ['Side-Impact Beam', 'Recycled high-strength steel + press offcuts returned to the mill', 'Scrap-based steel needs much less energy than steel from iron ore; clean offcuts of known grade stay in the loop.',
     'Copper or tin from mixed scrap can lower toughness; the beam protects people in a crash, so it needs strict testing and certification.'],
  ], { x: 0.6, y: 2.38, w: 12.13, colW: [1.6, 2.3, 3.9, 4.33], rowH: [0.36, 0.8, 0.8, 0.8, 0.8, 0.8], col0: HEX.dk1, size: 12 });
  notes(s, 'Five points, 2 marks each, maximum 10. Also accept: Window Regulator Bracket as a bolted or clipped module for repair (design for disassembly), or a recycled thermoplastic regulator bracket (light load). ' +
    'Do not accept natural-fibre or recycled thermoplastic for the side-impact beam or hinge brackets. A point without a named part gets no mark.');

  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');
  await applyTheme(OUT, THEME);
  console.log('wrote', OUT);
})();
