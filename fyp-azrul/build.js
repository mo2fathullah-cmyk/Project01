// Builds the FYP 1 proposal deck (UniMAP light theme) with pptxgenjs.
// Run from a folder that has pptxgenjs, react-icons, react, react-dom and sharp installed:
//   NODE_PATH=<that folder>/node_modules node build.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const A = (f) => path.join(__dirname, "assets", f);
const OUT = path.join(__dirname, "FYP1_Azrul_Danish_CNC_Milling_Hybrid_Composite.pptx");

// UniMAP brand: navy + royal blue, yellow highlight, red as a rare accent; light background.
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
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "Effect of Milling Parameters on Surface Roughness and Machining-Induced Damage of Sawdust-CSP/Epoxy Hybrid Composite";
pres.author = "Azrul Danish bin Syamsyul Hisyam";
pres.company = "Universiti Malaysia Perlis";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const NAVY = C.text2, INK = C.text1, BLUE = C.accent1, YEL = C.accent2, RED = C.accent3,
  GREY = C.accent5, TINT = C.background2, WHITE = C.background1;

const W = 13.333, MX = 0.6, CW = W - 2 * MX;

// ---------- icons ----------
async function icon(name, hex, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(fa[name], { color: "#" + hex, size: px })
  );
  const buf = await sharp(Buffer.from(svg)).resize(px, px).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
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

const footer = {
  text: {
    text: "FYP 1 Proposal  |  Azrul Danish bin Syamsyul Hisyam  |  UniMAP",
    options: { x: MX, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: GREY, margin: 0, valign: "middle" },
  },
};
pres.defineSlideMaster({
  title: "UNIMAP_CONTENT",
  background: { color: WHITE },
  margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { image: { path: A("decor-br.png"), x: W - 2.6, y: 7.5 - 2.6, w: 2.6, h: 2.6 } },
    { image: { path: A("logo-unimap.png"), x: W - MX - 1.75, y: 0.38, w: 1.75, h: 0.82 } },
    footer,
    {
      placeholder: {
        options: { name: "kicker", type: "body", x: MX, y: 0.4, w: 9.5, h: 0.32, fontSize: 12, bold: true,
          color: BLUE, charSpacing: 2, margin: 0, valign: "middle" },
        text: "",
      },
    },
    {
      placeholder: {
        options: { name: "title", type: "title", x: MX, y: 0.72, w: 10.2, h: 0.62, fontSize: 30, bold: true,
          color: NAVY, margin: 0, valign: "middle", align: "left", fontFace: THEME.headFontFace },
        text: "",
      },
    },
  ],
  slideNumber: { x: W - MX - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: GREY, align: "right" },
});

function content(kicker, title, section) {
  const s = pres.addSlide({ masterName: "UNIMAP_CONTENT", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  return s;
}

// small helpers
const card = (s, x, y, w, h, fill, name, opts = {}) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name,
    ...(opts.shadow ? { shadow: { type: "outer", color: "10235F", opacity: 0.14, blur: 8, offset: 2, angle: 90 } } : {}),
    ...(opts.line ? { line: opts.line } : {}),
  });
const badge = (s, x, y, d, txt, fill, color, name, size = 14) =>
  s.addText(txt, {
    shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0 },
    fontSize: size, bold: true, color, align: "center", valign: "middle", margin: 0, isTextBox: true,
    fontFace: THEME.headFontFace, objectName: name,
  });
const iconDisc = async (s, x, y, d, name, discFill, iconHex, objName) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: discFill }, line: { color: discFill, width: 0 }, objectName: objName + " disc" });
  const p = d * 0.26;
  s.addImage({ data: await icon(name, iconHex), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: objName + " icon" });
};

