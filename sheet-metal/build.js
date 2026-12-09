// Builds "Sheet Metal Working" (MMJ26103) lecture deck in the UniMAP light theme with pptxgenjs.
// Content is copied from the original PDF page by page; only the design changes.
// Run: PPTX_SKILL=<pptx skill dir> NODE_PATH=<folder>/node_modules node build.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const A = (f) => path.join(__dirname, "assets", f);
const OUT = path.join(__dirname, "Note1_Sheet_Metal_Working_MMJ26103.pptx");

const THEME = {
  name: "UniMAP Light",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2130", lt1: "FFFFFF", dk2: "10235F", lt2: "EEF3FB",
    accent1: "0A3CC8", accent2: "FFD21F", accent3: "E3262E", accent4: "1F63F0",
    accent5: "5B6478", accent6: "072787", hlink: "0A3CC8", folHlink: "072787",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Sheet Metal Working – Design for Manufacturing MMJ26103";
pres.author = "Mohd Fathullah Ghazali";
pres.company = "Universiti Malaysia Perlis";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const NAVY = C.text2, INK = C.text1, BLUE = C.accent1, YEL = C.accent2, GREY = C.accent5,
  TINT = C.background2, WHITE = C.background1;
const LINE = "D5DEEE";
const W = 13.333, MX = 0.6, CW = W - 2 * MX, TOP = 1.45, BOT = 6.9;

// ---------- icons ----------
const iconCache = {};
async function icon(name, hex, px = 256) {
  const k = name + hex;
  if (!iconCache[k]) {
    const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + hex, size: px }));
    iconCache[k] = "image/png;base64," + (await sharp(Buffer.from(svg)).resize(px, px).png().toBuffer()).toString("base64");
  }
  return iconCache[k];
}

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "UNIMAP_TITLE",
  background: { color: WHITE },
  objects: [
    { image: { path: A("decor-br.png"), x: W - 4.2, y: 7.5 - 4.2, w: 4.2, h: 4.2 } },
    { image: { path: A("decor-tl.png"), x: 0, y: 0, w: 2.6, h: 2.6 } },
  ],
});
const contentObjects = [
  { image: { path: A("decor-br.png"), x: W - 2.6, y: 7.5 - 2.6, w: 2.6, h: 2.6 } },
  { image: { path: A("logo-unimap.png"), x: W - MX - 1.75, y: 0.32, w: 1.75, h: 0.82 } },
];
const slideNumber = { x: W - MX - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: GREY, align: "right" };
pres.defineSlideMaster({
  title: "UNIMAP_CONTENT", background: { color: WHITE }, margin: [0.4, 0.6, 0.6, 0.6], slideNumber,
  objects: [...contentObjects, {
    placeholder: {
      options: { name: "title", type: "title", x: MX, y: 0.42, w: 10.2, h: 0.7, fontSize: 28, bold: true,
        color: NAVY, margin: 0, valign: "middle", align: "left", fontFace: THEME.headFontFace },
      text: "",
    },
  }],
});
pres.defineSlideMaster({ title: "UNIMAP_PLAIN", background: { color: WHITE }, margin: [0.4, 0.6, 0.6, 0.6], slideNumber, objects: contentObjects });

const content = (title, section) => {
  const s = pres.addSlide({ masterName: "UNIMAP_CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
};
const plain = (section) => pres.addSlide({ masterName: "UNIMAP_PLAIN", sectionTitle: section });

// ---------- rich text: **bold**, *italic*, _{sub}, _i{italic sub} ----------
function runs(str, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|_i\{[^}]+\}|_\{[^}]+\})/g;
  let last = 0, m;
  while ((m = re.exec(str))) {
    if (m.index > last) out.push({ text: str.slice(last, m.index), options: { ...base } });
    const t = m[0];
    if (t.startsWith("**")) out.push({ text: t.slice(2, -2), options: { ...base, bold: true } });
    else if (t.startsWith("*")) out.push({ text: t.slice(1, -1), options: { ...base, italic: true } });
    else if (t.startsWith("_i{")) out.push({ text: t.slice(3, -1), options: { ...base, italic: true, subscript: true } });
    else out.push({ text: t.slice(2, -1), options: { ...base, subscript: true } });
    last = m.index + t.length;
  }
  if (last < str.length) out.push({ text: str.slice(last), options: { ...base } });
  return out;
}
// paragraphs: array of strings or {t, lvl, b (bullet false), o (extra opts)}
function paras(items, o = {}) {
  const all = [];
  items.forEach((it, i) => {
    const p = typeof it === "string" ? { t: it } : it;
    const lvl = p.lvl || 0;
    const base = { ...(p.o || {}) };
    if (p.b !== false && o.bullet !== false) {
      base.bullet = lvl ? { code: "2013", indent: o.indent || 18 } : { indent: o.indent || 18 };
      if (lvl) base.indentLevel = lvl;
    } else if (lvl) base.indentLevel = lvl;
    const r = runs(p.t, base);
    // only the first run of a paragraph carries the bullet, or pptxgenjs splits the paragraph
    r.slice(1).forEach((x) => { delete x.options.bullet; delete x.options.indentLevel; });
    if (i < items.length - 1) r[r.length - 1].options.breakLine = true;
    all.push(...r);
  });
  return all;
}

