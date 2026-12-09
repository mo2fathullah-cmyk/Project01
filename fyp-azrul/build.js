// Builds the FYP 1 proposal deck (UniMAP light theme) with pptxgenjs.
// Every word on the slides is copied from the original PDF; only the design changes.
// Run: PPTX_SKILL=<pptx skill dir> NODE_PATH=<folder>/node_modules node build.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const A = (f) => path.join(__dirname, "assets", f);
const OUT = path.join(__dirname, "FYP1_Azrul_Danish_CNC_Milling_Hybrid_Composite.pptx");

// UniMAP brand: navy + royal blue, yellow highlight; light background.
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
pres.title = "Effect of Milling Parameters on Surface Roughness and Machining-Induced Damage of Sawdust–Coconut Shell Powder/Epoxy Hybrid Composite during CNC Milling";
pres.author = "Azrul Danish bin Syamsyul Hisyam";
pres.company = "Universiti Malaysia Perlis";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const NAVY = C.text2, INK = C.text1, BLUE = C.accent1, YEL = C.accent2, GREY = C.accent5,
  TINT = C.background2, WHITE = C.background1;
const LINE = "D5DEEE";

const W = 13.333, MX = 0.6, CW = W - 2 * MX;

// ---------- icons ----------
async function icon(name, hex, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + hex, size: px }));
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
pres.defineSlideMaster({
  title: "UNIMAP_CONTENT",
  background: { color: WHITE },
  margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { image: { path: A("decor-br.png"), x: W - 2.6, y: 7.5 - 2.6, w: 2.6, h: 2.6 } },
    { image: { path: A("logo-unimap.png"), x: W - MX - 1.75, y: 0.32, w: 1.75, h: 0.82 } },
    {
      placeholder: {
        options: { name: "title", type: "title", x: MX, y: 0.42, w: 10.2, h: 0.7, fontSize: 30, bold: true,
          color: NAVY, margin: 0, valign: "middle", align: "left", fontFace: THEME.headFontFace },
        text: "",
      },
    },
  ],
  slideNumber: { x: W - MX - 0.5, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: GREY, align: "right" },
});

function content(title, section) {
  const s = pres.addSlide({ masterName: "UNIMAP_CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
}

// ---------- helpers ----------
const card = (s, x, y, w, h, fill, name, opts = {}) =>
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: opts.line || { color: fill, width: 0 }, objectName: name,
    ...(opts.shadow ? { shadow: { type: "outer", color: "10235F", opacity: 0.14, blur: 8, offset: 2, angle: 90 } } : {}),
  });
const outlined = () => ({ line: { color: LINE, width: 1 }, shadow: true });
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
const label = (s, t, x, y, w) =>
  s.addText(t, { x, y, w, h: 0.36, fontSize: 16, bold: true, color: NAVY, charSpacing: 1, margin: 0, valign: "middle", isTextBox: true });
const bullets = (items, o = {}) => items.map((t, i) => ({
  text: t, options: { bullet: { indent: o.indent || 18 }, breakLine: i < items.length - 1 },
}));
const th = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "center", valign: "middle" } });

