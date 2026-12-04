# Build "W9 Sustainable Prototyping and Wastewater", a lecture deck matched to the 5 Week 9 video sets.
# Same look as the Week 6 deck: it uses the finished W6 deck as the template (layouts, colours, fonts, logo),
# keeps only its cover (re-texted), and adds Week 8 slides, video dividers (YouTube + QR), think/answer pairs
# and a practice section (tutorial questions + practice problems with answers).
#   python3 build_w9_deck.py <w6_deck.pptx> <img_dir> <published.md> <out.pptx>
import sys, io, os, re, uuid, copy
import qrcode
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn

SRC, IMG, PUB, OUT = sys.argv[1:5]
prs = Presentation(SRC)
ORIG = list(prs.slides)
LAY = {l.name: l for l in prs.slide_layouts}

NAVY, INK, GREEN, DKGREEN, YELLOW, RED, BLUE = '14213D', '1F2937', '1E9E6A', '0F6B45', 'F2B705', 'E4572E', '2E4A7D'
GREY, BORDER, GT, BT, LT, YT, RT, TT = '6B7280', 'E5E7EB', 'E6F5EE', 'E8EEF7', 'F3F6FA', 'FFF6D6', 'FDECE7', 'E0F5F6'
GOLD, TEAL, DIMTXT, PILL, WHITE, DKRED = 'B8860B', '0E7C86', 'CFD8E6', '22325A', 'FFFFFF', 'B23A1E'
A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
SHADOW = (f'<a:effectLst xmlns:a="{A_NS}"><a:outerShdw blurRad="101600" dist="25400" '
          'dir="5400000" algn="bl" rotWithShape="0"><a:srgbClr val="000000"><a:alpha val="12000"/></a:srgbClr></a:outerShdw></a:effectLst>')
rgb = lambda h: RGBColor.from_string(h)

# ---------------------------------------------------------------- video links
PLAYLIST = 'https://www.youtube.com/playlist?list=PLQYr9wJQ0sCk'
pub = open(PUB, encoding='utf-8').read()
def vid(n):
    m = re.search(rf'^\| W9-{n} \|.*?https://youtu\.be/([A-Za-z0-9_-]{{11}})', pub, re.M)
    return f'https://youtu.be/{m.group(1)}' if m else None

# ---------------------------------------------------------------- footer text on the layouts: Week 6 -> Week 9
for lay in prs.slide_layouts:
    for sh in lay.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if 'Week 6' in r.text: r.text = r.text.replace('Week 6', 'Week 9')

# ---------------------------------------------------------------- helpers (same as the W6 deck)
NUM_SRC = {'CONTENT': next(s for s in ORIG if s.slide_layout.name == 'CONTENT' and any(
              sh.is_placeholder and sh.placeholder_format.type == 13 for sh in s.shapes)),
           'DARK': next(s for s in ORIG if s.slide_layout.name == 'DARK' and any(
              sh.is_placeholder and sh.placeholder_format.type == 13 for sh in s.shapes))}
NOTES_SRC = next(s for s in ORIG[1:] if s.has_notes_slide and s.notes_slide.notes_text_frame is not None)

def new(layout, kicker, title):
    s = prs.slides.add_slide(LAY[layout])
    k_idx, t_idx = (101, 102) if layout == 'CONTENT' else (102, 103)
    for ph in s.placeholders:
        idx = ph.placeholder_format.idx
        if idx in (k_idx, t_idx):
            ph.text_frame.text = kicker if idx == k_idx else title
            for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(ph.text_frame, side, 0)
    for sh in NUM_SRC[layout].shapes:
        if sh.is_placeholder and sh.placeholder_format.type == 13:
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    return s

def card(s, x, y, w, h, fill, line=BORDER, shadow=True, shape='round', name=None):
    kind = {'round': MSO_SHAPE.ROUNDED_RECTANGLE, 'rect': MSO_SHAPE.RECTANGLE, 'oval': MSO_SHAPE.OVAL,
            'chev': MSO_SHAPE.CHEVRON, 'arrow': MSO_SHAPE.RIGHT_ARROW, 'pent': MSO_SHAPE.PENTAGON}[shape]
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == 'round': sh.adjustments[0] = 0.05217
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    sp = sh._element.spPr
    for e in sp.findall(qn('a:effectLst')): sp.remove(e)
    sp.append(etree.fromstring(SHADOW if shadow else f'<a:effectLst xmlns:a="{A_NS}"/>'))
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
    bw, bh = (w - 2 * pad, h - 2 * pad) if frame else (w, h)
    r = min(bw / iw, bh / ih); pw, ph = iw * r, ih * r
    s.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))

def notes(s, text):
    ns = s.notes_slide
    if ns.notes_text_frame is None:
        tree = ns.shapes._spTree
        for sp in NOTES_SRC.notes_slide.shapes._spTree.iterchildren(qn('p:sp')):
            tree.append(copy.deepcopy(sp))
    tf = ns.notes_text_frame
    lines = text.split('\n')
    tf.text = lines[0]
    for ln in lines[1:]: tf.add_paragraph().text = ln

def qr_png(url):
    q = qrcode.QRCode(border=1, box_size=12); q.add_data(url); q.make(fit=True)
    b = io.BytesIO(); q.make_image(fill_color='#14213D', back_color='white').save(b, format='PNG'); b.seek(0)
    os.makedirs('/tmp/claude-0/qr', exist_ok=True)
    path = f'/tmp/claude-0/qr/{re.sub(r"[^A-Za-z0-9]", "", url)[-16:]}.png'
    open(path, 'wb').write(b.read()); return path

def rows(s, x, y, w, items, gap=0.72, d=0.52, size=16, fill=GREEN):
    for i, it in enumerate(items):
        yy = y + i * gap
        num(s, x, yy, d, i + 1, fill=fill)
        tb(s, x + d + 0.2, yy - 0.02, w - d - 0.2, gap - 0.04, [it], size=size, anchor='m')
    return y + len(items) * gap

def pill(s, x, y, text, w=None, fill=PILL, line=YELLOW, color=YELLOW, size=15):
    w = w or max(2.3, 0.12 * len(text) + 0.7)
    p = card(s, x, y, w, 0.5, fill, line=line, shadow=False); p.adjustments[0] = 0.5
    if line: p.line.width = Pt(1.5)
    tb(s, x, y, w, 0.5, [[(text, {'b': True})]], size=size, color=color, align='c', anchor='m')
    return w

def think(title, question_paras, badge, kicker, image=None, size=17, qw=None):
    s = new('DARK', kicker, title)
    card(s, 0.6, 1.75, 1.1, 1.1, YELLOW, line=None, shadow=False, shape='oval')
    tb(s, 0.6, 1.75, 1.1, 1.1, [[('?', {'b': True})]], size=54, color=NAVY, align='c', anchor='m')
    pill(s, 1.95, 2.05, badge)
    tb(s, 0.6, 3.1, qw or (6.9 if image else 12.0), 3.7, question_paras, size=size, color=DIMTXT, spacing=9)
    if image: pic(s, image, 7.9, 2.0, 4.8, 4.3, frame=WHITE)
    return s

def divider(n, title, url, dur, key, items, pending=False):
    s = new('DARK', f'VIDEO LECTURE  ·  SET {n} OF 5', f'Set {n} · {title}')
    tb(s, 0.6, 1.75, 6.9, 0.4, [[('In this set', {'b': True})]], size=16, color=YELLOW)
    tb(s, 0.6, 2.2, 6.9, 2.4, [[('•  ' + t, {})] for t in items], size=17, color=DIMTXT, spacing=8)
    card(s, 0.6, 4.75, 6.9, 1.55, PILL, line=None, shadow=False)
    tb(s, 0.85, 4.88, 6.4, 1.35, [[('KEY IDEA', {'b': True, 'c': YELLOW, 's': 13})], [(key, {'b': True, 'c': WHITE, 's': 17})]], spacing=6)
    card(s, 8.3, 1.7, 4.4, 4.6, WHITE, line=None)
    pic(s, qr_png(url), 9.25, 1.95, 2.5, 2.5)
    label = 'Week 8–9 playlist' if pending else 'Watch the video'
    short = url.replace('https://www.', '').replace('https://', '')
    tb(s, 8.45, 4.55, 4.1, 1.7, [[(label, {'b': True, 'c': NAVY, 's': 17})],
                                 [(short, {'c': BLUE, 's': 12 if pending else 14, 'link': url})],
                                 [(f'{dur} min  ·  unlisted on YouTube', {'c': GREY, 's': 13})]], align='c', spacing=5)
    notes(s, f'[Set {n} divider, 1 min] Scan the QR code or open {url} to watch Set {n} ({dur} min) before or after class.\n'
             f'Key idea: {key}')
    return s

def answer(n, title, kicker=None):
    return new('CONTENT', kicker or f'ANSWER  ·  SET {n}', title)

def tbl(s, x, y, widths, data, rowh=0.5, size=13, hdr=NAVY, bold_col0=True, hl_rows=(), hl=GT):
    t = s.shapes.add_table(len(data), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(rowh * len(data))).table
    for c, w in enumerate(widths): t.columns[c].width = Inches(w)
    for r in range(len(data)): t.rows[r].height = Inches(rowh)
    for r, row in enumerate(data):
        for c, v in enumerate(row):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.1); cell.margin_top = cell.margin_bottom = Inches(0.05)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            runs = [v] if isinstance(v, (str, tuple)) else v
            p = cell.text_frame.paragraphs[0]
            for rr in runs:
                text, o = (rr, {}) if isinstance(rr, str) else rr
                run = p.add_run(); run.text = text; f = run.font
                f.name = 'Arial'; f.size = Pt(o.get('s', size))
                f.bold = o.get('b', r == 0 or (c == 0 and bold_col0))
                f.color.rgb = rgb(o.get('c', WHITE if r == 0 else (NAVY if c == 0 and bold_col0 else INK)))
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(hdr if r == 0 else (hl if r in hl_rows else (WHITE if r % 2 else LT)))
    return t

def arrow(s, x1, y1, x2, y2, color=GREY, w=2.25, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if dash: c.line.dash_style = MSO_LINE.DASH
    c.line._get_or_add_ln().append(etree.fromstring(f'<a:tailEnd xmlns:a="{A_NS}" type="triangle" w="med" len="med"/>'))
    st = c._element.find(qn('p:style'))
    if st is not None: c._element.remove(st)
    return c

def line(s, x1, y1, x2, y2, color=GREY, w=2.25):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    st = c._element.find(qn('p:style'))
    if st is not None: c._element.remove(st)

def box(s, x, y, w, h, head, body, fill=GT, hc=DKGREEN, size=14, hsize=16, line_c=BORDER):
    card(s, x, y, w, h, fill, line=line_c)
    tb(s, x + 0.2, y + 0.15, w - 0.4, h - 0.3, [[(head, {'b': True, 'c': hc, 's': hsize})]] + body, size=size, spacing=5)

B = lambda t: (t, {'b': True})
S = {}

import glob, subprocess
FINAL = os.path.join(os.path.dirname(os.path.abspath(PUB)), 'final')
def dur(n):
    f = glob.glob(f'{FINAL}/W9-PW_Set{n}_*_1280x720.mp4')
    if not f: return '≈5'
    s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f[0]],
                             capture_output=True, text=True).stdout.strip())
    return f'{int(s // 60)}:{int(round(s % 60)):02d}'