// ---------- shapes ----------
const shadow = () => ({ type: "outer", color: "10235F", opacity: 0.14, blur: 8, offset: 2, angle: 90 });
function card(s, x, y, w, h, fill, name, outlined) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fill }, objectName: name,
    line: outlined ? { color: LINE, width: 1 } : { color: fill, width: 0 },
    ...(outlined ? { shadow: shadow() } : {}),
  });
}
async function disc(s, x, y, d, ic, fill, iconHex, name) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name + " disc" });
  const p = d * 0.26;
  s.addImage({ data: await icon(ic, iconHex), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: name + " icon" });
}
const navyDisc = (s, x, y, d, ic, name) => disc(s, x, y, d, ic, HEX.dk2, HEX.accent2, name);
const yelDisc = (s, x, y, d, ic, name) => disc(s, x, y, d, ic, HEX.accent2, HEX.dk2, name);
function badge(s, x, y, d, txt, name) {
  s.addText(txt, { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: YEL }, line: { color: YEL, width: 0 }, fontSize: 18, bold: true,
    color: NAVY, align: "center", valign: "middle", margin: 0, isTextBox: true, fontFace: THEME.headFontFace, objectName: name });
}
function text(s, content, opts) {
  const c = typeof content === "string" ? runs(content) : content;
  s.addText(c, { color: INK, margin: 0, valign: "top", isTextBox: true, ...opts });
}
// a framed picture that fits inside a box, keeping its aspect ratio
function picture(s, file, pxW, pxH, bx, by, bw, bh, name, frame = true) {
  const r = pxW / pxH;
  let w = bw, h = bw / r;
  if (h > bh) { h = bh; w = bh * r; }
  const x = bx + (bw - w) / 2, y = by + (bh - h) / 2;
  if (frame) card(s, x - 0.12, y - 0.12, w + 0.24, h + 0.24, WHITE, name + " frame", true);
  s.addImage({ path: A(file), x, y, w, h, objectName: name });
  return { x, y, w, h };
}
const figureSlide = (section, file, pxW, pxH, name) => {
  const s = plain(section);
  picture(s, file, pxW, pxH, MX + 0.3, TOP, CW - 0.6, BOT - TOP - 0.1, name);
  return s;
};
function caption(s, str, x, y, w, h, align = "left") {
  text(s, str, { x, y, w, h, fontSize: 14, italic: true, color: GREY, valign: "top", align });
}
async function visualsNote(s, str, y = 6.25) {
  card(s, MX, y, CW, 0.6, TINT, "Visuals note");
  s.addImage({ data: await icon("FaImage", HEX.accent1), x: MX + 0.2, y: y + 0.15, w: 0.3, h: 0.3, objectName: "Visuals icon" });
  text(s, str, { x: MX + 0.65, y, w: CW - 0.9, h: 0.6, fontSize: 16, valign: "middle" });
}