(async () => {
  // ======================= 1. TITLE =======================
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Opening" });
  s.addImage({ path: A("logo-unimap.png"), x: MX + 0.1, y: 0.45, w: 2.45, h: 1.15, objectName: "UniMAP logo" });
  s.addText(
    "EFFECT OF MILLING PARAMETERS ON SURFACE ROUGHNESS AND MACHINING-INDUCED DAMAGE OF SAWDUST–COCONUT SHELL POWDER/EPOXY HYBRID COMPOSITE DURING CNC MILLING",
    { x: MX + 0.1, y: 1.85, w: 7.5, h: 2.9, fontSize: 25, bold: true, color: NAVY, fontFace: THEME.headFontFace,
      margin: 0, valign: "middle", isTextBox: true, lineSpacingMultiple: 1.05 }
  );
  card(s, MX + 0.1, 4.95, 7.5, 1.75, TINT, "Presenter panel");
  const info = [
    ["STUDENT’S NAME :", "AZRUL DANISH BIN SYAMSYUL HISYAM"],
    ["SUPERVISOR :", "PM DR FATHULLAH GHAZLI @ GHAZALI"],
    ["PROGRAMME :", "UR6540001 - MANUFACTURING"],
  ];
  info.forEach(([k, v], i) => {
    const y = 5.13 + i * 0.5;
    s.addText(k, { x: MX + 0.35, y, w: 2.15, h: 0.4, fontSize: 14, bold: true, color: BLUE, margin: 0, valign: "middle", isTextBox: true });
    s.addText(v, { x: MX + 2.55, y, w: 4.95, h: 0.4, fontSize: 15, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.75, y: 0.95, w: 4.0, h: 5.75, rectRadius: 0.2, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Photo backing" });
  s.addImage({ path: A("cnc.jpg"), x: 8.45, y: 0.65, w: 4.0, h: 5.71, objectName: "CNC milling photo", altText: "CNC end mill cutting a workpiece" });

  // ======================= 2. INTRODUCTION =======================
  pres.addSection({ title: "Introduction" });
  s = content("INTRODUCTION", "Introduction");
  s.addText(bullets([
    "Sawdust and coconut shell powder (CSP) are waste materials from timber and agricultural industries.",
    "Both materials are used as natural fillers to improve epoxy composite properties.",
    "Combining sawdust and CSP forms a hybrid composite with potentially different mechanical properties.",
    "CNC milling is used to achieve the required shape and surface finish.",
    "Milling may cause surface roughness and damage such as particle pull-out and edge chipping.",
    "This study investigates the effects of milling parameters on surface roughness (Ra) and machining-induced damage.",
  ]), { x: MX, y: 1.45, w: CW, h: 3.0, fontSize: 18, color: INK, margin: 0, valign: "top", paraSpaceAfter: 8, isTextBox: true, objectName: "Introduction points" });
  const photos = [["sawdust.jpg", "SAWDUST"], ["csp.jpg", "CSP"], ["epoxy.jpg", "EPOXY & HARDERNER"]];
  const phw = 3.7, phg = (CW - 3 * phw) / 2;
  photos.forEach(([f, lab], i) => {
    const x = MX + i * (phw + phg), y = 4.6;
    card(s, x - 0.08, y - 0.08, phw + 0.16, 2.05 + 0.62, WHITE, lab + " frame", outlined());
    s.addImage({ path: A(f), x, y, w: phw, h: 2.05, objectName: lab + " photo", altText: lab.toLowerCase() });
    s.addText(lab, { x, y: y + 2.1, w: phw, h: 0.4, fontSize: 15, bold: true, color: NAVY, align: "center", charSpacing: 1, margin: 0, valign: "middle", isTextBox: true, objectName: lab + " label" });
  });

  // ======================= 3. BACKGROUND & PROBLEM STATEMENT =======================
  pres.addSection({ title: "Background & objective" });
  s = content("BACKGROUND", "Background & objective");
  card(s, MX, 1.45, CW, 1.55, TINT, "Background panel");
  await iconDisc(s, MX + 0.25, 1.77, 0.9, "FaLeaf", HEX.dk2, HEX.accent2, "Background");
  s.addText("Sawdust and coconut shell powder (CSP) are natural waste materials that can be used as fillers in epoxy composites. However, their mechanical performance and surface quality during CNC milling depend on material composition and machining conditions.",
    { x: MX + 1.4, y: 1.52, w: CW - 1.7, h: 1.41, fontSize: 17, color: INK, margin: 0, valign: "middle", isTextBox: true });
  s.addText("PROBLEM STATEMENT", { x: MX, y: 3.2, w: 6, h: 0.45, fontSize: 22, bold: true, color: NAVY, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true });
  const probs = [
    ["01. Mechanical Properties", "Different sawdust and CSP filler compositions may affect the mechanical properties of epoxy composites.", "FaFlask"],
    ["02. Surface Quality and Machining Damage", "CNC milling may produce rough surfaces and machining-induced damage, such as particle pull-out and edge chipping.", "FaExclamationTriangle"],
    ["03. Selection of Milling Parameters", "Suitable spindle speed, feed rate and depth of cut for minimising surface roughness and machining-induced damage in this hybrid composite are not yet clearly established.", "FaSlidersH"],
  ];
  const pw = (CW - 0.6) / 3;
  for (let i = 0; i < probs.length; i++) {
    const [t, d, ic] = probs[i], x = MX + i * (pw + 0.3), y = 3.8;
    card(s, x, y, pw, 3.0, WHITE, "Problem " + (i + 1), outlined());
    await iconDisc(s, x + 0.25, y + 0.25, 0.65, ic, HEX.accent2, HEX.dk2, "Problem " + (i + 1));
    s.addText(t, { x: x + 1.05, y: y + 0.18, w: pw - 1.25, h: 0.8, fontSize: 16, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(d, { x: x + 0.25, y: y + 1.1, w: pw - 0.5, h: 1.8, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // ======================= 4. OBJECTIVE =======================
  s = content("OBJECTIVE", "Background & objective");
  const objs = [
    ["01. Mechanical Properties", "To evaluate the mechanical properties of sawdust–CSP/epoxy hybrid composites with different filler compositions.", "FaFlask"],
    ["02. Machining Performance", "To investigate the effects of spindle speed, feed rate and depth of cut on surface roughness and machining-induced damage during CNC milling.", "FaCogs"],
    ["03. Optimisation", "To determine suitable milling parameters for minimising surface roughness and machining-induced damage using the Taguchi method.", "FaSlidersH"],
  ];
  const ow = CW;
  for (let i = 0; i < objs.length; i++) {
    const [t, d, ic] = objs[i], y = 1.5 + i * 1.8;
    card(s, MX, y, ow, 1.6, i % 2 ? WHITE : TINT, "Objective " + (i + 1), i % 2 ? outlined() : {});
    await iconDisc(s, MX + 0.3, y + 0.33, 0.95, ic, HEX.dk2, HEX.accent2, "Objective " + (i + 1));
    s.addText(t, { x: MX + 1.55, y: y + 0.15, w: ow - 1.8, h: 0.45, fontSize: 19, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(bullets([d]), { x: MX + 1.55, y: y + 0.62, w: ow - 1.8, h: 0.85, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // ======================= 5. LITERATURE REVIEW =======================
  pres.addSection({ title: "Literature review" });
  s = content("LITERATURE REVIEW", "Literature review");
  const lit = [
    ["Koyuncu (2022)", "Experimental Investigation of Epoxy Matrix and Pine Wood Sawdust Reinforced Composite Materials", "Prepared sawdust–epoxy composites with different filler contents and conducted mechanical testing.", "Sawdust content influenced tensile and flexural properties.", "Focused on mechanical properties rather than CNC milling parameters."],
    ["Muhmmed et al. (2026)", "Effect of Ultrafine Coconut Shell Bio-Filler on the Mechanical Performance and Failure Mechanisms of Epoxy Composites", "Used CSP particles below 45 µm at different filler contents (2.5–10 wt.%).", "Mechanical performance improved, with 10 wt.% CSP providing the best overall results among tested compositions.", "Investigated CSP–epoxy without sawdust and did not focus on CNC milling."],
    ["Zhu et al. (2022)", "Machinability of Different Wood-Plastic Composites during Peripheral Milling", "Conducted peripheral milling and evaluated cutting force, temperature and surface quality.", "Polymer matrix type influenced machining performance.", "Used wood–plastic composites rather than sawdust–CSP/epoxy."],
    ["Zhu et al. (2024)", "Effects of Milling Methods on Cutting Performance of Wood–Plastic Composites Based on Principal Component Analysis", "Compared straight-tooth, helical and tapered milling methods.", "Milling method and cutting conditions affected machining performance.", "Did not investigate the proposed hybrid epoxy composite."],
    ["Murthy et al. (2024)", "CNC Milling of Jute–Epoxy and Carbon–Epoxy Composites", "Investigated machining parameters using experimental design and optimisation.", "Material type and cutting conditions affected cutting force and surface roughness.", "Focused on fibre-reinforced composites rather than natural particulate hybrid composites."],
  ];
  s.addTable([
    ["Author", "Paper Title", "Methodology", "Key Findings", "Limitations / Research Gap"].map(th),
    ...lit.map((r, ri) => r.map((t, ci) => ({
      text: t, options: { bold: ci === 0, color: ci === 0 ? NAVY : INK, valign: "middle", align: "center",
        fill: { color: ci === 4 ? "FFF6D1" : (ri % 2 ? WHITE : TINT) } },
    }))),
  ], { x: MX, y: 1.45, w: CW, colW: [1.7, 2.75, 2.6, 2.55, 2.533], rowH: [0.45, 1.0, 1.0, 0.95, 1.0, 0.95], h: 5.35,
    fontSize: 12, margin: [3, 6, 3, 6], border: { type: "solid", pt: 0.75, color: LINE }, objectName: "Literature table" });

  // ======================= 6. METHODOLOGY =======================
  pres.addSection({ title: "Methodology" });
  s = content("METHODOLOGY", "Methodology");
  const steps = [
    ["01 Literature Review", "Review previous studies on hybrid composites and CNC milling", "FaBook"],
    ["02 Material Preparation", "Prepare sawdust, CSP, epoxy resin and hardener", "FaBlender"],
    ["03 Composite Fabrication", "Mixing, moulding and room-temperature curing", "FaLayerGroup"],
    ["04 Mechanical Testing", "Tensile, flexural and impact tests", "FaWeightHanging"],
    ["05 Selection of Best Hybrid Ratio", "Select suitable composition based on mechanical results", "FaCheckCircle"],
    ["06 CNC Milling & Surface Measurement", "Taguchi L9; measure Ra and machining-induced damage", "FaIndustry"],
    ["07 Data Analysis & Optimisation", "Compare results and determine suitable milling parameters", "FaChartLine"],
  ];
  const fw = 3.6, fh = 1.1, fgap = 0.3, colX = [MX, MX + fw + 0.55], fy0 = 1.5;
  for (let i = 0; i < steps.length; i++) {
    const [t, d, ic] = steps[i], col = i < 4 ? 0 : 1, row = i < 4 ? i : i - 4;
    const x = colX[col], y = fy0 + row * (fh + fgap);
    card(s, x, y, fw, fh, col ? WHITE : TINT, "Step " + (i + 1), col ? outlined() : {});
    await iconDisc(s, x + 0.15, y + 0.2, 0.7, ic, HEX.dk2, HEX.accent2, "Step " + (i + 1));
    s.addText([
      { text: t, options: { bold: true, color: NAVY, fontSize: 14, breakLine: true } },
      { text: d, options: { color: INK, fontSize: 13 } },
    ], { x: x + 1.0, y: y + 0.06, w: fw - 1.1, h: fh - 0.12, margin: 0, valign: "middle", isTextBox: true });
    if (row < (col ? 2 : 3)) {
      s.addShape(pres.shapes.DOWN_ARROW, { x: x + fw / 2 - 0.13, y: y + fh + 0.04, w: 0.26, h: 0.22, fill: { color: BLUE }, line: { color: BLUE, width: 0 }, objectName: "Arrow " + (i + 1) });
    }
  }
  // connector: step 04 (bottom of column 1) -> step 05 (top of column 2)
  const y04 = fy0 + 3 * (fh + fgap) + fh / 2, y05 = fy0 + fh / 2, mid = MX + fw + 0.275;
  s.addShape(pres.shapes.LINE, { x: MX + fw, y: y04, w: 0.275, h: 0, line: { color: BLUE, width: 2 }, objectName: "Link 1" });
  s.addShape(pres.shapes.LINE, { x: mid, y: y05, w: 0, h: y04 - y05, line: { color: BLUE, width: 2 }, objectName: "Link 2" });
  s.addShape(pres.shapes.LINE, { x: mid, y: y05, w: 0.275, h: 0, line: { color: BLUE, width: 2, endArrowType: "triangle" }, objectName: "Link 3" });
  // numbered list
  const lx = colX[1] + fw + 0.4, lw = W - MX - lx;
  card(s, lx, 1.5, lw, 5.3, TINT, "Method steps panel");
  s.addText([
    "Prepare sawdust, coconut shell powder, epoxy resin and hardener.",
    "Fabricate hybrid composites using different filler ratios.",
    "Conduct tensile, flexural and impact testing.",
    "Select a suitable hybrid composition based on mechanical test results.",
    "Perform nine CNC milling runs using the Taguchi L9 design.",
    "Measure surface roughness (Ra) and machining-induced damage.",
    "Analyse the results to identify suitable milling parameters.",
  ].map((t, i, a) => ({ text: t, options: { bullet: { type: "number", indent: 20 }, breakLine: i < a.length - 1 } })),
  { x: lx + 0.25, y: 1.65, w: lw - 0.45, h: 5.0, fontSize: 14, color: INK, margin: 0, valign: "middle", paraSpaceAfter: 8, isTextBox: true, objectName: "Method steps list" });

  // ======================= 7. FILLER COMPOSITION (1) =======================
  s = content("FILLER COMPOSITION", "Methodology");
  badge(s, MX, 1.5, 0.5, "1", YEL, NAVY, "Block 1 number", 16);
  label(s, "FABRICATION PROCESS", MX + 0.65, 1.57, 4.5);
  const fab = ["1. Weigh Sawdust and CSP", "2. Mix Fillers with Epoxy Resin", "3. Add Hardener and Mix", "4. Pour Mixture into Mould", "5. Allow to Cure at Room Temperature", "6. Remove Specimen from Mould"];
  fab.forEach((t, i) => {
    const y = 2.15 + i * 0.6;
    card(s, MX, y, 5.3, 0.5, i % 2 ? WHITE : TINT, "Fabrication step " + (i + 1), { line: { color: LINE, width: 1 } });
    s.addText(t, { x: MX + 0.25, y, w: 4.9, h: 0.5, fontSize: 16, color: INK, margin: 0, valign: "middle", isTextBox: true });
  });
  card(s, MX, 5.85, 5.3, 1.1, NAVY, "Fixed values panel");
  s.addText(bullets(["Fixed total filler: 20 wt.%", "Fixed epoxy system: 80 wt.%", "Selected hybrid used for CNC milling"], { indent: 14 }),
    { x: MX + 0.25, y: 5.9, w: 4.9, h: 1.0, fontSize: 15, color: WHITE, margin: 0, valign: "middle", isTextBox: true, objectName: "Fixed values" });
  const tx = 6.55, tw = W - MX - tx;
  badge(s, tx, 1.5, 0.5, "2", YEL, NAVY, "Block 2 number", 16);
  label(s, "MIXING RATIO", tx + 0.65, 1.57, 4.5);
  const mix = [[1, 20, 0, 80], [2, 15, 5, 80], [3, 10, 10, 80], [4, 5, 15, 80], [5, 0, 20, 80]];
  s.addTable([
    ["sample", "Sawdust (wt.%)", "CSP (wt.%)", "Epoxy + Hardener (wt.%)"].map(th),
    ...mix.map((r, ri) => r.map((v, ci) => ({ text: String(v), options: { align: "center", valign: "middle", bold: ci === 0, color: ci === 0 ? NAVY : INK, fill: { color: ri % 2 ? WHITE : TINT } } }))),
  ], { x: tx, y: 2.2, w: tw, colW: [1.2, 1.6, 1.4, tw - 4.2], rowH: [0.75, 0.62, 0.62, 0.62, 0.62, 0.62], h: 3.85, fontSize: 16,
    margin: [3, 6, 3, 6], border: { type: "solid", pt: 0.75, color: LINE }, objectName: "Mixing ratio table" });

  // ======================= 8. FILLER COMPOSITION (2) =======================
  s = content("FILLER COMPOSITION", "Methodology");
  badge(s, MX, 1.5, 0.5, "3", YEL, NAVY, "Block 3 number", 16);
  const jw = 8.4;
  s.addTable([
    ["Author / Justification", "Evidence / Explanation"].map(th),
    ...[
      ["Koyuncu (2022)", "15 wt.% sawdust achieved the highest tensile and flexural strengths among the tested compositions."],
      ["Muhmmed et al. (2026)", "10 wt.% CSP showed the best mechanical performance within the tested range of 2.5–10 wt.%."],
      ["Siregar et al. (2023)", "20 wt.% sawdust showed approximately 30% higher tensile performance than 10 wt.%."],
    ].map((r, ri) => [
      { text: r[0], options: { bold: true, color: NAVY, valign: "middle", fill: { color: ri % 2 ? WHITE : TINT } } },
      { text: r[1], options: { color: INK, valign: "middle", align: "center", fill: { color: ri % 2 ? WHITE : TINT } } },
    ]),
  ], { x: MX, y: 2.2, w: jw, colW: [2.5, jw - 2.5], rowH: [0.7, 1.25, 1.25, 1.25], h: 4.45, fontSize: 17,
    margin: [4, 10, 4, 10], border: { type: "solid", pt: 0.75, color: LINE }, objectName: "Justification table" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.65, y: 1.7, w: 3.08, h: 5.1, rectRadius: 0.15, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Photo backing" });
  s.addImage({ path: A("resin.jpg"), x: 9.45, y: 1.5, w: 3.08, h: 4.95, objectName: "Epoxy resin photo", altText: "Mixing epoxy resin and hardener" });

  // ======================= 9. EXPERIMENTAL DESIGN =======================
  s = content("EXPERIMENTAL DESIGN", "Methodology");
  const stages = [
    ["01. Mechanical Testing", ["Prepare different sawdust–CSP/epoxy filler ratios.", "Conduct tensile, flexural and impact tests.", "Select a suitable hybrid composition."], "FaFlask"],
    ["02. CNC Milling Experiment", ["Method: Taguchi L9 Orthogonal Array.", "Input Parameters: Spindle speed, feed rate and depth of cut.", "Design: 3 factors × 3 levels = 9 runs."], "FaIndustry"],
  ];
  for (let i = 0; i < stages.length; i++) {
    const [t, pts, ic] = stages[i], y = 1.5 + i * 2.7;
    card(s, MX, y, 5.9, 2.5, i ? WHITE : TINT, t, i ? outlined() : {});
    await iconDisc(s, MX + 0.25, y + 0.25, 0.75, ic, HEX.dk2, HEX.accent2, t);
    s.addText(t, { x: MX + 1.2, y: y + 0.25, w: 4.5, h: 0.75, fontSize: 19, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(bullets(pts, { indent: 16 }), { x: MX + 1.2, y: y + 1.1, w: 4.55, h: 1.3, fontSize: 15, color: INK, margin: 0, valign: "top", paraSpaceAfter: 3, isTextBox: true });
  }
  const tr = (p, a, b, c, odd) => [
    { text: p, options: { bold: true, color: NAVY, fill: { color: odd ? TINT : WHITE } } },
    ...[a, b, c].map((v) => ({ text: v, options: { align: "center", fill: { color: odd ? TINT : WHITE }, fontSize: 18, bold: true, color: INK } })),
  ];
  const px = 6.95, pwid = W - MX - px, lv = (pwid - 2.28) / 3;
  s.addTable([
    ["Parameter", "Level 1", "Level 2", "Level 3"].map(th),
    tr("Spindle Speed (rpm)", "1000", "2000", "3000", true),
    tr("Feed Rate (mm/min)", "100", "300", "500", false),
    tr("Depth of Cut (mm)", "0.25", "0.5", "1", true),
  ], { x: px, y: 1.5, w: pwid, colW: [2.28, lv, lv, lv], rowH: [0.5, 0.75, 0.75, 0.75], h: 2.75, fontSize: 16, valign: "middle",
    margin: [3, 8, 3, 8], border: { type: "solid", pt: 0.75, color: LINE }, objectName: "Parameter table" });
  s.addText("OUTPUT RESPONSES", { x: px, y: 4.55, w: pwid, h: 0.45, fontSize: 20, bold: true, color: NAVY, fontFace: THEME.headFontFace, margin: 0, valign: "middle", isTextBox: true });
  const resp = [["Surface Roughness (Ra)", "FaRuler"], ["Machining-Induced Damage", "FaSearch"]];
  const rw = (pwid - 0.25) / 2;
  for (let i = 0; i < resp.length; i++) {
    const x = px + i * (rw + 0.25);
    card(s, x, 5.2, rw, 1.5, YEL, "Response " + (i + 1));
    await iconDisc(s, x + 0.2, 5.5, 0.85, resp[i][1], HEX.dk2, HEX.accent2, "Response " + (i + 1));
    s.addText(bullets([resp[i][0]], { indent: 14 }), { x: x + 1.2, y: 5.25, w: rw - 1.3, h: 1.4, fontSize: 16, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  }

  // ======================= 10. EXPECTED OUTCOME =======================
  pres.addSection({ title: "Outcome & summary" });
  s = content("EXPECTED OUTCOME", "Outcome & summary");
  const outs = [
    ["01 Mechanical Properties", "Identify a suitable sawdust–CSP/epoxy hybrid composition based on mechanical test results.", "FaFlask"],
    ["02 Machining Performance", "Determine the effects of spindle speed, feed rate and depth of cut on surface roughness and machining-induced damage.", "FaCogs"],
    ["03 Influential Milling Parameters", "Identify the milling parameters that have the greatest influence on surface quality.", "FaChartLine"],
    ["04 Suitable Milling Conditions", "Recommend suitable CNC milling parameters to minimise surface roughness and machining-induced damage.", "FaCheckCircle"],
  ];
  const gw = (CW - 0.3) / 2, gh = 2.45;
  for (let i = 0; i < outs.length; i++) {
    const [t, d, ic] = outs[i], x = MX + (i % 2) * (gw + 0.3), y = 1.5 + Math.floor(i / 2) * (gh + 0.3);
    const tinted = i === 0 || i === 3;
    card(s, x, y, gw, gh, tinted ? TINT : WHITE, "Outcome " + (i + 1), tinted ? {} : outlined());
    await iconDisc(s, x + 0.3, y + 0.35, 1.0, ic, HEX.dk2, HEX.accent2, "Outcome " + (i + 1));
    s.addText(t, { x: x + 1.6, y: y + 0.3, w: gw - 1.9, h: 0.6, fontSize: 19, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(bullets([d], { indent: 16 }), { x: x + 1.6, y: y + 1.0, w: gw - 1.9, h: 1.3, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
  }

  // ======================= 11. SUMMARY =======================
  s = content("SUMMARY", "Outcome & summary");
  const sum = [
    ["This study focuses on sawdust–CSP epoxy hybrid composites using different filler compositions.", "FaLayerGroup"],
    ["Mechanical testing will be conducted to select a suitable hybrid composition.", "FaWeightHanging"],
    ["CNC milling will be carried out using the Taguchi (9 runs) experimental design.", "FaIndustry"],
    ["The effects of spindle speed, feed rate and depth of cut on surface roughness and machining-induced damage will be evaluated.", "FaSearch"],
    ["The study aims to recommend suitable milling parameters for improved surface quality and reduce damage on composite", "FaBullseye"],
  ];
  const cw5 = (CW - 4 * 0.25) / 5;
  s.addShape(pres.shapes.LINE, { x: MX + cw5 / 2, y: 2.15, w: CW - cw5, h: 0, line: { color: "AFC2E6", width: 3 }, objectName: "Journey line" });
  for (let i = 0; i < sum.length; i++) {
    const [d, ic] = sum[i], x = MX + i * (cw5 + 0.25), last = i === sum.length - 1;
    await iconDisc(s, x + cw5 / 2 - 0.6, 1.55, 1.2, ic, last ? HEX.accent2 : HEX.dk2, last ? HEX.dk2 : HEX.accent2, "Summary " + (i + 1));
    card(s, x, 3.0, cw5, 3.7, last ? NAVY : TINT, "Summary card " + (i + 1));
    s.addText(bullets([d], { indent: 14 }), { x: x + 0.2, y: 3.2, w: cw5 - 0.4, h: 3.3, fontSize: 17, color: last ? WHITE : INK, margin: 0, valign: "top", isTextBox: true });
  }

  // ======================= 12. REFERENCES =======================
  pres.addSection({ title: "References" });
  s = content("REFERENCES", "References");
  const refs = [
    "T. S. Sikhosana et al., “Sawdust as a byproduct of wood processing: Properties, applications and a reinforcing filler in hybrid polymer composites,” Polymers, 2025.",
    "M. Koyuncu, “Experimental investigation of epoxy matrix and pine sawdust reinforced wood-polymer composite materials,” BioResources, 2022.",
    "A. A. Muhmmed et al., “Effect of ultrafine coconut shell bio-filler on the mechanical performance and failure mechanisms of epoxy composites,” International Journal on Advanced Science, Engineering and Information Technology, 2026.",
    "Zhu et al., “Machinability of different wood-plastic composites during peripheral milling,” Materials, 2022.",
    "Zhu et al., “Effects of milling methods on cutting performance of wood-plastic composites based on principal component analysis,” Forests, 2024.",
    "B. Rama Murthy et al., “A comparative study on milling-induced surface roughness during milling of jute–epoxy and carbon–epoxy composites and optimization for better surface finish through Taguchi and RSM techniques,” AIP Advances, 2024.",
    "M. Slamani et al., “Effect of milling parameters on the surface quality of a flax fiber-reinforced polymer composite,” Proceedings of the Institution of Mechanical Engineers, Part E: Journal of Process Mechanical Engineering, 2022.",
    "M. J. Suriani et al., “Delamination and manufacturing defects in natural fiber-reinforced hybrid composite: A review,” Polymers, 2021.",
    "Siregar et al., 2023. Full article title and journal details pending verification.",
    "Phetsuwan et al., 2025. Full article title and journal details pending verification.",
  ];
  const refRuns = (list, start) => list.flatMap((r, k) => [
    { text: `[${start + k}] `, options: { bold: true, color: NAVY } },
    { text: r, options: { breakLine: k < list.length - 1 } },
  ]);
  s.addText(refRuns(refs.slice(0, 5), 1), { x: MX, y: 1.45, w: 5.85, h: 5.4, fontSize: 14, color: INK, margin: 0, valign: "top", paraSpaceAfter: 12, isTextBox: true, objectName: "References 1-5" });
  s.addText(refRuns(refs.slice(5), 6), { x: MX + 6.28, y: 1.45, w: 5.85, h: 5.4, fontSize: 14, color: INK, margin: 0, valign: "top", paraSpaceAfter: 12, isTextBox: true, objectName: "References 6-10" });

  // ======================= 13. THANK YOU =======================
  pres.addSection({ title: "Closing" });
  s = pres.addSlide({ masterName: "UNIMAP_TITLE", sectionTitle: "Closing" });
  s.addImage({ path: A("logo-unimap.png"), x: (W - 3.0) / 2, y: 1.3, w: 3.0, h: 1.4, objectName: "UniMAP logo" });
  s.addText("THANK YOU", { x: 1.5, y: 3.1, w: W - 3, h: 1.5, fontSize: 72, bold: true, color: NAVY, align: "center", valign: "middle", fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: (W - 1.6) / 2, y: 4.85, w: 1.6, h: 0.16, rectRadius: 0.08, fill: { color: YEL }, line: { color: YEL, width: 0 }, objectName: "Yellow pill" });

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
