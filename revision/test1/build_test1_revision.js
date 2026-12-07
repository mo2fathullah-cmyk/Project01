// Test 1 Revision deck (MMJ46102 Design for Sustainability): tips, hints, key points and 4 practice questions.
// "Study notes" look: paper background, sticky notes, highlighter, red/green pen.
//   NODE_PATH=<dir with pptxgenjs, react-icons, react, react-dom, sharp> node build_test1_revision.js <logo.png> <out.pptx>
const pptxgen = require('pptxgenjs');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const sharp = require('sharp');
const fa = require('react-icons/fa6');
const path = require('path');

const [LOGO, OUT] = process.argv.slice(2);
const PAPER = path.join(__dirname, 'paper.png');

const THEME = {
  name: 'Study Notes', headFontFace: 'Bookman Old Style', bodyFontFace: 'Calibri',
  colors: { dk1: '1F2A44', lt1: 'FFFFFF', dk2: '5B6478', lt2: 'FBFAF5',
            accent1: 'FFE45C', accent2: 'D94F3D', accent3: '2E8B57', accent4: '2F6DB5',
            accent5: 'FFF0A0', accent6: 'D6E9FA', hlink: '2F6DB5', folHlink: '6B4FA0' },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = 'Test 1 Revision: Tips, Hints and Key Points';
pres.subject = 'MMJ46102 Design for Sustainability';
const C = pres.SchemeColor;
const INK = C.text1, PENCIL = C.text2, WHITE = C.background1, PAPERC = C.background2;
const HIL = C.accent1, RED = C.accent2, GREEN = C.accent3, BLUE = C.accent4, STY = C.accent5, STB = C.accent6;

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: 'COVER', background: { path: PAPER },
  objects: [
    { image: { x: 0.6, y: 0.45, w: 1.6, h: 0.75, path: LOGO } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 2.25, w: 7.4, h: 1.5, fontSize: 48, bold: true,
                                color: INK, margin: 0, valign: 'top', align: 'left' }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'CONTENT', background: { path: PAPER },
  objects: [
    { image: { x: 11.7, y: 0.28, w: 1.05, h: 0.49, path: LOGO } },
    { placeholder: { options: { name: 'kicker', type: 'body', x: 0.6, y: 0.3, w: 10.8, h: 0.32, fontSize: 12, bold: true,
                                color: RED, margin: 0, valign: 'top', charSpacing: 1 }, text: '' } },
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.64, w: 11.0, h: 0.72, fontSize: 30, bold: true,
                                color: INK, margin: 0, valign: 'top', align: 'left' }, text: '' } },
    { text: { text: 'MMJ46102 Design for Sustainability  ·  Test 1 Revision',
              options: { x: 0.6, y: 7.0, w: 8.0, h: 0.3, fontSize: 10, color: PENCIL, margin: 0 } } },
  ],
  slideNumber: { x: 12.25, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: HEX.dk2, align: 'right' },
});

// ------------------------------------------------------------------ helpers
const ICON = {};
async function loadIcons(spec) {
  for (const [key, name, color] of spec) {
    const svg = renderToStaticMarkup(React.createElement(fa[name], { color: '#' + color, size: 256 }));
    const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
    ICON[key] = 'image/png;base64,' + buf.toString('base64');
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
// text box; paras = string | array of paragraphs; a paragraph = string | array of runs [text, opts]
function T(s, paras, o) {
  const runs = [];
  const P = Array.isArray(paras) ? paras : [paras];
  P.forEach((p, i) => {
    const rr = typeof p === 'string' ? [[p, {}]] : p;
    rr.forEach((r, j) => {
      const [t, ro] = typeof r === 'string' ? [r, {}] : r;
      const opt = { ...ro };
      if (j === rr.length - 1 && i < P.length - 1) opt.breakLine = true;
      if (o.bullet && j === 0) opt.bullet = o.bullet === true ? { indent: 15 } : o.bullet;
      if (o.para) opt.paraSpaceAfter = o.para;
      runs.push({ text: t, options: opt });
    });
  });
  s.addText(runs, { x: o.x, y: o.y, w: o.w, h: o.h, fontSize: o.size || 14, color: o.color || INK, bold: !!o.bold,
                    align: o.align || 'left', valign: o.valign || 'top', margin: o.margin ?? 0, isTextBox: true,
                    fontFace: o.font, objectName: oname('text'), lineSpacingMultiple: o.ls || 1.0 });
}
const B = t => [t, { bold: true }];
const HL = t => [t, { highlight: HEX.accent1, bold: true }];
const RD = t => [t, { color: RED, bold: true }];
const GR = t => [t, { color: GREEN, bold: true }];
const BL = t => [t, { color: BLUE, bold: true }];

function card(s, x, y, w, h, fill = WHITE, o = {}) {
  s.addShape(o.shape || pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill, transparency: o.tr || 0 },
    line: o.line ? { color: o.line, width: o.lw || 1 } : { type: 'none' }, rotate: o.rot || 0,
    shadow: o.noShadow ? undefined : shadow(), objectName: oname(o.name || 'card'), rectRadius: o.radius });
}
const sticky = (s, x, y, w, h, fill = STY, rot = 0) => card(s, x, y, w, h, fill, { rot, name: 'sticky' });
function icon(s, key, x, y, d) { s.addImage({ data: ICON[key], x, y, w: d, h: d, objectName: oname('icon-' + key) }); }
function dot(s, x, y, d, label, fill = INK, color = WHITE, size = 14) {
  s.addText(String(label), { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: fill }, color, fontSize: size, bold: true,
                             align: 'center', valign: 'middle', margin: 0, objectName: oname('dot') });
}
function arrow(s, x1, y1, x2, y2, color = PENCIL, w = 2) {
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1, line: { color, width: w, endArrowType: 'triangle' }, objectName: oname('arrow') });
}
function line(s, x1, y1, x2, y2, color = PENCIL, w = 1.5, dash) {
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    line: { color, width: w, dashType: dash || 'solid' }, objectName: oname('line') });
}
function table(s, rows, o) {
  const data = rows.map((r, i) => r.map((c, j) => {
    const runs = (Array.isArray(c) ? c : [c]).map(x => typeof x === 'string' ? { text: x } : { text: x[0], options: x[1] });
    return { text: runs, options: {
      bold: i === 0 || (o.boldCol0 !== false && j === 0), color: i === 0 ? WHITE : INK,
      fill: { color: i === 0 ? INK : (o.fills && o.fills[i]) || (i % 2 ? WHITE : PAPERC) },
      fontSize: i === 0 ? (o.hsize || o.size || 14) : (o.size || 14), valign: 'middle', margin: [3, 6, 3, 6] } };
  }));
  s.addTable(data, { x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH, border: { type: 'solid', color: 'D5DCE6', pt: 0.75 },
                     objectName: oname('table'), autoPage: false });
}
// labelled box: heading + body on a card
function box(s, x, y, w, h, head, body, o = {}) {
  card(s, x, y, w, h, o.fill || WHITE, { rot: o.rot });
  let tx = x + 0.2;
  if (o.icon) { icon(s, o.icon, x + 0.2, y + 0.18, 0.42); tx = x + 0.75; }
  T(s, [[[head, { bold: true, color: o.hc || INK }]]], { x: tx, y: y + 0.15, w: w - (tx - x) - 0.15, h: 0.5, size: o.hsize || 16, valign: 'middle' });
  T(s, body, { x: x + 0.2, y: y + 0.72, w: w - 0.4, h: h - 0.85, size: o.size || 14, bullet: o.bullet, para: o.para ?? 3 });
}
function notes(s, t) { s.addNotes(t); }