(async () => {
  // ======================= 1. TITLE =======================
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Opening" });
  s.addImage({ path: A("logo-unimap.png"), x: MX + 0.1, y: 0.45, w: 2.45, h: 1.15, objectName: "UniMAP logo" });
  s.addText("FINAL YEAR PROJECT 1  ·  PROPOSAL PRESENTATION", {
    x: MX + 0.1, y: 1.95, w: 7.4, h: 0.32, fontSize: 13, bold: true, color: BLUE, charSpacing: 2, margin: 0, isTextBox: true,
  });
  s.addText(
    "Effect of Milling Parameters on Surface Roughness and Machining-Induced Damage of Sawdust–Coconut Shell Powder/Epoxy Hybrid Composite during CNC Milling",
    { x: MX + 0.1, y: 2.35, w: 7.4, h: 2.35, fontSize: 27, bold: true, color: NAVY, fontFace: THEME.headFontFace,
      margin: 0, valign: "top", isTextBox: true, paraSpaceAfter: 0, lineSpacingMultiple: 1.05 }
  );
  // info panel
  card(s, MX + 0.1, 4.95, 7.4, 1.75, TINT, "Presenter panel");
  const info = [
    ["STUDENT", "Azrul Danish bin Syamsyul Hisyam"],
    ["SUPERVISOR", "PM Dr Fathullah Ghazli @ Ghazali"],
    ["PROGRAMME", "UR6540001 – Manufacturing"],
  ];
  info.forEach(([k, v], i) => {
    const y = 5.13 + i * 0.5;
    s.addText(k, { x: MX + 0.4, y, w: 1.7, h: 0.4, fontSize: 12, bold: true, color: BLUE, charSpacing: 1, margin: 0, valign: "middle", isTextBox: true });
    s.addText(v, { x: MX + 2.1, y, w: 5.2, h: 0.4, fontSize: 16, bold: i === 0, color: INK, margin: 0, valign: "middle", isTextBox: true });
  });
  // hero photo with yellow offset block
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.75, y: 0.95, w: 4.0, h: 5.75, rectRadius: 0.2, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Photo backing" });
  s.addImage({ path: A("cnc.jpg"), x: 8.45, y: 0.65, w: 4.0, h: 5.71, rounding: false, objectName: "CNC milling photo",
    altText: "CNC end mill cutting a workpiece" });
  s.addNotes("Introduce yourself, your supervisor and the project title. One sentence: this study looks at how CNC milling parameters affect the surface quality of a new natural-filler epoxy composite.");

  // ======================= 2. INTRODUCTION =======================
  pres.addSection({ title: "Introduction" });
  s = content("01  ·  INTRODUCTION", "Turning wood and coconut waste into a composite", "Introduction");
  const intro = [
    "Sawdust and coconut shell powder (CSP) are waste materials from the timber and agricultural industries.",
    "Both are used as natural fillers to improve the properties of epoxy composites.",
    "Combining sawdust and CSP forms a hybrid composite with potentially different mechanical properties.",
    "CNC milling is used to achieve the required shape and surface finish.",
    "Milling may cause surface roughness and damage such as particle pull-out and edge chipping.",
  ];
  s.addText(
    intro.map((t, i) => ({ text: t, options: { bullet: { indent: 18 }, breakLine: i < intro.length - 1 } })),
    { x: MX, y: 1.7, w: 7.6, h: 3.7, fontSize: 18, color: INK, margin: 0, valign: "top", paraSpaceAfter: 12, isTextBox: true }
  );
  card(s, MX, 5.52, 7.6, 1.15, TINT, "Aim callout");
  await iconDisc(s, MX + 0.22, 5.7, 0.85, "FaBullseye", HEX.dk2, HEX.accent2, "Aim");
  s.addText([
    { text: "This study: ", options: { bold: true, color: NAVY } },
    { text: "the effects of milling parameters on surface roughness (Ra) and machining-induced damage." },
  ], { x: MX + 1.3, y: 5.6, w: 6.1, h: 1.05, fontSize: 16, color: INK, margin: 0, valign: "middle", isTextBox: true });
  const photos = [["sawdust.jpg", "SAWDUST"], ["csp.jpg", "COCONUT SHELL POWDER"], ["epoxy.jpg", "EPOXY RESIN & HARDENER"]];
  photos.forEach(([f, lab], i) => {
    const y = 1.65 + i * 1.72;
    s.addImage({ path: A(f), x: 8.75, y, w: 3.98, h: 1.58, objectName: lab + " photo", altText: lab.toLowerCase() });
    s.addText(lab, { x: 8.75, y: y + 1.58 - 0.38, w: 2.9, h: 0.38, fill: { color: NAVY }, color: WHITE, fontSize: 11, bold: true,
      charSpacing: 1, margin: [0, 8, 0, 8], valign: "middle", isTextBox: true, objectName: lab + " label" });
  });
  s.addNotes("Explain where the two fillers come from and why they are attractive (cheap, renewable). Then link to the machining problem: parts made from these composites still need CNC milling, and milling can damage them.");

  // ======================= 3. BACKGROUND & PROBLEM =======================
  pres.addSection({ title: "Problem & objectives" });
  s = content("02  ·  BACKGROUND & PROBLEM STATEMENT", "Natural fillers work, but how do they machine?", "Problem & objectives");
  card(s, MX, 1.65, CW, 1.35, TINT, "Background panel");
  await iconDisc(s, MX + 0.25, 1.88, 0.9, "FaLeaf", HEX.dk2, HEX.accent2, "Background");
  s.addText([
    { text: "Background  ", options: { bold: true, color: NAVY } },
    { text: "Sawdust and CSP are natural waste materials that can be used as fillers in epoxy composites. However, their mechanical performance and surface quality during CNC milling depend on material composition and machining conditions." },
  ], { x: MX + 1.4, y: 1.72, w: CW - 1.65, h: 1.2, fontSize: 16, color: INK, margin: 0, valign: "middle", isTextBox: true });

  s.addText("PROBLEM STATEMENT", { x: MX, y: 3.25, w: 6, h: 0.35, fontSize: 14, bold: true, color: RED, charSpacing: 2, margin: 0, isTextBox: true });
  const probs = [
    ["Mechanical Properties", "Different sawdust and CSP filler compositions may affect the mechanical properties of epoxy composites."],
    ["Surface Quality & Machining Damage", "CNC milling may produce rough surfaces and machining-induced damage, such as particle pull-out and edge chipping."],
    ["Selection of Milling Parameters", "Suitable spindle speed, feed rate and depth of cut for minimising surface roughness and damage in this hybrid composite are not yet clearly established."],
  ];
  const pw = (CW - 0.6) / 3;
  probs.forEach(([t, d], i) => {
    const x = MX + i * (pw + 0.3), y = 3.75;
    card(s, x, y, pw, 2.85, WHITE, "Problem " + (i + 1), { shadow: true, line: { color: "D5DEEE", width: 1 } });
    badge(s, x + 0.25, y + 0.25, 0.6, String(i + 1).padStart(2, "0"), YEL, NAVY, "Problem number " + (i + 1), 15);
    s.addText(t, { x: x + 1.0, y: y + 0.2, w: pw - 1.2, h: 0.7, fontSize: 16, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: x + 0.25, y: y + 1.05, w: pw - 0.5, h: 1.7, fontSize: 17, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Background first, then the three problems. Stress problem 3: no clear guideline yet for milling this specific hybrid composite. That is the gap this project fills.");

  // ======================= 4. OBJECTIVES =======================
  s = content("02  ·  OBJECTIVES", "Three objectives, from material to machining", "Problem & objectives");
  const objs = [
    ["EVALUATE", "Mechanical Properties", "To evaluate the mechanical properties of sawdust–CSP/epoxy hybrid composites with different filler compositions.", "FaFlask"],
    ["INVESTIGATE", "Machining Performance", "To investigate the effects of spindle speed, feed rate and depth of cut on surface roughness and machining-induced damage during CNC milling.", "FaCogs"],
    ["DETERMINE", "Optimisation", "To determine suitable milling parameters for minimising surface roughness and machining-induced damage using the Taguchi method.", "FaSlidersH"],
  ];
  for (let i = 0; i < objs.length; i++) {
    const [verb, t, d, ic] = objs[i];
    const y = 1.7 + i * 1.72;
    card(s, MX, y, CW, 1.5, i % 2 ? WHITE : TINT, "Objective " + (i + 1), i % 2 ? { line: { color: "D5DEEE", width: 1 } } : {});
    s.addText(String(i + 1).padStart(2, "0"), { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: MX + 0.25, y: y + 0.2, w: 1.1, h: 1.1,
      fill: { color: NAVY }, line: { color: NAVY, width: 0 }, fontSize: 32, bold: true, color: WHITE, align: "center", valign: "middle",
      fontFace: THEME.headFontFace, margin: 0, isTextBox: true, objectName: "Objective number " + (i + 1) });
    s.addText([
      { text: verb + "   ", options: { color: BLUE, bold: true, fontSize: 12, charSpacing: 2 } },
      { text: t, options: { color: NAVY, bold: true, fontSize: 18 } },
    ], { x: MX + 1.65, y: y + 0.16, w: 9.0, h: 0.45, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: MX + 1.65, y: y + 0.62, w: 9.2, h: 0.75, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
    await iconDisc(s, MX + CW - 1.2, y + 0.3, 0.9, ic, HEX.accent2, HEX.dk2, "Objective " + (i + 1));
  }
  s.addNotes("Read each objective as: material first (which composition is best), then machining (how each parameter matters), then optimisation (which setting to recommend).");

  // ======================= 5. LITERATURE REVIEW =======================
  pres.addSection({ title: "Literature review" });
  s = content("03  ·  LITERATURE REVIEW", "Previous work covers the parts, not the whole", "Literature review");
  const hdr = ["Author", "Paper Title", "Methodology", "Key Findings", "Limitation / Research Gap"].map((t) => ({
    text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center", valign: "middle" },
  }));
  const lit = [
    ["Koyuncu (2022)", "Experimental Investigation of Epoxy Matrix and Pine Wood Sawdust Reinforced Composite Materials", "Prepared sawdust–epoxy composites with different filler contents and conducted mechanical testing.", "Sawdust content influenced tensile and flexural properties.", "Focused on mechanical properties rather than CNC milling parameters."],
    ["Muhmmed et al. (2026)", "Effect of Ultrafine Coconut Shell Bio-Filler on the Mechanical Performance and Failure Mechanisms of Epoxy Composites", "Used CSP particles below 45 µm at different filler contents (2.5–10 wt.%).", "Mechanical performance improved, with 10 wt.% CSP giving the best overall results.", "Investigated CSP–epoxy without sawdust; no focus on CNC milling."],
    ["Zhu et al. (2022)", "Machinability of Different Wood-Plastic Composites during Peripheral Milling", "Peripheral milling; evaluated cutting force, temperature and surface quality.", "Polymer matrix type influenced machining performance.", "Used wood–plastic composites rather than sawdust–CSP/epoxy."],
    ["Zhu et al. (2024)", "Effects of Milling Methods on Cutting Performance of Wood–Plastic Composites Based on Principal Component Analysis", "Compared straight-tooth, helical and tapered milling methods.", "Milling method and cutting conditions affected machining performance.", "Did not investigate the proposed hybrid epoxy composite."],
    ["Murthy et al. (2024)", "CNC Milling of Jute–Epoxy and Carbon–Epoxy Composites", "Investigated machining parameters using experimental design and optimisation.", "Material type and cutting conditions affected cutting force and surface roughness.", "Focused on fibre-reinforced composites rather than natural particulate hybrids."],
  ];
  const rows = [hdr, ...lit.map((r, ri) => r.map((t, ci) => ({
    text: t, options: {
      bold: ci === 0, color: ci === 0 ? NAVY : INK, valign: "middle", align: ci === 0 ? "left" : "left",
      fill: { color: ci === 4 ? "FFF6D1" : (ri % 2 ? WHITE : TINT) },
    },
  })))];
  s.addTable(rows, { x: MX, y: 1.6, w: CW, colW: [1.55, 2.85, 2.6, 2.55, 2.583], rowH: [0.4, 0.86, 0.86, 0.78, 0.86, 0.78],
    fontSize: 11, margin: [3, 6, 3, 6], border: { type: "solid", pt: 0.75, color: "D5DEEE" }, objectName: "Literature table" });
  card(s, MX, 6.28, CW, 0.55, NAVY, "Gap callout");
  s.addText([
    { text: "RESEARCH GAP   ", options: { bold: true, color: YEL, charSpacing: 2, fontSize: 12 } },
    { text: "No study yet on the CNC milling of a sawdust–CSP/epoxy hybrid composite.", options: { color: WHITE, fontSize: 15, bold: true } },
  ], { x: MX + 0.25, y: 6.28, w: CW - 0.5, h: 0.55, margin: 0, valign: "middle", isTextBox: true });
  s.addNotes("Walk across the yellow column: each study leaves out either the hybrid filler or the CNC milling. That gives the gap at the bottom.");

  // ======================= 6. METHODOLOGY FLOW =======================
  pres.addSection({ title: "Methodology" });
  s = content("04  ·  METHODOLOGY", "Seven steps in two phases", "Methodology");
  const steps = [
    ["Literature Review", "Previous studies on hybrid composites and CNC milling", "FaBook"],
    ["Material Preparation", "Sawdust, CSP, epoxy resin and hardener", "FaBlender"],
    ["Composite Fabrication", "Mixing, moulding and room-temperature curing", "FaLayerGroup"],
    ["Mechanical Testing", "Tensile, flexural and impact tests", "FaWeightHanging"],
    ["Select Best Hybrid Ratio", "Choose composition from the mechanical results", "FaCheckCircle"],
    ["CNC Milling & Measurement", "Taguchi L9; measure Ra and machining-induced damage", "FaIndustry"],
    ["Analysis & Optimisation", "Compare results; find suitable milling parameters", "FaChartLine"],
  ];
  const phases = [["PHASE A", "Material development", 1.7, [0, 1, 2, 3]], ["PHASE B", "Machining study", 4.3, [4, 5, 6]]];
  const sx = MX + 1.85, sw = 2.25, sg = 0.42;
  for (const [ph, phName, y, idx] of phases) {
    s.addText([
      { text: ph, options: { bold: true, color: BLUE, fontSize: 12, charSpacing: 2, breakLine: true } },
      { text: phName, options: { bold: true, color: NAVY, fontSize: 16 } },
    ], { x: MX, y, w: 1.6, h: 2.25, margin: 0, valign: "middle", isTextBox: true });
    for (let k = 0; k < idx.length; k++) {
      const i = idx[k], [t, d, ic] = steps[i], x = sx + k * (sw + sg);
      card(s, x, y, sw, 2.25, i < 4 ? TINT : WHITE, "Step " + (i + 1), i < 4 ? {} : { line: { color: "D5DEEE", width: 1 }, shadow: true });
      badge(s, x + 0.18, y + 0.18, 0.55, String(i + 1).padStart(2, "0"), NAVY, WHITE, "Step number " + (i + 1), 13);
      s.addImage({ data: await icon(ic, HEX.accent1), x: x + sw - 0.62, y: y + 0.26, w: 0.4, h: 0.4, objectName: "Step icon " + (i + 1) });
      s.addText(t, { x: x + 0.18, y: y + 0.85, w: sw - 0.36, h: 0.55, fontSize: 15, bold: true, color: NAVY, margin: 0, valign: "top", isTextBox: true });
      s.addText(d, { x: x + 0.18, y: y + 1.42, w: sw - 0.36, h: 0.75, fontSize: 13, color: INK, margin: 0, valign: "top", isTextBox: true });
      if (k < idx.length - 1) {
        s.addShape(pres.shapes.RIGHT_ARROW, { x: x + sw + 0.07, y: y + 0.97, w: 0.28, h: 0.3, fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "Arrow " + (i + 1) });
      }
    }
  }
  // outcome tile closing phase B
  const ox = sx + 3 * (sw + sg);
  s.addShape(pres.shapes.RIGHT_ARROW, { x: ox - sg + 0.07, y: 4.3 + 0.97, w: 0.28, h: 0.3, fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "Arrow 7" });
  card(s, ox, 4.3, sw, 2.25, YEL, "Outcome tile");
  await iconDisc(s, ox + 0.18, 4.48, 0.62, "FaBullseye", HEX.dk2, HEX.accent2, "Outcome");
  s.addText([
    { text: "OUTPUT", options: { bold: true, fontSize: 12, charSpacing: 2, color: NAVY, breakLine: true } },
    { text: "Recommended milling parameters for this composite", options: { bold: true, fontSize: 15, color: NAVY } },
  ], { x: ox + 0.18, y: 5.2, w: sw - 0.36, h: 1.2, margin: 0, valign: "top", isTextBox: true });
  // link from step 04 down to step 05
  s.addShape(pres.shapes.LINE, { x: sx + 3 * (sw + sg) + sw / 2, y: 3.95, w: 0, h: 0.17, line: { color: BLUE, width: 2 }, objectName: "Link A-B 1" });
  s.addShape(pres.shapes.LINE, { x: sx + sw / 2, y: 4.12, w: 3 * (sw + sg), h: 0, line: { color: BLUE, width: 2 }, objectName: "Link A-B 2" });
  s.addShape(pres.shapes.LINE, { x: sx + sw / 2, y: 4.12, w: 0, h: 0.18, line: { color: BLUE, width: 2, endArrowType: "triangle" }, objectName: "Link A-B 3" });
  s.addNotes(
    "Steps in detail:\n1. Prepare sawdust, coconut shell powder, epoxy resin and hardener.\n2. Fabricate hybrid composites using different filler ratios.\n3. Conduct tensile, flexural and impact testing.\n4. Select a suitable hybrid composition based on mechanical test results.\n5. Perform nine CNC milling runs using the Taguchi L9 design.\n6. Measure surface roughness (Ra) and machining-induced damage.\n7. Analyse the results to identify suitable milling parameters."
  );

  // ======================= 7. FILLER COMPOSITION =======================
  s = content("04  ·  FILLER COMPOSITION", "Five samples, one fixed filler loading", "Methodology");
  // fabrication process column
  card(s, MX, 1.65, 3.9, 5.15, TINT, "Fabrication panel");
  s.addText("FABRICATION PROCESS", { x: MX + 0.3, y: 1.8, w: 3.4, h: 0.35, fontSize: 12, bold: true, color: BLUE, charSpacing: 2, margin: 0, isTextBox: true });
  const fab = ["Weigh sawdust and CSP", "Mix fillers with epoxy resin", "Add hardener and mix", "Pour mixture into mould", "Cure at room temperature", "Remove specimen from mould"];
  s.addShape(pres.shapes.LINE, { x: MX + 0.6, y: 2.55, w: 0, h: 3.75, line: { color: "AFC2E6", width: 2 }, objectName: "Process line" });
  fab.forEach((t, i) => {
    const y = 2.3 + i * 0.73;
    badge(s, MX + 0.33, y, 0.54, String(i + 1), NAVY, WHITE, "Fabrication step " + (i + 1), 14);
    s.addText(t, { x: MX + 1.05, y, w: 2.75, h: 0.54, fontSize: 15, color: INK, margin: 0, valign: "middle", isTextBox: true });
  });
  // mixing ratio chart
  s.addText("MIXING RATIO (wt.%)", { x: 4.85, y: 1.65, w: 4.6, h: 0.35, fontSize: 12, bold: true, color: BLUE, charSpacing: 2, margin: 0, isTextBox: true });
  s.addChart(pres.charts.BAR, [
    { name: "Sawdust", labels: ["Sample 1", "Sample 2", "Sample 3", "Sample 4", "Sample 5"], values: [20, 15, 10, 5, 0] },
    { name: "CSP", labels: ["Sample 1", "Sample 2", "Sample 3", "Sample 4", "Sample 5"], values: [0, 5, 10, 15, 20] },
  ], {
    x: 4.75, y: 2.0, w: 4.75, h: 4.0, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 45,
    chartColors: ["B07A3B", "5B3A1E"], catAxisOrientation: "maxMin",
    valAxisMinVal: 0, valAxisMaxVal: 20, valAxisMajorUnit: 5, valAxisHidden: true,
    valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLabelColor: HEX.dk1, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt", catAxisLineShow: false,
    showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF", dataLabelFontSize: 13, dataLabelFontBold: true,
    dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0;;;",
    showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: "+mn-lt", legendColor: HEX.dk1,
    objectName: "Mixing ratio chart",
  });
  s.addText("Epoxy + hardener = 80 wt.% in every sample", { x: 4.85, y: 6.1, w: 4.6, h: 0.5, fontSize: 14, italic: true, color: GREY, margin: 0, valign: "middle", isTextBox: true });
  // fixed facts column
  const facts = [["20 wt.%", "Fixed total filler (sawdust + CSP)"], ["80 wt.%", "Fixed epoxy system (resin + hardener)"], ["1 hybrid", "Best composition goes on to CNC milling"]];
  facts.forEach(([n, t], i) => {
    const y = 1.65 + i * 1.75;
    card(s, 9.85, y, 2.88, 1.55, i === 2 ? NAVY : WHITE, "Fact " + (i + 1), i === 2 ? {} : { line: { color: "D5DEEE", width: 1 }, shadow: true });
    s.addText(n, { x: 10.05, y: y + 0.12, w: 2.5, h: 0.7, fontSize: 30, bold: true, color: i === 2 ? YEL : NAVY, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t, { x: 10.05, y: y + 0.82, w: 2.55, h: 0.62, fontSize: 13, color: i === 2 ? WHITE : INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("Total filler stays at 20 wt.% and epoxy at 80 wt.%. Only the sawdust-to-CSP split changes, from all sawdust (Sample 1) to all CSP (Sample 5). Mechanical tests then pick the best sample for milling.");

  // ======================= 8. JUSTIFICATION =======================
  s = content("04  ·  JUSTIFICATION OF FILLER LOADING", "Why 20 wt.% filler: evidence from the literature", "Methodology");
  const ev = [
    ["15 wt.%", "sawdust", "Koyuncu (2022)", "15 wt.% sawdust achieved the highest tensile and flexural strengths among the tested compositions."],
    ["10 wt.%", "CSP", "Muhmmed et al. (2026)", "10 wt.% CSP showed the best mechanical performance in the 2.5–10 wt.% range tested."],
    ["≈30%", "higher tensile", "Siregar et al. (2023)", "20 wt.% sawdust showed approximately 30% higher tensile performance than 10\u00A0wt.%."],
  ];
  const ew = 2.75, eg = 0.28;
  ev.forEach(([n, unit, who, t], i) => {
    const x = MX + i * (ew + eg), y = 1.65;
    card(s, x, y, ew, 4.0, i === 1 ? TINT : WHITE, "Evidence " + (i + 1), i === 1 ? {} : { line: { color: "D5DEEE", width: 1 }, shadow: true });
    s.addText(n, { x: x + 0.25, y: y + 0.25, w: ew - 0.5, h: 0.85, fontSize: 40, bold: true, color: NAVY, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true });
    s.addText(unit, { x: x + 0.25, y: y + 1.1, w: ew - 0.5, h: 0.35, fontSize: 15, bold: true, color: BLUE, margin: 0, valign: "middle", isTextBox: true });
    s.addText(who, { x: x + 0.25, y: y + 1.65, w: ew - 0.5, h: 0.35, fontSize: 14, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t, { x: x + 0.25, y: y + 2.05, w: ew - 0.5, h: 1.8, fontSize: 17, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  const bw = 3 * ew + 2 * eg;
  card(s, MX, 5.9, bw, 0.9, NAVY, "Decision banner");
  s.addText([
    { text: "DESIGN DECISION   ", options: { bold: true, color: YEL, charSpacing: 2, fontSize: 12 } },
    { text: "Total filler fixed at 20 wt.%; sawdust : CSP varied from 20 : 0 to 0 : 20.", options: { bold: true, color: WHITE, fontSize: 15 } },
  ], { x: MX + 0.25, y: 5.9, w: bw - 0.5, h: 0.9, margin: 0, valign: "middle", isTextBox: true });
  s.addImage({ path: A("resin.jpg"), x: 9.85, y: 1.65, w: 2.88, h: 5.15, objectName: "Epoxy mixing photo", altText: "Mixing epoxy resin and hardener" });
  s.addNotes("Each study supports part of the loading range. Together they justify keeping total filler at 20 wt.% while changing the sawdust/CSP split.");

  // ======================= 9. EXPERIMENTAL DESIGN =======================
  s = content("04  ·  EXPERIMENTAL DESIGN", "Taguchi L9: three factors, three levels, nine runs", "Methodology");
  const stages = [
    ["STAGE 1", "Mechanical Testing", ["Prepare different sawdust–CSP/epoxy filler ratios", "Conduct tensile, flexural and impact tests", "Select a suitable hybrid composition"], "FaFlask"],
    ["STAGE 2", "CNC Milling Experiment", ["Method: Taguchi L9 orthogonal array", "Inputs: spindle speed, feed rate, depth of cut", "Design: 3 factors × 3 levels = 9 runs"], "FaIndustry"],
  ];
  for (let i = 0; i < stages.length; i++) {
    const [st, t, pts, ic] = stages[i], y = 1.65 + i * 2.6;
    card(s, MX, y, 5.7, 2.4, i ? WHITE : TINT, st, i ? { line: { color: "D5DEEE", width: 1 }, shadow: true } : {});
    await iconDisc(s, MX + 0.25, y + 0.25, 0.75, ic, HEX.dk2, HEX.accent2, st);
    s.addText([
      { text: st, options: { bold: true, color: BLUE, fontSize: 12, charSpacing: 2, breakLine: true } },
      { text: t, options: { bold: true, color: NAVY, fontSize: 18 } },
    ], { x: MX + 1.2, y: y + 0.2, w: 4.3, h: 0.85, margin: 0, valign: "middle", isTextBox: true });
    s.addText(pts.map((p, k) => ({ text: p, options: { bullet: { indent: 16 }, breakLine: k < pts.length - 1 } })),
      { x: MX + 1.2, y: y + 1.1, w: 4.4, h: 1.2, fontSize: 16, color: INK, margin: 0, valign: "top", paraSpaceAfter: 3, isTextBox: true });
  }
  // parameter table
  const th = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center" } });
  const tr = (p, u, a, b, c, odd) => [
    { text: [{ text: p, options: { bold: true, color: NAVY, breakLine: true } }, { text: u, options: { color: GREY, fontSize: 12 } }], options: { fill: { color: odd ? TINT : WHITE } } },
    ...[a, b, c].map((v) => ({ text: v, options: { align: "center", fill: { color: odd ? TINT : WHITE }, fontSize: 18, bold: true, color: INK } })),
  ];
  s.addText("CONTROL FACTORS & LEVELS", { x: 6.85, y: 1.65, w: 5.9, h: 0.35, fontSize: 12, bold: true, color: BLUE, charSpacing: 2, margin: 0, isTextBox: true });
  s.addTable([
    [th("Parameter"), th("Level 1"), th("Level 2"), th("Level 3")],
    tr("Spindle speed", "rpm", "1000", "2000", "3000", true),
    tr("Feed rate", "mm/min", "100", "300", "500", false),
    tr("Depth of cut", "mm", "0.25", "0.5", "1.0", true),
  ], { x: 6.85, y: 2.05, w: 5.88, colW: [2.28, 1.2, 1.2, 1.2], rowH: [0.45, 0.72, 0.72, 0.72], fontSize: 15, valign: "middle",
    margin: [3, 8, 3, 8], border: { type: "solid", pt: 0.75, color: "D5DEEE" }, objectName: "Factor table" });
  s.addText("OUTPUT RESPONSES", { x: 6.85, y: 4.95, w: 5.9, h: 0.35, fontSize: 12, bold: true, color: BLUE, charSpacing: 2, margin: 0, isTextBox: true });
  const resp = [["Surface roughness (Ra)", "FaRuler"], ["Machining-induced damage", "FaSearch"]];
  for (let i = 0; i < resp.length; i++) {
    const x = 6.85 + i * 3.04;
    card(s, x, 5.4, 2.84, 1.25, YEL, "Response " + (i + 1));
    await iconDisc(s, x + 0.2, 5.6, 0.85, resp[i][1], HEX.dk2, HEX.accent2, "Response " + (i + 1));
    s.addText(resp[i][0], { x: x + 1.2, y: 5.45, w: 1.5, h: 1.15, fontSize: 15, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  }
  s.addNotes("Stage 1 picks the composite. Stage 2 mills it with the Taguchi L9 array: three factors at three levels gives nine runs instead of 27 for a full factorial. Responses are Ra and visible damage (pull-out, edge chipping).");

  // ======================= 10. EXPECTED OUTCOME =======================
  pres.addSection({ title: "Outcome & summary" });
  s = content("05  ·  EXPECTED OUTCOME", "What this study will deliver", "Outcome & summary");
  const outs = [
    ["Mechanical Properties", "Identify a suitable sawdust–CSP/epoxy hybrid composition based on mechanical test results.", "FaFlask"],
    ["Machining Performance", "Determine the effects of spindle speed, feed rate and depth of cut on surface roughness and machining-induced damage.", "FaCogs"],
    ["Influential Milling Parameters", "Identify the milling parameters that have the greatest influence on surface quality.", "FaChartLine"],
    ["Suitable Milling Conditions", "Recommend suitable CNC milling parameters to minimise surface roughness and machining-induced damage.", "FaCheckCircle"],
  ];
  const gw = (CW - 0.3) / 2, gh = 2.4;
  for (let i = 0; i < outs.length; i++) {
    const [t, d, ic] = outs[i], x = MX + (i % 2) * (gw + 0.3), y = 1.65 + Math.floor(i / 2) * (gh + 0.3);
    const tinted = i === 0 || i === 3;
    card(s, x, y, gw, gh, tinted ? TINT : WHITE, "Outcome " + (i + 1), tinted ? {} : { line: { color: "D5DEEE", width: 1 }, shadow: true });
    await iconDisc(s, x + 0.3, y + 0.35, 1.0, ic, HEX.dk2, HEX.accent2, "Outcome " + (i + 1));
    s.addText([
      { text: String(i + 1).padStart(2, "0"), options: { bold: true, color: BLUE, fontSize: 13, charSpacing: 2, breakLine: true } },
      { text: t, options: { bold: true, color: NAVY, fontSize: 19 } },
    ], { x: x + 1.6, y: y + 0.3, w: gw - 1.9, h: 0.8, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: x + 1.6, y: y + 1.2, w: gw - 1.9, h: 1.05, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
  }
  s.addNotes("Each outcome maps back to an objective: composition (objective 1), parameter effects and the most influential parameter (objective 2), recommended settings (objective 3).");

  // ======================= 11. SUMMARY =======================
  s = content("05  ·  SUMMARY", "The project at a glance", "Outcome & summary");
  const sum = [
    ["Composite", "Sawdust–CSP epoxy hybrid composites with different filler compositions.", "FaLayerGroup"],
    ["Mechanical tests", "Mechanical testing selects a suitable hybrid composition.", "FaWeightHanging"],
    ["Taguchi L9", "CNC milling carried out using the Taguchi (9 runs) experimental design.", "FaIndustry"],
    ["Evaluate", "Effects of spindle speed, feed rate and depth of cut on Ra and damage are evaluated.", "FaSearch"],
    ["Recommend", "Suitable milling parameters for better surface quality and less damage.", "FaBullseye"],
  ];
  const cw5 = (CW - 4 * 0.25) / 5;
  s.addShape(pres.shapes.LINE, { x: MX + cw5 / 2, y: 2.35, w: CW - cw5, h: 0, line: { color: "AFC2E6", width: 3 }, objectName: "Journey line" });
  for (let i = 0; i < sum.length; i++) {
    const [t, d, ic] = sum[i], x = MX + i * (cw5 + 0.25), last = i === sum.length - 1;
    await iconDisc(s, x + cw5 / 2 - 0.6, 1.75, 1.2, ic, last ? HEX.accent2 : HEX.dk2, last ? HEX.dk2 : HEX.accent2, "Summary " + (i + 1));
    card(s, x, 3.2, cw5, 3.2, last ? NAVY : TINT, "Summary card " + (i + 1));
    s.addText([
      { text: "STEP " + (i + 1), options: { bold: true, color: last ? YEL : BLUE, fontSize: 12, charSpacing: 2, breakLine: true } },
      { text: t, options: { bold: true, color: last ? WHITE : NAVY, fontSize: 18 } },
    ], { x: x + 0.2, y: 3.35, w: cw5 - 0.4, h: 0.85, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: x + 0.2, y: 4.3, w: cw5 - 0.4, h: 1.95, fontSize: 17, color: last ? WHITE : INK, margin: 0, valign: "top", isTextBox: true });
  }
  s.addNotes("Close the technical part in one breath: make the composite, test it, mill it with Taguchi L9, evaluate the effects, and recommend the best milling settings.");

  // ======================= 12. REFERENCES =======================
  pres.addSection({ title: "References" });
  s = content("06  ·  REFERENCES", "References", "References");
  const refs = [
    "T. S. Sikhosana et al., “Sawdust as a byproduct of wood processing: Properties, applications and a reinforcing filler in hybrid polymer composites,” Polymers, 2025.",
    "M. Koyuncu, “Experimental investigation of epoxy matrix and pine sawdust reinforced wood-polymer composite materials,” BioResources, 2022.",
    "A. A. Muhmmed et al., “Effect of ultrafine coconut shell bio-filler on the mechanical performance and failure mechanisms of epoxy composites,” International Journal on Advanced Science, Engineering and Information Technology, 2026.",
    "Zhu et al., “Machinability of different wood-plastic composites during peripheral milling,” Materials, 2022.",
    "Zhu et al., “Effects of milling methods on cutting performance of wood-plastic composites based on principal component analysis,” Forests, 2024.",
    "B. Rama Murthy et al., “A comparative study on milling-induced surface roughness during milling of jute–epoxy and carbon–epoxy composites and optimization for better surface finish through Taguchi and RSM techniques,” AIP Advances, 2024.",
    "M. Slamani et al., “Effect of milling parameters on the surface quality of a flax fiber-reinforced polymer composite,” Proc. IMechE, Part E: Journal of Process Mechanical Engineering, 2022.",
    "M. J. Suriani et al., “Delamination and manufacturing defects in natural fiber-reinforced hybrid composite: A review,” Polymers, 2021.",
    "Siregar et al., 2023. Full article title and journal details pending verification.",
    "Phetsuwan et al., 2025. Full article title and journal details pending verification.",
  ];
  // build runs manually so the number is bold
  const refRuns = (list, start) => list.flatMap((r, k) => [
    { text: `[${start + k}]  `, options: { bold: true, color: NAVY } },
    { text: r, options: { breakLine: k < list.length - 1 } },
  ]);
  s.addText(refRuns(refs.slice(0, 5), 1), { x: MX, y: 1.6, w: 5.85, h: 5.2, fontSize: 14, color: INK, margin: 0, valign: "top", paraSpaceAfter: 12, isTextBox: true, objectName: "References 1-5" });
  s.addText(refRuns(refs.slice(5), 6), { x: MX + 6.28, y: 1.6, w: 5.85, h: 5.2, fontSize: 14, color: INK, margin: 0, valign: "top", paraSpaceAfter: 12, isTextBox: true, objectName: "References 6-10" });

  // ======================= 13. THANK YOU =======================
  pres.addSection({ title: "Closing" });
  s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Closing" });
  s.addImage({ path: A("logo-unimap.png"), x: (W - 3.0) / 2, y: 1.05, w: 3.0, h: 1.4, objectName: "UniMAP logo" });
  s.addText("Thank You", { x: 1.5, y: 2.85, w: W - 3, h: 1.3, fontSize: 66, bold: true, color: NAVY, align: "center", valign: "middle", fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText("QUESTIONS & DISCUSSION", { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, x: (W - 4.2) / 2, y: 4.35, w: 4.2, h: 0.6,
    fill: { color: YEL }, line: { color: YEL, width: 0 }, fontSize: 15, bold: true, color: NAVY, charSpacing: 3, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Q&A pill" });
  s.addText([
    { text: "Azrul Danish bin Syamsyul Hisyam", options: { bold: true, color: INK, breakLine: true } },
    { text: "Supervisor: PM Dr Fathullah Ghazli @ Ghazali  ·  UR6540001 Manufacturing", options: { color: GREY } },
  ], { x: 1.5, y: 5.3, w: W - 3, h: 0.8, fontSize: 15, align: "center", valign: "middle", margin: 0, isTextBox: true });

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