D = {n: dur(n) for n in range(1, 6)}
U = {n: vid(n) for n in range(1, 6)}
def div(n, title, key, items):
    return divider(n, title, U[n] or PLAYLIST, D[n], key, items, pending=U[n] is None)
Y_ = lambda t: (t, {'b': True, 'c': YELLOW})
W_ = lambda t: (t, {'b': True, 'c': WHITE})
MK = lambda m: (f'  ({m} marks)', {'b': True, 'c': YELLOW})

# ================================================================ OPENING
cover = ORIG[0]
def set_text(sh, lines):
    paras = sh.text_frame.paragraphs
    for i, p in enumerate(paras):
        if i < len(lines):
            p.runs[0].text = lines[i]
            for r in p.runs[1:]: r._r.getparent().remove(r._r)
        else:
            p._p.getparent().remove(p._p)
for sh in list(cover.shapes):
    if sh.name in ('Image 0', 'Image 1'): sh._element.getparent().remove(sh._element)
    elif sh.name == 'Text 0': set_text(sh, ['MMJ46102 DESIGN FOR SUSTAINABILITY  ·  WEEK 9'])
    elif sh.name == 'Text 1': set_text(sh, ['Sustainable Prototyping and Wastewater'])
    elif sh.name == 'Text 2': set_text(sh, ['Chapter 5  ·  Lecture (Week 9), matched to five video sets',
                                            '§5.6 Prototyping · §5.7 Wastewater · §5.8 Treatment · §5.9–5.10 Reuse and water indicators · §5.11 Integrated case'])
pic(cover, 'v3_cnc_water.jpg', 7.75, 1.7, 5.0, 2.95, frame=WHITE)
tb(cover, 7.75, 4.8, 5.0, 0.4, [[('A design is only a claim until it is tested.', {'i': True})]], size=14, color=DIMTXT, align='c')
notes(cover, '[Opening, 1 min] Week 9 has two parts: how prototyping tests circular ideas before money is spent on tooling, '
             'and how factories manage, treat and reuse water. Each part of this deck matches one of the five Week 9 videos.')

s = new('CONTENT', 'CH 5  ›  Learning outcomes', 'What you will be able to do this week')
los = [('Compare', 'prototype types and methods, and choose the simplest one for a question', 'C4', BT),
       ('Explain', 'wastewater pollutants, Standard A and B, and the wastewater hierarchy', 'C2', BT),
       ('Evaluate', 'treatment and reuse options, including their energy, sludge and brine', 'C5', YT),
       ('Calculate', 'water reuse rate, freshwater reduction and prototype indicators', 'C3', GT)]
for i, (v, d_, lvl, f) in enumerate(los):
    y = 1.75 + i * 1.18
    num(s, 0.6, y, 0.75, i + 1, fill=GT, color=DKGREEN, size=20)
    tb(s, 1.6, y - 0.05, 6.9, 0.85, [[(v, {'b': True, 'c': NAVY, 's': 19}), ('   ' + d_, {'s': 15})]], anchor='m')
    lp = card(s, 8.65, y + 0.15, 0.9, 0.45, f, line=None, shadow=False); lp.adjustments[0] = 0.5
    tb(s, 8.65, y + 0.15, 0.9, 0.45, [[B(lvl)]], size=13, color=NAVY, align='c', anchor='m')
card(s, 9.95, 1.7, 2.75, 4.95, NAVY, line=None)
tb(s, 10.15, 1.9, 2.4, 4.6, [[('LINKED TO', {'b': True, 'c': YELLOW, 's': 12})], [('CO1 · CO2', {'b': True, 'c': WHITE, 's': 20})],
                             [('Evaluate prototyping and wastewater options, and support claims with indicators', {'c': DIMTXT, 's': 12})],
                             [('', {'s': 6})], [('PRACTISED IN', {'b': True, 'c': YELLOW, 's': 12})],
                             [('•  A Pause & Try in every video', {'c': WHITE, 's': 12})],
                             [('•  Tutorial questions and practice problems at the end of this deck', {'c': WHITE, 's': 12})]], spacing=6)
notes(s, '[Learning outcomes, 2 min] Compare (C4), explain (C2), evaluate (C5) and calculate (C3). Week 9 closes Chapter 5; '
         'Weeks 10–11 add life cycle assessment.')
S['lo'] = s

s = new('CONTENT', 'CH 5  ›  Lecture map', 'Five short videos, then practice')
sets = [('Prototyping: Test Before You Build', 'Five types, five methods, the audit', D[1], GT),
        ('Industrial Wastewater & the Rules', 'Pollutants, BOD/COD, Standard A/B, hierarchy', D[2], BT),
        ('Wastewater Treatment Technologies', 'Treatment train, six stages, POME', D[3], YT),
        ('Water Reuse & Measuring Water', 'Fit-for-purpose, ZLD/MLD, two indicators', D[4], GT),
        ('Integrated Case: Redesign an Enclosure', 'Weeks 8 + 9 in one case, four tasks', D[5], BT),
        ('Practice', 'How to answer well + 7 questions with answers', '', RT)]
card(s, 0.6, 1.65, 12.1, 0.75, NAVY, line=None)
tb(s, 0.85, 1.65, 11.6, 0.75, [[('Main question:  ', {'b': True, 'c': YELLOW}),
                                ('how do we test circular designs, and how do we manage and reuse factory water?', {'b': True, 'c': WHITE})]], size=16, anchor='m')