// question-style (section opener) slide
function questionStyles(n, of, area, items, hint, section, noteText) {
  const s = slide(`SECTION ${n} OF ${of}  ·  QUESTION STYLES`, `${area}: how they ask`, section);
  sticky(s, 0.6, 1.6, 3.55, 5.15, n % 2 ? STY : STB, -1.5);
  T(s, [[['SECTION', { bold: true, color: PENCIL, fontSize: 14 }]], [[String(n), { bold: true, color: RED, fontSize: 96, fontFace: THEME.headFontFace }]],
        [[area, { bold: true, color: INK, fontSize: 20, fontFace: THEME.headFontFace }]]],
    { x: 0.9, y: 1.85, w: 3.0, h: 2.9 });
  icon(s, 'bulb', 0.95, 4.85, 0.42);
  T(s, [[['HINT  ', { bold: true, color: RED }], [hint, {}]]], { x: 1.45, y: 4.85, w: 2.45, h: 1.75, size: 14 });
  const gap = items.length > 9 ? 0.46 : 0.6;
  T(s, [[['They often ask you to…', { bold: true, color: PENCIL }]]], { x: 4.55, y: 1.6, w: 8.0, h: 0.35, size: 14 });
  items.forEach((it, i) => {
    const y = 2.05 + i * gap;
    const star = it.startsWith('★');
    icon(s, star ? 'star' : 'pen', 4.55, y + 0.04, 0.28);
    const t = star ? it.slice(1).trim() : it;
    T(s, [star ? [[t, { highlight: HEX.accent1, bold: true }]] : [[t, {}]]], { x: 4.98, y, w: 7.75, h: gap, size: items.length > 9 ? 14 : 15 });
  });
  notes(s, noteText);
  return s;
}
function practiceQ(n, title, section, scenario, parts, marks, mins, draw) {
  const s = slide(`PRACTICE ${n}  ·  TRY IT  ·  ${marks} MARKS  ·  ${mins} MIN`, title, section);
  sticky(s, 0.6, 1.6, 2.6, 2.2, STY, -2);
  icon(s, 'pencil', 1.5, 1.8, 0.8);
  T(s, [[['TRY IT', { bold: true, fontSize: 24, fontFace: THEME.headFontFace }]], [[`${marks} marks · ${mins} min`, { bold: true, color: RED }]]],
    { x: 0.75, y: 2.7, w: 2.3, h: 0.95, align: 'center', size: 15 });
  T(s, [[['On paper first. Then compare with the answer slide.', { italic: true, color: PENCIL }]]], { x: 0.65, y: 4.1, w: 2.5, h: 1.0, size: 14 });
  card(s, 3.5, 1.6, 9.23, 5.15, WHITE);
  T(s, scenario, { x: 3.8, y: 1.8, w: 8.65, h: 1.3, size: 16 });
  const yParts = draw ? draw(s) : 3.2;
  parts.forEach((p, i) => {
    T(s, [[[`(${String.fromCharCode(97 + i)})  `, { bold: true, color: RED }], [p[0], {}], [`  (${p[1]}\u00A0marks)`, { bold: true, color: RED }]]],
      { x: 3.8, y: yParts + i * 0.78, w: 8.65, h: 0.72, size: 16 });
  });
  return s;
}

