# Build "W6 Energy Efficiency, lecture deck matched to the 6 video sets" from the original W6 Part 2 deck.
# Keeps every original slide, layout, colour and font; adds philosophy, divider (YouTube + QR), think/answer
# and content slides in the same style; reorders everything into sections.
#   python3 build_deck.py <original.pptx> <img_dir> <out.pptx>
import sys, io, uuid, copy
import qrcode
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn

SRC, IMG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
prs = Presentation(SRC)
ORIG = list(prs.slides)                     # original slides 1..31 (index 0..30)
LAY = {l.name: l for l in prs.slide_layouts}

NAVY, INK, GREEN, DKGREEN, YELLOW, RED, BLUE = '14213D', '1F2937', '1E9E6A', '0F6B45', 'F2B705', 'E4572E', '2E4A7D'
GREY, BORDER, GT, BT, LT, YT, RT, TT = '6B7280', 'E5E7EB', 'E6F5EE', 'E8EEF7', 'F3F6FA', 'FFF6D6', 'FDECE7', 'E0F5F6'
GOLD, TEAL, DIMTXT, PILL, WHITE = 'B8860B', '0E7C86', 'CFD8E6', '22325A', 'FFFFFF'
SHADOW = ('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:outerShdw blurRad="101600" dist="25400" '
          'dir="5400000" algn="bl" rotWithShape="0"><a:srgbClr val="000000"><a:alpha val="12000"/></a:srgbClr></a:outerShdw></a:effectLst>')
rgb = lambda h: RGBColor.from_string(h)

# ---------------------------------------------------------------- helpers
def new(layout, kicker, title):
    s = prs.slides.add_slide(LAY[layout])
    k_idx, t_idx = (101, 102) if layout == 'CONTENT' else (102, 103)
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx in (k_idx, t_idx):
            ph.text_frame.text = kicker if idx == k_idx else title
            for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(ph.text_frame, side, 0)
    # slide-number field: python-pptx does not clone it from the layout, so copy it from an original slide of the same layout
    src = ORIG[2] if layout == 'CONTENT' else ORIG[4]
    for sh in src.shapes:
        if sh.is_placeholder and sh.placeholder_format.type == 13:
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    return s