for i, (t, d_, du, f) in enumerate(sets):
    x, y = 0.6 + (i % 3) * 4.1, 2.65 + (i // 3) * 2.05
    card(s, x, y, 3.9, 1.85, f)
    num(s, x + 0.2, y + 0.2, 0.55, i + 1 if i < 5 else '✎', fill=NAVY, size=17)
    tb(s, x + 0.9, y + 0.18, 2.85, 0.65, [[(t, {'b': True, 'c': NAVY})]], size=15, anchor='m')
    tb(s, x + 0.2, y + 0.95, 3.5, 0.5, d_, size=14, color=INK)
    tb(s, x + 0.2, y + 1.42, 3.5, 0.3, [[(f'▶  Video {du} min' if du else '✎  Tutorial and practice', {'b': True, 'c': DKGREEN if du else DKRED})]], size=13)
notes(s, '[Overview, 2 min] Part A (Set 1): prototyping. Part B (Sets 2–4): water. Set 5 joins Weeks 8 and 9 in one integrated case.')
S['map'] = s

# ================================================================ SET 1 · PROTOTYPING
S['div1'] = div(1, 'Prototyping: Test Before You Build', 'Simulate first. Then build the simplest prototype that answers your question.',
                ['Why prototype: a test bench for repair and disassembly', 'Five types of prototype (Table 5.4)',
                 'Five methods and their footprint (Figure 5.6, Table 5.5)', 'The prototyping process and the circularity audit', 'Case: a circular kitchen'])

s = new('CONTENT', 'CH 5  ›  5.6.1 Why prototype?', 'A prototype is a test bench')
tb(s, 0.6, 1.65, 7.4, 0.4, [[('In circular design, a prototype also answers…', {'b': True, 'c': NAVY})]], size=16)
for i, (h, d_) in enumerate([('Open it?', 'Can it be opened without breaking it?'), ('Replace it?', 'Can the worn part be replaced quickly?'),
                             ('Separate it?', 'Can the materials be separated?'), ('Scrap?', 'How much scrap does the process create?')]):
    x, y = 0.6 + (i % 2) * 3.75, 2.15 + (i // 2) * 1.55
    box(s, x, y, 3.6, 1.4, h, [[(d_, {})]], fill=GT if i % 3 == 0 else BT, hc=DKGREEN if i % 3 == 0 else BLUE, size=15, hsize=17)
card(s, 8.3, 1.65, 4.4, 2.35, GT)
tb(s, 8.55, 1.8, 3.9, 2.1, [[('CHEAP', {'b': True, 'c': DKGREEN, 's': 14})], [('Find the problem at the ', {}), ('prototype', {'b': True}), (' stage.', {})]], size=17, spacing=6, anchor='m')
card(s, 8.3, 4.15, 4.4, 2.35, RT)
tb(s, 8.55, 4.3, 3.9, 2.1, [[('VERY EXPENSIVE', {'b': True, 'c': DKRED, 's': 14})], [('Find it after the factory has bought ', {}), ('production moulds', {'b': True}), ('.', {})]], size=17, spacing=6, anchor='m')
card(s, 0.6, 5.35, 7.35, 1.3, YT)
tb(s, 0.85, 5.4, 6.9, 1.2, [[('But: ', {'b': True, 'c': GOLD}), ('prototyping also uses materials and energy. Ten metal prototypes, when one simulation could have found the problem, is itself a waste.', {})]], size=14, anchor='m')
notes(s, '[Bloom: C2, 3 min] Traditional prototypes check appearance and fit. Circular prototypes also test opening, replacing, separating and scrap.')
S['s1why'] = s

s = new('CONTENT', 'CH 5  ›  5.6.2 Five types of prototype', 'Table 5.4  Five types of prototype')
tbl(s, 0.6, 1.6, [2.3, 3.3, 3.0, 3.5], [
    ['Type', 'Question it answers', 'Typical methods', 'Example'],
    ['Concept', 'What does the idea look like? Is the layout sensible?', 'Sketches, cardboard or foam, simple CAD', 'Cardboard enclosure to check panel access'],
    ['Form-and-fit', 'Do the parts fit? Can a hand or tool reach the screws?', '3D-printed parts, laser-cut sheets, mock assemblies', '3D-printed bracket to check sensor alignment'],
    ['Functional', 'Does the mechanism work?', 'CNC parts, test rigs, working assemblies', 'Pump housing tested for leaks and flow'],
    ['Engineering', 'Is it strong, durable and safe enough?', 'Production-grade materials and processes', 'Testing fatigue, vibration and wear'],
    ['Pre-production', 'Can we make it reliably, at the right cost, with little waste?', 'Small batch on the planned production route', 'Short run of redesigned aluminium brackets']], rowh=0.8, size=13)
notes(s, '[Bloom: C2–C4, 4 min] Each type answers a different question. The most common mistake is building an engineering prototype '
         'when a cardboard model would answer the question.')
S['s1types'] = s

s = new('CONTENT', 'CH 5  ›  5.6.3 Prototyping methods and their footprint', 'Five methods: each has a footprint')
pic(s, 'proto_methods.jpg', 0.6, 1.6, 5.3, 3.1, frame=WHITE)
tb(s, 0.6, 4.75, 5.3, 0.5, [[('Figure 5.6: simulation, 3D printing, laser cutting, CNC machining, silicone rapid tooling. Illustrative image (AI-generated).', {'i': True, 'c': GREY})]], size=11)
tbl(s, 6.15, 1.6, [2.05, 1.5, 1.45, 1.55], [
    ['Method', 'Material waste', 'Energy per part', 'Real material?'],
    ['Simulation (CAE/FEA)', '●●●  none', '●●●  very low', '●○○  virtual'],
    ['3D printing', '●●○  low', '●○○–●●○', '●○○–●●○'],
    ['Laser cutting', '●●○  skeleton', '●●●  fast', '●●○  real metal'],
    ['CNC machining', '●○○  chips', '●●○  moderate', '●●●  real alloy'],
    ['Silicone tooling', '●●○  moderate', '●●○  moderate', '●●○  close']], rowh=0.55, size=12)
tb(s, 6.15, 4.95, 6.55, 0.3, [[('Table 5.5 (indicative only; ●●● = best)', {'i': True, 'c': GREY})]], size=11)
card(s, 0.6, 5.4, 12.1, 1.25, NAVY, line=None)
tb(s, 0.9, 5.45, 11.5, 1.15, [[('Best use:  ', {'b': True, 'c': YELLOW}), ('simulation to screen options early · 3D printing for shape and snap-fits · laser cutting for flat panels · '
                                                       'CNC for strong, accurate parts · silicone tooling for tens to hundreds of parts before steel moulds', {'c': WHITE})]], size=14, anchor='m')
notes(s, '[Bloom: C4, 4 min] There is no single greenest method: material waste, energy and how close the material is to the final part all matter.')
S['s1meth'] = s

s = new('CONTENT', 'CH 5  ›  What does the research say?', 'Machine use often matters more than the method')
for i, (h, d_, f, c) in enumerate([('Faludi et al. (2015)', 'Compared 3D printing with CNC. The biggest factor was often how well the machine was used: an idle machine left on wastes a lot of energy. A fully used CNC: chips became its main impact.', BT, BLUE),
                                    ('Mecheter et al. (2023)', 'For metal parts, electricity was the main impact for both metal 3D printing and CNC. Metal 3D printing pays off mainly for very complex shapes.', GT, DKGREEN)]):
    box(s, 0.6 + i * 6.15, 1.65, 5.95, 2.3, h, [[(d_, {})]], fill=f, hc=c, size=15)
card(s, 0.6, 4.2, 12.1, 2.45, RT)
tb(s, 0.9, 4.3, 11.5, 2.25, [[('COMMON MISTAKE:  “3D printing is always the greenest option”', {'b': True, 'c': DKRED, 's': 16})],
    [('It uses less material, but it can be slow and energy-hungry, failed prints are rarely recycled, and plastic prototypes may behave differently from the final part.', {})],
    [('Do instead: ', {'b': True}), ('share machines, print several parts in one run, and simulate first.', {})]], size=15, spacing=8)
notes(s, '[Bloom: C4–C5, 3 min] Ask: "Is 3D printing greener than CNC?" The right answer is "it depends": on the question, material, number of parts and machine use.')
S['s1res'] = s

s = new('CONTENT', 'CH 5  ›  5.6.4 Process and circularity audit', 'Plan the tests first, then audit the prototype')
tb(s, 0.6, 1.6, 5.9, 0.4, [[('The prototyping process', {'b': True, 'c': NAVY})]], size=16)
rows(s, 0.6, 2.05, 5.9, [[B('Define'), (' requirements and key questions', {})], [B('Choose'), (' prototype type and method', {})],
                         [B('Prepare CAD'), (', then make it', {})], [B('Test'), (' function, fit, safety, performance', {})],
                         [B('Audit'), (' circularity (right)', {})], [B('Record, compare, improve'), (', repeat', {})]], gap=0.68, d=0.46, size=14)
card(s, 6.8, 1.6, 5.9, 5.05, NAVY, line=None)
tb(s, 7.05, 1.75, 5.4, 4.8, [[('CIRCULARITY AUDIT  ·  stopwatch + hand tools', {'b': True, 'c': YELLOW, 's': 13})],
    [('1  ', {'b': True, 'c': YELLOW}), ('Opened without breaking clips or housing?', {'c': WHITE})],
    [('2  ', {'b': True, 'c': YELLOW}), ('First-wearing part replaced in minutes, with common tools?', {'c': WHITE})],
    [('3  ', {'b': True, 'c': YELLOW}), ('Materials separated cleanly, without shredding?', {'c': WHITE})],
    [('4  ', {'b': True, 'c': YELLOW}), ('Materials marked and right for local recycling?', {'c': WHITE})],
    [('5  ', {'b': True, 'c': YELLOW}), ('Can it be upgraded, refurbished or remanufactured?', {'c': WHITE})],
    [('6  ', {'b': True, 'c': YELLOW}), ('Too much scrap or energy to make it? Could we have simulated first?', {'c': WHITE})]], size=15, spacing=9)
notes(s, '[Bloom: C3, 4 min] A prototype that looks good but answers no question is wasted. Demo: take apart a product with a stopwatch.')
S['s1aud'] = s

s = new('CONTENT', 'CH 5  ›  Case Study 5.2', 'Prototyping a circular kitchen (Dokter et al., 2023)')
box(s, 0.6, 1.65, 5.95, 2.55, 'What happened', [[('University teams in Sweden and the Netherlands worked with kitchen makers for four years. Building prototypes '
     'with users and suppliers made circular ideas real, improved teamwork and helped build a circular supply chain.', {})]], fill=GT, size=15)
box(s, 6.75, 1.65, 5.95, 2.55, 'The warning: prototype fixation', [[('If a team falls in love with its first prototype, it keeps improving that one idea instead of exploring better ones. '
     'Use prototypes to learn, not just to prove the first idea works.', {})]], fill=RT, hc=DKRED, size=15)
card(s, 0.6, 4.45, 12.1, 2.2, NAVY, line=None)
tb(s, 0.9, 4.55, 11.5, 2.0, [[('PROTOTYPE INDICATORS', {'b': True, 'c': YELLOW, 's': 13})],
    [('dimensional accuracy · number of parts · assembly time · ', {'c': WHITE}), ('disassembly time (Eq. 5.4)', {'b': True, 'c': YELLOW}),
     (' · % parts repairable or replaceable · material use · energy per prototype · cost · waste generated', {'c': WHITE})]], size=16, spacing=8, anchor='m')
notes(s, '[Bloom: C4, 3 min] Ask: "Have you ever kept fixing one design because you had already built it?" That is prototype fixation.')
S['s1case'] = s

S['s1think'] = think('Pause & Try 9.1: which prototype?', [
    [('Your team wants to check whether a technician’s ', {}), ('hand and screwdriver', {'b': True, 'c': YELLOW}), (' can reach all the screws on a new service cover.', {})],
    [('1.  ', {'b': True, 'c': YELLOW}), ('Which type of prototype from Table 5.4 is the simplest choice?', {})],
    [('2.  ', {'b': True, 'c': YELLOW}), ('Which method would you use?', {})]], '⏱  2 min', 'PAUSE & TRY 9.1  ·  SET 1', image='proto_methods.jpg', size=18)
s = answer(1, 'Answer: a form-and-fit prototype')
box(s, 0.6, 1.65, 5.95, 2.3, '1 · Type: form-and-fit', [[('The question is about reach and fit, not strength.', {})]], fill=GT, size=16, hsize=18)
box(s, 6.75, 1.65, 5.95, 2.3, '2 · Method: 3D print or cardboard', [[('A 3D-printed or cardboard mock-up of the cover and screw positions: quick and cheap.', {})]], fill=BT, hc=BLUE, size=16, hsize=18)
card(s, 0.6, 4.2, 12.1, 1.3, RT)
tb(s, 0.9, 4.2, 11.5, 1.3, [[('Over-kill: ', {'b': True, 'c': DKRED}), ('a CNC-machined metal cover would answer the same question, with more energy, scrap and time.', {})]], size=15, anchor='m')
card(s, 0.6, 5.7, 12.1, 0.95, NAVY, line=None)
tb(s, 0.9, 5.7, 11.5, 0.95, [[('KEY POINT  ', {'b': True, 'c': YELLOW}), ('Simulate first. Then build the simplest prototype that answers your question.', {'b': True, 'c': WHITE})]], size=17, anchor='m')
notes(s, '[Answer, 2 min] Strength is not the question here, so an engineering prototype is not needed yet.')
S['s1ans'] = s

# ================================================================ SET 2 · WASTEWATER AND THE RULES
S['div2'] = div(2, 'Industrial Wastewater & the Rules', 'Clear is not the same as clean. Good wastewater management starts at the top of the hierarchy.',
                ['Where factories use water, and what each process adds', 'Five words to measure pollution', 'The rules: Industrial Effluent Regulations 2009, Standard A and B',
                 'The wastewater hierarchy: start at the top'])

s = new('CONTENT', 'CH 5  ›  5.7 Industrial wastewater: why it matters', 'Table 5.6  What each process adds to the water')
tbl(s, 0.6, 1.65, [4.0, 4.4], [
    ['Process', 'Typical pollutants'],
    ['CNC machining and metal cutting', 'Cutting oil emulsions, metal fines, suspended solids'],
    ['Electroplating and metal finishing', 'Dissolved heavy metals (Ni, Cu, Cr, Zn), acids, alkalis'],
    ['Cleaning and degreasing', 'Detergents, solvents, oil and grease'],
    ['Textile dyeing', 'Dyes, salts, high colour and organic load'],
    ['Food and palm oil processing', 'Very high organic load, oil, suspended solids'],
    ['Cooling towers and boilers', 'Dissolved salts, treatment chemicals, warm water']], rowh=0.68, size=14)
card(s, 9.3, 1.65, 3.4, 4.75, RT)
tb(s, 9.5, 1.8, 3.0, 4.5, [[('IF RELEASED UNTREATED', {'b': True, 'c': DKRED, 's': 13})],
    [('•  kills aquatic life', {})], [('•  pollutes drinking water sources', {})], [('•  damages soil and groundwater', {})],
    [('•  heavy fines and legal action', {'b': True})]], size=15, spacing=10, anchor='m')
notes(s, '[Bloom: C2, 3 min] Ask students which of these processes they saw during industrial visits or internships.')
S['s2proc'] = s

s = new('CONTENT', 'CH 5  ›  Key terms', 'Five words to measure water pollution')
kt = [('BOD', 'Biochemical Oxygen Demand', 'Oxygen bacteria need to break down organic matter. High BOD = less oxygen for fish.', GT, DKGREEN),
      ('COD', 'Chemical Oxygen Demand', 'Oxygen needed to oxidise all organic matter chemically. Usually higher than BOD.', BT, BLUE),
      ('TSS', 'Total Suspended Solids', 'Small solid particles floating in the water.', YT, GOLD),
      ('pH', 'Acidic or alkaline?', 'Neutral is 7.', LT, NAVY),
      ('Heavy metals', 'Cr, Ni, Pb, Hg …', 'Toxic metals that build up in living things.', RT, DKRED)]
for i, (k, sub, d_, f, c) in enumerate(kt):
    x, y = 0.6 + (i % 3) * 4.1, 1.65 + (i // 3) * 2.3
    card(s, x, y, 3.9, 2.1, f)
    tb(s, x + 0.2, y + 0.12, 3.5, 1.9, [[(k, {'b': True, 'c': c, 's': 24})], [(sub, {'b': True, 'c': NAVY, 's': 13})], [(d_, {'s': 13})]], spacing=4)
card(s, 8.8, 3.95, 3.9, 2.1, NAVY, line=None)
tb(s, 9.0, 4.05, 3.5, 1.9, [[('COMMON MISTAKE', {'b': True, 'c': YELLOW, 's': 12})], [('“Clear water is clean water.”', {'b': True, 'c': WHITE, 's': 15})],
                            [('Dissolved metals and organic matter are often invisible. Test, don’t look.', {'c': DIMTXT, 's': 13})]], spacing=4, anchor='m')
notes(s, '[Bloom: C1–C2, 3 min] These five words appear in every discharge permit. COD ≥ BOD because chemical oxidation breaks down more.')
S['s2terms'] = s

s = new('CONTENT', 'CH 5  ›  5.7.1 The rules in Malaysia', 'Effluent rules: Standard A and B')
card(s, 0.6, 1.65, 5.6, 2.6, NAVY, line=None)
tb(s, 0.85, 1.8, 5.1, 2.3, [[('THE LAW', {'b': True, 'c': YELLOW, 's': 13})],
    [('Environmental Quality (Industrial Effluent) Regulations 2009', {'b': True, 'c': WHITE}), (' [P.U.(A) 434/2009], enforced by the ', {'c': DIMTXT}),
     ('Department of Environment (DOE)', {'b': True, 'c': WHITE}), ('.', {'c': DIMTXT})]], size=16, spacing=8, anchor='m')
box(s, 0.6, 4.45, 2.7, 2.2, 'Standard A', [[('Upstream of a drinking water intake. ', {}), ('Stricter.', {'b': True})]], fill=RT, hc=DKRED, size=14, hsize=18)
box(s, 3.5, 4.45, 2.7, 2.2, 'Standard B', [[('Other inland waters.', {})]], fill=BT, hc=BLUE, size=14, hsize=18)
tbl(s, 6.5, 1.65, [2.8, 1.7, 1.7], [
    ['Parameter', 'Standard A', 'Standard B'],
    ['Temperature (°C)', '40', '40'],
    ['pH', '6.0 – 9.0', '5.5 – 9.0'],
    ['BOD at 20 °C (mg/L)', '20', '50'],
    ['Suspended solids (mg/L)', '50', '100']], rowh=0.65, size=15)
tb(s, 6.5, 5.05, 6.2, 1.5, [[('Table 5.7: selected limits from the Fifth Schedule. The full schedule also limits heavy metals, oil and grease, COD and others. '
                              'Always check the latest gazetted version.', {'i': True, 'c': GREY})]], size=12)
notes(s, '[Bloom: C2–C3, 4 min] Standard A applies upstream of drinking water intakes (listed catchments), so it is stricter.')
S['s2rules'] = s

s = new('CONTENT', 'CH 5  ›  5.7.2 The wastewater hierarchy', 'Start at the top, not with a treatment plant')
pic(s, 'f4.png', 0.6, 1.6, 7.6, 4.5, frame=WHITE)
card(s, 8.5, 1.6, 4.2, 2.6, GT)
tb(s, 8.75, 1.75, 3.7, 2.3, [[('THE RULE', {'b': True, 'c': DKGREEN, 's': 13})],
    [('Only move down a step when you have done what you can at the higher step.', {'b': True})]], size=16, spacing=6, anchor='m')
card(s, 8.5, 4.4, 4.2, 2.25, YT)
tb(s, 8.75, 4.5, 3.7, 2.05, [[('OFTEN FORGOTTEN: STEP 3', {'b': True, 'c': GOLD, 's': 13})],
    [('Separate the streams. A light rinse is easy to reuse. Mix it with a strong bath, and all of it becomes hard to treat.', {})]], size=14, spacing=6, anchor='m')
tb(s, 0.6, 6.2, 7.6, 0.4, [[('Figure 5.7: prevent → reduce → separate → treat → reuse → recover → discharge responsibly', {'i': True, 'c': GREY})]], size=12)
notes(s, '[Bloom: C2–C4, 4 min] Walk down the seven steps with a factory example for each. Treatment is step 4, not step 1.')
S['s2hier'] = s

S['s2think'] = think('Does this sample meet Standard A or B?', [
    [('A factory effluent sample shows:', {'b': True, 'c': WHITE})],
    [('pH ', {}), Y_('6.5'), ('   ·   BOD ', {}), Y_('35 mg/L'), ('   ·   Suspended solids ', {}), Y_('60 mg/L'), ('   ·   ', {}), Y_('38 °C')],
    [('A.  ', {'b': True, 'c': YELLOW}), ('Does it meet Standard A?', {})],
    [('B.  ', {'b': True, 'c': YELLOW}), ('Does it meet Standard B?', {})],
    [('Use Table 5.7. Name the parameter that decides each answer.', {'i': True})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 2', size=18)
s = answer(2, 'Answer: Standard A no, Standard B yes')
tbl(s, 0.6, 1.65, [3.0, 2.0, 2.9, 2.9], [
    ['Parameter', 'Sample', 'Standard A', 'Standard B'],
    ['pH', '6.5', '6.0–9.0  ✓', '5.5–9.0  ✓'],
    ['BOD (mg/L)', '35', [('20  ✗', {'b': True, 'c': DKRED})], '50  ✓'],
    ['Suspended solids (mg/L)', '60', [('50  ✗', {'b': True, 'c': DKRED})], '100  ✓'],
    ['Temperature (°C)', '38', '40  ✓', '40  ✓']], rowh=0.65, size=15)
card(s, 0.6, 5.1, 12.1, 1.55, GT)
tb(s, 0.9, 5.15, 11.5, 1.45, [[('Meaning: ', {'b': True, 'c': DKGREEN}), ('this factory may discharge to ordinary inland waters, but not upstream of a drinking water intake. '
                                                                'To reach Standard A, it must lower BOD and suspended solids, starting from the top of the hierarchy.', {})]], size=15, anchor='m')
notes(s, '[Answer, 2 min] One failing parameter is enough to fail a standard.')
S['s2ans'] = s

# ================================================================ SET 3 · TREATMENT
S['div3'] = div(3, 'Wastewater Treatment Technologies', 'No single technology removes everything: combine stages into a treatment train.',
                ['A closed loop in a CNC workshop (Figure 5.8)', 'Six types of treatment and their limits (Table 5.8)', 'The order matters',
                 'Malaysia spotlight: POME to electricity'])

s = new('CONTENT', 'CH 5  ›  5.8 Treatment technologies', 'A closed-loop water system in a CNC workshop')
pic(s, 'v3_cnc_water.jpg', 0.6, 1.6, 6.9, 3.95, frame=WHITE)
tb(s, 0.6, 5.6, 6.9, 0.5, [[('Figure 5.8: closed-loop water system. Illustrative image (AI-generated).', {'i': True, 'c': GREY})]], size=11)
rows(s, 7.8, 1.7, 4.9, [[B('Tank 1: '), ('skim floating oil; coagulate metals so they settle', {})],
                        [B('Aerated tank: '), ('bacteria eat the organic matter', {})],
                        [B('UF membranes: '), ('block bacteria and very fine particles', {})],
                        [B('Return: '), ('clean water piped back to the machines', {})]], gap=1.05, d=0.5, size=14)
card(s, 0.6, 6.0, 12.1, 0.65, YT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('Treatment train: ', {'b': True, 'c': GOLD}), ('each stage removes a different type of pollutant.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C2, 3 min] Follow one litre of used cutting fluid through the loop.')
S['s3loop'] = s

s = new('CONTENT', 'CH 5  ›  Table 5.8', 'Six treatment stages and their limits')
tbl(s, 0.6, 1.6, [2.0, 3.7, 3.0, 3.4], [
    ['Stage', 'How it works', 'Removes', 'Limitations'],
    ['Physical', 'Screens, settling tanks, oil–water separators, filters', 'Large solids, grit, free oil', 'Cannot remove dissolved chemicals'],
    ['Chemical', 'pH adjustment, coagulation, flocculation, precipitation', 'Dissolved metals, fine particles, emulsions', 'Uses chemicals; makes sludge'],
    ['Biological', 'Bacteria break down organics (activated sludge, anaerobic)', 'Organic matter (BOD, COD), nutrients', 'Killed by toxic metals or extreme pH'],
    ['Membrane', 'MF, UF, NF, reverse osmosis (RO)', 'Fine particles, bacteria; RO: salts', 'Energy, fouling, cleaning, brine'],
    ['Advanced oxidation', 'Ozone or UV with hydrogen peroxide', 'Hard-to-break chemicals (some dyes)', 'High energy and chemical cost'],
    ['Constructed wetland', 'Plants, soil and microbes', 'Organics, nutrients (suitable streams)', 'Needs land; slow; not for toxic streams']], rowh=0.72, size=13)
notes(s, '[Bloom: C2–C4, 5 min] Every stage has a limit and a side effect: sludge, brine or energy.')
S['s3tab'] = s

s = new('CONTENT', 'CH 5  ›  The treatment train', 'The order matters')
for i, (h, d_, f) in enumerate([('PHYSICAL', 'protect later stages', BT), ('CHEMICAL', 'metals out first', BT), ('BIOLOGICAL', 'organics', GT), ('MEMBRANES', 'polish for reuse', YT)]):
    card(s, 0.6 + i * 3.05, 1.7, 3.0, 1.1, f, line=None, shadow=False, shape='chev' if i else 'pent')
    tb(s, 0.6 + i * 3.05 + 0.35, 1.7, 2.3, 1.1, [[B(h)], [(d_, {'s': 12})]], size=15, color=NAVY, align='c', anchor='m', spacing=0)
box(s, 0.6, 3.1, 5.95, 2.0, 'Why this order?', [[('Remove oil and grit first so they do not clog membranes. Remove toxic metals before the biological tank, '
                                                  'or they kill the bacteria. Membranes last, to polish the water.', {})]], fill=GT, size=14)
box(s, 6.75, 3.1, 5.95, 2.0, 'Common mistake: “more treatment is always better”', [[('Every stage costs energy or chemicals, and makes sludge or brine. '
                                                  'Treat only as far as the next use needs (Set 4).', {})]], fill=RT, hc=DKRED, size=14)
card(s, 0.6, 5.35, 12.1, 1.3, NAVY, line=None)
tb(s, 0.9, 5.4, 11.5, 1.2, [[('Engineer’s question: ', {'b': True, 'c': YELLOW}), ('which stage removes THIS pollutant, and what does that stage leave behind?', {'b': True, 'c': WHITE})]], size=17, anchor='m')
notes(s, '[Bloom: C4, 3 min] Ask: "What happens if the biological tank comes before chemical treatment in an electroplating plant?"')
S['s3order'] = s

s = new('CONTENT', 'CH 5  ›  Malaysia spotlight', 'Palm oil mill effluent (POME) to electricity')
card(s, 0.6, 1.65, 3.6, 3.6, NAVY, line=None)
tb(s, 0.6, 1.8, 3.6, 3.3, [[('≈1.9 MW', {'b': True, 'c': YELLOW, 's': 44})], [('electricity a typical Malaysian mill could export', {'c': WHITE, 's': 14})],
                           [('published estimates', {'i': True, 'c': DIMTXT, 's': 11})]], align='c', anchor='m', spacing=6)
rows(s, 4.5, 1.75, 8.2, [[B('Very high organic load'), (' in POME', {})], [B('Ponds without oxygen'), (' (anaerobic): bacteria release biogas, mostly methane', {})],
                         [B('Cover and capture'), (' the biogas → electricity or heat', {})], [B('Only about 7–12%'), (' of mills (Malaysia and Indonesia) capture it today', {})]], gap=0.85, d=0.5, size=15)
card(s, 0.6, 5.5, 12.1, 1.15, GT)
tb(s, 0.9, 5.5, 11.5, 1.15, [[('Where it sits: ', {'b': True, 'c': DKGREEN}), ('step 6 of the hierarchy, recover resources. A waste stream becomes an energy source, and methane (a strong greenhouse gas) is not released.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C2–C4, 3 min] Capturing biogas at all mills could cut emissions by millions of tonnes of CO₂e per year.')
S['s3pome'] = s

S['s3think'] = think('Match each problem to the best treatment stage', [
    [('Choose: physical · chemical · biological · reverse osmosis', {'c': WHITE, 'b': True})],
    [('A   ', {'b': True, 'c': YELLOW}), ('Floating oil on a coolant sump', {})],
    [('B   ', {'b': True, 'c': YELLOW}), ('Dissolved nickel in a plating rinse', {})],
    [('C   ', {'b': True, 'c': YELLOW}), ('High BOD from a food factory', {})],
    [('D   ', {'b': True, 'c': YELLOW}), ('Salty water for boiler reuse', {})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 3', image='v3_cnc_water.jpg')
s = answer(3, 'Answer: physical, chemical, biological, RO')
tbl(s, 0.6, 1.65, [0.7, 3.6, 2.4, 5.4], [
    ['', 'Problem', 'Stage', 'Why'],
    ['A', 'Floating oil on a coolant sump', 'Physical', 'Oil–water separator or skimmer: free oil floats'],
    ['B', 'Dissolved nickel in a plating rinse', 'Chemical', 'pH adjustment and precipitation make the metal settle'],
    ['C', 'High BOD from a food factory', 'Biological', 'Bacteria break down organic matter'],
    ['D', 'Salty water for boiler reuse', 'Reverse osmosis', 'Only RO removes dissolved salts (energy + brine)']], rowh=0.75, size=15)
card(s, 0.6, 5.65, 12.1, 1.0, YT, shadow=False)
tb(s, 0.9, 5.65, 11.5, 1.0, [[('Tip: ', {'b': True, 'c': GOLD}), ('name the stage AND its side effect: chemical makes sludge, RO makes brine and uses energy.', {})]], size=15, anchor='m')
notes(s, '[Answer, 2 min] Ask for one limitation of each answer: this is exactly what Tutorial Question 9.1 asks.')
S['s3ans'] = s

# ================================================================ SET 4 · REUSE AND MEASURING WATER
S['div4'] = div(4, 'Water Reuse & Measuring Water', 'Clean water only as much as its next use needs. Saving water can cost energy.',
                ['Fit-for-purpose reuse (Figure 5.9)', 'Closed loops: ZLD vs MLD', 'Malaysia and Europe: reclaimed water cases',
                 'Two water indicators and Worked Example 5.2'])

s = new('CONTENT', 'CH 5  ›  5.9.1 Fit-for-purpose reuse', 'Clean water only as much as needed')
pic(s, 'f5.png', 0.6, 1.6, 8.2, 4.0, frame=WHITE)
for i, (h, d_, f, c) in enumerate([('Lower quality is fine', 'floor washing, toilet flushing, landscape', GT, DKGREEN),
                                    ('Medium quality', 'cooling tower, coolant make-up', BT, BLUE),
                                    ('High purity needed', 'boiler feed, final product rinse', RT, DKRED)]):
    box(s, 9.05, 1.6 + i * 1.37, 3.65, 1.25, h, [[(d_, {})]], fill=f, hc=c, size=13, hsize=15)
card(s, 0.6, 5.85, 12.1, 0.8, NAVY, line=None)
tb(s, 0.9, 5.85, 11.5, 0.8, [[('Every extra treatment step costs ', {'c': WHITE}), ('energy, chemicals and money', {'b': True, 'c': YELLOW}), ('.', {'c': WHITE})]], size=17, anchor='m')
notes(s, '[Bloom: C2–C4, 3 min] Hook from the video: would you wash the factory floor with bottled drinking water? Of course not.')
S['s4fit'] = s

s = new('CONTENT', 'CH 5  ›  5.9.2 Closed loops', 'Closed loops are rarely 100%')
rows(s, 0.6, 1.7, 6.2, [[B('Collect'), (' used water', {})], [B('Treat'), (' it', {})], [B('Check'), (' its quality', {})],
                        [B('Return'), (' it to a suitable process', {})], [B('Bleed off'), (' a little: salts build up', {})]], gap=0.75, d=0.5, size=16)
box(s, 7.1, 1.65, 5.6, 2.0, 'Zero Liquid Discharge (ZLD)', [[('No liquid wastewater leaves the site, but evaporation and crystallisation use a lot of energy.', {})]], fill=RT, hc=DKRED, size=15)
box(s, 7.1, 3.85, 5.6, 2.0, 'Minimal Liquid Discharge (MLD)', [[('Recovers most of the water with much less energy.', {})]], fill=GT, size=15)
card(s, 0.6, 5.65, 6.2, 1.0, YT)
tb(s, 0.85, 5.65, 5.8, 1.0, [[('Trade-off: ', {'b': True, 'c': GOLD}), ('saving water can cost energy (link to Week 6).', {})]], size=15, anchor='m')
notes(s, '[Bloom: C4–C5, 3 min] Discuss: "Is ZLD always best?" Not always: compare the water saved with the energy and cost of the last steps.')
S['s4loop'] = s

s = new('CONTENT', 'CH 5  ›  Reclaimed water: Malaysia and Europe', 'Water reuse is already happening')
mys = [('National', 'About 48.5 million L/day of reclaimed water today; target 118 million L/day by 2030. A national water reclamation policy is being drafted (June 2026 reports).'),
       ('IWK Setia Alam', 'About 4 million L/day of reclaimed water from treated sewage for industrial users.'),
       ('Top Glove, Meru, Klang', 'September 2024: first company in Selangor licensed under the state’s Zero Discharge Policy.'),
       ('Semiconductor plant', 'Reused more than 380 m³/day of treated wastewater as cooling tower make-up (UM study, 2018).')]
for i, (h, d_) in enumerate(mys):
    box(s, 0.6, 1.6 + i * 1.27, 6.4, 1.15, h, [[(d_, {})]], fill=GT if i % 2 == 0 else BT, hc=DKGREEN if i % 2 == 0 else BLUE, size=12, hsize=14)
card(s, 7.3, 1.6, 5.4, 5.05, WHITE)
tb(s, 7.55, 1.7, 4.9, 0.7, [[('Solvay plant, Europe (Karkou et al., 2024)', {'b': True, 'c': NAVY})], [('Modelled footprint, option 1 = 100', {'c': GREY, 's': 12})]], size=15, spacing=2)
for i, (lb, v, c) in enumerate([('1 · Treat + discharge', 100, '8A94B8'), ('2 · + advanced, discharge', 123, 'E4572E'), ('3 · Advanced + reuse', 79, '1E9E6A')]):
    y = 2.6 + i * 1.0
    tb(s, 7.55, y, 2.3, 0.6, lb, size=12, anchor='m')
    card(s, 9.85, y + 0.08, 2.3 * v / 123, 0.45, c, line=None, shadow=False, shape='rect')
    tb(s, 9.9 + 2.3 * v / 123, y, 0.7, 0.6, [[B(f'≈{v}' if v != 100 else '100')]], size=12, anchor='m')
tb(s, 7.55, 5.6, 4.9, 1.0, [[('Option 3 lowest: ≈21% below option 1, ≈36% below option 2. ', {'b': True}), ('Model results for one case, not proof for every system.', {'i': True, 'c': GREY})]], size=12)
notes(s, '[Bloom: C2–C4, 4 min] Bars for options 2 and 3 are computed from the published % differences (option 3 is 21% below option 1 and 36% below option 2).')
S['s4cases'] = s

s = new('CONTENT', 'CH 5  ›  5.9.3 Challenges + 5.10 Water indicators', 'Look at the whole system, then measure it')
for i, (h, d_) in enumerate([('Energy', 'pumps, membranes'), ('Chemicals', 'and their supply'), ('Sludge + brine', 'must go somewhere'), ('Cost, space, skills', 'fouling and upkeep')]):
    box(s, 0.6 + i * 3.05, 1.6, 2.9, 1.25, h, [[(d_, {})]], fill=RT, hc=DKRED, size=13, hsize=15)
ind = [('5.5', 'Water reuse rate', 'Reclaimed water reused', 'Total water demand', GT, DKGREEN),
       ('5.6', 'Freshwater reduction', 'Fresh water before − after', 'Fresh water before', BT, BLUE)]
for i, (eq, h, top, bot, f, c) in enumerate(ind):
    x, y = 0.6 + i * 6.15, 3.1
    card(s, x, y, 5.95, 1.95, f)
    tb(s, x + 0.25, y + 0.1, 5.45, 0.45, [[(h, {'b': True, 'c': c}), (f'   Eq. {eq}', {'c': GREY, 's': 13})]], size=17)
    tb(s, x + 0.25, y + 0.6, 1.3, 0.95, [[B('% =')]], size=20, color=NAVY, anchor='m')
    tb(s, x + 1.4, y + 0.6, 3.4, 0.45, [[B(top)]], size=15, color=NAVY, align='c', anchor='b')
    line(s, x + 1.5, y + 1.1, x + 4.7, y + 1.1, NAVY, 1.5)
    tb(s, x + 1.4, y + 1.15, 3.4, 0.45, [[B(bot)]], size=15, color=NAVY, align='c')
    tb(s, x + 4.8, y + 0.6, 1.0, 0.95, [[B('× 100')]], size=15, color=NAVY, anchor='m')
card(s, 0.6, 5.3, 12.1, 1.35, YT)
tb(s, 0.9, 5.35, 11.5, 1.25, [[('WATCH THE DEFINITION  ', {'b': True, 'c': GOLD}), ('This course divides by total water demand. GRI 303 divides by water withdrawn, which can go above 100%. '
                                                                 'Some firms say “reuse” (no treatment) vs “recycling” (treated). Always state your definition. ISO 46001:2019 guides water efficiency.', {})]], size=13, anchor='m')
notes(s, '[Bloom: C3–C5, 4 min] Treatment is not automatically sustainable. Then the two equations: write the denominator in words every time.')
S['s4ind'] = s

s = new('CONTENT', 'CH 5  ›  Worked Example 5.2', 'Closed-loop water and a faster-to-dismantle drill')
card(s, 0.6, 1.65, 4.6, 5.0, NAVY, line=None)
tb(s, 0.85, 1.8, 4.1, 4.7, [[('GIVEN (per month)', {'b': True, 'c': YELLOW, 's': 13})],
    [('Process water demand   ', {'c': DIMTXT}), ('1,000 m³', {'b': True, 'c': WHITE})],
    [('Reclaimed water reused   ', {'c': DIMTXT}), ('300 m³', {'b': True, 'c': WHITE})],
    [('Fresh water bought   ', {'c': DIMTXT}), ('700 m³', {'b': True, 'c': WHITE})],
    [('Drill disassembly   ', {'c': DIMTXT}), ('20 → 15 min', {'b': True, 'c': WHITE})],
    [('UF loop as in Figure 5.8; drill from Figure 5.4', {'i': True, 'c': DIMTXT, 's': 12})]], size=16, spacing=12)
for i, st in enumerate([[('Water reuse rate = 300 ÷ 1,000 × 100 = ', {}), ('30%', {'b': True, 'c': DKGREEN})],
                        [('Freshwater reduction = (1,000 − 700) ÷ 1,000 × 100 = ', {}), ('30%', {'b': True, 'c': DKGREEN})],
                        [('Disassembly time reduction = (20 − 15) ÷ 20 × 100 = ', {}), ('25%', {'b': True, 'c': DKGREEN})]]):
    y = 1.65 + i * 0.95
    card(s, 5.5, y, 7.2, 0.8, GT if i != 1 else BT, shadow=False)
    tb(s, 5.75, y, 6.8, 0.8, [st], size=16, anchor='m')
card(s, 5.5, 4.6, 7.2, 2.05, YT)
tb(s, 5.75, 4.65, 6.8, 1.95, [[('Meaning: ', {'b': True, 'c': GOLD}), ('almost a third of the water now comes from the plant’s own loop. Faster disassembly makes repair and recovery more practical, '
                                                               'but on its own it does not prove the parts can be reused.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C3, 4 min] Here reuse rate and freshwater reduction are both 30% because demand did not change. In the Pause & Try, demand changes, so they differ.')
S['s4we'] = s

S['s4think'] = think('Fix leaks first, then reuse', [
    [('A plant’s water demand is ', {}), Y_('2,400 m³/month'), (', all fresh water. It fixes leaks, so demand falls to ', {}), Y_('2,200 m³'),
     ('. Then it reuses ', {}), Y_('550 m³'), (' of reclaimed water.', {})],
    [('1.  ', {'b': True, 'c': YELLOW}), ('Calculate the water reuse rate.', {})],
    [('2.  ', {'b': True, 'c': YELLOW}), ('Calculate the freshwater reduction.', {})]], '⏱  4 min', 'PAUSE & TRY  ·  SET 4', size=18)
s = answer(4, 'Answer: 25% reuse, ≈31% less fresh water')
rows(s, 0.6, 1.8, 7.4, [[B('Reuse rate'), (' = 550 ÷ 2,200 × 100 = ', {}), ('25%', {'b': True, 'c': DKGREEN})],
                        [B('Fresh water after'), (' = 2,200 − 550 = 1,650 m³', {})],
                        [B('Freshwater reduction'), (' = (2,400 − 1,650) ÷ 2,400 × 100 ≈ ', {}), ('31%', {'b': True, 'c': DKGREEN})]], gap=0.95, d=0.55, size=16)
card(s, 8.4, 1.7, 4.3, 3.0, NAVY, line=None)
tb(s, 8.65, 1.85, 3.8, 2.7, [[('WHY DIFFERENT?', {'b': True, 'c': YELLOW, 's': 13})],
    [('Fixing leaks (reduce, high on the hierarchy) cut fresh water before any reuse. The two indicators measure different things.', {'c': WHITE})]], size=15, spacing=8, anchor='m')
card(s, 0.6, 5.0, 12.1, 1.65, GT)
tb(s, 0.9, 5.05, 11.5, 1.55, [[('Check: ', {'b': True, 'c': DKGREEN}), ('reuse rate uses the NEW demand (2,200). Freshwater reduction compares with the ORIGINAL fresh water (2,400).', {})]], size=15, anchor='m')
notes(s, '[Answer, 3 min] Marking habit: formula, numbers, answer with %, one sentence on meaning.')
S['s4ans'] = s

# ================================================================ SET 5 · INTEGRATED CASE
S['div5'] = div(5, 'Integrated Case: Redesign an Enclosure', 'A circular design must keep its function, while making repair, disassembly and recovery practical.',
                ['The current enclosure: six linear problems', 'Four tasks: design, prototype, indicators, trade-offs (Table 5.9)',
                 'Pause & Try: prove the redesign', 'Weeks 8 + 9: the whole journey'])

s = new('CONTENT', 'CH 5  ›  5.11 Integrated case', 'The current enclosure is very linear')
probs = ['Several parts permanently joined', 'A damaged panel means replacing a large assembly', 'Different materials joined together',
         'Maintenance access is difficult', 'A lot of material cut away in manufacturing', 'No plan for end of life']
for i, p in enumerate(probs):
    x, y = 0.6 + (i % 3) * 4.1, 1.65 + (i // 3) * 1.6
    card(s, x, y, 3.9, 1.4, RT)
    num(s, x + 0.2, y + 0.42, 0.55, i + 1, fill=RED, size=15)
    tb(s, x + 0.95, y + 0.1, 2.8, 1.2, [[B(p)]], size=15, anchor='m')
card(s, 0.6, 5.0, 12.1, 1.65, NAVY, line=None)
tb(s, 0.9, 5.05, 11.5, 1.55, [[('THE BRIEF  ', {'b': True, 'c': YELLOW}), ('A company makes metal machine enclosures. It wants a more circular design ', {'c': WHITE}),
                               ('without reducing safety or performance', {'b': True, 'c': YELLOW}), ('. Work through it in groups.', {'c': WHITE})]], size=17, anchor='m')
notes(s, '[Bloom: C4, 3 min] Ask groups to map each problem to a Week 8 design strategy before showing the next slide.')
S['s5prob'] = s

s = new('CONTENT', 'CH 5  ›  Table 5.9', 'Four tasks, Weeks 8 and 9 together')
tbl(s, 0.6, 1.6, [3.2, 8.9], [
    ['Task', 'Possible approach'],
    ['1 · Propose a circular design (Week 8)', 'Replaceable panels; standard fasteners; fewer mixed materials; material ID marks; easy access to maintenance parts; less material removal; take-back'],
    ['2 · Choose prototyping methods (Week 9)', 'CAD model and digital assembly check; laser-cut low-cost panel; physical mock-up for access; representative metal prototype for strength and safety; disassembly timing'],
    ['3 · Define indicators', 'Material use, assembly and disassembly time, number of replaceable parts, mass of recoverable material, cost, durability, maintenance time'],
    ['4 · Evaluate trade-offs', 'Must still meet structural, machine-guarding and vibration requirements, tolerances, cost limits and the expected service life']], rowh=0.8, size=13)
card(s, 0.6, 6.0, 12.1, 0.65, GT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('Expected conclusion: ', {'b': True, 'c': DKGREEN}), ('keep the required function, while making repair, replacement, disassembly and recovery more practical.', {})]], size=14, anchor='m')
notes(s, '[Bloom: C5–C6, 10 min group work] Each group takes one task, then reports. The trade-off task is where the best answers show judgement.')
S['s5tasks'] = s

S['s5think'] = think('Prove the redesign with numbers', [
    [('Disassembly time: ', {}), Y_('45 min'), (' (old design) → ', {}), Y_('36 min'), (' (new design).', {})],
    [('1.  ', {'b': True, 'c': YELLOW}), ('Calculate the disassembly time reduction.', {})],
    [('2.  ', {'b': True, 'c': YELLOW}), ('Which indicator shows that a dented panel is now quick to fix?', {})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 5', size=18)
s = answer(5, 'Answer: 20% faster; track maintenance time')
rows(s, 0.6, 1.8, 7.4, [[B('Reduction'), (' = (45 − 36) ÷ 45 × 100 = ', {}), ('20%', {'b': True, 'c': DKGREEN})],
                        [B('Indicator: '), ('maintenance (panel replacement) time, or the number of replaceable parts', {})]], gap=1.0, d=0.55, size=16)
card(s, 8.4, 1.7, 4.3, 2.6, NAVY, line=None)
tb(s, 8.65, 1.85, 3.8, 2.3, [[('ONE NUMBER IS NOT ENOUGH', {'b': True, 'c': YELLOW, 's': 13})],
    [('Faster disassembly does not prove the parts are reusable, or that the enclosure is still safe.', {'c': WHITE})]], size=15, spacing=8, anchor='m')
card(s, 0.6, 4.6, 12.1, 2.05, GT)
tb(s, 0.9, 4.65, 11.5, 1.95, [[('Weeks 8 + 9, the whole journey:  ', {'b': True, 'c': DKGREEN}),
    ('linear problem → circular design (W8) → prototype and audit (W9) → indicators → trade-offs → ', {}), ('life cycle assessment (Weeks 10–11)', {'b': True})]], size=16, anchor='m')
notes(s, '[Answer, 3 min] Then show the journey: every claim needs evidence; Weeks 10–11 add LCA.')
S['s5ans'] = s

s = new('CONTENT', 'CH 5  ›  Week 9 summary', 'Week 9 in eight points')
pts = [[B('Prototype to test circular features '), ('before expensive tooling.', {})],
       [B('Different prototypes, different questions. '), ('3D printing is not automatically best.', {})],
       [B('Simulation cuts physical prototypes, '), ('but key results still need physical tests.', {})],
       [B('Hierarchy: '), ('prevent, reduce, separate, treat, reuse, recover, then discharge within Standard A/B.', {})],
       [B('Treatment trains '), ('combine stages; each has limits: sludge, brine, energy.', {})],
       [B('Fit-for-purpose reuse. '), ('Saving water can cost energy.', {})],
       [B('Industrial symbiosis: '), ('rice husk → kiln, fly ash → geopolymer, reclaimed water → factories.', {})],
       [B('Support every claim '), ('with indicators and, where possible, LCA (Weeks 10–11).', {})]]
rows(s, 0.6, 1.65, 8.0, pts, gap=0.62, d=0.46, size=14)
card(s, 8.95, 1.7, 3.75, 4.95, NAVY, line=None)
tb(s, 9.2, 1.9, 3.3, 4.6, [[('EXIT TICKET', {'b': True, 'c': YELLOW, 's': 13})],
    [('Name ONE wastewater stream in a factory you know, and the highest hierarchy step that could handle it.', {'b': True, 'c': WHITE, 's': 16})],
    [('', {'s': 6})], [('NEXT: WEEKS 10–11', {'b': True, 'c': YELLOW, 's': 13})],
    [('Life cycle assessment: proving the whole-life impact of a design.', {'c': WHITE, 's': 14})]], spacing=8)
notes(s, '[Close, 3 min] Read the eight points. Collect exit tickets.')
S['recap'] = s

# ================================================================ PRACTICE
s = new('DARK', 'PRACTICE  ·  WEEK 9', 'Practice: write answers that earn full marks')
tb(s, 0.6, 1.75, 7.2, 0.4, [[('In this section', {'b': True})]], size=16, color=YELLOW)
tb(s, 0.6, 2.2, 7.2, 3.2, [[('•  Command words: a one-slide reminder', {})],
                           [('•  Tutorial Questions 9.1, 9.2, 9.4, 9.5  (explain, compare, evaluate, recommend)', {})],
                           [('•  Practice Problems 9.3, 9.6, 9.7  (calculate and interpret)', {})],
                           [('•  A full answer after every question', {})]], size=17, color=DIMTXT, spacing=10)
card(s, 0.6, 4.95, 7.2, 1.4, PILL, line=None, shadow=False)
tb(s, 0.85, 5.05, 6.7, 1.2, [[('HOW TO USE THEM', {'b': True, 'c': YELLOW, 's': 13})],
    [('Try each question on paper first, with the time shown. Then compare your answer with the answer slide.', {'b': True, 'c': WHITE, 's': 16})]], spacing=6)
card(s, 8.3, 1.7, 4.4, 4.65, WHITE, line=None)
for i, (t, f) in enumerate([('Explain', GT), ('Compare', BT), ('Evaluate', YT), ('Recommend', GT), ('Justify', BT), ('Calculate', RT)]):
    x, y = 8.55 + (i % 2) * 2.0, 1.95 + (i // 2) * 1.4
    card(s, x, y, 1.85, 1.15, f, shadow=False)
    tb(s, x, y, 1.85, 1.15, [[B(t)]], size=16, color=NAVY, align='c', anchor='m')
notes(s, '[Practice, 1 min] Same approach as Week 8: each question uses a command word.')
S['pdiv'] = s

s = new('CONTENT', 'PRACTICE  ›  Command words', 'What each command word asks for')
tbl(s, 0.6, 1.65, [2.3, 5.5], [
    ['Command word', 'What you need to do'],
    ['Explain', 'What it is, plus why or how it works'],
    ['Compare', 'Both options side by side, on the same aspects; a table often helps'],
    ['Evaluate', 'Benefit, plus limitation, plus your judgement (which is better, and why)'],
    ['Recommend / Justify', 'A clear choice, plus reasons linked to the data or figure in the question'],
    ['Calculate', 'Formula, numbers substituted, answer with units, one sentence on what it means']], rowh=0.75, size=15)
card(s, 8.7, 1.65, 4.0, 4.95, NAVY, line=None)
tb(s, 8.95, 1.85, 3.5, 4.6, [[('FOR WATER AND PROTOTYPE ANSWERS', {'b': True, 'c': YELLOW, 's': 13})],
    [('Name the stage or method ', {'c': WHITE}), ('and', {'b': True, 'c': YELLOW}), (' its side effect: sludge, brine, energy, scrap.', {'c': WHITE})],
    [('State your definition (denominator) before you calculate.', {'c': DIMTXT})],
    [('Always refer to the figure or numbers given.', {'b': True, 'c': WHITE})]], size=16, spacing=12, anchor='m')
notes(s, '[2 min] Most lost marks in Week 9 questions: a stage named without its limitation, or a percentage without its denominator.')
S['pcmd'] = s

# ---- 9.1
S['q91'] = think('Tutorial Question 9.1: the closed water loop', [
    [('Refer to Figure 5.8 (closed-loop water system in a CNC workshop).', {'c': WHITE, 'b': True})],
    [('Explain the function of ', {}), W_('THREE (3)'), (' treatment stages in the closed loop, and give ', {}), W_('ONE (1)'),
     (' engineering limitation for each stage.', {}), MK(9)]], '9 marks  ·  12 min', 'TUTORIAL QUESTION 9.1  ·  EXPLAIN', image='v3_cnc_water.jpg', size=18)
s = answer(0, 'Answer 9.1: function + limitation for each stage', kicker='ANSWER  ·  TUTORIAL QUESTION 9.1')
tbl(s, 0.6, 1.65, [2.9, 4.7, 4.5], [
    ['Stage (Figure 5.8)', 'Function', 'One limitation'],
    ['Physical-chemical tank', 'Skims floating oil; coagulation makes metals and fine particles settle', 'Makes sludge to dispose of; does not remove dissolved organics'],
    ['Biological (aerated) tank', 'Bacteria break down organic matter, lowering BOD and COD', 'Bacteria killed by toxic metals or extreme pH; aeration uses energy'],
    ['Ultrafiltration membranes', 'Block bacteria and very fine particles so water can return to the machines', 'Membranes foul and need cleaning; pumping energy; dissolved salts pass']], rowh=1.0, size=14)
card(s, 0.6, 5.85, 12.1, 0.8, YT, shadow=False)
tb(s, 0.9, 5.85, 11.5, 0.8, [[('3 marks per stage: ', {'b': True, 'c': GOLD}), ('stage named from the figure (1) + function (1) + a limitation that is specific to that stage (1).', {})]], size=14, anchor='m')
notes(s, '[Answer] "It is expensive" is too general for a limitation: name the side effect of that stage.')
S['a91'] = s

# ---- 9.2
S['q92'] = think('Tutorial Question 9.2: prototyping a hatch', [
    [('A student team must prototype a repairable enclosure hatch with ', {}), Y_('snap-fit clips'), ('.', {})],
    [('Using a table, compare ', {}), W_('desktop 3D printing'), (' and ', {}), W_('laser sheet-metal cutting'), (' across ', {}), W_('FOUR (4)'),
     (' aspects: material efficiency; energy per part; ability to test the snap-fit; what happens to the process scrap.', {}), MK(8)],
    [('Justify which method the team should use first, and when they should switch to the other method.', {}), MK(4)]],
    '12 marks  ·  15 min', 'TUTORIAL QUESTION 9.2  ·  COMPARE + JUSTIFY', image='proto_methods.jpg', size=16)
s = answer(0, 'Answer 9.2: same four aspects, both methods', kicker='ANSWER  ·  TUTORIAL QUESTION 9.2')
tbl(s, 0.6, 1.6, [2.4, 4.85, 4.85], [
    ['Aspect', 'Desktop 3D printing', 'Laser sheet-metal cutting'],
    ['Material efficiency', 'Material only where the part is, plus supports; low scrap', 'Cut from a sheet; leftover skeleton, reduced by good nesting'],
    ['Energy per part', 'Long print times; depends on machine use and idle time', 'Fast cutting; high power for a short time'],
    ['Testing the snap-fit', 'Makes the clip shape quickly, but plastic differs from the final part', 'Cannot make plastic snap-fits; useful only if the final hatch is metal'],
    ['Process scrap', 'Failed prints and supports rarely recycled locally', 'Steel or aluminium skeleton easy to recycle']], rowh=0.78, size=13)
card(s, 0.6, 5.65, 12.1, 1.0, GT)
tb(s, 0.9, 5.65, 11.5, 1.0, [[('Justify: ', {'b': True, 'c': DKGREEN}), ('simulate and 3D print first to test shape and snap-fit quickly over several versions. '
                                                        'Switch to the final material and process once the design is stable and strength, durability and real material behaviour must be tested.', {})]], size=13, anchor='m')
notes(s, '[Answer] 1 mark per cell (8). Justification: first method + reason (2), switch point + reason (2).')
S['a92'] = s

# ---- 9.3
S['q93'] = think('Practice Problem 9.3: an electroplating line', [
    [('An electroplating line uses ', {}), Y_('1,200 m³/month'), (' of fresh water. A UF + RO unit reclaims ', {}), Y_('420 m³/month'),
     (' for rinse water, so fresh water falls to ', {}), Y_('780 m³/month'), ('. The RO recovers ', {}), Y_('75%'), (' of its feed and uses ', {}),
     Y_('3 kWh per m³'), (' of feed. Tariff: ', {}), Y_('RM0.57/kWh'), ('.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the water reuse rate (Equation 5.5).', {}), MK(2)],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Calculate the freshwater reduction (Equation 5.6).', {}), MK(2)],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('Calculate the monthly RO electricity use and its cost, and comment on the result.', {}), MK(4)]],
    '8 marks  ·  12 min', 'PRACTICE PROBLEM 9.3  ·  CALCULATE', size=16)
s = answer(0, 'Answer 9.3: 35%, 35%, 1,680 kWh, RM957.60', kicker='ANSWER  ·  PRACTICE PROBLEM 9.3')
for i, st in enumerate([[('(a)  Reuse rate = 420 ÷ 1,200 × 100 = ', {}), ('35%', {'b': True, 'c': DKGREEN})],
                        [('(b)  Freshwater reduction = (1,200 − 780) ÷ 1,200 × 100 = ', {}), ('35%', {'b': True, 'c': DKGREEN})],
                        [('(c)  RO feed = 420 ÷ 0.75 = 560 m³;  energy = 560 × 3 = ', {}), ('1,680 kWh/month', {'b': True, 'c': DKGREEN})],
                        [('       Cost = 1,680 × RM0.57 = ', {}), ('RM957.60/month', {'b': True, 'c': DKGREEN})]]):
    y = 1.65 + i * 0.85
    card(s, 0.6, y, 12.1, 0.72, GT if i != 1 else BT, shadow=False)
    tb(s, 0.9, y, 11.5, 0.72, [st], size=17, anchor='m')
card(s, 0.6, 5.15, 12.1, 1.5, YT)
tb(s, 0.9, 5.2, 11.5, 1.4, [[('Comment: ', {'b': True, 'c': GOLD}), ('saving water costs energy. Compare this cost with the money saved on fresh water and wastewater charges, '
                                                         'and use fit-for-purpose treatment (e.g. UF only) where RO quality is not needed.', {})]], size=15, anchor='m')
notes(s, '[Answer] The RO feed is larger than the water reclaimed, because RO only recovers 75% of its feed: a common trap.')
S['a93'] = s

# ---- 9.4 (new): evaluate hierarchy steps
S['q94'] = think('Tutorial Question 9.4: a zinc-plating workshop', [
    [('A small zinc-plating workshop has one drain. Strong acid baths, light rinse water and floor-washing water all mix before a single settling tank. '
      'Rinse taps run all day, even when no parts are being rinsed.', {'c': WHITE})],
    [('Using the wastewater hierarchy (Figure 5.7), ', {}), ('evaluate', {'b': True, 'c': YELLOW}), (' ', {}), W_('THREE (3)'),
     (' steps the workshop could apply. For each, give one benefit and one limitation.', {}), MK(6)],
    [('Recommend which step the workshop should take ', {}), W_('first'), (', and justify your choice.', {}), MK(2)]],
    '8 marks  ·  12 min', 'TUTORIAL QUESTION 9.4  ·  EVALUATE + RECOMMEND', image='f4.png', size=16)
s = answer(0, 'Answer 9.4: benefit + limitation, then a judgement', kicker='ANSWER  ·  TUTORIAL QUESTION 9.4')
tbl(s, 0.6, 1.6, [2.7, 4.7, 4.7], [
    ['Hierarchy step', 'Benefit', 'Limitation'],
    ['Reduce water use', 'Flow-control or spray rinses, taps off when idle: less water and less to treat, at low cost', 'Rinse quality must still be checked; staff habits must change'],
    ['Separate the streams', 'Light rinse kept apart can be reused; acid baths treated on their own, in a small volume', 'Needs new pipes and tanks; space in a small workshop'],
    ['Treat (chemical)', 'pH adjustment and precipitation remove dissolved zinc to meet the standard', 'Uses chemicals; makes metal sludge to dispose of'],
    ['Reuse treated rinse', 'Cuts fresh water bought', 'Salts build up; a bleed-off is still needed']], rowh=0.85, size=13)
card(s, 0.6, 5.95, 12.1, 0.7, GT, shadow=False)
tb(s, 0.9, 5.95, 11.5, 0.7, [[('Recommend (example): ', {'b': True, 'c': DKGREEN}), ('reduce first: cheapest, quickest, and it shrinks every later step. Then separate the streams.', {})]], size=14, anchor='m')
notes(s, '[Answer] Any three steps: 1 mark benefit + 1 mark limitation each, linked to this workshop. 2 marks for a clear first choice with a reason.')
S['a94'] = s

# ---- 9.5 (new): compare + recommend
S['q95'] = think('Tutorial Question 9.5: how clean is clean enough?', [
    [('A factory can treat its used rinse water with ', {}), W_('UF only'), (' or with ', {}), W_('UF + RO'), ('.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Compare the two options across ', {}), W_('THREE (3)'), (' aspects: water quality produced, energy use, and the waste stream left behind.', {}), MK(6)],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Recommend one option for ', {}), Y_('floor washing'), (' and one for ', {}), Y_('boiler feed'), (', with a reason for each.', {}), MK(2)]],
    '8 marks  ·  10 min', 'TUTORIAL QUESTION 9.5  ·  COMPARE + RECOMMEND', image='f5.png', size=17)
s = answer(0, 'Answer 9.5: fit-for-purpose decides', kicker='ANSWER  ·  TUTORIAL QUESTION 9.5')
tbl(s, 0.6, 1.6, [2.6, 4.75, 4.75], [
    ['Aspect', 'UF only', 'UF + RO'],
    ['Water quality', 'Removes particles and bacteria; dissolved salts pass through', 'Also removes dissolved salts: high purity'],
    ['Energy use', 'Lower: low-pressure pumping', 'Higher: RO needs high pressure'],
    ['Waste stream', 'Small backwash of solids', 'Salty brine (concentrate) that must be managed']], rowh=0.85, size=14)
box(s, 0.6, 5.2, 5.95, 1.45, 'Floor washing → UF only', [[('Lower quality is fine; RO would waste energy.', {})]], fill=GT, size=14)
box(s, 6.75, 5.2, 5.95, 1.45, 'Boiler feed → UF + RO', [[('Salts would scale the boiler; high purity is needed.', {})]], fill=BT, hc=BLUE, size=14)
notes(s, '[Answer] 1 mark per cell. A recommendation without a reason linked to the use earns no mark.')
S['a95'] = s

# ---- 9.6 (new numbers)
S['q96'] = think('Practice Problem 9.6: a food factory', [
    [('A food factory’s wastewater has a BOD of ', {}), Y_('180 mg/L'), ('. Its aerated biological tank removes ', {}), Y_('92%'),
     (' of the BOD. Total water demand is ', {}), Y_('600 m³/day'), (', of which ', {}), Y_('45 m³/day'), (' is now treated water reused for floor washing. '
     'The aeration blower is rated ', {}), Y_('7.5 kW'), (' and runs ', {}), Y_('20 h/day'), ('; tariff ', {}), Y_('RM0.45/kWh'), ('.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the BOD after treatment. Does it meet Standard A?', {}), MK(3)],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Calculate the water reuse rate.', {}), MK(2)],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('Calculate the daily blower energy and cost, and comment.', {}), MK(3)]],
    '8 marks  ·  12 min', 'PRACTICE PROBLEM 9.6  ·  CALCULATE', size=16)
s = answer(0, 'Answer 9.6: 14.4 mg/L, 7.5%, 150 kWh/day', kicker='ANSWER  ·  PRACTICE PROBLEM 9.6')
for i, st in enumerate([[('(a)  BOD out = 180 × (1 − 0.92) = ', {}), ('14.4 mg/L', {'b': True, 'c': DKGREEN}), ('  ≤ 20 mg/L, so it meets Standard A for BOD', {})],
                        [('(b)  Reuse rate = 45 ÷ 600 × 100 = ', {}), ('7.5%', {'b': True, 'c': DKGREEN})],
                        [('(c)  Energy = 7.5 kW × 20 h = ', {}), ('150 kWh/day', {'b': True, 'c': DKGREEN}), (';  cost = 150 × RM0.45 = ', {}), ('RM67.50/day', {'b': True, 'c': DKGREEN})]]):
    y = 1.65 + i * 0.9
    card(s, 0.6, y, 12.1, 0.75, GT if i != 1 else BT, shadow=False)
    tb(s, 0.9, y, 11.5, 0.75, [st], size=16, anchor='m')
card(s, 0.6, 4.5, 12.1, 2.15, YT)
tb(s, 0.9, 4.55, 11.5, 2.05, [[('Comment: ', {'b': True, 'c': GOLD}), ('meeting Standard A for BOD is not the whole test: pH, solids and temperature must also comply. '
                                                           'The blower is a steady energy cost: run it to the oxygen demand (control by dissolved oxygen) instead of 20 h at full power. '
                                                           'Reuse is low (7.5%): look for more fit-for-purpose uses.', {})]], size=15, anchor='m')
notes(s, '[Answer] (a) formula + value (2) + correct standard decision (1). (b) 2. (c) energy (1) + cost (1) + comment (1).')
S['a96'] = s

# ---- 9.7 (new numbers)
S['q97'] = think('Practice Problem 9.7: two hatch prototypes', [
    [('Prototype A (first version) has ', {}), Y_('6 parts'), (', of which ', {}), Y_('2'), (' can be replaced; it takes ', {}), Y_('4.0 min'),
     (' to take apart. Prototype B (redesign) has ', {}), Y_('4 parts'), (', of which ', {}), Y_('3'), (' can be replaced; it takes ', {}), Y_('2.5 min'), ('.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the disassembly time reduction from A to B.', {}), MK(2)],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Calculate the percentage of replaceable parts for A and for B.', {}), MK(2)],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('B was 3D printed. Explain ', {}), W_('ONE (1)'), (' reason why it still needs another prototype before production.', {}), MK(2)]],
    '6 marks  ·  8 min', 'PRACTICE PROBLEM 9.7  ·  CALCULATE + EXPLAIN', size=17)
s = answer(0, 'Answer 9.7: 37.5% faster; 33% → 75% replaceable', kicker='ANSWER  ·  PRACTICE PROBLEM 9.7')
rows(s, 0.6, 1.75, 7.4, [[B('(a) Reduction'), (' = (4.0 − 2.5) ÷ 4.0 × 100 = ', {}), ('37.5%', {'b': True, 'c': DKGREEN})],
                         [B('(b) A'), (' = 2 ÷ 6 × 100 = ', {}), ('33.3%', {'b': True, 'c': DKGREEN})],
                         [B('     B'), (' = 3 ÷ 4 × 100 = ', {}), ('75%', {'b': True, 'c': DKGREEN})]], gap=0.9, d=0.5, size=16)
box(s, 8.3, 1.65, 4.4, 3.0, '(c) Any one reason', [[('•  Printed plastic behaves differently from the final material.', {})],
                                                    [('•  Strength, fatigue and safety need an engineering prototype.', {})],
                                                    [('•  Production cost and scrap need a pre-production run.', {})]], fill=YT, hc=GOLD, size=14)
card(s, 0.6, 4.9, 12.1, 1.75, GT)
tb(s, 0.9, 4.95, 11.5, 1.65, [[('Meaning: ', {'b': True, 'c': DKGREEN}), ('B is faster to open and easier to repair, with fewer parts. Use these prototype indicators together, '
                                                         'and confirm with physical tests in the final material.', {})]], size=15, anchor='m')
notes(s, '[Answer] (a) formula + answer. (b) one mark each. (c) reason (1) + link to a prototype type from Table 5.4 (1).')
S['a97'] = s

# closing
s = new('DARK', 'NEXT  ·  WEEKS 10–11', 'Next: life cycle assessment')
tb(s, 0.6, 1.8, 7.2, 3.6, [[('Chapter 5 is complete. Next:', {'b': True, 'c': YELLOW})],
                           [('•  Weeks 10–11: life cycle assessment, the whole-life impact of a design', {})],
                           [('•  Use the Week 8 and 9 indicators as inputs and checks', {})],
                           [('•  Revise with the ten videos in the playlist', {})]], size=18, color=DIMTXT, spacing=12)
card(s, 8.3, 1.7, 4.4, 4.6, WHITE, line=None)
pic(s, qr_png(PLAYLIST), 9.25, 1.95, 2.5, 2.5)
tb(s, 8.45, 4.55, 4.1, 1.7, [[('Week 8–9 playlist', {'b': True, 'c': NAVY, 's': 17})],
                             [('youtube.com/playlist?list=PLQYr9wJQ0sCk', {'c': BLUE, 's': 11, 'link': PLAYLIST})],
                             [('All ten videos, unlisted on YouTube', {'c': GREY, 's': 13})]], align='c', spacing=5)
notes(s, '[Close, 1 min] Point students to the playlist for revision.')
S['end'] = s

# ================================================================ order + sections
ORDER = [
 ('Opening', [cover, S['lo'], S['map']]),
 ('Set 1 · Prototyping: test before you build', [S['div1'], S['s1why'], S['s1types'], S['s1meth'], S['s1res'], S['s1aud'], S['s1case'], S['s1think'], S['s1ans']]),
 ('Set 2 · Industrial wastewater and the rules', [S['div2'], S['s2proc'], S['s2terms'], S['s2rules'], S['s2hier'], S['s2think'], S['s2ans']]),
 ('Set 3 · Wastewater treatment technologies', [S['div3'], S['s3loop'], S['s3tab'], S['s3order'], S['s3pome'], S['s3think'], S['s3ans']]),
 ('Set 4 · Water reuse and measuring water', [S['div4'], S['s4fit'], S['s4loop'], S['s4cases'], S['s4ind'], S['s4we'], S['s4think'], S['s4ans']]),
 ('Set 5 · Integrated case: redesign an enclosure', [S['div5'], S['s5prob'], S['s5tasks'], S['s5think'], S['s5ans'], S['recap']]),
 ('Practice · tutorial questions and problems', [S['pdiv'], S['pcmd'], S['q91'], S['a91'], S['q92'], S['a92'], S['q93'], S['a93'],
                                                  S['q94'], S['a94'], S['q95'], S['a95'], S['q96'], S['a96'], S['q97'], S['a97'], S['end']]),
]
sldIdLst = prs.slides._sldIdLst
by_slide = {prs.part.related_part(sid.rId).slide._element: sid for sid in sldIdLst}
wanted = [sl for _, group in ORDER for sl in group]
assert len(set(id(x) for x in wanted)) == len(wanted)
keep = {by_slide[sl._element] for sl in wanted}
for sid in list(sldIdLst):
    if sid not in keep: prs.part.drop_rel(sid.rId)
    sldIdLst.remove(sid)
for sl in wanted: sldIdLst.append(by_slide[sl._element])

P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
pres = prs.part._element
ext_lst = pres.find(qn('p:extLst'))
if ext_lst is None: ext_lst = etree.SubElement(pres, qn('p:extLst'))
for e in list(ext_lst):
    if e.get('uri') == '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}': ext_lst.remove(e)
ext = etree.SubElement(ext_lst, qn('p:ext')); ext.set('uri', '{521415D9-36F7-43E2-AB2F-B90AF26B5E84}')
secl = etree.SubElement(ext, f'{{{P14}}}sectionLst', nsmap={'p14': P14})
for title, group in ORDER:
    sec = etree.SubElement(secl, f'{{{P14}}}section'); sec.set('name', title); sec.set('id', '{' + str(uuid.uuid4()).upper() + '}')
    lst = etree.SubElement(sec, f'{{{P14}}}sldIdLst')
    for sl in group: etree.SubElement(lst, f'{{{P14}}}sldId').set('id', by_slide[sl._element].get('id'))
ext_lst.getparent().remove(ext_lst); pres.append(ext_lst)

prs.core_properties.title = 'W9 Sustainable Prototyping and Wastewater · lecture deck matched to the 5 video sets'
prs.save(OUT)
print('saved', OUT, 'slides:', len(prs.slides), '| links:', {n: (U[n] or 'PENDING') for n in U}, '| durations:', D)