// ------------------------------------------------------------------ build
(async () => {
  await loadIcons([
    ['pen', 'FaPenToSquare', HEX.dk2], ['star', 'FaStar', 'D9A400'], ['bulb', 'FaLightbulb', 'D9A400'], ['pencil', 'FaPencil', HEX.dk1],
    ['check', 'FaCircleCheck', HEX.accent3], ['cross', 'FaCircleXmark', HEX.accent2], ['warn', 'FaTriangleExclamation', HEX.accent2],
    ['metric', 'FaChartLine', HEX.dk1], ['system', 'FaDiagramProject', HEX.dk1], ['select', 'FaScaleBalanced', HEX.dk1],
    ['recycle', 'FaRecycle', HEX.accent3], ['leaf', 'FaLeaf', HEX.accent3], ['coins', 'FaCoins', HEX.dk1], ['people', 'FaUsers', HEX.dk1],
    ['filter', 'FaFilter', HEX.dk1], ['gears', 'FaGears', HEX.dk1], ['flask', 'FaFlask', HEX.dk1], ['shield', 'FaUserShield', HEX.dk1],
    ['wind', 'FaWind', HEX.dk1], ['industry', 'FaIndustry', HEX.dk1], ['search', 'FaMagnifyingGlass', HEX.dk1], ['seedling', 'FaSeedling', HEX.accent3],
    ['rotate', 'FaRotate', HEX.accent3], ['down', 'FaArrowTrendDown', HEX.accent2], ['up', 'FaArrowTrendUp', HEX.accent4],
    ['helmet', 'FaHelmetSafety', HEX.dk1], ['ruler', 'FaRulerCombined', HEX.dk1], ['flag', 'FaFlagCheckered', HEX.dk1],
    ['table', 'FaTableColumns', HEX.dk1], ['list', 'FaListOl', HEX.dk1], ['target', 'FaBullseye', HEX.accent2], ['book', 'FaBookOpen', HEX.dk1],
    ['trash', 'FaTrashCan', HEX.dk1], ['water', 'FaDroplet', HEX.accent4], ['cube', 'FaCubes', HEX.dk1], ['link', 'FaLink', HEX.dk1],
  ]);

  // ============================================================ OPENING
  pres.addSection({ title: 'Opening' });
  let s = pres.addSlide({ masterName: 'COVER', sectionTitle: 'Opening' });
  s.addText('Test 1 Revision', { placeholder: 'title' });
  T(s, [[['MMJ46102 DESIGN FOR SUSTAINABILITY', { bold: true, color: RED, charSpacing: 1 }]]], { x: 0.6, y: 1.75, w: 7.4, h: 0.4, size: 14 });
  T(s, [[['Tips, hints and ', {}], ['key points', { highlight: HEX.accent1 }], [' for structured questions', {}]]],
    { x: 0.6, y: 3.25, w: 7.4, h: 0.6, size: 24, font: THEME.headFontFace });
  T(s, [[['AP Ir Dr Mohd Fathullah Ghazali', { bold: true }]], 'Faculty of Mechanical Engineering & Technology', 'Universiti Malaysia Perlis (UniMAP)'],
    { x: 0.6, y: 5.3, w: 7.0, h: 1.2, size: 14, color: PENCIL });
  sticky(s, 8.7, 1.4, 3.9, 2.45, STY, 2.5);
  T(s, [[['TODAY', { bold: true, color: RED }]], [['4 topic areas', { bold: true }]], [['How questions are asked', { bold: true }]],
        [['Hints that earn marks', { bold: true }]], [['4 practice questions', { bold: true }]]],
    { x: 9.0, y: 1.6, w: 3.4, h: 2.1, size: 16, bullet: false, para: 2 });
  sticky(s, 8.3, 4.2, 3.6, 2.1, STB, -2);
  icon(s, 'pencil', 8.55, 4.45, 0.45);
  T(s, [[['Bring a pen.', { bold: true }]], ['Try each practice question on paper before you see the answer.']],
    { x: 9.1, y: 4.4, w: 2.6, h: 1.8, size: 15 });
  notes(s, '[1 min] Purpose: help you prepare for Test 1. We cover the four topic areas, how questions are usually asked, the points that earn marks, and four practice questions with new scenarios.');

  s = slide('WHAT IS COVERED', 'Four topic areas for Test 1', 'Opening');
  const areas = [
    ['metric', '1', 'Foundations of DfS & metrics', ['DfS vs traditional design', 'Absolute vs normalised metrics', 'Metric → result chain', 'Material utilisation, scrap', 'Life-cycle costing, 3 pillars'], STY],
    ['system', '2', 'Systems thinking & risk', ['Systems thinking', 'System boundaries', 'Functional unit', 'Burden shifting', 'Source–pathway–receptor'], STB],
    ['select', '3', 'Sustainable material selection', ['4 dimensions to check', 'Screening → ranking', 'Weighted scoring method', 'Performance index', 'Natural fibres, CNC waste'], STY],
    ['recycle', '4', 'Renewable & recycled materials', ['What makes it sustainable ★', 'Renewable vs recycled ★', 'Bio-based / biodegradable', 'Recycling routes', 'Sub-assembly strategies ★'], STB],
  ];
  areas.forEach(([ic, n, h, pts, f], i) => {
    const x = 0.6 + i * 3.1;
    sticky(s, x, 1.6, 2.85, 4.35, f, [-1.2, 1, -0.8, 1.2][i]);
    dot(s, x + 0.2, 1.82, 0.55, n, INK, WHITE, 18);
    icon(s, ic, x + 2.15, 1.85, 0.5);
    T(s, [[[h, { bold: true, fontFace: THEME.headFontFace }]]], { x: x + 0.2, y: 2.5, w: 2.5, h: 0.8, size: 17 });
    T(s, pts.map(p => p.endsWith('★') ? [[p.slice(0, -2), { highlight: HEX.accent1 }], [' ★', { color: 'D9A400', bold: true }]] : p),
      { x: x + 0.2, y: 3.4, w: 2.55, h: 2.45, size: 14, bullet: true, para: 5 });
  });
  card(s, 0.6, 6.2, 12.1, 0.6, WHITE);
  icon(s, 'list', 0.8, 6.3, 0.4);
  T(s, [[['Structured questions: ', { bold: true }], ['answer every part, (a), (b) … and check the marks for each part.  ', {}],
         ['★', { color: 'D9A400', bold: true }], [' = give these topics extra time.', {}]]], { x: 1.35, y: 6.2, w: 11.2, h: 0.6, size: 15, valign: 'middle' });
  notes(s, '[2 min] These are the four areas. The star marks topics that deserve extra revision time. All four areas are about understanding: explain, differentiate, describe.');

  s = slide('HOW TO READ A QUESTION', 'The command word tells you what to write', 'Opening');
  table(s, [
    ['Command word', 'What the marker wants', 'Quick check'],
    ['Define', 'The exact meaning, in your own words (+ formula or unit if there is one)', 'One clear sentence'],
    ['Explain', 'What it is + why or how (cause → effect)', 'Did I say "because…"?'],
    ['Describe', 'The features or steps, in a logical order', 'Numbered points'],
    ['Differentiate / Distinguish', 'BOTH sides, compared on the SAME aspects', 'A two-column table'],
    ['Clarify', 'Meaning + role + how it differs from a similar term', 'Could a friend mix them up?'],
    ['Justify', 'A clear decision + reasons linked to the facts given', '"Therefore…"'],
    ['Evaluate', 'Benefit + limitation + your judgement', 'Did I give a verdict?'],
  ], { x: 0.6, y: 1.6, w: 8.6, colW: [2.15, 4.2, 2.25], rowH: 0.6, size: 14 });
  sticky(s, 9.55, 1.6, 3.15, 2.45, STY, 2);
  T(s, [[['COUNT THE NUMBER', { bold: true, color: RED }]], [['"FOUR (4)"', { bold: true }], [' = four separate, labelled points. Give exactly that many.', {}]]],
    { x: 9.8, y: 1.8, w: 2.7, h: 2.1, size: 15, para: 6 });
  sticky(s, 9.55, 4.35, 3.15, 2.4, STB, -1.5);
  icon(s, 'pen', 9.8, 4.55, 0.4);
  T(s, [[['Underline', { bold: true }], [' the command word and the number before you write anything.', {}]]], { x: 10.3, y: 4.55, w: 2.2, h: 2.0, size: 15 });
  notes(s, '[3 min] Go through each command word. Most lost marks come from answering a different question: describing when the question says differentiate, or giving three points when it asks for four.');

  s = slide('THE 5-MARK RECIPE', 'Four moves for a full-mark answer', 'Opening');
  const moves = [['DEFINE', 'Say what it is, precisely.', STY], ['EXPLAIN', 'How it works, or why it happens.', STB],
                 ['EXAMPLE', 'A manufacturing example: machining, moulding, stamping, assembly.', STY], ['SO WHAT?', 'Why it matters for sustainability.', STB]];
  moves.forEach(([h, d, f], i) => {
    const x = 0.6 + i * 3.08;
    s.addText(h, { shape: i ? pres.shapes.CHEVRON : pres.shapes.PENTAGON, x, y: 1.65, w: 3.0, h: 1.0, fill: { color: f },
                   color: INK, bold: true, fontSize: 18, fontFace: THEME.headFontFace, align: 'center', valign: 'middle', objectName: oname('move') });
    T(s, d, { x: x + 0.25, y: 2.85, w: 2.55, h: 1.0, size: 15 });
  });
  box(s, 0.6, 4.1, 5.9, 2.65, 'Differentiate? Draw a table', [
    [['Two columns, one row per ', {}], B('aspect'), ['. Same aspect on both sides, e.g. origin, cost, end of life.', {}]],
    [['Then one sentence: ', {}], B('which is better for what, and why.')]], { icon: 'table', para: 8 });
  box(s, 6.8, 4.1, 5.9, 2.65, 'Rough guide to marks', [
    [B('About 1 mark per clear, separate point.')],
    [['5 marks ≈ 5 points ≈ half a page. ', {}], ['A long story with one idea earns 1 mark.', { color: RED }]]], { icon: 'target', para: 8, fill: STY });
  notes(s, '[3 min] Use this recipe for any explain or describe question. For differentiate questions, a table is faster to write and easier to mark. Examples should come from manufacturing: scrap, coolant, moulding, sheet metal, assembly.');

  // ============================================================ SECTION 1
  const S1 = 'Section 1 · Foundations & metrics';
  pres.addSection({ title: S1 });
  questionStyles(1, 4, 'Foundations & metrics', [
    'Explain how DfS differs from traditional design, and why it must start early',
    'Differentiate two kinds of metric, with a non-energy example of each',
    'Clarify the role of five improvement terms, from metric to result',
    'Define a material efficiency metric and state its formula',
    'Explain why scrap must be counted against good (accepted) parts',
    'Describe the criteria for choosing good metrics',
    'Explain life-cycle costing, and the risk of judging by purchase price',
    'Explain the three pillars, with an indicator for each',
  ], 'Use non-energy examples: scrap, coolant, waste, tool cost, injuries.', S1,
  '[2 min] These are the styles of question in this area. Notice the pattern: define, give an example, and explain why it matters.');

  s = slide('SECTION 1  ·  KEY POINTS (1)', 'Design scope, metrics and the improvement chain', S1);
  table(s, [
    ['', 'Traditional design', 'Design for Sustainability'],
    ['Focus', 'Function, quality, safety, upfront cost', [['+ environment, people, ', {}], ['whole-life cost', { highlight: HEX.accent1 }]]],
    ['When', 'Problems fixed after production', [['Built in ', {}], ['from the concept stage', { highlight: HEX.accent1 }]]],
  ], { x: 0.6, y: 1.6, w: 6.6, colW: [1.1, 2.6, 2.9], rowH: 0.62, size: 14 });
  box(s, 7.5, 1.6, 5.23, 2.15, 'Absolute vs normalised', [
    [B('Absolute: '), ['total amount, e.g. kg scrap per month', {}]],
    [B('Normalised: '), ['per unit of output, e.g. g scrap per good part', {}]],
    [GR('Normalise when production volume changes: it is a fair comparison.')]], { icon: 'metric', para: 4, size: 14 });
  T(s, [[['The improvement chain', { bold: true, fontFace: THEME.headFontFace }]]], { x: 0.6, y: 3.95, w: 6, h: 0.4, size: 17 });
  const chain = [['METRIC', 'what you measure', 'litres of coolant used'], ['INDICATOR', 'metric in context (a ratio)', 'L per 1,000 parts'],
                 ['BASELINE', 'starting point before the change', '12 L per 1,000 parts'], ['TARGET', 'goal + deadline', '9 L per 1,000 parts by 2027'],
                 ['RESULT', 'measured after the change', '10 L: better, not there yet']];
  chain.forEach(([h, d, e], i) => {
    const x = 0.6 + i * 2.47, y = 4.45 + (4 - i) * 0.12;
    sticky(s, x, y, 2.2, 2.3 - (4 - i) * 0.12, i % 2 ? STB : STY);
    T(s, [[[h, { bold: true, color: RED }]], [[d, { bold: true }]], [[e, { italic: true, color: PENCIL }]]], { x: x + 0.12, y: y + 0.1, w: 1.98, h: 2.0, size: 14, para: 4 });
    if (i < 4) arrow(s, x + 2.22, y + 0.6, x + 2.45, y + 0.5, INK, 2);
  });
  notes(s, '[4 min] DfS widens the design scope and moves decisions to the start. Normalised metrics allow fair comparison when volume changes. The five terms form a chain: you measure a metric, put it in context as an indicator, record the baseline, set a target with a deadline, then measure the result after the change.');

  s = slide('SECTION 1  ·  KEY POINTS (2)', 'Formulas, criteria, cost and the 3 pillars', S1);
  card(s, 0.6, 1.6, 6.3, 2.3, WHITE);
  T(s, [[['Material utilisation', { bold: true, fontFace: THEME.headFontFace }]]], { x: 0.85, y: 1.72, w: 5.8, h: 0.4, size: 17 });
  T(s, [[['%  =', { bold: true }]]], { x: 0.85, y: 2.3, w: 0.8, h: 0.8, size: 18, valign: 'middle' });
  T(s, [[B('mass of accepted part')]], { x: 1.6, y: 2.25, w: 3.4, h: 0.4, size: 16, align: 'center' });
  line(s, 1.7, 2.7, 4.9, 2.7, INK, 1.5);
  T(s, [[B('mass of raw material in')]], { x: 1.6, y: 2.75, w: 3.4, h: 0.4, size: 16, align: 'center' });
  T(s, [[B('× 100')]], { x: 5.0, y: 2.3, w: 0.9, h: 0.8, size: 18, valign: 'middle' });
  T(s, 'Low utilisation = more swarf, more raw material mined, more handling and remelting.', { x: 0.85, y: 3.25, w: 5.8, h: 0.6, size: 14, color: PENCIL });
  box(s, 7.2, 1.6, 5.53, 2.3, 'Count scrap against GOOD parts', [
    [['Rejects use material, tool life and machine time, but deliver ', {}], B('nothing'), ['.', {}]],
    [['Per ', {}], HL('accepted'), [' part shows the true material burden; per gross part hides it.', {}]]], { icon: 'search', para: 6 });
  box(s, 0.6, 4.15, 3.9, 2.6, '5 criteria: R-M-C-U-C', [
    [B('R'), ['elevant to the process', {}]], [B('M'), ['easurable with normal records', {}]], [B('C'), ['onsistent across shifts', {}]],
    [B('U'), ['nderstandable to all teams', {}]], [B('C'), ['omparable with baselines', {}]]], { fill: STY, para: 1, size: 14 });
  box(s, 4.7, 4.15, 3.9, 2.6, 'Life-cycle costing', [
    [['Total cost over the whole life: ', {}], B('buy + install + run + maintain + dispose.')],
    [RD('Cheap to buy ≠ cheap to own'), [': low-price tools may fail sooner and create more waste.', {}]]], { icon: 'coins', para: 6, size: 14 });
  box(s, 8.8, 4.15, 3.93, 2.6, '3 pillars + an indicator', [
    [B('Environmental: '), ['kg waste to landfill / month', {}]], [B('Economic: '), ['tooling cost per part', {}]],
    [B('Social: '), ['lost-time injury rate', {}]], [GR('All three must pass together.')]], { fill: STB, para: 4, size: 14 });
  notes(s, '[4 min] Write the formula with units. Explain why rejects must be counted against accepted parts. Memorise RMCUC. For LCC, list the life stages of cost. For each pillar, give one indicator that is not about energy.');

  s = practiceQ(1, 'Did the stamping shop get worse?', S1,
    [[['A stamping shop makes steel brackets. The manager says: ', {}], ['"Scrap went up, so we got worse."', { italic: true, bold: true }]]],
    [['Differentiate an absolute metric and a normalised metric, using the data above.', 3], ['Explain whether the manager is right.', 2]], 5, 6,
    s2 => {
      table(s2, [['Month', 'Good brackets made', 'Scrap'], ['January', '18,000', '540 kg'], ['March', '30,000', '750 kg']],
        { x: 3.8, y: 2.6, w: 7.0, colW: [2.0, 2.6, 2.4], rowH: 0.48, size: 15 });
      return 4.35;
    });
  notes(s, '[6 min] Give students 6 minutes. Hint if stuck: work out scrap per good bracket for each month.');
  s = slide('ANSWER  ·  PRACTICE 1', 'Absolute up, normalised down', S1);
  table(s, [
    ['', 'Absolute metric', 'Normalised metric'],
    ['Meaning', 'Total quantity, not scaled', 'Quantity per unit of output'],
    ['January', '540 kg scrap', '540 ÷ 18,000 = 30 g per bracket'],
    ['March', [['750 kg  ', {}], RD('(+39%)')], [['750 ÷ 30,000 = 25 g per bracket  ', {}], GR('(−17%)')]],
  ], { x: 0.6, y: 1.6, w: 8.0, colW: [1.5, 2.9, 3.6], rowH: 0.62, size: 15 });
  T(s, [[GR('(a) 3 marks: '), ['define both (1 + 1), and use the data to show the difference (1).', {}]]], { x: 0.6, y: 4.25, w: 8.0, h: 0.5, size: 14 });
  sticky(s, 8.95, 1.6, 3.78, 3.1, STY, 1.5);
  T(s, [[['(b) The manager is wrong', { bold: true, color: RED }]], ['Output rose by about two thirds. Each bracket now creates less scrap, so performance improved.']],
    { x: 9.2, y: 1.8, w: 3.3, h: 2.8, size: 15, para: 6 });
  box(s, 0.6, 4.9, 12.13, 1.85, 'Full-mark finish', [
    [['Report ', {}], B('both'), [': the normalised metric shows efficiency (better), the absolute metric shows the total load on disposal (higher). ', {}],
     ['Never compare totals alone when volume changes.', { highlight: HEX.accent1 }]]], { icon: 'check', fill: STB });
  notes(s, '[3 min] 540/18,000 = 0.030 kg = 30 g; 750/30,000 = 0.025 kg = 25 g. Absolute rose 39% because output rose 67%. The best answers mention that the absolute number still matters for disposal capacity.');

  // ============================================================ SECTION 2
  const S2 = 'Section 2 · Systems thinking & risk';
  pres.addSection({ title: S2 });
  questionStyles(2, 4, 'Systems thinking & risk', [
    'Define systems thinking; explain why improving one station can hurt the system',
    'Differentiate two system boundaries, with a scenario for each',
    'Explain the role of a functional unit, using a product comparison',
    'Explain burden shifting with a manufacturing case',
    'Clarify the difference between an impact and a risk',
    'Describe the four parts of a risk assessment framework',
    'Apply source–pathway–receptor to a factory hazard, with controls',
    'Explain the trade-offs between two process options',
  ], 'Draw it! A quick boundary box or S → P → R arrow makes your answer clear.', S2,
  '[2 min] Section 2 is about seeing the whole system: where you draw the boundary, what you compare, and how harm travels.');

  s = slide('SECTION 2  ·  KEY POINTS (1)', 'See the whole system before you judge it', S2);
  const stages = ['Raw material', 'Processing', 'Manufacture', 'Use', 'End of life'];
  stages.forEach((t, i) => {
    const x = 0.6 + i * 2.47;
    s.addText(t, { shape: pres.shapes.RECTANGLE, x, y: 2.35, w: 2.15, h: 0.75, fill: { color: i < 3 ? STY : STB }, color: INK, bold: true, fontSize: 15,
                   align: 'center', valign: 'middle', shadow: shadow(), objectName: oname('stage') });
    if (i < 4) arrow(s, x + 2.17, 2.72, x + 2.45, 2.72, INK, 2);
  });
  line(s, 7.86, 1.95, 7.86, 3.45, RED, 2, 'dash');
  T(s, [[RD('factory gate')]], { x: 7.3, y: 3.45, w: 1.2, h: 0.3, size: 12, align: 'center' });
  line(s, 0.6, 1.95, 7.75, 1.95, BLUE, 2); line(s, 0.6, 1.95, 0.6, 2.2, BLUE, 2); line(s, 7.75, 1.95, 7.75, 2.2, BLUE, 2);
  T(s, [[BL('cradle-to-gate'), ['  (e.g. steel coil, polymer pellets sold to other firms)', { color: PENCIL }]]], { x: 0.6, y: 1.55, w: 7.2, h: 0.35, size: 14 });
  line(s, 0.6, 3.25, 12.6, 3.25, GREEN, 2); line(s, 0.6, 3.1, 0.6, 3.25, GREEN, 2); line(s, 12.6, 3.1, 12.6, 3.25, GREEN, 2);
  T(s, [[GR('cradle-to-grave'), ['  (e.g. a washing machine or a car)', { color: PENCIL }]]], { x: 8.6, y: 3.35, w: 4.1, h: 0.35, size: 14 });
  box(s, 0.6, 4.0, 3.9, 2.75, 'Systems thinking', [
    [['Look at links between stages, not one station alone.', {}]],
    [RD('Sub-optimisation: '), ['a faster cutting speed on one machine → more tool wear and more rejects at inspection.', {}]]], { icon: 'system', para: 6, size: 14 });
  box(s, 4.7, 4.0, 3.9, 2.75, 'Functional unit', [
    [['Compare products on the ', {}], HL('same service'), [', not one item vs one item.', {}]],
    [['e.g. "serve 1,000 hot drinks": many paper cups vs one ceramic mug (washed).', { italic: true }]]], { icon: 'ruler', para: 6, size: 14, fill: STY });
  box(s, 8.8, 4.0, 3.93, 2.75, 'Burden shifting', [
    [['Fixing one impact creates another ', {}], B('elsewhere'), ['.', {}]],
    [['e.g. a steel bracket replaced by glass-filled nylon: lighter, but hard to recycle → more landfill.', { italic: true }]]], { icon: 'warn', para: 6, size: 14 });
  notes(s, '[5 min] Draw the life cycle on the board. Cradle-to-gate stops at the factory gate, so it suits business-to-business materials. Cradle-to-grave includes use and end of life, so it suits consumer products. A functional unit makes comparisons fair. Burden shifting: always ask, where did the problem move to?');

  s = slide('SECTION 2  ·  KEY POINTS (2)', 'Impact vs risk, and the risk chain', S2);
  box(s, 0.6, 1.6, 5.95, 1.65, 'Impact', [[['An effect that ', {}], B('actually happens'), [', e.g. waste going to landfill every week.', {}]]], { icon: 'trash', size: 15 });
  box(s, 6.78, 1.6, 5.95, 1.65, 'Risk', [[['The ', {}], B('chance × severity'), [' of harm that ', {}], HL('may'), [' happen, e.g. a chemical spill.', {}]]], { icon: 'warn', size: 15, fill: STY });
  const spr = [['SOURCE', 'the hazard: what can cause harm', 'flask'], ['PATHWAY', 'how it travels: air, skin, water, soil', 'wind'], ['RECEPTOR', 'who or what is harmed: workers, river, community', 'people']];
  spr.forEach(([h, d, ic], i) => {
    const x = 0.6 + i * 4.2;
    card(s, x, 3.55, 3.55, 1.6, i === 1 ? STB : WHITE);
    icon(s, ic, x + 0.2, 3.72, 0.5);
    T(s, [[[h, { bold: true, color: RED, fontFace: THEME.headFontFace }]]], { x: x + 0.85, y: 3.7, w: 2.6, h: 0.5, size: 17, valign: 'middle' });
    T(s, d, { x: x + 0.2, y: 4.3, w: 3.2, h: 0.8, size: 14 });
    if (i < 2) arrow(s, x + 3.58, 4.35, x + 4.17, 4.35, INK, 2.5);
  });
  sticky(s, 0.6, 5.4, 6.6, 1.35, STY, -0.8);
  icon(s, 'shield', 0.8, 5.55, 0.45);
  T(s, [[['CONTROLS ', { bold: true, color: GREEN }], ['break a link: eliminate or substitute the source, enclose or ventilate the pathway, protect the receptor (training, PPE last).', {}]]],
    { x: 1.4, y: 5.5, w: 5.65, h: 1.2, size: 14 });
  box(s, 7.45, 5.4, 5.28, 1.35, 'Trade-off answers', [[['A is better at…, but…; B …; the choice depends on…; ', {}], B('recommend with a condition.')]], { icon: 'select', size: 14 });
  notes(s, '[4 min] Impact is certain and ongoing; risk is about likelihood and consequence. For the risk chain, name each link with a specific example, then show which link each control breaks.');

  s = practiceQ(2, 'Solvent wiping on an electronics line', S2,
    [[['Operators on an electronics assembly line wipe circuit boards by hand with ', {}], B('acetone'), [' poured from ', {}], B('open trays'),
      ['. The room has general ventilation only.', {}]]],
    [['Identify the source, the pathway and the receptor in this situation.', 3], ['Describe TWO controls and state which link each one breaks.', 2]], 5, 6, () => 3.3);
  notes(s, '[6 min] Give students 6 minutes. Hint: name the substance, how it reaches people, and who is exposed.');
  s = slide('ANSWER  ·  PRACTICE 2', 'Name each link, then break it', S2);
  const p2 = [['SOURCE', 'Acetone: volatile and flammable solvent in open trays (vapour + spills)', 'flask'],
              ['PATHWAY', 'Vapour breathed in; liquid on the skin; spills into drains; fire if ignited', 'wind'],
              ['RECEPTOR', 'The operators, nearby workers, and the drain / outdoor air', 'people']];
  p2.forEach(([h, d, ic], i) => {
    const x = 0.6 + i * 4.2;
    card(s, x, 1.6, 3.85, 1.95, WHITE);
    icon(s, ic, x + 0.2, 1.75, 0.45);
    T(s, [[[h, { bold: true, color: RED, fontFace: THEME.headFontFace }]]], { x: x + 0.8, y: 1.72, w: 2.9, h: 0.5, size: 17, valign: 'middle' });
    T(s, d, { x: x + 0.2, y: 2.3, w: 3.45, h: 1.2, size: 14 });
  });
  table(s, [
    ['Control (any two)', 'Link it breaks'],
    ['Switch to a safer cleaner, or a no-clean process', 'Removes the SOURCE'],
    ['Closed dispensing bottles; lids on trays', 'Reduces release from the SOURCE'],
    ['Local exhaust ventilation at each station', 'Breaks the air PATHWAY'],
    ['Gloves, training (last line of defence)', 'Protects the RECEPTOR'],
  ], { x: 0.6, y: 3.8, w: 8.4, colW: [5.2, 3.2], rowH: 0.56, size: 14 });
  sticky(s, 9.3, 3.8, 3.43, 2.8, STY, 1.5);
  T(s, [[['MARKS', { bold: true, color: RED }]], '(a) 1 + 1 + 1 for each link, named specifically.', '(b) 1 mark per control, with its link.'],
    { x: 9.55, y: 4.0, w: 2.95, h: 2.5, size: 15, para: 6 });
  notes(s, '[3 min] "Chemical" or "air" alone is too general. Name the substance, the route and who is exposed. Prefer controls high in the hierarchy: substitution before PPE.');

  // ============================================================ SECTION 3
  const S3 = 'Section 3 · Material selection';
  pres.addSection({ title: S3 });
  questionStyles(3, 4, 'Material selection', [
    'Explain why a label or natural origin does not prove a material is sustainable',
    'Describe the two-step selection method',
    'Explain the weighted scoring method, including its weights',
    'Explain why an undesirable attribute must get a low rating',
    'Define a performance index and explain its limits',
    'Describe obstacles when natural fibres replace glass fibres',
    'Describe measures that prevent machining waste before chips form',
    'Explain the trade-offs between two candidate materials',
  ], 'Scoring logic never changes: 5 = best for the design.', S3,
  '[2 min] Section 3 is about choosing materials with a clear, defensible method.');

  s = slide('SECTION 3  ·  KEY POINTS (1)', 'Four dimensions, then screen and rank', S3);
  const dims = [['Technical', 'strength, stiffness, fatigue, corrosion, heat', 'gears', WHITE], ['Environmental', 'low embodied impact, non-toxic, recyclable or biodegradable', 'leaf', STB],
                ['Economic', 'available, affordable, easy to process, low tool wear', 'coins', STY], ['Social / regulatory', 'safe to handle, no restricted substances (RoHS, REACH), ethical sourcing', 'people', WHITE]];
  dims.forEach(([h, d, ic, f], i) => box(s, 0.6 + (i % 2) * 3.55, 1.6 + Math.floor(i / 2) * 2.05, 3.4, 1.9, h, d, { icon: ic, fill: f, size: 14 }));
  card(s, 0.6, 5.8, 6.95, 0.95, WHITE);
  T(s, [[RD('Fail one dimension → not sustainable. '), ['A "green" label or natural origin is not proof.', {}]]], { x: 0.85, y: 5.8, w: 6.5, h: 0.95, size: 15, valign: 'middle' });
  const fun = [['All candidate materials', 4.6, WHITE], ['SCREENING: must-haves (go / no-go)', 3.9, STY], ['RANKING: score the survivors', 3.2, STB], ['Best choice', 2.5, WHITE]];
  fun.forEach(([t, w, f], i) => {
    const y = 1.6 + i * 1.32, x = 7.85 + (4.88 - w) / 2;
    s.addText(t, { shape: pres.shapes.RECTANGLE, x, y, w, h: 0.95, fill: { color: f }, color: INK, bold: true, fontSize: 15, align: 'center', valign: 'middle',
                   shadow: shadow(), objectName: oname('funnel') });
    if (i < 3) arrow(s, 10.29, y + 0.97, 10.29, y + 1.3, INK, 2.5);
  });
  notes(s, '[4 min] A material must pass all four dimensions. Screening removes any candidate that fails a must-have, whatever its other scores. Ranking then compares the survivors on the wants.');

  s = slide('SECTION 3  ·  KEY POINTS (2)', 'Scoring rules and practical limits', S3);
  card(s, 0.6, 1.6, 6.3, 2.5, WHITE);
  icon(s, 'table', 0.8, 1.75, 0.42);
  T(s, [[['Weighted scoring method', { bold: true, fontFace: THEME.headFontFace }]]], { x: 1.35, y: 1.72, w: 5.4, h: 0.45, size: 17 });
  T(s, [[B('1  '), ['Give each criterion a weight; ', {}], HL('Σ weights = 1.0')], [B('2  '), ['Rate each material 1–5 (', {}], B('5 = most desirable'), [')', {}]],
        [B('3  '), ['Score = Σ (weight × rating)', {}]], [B('4  '), ['Highest score wins; keep the table as a record', {}]]],
    { x: 0.85, y: 2.3, w: 5.9, h: 1.75, size: 15, para: 4 });
  sticky(s, 7.2, 1.6, 5.53, 2.5, STY, 1);
  T(s, [[['Bad attribute → LOW rating', { bold: true, color: RED, fontFace: THEME.headFontFace }]],
        [['Cost or toxicity: ', {}], B('higher is worse'), [', so the cheapest or safest gets 5, the most expensive or toxic gets 1.', {}]],
        [['Forget to flip it and the method favours the worst material.', { italic: true }]]], { x: 7.45, y: 1.75, w: 5.05, h: 2.25, size: 15, para: 6 });
  box(s, 0.6, 4.35, 3.9, 2.4, 'Performance index', [[['e.g. σ/ρ ranks light, strong materials. ', {}], RD('But: '), ['it ignores real size, wall thickness and how the part is made. Check the geometry.', {}]]], { icon: 'ruler', size: 14 });
  box(s, 4.7, 4.35, 3.9, 2.4, 'Natural fibre limits', [[['absorb moisture (swell)', {}]], [['weak bond with plastic', {}]], [['damaged by high moulding temperature', {}]], [['vary batch to batch', {}]]],
    { icon: 'seedling', size: 14, bullet: true, para: 2, fill: STB });
  box(s, 8.8, 4.35, 3.93, 2.4, 'Prevent CNC waste', [[['near-net-shape or right-size stock', {}]], [['nest parts on the sheet or bar', {}]], [['design for less material removal', {}]], [['simulate toolpaths: first time right', {}]]],
    { icon: 'gears', size: 14, bullet: true, para: 2 });
  notes(s, '[5 min] Weights must add up to 1. The 1–5 scale always means desirability, so negative attributes are flipped. A performance index is a ranking tool, not a design. Know at least three natural fibre obstacles and four ways to stop waste before chips are made.');

  s = practiceQ(3, 'Choosing a bicycle mudguard material', S3,
    [[['Must-haves: ', {}], B('tough at 0 °C'), [' and ', {}], B('stable in sunlight outdoors'), ['. Candidates: recycled PP (rPP), aluminium sheet and PLA. A student filled in the table:', {}]]],
    [['Describe what screening and ranking do here, and state which candidate is screened out.', 2],
     ['The table has ONE rating error. Find it, explain why it is wrong, and correct the totals.', 3]], 5, 7,
    s3 => {
      table(s3, [['Criterion (weight)', 'rPP', 'Aluminium'], ['Cost (0.4)', '5  (cheapest)', '5  (most expensive)'], ['Mass (0.3)', '4', '3'],
                 ['Recyclability (0.3)', '4', '5'], ['Total', '4.4', '4.4']], { x: 3.8, y: 2.55, w: 7.4, colW: [2.6, 2.2, 2.6], rowH: 0.42, size: 14 });
      return 4.85;
    });
  notes(s, '[7 min] Give students 7 minutes. Hint: check the weights add up to 1, then check every negative criterion.');
  s = slide('ANSWER  ·  PRACTICE 3', 'Screen out PLA; flip the cost rating', S3);
  box(s, 0.6, 1.6, 5.95, 2.6, '(a) Screening, then ranking', [
    [B('Screening '), ['= go / no-go on must-haves. ', {}], RD('PLA is out'), [': brittle in the cold and weak outdoors, whatever its other scores.', {}]],
    [B('Ranking '), ['= score rPP and aluminium on cost, mass and recyclability with weights.', {}]]], { icon: 'filter', para: 6, size: 14 });
  table(s, [['Criterion (weight)', 'rPP', 'Aluminium'], ['Cost (0.4)', '5', [RD('5 → 2')]], ['Mass (0.3)', '4', '3'], ['Recyclability (0.3)', '4', '5'],
             ['Total', [GR('4.4')], [['0.8 + 0.9 + 1.5 = ', {}], RD('3.2')]]], { x: 6.85, y: 1.6, w: 5.88, colW: [2.3, 1.3, 2.28], rowH: 0.5, size: 14 });
  sticky(s, 0.6, 4.5, 6.1, 2.25, STY, -1);
  T(s, [[['(b) The error', { bold: true, color: RED }]], [['Aluminium is the ', {}], B('more expensive'), [' option, so it must get a ', {}], HL('low'), [' cost rating, not 5.', {}]],
        [['The error created a false tie and favoured the expensive material.', {}]]], { x: 0.85, y: 4.65, w: 5.6, h: 2.0, size: 15, para: 5 });
  box(s, 7.0, 4.5, 5.73, 2.25, 'Conclusion', [[['After the fix, ', {}], B('rPP wins (4.4 vs 3.2)'), ['. A must-have failure (PLA) is never rescued by high scores elsewhere.', {}]]],
    { icon: 'check', fill: STB, size: 15 });
  notes(s, '[3 min] Check the weights first: 0.4 + 0.3 + 0.3 = 1.0. Then check every negative criterion is flipped. Corrected aluminium: 0.4×2 + 0.3×3 + 0.3×5 = 3.2.');

  // ============================================================ SECTION 4
  const S4 = 'Section 4 · Renewable & recycled materials';
  pres.addSection({ title: S4 });
  questionStyles(4, 4, 'Renewable & recycled', [
    '★ Explain what makes a material sustainable, and its main characteristics',
    '★ Distinguish renewable and recycled materials across several aspects, with examples',
    'Explain whether one material can be both renewable and recycled',
    'Differentiate bio-based and biodegradable plastics',
    'Explain why a "compostable" item may not break down at sea or in landfill',
    'Differentiate pre-consumer and post-consumer recycled material',
    'Contrast closed-loop recycling, downcycling and upcycling, with examples',
    'Explain the benefits of recycling scrap metal instead of mining ore',
    'Contrast thermoplastics and thermosets for recycling',
    'Justify rejecting recycled content in a safety-critical part',
    '★ Evaluate material or recovery strategies for the sub-assemblies of a product',
  ], '★ topics: practise writing them as tables and point lists.', S4,
  '[2 min] Section 4 has the most question styles. The starred styles deserve the most practice: what makes a material sustainable, renewable versus recycled across several aspects, and evaluating strategies part by part.');

  s = slide('SECTION 4  ·  KEY POINTS (1)  ★', 'Sustainable, renewable and recycled', S4);
  card(s, 0.6, 1.6, 4.45, 5.15, STY, { rot: -0.8 });
  T(s, [[['A sustainable material…', { bold: true, fontFace: THEME.headFontFace }]], [['does its job and has a low impact ', {}], B('over its whole life'), ['.', {}]]],
    { x: 0.85, y: 1.75, w: 4.0, h: 1.0, size: 15, para: 4 });
  const ch = [['Responsible source', 'renewable or recycled feedstock'], ['Low impact to make', 'low embodied carbon, little waste, non-toxic'],
              ['Performs and lasts', 'meets the function, durable, safe'], ['Recoverable at end of life', 'reuse, recycle or biodegrade']];
  ch.forEach(([h, d], i) => {
    dot(s, 0.85, 2.85 + i * 0.95, 0.42, i + 1, RED, WHITE, 14);
    T(s, [[B(h)], [[d, { color: PENCIL }]]], { x: 1.4, y: 2.8 + i * 0.95, w: 3.5, h: 0.9, size: 14 });
  });
  table(s, [
    ['Aspect', 'Renewable', 'Recycled'],
    ['Origin', 'Grows back within a human lifetime (wood, bamboo, cork)', 'Recovered from scrap or used products (rPET, recycled aluminium)'],
    ['Environmental impact', 'Less fossil feedstock; but land, water and farming inputs', 'Avoids mining and landfill; but needs collection and sorting'],
    ['Mechanical consistency', 'Varies with harvest and moisture', 'Varies with contamination; plastics weaken each cycle'],
    ['End of life', 'May biodegrade or be recycled', 'Can loop again (metals many times, plastics a few)'],
  ], { x: 5.35, y: 1.6, w: 7.38, colW: [1.75, 2.8, 2.83], rowH: 0.82, size: 13, hsize: 14 });
  sticky(s, 5.35, 5.85, 7.38, 0.9, STB, 0.5);
  T(s, [[B('Both at once? '), ['Yes: recycled cardboard is wood fibre (renewable) recovered from used boxes (recycled).', {}]]], { x: 5.6, y: 5.85, w: 6.95, h: 0.9, size: 15, valign: 'middle' });
  notes(s, '[5 min] Learn the four characteristics with one example each. For renewable versus recycled, write a table using the same aspects on both sides: origin, impact, consistency, end of life, plus one example and one advantage for each group.');

  s = slide('SECTION 4  ·  KEY POINTS (2)  ★', 'Plastics words that students mix up', S4);
  const pw = [['Bio-based', 'Where the carbon COMES FROM: plants (sugarcane, corn).', 'leaf', STB], ['Biodegradable', 'What HAPPENS AT THE END: microbes break it down.', 'seedling', WHITE],
              ['Compostable', 'Biodegrades only in CONTROLLED conditions: industrial compost, ~55–60 °C, moisture, oxygen, active microbes.', 'flask', STY]];
  pw.forEach(([h, d, ic, f], i) => box(s, 0.6 + i * 4.1, 1.6, 3.9, 2.05, h, d, { icon: ic, fill: f, size: 14 }));
  card(s, 0.6, 3.85, 12.13, 0.85, WHITE);
  T(s, [[RD('Bio-based ≠ biodegradable. '), ['Bio-PE from sugarcane lasts like ordinary PE. Cold sea water and airless landfill lack compost conditions, so "compostable" items persist there.', {}]]],
    { x: 0.85, y: 3.85, w: 11.7, h: 0.85, size: 14, valign: 'middle' });
  box(s, 0.6, 4.95, 5.95, 1.8, 'Pre-consumer vs post-consumer', [[B('Pre: '), ['factory offcuts, clean and known. ', {}], B('Post: '), ['used products, mixed, dirty, labelled → ', {}],
       HL('more sorting and washing, higher cost'), ['.', {}]]], { icon: 'industry', size: 14 });
  box(s, 6.78, 4.95, 5.95, 1.8, 'Thermoplastic vs thermoset', [[B('Thermoplastic: '), ['chains are not cross-linked → softens when heated → remould. ', {}],
       B('Thermoset: '), ['cross-linked network → will not melt → only ground as filler.', {}]]], { icon: 'link', size: 14, fill: STB });
  notes(s, '[4 min] Bio-based is about the beginning of life, biodegradable about the end. Compostable needs specific conditions. Post-consumer scrap costs more to process because of sorting, cleaning and contamination. Molecular structure decides whether a plastic can be remelted.');

  s = slide('SECTION 4  ·  KEY POINTS (3)  ★', 'Recovery routes and part-by-part strategies', S4);
  const routes = [['Closed-loop', 'Back into the same product at the same value.', 'e.g. aluminium chips of one alloy remelted into the same billet', 'rotate', WHITE],
                  ['Downcycling', 'Into a lower-value use.', 'e.g. mixed plastic scrap → pallets or fence posts', 'down', STB],
                  ['Upcycling', 'Into a higher-value product.', 'e.g. denim offcuts → acoustic panels', 'up', WHITE]];
  routes.forEach(([h, d, e, ic, f], i) => box(s, 0.6 + i * 4.1, 1.6, 3.9, 2.0, h, [[[d, {}]], [[e, { italic: true, color: PENCIL }]]], { icon: ic, fill: f, size: 14, para: 4 }));
  box(s, 0.6, 3.85, 3.9, 2.9, 'Scrap metal vs ore', [[['Steel scrap in an electric arc furnace: ', {}], B('no mining'), [', far less waste rock, water and emissions. Steel recycles again and again.', {}]]],
    { icon: 'industry', size: 14 });
  box(s, 4.7, 3.85, 3.9, 2.9, 'Safety-critical parts', [[['If the drawing says virgin material, ', {}], B('follow it'), ['. Regrind can lose impact strength and vary from batch to batch; ignoring the spec is a safety and ethics failure.', {}]]],
    { icon: 'helmet', size: 14, fill: STB });
  sticky(s, 8.8, 3.85, 3.93, 2.9, STY, 1.2);
  T(s, [[['★ EVALUATE PART BY PART', { bold: true, color: RED }]], [['For each sub-assembly:', { bold: true }]],
        [B('1  '), ['strategy (material or recovery)', {}]], [B('2  '), ['one benefit', {}]], [B('3  '), ['one limitation', {}]], [B('4  '), ['verdict: worth it?', {}]]],
    { x: 9.05, y: 4.0, w: 3.5, h: 2.65, size: 15, para: 3 });
  notes(s, '[5 min] Know one industrial example for each recovery route. For the evaluate style: take each sub-assembly in turn, and for each one give a strategy, a benefit, a limitation and a short verdict. Four sub-assemblies means four complete sets.');

  s = practiceQ(4, 'Making a push lawn mower more circular', S4,
    [[['A company makes a push lawn mower with four sub-assemblies: a ', {}], B('steel cutting deck'), [', a ', {}], B('plastic grass box'), [', ', {}],
      B('rubber-tyred wheels'), [' and a ', {}], B('steel handle with a foam grip'), ['.', {}]]],
    [['For TWO sub-assemblies, explain one sustainable material or recovery strategy each, with one benefit and one limitation.', 4],
     ['State the recovery route (closed-loop, downcycling or upcycling) for each strategy.', 1]], 5, 7, () => 3.35);
  notes(s, '[7 min] Give students 7 minutes. Hint: use the four-step pattern for each sub-assembly you choose.');
  s = slide('ANSWER  ·  PRACTICE 4', 'Strategy, benefit, limitation, route', S4);
  table(s, [
    ['Sub-assembly', 'Strategy', 'Benefit', 'Limitation', 'Route'],
    ['Steel cutting deck', 'Recycled-content steel; bolted, not welded', 'No ore mining; steel recycles many times; a damaged deck is replaceable', 'Must still resist blade impact and wear; coating must not contaminate scrap', 'Closed-loop'],
    ['Plastic grass box', 'One polymer (PP), marked, with recycled PP', 'Easy to sort; less virgin plastic', 'rPP colour and impact strength vary; needs UV stabiliser', 'Closed-loop (downcycling if mixed)'],
    ['Wheels', 'Tyres pushed on, not glued, to the hub', 'Rubber and hub separate cleanly', 'Old rubber has low value', 'Downcycling (rubber mats)'],
    ['Handle grip', 'Cork grip instead of foam', 'Renewable, comfortable', 'Wears faster; absorbs moisture', 'Compost or downcycle'],
  ], { x: 0.6, y: 1.6, w: 12.13, colW: [1.85, 2.6, 2.95, 3.03, 1.7], rowH: 0.85, size: 13, hsize: 14 });
  sticky(s, 0.6, 6.0, 12.13, 0.75, STY, 0);
  T(s, [[RD('Marks (any two rows): '), ['strategy + benefit + limitation = 2 marks per sub-assembly; 1 mark for correct routes. Generic answers ("use eco material") earn little.', {}]]],
    { x: 0.85, y: 6.0, w: 11.7, h: 0.75, size: 14, valign: 'middle' });
  notes(s, '[3 min] Any two rows earn full marks if each is specific to that sub-assembly. Point out how the same four-step pattern from the previous slide was used.');

  // ============================================================ CLOSE
  const SC = 'Close';
  pres.addSection({ title: SC });
  s = slide('BEFORE THE TEST', 'Avoid these, and check this', SC);
  card(s, 0.6, 1.6, 6.0, 5.15, WHITE);
  T(s, [[['6 common mistakes', { bold: true, color: RED, fontFace: THEME.headFontFace }]]], { x: 0.85, y: 1.75, w: 5.5, h: 0.45, size: 18 });
  ['A definition with no example', '"Differentiate" but only one side explained', 'Vague words: "eco-friendly", "green", "better"',
   'Mixing up bio-based and biodegradable', 'High WSM rating for high cost or toxicity', 'Fewer points than the question asks for']
    .forEach((m, i) => { icon(s, 'cross', 0.85, 2.38 + i * 0.7, 0.36); T(s, m, { x: 1.35, y: 2.35 + i * 0.7, w: 5.1, h: 0.6, size: 15 }); });
  sticky(s, 6.9, 1.6, 5.83, 3.9, STB, 1);
  T(s, [[['Checklist before you hand in', { bold: true, color: GREEN, fontFace: THEME.headFontFace }]]], { x: 7.15, y: 1.75, w: 5.3, h: 0.45, size: 18 });
  ['Answered every part: (a), (b) …', 'Command word and number underlined', 'About one point per mark', 'Tables for compare / differentiate', 'A manufacturing example in each answer']
    .forEach((m, i) => { icon(s, 'check', 7.15, 2.38 + i * 0.6, 0.34); T(s, m, { x: 7.62, y: 2.35 + i * 0.6, w: 4.9, h: 0.55, size: 15 }); });
  sticky(s, 8.2, 5.75, 3.4, 1.0, STY, -2);
  T(s, [[['Good luck!', { bold: true, fontFace: THEME.headFontFace }]]], { x: 8.2, y: 5.75, w: 3.4, h: 1.0, size: 26, align: 'center', valign: 'middle' });
  notes(s, '[2 min] Read the six mistakes aloud and ask students which one they make most. Finish with the checklist.');

  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');
  await applyTheme(OUT, THEME);
  console.log('saved', OUT, 'slides:', pres.slides.length);
})().catch(e => { console.error(e); process.exit(1); });