def card(s, x, y, w, h, fill, line=BORDER, shadow=True, shape='round', name=None):
    kind = {'round': MSO_SHAPE.ROUNDED_RECTANGLE, 'rect': MSO_SHAPE.RECTANGLE, 'oval': MSO_SHAPE.OVAL,
            'chev': MSO_SHAPE.CHEVRON, 'arrow': MSO_SHAPE.RIGHT_ARROW}[shape]
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == 'round': sh.adjustments[0] = 0.05217
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    sp = sh._element.spPr
    for e in sp.findall(qn('a:effectLst')): sp.remove(e)
    if shadow: sp.append(etree.fromstring(SHADOW))
    else: sp.append(etree.fromstring('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    st = sh._element.find(qn('p:style'))
    if st is not None: sh._element.remove(st)
    if name: sh.name = name
    return sh

def tb(s, x, y, w, h, paras, size=16, color=INK, bold=False, align='l', anchor='t', name=None, spacing=4):
    """paras: list of paragraphs; a paragraph is a str or a list of runs; a run is a str or (text, dict(b,c,s,i,link))."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, side, 0)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str): paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(spacing)
        runs = [para] if isinstance(para, (str, tuple)) else para
        for r in runs:
            text, o = (r, {}) if isinstance(r, str) else r
            run = p.add_run(); run.text = text; f = run.font
            f.name = 'Arial'; f.size = Pt(o.get('s', size)); f.bold = o.get('b', bold); f.italic = o.get('i', False)
            f.color.rgb = rgb(o.get('c', color))
            if o.get('link'): run.hyperlink.address = o['link']
    if name: box.name = name
    return box

def num(s, x, y, d, label, fill=GREEN, color=WHITE, size=16):
    card(s, x, y, d, d, fill, line=None, shadow=False, shape='oval')
    tb(s, x, y, d, d, [[(str(label), {'b': True})]], size=size, color=color, align='c', anchor='m')

def pic(s, name, x, y, w, h, frame=None, pad=0.08):
    if frame: card(s, x, y, w, h, frame)
    path = name if name.startswith('/') else f'{IMG}/{name}'
    iw, ih = Image.open(path).size
    bw, bh = w - 2 * pad if frame else w, h - 2 * pad if frame else h
    r = min(bw / iw, bh / ih); pw, ph = iw * r, ih * r
    s.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))

def notes(s, text):
    ns = s.notes_slide
    if ns.notes_text_frame is None:            # template notes master has no placeholders: borrow them from slide 2's notes
        tree = ns.shapes._spTree
        for sp in ORIG[1].notes_slide.shapes._spTree.iterchildren(qn('p:sp')):
            tree.append(copy.deepcopy(sp))
    tf = ns.notes_text_frame
    lines = text.split('\n')
    tf.text = lines[0]
    for ln in lines[1:]: tf.add_paragraph().text = ln


def qr_png(url):
    q = qrcode.QRCode(border=1, box_size=12); q.add_data(url); q.make(fit=True)
    b = io.BytesIO(); q.make_image(fill_color='#14213D', back_color='white').save(b, format='PNG'); b.seek(0)
    path = f'/tmp/claude-0/qr_{url[-11:]}.png'
    import os; os.makedirs('/tmp/claude-0', exist_ok=True); open(path, 'wb').write(b.read()); return path

def rows(s, x, y, w, items, gap=0.72, d=0.52, size=16, fill=GREEN):
    """numbered steps: items = list of paragraphs (runs); returns the y after the last row"""
    for i, it in enumerate(items):
        yy = y + i * gap
        num(s, x, yy, d, i + 1, fill=fill)
        tb(s, x + d + 0.2, yy - 0.02, w - d - 0.2, gap - 0.04, [it], size=size, anchor='m')
    return y + len(items) * gap

def think(set_no, title, question_paras, minutes, image=None, kicker=None):
    s = new('DARK', kicker or f'THINK  ·  SET {set_no}', title)
    card(s, 0.6, 1.75, 1.1, 1.1, YELLOW, line=None, shadow=False, shape='oval')
    tb(s, 0.6, 1.75, 1.1, 1.1, [[('?', {'b': True})]], size=54, color=NAVY, align='c', anchor='m')
    pill = card(s, 1.95, 2.05, 2.3, 0.5, PILL, line=YELLOW, shadow=False); pill.adjustments[0] = 0.5; pill.line.width = Pt(1.5)
    tb(s, 1.95, 2.05, 2.3, 0.5, [[(f'⏱  {minutes}', {'b': True})]], size=15, color=YELLOW, align='c', anchor='m')
    tb(s, 0.6, 3.15, 6.9 if image else 12.0, 3.6, question_paras, size=17, color=DIMTXT, spacing=10)
    if image: pic(s, image, 7.9, 2.0, 4.8, 4.3, frame=WHITE)
    return s

def divider(n, title, vid, dur, lens, items):
    url = f'https://youtu.be/{vid}'
    s = new('DARK', f'VIDEO LECTURE  ·  SET {n} OF 6', f'Set {n} · {title}')
    tb(s, 0.6, 1.75, 6.9, 0.4, [[('In this set', {'b': True})]], size=16, color=YELLOW)
    tb(s, 0.6, 2.2, 6.9, 2.4, [[('•  ' + t, {})] for t in items], size=17, color=DIMTXT, spacing=8)
    card(s, 0.6, 4.75, 6.9, 1.55, PILL, line=None, shadow=False)
    tb(s, 0.85, 4.88, 6.4, 1.35, [[('PHILOSOPHY LENS', {'b': True, 'c': YELLOW, 's': 13})], [(lens, {'b': True, 'c': WHITE, 's': 17})]], spacing=6)
    card(s, 8.3, 1.7, 4.4, 4.6, WHITE, line=None)
    pic(s, qr_png(url), 9.25, 1.95, 2.5, 2.5)
    tb(s, 8.45, 4.55, 4.1, 1.7, [[('Watch the video', {'b': True, 'c': NAVY, 's': 17})],
                                 [(url, {'c': BLUE, 's': 14, 'link': url})],
                                 [(f'{dur} min  ·  unlisted on YouTube', {'c': GREY, 's': 13})]], align='c', spacing=5)
    notes(s, f'[Set {n} divider, 1 min] Scan the QR code or open {url} to watch Set {n} ({dur} min) before or after class.\n'
             f'Philosophy lens: {lens}')
    return s

# ---------------------------------------------------------------- new slides
NEW = {}
S = {}  # named new slides

# Lecture map
s = new('CONTENT', 'CH 4  ›  Lecture map', 'One philosophy, six sets, then practice')
sets = [('Why Energy Efficiency Matters', 'Idle machines, definitions, five energy words', '4:12', GT),
        ('Energy, Power & Efficiency', 'kW vs kWh, η, losses, the energy audit', '4:02', BT),
        ('Think Life Cycle, Not Just Use', 'Life-cycle energy, functional unit, carbon', '3:54', YT),
        ('Design Strategies that Save Energy', 'Lightweight, operation, manufacturing, circular', '3:35', GT),
        ('Energy in the Workshop', 'CNC power, SEC, air leaks, heat recovery', '4:13', BT),
        ('Case Challenge: EV Component', 'Lighter, recycled, near-net-shape: prove it', '4:02', RT)]
card(s, 0.6, 1.65, 12.1, 0.75, NAVY, line=None)
tb(s, 0.85, 1.65, 11.6, 0.75, [[('Start here:  ', {'b': True, 'c': YELLOW}), ('the philosophy of energy efficiency', {'b': True, 'c': WHITE}),
                                ('   →   Sets 1–6 with videos   →   practice and Case Study 1', {'c': DIMTXT})]], size=16, anchor='m')
for i, (t, d, dur, f) in enumerate(sets):
    x, y = 0.6 + (i % 3) * 4.1, 2.65 + (i // 3) * 2.05
    card(s, x, y, 3.9, 1.85, f)
    num(s, x + 0.2, y + 0.2, 0.55, i + 1, fill=NAVY, size=17)
    tb(s, x + 0.9, y + 0.18, 2.85, 0.65, [[(t, {'b': True, 'c': NAVY})]], size=16, anchor='m')
    tb(s, x + 0.2, y + 0.95, 3.5, 0.5, d, size=14, color=INK)
    tb(s, x + 0.2, y + 1.42, 3.5, 0.3, [[(f'▶  Video {dur} min', {'b': True, 'c': DKGREEN})]], size=13)
notes(s, '[Overview, 2 min] Show the journey: we start with the philosophy of energy efficiency, then six short sets. '
         'Each set has a video (QR code on its divider slide), one worked example and one Pause & Try. We finish with practice '
         'questions and the Case Study 1 briefing.')
S['map'] = s

# P1 philosophy: definition
s = new('CONTENT', 'CH 4  ›  4.1.1 The philosophy of energy efficiency', 'Energy efficiency is not just “using less”')
card(s, 0.6, 1.65, 6.6, 3.45, NAVY, line=None)
tb(s, 0.9, 1.85, 6.0, 3.1, [[('DEFINITION', {'b': True, 'c': YELLOW, 's': 14})],
    [('Deliver the required engineering ', {}), ('function', {'b': True, 'c': YELLOW}), (' with the ', {}), ('minimum energy input', {'b': True, 'c': YELLOW}),
     (', while keeping ', {}), ('performance, reliability, safety', {'b': True, 'c': YELLOW}), (' and acceptable ', {}), ('environmental impact', {'b': True, 'c': YELLOW}), ('.', {})]],
   size=22, color=WHITE, spacing=14, anchor='m')
tb(s, 7.6, 1.65, 5.1, 0.4, [[('A design is energy-efficient only if it…', {'b': True, 'c': NAVY})]], size=16)
checks = [('still does the same job', 'function first'), ('uses less energy per useful output', 'not just less energy'),
          ('keeps its performance', 'quality, output rate'), ('stays reliable and safe', 'no hidden failures'),
          ('lowers the overall impact', 'over its whole life')]
for i, (a, b) in enumerate(checks):
    y = 2.15 + i * 0.6
    card(s, 7.6, y, 0.45, 0.45, GT, line=None, shadow=False, shape='oval')
    tb(s, 7.6, y, 0.45, 0.45, [[('✓', {'b': True, 'c': GREEN})]], size=15, align='c', anchor='m')
    tb(s, 8.25, y - 0.03, 4.45, 0.52, [[(a, {'b': True}), (f'  ·  {b}', {'c': GREY, 's': 13})]], size=15, anchor='m')
card(s, 0.6, 5.35, 12.1, 1.35, GT)
tb(s, 0.9, 5.45, 11.5, 1.15, [[('Link to Week 1:  ', {'b': True, 'c': DKGREEN}), ('sustainability is engineering judgement, not a label. ', {'b': True}),
    ('Energy efficiency works the same way: a product that uses less electricity is not automatically more sustainable. '
     'We judge it with evidence, against the function it must deliver.', {})]], size=16, anchor='m')
notes(s, '[Bloom: C2, 4 min] This is the philosophy for the whole week. Read the definition slowly and underline the four key ideas: '
         'function, minimum energy, performance/reliability/safety, environmental impact.\n'
         'Ask: "If a machine uses less energy but makes more rejects, is it more efficient?" (No: energy per GOOD part went up.)\n'
         'Link back to Week 1: sustainability is engineering judgement. CO1 asks you to EVALUATE (C5), so you must justify, not assume.')
S['p1'] = s

# P2 trade-offs
s = new('CONTENT', 'CH 4  ›  4.1.1 The philosophy of energy efficiency', 'Less energy is not always more sustainable')
tri = [('topo_bracket.jpg', 'Lighter product', 'Less energy to transport and move…', '…but it may need a material that takes MORE energy to make.', GT, DKGREEN),
       ('motor.png', 'High-efficiency motor', 'More energy and cost to manufacture…', '…but it can save a lot of electricity over about 15 years of use.', BT, BLUE),
       ('al_ingots.jpg', 'Recycled material', 'Lower embodied energy…', '…but the product may have a shorter service life.', YT, GOLD)]
for i, (img, h, a, b, f, c) in enumerate(tri):
    x = 0.6 + i * 4.1
    card(s, x, 1.65, 3.9, 3.85, f)
    pic(s, img, x + 0.25, 1.85, 3.4, 1.6, frame=WHITE)
    tb(s, x + 0.25, 3.6, 3.4, 0.4, [[(h, {'b': True, 'c': c})]], size=17)
    tb(s, x + 0.25, 4.05, 3.4, 1.35, [[(a, {'b': True})], [(b, {})]], size=15, spacing=6)
card(s, 0.6, 5.75, 12.1, 0.95, NAVY, line=None)
tb(s, 0.9, 5.75, 11.5, 0.95, [[('These are engineering trade-offs. ', {'b': True, 'c': YELLOW}),
                               ('Our job is to evaluate them with numbers, across the whole life cycle, not to assume the answer.', {'c': WHITE})]], size=17, anchor='m')
notes(s, '[Bloom: C4, 4 min] Three examples from the course note. For each one ask: which life-cycle stage gets better, and which gets worse?\n'
         'Lighter product: transport/use better, material production may be worse.\nHigh-efficiency motor: manufacturing worse, use much better.\n'
         'Recycled material: material stage better, service life may be worse.\nMessage: we cannot judge by one number. This prepares Set 3 (life cycle) and Set 6 (EV case).')
S['p2'] = s

# P3 five dimensions
s = new('CONTENT', 'CH 4  ›  4.1.1 The philosophy of energy efficiency', 'Five connected dimensions of efficient design')
dims = [('1', 'Energy efficiency', 'Minimum energy input for the required function', GT, DKGREEN),
        ('2', 'Material efficiency', 'Right material, right quantity, high utilisation', BT, BLUE),
        ('3', 'Manufacturing efficiency', 'Less process energy, waste and production loss', YT, GOLD),
        ('4', 'Life-cycle efficiency', 'Energy from raw material to end of life', TT, TEAL),
        ('5', 'Environmental performance', 'Carbon, pollution, resource depletion', RT, RED)]
for i, (n, h, d, f, c) in enumerate(dims):
    x = 0.6 + i * 2.46
    card(s, x, 1.7, 2.3, 2.45, f)
    num(s, x + 0.2, 1.9, 0.5, n, fill=c, size=15)
    tb(s, x + 0.2, 2.5, 1.95, 0.7, [[(h, {'b': True, 'c': c})]], size=16)
    tb(s, x + 0.2, 3.2, 1.95, 0.9, d, size=14)
card(s, 5.9, 4.3, 1.5, 0.5, None, line=None, shadow=False)
tb(s, 0.6, 4.28, 12.1, 0.45, [[('▼  together they give  ▼', {'b': True, 'c': GREY})]], size=14, align='c')
card(s, 0.6, 4.8, 7.6, 1.9, NAVY, line=None)
tb(s, 0.9, 4.9, 7.0, 1.7, [[('ENGINEERING OUTCOME', {'b': True, 'c': YELLOW, 's': 13})],
                           [('A sustainable product or system:', {'b': True, 'c': WHITE})],
                           [('performance + reliability + safety + economic viability + environmental responsibility', {'c': DIMTXT})]], size=17, spacing=6)
card(s, 8.45, 4.8, 4.25, 1.9, RT)
tb(s, 8.7, 4.9, 3.8, 1.7, [[('Warning', {'b': True, 'c': RED})],
                           [('Optimise one dimension alone and another can get worse (', {}), ('burden shifting', {'b': True}), (').', {})]], size=16, spacing=6)
notes(s, '[Bloom: C2–C4, 4 min] From the course note: organise the subject into five interconnected dimensions.\n'
         'Point at each card and give one factory example (energy: VSD; material: near-net-shape; manufacturing: less scrap; life cycle: LED case; environment: CO2e).\n'
         'Key sentence: the five dimensions are connected. Optimising one without the others can lead to unintended consequences.')
S['p3'] = s

# P4 where it sits in DfS
s = new('CONTENT', 'CH 4  ›  4.1.1 The philosophy of energy efficiency', 'Where energy efficiency sits in this course')
road = [('W1', 'Sustainability and drivers'), ('W2–3', 'Metrics and systems thinking'), ('W4–5', 'Sustainable materials'),
        ('W6–7', 'Energy efficiency'), ('W8–9', 'Circular economy'), ('W10–11', 'Life Cycle Assessment'), ('W12–14', 'Design thinking and redesign')]
for i, (w, t) in enumerate(road):
    x = 0.6 + i * 1.75
    hot = w == 'W6–7'
    card(s, x, 1.75, 1.62, 2.0, GREEN if hot else LT, line=None if hot else BORDER)
    tb(s, x + 0.12, 1.9, 1.38, 0.45, [[(w, {'b': True, 'c': WHITE if hot else GREEN})]], size=18, align='c')
    tb(s, x + 0.12, 2.45, 1.38, 1.2, [[(t, {'b': True, 'c': WHITE if hot else NAVY})]], size=14, align='c')
tb(s, 0.6, 3.85, 12.1, 0.4, [[('YOU ARE HERE ▲', {'b': True, 'c': GREEN})]], size=13, align='l')
card(s, 0.6, 4.35, 5.95, 1.55, BT)
tb(s, 0.85, 4.45, 5.45, 1.35, [[('Looks back', {'b': True, 'c': BLUE})],
                               [('Uses the metrics of Weeks 2–3 (kWh per part, % saving) and the material choices of Weeks 4–5.', {})]], size=15, spacing=6)
card(s, 6.75, 4.35, 5.95, 1.55, GT)
tb(s, 7.0, 4.45, 5.45, 1.35, [[('Looks forward', {'b': True, 'c': DKGREEN})],
                              [('Feeds the use-stage energy of an LCA (Weeks 10–11) and the evidence for your redesign project (Weeks 12–14).', {})]], size=15, spacing=6)
card(s, 0.6, 6.1, 12.1, 0.65, NAVY, line=None)
tb(s, 0.85, 6.1, 11.6, 0.65, [[('Energy is ONE criterion, not the only one. ', {'b': True, 'c': YELLOW}),
                               ('The best design gives the best overall sustainability performance.', {'c': WHITE})]], size=16, anchor='m')
notes(s, '[Bloom: C2, 2 min] Place this week in the course. Energy efficiency uses the tools you already have (metrics, materials) '
         'and feeds what comes next (LCA, redesign). Final engineering decision: the best overall sustainability performance, '
         'not simply the lowest energy consumption.')
S['p4'] = s

# --- Set dividers
DIV = [
 (1, 'Why Energy Efficiency Matters', 'ILCuyoo5qGY', '4:12', 'Same function, least energy. Doing less work is not the same as being efficient.',
  ['An idle machine still burns money', 'What energy efficiency really means', 'A common mistake: slower is not more efficient', 'Five energy words you must not mix up']),
 (2, 'Energy, Power & Efficiency', 'twNSo5bIjxM', '4:02', 'Measure before you judge. Find where the energy is lost.',
  ['kW vs kWh: power and energy', 'Efficiency η = output ÷ input', 'Where energy is lost: the energy audit', 'Worked example: replacing a motor']),
 (3, 'Think Life Cycle, Not Just Use', 'TMJ1PxJ030M', '3:54', 'Whole life, same function. Not just the power rating.',
  ['Five life-cycle stages', 'Lighting case: conventional vs LED', 'The functional unit', 'Energy vs carbon']),
 (4, 'Design Strategies that Save Energy', 'FItzhJ-c-Dc', '3:35', 'Decide early. Most energy use is fixed at the design stage.',
  ['Where factory energy goes', 'Lightweighting and efficient operation (IE3/IE4, VSD)', 'Efficient manufacturing', 'Durability and circularity']),
 (5, 'Energy in the Workshop', '3ny6tPZEaWk', '4:13', 'Per good part, with real data. Fix the cheapest waste first.',
  ['CNC modes and machine power', 'kWh, cost and CO₂ of a real CNC', 'Specific energy consumption (SEC)', 'Air leaks and waste-heat recovery']),
 (6, 'Case Challenge: EV Component', 'EzBEm_59p4k', '4:02', 'Evidence over assumptions. Safety first, then compare every dimension.',
  ['Lighter, recycled or near-net-shape?', '30% lighter part ≠ 30% less energy', 'Energy payback and safety first', 'Lecture recap']),
]
for d in DIV: S[f'div{d[0]}'] = divider(*d)

# Set 1: common mistake
s = new('CONTENT', 'CH 4  ›  4.1.1 Efficiency vs conservation', 'A common mistake: slower is not more efficient')
steps = [('Line slowed down', 'Production speed ↓', LT), ('Energy ↓', 'The bill goes down', GT), ('Output ↓', 'Fewer parts made', RT)]
for i, (h, d, f) in enumerate(steps):
    x = 0.6 + i * 4.25
    card(s, x, 1.7, 3.6, 1.6, f)
    tb(s, x + 0.25, 1.85, 3.1, 0.5, [[(h, {'b': True, 'c': NAVY})]], size=19)
    tb(s, x + 0.25, 2.45, 3.1, 0.6, d, size=16)
    if i < 2: tb(s, x + 3.62, 2.15, 0.6, 0.6, [[('→', {'b': True, 'c': GREY})]], size=28, align='c')
card(s, 0.6, 3.55, 5.95, 1.95, RT)
tb(s, 0.85, 3.7, 5.45, 1.7, [[('✗  NOT more efficient', {'b': True, 'c': RED})],
                             [('Less energy, but also less work. The machine did not change. This is ', {}), ('conservation', {'b': True}),
                              (' (or simply lower output), not efficiency.', {})]], size=16, spacing=6)
card(s, 6.75, 3.55, 5.95, 1.95, GT)
tb(s, 7.0, 3.7, 5.45, 1.7, [[('✓  Truly efficient', {'b': True, 'c': DKGREEN})],
                            [('The ', {}), ('same output', {'b': True}), (' with ', {}), ('less energy', {'b': True}),
                             (', so the energy per good part goes down.', {})]], size=16, spacing=6)
card(s, 0.6, 5.75, 12.1, 0.95, NAVY, line=None)
tb(s, 0.9, 5.75, 11.5, 0.95, [[('Quick check:  ', {'b': True, 'c': YELLOW}), ('kWh ÷ number of good parts.  ', {'b': True, 'c': WHITE}),
                               ('Did it go down? Only then did efficiency improve.', {'c': DIMTXT})]], size=17, anchor='m')
notes(s, '[Bloom: C2–C4, 3 min] From the course note: reducing the operating speed of a production line may save energy, '
         'but it also reduces output. That does not automatically mean the process became more energy-efficient.\n'
         'Efficiency: same useful output with less energy. Conservation: reducing consumption, possibly by reducing use or demand.\n'
         'Use energy per good part as the test (we use it again as SEC in Set 5).')
S['s1mistake'] = s

# Set 2: energy vs power (replaces original slide 9)
s = new('CONTENT', 'CH 4  ›  4.5.1 Energy vs power', 'Energy vs power: think of an electric car')
pic(s, 'ev_car.png', 0.6, 1.65, 5.2, 3.05, frame=WHITE, pad=0.2)
card(s, 6.1, 1.65, 6.6, 1.45, GT)
tb(s, 6.35, 1.75, 6.1, 1.25, [[('Power (kW)', {'b': True, 'c': DKGREEN})],
                             [('A ', {}), ('rate', {'b': True}), (': how fast the car uses energy right now. Like the speed of the car.', {})]], size=16, spacing=6)
card(s, 6.1, 3.25, 6.6, 1.45, BT)
tb(s, 6.35, 3.35, 6.1, 1.25, [[('Energy (kWh)', {'b': True, 'c': BLUE})],
                             [('An ', {}), ('amount', {'b': True}), (': the total used for the whole trip. Like the distance travelled.', {})]], size=16, spacing=6)
card(s, 0.6, 4.95, 7.6, 1.75, NAVY, line=None)
tb(s, 0.9, 5.05, 7.0, 1.55, [[('E (kWh) = P (kW) × t (h)', {'b': True, 'c': YELLOW, 's': 24})],
                             [('Example: a machine of 8 kW running for 5 h uses 8 × 5 = ', {'c': WHITE}), ('40 kWh', {'b': True, 'c': YELLOW})]], size=16, spacing=8)
card(s, 8.45, 4.95, 4.25, 1.75, RT)
tb(s, 8.7, 5.05, 3.8, 1.55, [[('Watch the units', {'b': True, 'c': RED})],
                             [('kW is power, kWh is energy. Never mix them in one formula.', {})]], size=16, spacing=6)
notes(s, '[Bloom: C2, 4 min] Use the EV to separate the two words. Power (kW) is a rate: how fast energy is used, like speed. '
         'Energy (kWh) is an amount: the total for the trip, like distance.\nThey are linked: E = P × t. Example from note 4.5.1: 8 kW for 5 h = 40 kWh.\n'
         'Common mistake: writing "the machine uses 8 kWh" when you mean 8 kW. Ask students to correct two wrong sentences on the board.')
S['s2ev'] = s

# Set 2: efficiency eta
s = new('CONTENT', 'CH 4  ›  4.5.1 Efficiency', 'Efficiency η: input vs useful output')
pic(s, 'motor_cutaway.jpg', 0.6, 1.65, 5.6, 4.0, frame=WHITE)
rows(s, 6.55, 1.75, 6.15, [[('Input: ', {'b': True}), ('electrical energy into the motor', {})],
                           [('Output: ', {'b': True}), ('useful mechanical energy at the shaft', {})],
                           [('Losses: ', {'b': True}), ('heat, sound and friction in the bearings', {})]], gap=0.68)
card(s, 6.55, 3.9, 6.15, 1.0, NAVY, line=None)
tb(s, 6.8, 3.9, 5.7, 1.0, [[('η (%) = useful output ÷ input × 100', {'b': True, 'c': YELLOW})]], size=20, anchor='m')
card(s, 6.55, 5.1, 6.15, 1.6, GT)
tb(s, 6.8, 5.2, 5.7, 1.4, [[('Example', {'b': True, 'c': DKGREEN})],
                           [('10 kW in, 9 kW out → η = 9 ÷ 10 × 100 = ', {}), ('90%', {'b': True}), ('. Losses = 1 kW (10%).', {})],
                           [('Energy lost (%) = 100 − η', {'b': True, 'c': GREY, 's': 14})]], size=16, spacing=5)
tb(s, 0.6, 5.8, 5.6, 0.9, [[('Every hour, this motor takes 10 kWh and delivers 9 kWh of useful work.', {'i': True, 'c': GREY})]], size=14)
notes(s, '[Bloom: C3, 4 min] From the course note: an electric motor converts electrical energy into mechanical output, but not all of it '
         'becomes useful energy. Some is lost as heat, sound and friction.\nWorked: 10 kW input, 9 kW output, η = 90%, losses 1 kW.\n'
         'Engineering interpretation: every hour of operation the motor consumes 10 kWh and delivers 9 kWh. This links power, hours and energy.')
S['s2eta'] = s

# Set 2: losses + audit
s = new('CONTENT', 'CH 4  ›  4.5 Energy losses and the energy audit', 'Where is energy lost? Find it, then fix it')
pic(s, 'furnace_losses.jpg', 0.6, 1.65, 5.6, 3.1, frame=WHITE)
card(s, 6.5, 1.65, 6.2, 3.1, YT)
tb(s, 6.75, 1.8, 5.7, 2.85, [[('In an industrial furnace, input energy goes to:', {'b': True, 'c': NAVY})],
                             [('•  useful heating of the metal ', {}), ('(the only useful part)', {'c': GREY, 's': 14})],
                             [('•  exhaust (flue) gas losses', {})], [('•  heat through the furnace walls', {})],
                             [('•  radiation and door losses', {})], [('•  other auxiliary losses', {})]], size=16, spacing=5)
tb(s, 0.6, 4.95, 12.1, 0.4, [[('The engineer’s method: the basis of an energy audit', {'b': True, 'c': NAVY})]], size=16)
audit = ['Measure the energy input', 'Identify the useful output', 'Establish where energy is lost', 'Find the causes of the losses',
         'Evaluate improvement options', 'Verify the actual savings']
for i, t in enumerate(audit):
    x = 0.6 + i * 2.04
    card(s, x, 5.4, 1.9, 1.35, GT if i % 2 == 0 else BT)
    num(s, x + 0.12, 5.52, 0.42, i + 1, size=13)
    tb(s, x + 0.12, 5.98, 1.66, 0.75, [[(t, {'b': True})]], size=13)
notes(s, '[Bloom: C2–C3, 4 min] Every system has losses. The engineer’s responsibility is to identify where they occur and decide whether '
         'they can be reduced economically and technically.\nWalk through the six steps: measure input, identify useful output, establish losses, '
         'find causes, evaluate options, verify savings. This is essentially the foundation of an energy audit (ISO 50001 supports this).')
S['s2loss'] = s

# Set 2: think + answer
S['s2think'] = think(2, 'Calculate the efficiency, and the energy lost', [
    [('(a)  ', {'b': True, 'c': YELLOW}), ('A motor receives 900 kJ of electrical energy and produces 720 kJ of mechanical energy. Find η.', {})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('A compressor consumes 120 kWh and delivers 78 kWh of useful energy. What percentage is lost?', {})],
    [('Hint: η = output ÷ input × 100', {'i': True, 'c': YELLOW})]], '2 minutes', image='motor.png')
notes(S['s2think'], '[Bloom: C3, think 2 min] Same questions as Practice B (a) and (c). Students work alone, then compare with a neighbour.')
s = new('CONTENT', 'ANSWER  ·  SET 2', 'Answer: efficiency and energy lost')
for i, (h, a, b, f, c) in enumerate([('(a) Motor', '720 ÷ 900 × 100 = 80%', 'Energy lost = 100 − 80 = 20%', GT, DKGREEN),
                                      ('(b) Compressor', '78 ÷ 120 × 100 = 65%', 'Energy lost = 100 − 65 = 35%', BT, BLUE)]):
    x = 0.6 + i * 6.15
    card(s, x, 1.7, 5.95, 2.0, f)
    tb(s, x + 0.3, 1.85, 5.35, 1.75, [[(h, {'b': True, 'c': c})], [(a, {'b': True, 's': 24})], [(b, {})]], size=17, spacing=10)
card(s, 0.6, 4.0, 12.1, 1.2, NAVY, line=None)
tb(s, 0.9, 4.0, 11.5, 1.2, [[('Always: output ÷ input. ', {'b': True, 'c': YELLOW}),
                             ('If your answer is more than 100%, you divided the wrong way.', {'c': WHITE})]], size=18, anchor='m')
notes(s, '[3 min] Check: 720/900 = 0.8; 78/120 = 0.65. Common mistake: input ÷ output gives more than 100%.')
S['s2ans'] = s

# Set 3: life cycle
s = new('CONTENT', 'CH 4  ›  Life-cycle energy', 'A product uses energy in five life-cycle stages')
pic(s, 'lifecycle.jpg', 0.6, 1.65, 5.4, 3.75, frame=WHITE)
stages = [('Raw material extraction', 'mining, refining, processing ores'), ('Processing and manufacturing', 'melting, casting, machining, moulding'),
          ('Transport and distribution', 'shipping, trucking, warehousing'), ('Product use', 'electricity, fuel, maintenance'),
          ('End of life', 'recycling, dismantling, disposal')]
rows(s, 6.35, 1.7, 6.35, [[(a, {'b': True}), (f'  ·  {b}', {'c': GREY, 's': 14})] for a, b in stages], gap=0.72, size=15)
card(s, 0.6, 5.6, 12.1, 1.1, NAVY, line=None)
tb(s, 0.9, 5.6, 11.5, 1.1, [[('E', {'b': True, 'c': YELLOW}), ('total', {'b': True, 'c': YELLOW, 's': 13}),
                             (' = E', {'b': True, 'c': YELLOW}), ('material', {'c': YELLOW, 's': 13}), (' + E', {'b': True, 'c': YELLOW}), ('manufacturing', {'c': YELLOW, 's': 13}),
                             (' + E', {'b': True, 'c': YELLOW}), ('transport', {'c': YELLOW, 's': 13}), (' + E', {'b': True, 'c': YELLOW}), ('use', {'c': YELLOW, 's': 13}),
                             (' + E', {'b': True, 'c': YELLOW}), ('EOL', {'c': YELLOW, 's': 13})],
                            [('A simplified accounting framework. A full LCA also defines the system boundary, allocation and functional unit (Weeks 10–11).', {'c': DIMTXT, 's': 13})]],
   size=21, anchor='m', spacing=4)
notes(s, '[Bloom: C2, 4 min] A common mistake is to judge a product only by its energy during operation. A product consumes energy at every stage.\n'
         'Read the five stages with one example each. The total life-cycle energy is the sum. Note: this simplified equation is an accounting framework; '
         'in a proper LCA we must also define system boundaries, allocation rules, recycling credits and the functional unit to avoid double counting.')
S['s3lc'] = s

# Set 3: lighting options
s = new('CONTENT', 'CH 4  ›  Case study 1: conventional vs efficient lighting', 'Two lighting systems for the same job')
for i, (img, h, specs, f, c) in enumerate([('lamp_conv.jpg', 'System A · conventional', [('Power', '100 W'), ('Lifetime', '10,000 h'), ('Energy to make', '50 kWh per unit')], LT, NAVY),
                                           ('lamp_led.jpg', 'System B · efficient (LED)', [('Power', '40 W'), ('Lifetime', '25,000 h'), ('Energy to make', '80 kWh per unit')], GT, DKGREEN)]):
    x = 0.6 + i * 6.15
    card(s, x, 1.65, 5.95, 3.75, f)
    pic(s, img, x + 0.3, 1.85, 5.35, 1.55, frame=WHITE)
    tb(s, x + 0.3, 3.55, 5.35, 0.45, [[(h, {'b': True, 'c': c})]], size=18)
    for k, (a, b) in enumerate(specs):
        tb(s, x + 0.3, 4.1 + k * 0.4, 5.35, 0.38, [[(a + ':  ', {'c': GREY}), (b, {'b': True})]], size=16)
card(s, 0.6, 5.6, 12.1, 1.1, NAVY, line=None)
tb(s, 0.9, 5.6, 11.5, 1.1, [[('System B needs more energy to make. ', {'b': True, 'c': WHITE}),
                             ('Is it still the better choice over 25,000 hours of the same lighting service?', {'b': True, 'c': YELLOW})]], size=18, anchor='m')
notes(s, '[Bloom: C4, 3 min] Both systems provide the same lighting service. Let students guess before calculating: '
         'B costs more energy to make (80 vs 50 kWh). Most students say A is "greener to make". Then go to the calculation.')
S['s3opt'] = s

# Set 3: lighting comparison with native chart
s = new('CONTENT', 'CH 4  ›  Case study 1: life-cycle energy', 'Compare over 25,000 hours: B saves about 59%')
calc = [[('A run: ', {'b': True}), ('0.1 kW × 25,000 h = 2,500 kWh', {})], [('B run: ', {'b': True}), ('0.04 kW × 25,000 h = 1,000 kWh', {})],
        [('A make: ', {'b': True}), ('3 units × 50 = 150 kWh', {})], [('B make: ', {'b': True}), ('1 unit × 80 = 80 kWh', {})],
        [('Totals: ', {'b': True}), ('A = 2,650 kWh  ·  B = 1,080 kWh', {'b': True, 'c': DKGREEN})]]
rows(s, 0.6, 1.7, 6.2, calc, gap=0.68, size=15)
card(s, 0.6, 5.25, 6.2, 1.45, GT)
tb(s, 0.85, 5.35, 5.7, 1.25, [[('Saving = (2,650 − 1,080) ÷ 2,650 × 100 ≈ ', {'b': True}), ('59%', {'b': True, 'c': DKGREEN, 's': 20})],
                              [('B costs more to make, but its lower power and longer life win.', {'c': GREY, 's': 14})]], size=16, spacing=6)
cd = CategoryChartData(); cd.categories = ['System A', 'System B']
cd.add_series('Run (use stage)', (2500, 1000)); cd.add_series('Make (embodied)', (150, 80))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_STACKED, Inches(7.1), Inches(1.65), Inches(5.6), Inches(5.05), cd)
ch = gf.chart; ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
ch.legend.font.size = Pt(13); ch.legend.font.name = 'Arial'
ch.has_title = True; ch.chart_title.text_frame.text = 'Life-cycle energy over 25,000 h (kWh)'
tp = ch.chart_title.text_frame.paragraphs[0]; tp.runs[0].font.size = Pt(14); tp.runs[0].font.bold = True; tp.runs[0].font.name = 'Arial'; tp.runs[0].font.color.rgb = rgb(NAVY)
for ser, col in zip(ch.plots[0].series, (GREEN, BLUE)):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(col)
pl = ch.plots[0]; pl.gap_width = 60; pl.has_data_labels = True
pl.data_labels.font.size = Pt(12); pl.data_labels.font.name = 'Arial'; pl.data_labels.font.bold = True; pl.data_labels.font.color.rgb = rgb(WHITE)
pl.data_labels.number_format = '#,##0'; pl.data_labels.number_format_is_linked = False; pl.data_labels.position = XL_LABEL_POSITION.CENTER
ch.category_axis.reverse_order = True
mk = ch.plots[0].series[1]; mk.data_labels.show_value = False   # small 'make' segments are labelled in the text instead
ch.category_axis.tick_labels.font.size = Pt(13); ch.category_axis.tick_labels.font.name = 'Arial'
ch.value_axis.tick_labels.font.size = Pt(11); ch.value_axis.tick_labels.font.name = 'Arial'; ch.value_axis.has_major_gridlines = True
ch.value_axis.major_gridlines.format.line.color.rgb = rgb(BORDER)
notes(s, '[Bloom: C3, 5 min] From the course note (illustrative calculation).\nStep 1, operating energy: A = 0.1 × 25,000 = 2,500 kWh; B = 0.04 × 25,000 = 1,000 kWh.\n'
         'Step 2, embodied energy including replacements: A needs three units (3 × 50 = 150 kWh); B needs one (80 kWh).\n'
         'Totals: A = 2,650 kWh, B = 1,080 kWh. Saving = (2,650 − 1,080)/2,650 × 100 = 59.25%.\n'
         'Lesson: higher embodied energy, but lower operating energy and longer life give a much better life-cycle result.')
S['s3calc'] = s

# Set 3: functional unit
s = new('CONTENT', 'CH 4  ›  The functional unit', 'Always compare products that do the same job')
card(s, 0.6, 1.7, 12.1, 1.6, NAVY, line=None)
tb(s, 0.9, 1.75, 11.5, 1.5, [[('FUNCTIONAL UNIT', {'b': True, 'c': YELLOW, 's': 14})],
                             [('Compare the ', {'c': WHITE}), ('function', {'b': True, 'c': YELLOW}), (', not the products: ', {'c': WHITE}),
                              ('“1,000 lumens of light for 25,000 hours”', {'b': True, 'c': WHITE}), (', not “lamp A vs lamp B”.', {'c': WHITE})]], size=20, anchor='m', spacing=6)
cases = [('✗  Unfair comparison', 'One lamp vs one lamp, or two lamps that give different light levels or lifetimes.', RT, RED),
         ('✓  Fair comparison', 'Same light level, same hours of service, all replacement units included.', GT, DKGREEN),
         ('Why it matters', 'Without the same function, a "lower energy" answer can be meaningless.', BT, BLUE)]
for i, (h, d, f, c) in enumerate(cases):
    x = 0.6 + i * 4.1
    card(s, x, 3.55, 3.9, 2.0, f)
    tb(s, x + 0.25, 3.7, 3.4, 1.75, [[(h, {'b': True, 'c': c})], [(d, {})]], size=16, spacing=8)
tb(s, 0.6, 5.85, 12.1, 0.8, [[('Question for you: ', {'b': True, 'c': NAVY}),
                              ('would the answer stay the same if the LED had a much shorter life, or gave less light? (See the next Pause & Try.)', {})]], size=15)
notes(s, '[Bloom: C4, 3 min] From the course note: engineers must compare products using an equivalent functional unit, such as providing '
         '1,000 lumens of lighting for 25,000 hours, rather than simply comparing the energy of individual products.\n'
         'This idea returns in Weeks 10–11 (LCA): functional unit and system boundary.')
S['s3fu'] = s

# Set 3: energy vs carbon
s = new('CONTENT', 'CH 4  ›  4.5.8 Energy vs carbon', 'Energy vs carbon: it depends on the source')
for i, (h, d, f) in enumerate([('Coal', 'high factor', RT), ('Gas', 'medium', YT), ('Solar', 'low', GT), ('Hydro', 'low', BT)]):
    x = 0.6 + i * 1.55
    card(s, x, 1.7, 1.4, 1.1, f)
    tb(s, x, 1.78, 1.4, 0.95, [[(h, {'b': True, 'c': NAVY})], [(d, {'c': GREY, 's': 13})]], size=17, align='c', spacing=2)
card(s, 6.85, 1.7, 5.85, 1.1, NAVY, line=None)
tb(s, 7.1, 1.7, 5.4, 1.1, [[('CO₂e = Energy × Emission factor', {'b': True, 'c': YELLOW})], [('kg CO₂e  =  kWh  ×  kg CO₂e/kWh', {'c': DIMTXT, 's': 13})]], size=20, anchor='m', spacing=4)
rows(s, 0.6, 3.1, 7.4, [[('Factory uses 10,000 kWh × 0.60 = ', {}), ('6,000 kg CO₂e', {'b': True})],
                        [('20% less energy: 8,000 kWh × 0.60 = ', {}), ('4,800 kg CO₂e', {'b': True})],
                        [('Avoided = ', {}), ('1,200 kg CO₂e', {'b': True, 'c': DKGREEN})]], gap=0.72)
card(s, 8.3, 3.05, 4.4, 1.75, YT)
tb(s, 8.55, 3.15, 3.9, 1.55, [[('Related, not the same', {'b': True, 'c': GOLD})],
                             [('Energy efficiency · renewable energy · carbon footprint · LCA · environmental sustainability.', {})]], size=15, spacing=6)
tb(s, 0.6, 5.65, 12.1, 0.9, [[('0.60 kg CO₂e/kWh is an illustrative factor, not an official Malaysian grid value. The carbon saved depends on the energy source.', {'i': True, 'c': GREY})]], size=13)
notes(s, '[Bloom: C3, 4 min] Reducing energy does not necessarily reduce carbon by the same percentage: the impact depends on the source '
         '(coal, gas, solar, hydro), each with a different carbon intensity.\nWorked: 10,000 kWh × 0.60 = 6,000 kg; 20% less = 8,000 kWh × 0.60 = 4,800 kg; avoided 1,200 kg '
         '(assuming the factor stays constant). The factor is illustrative.')
S['s3carbon'] = s

S['s3think'] = think(3, 'What if the LED lasted only 5,000 hours?', [
    [('System A still needs ', {}), ('2,650 kWh', {'b': True, 'c': YELLOW}), (' for 25,000 hours of light.', {})],
    [('If each LED lasted only ', {}), ('5,000 hours', {'b': True, 'c': YELLOW}), (', how many units would System B need, and what would its total life-cycle energy be?', {})],
    [('Does B still win?', {'b': True, 'c': WHITE})]], '90 seconds', image='lamp_led.jpg')
notes(S['s3think'], '[Bloom: C4–C5, think 1.5 min] Change one assumption and recalculate. Students must use the functional unit (25,000 h).')
s = new('CONTENT', 'ANSWER  ·  SET 3', 'Answer: B still wins, but the gap is smaller')
rows(s, 0.6, 1.75, 7.4, [[('Units needed: ', {'b': True}), ('25,000 ÷ 5,000 = 5 LED units', {})],
                         [('Make: ', {'b': True}), ('5 × 80 = 400 kWh', {})],
                         [('Total B: ', {'b': True}), ('1,000 + 400 = ', {}), ('1,400 kWh', {'b': True, 'c': DKGREEN})],
                         [('Compare: ', {'b': True}), ('1,400 vs 2,650 kWh → B still about 47% lower', {})]], gap=0.8)
card(s, 8.3, 1.7, 4.4, 2.4, GT)
tb(s, 8.55, 1.85, 3.9, 2.1, [[('Lesson', {'b': True, 'c': DKGREEN})], [('The saving fell from 59% to about 47%. A shorter life eats into the benefit. ', {}),
                                                                     ('Always calculate. Never guess.', {'b': True})]], size=16, spacing=8)
card(s, 0.6, 5.3, 12.1, 1.3, NAVY, line=None)
tb(s, 0.9, 5.3, 11.5, 1.3, [[('Judge the whole life cycle, for the same function. ', {'b': True, 'c': YELLOW}), ('Not only the power rating.', {'b': True, 'c': WHITE})]], size=19, anchor='m')
notes(s, '[3 min] 25,000/5,000 = 5 units; 5 × 80 = 400; 1,000 + 400 = 1,400 kWh vs 2,650 kWh. Saving = 1,250/2,650 ≈ 47%.')
S['s3ans'] = s

# Set 4: four strategies
s = new('CONTENT', 'CH 4  ›  4.1.3 Energy efficiency in product design', 'Four design strategies that save energy')
strat = [('topo_bracket.jpg', 'Lightweighting', 'Remove mass that does not carry load', 'Use stage', GT, DKGREEN),
         ('vsd_motors.jpg', 'Efficient operation', 'IE3/IE4 motors, VSDs, low friction', 'Use stage', BT, BLUE),
         ('cnc_billet.jpg', 'Efficient manufacturing', 'Near-net-shape, less scrap, MQL', 'Manufacturing', YT, GOLD),
         ('phone_modular.jpg', 'Durability and circularity', 'Repair, reuse, recycle, modular', 'Material and end of life', TT, TEAL)]
for i, (img, h, d, stage, f, c) in enumerate(strat):
    x = 0.6 + i * 3.08
    card(s, x, 1.65, 2.9, 4.0, f)
    pic(s, img, x + 0.2, 1.85, 2.5, 1.7, frame=WHITE)
    num(s, x + 0.2, 3.72, 0.45, i + 1, fill=c, size=14)
    tb(s, x + 0.8, 3.7, 1.95, 0.55, [[(h, {'b': True, 'c': c})]], size=15, anchor='m')
    tb(s, x + 0.2, 4.35, 2.5, 0.65, d, size=14)
    tb(s, x + 0.2, 5.12, 2.5, 0.4, [[('Stage: ' + stage, {'b': True, 'c': GREY})]], size=12)
card(s, 0.6, 5.85, 12.1, 0.85, NAVY, line=None)
tb(s, 0.9, 5.85, 11.5, 0.85, [[('Decide early: ', {'b': True, 'c': YELLOW}), ('energy efficiency belongs in the conceptual design stage, not after the product is made.', {'c': WHITE})]], size=17, anchor='m')
notes(s, '[Bloom: C2, 3 min] From the course note: four major design strategies. Each attacks a different life-cycle stage.\n'
         'Key consideration: these strategies may conflict, e.g. lightweighting may need extra processes or materials with higher embodied energy. Evaluate the complete system.')
S['s4four'] = s

def strategy(n, title, img, pts, example, caution, kicker):
    s = new('CONTENT', kicker, title)
    pic(s, img, 0.6, 1.65, 5.0, 4.0, frame=WHITE)
    rows(s, 5.95, 1.75, 6.75, pts, gap=0.7, size=15)
    y = 1.75 + len(pts) * 0.7 + 0.15
    card(s, 5.95, y, 6.75, 0.95, GT)
    tb(s, 6.2, y, 6.3, 0.95, [[('Example: ', {'b': True, 'c': DKGREEN}), (example, {})]], size=15, anchor='m')
    card(s, 0.6, 5.85, 12.1, 0.85, RT)
    tb(s, 0.9, 5.85, 11.5, 0.85, [[('Careful: ', {'b': True, 'c': RED}), (caution, {})]], size=15, anchor='m')
    return s
S['s4light'] = strategy(1, '1 · Lightweighting: less mass, same strength', 'topo_bracket.jpg',
    [[('Remove material that does ', {}), ('not carry load', {'b': True})], [('Topology optimisation', {'b': True}), (' and structural optimisation', {})],
     [('Rib and lattice', {'b': True}), (' structures', {})], [('Material substitution', {'b': True}), (' (stronger per kg)', {})]],
    'lightweight vehicle parts need less energy to accelerate and transport.',
    'keep stiffness, fatigue strength and crashworthiness. A lighter part may need a material with higher embodied energy.',
    'CH 4  ›  4.1.3 Design for lightweighting')
notes(S['s4light'], '[Bloom: C2, 3 min] Reduce unnecessary mass without compromising structural integrity. Approaches from the note: topology optimisation, '
                    'material substitution, rib and lattice structures, structural optimisation. Link to Set 6: a 30% lighter part does not give 30% less vehicle energy.')
S['s4mfg'] = strategy(3, '3 · Efficient manufacturing: energy per good part', 'billet.png',
    [[('Near-net-shape', {'b': True}), (' (casting, forging): start close to the final shape', {})], [('Reduce the ', {}), ('machining allowance', {'b': True})],
     [('Minimum quantity lubrication (MQL)', {'b': True}), (' where suitable', {})], [('Process optimisation', {'b': True}), (' and less ', {}), ('scrap', {'b': True})]],
    'near-net-shape casting can reduce the machining that follows.',
    'no process is always best. Compare the energy per GOOD part, including melting, heat treatment and rejects.',
    'CH 4  ›  4.2.5 Design for energy-efficient manufacturing')
notes(S['s4mfg'], '[Bloom: C2–C4, 3 min] Reduce the energy required to produce each functional component. Remember the Week 4 billet: 5 kg in, 1 kg out.\n'
                  'Approaches: near-net-shape, process optimisation, reduced machining allowance, MQL, reduced scrap. Always compare per good part (SEC, Set 5).')
S['s4circ'] = strategy(4, '4 · Durability and circularity: keep it in service', 'phone_modular.jpg',
    [[('Design for ', {}), ('disassembly', {'b': True})], [('Repairability', {'b': True}), (' and ', {}), ('reusability', {'b': True})],
     [('Recyclability', {'b': True}), (' of materials', {})], [('Modular', {'b': True}), (' product architecture', {})]],
    'replaceable components keep a product in service instead of replacing the whole assembly.',
    'strategies can conflict. Check the whole system, not one stage.',
    'CH 4  ›  4.3 Design for durability and circularity')
notes(S['s4circ'], '[Bloom: C2, 3 min] Extend product life and minimise the need for new material production. Approaches: design for disassembly, '
                   'repairability, reusability, recyclability, modular architecture. Link to Weeks 8–9 (circular economy).')

# Set 5: SEC
s = new('CONTENT', 'CH 4  ›  4.5.2 Specific energy consumption (SEC)', 'Compare processes per good part: SEC')
card(s, 0.6, 1.65, 12.1, 0.95, NAVY, line=None)
tb(s, 0.9, 1.65, 11.5, 0.95, [[('SEC = total energy consumed ÷ production output', {'b': True, 'c': YELLOW}),
                               ('    e.g. kWh/part · kWh/kg · MJ/kg', {'c': DIMTXT, 's': 14})]], size=20, anchor='m')
tbl = s.shapes.add_table(4, 3, Inches(0.6), Inches(2.85), Inches(6.4), Inches(2.0)).table
data = [('Parameter', 'Process A', 'Process B'), ('Energy consumed', '12 kWh', '9 kWh'), ('Good components', '100', '100'), ('SEC', '0.12 kWh/part', '0.09 kWh/part')]
for r, row in enumerate(data):
    for c, v in enumerate(row):
        cell = tbl.cell(r, c); cell.text = v
        para = cell.text_frame.paragraphs[0]; run = para.runs[0]
        run.font.size = Pt(15); run.font.name = 'Arial'; run.font.bold = (r == 0 or r == 3)
        run.font.color.rgb = rgb(WHITE if r == 0 else (DKGREEN if r == 3 and c == 2 else INK))
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(GREEN if r == 0 else (GT if r == 3 else (WHITE if r % 2 else LT)))
card(s, 0.6, 5.05, 6.4, 0.95, GT)
tb(s, 0.85, 5.05, 5.9, 0.95, [[('Process B uses ', {}), ('25% less energy per good part', {'b': True, 'c': DKGREEN}), ('…on paper.', {})]], size=16, anchor='m')
card(s, 7.3, 2.85, 5.4, 3.85, YT)
tb(s, 7.55, 2.95, 4.9, 3.65, [[('An experienced engineer asks:', {'b': True, 'c': GOLD})],
                              [('•  Same quality from both processes?', {})], [('•  Same production rate?', {})],
                              [('•  Set-up and idle energy included?', {})], [('•  Calculated per GOOD component?', {})],
                              [('•  Coolant pumps and compressed air included?', {})]], size=15, spacing=7)
tb(s, 0.6, 6.15, 6.4, 0.6, [[('More rejects, extra finishing or shorter tool life can wipe out the advantage.', {'i': True, 'c': GREY})]], size=13)
notes(s, '[Bloom: C3–C5, 4 min] From the course note: SEC = total energy ÷ production output. Process A: 12/100 = 0.12; Process B: 9/100 = 0.09 kWh per good part.\n'
         'But be careful: if B produces more rejects, needs extra finishing or has shorter tool life, its advantage may disappear. '
         'This is the difference between calculating machine energy and doing a meaningful manufacturing energy assessment.')
S['s5sec'] = s

S['s5think'] = think(5, 'How much does an auto power-off save?', [
    [('A CNC machine idles at ', {}), ('1.2 kW', {'b': True, 'c': YELLOW}), (' for ', {}), ('3 hours', {'b': True, 'c': YELLOW}), (' a day.', {})],
    [('An automatic power-off reduces idling to ', {}), ('1 hour', {'b': True, 'c': YELLOW}), (' a day.', {})],
    [('For ', {}), ('250 days', {'b': True, 'c': YELLOW}), (' at ', {}), ('RM0.50/kWh', {'b': True, 'c': YELLOW}), (', find the energy and cost saved per year.', {})]],
    '90 seconds', image='cnc.png')
notes(S['s5think'], '[Bloom: C3, think 1.5 min] Same as Practice B (e). Remind students to subtract the NEW idle time.')
s = new('CONTENT', 'ANSWER  ·  SET 5', 'Answer: 600 kWh and RM300 saved every year')
rows(s, 0.6, 1.75, 7.4, [[('Idle time saved: ', {'b': True}), ('3 − 1 = 2 h per day', {})],
                         [('Energy: ', {'b': True}), ('1.2 kW × 2 h × 250 days = ', {}), ('600 kWh/year', {'b': True, 'c': DKGREEN})],
                         [('Cost: ', {'b': True}), ('600 × RM0.50 = ', {}), ('RM300/year', {'b': True, 'c': DKGREEN})],
                         [('Bonus CO₂: ', {'b': True}), ('600 × 0.40 = 240 kg CO₂e/year', {})]], gap=0.8)
card(s, 8.3, 1.7, 4.4, 2.4, GT)
tb(s, 8.55, 1.85, 3.9, 2.1, [[('Why fix this first?', {'b': True, 'c': DKGREEN})], [('An auto power-off is often just a controller setting: almost no cost, so the payback is very short.', {})]], size=16, spacing=8)
card(s, 0.6, 5.3, 12.1, 1.3, NAVY, line=None)
tb(s, 0.9, 5.3, 11.5, 1.3, [[('Measure first, divide by good parts, ', {'b': True, 'c': WHITE}), ('fix the cheapest waste first.', {'b': True, 'c': YELLOW})]], size=19, anchor='m')
notes(s, '[3 min] 1.2 × 2 × 250 = 600 kWh; 600 × 0.50 = RM300. Common mistake: using 3 h instead of 3 − 1 = 2 h.')
S['s5ans'] = s

# Set 6
s = new('CONTENT', 'CH 4  ›  Engineering design challenge', 'Redesign an electric-vehicle component')
pic(s, 'ev_subframe.jpg', 0.6, 1.65, 4.6, 3.0, frame=WHITE)
card(s, 0.6, 4.85, 4.6, 1.85, LT)
tb(s, 0.85, 4.95, 4.1, 1.65, [[('Existing component', {'b': True, 'c': NAVY})], [('50 kg of primary aluminium, machined from a solid billet', {})],
                              [('Car: 1,800 kg · 18 kWh/100 km · 200,000 km', {'c': GREY, 's': 13})]], size=15, spacing=5)
opts = [('topo_parts.jpg', 'A · Lightweight', 'Topology optimisation', GT, DKGREEN), ('al_ingots.jpg', 'B · Recycled', 'Recycled aluminium', BT, BLUE),
        ('cast_housing.jpg', 'C · Near-net-shape', 'Casting, less machining', YT, GOLD)]
for i, (img, h, d, f, c) in enumerate(opts):
    x = 5.5 + i * 2.43
    card(s, x, 1.65, 2.28, 3.0, f)
    pic(s, img, x + 0.15, 1.8, 1.98, 1.5, frame=WHITE)
    tb(s, x + 0.15, 3.42, 1.98, 0.45, [[(h, {'b': True, 'c': c})]], size=15)
    tb(s, x + 0.15, 3.88, 1.98, 0.7, d, size=14)
card(s, 5.5, 4.85, 7.2, 1.85, NAVY, line=None)
tb(s, 5.8, 4.95, 6.6, 1.65, [[('Many students say: combine all three.', {'b': True, 'c': WHITE})],
                             [('A strong hypothesis. But can we ', {'c': DIMTXT}), ('prove', {'b': True, 'c': YELLOW}), (' it with numbers?', {'c': DIMTXT})]], size=17, spacing=8)
notes(s, '[Bloom: C5, 3 min] Hypothetical teaching data from the course note. Each option addresses a different life-cycle stage: '
         'A use, B raw material, C manufacturing. Ask for a show of hands before we calculate.')
S['s6opts'] = s

s = new('CONTENT', 'CH 4  ›  Option A: lightweighting', 'A 30% lighter part is not 30% less energy')
rows(s, 0.6, 1.75, 7.6, [[('Part: ', {'b': True}), ('50 → 35 kg = ', {}), ('30% lighter', {'b': True})],
                         [('Car: ', {'b': True}), ('1,800 → 1,785 kg', {})],
                         [('Car mass reduction = 15 ÷ 1,800 × 100 = ', {}), ('0.83%', {'b': True, 'c': RED})],
                         [('Energy saved in use: ', {'b': True}), ('real, but small for one part', {})]], gap=0.8)
pic(s, 'ev_car.png', 8.6, 1.65, 4.1, 3.3, frame=WHITE, pad=0.2)

card(s, 0.6, 5.15, 12.1, 1.55, RT)
tb(s, 0.9, 5.2, 11.5, 1.45, [[('Why? ', {'b': True, 'c': RED}), ('Vehicle energy depends on the WHOLE car mass, driving conditions and powertrain efficiency. ', {}),
                             ('A small part can show an impressive percentage but only a modest vehicle-level saving.', {'b': True})]], size=16, anchor='m')
notes(s, '[Bloom: C4–C5, 4 min] Mass reduction of the part = (50 − 35)/50 = 30%, but the vehicle only drops by 15/1,800 = 0.833%.\n'
         'The course note estimates roughly 80–180 kWh saved over the car’s life from published sensitivity data (a screening estimate, not a simulation). '
         'We keep the message simple: a 30% lighter component does not mean 30% less vehicle energy.')
S['s6a'] = s

s = new('CONTENT', 'CH 4  ›  Option B: recycled aluminium', 'Recycled aluminium: the biggest saving here')
rows(s, 0.6, 1.75, 6.4, [[('Primary aluminium ≈ ', {}), ('186 GJ/tonne', {'b': True})],
                         [('Recycled aluminium ≈ ', {}), ('8.3 GJ/tonne', {'b': True}), (' (≈ 95.5% less)', {'c': GREY})],
                         [('Old: 0.050 t × 186 = ', {}), ('9.30 GJ', {'b': True})],
                         [('New: 0.035 t × 8.3 = ', {}), ('0.29 GJ', {'b': True, 'c': DKGREEN})]], gap=0.78)
card(s, 0.6, 4.95, 6.4, 1.75, GT)
tb(s, 0.85, 5.05, 5.9, 1.55, [[('Saving ≈ 9.0 GJ of material energy', {'b': True, 'c': DKGREEN})],
                              [('Here the material choice saves far more than the lighter weight in use.', {})]], size=16, spacing=6)
cd = CategoryChartData(); cd.categories = ['Old: 50 kg primary', 'New: 35 kg recycled']; cd.add_series('Material production energy (GJ)', (9.30, 0.29))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.3), Inches(1.65), Inches(5.4), Inches(4.0), cd)
ch = gf.chart; ch.has_legend = False; ch.has_title = True; ch.chart_title.text_frame.text = 'Material production energy (GJ)'
tp = ch.chart_title.text_frame.paragraphs[0]; tp.runs[0].font.size = Pt(14); tp.runs[0].font.bold = True; tp.runs[0].font.name = 'Arial'; tp.runs[0].font.color.rgb = rgb(NAVY)
ser = ch.plots[0].series[0]; ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(RED)
pt = ser.points[1]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(GREEN)
pl = ch.plots[0]; pl.gap_width = 80; pl.has_data_labels = True; pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False
pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True; pl.data_labels.font.name = 'Arial'; pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.tick_labels.font.name = 'Arial'
ch.value_axis.tick_labels.font.size = Pt(11); ch.value_axis.tick_labels.font.name = 'Arial'; ch.value_axis.major_gridlines.format.line.color.rgb = rgb(BORDER)
card(s, 7.3, 5.85, 5.4, 0.85, YT)
tb(s, 7.5, 5.85, 5.0, 0.85, [[('Check: ', {'b': True, 'c': GOLD}), ('alloy quality and comparable data boundaries.', {})]], size=14, anchor='m')
notes(s, '[Bloom: C3–C5, 4 min] International Aluminium Institute figures quoted in the note: about 186 GJ/t primary vs 8.3 GJ/t recycled.\n'
         'Existing 50 kg primary: 9.30 GJ. Proposed 35 kg recycled: 0.29 GJ. Difference ≈ 9.0 GJ.\n'
         'Methodological point: the two figures come from different production routes and system boundaries; a formal LCA needs compatible datasets, '
         'scrap allocation rules and equivalent material quality. Not every scrap stream can make an automotive alloy.')
S['s6b'] = s

s = new('CONTENT', 'CH 4  ›  Option C: near-net-shape manufacturing', 'Near-net-shape: less waste, but measure energy')
tbl = s.shapes.add_table(5, 3, Inches(0.6), Inches(1.7), Inches(7.0), Inches(2.6)).table
data = [('Parameter', 'Conventional machining', 'Near-net-shape'), ('Material input', '100 kg', '45 kg'), ('Finished component', '35 kg', '35 kg'),
        ('Material utilisation', '35%', '77.8%'), ('Material waste', '65 kg', '10 kg')]
for r, row in enumerate(data):
    for c, v in enumerate(row):
        cell = tbl.cell(r, c); cell.text = v; run = cell.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(15); run.font.name = 'Arial'; run.font.bold = (r == 0 or (r == 3 and c > 0))
        run.font.color.rgb = rgb(WHITE if r == 0 else (DKGREEN if r == 3 and c == 2 else INK))
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(GREEN if r == 0 else (GT if r == 3 else (WHITE if r % 2 else LT)))
pic(s, 'cnc_billet.jpg', 7.95, 1.65, 2.3, 2.65, frame=WHITE)
pic(s, 'cast_housing.jpg', 10.4, 1.65, 2.3, 2.65, frame=WHITE)
card(s, 0.6, 4.55, 6.0, 1.65, YT)
tb(s, 0.85, 4.65, 5.5, 1.45, [[('Casting needs:', {'b': True, 'c': GOLD})], [('melting · furnace holding · die heating · cooling · heat treatment', {})]], size=15, spacing=6)
card(s, 6.75, 4.55, 5.95, 1.65, BT)
tb(s, 7.0, 4.65, 5.45, 1.45, [[('Machining needs:', {'b': True, 'c': BLUE})], [('spindle and cutting energy · coolant pumping · compressed air · auxiliaries', {})],
                              [('Compare SEC per GOOD component.', {'b': True})]], size=15, spacing=6)
notes(s, '[Bloom: C4–C5, 4 min] Material utilisation MU = finished mass ÷ input mass × 100: 35/100 = 35% vs 35/45 = 77.8%.\n'
         'But less material removal does not automatically mean lower manufacturing energy. Compare the total energy of both routes '
         '(E_manufacturing = sum of processes) per good component, including rejected castings, rework, tool life and scrap recovery.')
S['s6c'] = s

s = new('CONTENT', 'CH 4  ›  Life-cycle energy balance', 'Energy payback: when does it pay off?')
card(s, 0.6, 1.65, 12.1, 1.05, NAVY, line=None)
tb(s, 0.9, 1.65, 11.5, 1.05, [[('Payback time = extra manufacturing energy ÷ annual operational energy saving', {'b': True, 'c': YELLOW})]], size=20, anchor='m')
rows(s, 0.6, 3.0, 6.0, [[('Extra energy to make: ', {}), ('500 kWh', {'b': True})], [('Saving in use: ', {}), ('100 kWh/year', {'b': True})],
                        [('Payback = 500 ÷ 100 = ', {}), ('5 years', {'b': True, 'c': DKGREEN})]], gap=0.8)
card(s, 6.85, 2.95, 2.85, 2.0, GT)
tb(s, 7.05, 3.05, 2.45, 1.8, [[('Energy saved', {'b': True, 'c': DKGREEN})], [('material production', {})], [('manufacturing', {})], [('product use', {})]], size=15, spacing=5)
card(s, 9.85, 2.95, 2.85, 2.0, RT)
tb(s, 10.05, 3.05, 2.45, 1.8, [[('Energy added', {'b': True, 'c': RED})], [('casting and melting', {})], [('heat treatment', {})], [('inspection, tooling', {})]], size=15, spacing=5)
tb(s, 0.6, 5.85, 12.1, 0.85, [[('A simplified energy payback. A rigorous LCA compares equivalent accounting bases and impact categories. '
                                'The design is better only if the TOTAL life-cycle impact is lower and every functional and safety requirement is met.', {'i': True, 'c': GREY})]], size=13)
notes(s, '[Bloom: C3–C5, 3 min] Suppose a design needs 500 kWh extra in manufacturing but saves 100 kWh a year in operation: payback = 5 years, '
         'assuming the saving stays constant. After five years the operational savings have repaid the extra manufacturing energy.')
S['s6pay'] = s

s = new('CONTENT', 'CH 4  ›  Multi-criteria decision', 'Safety first, then compare every dimension')
card(s, 0.6, 1.65, 4.6, 5.05, RT)
tb(s, 0.85, 1.8, 4.1, 4.8, [[('SAFETY FIRST', {'b': True, 'c': RED, 's': 14})],
                            [('A design that saves 20% energy but fails under fatigue loading is ', {}), ('not', {'b': True}), (' a sustainable design.', {})],
                            [('Mandatory constraints come first: load, stiffness, fatigue life, safety.', {'b': True})]], size=17, spacing=12)
tbl = s.shapes.add_table(8, 2, Inches(5.5), Inches(1.65), Inches(7.2), Inches(5.05)).table
data = [('Criterion', 'Suggested measurement'), ('Structural performance', 'factor of safety, stiffness, fatigue life'),
        ('Lightweighting', 'percentage mass reduction'), ('Material sustainability', 'recycled content, embodied energy'),
        ('Manufacturing efficiency', 'SEC, material utilisation'), ('Operational efficiency', 'kWh/km or energy per functional output'),
        ('Environmental impact', 'kg CO₂e per functional unit'), ('Economic performance', 'life-cycle cost')]
for r, row in enumerate(data):
    for c, v in enumerate(row):
        cell = tbl.cell(r, c); cell.text = v; run = cell.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(14); run.font.name = 'Arial'; run.font.bold = (r == 0 or c == 0)
        run.font.color.rgb = rgb(WHITE if r == 0 else INK)
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(GREEN if r == 0 else (WHITE if r % 2 else LT))
notes(s, '[Bloom: C5, 4 min] Structural safety must always take priority over energy optimisation. Use a multi-criteria assessment rather than energy alone; '
         'the final design must satisfy all mandatory engineering constraints before we compare its sustainability performance. Table from the course note.')
S['s6safe'] = s

S['s6think'] = think(6, 'Which design would you investigate first?', [
    [('All three meet the same structural requirements and service life.', {'b': True, 'c': WHITE})],
    [('A: ', {'b': True, 'c': YELLOW}), ('conventional machining, primary aluminium, heavier', {})],
    [('B: ', {'b': True, 'c': YELLOW}), ('topology optimised, primary aluminium, machined', {})],
    [('C: ', {'b': True, 'c': YELLOW}), ('topology optimised, recycled aluminium, near-net-shape', {})]], '2 minutes')
for i, img in enumerate(('design_a.jpg', 'design_b.jpg', 'design_c.jpg')):
    pic(S['s6think'], img, 7.9 + i * 1.65, 3.3, 1.5, 1.5, frame=WHITE, pad=0.06)
    tb(S['s6think'], 7.9 + i * 1.65, 4.85, 1.5, 0.35, [[('ABC'[i], {'b': True, 'c': YELLOW})]], size=16, align='c')
notes(S['s6think'], '[Bloom: C5–C6, think 2 min] Ask also: what should the primary optimisation objective be? Energy, carbon, cost, or multi-objective?')
s = new('CONTENT', 'ANSWER  ·  SET 6', 'Answer: investigate C first, then prove it')
rows(s, 0.6, 1.75, 7.6, [[('C attacks ', {}), ('three stages', {'b': True}), (': material, manufacturing and use', {})],
                         [('Objective: ', {'b': True}), ('multi-objective (energy, carbon, cost) after safety', {})],
                         [('Evidence: ', {'b': True}), ('a proper LCA with validated material and process data', {})]], gap=0.85)
pic(s, 'design_c.jpg', 8.6, 1.65, 4.1, 3.0, frame=WHITE)
card(s, 0.6, 4.85, 12.1, 1.85, NAVY, line=None)
tb(s, 0.9, 4.95, 11.5, 1.65, [[('Design C should not win just because it uses three strategies.', {'b': True, 'c': WHITE})],
                              [('It must ', {'c': DIMTXT}), ('prove', {'b': True, 'c': YELLOW}),
                               (' better life-cycle performance with measurable technical evidence. That is the thinking we expect from a final-year engineer.', {'c': DIMTXT})]], size=17, spacing=8)
notes(s, '[3 min] Concluding view from the note: the combination strategy is a strong engineering hypothesis, but Design C must demonstrate superior performance '
         'through a properly defined LCA supported by calculations and validated data.')
S['s6ans'] = s

s = new('CONTENT', 'CH 4  ›  Lecture recap', 'Lecture recap: five things to remember')
recap = [('Efficiency = the same output with less energy', 'Set 1'), ('E = P × t  ·  η = output ÷ input', 'Set 2'),
         ('Judge the whole life cycle, for the same function', 'Set 3'), ('Design for energy early; check each machine with data', 'Sets 4–5'),
         ('Prove it with evidence: safety first, then every dimension', 'Set 6')]
for i, (t, tag) in enumerate(recap):
    y = 1.7 + i * 0.98
    card(s, 0.6, y, 12.1, 0.82, GT if i % 2 == 0 else BT)
    num(s, 0.85, y + 0.15, 0.52, i + 1)
    tb(s, 1.6, y, 9.4, 0.82, [[(t, {'b': True})]], size=17, anchor='m')
    tb(s, 11.0, y, 1.5, 0.82, [[(tag, {'b': True, 'c': GREY})]], size=14, align='r', anchor='m')
notes(s, '[2 min] One sentence per set. Ask students to write the five lines in their own words.')
S['recap'] = s

s = new('CONTENT', 'CH 4  ›  The philosophy of energy efficiency', 'Five principles of energy-efficient design')
princ = [('Function first', 'Define what the product must achieve and its functional unit.'),
         ('Life cycle, not just use', 'Compare products over the whole life, for the same function.'),
         ('Measure, don’t assume', 'Use real data and divide by GOOD output.'),
         ('Optimise the system, not one number', 'Watch for burden shifting between stages.'),
         ('Prevent before you recover or recycle', 'Avoid the waste first; recycling still needs energy.')]
for i, (h, d) in enumerate(princ):
    y = 1.7 + i * 0.86
    num(s, 0.6, y + 0.08, 0.55, i + 1)
    tb(s, 1.35, y, 6.2, 0.8, [[(h, {'b': True, 'c': NAVY})], [(d, {'s': 14, 'c': INK})]], size=17, spacing=2)
card(s, 8.0, 1.7, 4.7, 4.15, NAVY, line=None)
tb(s, 8.3, 1.85, 4.1, 3.85, [[('THE ENGINEER’S ROLE', {'b': True, 'c': YELLOW, 's': 13})],
                             [('Engineers are designers and decision-makers, not only calculators.', {'b': True, 'c': WHITE})],
                             [('They justify why one design is more sustainable than another, with measurable technical evidence.', {'c': DIMTXT})]], size=18, spacing=12)
card(s, 8.0, 6.05, 4.7, 0.65, GT)
tb(s, 8.2, 6.05, 4.3, 0.65, [[('Linked to CO1 (evaluate, C5) and CO2 (create, C6)', {'b': True, 'c': DKGREEN})]], size=13, anchor='m')
notes(s, '[Bloom: C5–C6, 3 min] Close the philosophy loop opened at the start. These five principles guide Case Study 1 (CO1: evaluate) '
         'and the redesign project (CO2: create). Read the engineer’s role statement from the course note aloud.')
S['principles'] = s

# ---------------------------------------------------------------- order + sections
o = lambda n: ORIG[n - 1]
ORDER = [
 ('Opening', [o(1), o(2), S['map']]),
 ('The philosophy of energy efficiency', [S['p1'], S['p2'], S['p3'], S['p4']]),
 ('Set 1 · Why energy efficiency matters', [S['div1'], o(3), S['s1mistake'], o(4), o(5), o(6)]),
 ('Set 2 · Energy, power and efficiency', [S['div2'], S['s2ev'], o(8), S['s2eta'], S['s2loss'], o(10), S['s2think'], S['s2ans']]),
 ('Set 3 · Think life cycle, not just use', [S['div3'], S['s3lc'], S['s3opt'], S['s3calc'], S['s3fu'], S['s3carbon'], S['s3think'], S['s3ans']]),
 ('Set 4 · Design strategies that save energy', [S['div4'], o(7), S['s4four'], S['s4light'], o(11), o(12), S['s4mfg'], S['s4circ'], o(13), o(14)]),
 ('Set 5 · Energy in the workshop', [S['div5'], o(15), o(16), o(17), S['s5sec'], o(19), o(22), o(18), S['s5think'], S['s5ans']]),
 ('Set 6 · Case challenge: EV component', [S['div6'], S['s6opts'], S['s6a'], S['s6b'], S['s6c'], S['s6pay'], S['s6safe'], S['s6think'], S['s6ans'], S['recap'], S['principles']]),
 ('Extensions, practice and Case Study 1', [o(20), o(21), o(23), o(24), o(25), o(26), o(27), o(28), o(29), o(30), o(31)]),
]
sldIdLst = prs.slides._sldIdLst
by_slide = {}
for sid in list(sldIdLst):
    by_slide[prs.part.related_part(sid.rId).slide._element] = sid
wanted = [sl for _, group in ORDER for sl in group]
assert len(set(id(x) for x in wanted)) == len(wanted)
# drop original slide 9 (Malay EV slide, replaced by S['s2ev'])
drop = by_slide[o(9)._element]; prs.part.drop_rel(drop.rId); sldIdLst.remove(drop)
for sid in list(sldIdLst): sldIdLst.remove(sid)
for sl in wanted: sldIdLst.append(by_slide[sl._element])

# sections (PowerPoint 2010+ extension)
P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
pres = prs.part._element
ext_lst = pres.find(qn('p:extLst'))
if ext_lst is None:
    ext_lst = etree.SubElement(pres, qn('p:extLst'))
for e in list(ext_lst):
    if e.get('uri') == '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}': ext_lst.remove(e)
ext = etree.SubElement(ext_lst, qn('p:ext')); ext.set('uri', '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}')
secl = etree.SubElement(ext, f'{{{P14}}}sectionLst', nsmap={'p14': P14})
for title, group in ORDER:
    sec = etree.SubElement(secl, f'{{{P14}}}section'); sec.set('name', title); sec.set('id', '{' + str(uuid.uuid4()).upper() + '}')
    lst = etree.SubElement(sec, f'{{{P14}}}sldIdLst')
    for sl in group: etree.SubElement(lst, f'{{{P14}}}sldId').set('id', by_slide[sl._element].get('id'))
ext_lst.getparent().remove(ext_lst); pres.append(ext_lst)   # extLst must stay the last child

prs.core_properties.title = 'W6 Energy Efficiency and Resource Conservation · lecture deck matched to the 6 video sets'
prs.save(OUT)
print('saved', OUT, 'slides:', len(prs.slides))