(async () => {
  // =========================== 1. TITLE ===========================
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Opening" });
  s.addImage({ path: A("logo-unimap.png"), x: MX + 0.1, y: 0.5, w: 2.45, h: 1.15, objectName: "UniMAP logo" });
  text(s, "SHEET METAL WORKING", { x: MX + 0.1, y: 2.05, w: 7.6, h: 1.0, fontSize: 44, bold: true, color: NAVY, fontFace: THEME.headFontFace, valign: "middle" });
  text(s, "Design for Manufacturing", { x: MX + 0.1, y: 3.1, w: 7.6, h: 0.7, fontSize: 30, bold: true, color: BLUE, fontFace: THEME.headFontFace, valign: "middle" });
  s.addText("MMJ26103", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, x: MX + 0.1, y: 4.05, w: 2.6, h: 0.65, fill: { color: YEL },
    line: { color: YEL, width: 0 }, fontSize: 24, bold: true, color: NAVY, align: "center", valign: "middle", margin: 0, isTextBox: true,
    fontFace: THEME.headFontFace, charSpacing: 2, objectName: "Course code" });
  text(s, "BY MOHD FATHULLAH GHAZALI", { x: MX + 0.1, y: 5.2, w: 7.6, h: 0.45, fontSize: 18, bold: true, color: GREY, charSpacing: 2, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.75, y: 1.0, w: 4.0, h: 5.6, rectRadius: 0.2, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Photo backing" });
  card(s, 8.45, 0.7, 4.0, 5.6, WHITE, "Photo panel", true);
  s.addImage({ path: A("fig-p27.png"), x: 8.55, y: 1.5, w: 3.8, h: 3.8, objectName: "Press brake illustration" });

  // =========================== 2. ADVANTAGES ===========================
  pres.addSection({ title: "Topic 1.1" });
  s = content("Advantages of Sheet Metal Parts", "Topic 1.1");
  const adv = [["High strength", "FaDumbbell"], ["Good dimensional accuracy", "FaRulerCombined"], ["Good surface finish", "FaGem"],
    ["Relatively low cost", "FaCoins"], ["For large quantities, economical mass production operations are available", "FaIndustry"]];
  const aw = (CW - 4 * 0.25) / 5;
  for (let i = 0; i < adv.length; i++) {
    const x = MX + i * (aw + 0.25), y = 1.9;
    card(s, x, y, aw, 4.3, i % 2 ? WHITE : TINT, "Advantage " + (i + 1), i % 2 === 1);
    await navyDisc(s, x + aw / 2 - 0.6, y + 0.45, 1.2, adv[i][1], "Advantage " + (i + 1));
    s.addText(paras([adv[i][0]], { bullet: false }), { x: x + 0.2, y: y + 1.95, w: aw - 0.4, h: 2.15, fontSize: 19, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // =========================== 3. TOPIC 1.1 ===========================
  s = plain("Topic 1.1");
  card(s, MX, TOP, 4.1, BOT - TOP, TINT, "Topic panel");
  await navyDisc(s, MX + 0.4, TOP + 0.45, 1.3, "FaCogs", "Topic 1.1");
  text(s, "Topic 1.1", { x: MX + 0.4, y: 3.4, w: 3.5, h: 1.1, fontSize: 48, bold: true, color: NAVY, fontFace: THEME.headFontFace, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX + 0.45, y: 4.7, w: 1.3, h: 0.14, rectRadius: 0.07, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Yellow pill" });
  s.addText(paras(["Sheet and plate metal parts for consumer and industrial products such as"]), { x: 5.1, y: TOP, w: 7.6, h: 0.95, fontSize: 21, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  const prods = [["Automobiles and trucks", "FaTruck"], ["Airplanes", "FaPlane"], ["Railway cars and locomotives", "FaTrain"], ["Farm and construction equipment", "FaTractor"],
    ["Small and large appliances", "FaBlender"], ["Office furniture", "FaChair"], ["Computers and office equipment", "FaDesktop"]];
  for (let i = 0; i < prods.length; i++) {
    const col = i % 2, row = Math.floor(i / 2), x = 5.1 + col * 3.9, y = 2.6 + row * 1.05;
    card(s, x, y, 3.65, 0.85, row % 2 === col % 2 ? WHITE : TINT, "Product " + (i + 1), row % 2 === col % 2);
    await yelDisc(s, x + 0.12, y + 0.12, 0.61, prods[i][1], "Product " + (i + 1));
    s.addText(paras([prods[i][0]], { bullet: false }), { x: x + 0.9, y, w: 2.65, h: 0.85, fontSize: 16, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }

  // =========================== 4. TERMINOLOGY ===========================
  s = content("Sheet Metalworking Terminology", "Topic 1.1");
  const term = [["“Punch-and-die”", "Tooling to perform cutting, bending, and drawing", "FaTools"], ["“Stamping press”", "Machine tool that performs most sheet metal operations", "FaIndustry"], ["“Stampings”", "Sheet metal products", "FaLayerGroup"]];
  for (let i = 0; i < term.length; i++) {
    const y = 1.6 + i * 1.8;
    card(s, MX, y, CW, 1.55, i % 2 ? WHITE : TINT, "Term " + (i + 1), i % 2 === 1);
    badge(s, MX + 0.3, y + 0.42, 0.7, (i + 1) + ".", "Term number " + (i + 1));
    text(s, term[i][0], { x: MX + 1.3, y: y + 0.15, w: 9, h: 0.6, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
    s.addText(paras([{ t: term[i][1], lvl: 1, o: { indentLevel: 0 } }]), { x: MX + 1.3, y: y + 0.8, w: 9.2, h: 0.6, fontSize: 19, color: INK, margin: 0, valign: "top", isTextBox: true });
    await navyDisc(s, MX + CW - 1.3, y + 0.2, 1.15, term[i][2], "Term " + (i + 1));
  }

  // =========================== 5. THREE CATEGORIES ===========================
  s = content("Three Major Categories of Sheet Metal Processes", "Topic 1.1");
  const cat = [["1. Cutting", "Shearing to separate large sheets; or cut part perimeters or make holes in sheets", "FaCut"],
    ["2. Bending", "Straining sheet around a straight axis", "FaLevelDownAlt"], ["3. Drawing", "Forming of sheet into convex or concave shapes", "FaCompressArrowsAlt"]];
  const cw3 = (CW - 0.6) / 3;
  for (let i = 0; i < cat.length; i++) {
    const x = MX + i * (cw3 + 0.3), y = 1.7;
    card(s, x, y, cw3, 4.9, i === 1 ? TINT : WHITE, "Category " + (i + 1), i !== 1);
    await navyDisc(s, x + 0.35, y + 0.4, 1.3, cat[i][2], "Category " + (i + 1));
    text(s, cat[i][0], { x: x + 0.35, y: y + 1.95, w: cw3 - 0.7, h: 0.6, fontSize: 26, bold: true, color: NAVY, fontFace: THEME.headFontFace, valign: "middle" });
    s.addText(paras([{ t: cat[i][1], lvl: 1, o: { indentLevel: 0 } }]), { x: x + 0.35, y: y + 2.75, w: cw3 - 0.7, h: 1.9, fontSize: 19, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // =========================== 6. CUTTING ===========================
  s = content("Cutting", "Topic 1.1");
  card(s, MX, 1.6, 6.3, 1.5, TINT, "Cutting definition");
  await navyDisc(s, MX + 0.3, 1.9, 0.9, "FaCut", "Cutting");
  text(s, "Shearing between two sharp cutting edges", { x: MX + 1.45, y: 1.6, w: 4.7, h: 1.5, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
  card(s, MX, 3.45, 6.3, 2.0, WHITE, "Figure 20.1 caption", true);
  s.addText([...runs("Figure 20.1 - Shearing of sheet metal between two cutting edges:", { bold: true, color: NAVY, breakLine: true }),
    ...runs("(1) just before the punch contacts work")], { x: MX + 0.3, y: 3.6, w: 5.7, h: 1.7, fontSize: 18, color: INK, margin: 0, valign: "middle", isTextBox: true, paraSpaceAfter: 6 });
  picture(s, "fig-p06.png", 556, 709, 7.4, 1.5, 5.3, 5.3, "Figure 20.1 (1)");

  // =========================== 7-9. SHEARING STEPS ===========================
  figureSlide("Topic 1.1", "fig-p07.png", 1071, 732, "Figure 20.1 (2)");
  figureSlide("Topic 1.1", "fig-p08.png", 989, 704, "Figure 20.1 (3)");
  figureSlide("Topic 1.1", "fig-p09.png", 1001, 690, "Figure 20.1 (4)");

  // =========================== 10. SHEARING, BLANKING, PUNCHING ===========================
  s = content("Shearing, Blanking, and Punching", "Topic 1.1");
  text(s, "Three principal operations in pressworking that cut sheet metal:", { x: MX, y: 1.6, w: CW, h: 0.7, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
  const ops = [["Shearing", "FaCut"], ["Blanking", "FaVectorSquare"], ["Punching", "FaDotCircle"]];
  for (let i = 0; i < ops.length; i++) {
    const x = MX + i * (cw3 + 0.3), y = 2.7;
    card(s, x, y, cw3, 3.6, i === 1 ? TINT : WHITE, ops[i][0] + " card", i !== 1);
    await yelDisc(s, x + cw3 / 2 - 0.8, y + 0.45, 1.6, ops[i][1], ops[i][0]);
    s.addText(paras([ops[i][0]], { bullet: false }), { x: x + 0.4, y: y + 2.35, w: cw3 - 0.8, h: 0.8, fontSize: 28, bold: true, color: NAVY, margin: 0, valign: "middle", align: "center", isTextBox: true });
  }

  // =========================== 11. SHEARING ===========================
  s = content("Shearing", "Topic 1.1");
  card(s, MX, 1.7, 8.4, 2.0, TINT, "Shearing definition");
  text(s, "Sheet metal cutting operation along a straight line between two cutting edges", { x: MX + 0.4, y: 1.7, w: 7.6, h: 2.0, fontSize: 26, bold: true, color: NAVY, valign: "middle" });
  card(s, MX, 4.0, 8.4, 1.9, WHITE, "Shearing use", true);
  s.addText(paras(["Typically used to cut large sheets into smaller sections for subsequent operations"]), { x: MX + 0.4, y: 4.0, w: 7.6, h: 1.9, fontSize: 22, color: INK, margin: 0, valign: "middle", isTextBox: true });
  s.addShape(pres.shapes.OVAL, { x: 9.55, y: 2.05, w: 3.2, h: 3.2, fill: { color: TINT }, line: { color: TINT, width: 0 }, objectName: "Icon halo" });
  await navyDisc(s, 10.15, 2.65, 2.0, "FaCut", "Shearing");

  // =========================== 12. FIGURE 20.3 ===========================
  figureSlide("Topic 1.1", "fig-p12.png", 1055, 755, "Figure 20.3 Shearing operation");

  // =========================== 13. BLANKING AND PUNCHING ===========================
  s = content("Blanking and Punching", "Topic 1.1");
  const bp = [["*Blanking* - sheet metal cutting to separate piece from surrounding stock", "Cut piece is the desired part, called a *blank*", "FaVectorSquare"],
    ["*Punching* - sheet metal cutting similar to blanking except cut piece is scrap, called a *slug*", "Remaining stock is the desired part", "FaDotCircle"]];
  const cw2 = (CW - 0.4) / 2;
  for (let i = 0; i < bp.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 1.65;
    card(s, x, y, cw2, 5.0, i ? WHITE : TINT, "Definition " + (i + 1), i === 1);
    await navyDisc(s, x + 0.4, y + 0.4, 1.1, bp[i][2], "Definition " + (i + 1));
    text(s, bp[i][0], { x: x + 0.4, y: y + 1.75, w: cw2 - 0.8, h: 1.6, fontSize: 22, bold: true, color: NAVY, valign: "top" });
    card(s, x + 0.4, y + 3.55, cw2 - 0.8, 1.15, i ? TINT : WHITE, "Note " + (i + 1));
    s.addText(paras([bp[i][1]]), { x: x + 0.65, y: y + 3.55, w: cw2 - 1.3, h: 1.15, fontSize: 19, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }

  // =========================== 14. FIGURE 20.4 ===========================
  figureSlide("Topic 1.1", "fig-p14.png", 1091, 728, "Figure 20.4 Blanking and punching");

  // =========================== 15. CLEARANCE ===========================
  s = content("Clearance in Sheet Metal Cutting", "Topic 1.1");
  card(s, MX, 1.6, CW, 1.0, TINT, "Clearance definition");
  await navyDisc(s, MX + 0.2, 1.72, 0.76, "FaArrowsAltH", "Clearance");
  text(s, "Distance between the punch and die", { x: MX + 1.2, y: 1.6, w: 10, h: 1.0, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
  s.addText(paras(["Typical values range between 4% and 8% of stock thickness"]), { x: MX + 0.2, y: 2.85, w: CW - 0.4, h: 0.6, fontSize: 22, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
  const cl = [["If too small, fracture lines pass each other, causing double burnishing and larger force", "FaCompressArrowsAlt"], ["If too large, metal is pinched between cutting edges and excessive burr results", "FaExpandArrowsAlt"]];
  for (let i = 0; i < cl.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 3.75;
    card(s, x, y, cw2, 2.85, WHITE, "Clearance case " + (i + 1), true);
    await yelDisc(s, x + 0.35, y + 0.35, 1.0, cl[i][1], "Clearance case " + (i + 1));
    s.addText(paras([{ t: cl[i][0], lvl: 1, o: { indentLevel: 0 } }]), { x: x + 1.6, y: y + 0.3, w: cw2 - 1.9, h: 2.25, fontSize: 20, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }

  // =========================== 16. CLEARANCE FORMULA ===========================
  s = content("Clearance in Sheet Metal Cutting", "Topic 1.1");
  s.addText(paras(["Recommended clearance can be calculated by:"]), { x: MX, y: 1.6, w: 7.2, h: 0.7, fontSize: 22, color: INK, margin: 0, valign: "middle", isTextBox: true });
  card(s, MX, 2.5, 7.2, 1.5, NAVY, "Formula card");
  s.addText(runs("c = *at*", { color: WHITE }), { x: MX, y: 2.5, w: 7.2, h: 1.5, fontSize: 48, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true, fontFace: "Cambria" });
  text(s, "where c = clearance; *a* =  allowance; and *t* =  stock thickness", { x: MX + 0.2, y: 4.2, w: 6.8, h: 0.9, fontSize: 20, color: INK, valign: "middle" });
  card(s, MX, 5.35, 7.2, 1.2, TINT, "Allowance note");
  s.addText(paras(["Allowance *a* is determined according to type of metal"]), { x: MX + 0.3, y: 5.35, w: 6.7, h: 1.2, fontSize: 20, color: INK, margin: 0, valign: "middle", isTextBox: true });
  s.addShape(pres.shapes.OVAL, { x: 8.75, y: 2.1, w: 3.6, h: 3.6, fill: { color: TINT }, line: { color: TINT, width: 0 }, objectName: "Icon halo" });
  await navyDisc(s, 9.4, 2.75, 2.3, "FaCalculator", "Calculation");

  // =========================== 17. ALLOWANCE TABLE ===========================
  s = pres.addSlide({ masterName: "UNIMAP_CONTENT", sectionTitle: "Topic 1.1" });
  s.addText([{ text: "Allowance " }, { text: "a", options: { italic: true } }, { text: " for Three Sheet Metal Groups" }], { placeholder: "title" });
  const th = (t, o = {}) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, valign: "middle", ...o } });
  const al = [["1100S and 5052S aluminum alloys, all tempers", "0.045"], ["2024ST and 6061ST aluminum alloys; brass, soft cold rolled steel, soft stainless steel", "0.060"], ["Cold rolled steel, half hard; stainless steel, half hard and full hard", "0.075"]];
  s.addTable([
    [th("Metal group"), th("a", { italic: true, align: "center" })],
    ...al.map((r, i) => [
      { text: r[0], options: { color: INK, valign: "middle", fill: { color: i % 2 ? WHITE : TINT } } },
      { text: r[1], options: { color: NAVY, bold: true, align: "center", valign: "middle", fontSize: 26, fill: { color: i % 2 ? WHITE : TINT } } },
    ]),
  ], { x: MX, y: 1.7, w: CW, h: 4.55, colW: [9.6, CW - 9.6], rowH: [0.7, 1.25, 1.35, 1.25], fontSize: 21, margin: [6, 16, 6, 16],
    border: { type: "solid", pt: 0.75, color: LINE }, objectName: "Allowance table" });

  // =========================== 18. PUNCH AND DIE SIZES ===========================
  s = content("Punch and Die Sizes for Blanking and Punching", "Topic 1.1");
  const pd = [
    ["For a round *blank* of diameter *D*_i{b}:", ["Blanking punch diameter = *D*_i{b} - 2*c*", "Blanking die diameter = *D*_i{b}", "where *c* = clearance"], "FaVectorSquare"],
    ["For a round *hole* of diameter *D*_i{h}:", ["Hole punch diameter = D_i{h}", "Hole die diameter = D_{h} + 2c", "where *c* = clearance"], "FaDotCircle"],
  ];
  for (let i = 0; i < pd.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 1.65;
    card(s, x, y, cw2, 5.0, i ? WHITE : TINT, "Size card " + (i + 1), i === 1);
    await navyDisc(s, x + 0.4, y + 0.4, 1.0, pd[i][2], "Size card " + (i + 1));
    text(s, pd[i][0], { x: x + 1.6, y: y + 0.4, w: cw2 - 1.9, h: 1.0, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
    pd[i][1].forEach((ln, k) => {
      const yy = y + 1.75 + k * 1.0;
      card(s, x + 0.4, yy, cw2 - 0.8, 0.82, k === 2 ? (i ? TINT : WHITE) : (i ? TINT : WHITE), "Size line " + (i + 1) + "." + (k + 1));
      text(s, ln, { x: x + 0.7, y: yy, w: cw2 - 1.4, h: 0.82, fontSize: 22, color: INK, valign: "middle" });
    });
  }

  // =========================== 19. FIGURE 20.6 ===========================
  figureSlide("Topic 1.1", "fig-p19.png", 1027, 709, "Figure 20.6 Die and punch size");

  // =========================== 20. ANGULAR CLEARANCE ===========================
  s = content("Angular Clearance", "Topic 1.1");
  card(s, MX, 1.6, 5.9, 2.4, TINT, "Purpose card");
  await navyDisc(s, MX + 0.3, 1.9, 0.9, "FaArrowDown", "Purpose");
  text(s, "Purpose: allows slug or blank to drop through die", { x: MX + 1.45, y: 1.6, w: 4.25, h: 2.4, fontSize: 22, bold: true, color: NAVY, valign: "middle" });
  card(s, MX, 4.25, 5.9, 1.25, WHITE, "Typical values card", true);
  s.addText(paras(["Typical values: 0.25° to 1.5° on each side"]), { x: MX + 0.3, y: 4.25, w: 5.4, h: 1.25, fontSize: 20, color: INK, margin: 0, valign: "middle", isTextBox: true });
  caption(s, "Figure 20.7 - Angular clearance", MX, 5.8, 5.9, 0.5);
  picture(s, "fig-p20.png", 516, 431, 7.0, 1.6, 5.7, 5.0, "Figure 20.7");

  // =========================== 21. CUTTING FORCES ===========================
  s = content("Cutting Forces", "Topic 1.1");
  card(s, MX, 1.6, CW, 1.1, TINT, "Purpose card");
  await navyDisc(s, MX + 0.2, 1.75, 0.8, "FaCompressAlt", "Cutting forces");
  text(s, "Important for determining press size (tonnage)", { x: MX + 1.25, y: 1.6, w: 10.5, h: 1.1, fontSize: 26, bold: true, color: NAVY, valign: "middle" });
  card(s, MX + 2.2, 3.05, CW - 4.4, 1.7, NAVY, "Formula card");
  s.addText("F = S t L", { x: MX + 2.2, y: 3.05, w: CW - 4.4, h: 1.7, fontSize: 54, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0, isTextBox: true, fontFace: "Cambria" });
  text(s, "where S = shear strength of metal; *t* = stock thickness, and L = length of cut edge", { x: MX + 1.2, y: 5.05, w: CW - 2.4, h: 1.0, fontSize: 22, color: INK, align: "center", valign: "middle" });

  // =========================== 22. BENDING ===========================
  s = content("Bending", "Topic 1.1");
  card(s, MX, 1.55, CW, 1.05, TINT, "Bending definition");
  await navyDisc(s, MX + 0.2, 1.67, 0.8, "FaLevelDownAlt", "Bending");
  text(s, "Straining sheetmetal around a straight axis to take a permanent bend", { x: MX + 1.25, y: 1.55, w: 10.6, h: 1.05, fontSize: 24, bold: true, color: NAVY, valign: "middle" });
  const f22 = picture(s, "fig-p22.png", 770, 453, MX + 1.0, 2.95, 7.6, 3.75, "Figure 20.11 (a)");
  caption(s, "Figure 20.11 - (a) Bending of sheet metal", f22.x + f22.w + 0.5, 5.6, 3.0, 0.9);

  // =========================== 23. NEUTRAL PLANE ===========================
  s = plain("Topic 1.1");
  card(s, MX, 1.4, 9.7, 1.55, TINT, "Neutral plane statement");
  await navyDisc(s, MX + 0.3, 1.7, 0.95, "FaExchangeAlt", "Neutral plane");
  text(s, "Metal on inside of neutral plane is compressed, while metal on outside of neutral plane is stretched", { x: MX + 1.5, y: 1.4, w: 8.0, h: 1.55, fontSize: 22, bold: true, color: NAVY, valign: "middle" });
  const f23 = picture(s, "fig-p23.png", 646, 490, MX + 0.6, 3.25, 6.2, 3.5, "Figure 20.11 (b)");
  caption(s, "Figure 20.11 - (b) both compression and tensile elongation of the metal occur in bending", f23.x + f23.w + 0.5, 5.3, 4.2, 1.1);

  // =========================== 24. TYPES OF BENDING ===========================
  s = content("Types of Sheetmetal Bending", "Topic 1.1");
  const tb = [["*V-bending* - performed with a V-shaped die", "FaChevronDown"], ["*Edge bending* - performed with a wiping die", "FaLevelDownAlt"]];
  for (let i = 0; i < tb.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 1.9;
    card(s, x, y, cw2, 4.2, i ? WHITE : TINT, "Bending type " + (i + 1), i === 1);
    await yelDisc(s, x + cw2 / 2 - 0.85, y + 0.45, 1.7, tb[i][1], "Bending type " + (i + 1));
    s.addText(paras([tb[i][0]], { bullet: false }), { x: x + 0.5, y: y + 2.4, w: cw2 - 1.0, h: 1.5, fontSize: 24, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  }

  // =========================== 25-26. V-BENDING / EDGE BENDING ===========================
  const bendSlide = async (title, items, fig, px, py, cap, ic) => {
    const t = content(title, "Topic 1.1");
    card(t, MX, 1.6, 4.9, 5.05, TINT, title + " points");
    await navyDisc(t, MX + 0.35, 1.9, 1.0, ic, title);
    t.addText(paras(items), { x: MX + 0.35, y: 3.15, w: 4.3, h: 3.2, fontSize: 22, color: INK, margin: 0, valign: "top", paraSpaceAfter: 14, isTextBox: true });
    const f = picture(t, fig, px, py, 5.95, 1.6, 6.75, 4.3, title + " figure");
    caption(t, cap, 5.95, f.y + f.h + 0.25, 6.75, 0.45, "center");
  };
  await bendSlide("V-Bending", ["For low production", "Performed on a *press brake*", "V-dies are simple and inexpensive"], "fig-p25.png", 554, 385, "Figure 20.12 - (a) V-bending", "FaChevronDown");
  await bendSlide("Edge Bending", ["For high production", "Pressure pad required", "Dies are more complicated and costly"], "fig-p26.png", 665, 336, "Figure 20.12 - (b) edge bending", "FaLevelDownAlt");

  // =========================== 27-31. 3D / DIE ILLUSTRATIONS ===========================
  figureSlide("Topic 1.1", "fig-p27.png", 800, 800, "Press brake 3D illustration");
  figureSlide("Topic 1.1", "fig-p28.png", 1280, 480, "Bending die illustration 1");
  figureSlide("Topic 1.1", "fig-p29.png", 1276, 480, "Bending die illustration 2");
  s = plain("Topic 1.1");
  picture(s, "fig-p30a.png", 470, 209, MX + 0.15, 2.2, 5.75, 3.6, "Progressive die 3D");
  picture(s, "fig-p30b.png", 416, 221, 7.1, 2.2, 5.5, 3.6, "Strip progression");
  figureSlide("Topic 1.1", "fig-p31.png", 320, 187, "Bending simulation");

  // =========================== 32. TOPIC 1.2 ===========================
  pres.addSection({ title: "Topic 1.2" });
  s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Topic 1.2" });
  s.addImage({ path: A("logo-unimap.png"), x: MX + 0.1, y: 0.5, w: 2.45, h: 1.15, objectName: "UniMAP logo" });
  text(s, "Topic 1.2", { x: MX + 0.1, y: 2.1, w: 7.4, h: 1.0, fontSize: 30, bold: true, color: BLUE, fontFace: THEME.headFontFace, valign: "middle" });
  text(s, "Progressive Die", { x: MX + 0.1, y: 3.05, w: 7.4, h: 1.3, fontSize: 60, bold: true, color: NAVY, fontFace: THEME.headFontFace, valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX + 0.15, y: 4.55, w: 1.6, h: 0.16, rectRadius: 0.08, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Yellow pill" });
  text(s, "By Fathullah ghazali", { x: MX + 0.1, y: 4.95, w: 7.4, h: 0.5, fontSize: 20, color: GREY, charSpacing: 1, valign: "middle" });
  card(s, 8.0, 1.9, 4.75, 3.7, WHITE, "Die picture frame", true);
  s.addImage({ path: A("fig-p30a.png"), x: 8.2, y: 2.65, w: 4.35, h: 1.93, objectName: "Progressive die 3D" });

  // =========================== 33. LEARNING OBJECTIVES ===========================
  s = content("Learning Objectives", "Topic 1.2");
  const lo = [["Define what a progressive die is and its role in manufacturing.", "FaBook"], ["Describe the types of processes involved in progressive die operations.", "FaListUl"],
    ["Explain key design considerations for progressive dies.", "FaDraftingCompass"], ["Discuss advantages and limitations of using progressive dies in production.", "FaBalanceScale"]];
  for (let i = 0; i < lo.length; i++) {
    const x = MX + (i % 2) * (cw2 + 0.4), y = 1.65 + Math.floor(i / 2) * 2.55;
    const tint = i === 0 || i === 3;
    card(s, x, y, cw2, 2.3, tint ? TINT : WHITE, "Objective " + (i + 1), !tint);
    await navyDisc(s, x + 0.35, y + 0.55, 1.2, lo[i][1], "Objective " + (i + 1));
    s.addText(paras([lo[i][0]], { bullet: false }), { x: x + 1.85, y: y + 0.2, w: cw2 - 2.1, h: 1.9, fontSize: 21, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }

  // =========================== 34. INTRODUCTION ===========================
  s = content("Introduction to Progressive Die", "Topic 1.2");
  const intro = [["Definition:", "A progressive die is a tool used in metal stamping that performs multiple operations in a single stroke of a press.", "FaBook"],
    ["Process:", "Includes feeding metal strips through a series of stations.", "FaStream"],
    ["Applications:", "High-volume production of components like washers, brackets, and connectors.", "FaCubes"]];
  for (let i = 0; i < intro.length; i++) {
    const x = MX + i * (cw3 + 0.3), y = 1.6;
    card(s, x, y, cw3, 4.35, i === 1 ? TINT : WHITE, "Intro " + (i + 1), i !== 1);
    await navyDisc(s, x + 0.35, y + 0.35, 1.0, intro[i][2], "Intro " + (i + 1));
    s.addText([{ text: intro[i][0], options: { bullet: { indent: 16 }, bold: true, color: NAVY, fontSize: 22 } }, { text: " " + intro[i][1], options: { color: INK, fontSize: 19 } }],
      { x: x + 0.35, y: y + 1.6, w: cw3 - 0.7, h: 2.6, margin: 0, valign: "top", isTextBox: true });
  }
  await visualsNote(s, "**Visuals**: Diagram of a progressive die system.");

  // =========================== 35. TYPES OF PROCESSES ===========================
  s = content("Types of Processes in Progressive Dies", "Topic 1.2");
  s.addText(paras(["**Content**:"]), { x: MX, y: 1.5, w: 4, h: 0.45, fontSize: 20, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  const proc = [["**Blanking**: Cutting a flat shape from the metal strip.", "FaVectorSquare"], ["**Piercing**: Punching holes or openings.", "FaDotCircle"],
    ["**Bending**: Forming the material to a desired angle.", "FaLevelDownAlt"], ["**Drawing**: Stretching the metal into a different shape.", "FaCompressArrowsAlt"],
    ["**Coining**: Creating precision features or embossing.", "FaStamp"], ["**Trimming**: Removing excess material.", "FaCut"]];
  for (let i = 0; i < proc.length; i++) {
    const x = MX + (i % 3) * (cw3 + 0.3), y = 2.1 + Math.floor(i / 3) * 2.0;
    card(s, x, y, cw3, 1.8, Math.floor(i / 3) === i % 2 ? TINT : WHITE, "Process " + (i + 1), Math.floor(i / 3) !== i % 2);
    await yelDisc(s, x + 0.25, y + 0.45, 0.9, proc[i][1], "Process " + (i + 1));
    s.addText(paras([proc[i][0]], { bullet: false }), { x: x + 1.35, y: y + 0.1, w: cw3 - 1.55, h: 1.6, fontSize: 18, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }
  await visualsNote(s, "**Visuals**: Illustrations or images of each process.");

  // =========================== 36. TYPES OF PROCESSES (2) ===========================
  s = content("Types of Processes in Progressive Dies", "Topic 1.2");
  const pr2 = [["Explanation of how metal progresses through different stations.", "FaStream"], ["Importance of synchronization between stations.", "FaSyncAlt"]];
  for (let i = 0; i < pr2.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 1.9;
    card(s, x, y, cw2, 4.3, i ? WHITE : TINT, "Point " + (i + 1), i === 1);
    await navyDisc(s, x + 0.5, y + 0.5, 1.5, pr2[i][1], "Point " + (i + 1));
    s.addText(paras([pr2[i][0]], { bullet: false }), { x: x + 0.5, y: y + 2.3, w: cw2 - 1.0, h: 1.7, fontSize: 24, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // =========================== 37. MATERIAL SELECTION ===========================
  s = content("Design Considerations – Material Selection", "Topic 1.2");
  s.addText(paras(["Factors affecting material choice:"]), { x: MX, y: 1.55, w: CW, h: 0.55, fontSize: 22, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  const ms = [["Type of metal (e.g., steel, aluminum, brass).", "FaCubes"], ["Thickness and ductility.", "FaRulerVertical"], ["Material tolerances and coatings.", "FaLayerGroup"], ["Material's impact on die design and tool wear.", "FaTools"]];
  for (let i = 0; i < ms.length; i++) {
    const x = MX + (i % 2) * (cw2 + 0.4), y = 2.3 + Math.floor(i / 2) * 1.85;
    const tint = i === 0 || i === 3;
    card(s, x, y, cw2, 1.6, tint ? TINT : WHITE, "Factor " + (i + 1), !tint);
    await yelDisc(s, x + 0.3, y + 0.3, 1.0, ms[i][1], "Factor " + (i + 1));
    s.addText(paras([ms[i][0]], { bullet: false }), { x: x + 1.6, y, w: cw2 - 1.85, h: 1.6, fontSize: 20, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }
  await visualsNote(s, "**Visuals**: Table comparing properties of common metals.");

  // =========================== 38. DIE COMPONENTS ===========================
  s = content("Design Considerations – Die Components", "Topic 1.2");
  s.addText(paras(["Key parts of a progressive die:"]), { x: MX, y: 1.55, w: CW, h: 0.55, fontSize: 22, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  const dc = [["Punch and die inserts.", "FaCompressAlt"], ["Strippers and pilots.", "FaMapPin"], ["Guide plates and springs.", "FaGripLines"]];
  for (let i = 0; i < dc.length; i++) {
    const x = MX + i * (cw3 + 0.3), y = 2.3;
    card(s, x, y, cw3, 2.0, i === 1 ? TINT : WHITE, "Part " + (i + 1), i !== 1);
    await yelDisc(s, x + 0.3, y + 0.5, 1.0, dc[i][1], "Part " + (i + 1));
    s.addText(paras([dc[i][0]], { bullet: false }), { x: x + 1.55, y, w: cw3 - 1.75, h: 2.0, fontSize: 21, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }
  card(s, MX, 4.55, CW, 1.4, NAVY, "Role card");
  s.addImage({ data: await icon("FaCrosshairs", HEX.accent2), x: MX + 0.35, y: 4.85, w: 0.8, h: 0.8, objectName: "Role icon" });
  s.addText(paras(["Role of die clearance, tolerances, and alignment."], { bullet: false }), { x: MX + 1.5, y: 4.55, w: CW - 1.8, h: 1.4, fontSize: 22, color: WHITE, margin: 0, valign: "middle", isTextBox: true });
  await visualsNote(s, "**Visuals**: Annotated diagram of a progressive die");

  // =========================== 39. STRIP LAYOUT ===========================
  s = content("Design Considerations – Strip Layout", "Topic 1.2");
  card(s, MX, 1.55, CW, 1.05, TINT, "Strip layout aim");
  await navyDisc(s, MX + 0.2, 1.67, 0.8, "FaStream", "Strip layout");
  s.addText(paras(["Optimizing strip layout for material efficiency."], { bullet: false }), { x: MX + 1.25, y: 1.55, w: 10.5, h: 1.05, fontSize: 22, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  s.addText(paras(["Factors to consider:"]), { x: MX, y: 2.85, w: 5, h: 0.5, fontSize: 21, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
  const sl = [["Minimizing scrap.", "FaRecycle"], ["Proper spacing for operations.", "FaArrowsAltH"]];
  for (let i = 0; i < sl.length; i++) {
    const x = MX + i * (cw2 + 0.4), y = 3.45;
    card(s, x, y, cw2, 1.2, WHITE, "Strip factor " + (i + 1), true);
    await yelDisc(s, x + 0.25, y + 0.2, 0.8, sl[i][1], "Strip factor " + (i + 1));
    s.addText(paras([sl[i][0]], { bullet: false }), { x: x + 1.3, y, w: cw2 - 1.5, h: 1.2, fontSize: 21, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }
  card(s, MX, 4.9, CW, 1.1, TINT, "Strip example");
  s.addText(paras(["Example of an effective strip layout."]), { x: MX + 0.3, y: 4.9, w: CW - 0.6, h: 1.1, fontSize: 21, color: INK, margin: 0, valign: "middle", isTextBox: true });
  await visualsNote(s, "**Visuals**: Diagram of a strip layout with labeled parts.");

  // =========================== 40. ADVANTAGES & LIMITATIONS ===========================
  s = content("Advantages and Limitations of Progressive Dies", "Topic 1.2");
  const al2 = [["Advantages", ["High production speed and efficiency.", "Cost-effective for large volumes.", "Precision and consistency."], "FaThumbsUp", true],
    ["Limitations", ["High initial tooling cost.", "Limited flexibility for design changes.", "Not ideal for small production runs."], "FaExclamationTriangle", false]];
  for (let i = 0; i < al2.length; i++) {
    const [h, items, ic, good] = al2[i], x = MX + i * (cw2 + 0.4), y = 1.55;
    card(s, x, y, cw2, 4.45, good ? TINT : WHITE, h + " card", !good);
    await (good ? navyDisc : yelDisc)(s, x + 0.35, y + 0.3, 0.95, ic, h);
    s.addText(paras([`**${h}**:`], { bullet: false }), { x: x + 1.5, y: y + 0.3, w: cw2 - 1.8, h: 0.95, fontSize: 26, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(paras(items), { x: x + 0.45, y: y + 1.55, w: cw2 - 0.8, h: 2.7, fontSize: 21, color: INK, margin: 0, valign: "top", paraSpaceAfter: 14, isTextBox: true });
  }
  await visualsNote(s, "**Visuals**: Comparison table or infographic.");

  // =========================== 41. CONCLUSION ===========================
  s = content("Conclusion", "Topic 1.2");
  const cc = [["Summary of key points.", "FaClipboardCheck"], ["Importance of understanding the design and operation of progressive dies.", "FaLightbulb"]];
  for (let i = 0; i < cc.length; i++) {
    const y = 1.6 + i * 2.1;
    card(s, MX, y, 5.9, 1.85, i ? WHITE : TINT, "Conclusion " + (i + 1), i === 1);
    await navyDisc(s, MX + 0.3, y + 0.42, 1.0, cc[i][1], "Conclusion " + (i + 1));
    s.addText(paras([cc[i][0]], { bullet: false }), { x: MX + 1.6, y, w: 4.1, h: 1.85, fontSize: 20, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }
  card(s, 6.85, 1.6, 5.88, 3.95, NAVY, "Discussion card");
  s.addImage({ data: await icon("FaComments", HEX.accent2), x: 7.2, y: 1.9, w: 0.75, h: 0.75, objectName: "Discussion icon" });
  s.addText(paras(["Open questions for discussion:"], { bullet: false }), { x: 8.15, y: 1.85, w: 4.4, h: 0.85, fontSize: 21, bold: true, color: YEL, margin: 0, valign: "middle", isTextBox: true });
  s.addText(paras(["What factors influence the cost of progressive dies?", "How do advancements in materials impact die design?"]),
    { x: 7.2, y: 2.95, w: 5.3, h: 2.4, fontSize: 21, color: WHITE, margin: 0, valign: "top", paraSpaceAfter: 16, isTextBox: true });
  await visualsNote(s, "**Visuals**: Motivational quote or related image.", 5.85);

  // =========================== 42-45. EXERCISE ===========================
  pres.addSection({ title: "Exercise" });
  const exercise = (answer) => {
    const t = content("Exercise", "Exercise");
    if (answer) {
      t.addText("Answer", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, x: 8.6, y: 0.5, w: 1.9, h: 0.55, fill: { color: YEL }, line: { color: YEL, width: 0 },
        fontSize: 20, bold: true, italic: true, color: NAVY, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Answer tag" });
    }
    card(t, MX, 1.5, 4.6, 5.3, TINT, "Bracket panel");
    text(t, "The bracket shown below is made from metal material and fabricated using a progressive die.", { x: MX + 0.3, y: 1.65, w: 4.0, h: 1.3, fontSize: 17, color: INK, valign: "middle" });
    t.addImage({ path: A("bracket.png"), x: MX + 0.35, y: 3.0, w: 3.7, h: 3.7, objectName: "Bracket" });
    return t;
  };
  s = exercise(false);
  card(s, 5.55, 1.5, 7.18, 5.3, WHITE, "Questions card", true);
  const qs = ["Propose and justify TWO (2) product features that are well-suited for fabrication with sheet metal working.",
    "Propose and justify fabrication stages involved using the progressive die.",
    "Justify design considerations that should be applied to design the product for each stage based on your answer"];
  for (let i = 0; i < qs.length; i++) {
    const y = 1.75 + i * 1.65;
    badge(s, 5.85, y + 0.2, 0.65, (i + 1) + ".", "Question number " + (i + 1));
    text(s, "*" + qs[i] + "*", { x: 6.75, y, w: 5.75, h: 1.45, fontSize: 18, color: INK, valign: "middle" });
  }

  const answerSlide = (question, body, fs) => {
    const t = exercise(true);
    card(t, 5.55, 1.5, 7.18, 5.3, WHITE, "Answer card", true);
    text(t, "*" + question + "*", { x: 5.85, y: 1.62, w: 6.6, h: 0.95, fontSize: 17, bold: true, color: NAVY, valign: "middle" });
    t.addText(body, { x: 5.85, y: 2.65, w: 6.6, h: 4.05, fontSize: fs, color: INK, margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 2 });
  };
  const hd = (t, o = {}) => ({ t, b: false, o: { bold: true, color: NAVY, ...o } });
  const ans = { t: "ANSWER:", b: false, o: { bold: true, color: BLUE } };
  answerSlide("2. Propose and justify fabrication stages involved using the progressive die.", paras([ans,
    hd("Blanking"), "Cut the outline (outer shape).", "Prepare basic shape before other operations.",
    hd("Piercing"), "Make round holes.", "Do this before bending → avoid misalignment.",
    hd("Bending/Forming"), "Bend sides to angle needed.", "Do after piercing → holes remain accurate.",
    hd("Cut-off/Parting"), "Separate the part from strip.", "Last stage to keep alignment."], { indent: 16 }), 16);
  answerSlide("1. Propose and justify TWO (2) product features that are well-suited for fabrication with sheet metal working.", paras([ans,
    hd("Product Features (2) suitable for sheet metal working"),
    { t: "Round holes", o: { bold: true, color: NAVY } }, { t: "Easy to make with piercing process.", lvl: 1 }, { t: "Standard shape → good for bolts/screws.", lvl: 1 }, { t: "Reduces tool wear.", lvl: 1 },
    { t: "Simple bends", o: { bold: true, color: NAVY } }, { t: "Easy to form with bending process.", lvl: 1 }, { t: "No extra process needed.", lvl: 1 }, { t: "Increases strength of bracket.", lvl: 1 }],
  { indent: 16 }), 18);
  answerSlide("3. Justify design considerations that should be applied to design the product for each stage based on your answer.", paras([ans,
    { t: "Blanking", o: { bold: true, color: NAVY } }, { t: "Corners must have radius (not sharp) → reduce cracks and tool wear.", lvl: 1 },
    { t: "Piercing", o: { bold: true, color: NAVY } }, { t: "Hole diameter ≥ 1.2 × sheet thickness.", lvl: 1 }, { t: "Hole edge to part edge ≥ 2 × thickness.", lvl: 1 },
    { t: "Bending", o: { bold: true, color: NAVY } }, { t: "Bend radius ≥ sheet thickness.", lvl: 1 }, { t: "Holes should be ≥ 2 × thickness away from bend line.", lvl: 1 },
    { t: "Cut-off", o: { bold: true, color: NAVY } }, { t: "Keep carrier strip until final stage.", lvl: 1 }, { t: "Use pilot holes for accurate positioning.", lvl: 1 }],
  { indent: 16 }), 16);

  await pres.writeFile({ fileName: OUT });
  // pptxgenjs writes a <a:pPr> before every run of a multi-run paragraph; only the first is valid, drop the rest
  const JSZip = require("jszip");
  const fs = require("fs");
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    const xml = await zip.file(f).async("string");
    const fixed = xml.replace(/(<\/a:r>)<a:pPr\b[^>]*?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, "$1");
    if (fixed !== xml) zip.file(f, fixed);
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
