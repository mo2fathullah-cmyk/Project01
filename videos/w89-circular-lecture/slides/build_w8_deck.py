# Build "W8 Circular Economy and Product Design", a lecture deck matched to the 5 Week 8 video sets.
# Same look as the Week 6 deck: it uses the finished W6 deck as the template (layouts, colours, fonts, logo),
# keeps only its cover (re-texted), and adds Week 8 slides, video dividers (YouTube + QR), think/answer pairs
# and a practice section (tutorial questions + practice problems with answers).
#   python3 build_w8_deck.py <w6_deck.pptx> <img_dir> <published.md> <out.pptx>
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
    m = re.search(rf'^\| W8-{n} \|.*?https://youtu\.be/([A-Za-z0-9_-]{{11}})', pub, re.M)
    return f'https://youtu.be/{m.group(1)}' if m else None

# ---------------------------------------------------------------- footer text on the layouts: Week 6 -> Week 8
for lay in prs.slide_layouts:
    for sh in lay.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if 'Week 6' in r.text: r.text = r.text.replace('Week 6', 'Week 8')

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
    elif sh.name == 'Text 0': set_text(sh, ['MMJ46102 DESIGN FOR SUSTAINABILITY  ·  WEEK 8'])
    elif sh.name == 'Text 1': set_text(sh, ['Circular Economy and Product Design'])
    elif sh.name == 'Text 2': set_text(sh, ['Chapter 5  ·  Lecture (Week 8), matched to five video sets',
                                            '§5.1 Linear vs circular · §5.2 Value ladder · §5.3 Policy · §5.4 Design · §5.5 Measuring'])
pic(cover, 'drill_both.jpg', 7.75, 1.7, 5.0, 2.95, frame=WHITE)
tb(cover, 7.75, 4.8, 5.0, 0.4, [[('Same job, two designs. Which one can you repair?', {'i': True})]], size=14, color=DIMTXT, align='c')
notes(cover, '[Opening, 1 min] Week 8 asks one question: how do we design products and factories so that materials stay in use?\n'
             'Every part of this deck matches one of the five Week 8 videos. Each set has a divider slide with a QR code to its video.')

# Learning outcomes
s = new('CONTENT', 'CH 5  ›  Learning outcomes', 'What you will be able to do this week')
los = [('Explain', 'why the linear model wastes value, and what a circular economy is', 'C2', BT),
       ('Rank', 'circular actions on the 6R framework and the 9R ladder', 'C4', BT),
       ('Propose', 'circular design features for a manufactured product', 'C6', YT),
       ('Calculate', 'recovery rate, reuse rate, waste reduction and disassembly-time reduction', 'C3', GT)]
for i, (v, d, lvl, f) in enumerate(los):
    y = 1.75 + i * 1.18
    num(s, 0.6, y, 0.75, i + 1, fill=GT, color=DKGREEN, size=20)
    tb(s, 1.6, y - 0.05, 6.9, 0.85, [[(v, {'b': True, 'c': NAVY, 's': 19}), ('   ' + d, {'s': 15})]], anchor='m')
    lp = card(s, 8.65, y + 0.15, 0.9, 0.45, f, line=None, shadow=False); lp.adjustments[0] = 0.5
    tb(s, 8.65, y + 0.15, 0.9, 0.45, [[B(lvl)]], size=13, color=NAVY, align='c', anchor='m')
card(s, 9.95, 1.7, 2.75, 4.95, NAVY, line=None)
tb(s, 10.15, 1.9, 2.4, 4.6, [[('LINKED TO', {'b': True, 'c': YELLOW, 's': 12})], [('CO1 · CO2', {'b': True, 'c': WHITE, 's': 20})],
                             [('Explain circular economy concepts and propose circular design solutions', {'c': DIMTXT, 's': 12})],
                             [('', {'s': 6})],
                             [('PRACTISED IN', {'b': True, 'c': YELLOW, 's': 12})],
                             [('•  A Pause & Try in every video', {'c': WHITE, 's': 12})],
                             [('•  Tutorial questions and practice problems at the end of this deck', {'c': WHITE, 's': 12})]], spacing=6)
notes(s, '[Learning outcomes, 2 min] Four things you can do by the end of Week 8: explain (C2), rank on the ladder (C4), '
         'propose a circular design (C6) and calculate simple circularity indicators (C3).\n'
         'Week 9 builds on this: prototyping and wastewater.')
S['lo'] = s

# Lecture map
s = new('CONTENT', 'CH 5  ›  Lecture map', 'Five short videos, then practice')
sets = [('Why the Linear Model Fails', 'Take–make–throw, 6.9%, what CE means', '5:18', GT),
        ('The Value Ladder: 6R to 9R', '6R, 9R ladder, rice husk, narrow/slow/close', '5:48', BT),
        ('Circular Economy in Malaysia', 'Blueprint, EPR, MITI, EU rules, Heng Hiap', '5:44', YT),
        ('Designing for a Circular Economy', 'Two drills, eight strategies, CNC enclosure', '5:51', GT),
        ('Measuring Circularity (Part 1)', 'Four indicators, definitions, worked example', '5:13', BT),
        ('Practice', 'How to answer well + 8 questions with answers', '', RT)]
card(s, 0.6, 1.65, 12.1, 0.75, NAVY, line=None)
tb(s, 0.85, 1.65, 11.6, 0.75, [[('Main question:  ', {'b': True, 'c': YELLOW}),
                                ('how do we design products and factories so that materials stay in use?', {'b': True, 'c': WHITE})]], size=16, anchor='m')
for i, (t, d, dur, f) in enumerate(sets):
    x, y = 0.6 + (i % 3) * 4.1, 2.65 + (i // 3) * 2.05
    card(s, x, y, 3.9, 1.85, f)
    num(s, x + 0.2, y + 0.2, 0.55, i + 1 if i < 5 else '✎', fill=NAVY, size=17)
    tb(s, x + 0.9, y + 0.18, 2.85, 0.65, [[(t, {'b': True, 'c': NAVY})]], size=16, anchor='m')
    tb(s, x + 0.2, y + 0.95, 3.5, 0.5, d, size=14, color=INK)
    tb(s, x + 0.2, y + 1.42, 3.5, 0.3, [[(f'▶  Video {dur} min' if dur else '✎  Tutorial and practice', {'b': True, 'c': DKGREEN if dur else DKRED})]], size=13)
notes(s, '[Overview, 2 min] Five short sets, each with a video (QR code on its divider slide) and one Pause & Try. '
         'The last section is practice: how to answer well, then tutorial questions and practice problems with answers.')
S['map'] = s

# ================================================================ SET 1
S['div1'] = divider(1, 'Why the Linear Model Fails', vid(1), '5:18', 'Circular does not mean perfect. It means much better.',
                    ['The linear model: take, make, use, throw away', 'Its three big problems', 'Only 6.9% of materials come from secondary sources',
                     'What a circular economy is (ISO 59004)', 'Common mistake: “circular = recycling”'])

s = new('CONTENT', 'CH 5  ›  5.1 Why the linear model fails', 'Take, make, use, throw away')
for i, (t, f) in enumerate([('TAKE', BT), ('MAKE', BT), ('USE', BT), ('THROW AWAY', RT)]):
    sh = card(s, 0.6 + i * 3.05, 1.7, 3.0, 0.8, f, line=None, shadow=False, shape='chev' if i else 'pent')
    tb(s, 0.6 + i * 3.05 + 0.3, 1.7, 2.4, 0.8, [[B(t)]], size=17, color=DKRED if i == 3 else NAVY, align='c', anchor='m')
probs = [('It wastes value', 'A product holds materials, energy, labour and machine time. Throw it away and all of it is lost, not just the material.'),
         ('It depends on new raw materials', 'Mining and processing new material uses a lot of energy and produces a lot of emissions.'),
         ('It creates waste and pollution', 'Landfills fill up, and burning waste releases emissions.')]
for i, (h, d) in enumerate(probs):
    x = 0.6 + i * 4.1
    card(s, x, 2.8, 3.9, 2.0, WHITE)
    num(s, x + 0.2, 2.98, 0.5, i + 1, fill=RED, size=15)
    tb(s, x + 0.85, 2.95, 2.9, 0.55, [[(h, {'b': True, 'c': NAVY})]], size=16, anchor='m')
    tb(s, x + 0.2, 3.6, 3.5, 1.15, d, size=14)
card(s, 0.6, 5.05, 12.1, 1.6, NAVY, line=None)
tb(s, 0.85, 5.05, 2.6, 1.6, [[('6.9%', {'b': True, 'c': YELLOW})]], size=54, anchor='m')
tb(s, 3.5, 5.15, 8.9, 1.4, [[('of the materials used by the world economy come from ', {'c': WHITE}), ('secondary', {'b': True, 'c': YELLOW}),
                             (' (recycled or recovered) sources.', {'c': WHITE})],
                            [('More than 93% is still new material.  ', {'b': True, 'c': WHITE}), ('Circularity Gap Report 2025', {'i': True, 'c': DIMTXT, 's': 13})]],
   size=18, anchor='m', spacing=6)
notes(s, '[Bloom: C2, 4 min] Start from the scrap bin: aluminium offcuts, plastic runners, packaging used once. A cordless drill fails because '
         'one small part wears out, and the whole tool is thrown away.\n'
         'Three problems: wasted value (not only material: energy, labour, machine time), dependence on new raw materials, waste and pollution.\n'
         'Ask the class to guess the global figure before you reveal 6.9%.')
S['s1lin'] = s

s = new('CONTENT', 'CH 5  ›  5.1.1 What is a circular economy?', 'Keep things in use, at their highest value')
card(s, 0.6, 1.7, 5.0, 3.35, NAVY, line=None)
tb(s, 0.9, 1.85, 4.45, 3.05, [[('DEFINITION', {'b': True, 'c': YELLOW, 's': 14})],
    [('An economic system that keeps ', {}), ('products, parts and materials', {'b': True, 'c': YELLOW}), (' in use ', {}),
     ('for as long as possible', {'b': True, 'c': YELLOW}), (', at their ', {}), ('highest value', {'b': True, 'c': YELLOW}),
     (', and reduces waste from the start.', {})],
    [('Based on ISO 59004:2024', {'i': True, 'c': DIMTXT, 's': 13})]], size=19, color=WHITE, spacing=12, anchor='m')
pic(s, 'f1.png', 5.85, 1.7, 6.85, 3.35, frame=WHITE)
card(s, 0.6, 5.3, 12.1, 1.35, GT)
tb(s, 0.9, 5.35, 11.5, 1.25, [[('In the circular model ', {'b': True, 'c': DKGREEN}),
    ('a product is designed for a long life, made with little waste, used carefully, repaired and reused, remanufactured, and finally recycled. ', {}),
    ('A little new material still enters and a little waste still leaves: circular does not mean perfect. It means much better.', {'b': True})]],
   size=15, anchor='m')
notes(s, '[Bloom: C2, 4 min] Read the definition and underline three ideas: products, parts AND materials; as long as possible; highest value.\n'
         'Walk through Figure 5.1: the linear line ends in landfill; the circular loop keeps returning products and materials.\n'
         'Stress the last line: circular is "much better", not "perfect".')
S['s1def'] = s

s = new('CONTENT', 'CH 5  ›  5.1.2 Why should a manufacturing engineer care?', 'Most circular decisions are made by engineers')
card(s, 0.6, 1.7, 4.6, 2.6, YT)
tb(s, 0.85, 1.85, 4.1, 2.3, [[('“Most of a product’s environmental impact is decided at the ', {}), ('design stage', {'b': True, 'c': GOLD}), ('.”', {})],
                             [('European Commission', {'i': True, 'c': GREY, 's': 13})]], size=19, spacing=10, anchor='m')
tb(s, 5.55, 1.65, 7.1, 0.4, [[('Engineers shape circularity through…', {'b': True, 'c': NAVY})]], size=16)
rows(s, 5.55, 2.1, 7.15, [[B('Product and part design'), ('  and material selection', {})],
                          [B('Process planning'), (',  scrap reduction and recovery', {})],
                          [B('Prototyping and testing'), ('  (Week 9)', {'c': GREY})],
                          [B('Repair, remanufacturing'), ('  and take-back systems', {})],
                          [B('Wastewater treatment'), ('  and water reuse (Week 9)', {'c': GREY})]], gap=0.46, d=0.38, size=14)
card(s, 0.6, 4.6, 12.1, 2.05, RT)
tb(s, 0.9, 4.7, 11.5, 1.85, [[('COMMON MISTAKE:  “Circular economy = recycling”', {'b': True, 'c': DKRED, 's': 16})],
    [('Recycling is only one part, and it sits near the bottom of the value ladder. When a product is shredded, the work and energy used to shape it are lost. '
      'Repairing or remanufacturing usually keeps much more value.', {})],
    [('Always ask “Can we keep the product or part in use?” ', {'b': True}), ('before', {'b': True, 'c': DKRED}), (' you ask “Can we recycle it?”', {'b': True})]],
   size=15, spacing=6)
notes(s, '[Bloom: C2, 3 min] Circularity is not only a job for waste collectors or the government. Engineers decide whether a product is easy '
         'or hard to repair, reuse or recycle.\nCommon mistake: CE = recycling. Recycling is near the bottom of the ladder (Set 2).')
S['s1why'] = s

S['s1think'] = think('Which choice keeps MORE value?', [
    [('For each pair, choose the option that keeps more value:', {'c': WHITE, 'b': True})],
    [('A   ', {'b': True, 'c': YELLOW}), ('Shred an old drill, or replace its worn motor brush?', {})],
    [('B   ', {'b': True, 'c': YELLOW}), ('Melt used pallets, or reuse them?', {})],
    [('C   ', {'b': True, 'c': YELLOW}), ('Scrap a worn gearbox, or remanufacture it?', {})],
    [('D   ', {'b': True, 'c': YELLOW}), ('Burn waste paper, or recycle it?', {})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 1', image='drill_glued.jpg')
s = answer(1, 'Answer: keep it working first, recycle last')
ans = [('A', 'Replace the brush', 'Repair keeps the whole drill working. Shredding keeps only the material.'),
       ('B', 'Reuse the pallets', 'Same job again, no melting energy.'),
       ('C', 'Remanufacture', 'Rebuilt to like-new with a warranty. The casting and machining are kept.'),
       ('D', 'Recycle the paper', 'The fibres come back as paper. Burning keeps only the energy.')]
for i, (k, a, why) in enumerate(ans):
    y = 1.75 + i * 0.95
    num(s, 0.6, y, 0.6, k, fill=GREEN, size=17)
    tb(s, 1.4, y - 0.05, 7.0, 0.7, [[(a + ' ✓   ', {'b': True, 'c': DKGREEN}), (why, {})]], size=15, anchor='m')
card(s, 8.75, 1.7, 3.95, 3.7, NAVY, line=None)
tb(s, 9.0, 1.9, 3.5, 3.3, [[('THE RULE', {'b': True, 'c': YELLOW, 's': 13})],
                           [('The smaller the loop, the more value is kept.', {'b': True, 'c': WHITE, 's': 20})],
                           [('Repair → reuse → remanufacture → recycle → recover', {'c': DIMTXT, 's': 14})]], spacing=10, anchor='m')
card(s, 0.6, 5.65, 12.1, 1.0, GT)
tb(s, 0.9, 5.65, 11.5, 1.0, [[('Next (Set 2): ', {'b': True, 'c': DKGREEN}), ('this rule becomes a ladder with ten rungs, R0 to R9.', {})]], size=15, anchor='m')
notes(s, '[Answer, 2 min] In every pair the option that keeps the product or part working wins. D is a trick: both options are low on the ladder, '
         'but recycling (R8) still keeps more value than burning for energy (R9).')
S['s1ans'] = s

# ================================================================ SET 2
S['div2'] = divider(2, 'The Value Ladder: 6R to 9R', vid(2), '5:48', 'The smaller the loop, the more value is kept.',
                    ['The 6R framework (Table 5.1)', 'The 9R ladder: three bands, R0 to R9', 'Perlis: rice husk as cement kiln fuel',
                     'Narrow, slow and close the loop', 'Pause & Try 8.1: place five actions on the ladder'])

s = new('CONTENT', 'CH 5  ›  5.2 The value ladder', 'Table 5.1  The 6R framework')
tbl(s, 0.6, 1.7, [2.4, 4.85, 4.85], [
    ['6R strategy', 'Main idea', 'Factory example'],
    ['Redesign', 'Change the product so it is easier to repair, reuse and recover', 'Replace glued joints with standard screws'],
    ['Reduce', 'Use less material, energy and water per product', 'Optimise a bracket so it needs 15% less steel'],
    ['Reuse', 'Use the product or part again for the same job', 'Returnable steel pallets and plastic crates'],
    ['Remanufacture', 'Rebuild used products to a like-new standard, with a warranty', 'Remanufactured engines, pumps and alternators'],
    ['Recycle', 'Process waste back into raw material', 'Remelt clean aluminium offcuts into billets'],
    ['Recover', 'Recover energy from waste that cannot be recycled', 'Burn rice husk as fuel in a cement kiln']], rowh=0.6, size=14)
card(s, 0.6, 6.05, 12.1, 0.6, GT, shadow=False)
tb(s, 0.9, 6.05, 11.5, 0.6, [[('Rule:  ', {'b': True, 'c': DKGREEN}), ('the smaller the loop, the more value is kept. Read the table from top to bottom.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C2, 3 min] Six strategies, ranked by how much value they keep. Ask students for one more factory example per row.')
S['s2six'] = s

s = new('CONTENT', 'CH 5  ›  5.2.1 The 9R ladder', 'Ten rungs: higher rungs keep more value')
pic(s, 'f2.png', 0.6, 1.65, 6.9, 5.0, frame=WHITE)
bands = [('R0–R2', 'Smarter use and making', 'Avoid the need for the product, use it more intensively, or use fewer resources to make it.', GT, DKGREEN),
         ('R3–R7', 'Make products and parts last longer', 'Reuse, repair, refurbish, remanufacture and repurpose.', BT, BLUE),
         ('R8–R9', 'Get value back from materials', 'Recycle materials or recover energy. These are the last options.', RT, DKRED)]
for i, (r, h, d, f, c) in enumerate(bands):
    y = 1.65 + i * 1.62
    card(s, 7.8, y, 4.9, 1.45, f)
    tb(s, 8.05, y + 0.12, 4.45, 1.25, [[(r + '   ', {'b': True, 'c': c, 's': 18}), (h, {'b': True, 'c': NAVY})], [(d, {'s': 14})]], size=16, spacing=5)
tb(s, 7.8, 6.55 - 0.05, 4.9, 0.3, [[('Adapted from Potting et al. (2017)', {'i': True, 'c': GREY})]], size=12)
notes(s, '[Bloom: C2–C4, 4 min] The six Rs from Table 5.1 all sit on this ladder. Teach the three bands first, then the ten rungs.\n'
         'Ask: "Where would leasing a product instead of selling it sit?" (R1 Rethink).')
S['s2nine'] = s

s = new('CONTENT', 'CH 5  ›  Malaysia spotlight', 'Perlis: rice husk as cement kiln fuel (R9 Recover)')
card(s, 0.6, 1.7, 6.6, 4.95, GT)
tb(s, 0.9, 1.9, 6.0, 4.6, [[('THE STORY', {'b': True, 'c': DKGREEN, 's': 13})],
    [('Perlis has many paddy fields, and milling produces large amounts of ', {}), ('rice husk', {'b': True}), ('.', {})],
    [('Since ', {}), ('2007', {'b': True}), (', the CIMA cement plant at ', {}), ('Bukit Ketri, Perlis', {'b': True}),
     (', has used rice husk as an alternative fuel in its kiln.', {})],
    [('The plant can use up to ', {}), ('60% alternative fuels', {'b': True}), (', depending on how much fuel is available.', {})],
    [('The Edge Malaysia, 2024', {'i': True, 'c': GREY, 's': 12})]], size=17, spacing=12)
for i, (h, d, f, c) in enumerate([('Why it matters', 'A farm waste replaces part of the coal the kiln would otherwise burn.', BT, BLUE),
                                  ('Where on the ladder', 'R9 Recover: far better than open burning or landfill, but the husk is burnt only once.', YT, GOLD),
                                  ('A higher rung?', 'Use husk ash as a material: it could keep even more value.', RT, DKRED)]):
    y = 1.7 + i * 1.7
    card(s, 7.5, y, 5.2, 1.55, f)
    tb(s, 7.75, y + 0.12, 4.7, 1.35, [[(h, {'b': True, 'c': c})], [(d, {'s': 15})]], size=16, spacing=5)
notes(s, '[Bloom: C4, 3 min] A local case from our own state. Ask: "Is this circular?" Yes, but low on the ladder (R9).\n'
         'Ask the class to suggest a higher-rung use of rice husk or its ash.')
S['s2cima'] = s

s = new('CONTENT', 'CH 5  ›  5.2.2 Narrow, slow and close', 'Three ways to need less new material')
pic(s, 'f3.png', 2.1, 1.6, 9.1, 3.75, frame=WHITE)
for i, (h, d, f, c) in enumerate([('NARROW  ·  use less', 'Less material and energy per product: resource efficiency (Weeks 6–7).', BT, BLUE),
                                  ('SLOW  ·  use longer', 'Durable design, repair and refurbishment, so fewer new products are needed.', GT, DKGREEN),
                                  ('CLOSE  ·  loop back', 'Take-back, remanufacturing and recycling, so less raw material is mined.', YT, GOLD)]):
    x = 0.6 + i * 4.1
    card(s, x, 5.5, 3.9, 1.2, f)
    tb(s, x + 0.2, 5.55, 3.5, 1.1, [[(h, {'b': True, 'c': c})], [(d, {'s': 13})]], size=15, spacing=4, anchor='m')
notes(s, '[Bloom: C2, 3 min] Bocken et al. (2016). Efficiency (narrowing) matters, but it is not enough on its own: a super-efficient product '
         'that breaks after one year and cannot be repaired still ends up as waste. A good circular design usually combines all three.')
S['s2nsc'] = s

S['s2think'] = think('Pause & Try 8.1: which rung?', [
    [('Write the R number for each action:', {'c': WHITE, 'b': True})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('A factory stops printing a paper manual for every machine and puts it online.', {})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('A worn water pump is stripped, rebuilt to the original specification and sold with a new warranty.', {})],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('Wooden pallets from a supplier are used again to ship finished goods.', {})],
    [('(d)  ', {'b': True, 'c': YELLOW}), ('Used PET bottles are shredded and washed into flakes.', {})],
    [('(e)  ', {'b': True, 'c': YELLOW}), ('A company rents out power tools by the day instead of selling them.', {})]],
    '⏱  5 min', 'PAUSE & TRY 8.1  ·  SET 2', image='f2.png', size=16)
s = answer(2, 'Answer: R0, R6, R3, R8, R1')
tbl(s, 0.6, 1.7, [0.7, 2.6, 8.8], [
    ['', 'Rung', 'Why'],
    ['(a)', 'R0 Refuse', 'The paper manual is no longer needed at all: the best option.'],
    ['(b)', 'R6 Remanufacture', 'Rebuilt to the original specification and sold with a warranty.'],
    ['(c)', 'R3 Reuse', 'Same product, same job, used again without rebuilding.'],
    ['(d)', 'R8 Recycle', 'The bottles become a material (flakes); the product shape is lost.'],
    ['(e)', 'R1 Rethink', 'A product-service system: the tool is used more intensively by many people.']], rowh=0.68, size=15)
card(s, 0.6, 6.0, 12.1, 0.65, YT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('Tip: ', {'b': True, 'c': GOLD}), ('“rebuilt + warranty” = remanufacture.  “Used again as it is” = reuse.  “Shredded or melted” = recycle.', {})]], size=15, anchor='m')
notes(s, '[Answer, 3 min] Common confusion: (b) is not repair (R4), because the pump is fully stripped and rebuilt to the original specification '
         'and sold with a warranty. (e) is R1: renting means fewer tools serve more users.')
S['s2ans'] = s

# ================================================================ SET 3
S['div3'] = divider(3, 'Circular Economy in Malaysia', vid(3), '5:44', 'Circular economy is becoming policy and law, in Malaysia and in our export markets.',
                    ['Five policies an engineer should know (Table 5.2)', 'EPR for packaging: voluntary 2026, mandatory 2030',
                     'EU rules for exporters: ESPR, Digital Product Passport, Right to Repair', 'Heng Hiap Industries: closing the loop'])

s = new('CONTENT', 'CH 5  ›  5.3 Circular economy in Malaysia and beyond', 'Table 5.2  Key circular economy policies')
tbl(s, 0.6, 1.65, [3.6, 4.6, 3.9], [
    ['Policy', 'What it says (simplified)', 'What it means for engineers'],
    ['Circular Economy Blueprint for Solid Waste in Malaysia 2025–2035 (KPKT, 2024)', 'National plan to cut waste to landfill and grow recycling and reuse, with 20 key initiatives', 'More pressure to reduce, sort and recover factory waste'],
    ['Extended Producer Responsibility (EPR) for packaging', 'Producers pay to collect and recover their packaging. Voluntary from 2026, planned to be mandatory from 2030', 'Design packaging that is easy to recycle; track how much you put on the market'],
    ['MITI Circular Economy Policy Framework (supports NIMP 2030)', 'Resource efficiency, remanufacturing and industrial symbiosis in factories', 'Opportunities for remanufacturing and waste-to-resource projects'],
    ['EU Ecodesign for Sustainable Products Regulation (ESPR), since July 2024', 'Rules on durability, repairability and recycled content; many products need a Digital Product Passport', 'Exporters to Europe must provide product and material data'],
    ['EU Right to Repair Directive (EU) 2024/1799', 'Makes repair easier and more attractive for EU consumers', 'Design for spare parts, repair access and repair information']], rowh=0.8, size=13)
notes(s, '[Bloom: C2, 4 min] Two Malaysian policies (Blueprint, EPR), one Malaysian framework for factories (MITI), two EU rules that matter to '
         'Malaysian exporters. EPR first phase covers plastic, paper, aluminium, glass, metal and cartons.')
S['s3tab'] = s

s = new('CONTENT', 'CH 5  ›  5.3 Policy timeline', 'From voluntary to law: what is coming, and when')
line(s, 0.9, 3.05, 12.4, 3.05, NAVY, 3)
evs = [('2024', 'Blueprint published (KPKT). EU ESPR in force (July). EU Right to Repair Directive.', BT, BLUE),
       ('2025', 'Blueprint period starts (2025–2035).', GT, DKGREEN),
       ('2026', 'EPR for packaging: voluntary phase.', YT, GOLD),
       ('2030', 'EPR planned to be mandatory. NIMP 2030 targets.', RT, DKRED),
       ('2035', 'End of the Blueprint period.', LT, NAVY)]
for i, (yr, d, f, c) in enumerate(evs):
    x = 0.6 + i * 2.45
    card(s, x + 0.85, 2.8, 0.5, 0.5, c, line=None, shadow=False, shape='oval')
    tb(s, x, 1.8, 2.2, 0.8, [[(yr, {'b': True, 'c': c})]], size=30, align='c', anchor='b')
    card(s, x, 3.55, 2.2, 2.0, f)
    tb(s, x + 0.15, 3.65, 1.9, 1.8, d, size=14)
card(s, 0.6, 5.85, 12.1, 0.8, NAVY, line=None)
tb(s, 0.9, 5.85, 11.5, 0.8, [[('For a design engineer: ', {'b': True, 'c': YELLOW}),
                              ('a product you design today will be sold under these rules. Design for repair, data and recycling now.', {'c': WHITE})]], size=16, anchor='m')
notes(s, '[Bloom: C2, 2 min] Products designed now will still be on the market in 2030. That is why policy matters to design engineers, '
         'not only to managers.')
S['s3time'] = s

s = new('CONTENT', 'CH 5  ›  Malaysia spotlight', 'Heng Hiap Industries: closing the loop')
card(s, 0.6, 1.7, 7.2, 4.95, GT)
tb(s, 0.9, 1.9, 6.6, 4.6, [[('THE STORY', {'b': True, 'c': DKGREEN, 's': 13})],
    [('A Malaysian plastic recycler founded in ', {}), ('2002', {'b': True}), ('. It collects plastic waste, including ocean-bound plastic, '
      'and turns it into recycled pellets (', {}), ('rPP, rPE, rPET', {'b': True}), (') for packaging, apparel and furniture brands.', {})],
    [('Uses both ', {}), ('mechanical', {'b': True}), (' recycling (sort, wash, melt) and ', {}), ('chemical', {'b': True}),
     (' recycling (break plastic down into basic chemicals and fuel).', {})],
    [('First company in the world audited under the Ocean Bound Plastic standard. In 2026, the first integrated mechanical and chemical '
      'plastic recycler in Southeast Asia to receive ', {}), ('B Corp', {'b': True}), (' certification.', {})],
    [('MIDA; Business Today, 2026', {'i': True, 'c': GREY, 's': 12})]], size=15, spacing=10)
card(s, 8.1, 1.7, 4.6, 4.95, NAVY, line=None)
tb(s, 8.35, 1.9, 4.1, 4.6, [[('LESSON FOR DESIGNERS', {'b': True, 'c': YELLOW, 's': 13})],
    [('Recycling works best when products use ', {'c': WHITE}), ('clean, single materials', {'b': True, 'c': YELLOW}), (' that are easy to sort.', {'c': WHITE})],
    [('A recycler cannot fix a product that was designed to be mixed and glued.', {'c': DIMTXT})],
    [('→ Design for Recycling, Set 4', {'b': True, 'c': WHITE})]], size=17, spacing=12, anchor='m')
notes(s, '[Bloom: C2, 3 min] This is closing the loop (R8). Link forward: the recycler depends on the designer. Mixed and glued materials '
         'make recycling hard, which is the common mistake in Set 4.')
S['s3hhi'] = s

S['s3think'] = think('Match each statement to the right policy', [
    [('Choose from: EPR · EU ESPR · CE Blueprint · MITI framework · EU Right to Repair', {'c': WHITE, 'b': True})],
    [('A   ', {'b': True, 'c': YELLOW}), ('Producers pay to collect their packaging after use.', {})],
    [('B   ', {'b': True, 'c': YELLOW}), ('A digital passport for products sold in Europe.', {})],
    [('C   ', {'b': True, 'c': YELLOW}), ('A national plan with 20 key initiatives.', {})],
    [('D   ', {'b': True, 'c': YELLOW}), ('Industrial symbiosis and remanufacturing in factories.', {})],
    [('E   ', {'b': True, 'c': YELLOW}), ('Easier repair for customers.', {})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 3')
s = answer(3, 'Answer: spot the key words')
tbl(s, 0.6, 1.7, [0.7, 3.2, 8.2], [
    ['', 'Policy', 'Key words to spot'],
    ['A', 'EPR for packaging', '“Producers pay” for collecting and recovering packaging'],
    ['B', 'EU ESPR', '“Digital Product Passport”: durability, repairability, recycled content'],
    ['C', 'CE Blueprint 2025–2035', '“National plan”, “20 key initiatives”, KPKT'],
    ['D', 'MITI CE Policy Framework', '“Factories”: resource efficiency, remanufacturing, industrial symbiosis'],
    ['E', 'EU Right to Repair', '“Repair easier” for consumers: spare parts, access, information']], rowh=0.7, size=15)
card(s, 0.6, 6.0, 12.1, 0.65, GT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('Industrial symbiosis: ', {'b': True, 'c': DKGREEN}), ('the waste of one factory becomes the raw material of another.', {})]], size=15, anchor='m')
notes(s, '[Answer, 2 min] Ask students which policy would affect their own internship company first.')
S['s3ans'] = s

# ================================================================ SET 4
S['div4'] = divider(4, 'Designing for a Circular Economy', vid(4), '5:51', 'Most repair and recycling problems are designed in, so they can be designed out.',
                    ['Same job, two drills: linear vs circular', 'Eight circular design strategies (Table 5.3)',
                     'Real examples: Caterpillar, Framework, Signify, Malaysian reman', 'The circular design workflow', 'Case Study 5.1: CNC enclosure'])

s = new('CONTENT', 'CH 5  ›  5.4.1 Linear vs circular product design', 'Same job, two designs: the cordless drill')
pic(s, 'drill_both.jpg', 0.6, 1.65, 6.3, 3.6, frame=WHITE)
tb(s, 0.6, 5.35, 6.3, 0.5, [[('Figure 5.4: linear, glued drill (left) and circular, modular drill (right). Illustrative image (AI-generated).', {'i': True, 'c': GREY})]], size=12)
box(s, 7.2, 1.65, 5.5, 2.45, 'Linear drill', [
    [('•  Hidden plastic clips: casing cracks when opened', {})], [('•  Glue holds battery cells and casing', {})],
    [('•  Tangled, soldered wires; mixed plastics', {})],
    [('A ', {}), ('RM15', {'b': True}), (' brush wears out → a ', {}), ('RM450', {'b': True}), (' tool is thrown away', {})]], fill=RT, hc=DKRED, size=14)
box(s, 7.2, 4.25, 5.5, 2.4, 'Circular drill', [
    [('•  Aluminium body + grip of one plastic type', {})], [('•  Slide-out battery; replaceable motor and chuck', {})],
    [('•  One set of identical screws, one screwdriver', {})],
    [('Repair the worn part, then sort every part by material', {'b': True})]], fill=GT, hc=DKGREEN, size=14)
notes(s, '[Bloom: C4, 4 min] Let students spot the differences in the picture before you list them. Every problem on the left was a design '
         'decision: clips, glue, solder, mixed plastics. Every fix on the right is also a design decision.')
S['s4drill'] = s

s = new('CONTENT', 'CH 5  ›  5.4.2 Eight circular design strategies', 'Table 5.3  Strategy, simple rule, example and rung')
tbl(s, 0.6, 1.6, [2.7, 4.5, 3.5, 1.4], [
    ['Strategy', 'Simple design rule', 'Example', '9R rung'],
    ['Durability', 'Strong, wear-resistant materials; avoid sharp corners that crack', 'Hardened gears; corrosion-resistant coating', 'Slows loop'],
    ['Repair', 'Parts that wear out behind an easy-open cover; standard parts', 'Replaceable battery, filter or brushes', 'R4'],
    ['Disassembly', 'Screws and clips instead of glue and welds; one screw type', 'Framework laptop: one screwdriver', 'R3–R8'],
    ['Recycling', 'Single, identifiable materials; plastic ID codes; no paint on plastic', 'Mono-material PP housing', 'R8'],
    ['Remanufacturing', 'Core parts strong enough to be rebuilt many times', 'Caterpillar engine and hydraulic parts', 'R6'],
    ['Modularity and upgrade', 'Modules with standard connections', 'Swap a faster processor or new battery', 'R3–R5'],
    ['Material efficiency', 'Use only the material the job needs; reduce scrap', 'Optimised bracket; nested laser cutting', 'R2'],
    ['Product-service system', 'Sell the service; the maker keeps ownership', 'Signify “Light as a Service”', 'R1']], rowh=0.56, size=12)
notes(s, '[Bloom: C2–C3, 5 min] You do not need all eight for every product. Choose the ones that solve the product’s main problem.\n'
         'Quick check: which strategies would fix the linear drill? (Repair, disassembly, recycling, modularity.)')
S['s4tab'] = s

s = new('CONTENT', 'CH 5  ›  Real examples', 'Circular design is already business')
ex = [('Remanufacturing · Caterpillar', 'Takes back used engines and parts (“cores”), rebuilds them to like-new and sells them with a warranty. '
       'Reports about 65–87% less energy and 80–90% less new material than making new.', BT, BLUE),
      ('Remanufacturing · Malaysia', 'Rebuilding commercial vehicles and remanufacturing starters, alternators and gearboxes since the 1970s. '
       'Could become a regional hub; quality control and counterfeit parts are still challenges.', GT, DKGREEN),
      ('Design for repair · Framework Laptop', 'The user can replace the battery, screen, keyboard, ports and mainboard. '
       'iFixit gave it a repairability score of 10 out of 10.', YT, GOLD),
      ('Product-service · Signify at Schiphol', 'The airport pays for light, not lamps. Signify still owns the fittings, so it has a reason '
       'to make them last and to reuse or recycle the parts.', RT, DKRED)]
for i, (h, d, f, c) in enumerate(ex):
    x, y = 0.6 + (i % 2) * 6.15, 1.7 + (i // 2) * 2.5
    box(s, x, y, 5.95, 2.3, h, [[(d, {})]], fill=f, hc=c, size=15)
notes(s, '[Bloom: C2, 3 min] Four strategies in action. Ask: "Why would Signify want lamps that last longer, when it could sell more lamps?" '
         '(Because it keeps ownership: longer life = lower cost for Signify.)')
S['s4ex'] = s

s = new('CONTENT', 'CH 5  ›  Common mistake', 'Mixing materials permanently')
card(s, 0.6, 1.7, 7.4, 2.2, RT)
tb(s, 0.9, 1.85, 6.8, 1.95, [[('COMMON MISTAKE', {'b': True, 'c': DKRED, 's': 14})],
    [('“Just use recycled material.” ', {'b': True}), ('If a plastic part is glued to metal, painted, or made from a blend of plastics, '
      'it is very hard to recycle, even if it contains recycled material.', {})]], size=16, spacing=8)
tb(s, 0.6, 4.15, 7.4, 0.4, [[('Three design rules instead', {'b': True, 'c': NAVY})]], size=16)
rows(s, 0.6, 4.6, 7.4, [[B('Separate'), (' the materials', {})], [B('Identify'), (' them: material codes on every plastic part', {})],
                        [B('Join'), (' them in ways that can be undone: screws, clips, latches', {})]], gap=0.68, d=0.48, size=15)
pic(s, 'drill_glued.jpg', 8.35, 1.7, 4.35, 4.95, frame=WHITE)
notes(s, '[Bloom: C4, 2 min] Recycled content is good, but recyclability is decided by how the materials are joined. '
         'Point at the glued drill: glue + mixed plastics = hard to recycle, whatever the material.')
S['s4mix'] = s

s = new('CONTENT', 'CH 5  ›  5.4.3 The circular design workflow', 'Eight stages: test before you finalise')
pic(s, 'f6.png', 0.6, 1.65, 12.1, 4.55, frame=WHITE)
card(s, 0.6, 6.0 + 0.3, 12.1, 0.6, YT, shadow=False)
tb(s, 0.9, 6.3, 11.5, 0.6, [[('Notice: ', {'b': True, 'c': GOLD}), ('prototyping and testing (Stage 5) come before the design is finalised. That is Week 9.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C3, 2 min] Walk through the eight stages. The design is only a claim until it is tested: this is the bridge to Week 9.')
S['s4flow'] = s

s = new('CONTENT', 'CH 5  ›  5.4.4 Case Study 5.1', 'Redesigning a CNC machine enclosure')
cs = [('The problem', ['Panels are welded and riveted; windows are glued in.', 'A forklift dents one panel → replace the whole welded assembly.',
                       'Glued rubber and plastic contaminate the steel at recycling.'], RT, DKRED),
      ('The circular redesign', ['Bolt-together panels with one standard bolt size.', 'Windows in removable rubber gasket frames, no glue.',
                                 'Material codes on every plastic part; better laser-cut nesting.'], GT, DKGREEN),
      ('The trade-off (illustrative)', ['More parts; about 12% longer to assemble.', 'Repair downtime cut by about two thirds.',
                                        'Almost all steel recovered cleanly. Must still meet machine-guarding rules.'], YT, GOLD)]
for i, (h, pts, f, c) in enumerate(cs):
    x = 0.6 + i * 4.1
    box(s, x, 1.65, 3.9, 3.35, h, [[('•  ' + p, {})] for p in pts], fill=f, hc=c, size=16, hsize=17)
card(s, 0.6, 5.2, 12.1, 1.45, NAVY, line=None)
tb(s, 0.9, 5.25, 11.5, 1.35, [[('UniMAP SPOTLIGHT  ·  CEGeoGTech', {'b': True, 'c': YELLOW, 's': 13})],
    [('Fly ash from coal power stations, often sent to landfill, is turned into ', {'c': WHITE}), ('geopolymer concrete and mortar', {'b': True, 'c': YELLOW}),
     ('. One industry’s waste becomes another’s raw material: industrial symbiosis, “waste-to-wealth”.', {'c': WHITE})]], size=15, spacing=5, anchor='m')
notes(s, '[Bloom: C4–C5, 4 min] The numbers in Case Study 5.1 are illustrative values for teaching, not data from a real company.\n'
         'Ask: "Is 12% longer assembly worth it?" Good answers weigh assembly time against repair downtime, material recovery and safety.')
S['s4case'] = s

S['s4think'] = think('Which design strategy is each example?', [
    [('Name the strategy from Table 5.3:', {'c': WHITE, 'b': True})],
    [('A   ', {'b': True, 'c': YELLOW}), ('The battery sits behind an easy-open cover.', {})],
    [('B   ', {'b': True, 'c': YELLOW}), ('One screw type is used instead of glue.', {})],
    [('C   ', {'b': True, 'c': YELLOW}), ('A mono-material PP housing marked with its ID code.', {})],
    [('D   ', {'b': True, 'c': YELLOW}), ('The company sells light, not lamps.', {})],
    [('E   ', {'b': True, 'c': YELLOW}), ('Core parts strong enough to be rebuilt many times.', {})]], '⏱  3 min', 'PAUSE & TRY  ·  SET 4', image='drill_modular.jpg')
s = answer(4, 'Answer: name the strategy')
tbl(s, 0.6, 1.7, [0.7, 3.4, 1.6, 6.4], [
    ['', 'Strategy', 'Rung', 'The clue'],
    ['A', 'Design for repair', 'R4', 'The part that wears out is easy to reach and replace'],
    ['B', 'Design for disassembly', 'R3–R8', 'Joints can be undone with one tool'],
    ['C', 'Design for recycling', 'R8', 'One material, clearly identified'],
    ['D', 'Product-service system', 'R1', 'The maker keeps ownership and sells the service'],
    ['E', 'Design for remanufacturing', 'R6', 'Cores survive many rebuild cycles']], rowh=0.7, size=15)
card(s, 0.6, 6.0, 12.1, 0.65, GT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('Tip: ', {'b': True, 'c': DKGREEN}), ('in a written answer, always name the strategy AND the feature it changes.', {})]], size=15, anchor='m')
notes(s, '[Answer, 2 min] B is sometimes answered as "repair". Accept it only if the student explains repair access; the main strategy is disassembly.')
S['s4ans'] = s

# ================================================================ SET 5
u5 = vid(5)
S['div5'] = divider(5, 'Measuring Circularity (Part 1)', u5 or PLAYLIST, '5:13', '“Eco-friendly” means little unless you can measure the improvement.',
                    ['Four indicators: recovery, reuse, waste and disassembly time', 'Watch the definition: denominator, gross vs net',
                     'One score for a product: MCI and ISO 59020', 'Worked Example 5.1: aluminium extrusion scrap'], pending=u5 is None)

s = new('CONTENT', 'CH 5  ›  5.5 Measuring circularity', 'Four simple indicators')
ind = [('5.1', 'Material recovery rate', 'Mass of material recovered', 'Mass of waste generated', 'How much of our waste is recovered?', GT, DKGREEN),
       ('5.2', 'Product reuse rate', 'Number of products reused', 'Number of products collected', 'Of the products collected, how many are really reused?', BT, BLUE),
       ('5.3', 'Waste reduction', 'Waste before − Waste after', 'Waste before', 'How much did the waste go down?', YT, GOLD),
       ('5.4', 'Disassembly time reduction', 'Time before − Time after', 'Time before', 'How much faster is it to take apart?', RT, DKRED)]
for i, (eq, h, top, bot, q, f, c) in enumerate(ind):
    x, y = 0.6 + (i % 2) * 6.15, 1.65 + (i // 2) * 2.55
    card(s, x, y, 5.95, 2.35, f)
    tb(s, x + 0.25, y + 0.12, 5.45, 0.45, [[(h, {'b': True, 'c': c}), (f'   Eq. {eq}', {'c': GREY, 's': 13})]], size=17)
    tb(s, x + 0.25, y + 0.62, 1.3, 0.95, [[B('% =')]], size=20, color=NAVY, anchor='m')
    tb(s, x + 1.4, y + 0.6, 3.4, 0.45, [[B(top)]], size=15, color=NAVY, align='c', anchor='b')
    line(s, x + 1.5, y + 1.1, x + 4.7, y + 1.1, NAVY, 1.5)
    tb(s, x + 1.4, y + 1.15, 3.4, 0.45, [[B(bot)]], size=15, color=NAVY, align='c')
    tb(s, x + 4.8, y + 0.62, 1.0, 0.95, [[B('× 100')]], size=15, color=NAVY, anchor='m')
    tb(s, x + 0.25, y + 1.75, 5.45, 0.5, [[(q, {'i': True})]], size=14, color=INK)
notes(s, '[Bloom: C3, 4 min] Four equations from the notes. Write each one on the board with the question it answers.\n'
         'Week 9 adds two more indicators for water.')
S['s5ind'] = s

s = new('CONTENT', 'CH 5  ›  Watch the definition', 'Say exactly what you measured')
rules = [('Check the denominator', 'Recovery rate divides by the waste generated, not by total production. “Recovered as a share of output” is a different number.', BT, BLUE),
         ('Gross or net?', 'Gross carbon avoided ignores the energy to reprocess the scrap. Net subtracts it. Say which one you report.', YT, GOLD),
         ('Compare like with like', 'Before and after values must be for the same output and the same time period.', GT, DKGREEN),
         ('One number is not the whole story', 'A product can be quick to take apart and still have parts nobody can reuse. Use several indicators.', RT, DKRED)]
for i, (h, d, f, c) in enumerate(rules):
    x, y = 0.6 + (i % 2) * 6.15, 1.65 + (i // 2) * 1.95
    box(s, x, y, 5.95, 1.8, h, [[(d, {})]], fill=f, hc=c, size=14)
card(s, 0.6, 5.65, 12.1, 1.0, NAVY, line=None)
tb(s, 0.9, 5.65, 11.5, 1.0, [[('One score for a whole product:  ', {'b': True, 'c': YELLOW}),
    ('the Material Circularity Indicator (MCI), from 0 (fully linear) to 1 (fully circular). ISO 59020:2024 gives guidance on measuring circularity. '
     'Know that it exists; no MCI calculation in this course.', {'c': WHITE})]], size=14, anchor='m')
notes(s, '[Bloom: C4, 3 min] These four rules are where most marks are lost in calculations. The MCI (Ellen MacArthur Foundation and Granta Design) '
         'combines recycled or reused input, recovery at end of life and product life compared with an average product.')
S['s5def'] = s

s = new('CONTENT', 'CH 5  ›  Worked Example 5.1', 'Scrap recovery at an aluminium extrusion line')
card(s, 0.6, 1.65, 4.6, 5.0, NAVY, line=None)
tb(s, 0.85, 1.8, 4.1, 4.7, [[('GIVEN (per shift)', {'b': True, 'c': YELLOW, 's': 13})],
    [('Profiles produced   ', {'c': DIMTXT}), ('800 kg', {'b': True, 'c': WHITE})],
    [('Offcuts and chips   ', {'c': DIMTXT}), ('180 kg', {'b': True, 'c': WHITE})],
    [('Clean scrap recovered   ', {'c': DIMTXT}), ('135 kg', {'b': True, 'c': WHITE})],
    [('Primary aluminium   ', {'c': DIMTXT}), ('16 kg CO₂e/kg', {'b': True, 'c': WHITE})],
    [('Remelting clean scrap   ', {'c': DIMTXT}), ('0.6 kg CO₂e/kg', {'b': True, 'c': WHITE})],
    [('Illustrative carbon factors', {'i': True, 'c': DIMTXT, 's': 12})]], size=16, spacing=12)
steps = [[('(a)  Recovery rate = 135 ÷ 180 × 100 = ', {}), ('75%', {'b': True, 'c': DKGREEN})],
         [('(b)  Recovered ÷ output = 135 ÷ 800 × 100 = ', {}), ('16.9%', {'b': True, 'c': DKGREEN}), ('  (different denominator!)', {'c': GREY, 's': 13})],
         [('(c)  Gross avoided = 135 × 16 = ', {}), ('2,160 kg CO₂e', {'b': True, 'c': DKGREEN})],
         [('       Net avoided = 135 × (16 − 0.6) = ', {}), ('2,079 kg CO₂e', {'b': True, 'c': DKGREEN})]]
for i, st in enumerate(steps):
    y = 1.65 + i * 0.85
    card(s, 5.5, y, 7.2, 0.72, GT if i != 1 else BT, shadow=False)
    tb(s, 5.75, y, 6.8, 0.72, [st], size=16, anchor='m')
card(s, 5.5, 5.15, 7.2, 1.5, YT)
tb(s, 5.75, 5.2, 6.8, 1.4, [[('Meaning: ', {'b': True, 'c': GOLD}), ('three quarters of the scrap is recovered. Remelting needs only a small fraction of the energy '
                                                               'of primary aluminium. The remaining ', {}), ('45 kg', {'b': True}), (' is the next target.', {})]], size=15, anchor='m')
notes(s, '[Bloom: C3, 5 min] Work it on the board in four lines: formula, numbers, answer with unit, meaning.\n'
         '(a) and (b) use the same 135 kg but different denominators, so they are different measures. (c) Net = gross minus the remelting carbon.')
S['s5we'] = s

S['s5think'] = think('A machining cell measures its scrap', [
    [('A machining cell generates ', {}), ('160 kg', {'b': True, 'c': YELLOW}), (' of scrap per day and recovers ', {}),
     ('136 kg', {'b': True, 'c': YELLOW}), (' per day. After a new cutting layout, scrap falls to ', {}), ('112 kg', {'b': True, 'c': YELLOW}), (' per day.', {})],
    [('1.  ', {'b': True, 'c': YELLOW}), ('Calculate the material recovery rate before the change.', {})],
    [('2.  ', {'b': True, 'c': YELLOW}), ('Calculate the waste reduction after the new layout.', {})],
    [('Show the formula, the numbers, the answer and one sentence on what it means.', {'i': True})]], '⏱  4 min', 'PAUSE & TRY  ·  SET 5')
s = answer(5, 'Answer: 85% recovered, 30% less waste')
rows(s, 0.6, 1.8, 7.6, [[B('Recovery rate'), (' = 136 ÷ 160 × 100 = ', {}), ('85%', {'b': True, 'c': DKGREEN})],
                        [B('Waste reduction'), (' = (160 − 112) ÷ 160 × 100 = ', {}), ('30%', {'b': True, 'c': DKGREEN})],
                        [B('Meaning: '), ('most scrap was already recovered; the new layout removes 48 kg/day at the source.', {})]], gap=0.95, d=0.55, size=16)
card(s, 8.6, 1.7, 4.1, 3.0, NAVY, line=None)
tb(s, 8.85, 1.85, 3.6, 2.7, [[('WHY BOTH?', {'b': True, 'c': YELLOW, 's': 13})],
    [('Reducing waste at the source (narrow) is higher on the ladder than recovering it after (close).', {'c': WHITE})]], size=16, spacing=8, anchor='m')
card(s, 0.6, 5.0, 12.1, 1.65, YT)
tb(s, 0.9, 5.05, 11.5, 1.55, [[('Check: ', {'b': True, 'c': GOLD}), ('both values use the same period (per day). If the output changed with the new layout, '
                                                             'compare waste per part instead (compare like with like).', {})]], size=15, anchor='m')
notes(s, '[Answer, 3 min] Mark scheme habit: formula (1), numbers (1), answer with unit (1), meaning (1).')
S['s5ans'] = s

# ================================================================ RECAP
s = new('CONTENT', 'CH 5  ›  Week 8 summary', 'Week 8 in seven points')
pts = [[B('Linear wastes value. '), ('Only 6.9% of materials come from secondary sources.', {})],
       [B('Circular = keep in use at highest value. '), ('Much more than recycling.', {})],
       [B('6R and 9R rank the options. '), ('Smaller loops keep more value.', {})],
       [B('Narrow, slow, close. '), ('Use less, use longer, loop back.', {})],
       [B('Policy is coming: '), ('CE Blueprint 2025–2035, EPR mandatory from 2030, MITI, EU rules.', {})],
       [B('Design makes it circular: '), ('durability, repair, disassembly, recycling, reman, modules, efficiency, PSS.', {})],
       [B('Measure it, '), ('and always state your definitions.', {})]]
rows(s, 0.6, 1.7, 8.0, pts, gap=0.7, d=0.5, size=15)
card(s, 8.95, 1.7, 3.75, 4.95, NAVY, line=None)
tb(s, 9.2, 1.9, 3.3, 4.6, [[('EXIT TICKET', {'b': True, 'c': YELLOW, 's': 13})],
    [('Write ONE design change that would make a product you use every day more circular.', {'b': True, 'c': WHITE, 's': 17})],
    [('Name the strategy and the 9R rung.', {'c': DIMTXT, 's': 14})],
    [('', {'s': 6})], [('NEXT: WEEK 9', {'b': True, 'c': YELLOW, 's': 13})],
    [('A design is only a claim until it is tested: prototyping, then factory water.', {'c': WHITE, 's': 14})]], spacing=8)
notes(s, '[Close, 3 min] Read the seven points. Collect exit tickets: one design change, the strategy and the rung.')
S['recap'] = s

# ================================================================ PRACTICE
s = new('DARK', 'PRACTICE  ·  WEEK 8', 'Practice: write answers that earn full marks')
tb(s, 0.6, 1.75, 7.2, 0.4, [[('In this section', {'b': True})]], size=16, color=YELLOW)
tb(s, 0.6, 2.2, 7.2, 3.2, [[('•  How to answer well: command words and how marks are earned', {})],
                           [('•  Tutorial Questions 8.1, 8.2, 8.4, 8.5, 8.8  (explain, compare, propose, sketch)', {})],
                           [('•  Practice Problems 8.3, 8.6, 8.7  (calculate and interpret)', {})],
                           [('•  A full answer after every question', {})]], size=17, color=DIMTXT, spacing=10)
card(s, 0.6, 4.95, 7.2, 1.4, PILL, line=None, shadow=False)
tb(s, 0.85, 5.05, 6.7, 1.2, [[('HOW TO USE THEM', {'b': True, 'c': YELLOW, 's': 13})],
    [('Try each question on paper first, with the time shown. Then compare your answer with the answer slide.', {'b': True, 'c': WHITE, 's': 16})]], spacing=6)
card(s, 8.3, 1.7, 4.4, 4.65, WHITE, line=None)
for i, (t, f) in enumerate([('Explain', GT), ('Compare', BT), ('Propose', YT), ('Sketch', GT), ('Evaluate', BT), ('Calculate', RT)]):
    x, y = 8.55 + (i % 2) * 2.0, 1.95 + (i // 2) * 1.4
    card(s, x, y, 1.85, 1.15, f, shadow=False)
    tb(s, x, y, 1.85, 1.15, [[B(t)]], size=16, color=NAVY, align='c', anchor='m')
notes(s, '[Practice, 1 min] This section prepares students for written questions. Each question uses a command word; '
         'learn what each command word asks you to do.')
S['pdiv'] = s

s = new('CONTENT', 'PRACTICE  ›  How to answer well', 'Each command word asks for something different')
tbl(s, 0.6, 1.65, [2.3, 5.5], [
    ['Command word', 'What you need to do'],
    ['Explain', 'What it is, plus why or how it works'],
    ['Compare', 'Both options side by side, on the same aspects; a table often helps'],
    ['Propose / Recommend', 'A named strategy, plus how it solves the specific problem in the question'],
    ['Sketch / Construct', 'A labelled diagram with arrows, loops and clear stage names'],
    ['Evaluate / Justify', 'Benefit, plus limitation, plus your judgement (which is better, and why)'],
    ['Calculate', 'Formula, numbers substituted, answer with units, one sentence on what it means']], rowh=0.7, size=15)
card(s, 8.7, 1.65, 4.0, 4.95, NAVY, line=None)
tb(s, 8.95, 1.85, 3.5, 4.6, [[('RULE OF THUMB', {'b': True, 'c': YELLOW, 's': 13})],
    [('A good answer names the idea ', {'c': WHITE}), ('and', {'b': True, 'c': YELLOW}), (' links it to the product, figure or data in the question.', {'c': WHITE})],
    [('A general answer that could apply to any product is a weak answer.', {'c': DIMTXT})],
    [('Always refer to the figure or the numbers given.', {'b': True, 'c': WHITE})]], size=17, spacing=12, anchor='m')
notes(s, '[Bloom: all levels, 3 min] Read the table together. Ask: "What is the difference between Explain and Evaluate?" '
         '(Evaluate needs a judgement: benefit + limitation + which is better.)')
S['pcmd'] = s

s = new('CONTENT', 'PRACTICE  ›  How marks are earned', 'Weak answer vs strong answer')
box(s, 0.6, 1.65, 5.95, 2.1, 'Weak  ✗', [[('“Use recycled material and make it easy to repair.”', {'i': True})],
                                          [('Could apply to any product. No feature, no figure, no rung.', {'c': GREY, 's': 13})]], fill=RT, hc=DKRED, size=16)
box(s, 6.75, 1.65, 5.95, 2.1, 'Strong  ✓', [[('“The battery cells are glued to the casing (Figure 5.4), so replace the glue with a slide-out pack held by a latch. '
                                               'The battery can then be replaced (R4) and recycled separately (R8).”', {'i': True})]], fill=GT, hc=DKGREEN, size=14)
tb(s, 0.6, 3.95, 12.1, 0.4, [[('Where the marks usually go', {'b': True, 'c': NAVY})]], size=16)
mk = [('Propose (per item)', 'name the strategy  +  link to the exact feature  +  how it helps repair or recovery'),
      ('Calculate', 'formula  +  numbers substituted  +  answer with unit  +  one sentence on meaning'),
      ('Sketch / Construct', 'stages named  +  arrows show direction  +  every loop labelled with what happens'),
      ('Compare', 'the same aspects for both options, side by side, then your judgement')]
for i, (h, d) in enumerate(mk):
    y = 4.4 + i * 0.57
    card(s, 0.6, y, 12.1, 0.5, LT if i % 2 else WHITE, shadow=False)
    tb(s, 0.85, y, 11.6, 0.5, [[(h + ':   ', {'b': True, 'c': NAVY}), (d, {})]], size=14, anchor='m')
notes(s, '[3 min] Show the weak and strong answers side by side. The strong answer names the feature from the figure, the fix, and the rung.')
S['pmarks'] = s

# ---- Tutorial Question 8.1
S['q81'] = think('Tutorial Question 8.1: a washing machine', [
    [('A household washing machine is often scrapped after about seven years when its drum bearing fails.', {'c': WHITE})],
    [('Describe how the machine’s journey differs under a ', {}), ('linear', {'b': True, 'c': YELLOW}), (' model and a ', {}),
     ('circular', {'b': True, 'c': YELLOW}), (' model at ', {}), ('THREE (3)', {'b': True, 'c': WHITE}),
     (' life-cycle stages: design, use and end of life.', {}), ('  (6 marks)', {'b': True, 'c': YELLOW})],
    [('State ', {}), ('ONE (1)', {'b': True, 'c': WHITE}), (' way the manufacturer can still earn income under the circular model.', {}), ('  (3 marks)', {'b': True, 'c': YELLOW})]],
    '9 marks  ·  12 min', 'TUTORIAL QUESTION 8.1  ·  COMPARE', size=18)
s = answer(0, 'Answer 8.1: three stages, side by side', kicker='ANSWER  ·  TUTORIAL QUESTION 8.1')
tbl(s, 0.6, 1.65, [1.8, 5.1, 5.2], [
    ['Stage', 'Linear model', 'Circular model'],
    ['Design', 'Bearing sealed inside a welded or glued drum; special parts; no service access', 'Bolted drum unit with a standard, replaceable bearing; service panel; parts marked by material'],
    ['Use', 'When the bearing fails, repair costs more than a new machine, so the owner replaces it', 'Spare parts and repair service available; the machine runs for many more years'],
    ['End of life', 'Landfill, or shredded as mixed scrap; most value lost', 'Taken back; motor and drum remanufactured; steel, copper and plastics recycled separately']], rowh=0.95, size=14)
card(s, 0.6, 5.65, 12.1, 1.0, GT)
tb(s, 0.9, 5.65, 11.5, 1.0, [[('Income (any one): ', {'b': True, 'c': DKGREEN}), ('leasing or pay-per-wash service · selling spare parts and repair services · selling remanufactured machines.', {})]], size=15, anchor='m')
notes(s, '[Answer] 2 marks per stage: 1 for the linear side, 1 for the circular side, each linked to the bearing problem. 3 marks for a named income model, '
         'explained (how the maker earns) and linked to the machine.')
S['a81'] = s

# ---- Tutorial Question 8.2
S['q82'] = think('Tutorial Question 8.2: the cordless drill', [
    [('Refer to Figure 5.4 (the two drills).', {'c': WHITE, 'b': True})],
    [('(i)  ', {'b': True, 'c': YELLOW}), ('Identify ', {}), ('THREE (3)', {'b': True, 'c': WHITE}), (' design features of the conventional drill (left) that block repair or '
     'material recovery. For each feature, propose a specific redesign.', {}), ('  (9 marks)', {'b': True, 'c': YELLOW})],
    [('(ii)  ', {'b': True, 'c': YELLOW}), ('Sketch a labelled flow diagram showing how the redesigned drill can pass through repair, remanufacture and recycling '
     'loops before final disposal.', {}), ('  (6 marks)', {'b': True, 'c': YELLOW})]],
    '15 marks  ·  20 min', 'TUTORIAL QUESTION 8.2  ·  PROPOSE + SKETCH', image='drill_both.jpg', size=16)
s = answer(0, 'Answer 8.2(i): feature → redesign', kicker='ANSWER  ·  TUTORIAL QUESTION 8.2')
tbl(s, 0.6, 1.65, [4.9, 5.4, 1.8], [
    ['Feature that blocks repair or recovery', 'Specific redesign', 'Rung'],
    ['Hidden snap clips that break when opened', 'Standard screws of one type', 'R4 / R3–R8'],
    ['Glue holding the battery cells and casing', 'Slide-out battery pack with a mechanical latch', 'R4, R8'],
    ['Soldered, tangled wires', 'Plug-in connectors', 'R4, R6'],
    ['Mixed, unmarked plastics', 'One type of plastic per part, marked with ID codes', 'R8'],
    ['Motor brushes cannot be reached', 'Access cover so brushes can be replaced', 'R4']], rowh=0.68, size=15)
card(s, 0.6, 5.9, 12.1, 0.75, YT, shadow=False)
tb(s, 0.9, 5.9, 11.5, 0.75, [[('3 marks each: ', {'b': True, 'c': GOLD}), ('feature from the figure (1) + specific redesign (1) + how it enables repair or recovery (1).', {})]], size=15, anchor='m')
notes(s, '[Answer] Any three rows. "Make it modular" alone is too general: the redesign must match the feature.')
S['a82a'] = s

s = answer(0, 'Answer 8.2(ii): a labelled loop diagram', kicker='ANSWER  ·  TUTORIAL QUESTION 8.2')
Y = 3.85; H = 0.85; W = 1.75
chain = [('Make', BT), ('Use', GT), ('Collect /\ntake-back', YT), ('Disassemble', LT), ('Recycle by\nmaterial', BT), ('Residual\ndisposal', RT)]
xs = [0.6 + i * 2.07 for i in range(len(chain))]
for i, ((t, f), x) in enumerate(zip(chain, xs)):
    card(s, x, Y, W, H, f, line=NAVY)
    tb(s, x, Y, W, H, [[B(l)] for l in t.split('\n')], size=14, color=NAVY, align='c', anchor='m', spacing=0)
    if i: arrow(s, xs[i - 1] + W, Y + H / 2, x, Y + H / 2, NAVY)
# repair loop above Use
card(s, xs[1] - 0.15, 2.1, W + 0.3, 0.95, GT, line=DKGREEN)
tb(s, xs[1] - 0.15, 2.1, W + 0.3, 0.95, [[B('REPAIR')], [('replace brushes or battery', {'s': 11})]], size=14, color=DKGREEN, align='c', anchor='m', spacing=0)
arrow(s, xs[1] + 0.45, Y, xs[1] + 0.45, 3.05, DKGREEN); arrow(s, xs[1] + 1.3, 3.05, xs[1] + 1.3, Y, DKGREEN)
tb(s, xs[1] - 0.55, 3.25, 0.95, 0.35, [[('fault', {'i': True})]], size=12, color=DKGREEN, align='r')
# remanufacture loop below
card(s, xs[1] + 0.6, 5.35, 3.0, 1.0, YT, line=GOLD)
tb(s, xs[1] + 0.6, 5.35, 3.0, 1.0, [[B('REMANUFACTURE')], [('clean, test, reuse housing and gearbox, rebuild motor', {'s': 11})]], size=14, color=GOLD, align='c', anchor='m', spacing=0)
arrow(s, xs[2] + 0.9, Y + H, xs[2] + 0.9, 5.35, GOLD)
arrow(s, xs[1] + 0.9, 5.35, xs[1] + 0.9, Y + H, GOLD)
tb(s, xs[1] - 0.75, 5.0, 1.55, 0.35, [[('sell again', {'i': True})]], size=12, color=GOLD, align='r')
tb(s, xs[2] + 0.95, 4.85, 1.6, 0.35, [[('end of 1st life', {'i': True})]], size=12, color=GOLD)
# material loop back to Make
line(s, xs[4] + W / 2, Y, xs[4] + W / 2, 1.8, BLUE); line(s, xs[4] + W / 2, 1.8, xs[0] + W / 2, 1.8, BLUE)
arrow(s, xs[0] + W / 2, 1.8, xs[0] + W / 2, Y, BLUE)
tb(s, xs[2], 1.45, 4.0, 0.35, [[('recycled aluminium and plastic return as raw material', {'i': True})]], size=12, color=BLUE)
card(s, 8.45, 5.2, 4.25, 1.45, NAVY, line=None)
tb(s, 8.65, 5.25, 3.9, 1.35, [[('For full marks', {'b': True, 'c': YELLOW, 's': 13})],
    [('Every stage named, arrows show direction, and every loop says what happens in it.', {'c': WHITE})]], size=13, spacing=4, anchor='m')
notes(s, '[Answer] Make → Use → (fault) → Repair loop back to Use. End of first life → Collect → Remanufacture → sell again → Use. '
         'Final end of life → Disassemble → Recycle aluminium, plastic and battery separately → small residual to disposal.\n'
         'Marks: correct loops in the right order (3), labels and arrows (2), small residual shown at the end (1).')
S['a82b'] = s

# ---- Practice Problem 8.3
S['q83'] = think('Practice Problem 8.3: an injection-moulding shop', [
    [('A plastic injection-moulding shop processes ', {}), ('12 tonnes', {'b': True, 'c': YELLOW}), (' of resin per month. Sprues and runners make up ', {}),
     ('15%', {'b': True, 'c': YELLOW}), (' of the shot weight and are currently thrown away. The shop plans to regrind them and reuse ', {}),
     ('75%', {'b': True, 'c': YELLOW}), (' of the regrind in non-cosmetic parts.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the monthly scrap generated and the waste reduction (%) after regrinding, using Equation 5.3.', {}), ('  (4 marks)', {'b': True, 'c': YELLOW})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Propose ', {}), ('TWO (2)', {'b': True, 'c': WHITE}), (' further circular measures, one for packaging and one for cooling water, and state ', {}),
     ('ONE (1)', {'b': True, 'c': WHITE}), (' engineering limitation of using regrind.', {}), ('  (6 marks)', {'b': True, 'c': YELLOW})]],
    '10 marks  ·  15 min', 'PRACTICE PROBLEM 8.3  ·  CALCULATE + PROPOSE', size=17)
s = answer(0, 'Answer 8.3: 1.8 t of scrap, 75% less waste', kicker='ANSWER  ·  PRACTICE PROBLEM 8.3')
rows(s, 0.6, 1.75, 6.6, [[B('Scrap'), (' = 12 t × 0.15 = ', {}), ('1.8 t/month', {'b': True, 'c': DKGREEN})],
                         [B('Regrind reused'), (' = 1.8 × 0.75 = 1.35 t', {})],
                         [B('Remaining waste'), (' = 1.8 − 1.35 = 0.45 t', {})],
                         [B('Waste reduction'), (' = (1.8 − 0.45) ÷ 1.8 × 100 = ', {}), ('75%', {'b': True, 'c': DKGREEN})]], gap=0.78, d=0.5, size=16)
tb(s, 0.6, 4.95, 6.6, 0.9, [[('Meaning: ', {'b': True, 'c': GOLD}), ('three quarters of the runner waste no longer leaves the shop.', {})]], size=15)
box(s, 7.5, 1.65, 5.2, 1.55, 'Packaging', [[('Returnable plastic crates or reusable trays instead of single-use cartons.', {})]], fill=GT, size=14)
box(s, 7.5, 3.35, 5.2, 1.55, 'Cooling water', [[('Closed-loop chiller or cooling tower with filtration, so the water is reused.', {})]], fill=BT, hc=BLUE, size=14)
box(s, 7.5, 5.05, 5.2, 1.6, 'Limitation of regrind', [[('Plastic degrades a little each time it is heated, and regrind can be contaminated or vary in colour: '
                                                         'limit it to non-cosmetic parts and a maximum share.', {})]], fill=RT, hc=DKRED, size=13)
notes(s, '[Answer] (a) 1 mark each line. (b) 2 marks per measure (named + how it saves), 2 marks for the limitation with its reason.')
S['a83'] = s

# ---- Tutorial Question 8.4 (new)
S['q84'] = think('Tutorial Question 8.4: an office chair', [
    [('An office swivel chair is usually thrown away when its gas lift or castors fail, although the steel frame is still good.', {'c': WHITE})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Compare a linear chair and a circular chair across ', {}), ('THREE (3)', {'b': True, 'c': WHITE}),
     (' aspects: materials going in, length of use, and end of life.', {}), ('  (6 marks)', {'b': True, 'c': YELLOW})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Give ', {}), ('ONE (1)', {'b': True, 'c': WHITE}), (' benefit of the circular chair to the company and ', {}),
     ('ONE (1)', {'b': True, 'c': WHITE}), (' benefit to the user.', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})]],
    '8 marks  ·  10 min', 'TUTORIAL QUESTION 8.4  ·  COMPARE', size=18)
s = answer(0, 'Answer 8.4: same aspects, both models', kicker='ANSWER  ·  TUTORIAL QUESTION 8.4')
tbl(s, 0.6, 1.65, [2.3, 4.7, 5.1], [
    ['Aspect', 'Linear chair', 'Circular chair'],
    ['Materials in', 'Mixed plastics glued to steel; all new material', 'Steel frame + single-plastic parts marked with ID codes; recycled content where safe'],
    ['Length of use', 'Thrown away when the gas lift or castors fail', 'Gas lift, castors and cushion are standard clip-in parts; spares sold; seat refurbished'],
    ['End of life', 'Landfill or mixed scrap', 'Taken back; frame refurbished and reused; other parts sorted and recycled by material']], rowh=0.92, size=14)
box(s, 0.6, 5.5, 5.95, 1.15, 'Company (any one)', [[('Income from spare parts, refurbished chairs or a chair-leasing service.', {})]], fill=GT, size=14)
box(s, 6.75, 5.5, 5.95, 1.15, 'User (any one)', [[('Lower cost over time: replace a cheap part instead of buying a new chair.', {})]], fill=BT, hc=BLUE, size=14)
notes(s, '[Answer] 2 marks per aspect (1 linear + 1 circular, on the same aspect). 1 mark per benefit. '
         'A list of circular features without the linear side earns half marks: Compare means both sides.')
S['a84'] = s

# ---- Tutorial Question 8.5 (new)
S['q85'] = think('Tutorial Question 8.5: an electric kettle', [
    [('In a low-cost electric kettle: the heating element is ', {'c': WHITE}), ('riveted', {'b': True, 'c': YELLOW}), (' to the base; the plastic handle is ', {'c': WHITE}),
     ('glued', {'b': True, 'c': YELLOW}), (' to the steel body; the limescale filter ', {'c': WHITE}), ('cannot be removed', {'b': True, 'c': YELLOW}),
     ('; the base uses ', {'c': WHITE}), ('mixed, unmarked plastics', {'b': True, 'c': YELLOW}), ('.', {'c': WHITE})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Propose ', {}), ('THREE (3)', {'b': True, 'c': WHITE}), (' circular design strategies from Table 5.3. For each, name the feature it fixes, '
     'describe the redesign, and state the 9R rung it supports.', {}), ('  (9 marks)', {'b': True, 'c': YELLOW})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('State ', {}), ('ONE (1)', {'b': True, 'c': WHITE}), (' trade-off the designer must check.', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})]],
    '11 marks  ·  14 min', 'TUTORIAL QUESTION 8.5  ·  PROPOSE', size=17)
s = answer(0, 'Answer 8.5: strategy + feature + redesign + rung', kicker='ANSWER  ·  TUTORIAL QUESTION 8.5')
tbl(s, 0.6, 1.65, [2.4, 2.6, 5.4, 1.7], [
    ['Strategy', 'Feature it fixes', 'Redesign', 'Rung'],
    ['Design for repair', 'Riveted heating element', 'Screw-fixed element with a plug-in connector, reached through a base cover', 'R4'],
    ['Design for disassembly', 'Glued handle', 'Handle screwed or clipped to the body, so steel and plastic separate cleanly', 'R3–R8'],
    ['Durability / repair', 'Fixed limescale filter', 'Clip-in filter that the user can clean or replace', 'R4 (slows)'],
    ['Design for recycling', 'Mixed, unmarked plastics', 'One plastic (e.g. PP) for the base, marked with its ID code', 'R8']], rowh=0.78, size=14)
card(s, 0.6, 5.7, 12.1, 0.95, YT)
tb(s, 0.9, 5.7, 11.5, 0.95, [[('(b) Trade-off (any one): ', {'b': True, 'c': GOLD}), ('screws and clips add parts and assembly time; the kettle must still be watertight and '
                                                                         'electrically safe after the user opens it.', {})]], size=14, anchor='m')
notes(s, '[Answer] Any three rows for (a): 1 mark strategy, 1 mark redesign linked to the feature, 1 mark rung. '
         '(b) 1 mark for the trade-off, 1 for why it matters (cost, time or safety).')
S['a85'] = s

# ---- Practice Problem 8.6 (new numbers)
S['q86'] = think('Practice Problem 8.6: brass swarf', [
    [('A turning shop makes ', {}), ('1,600 kg', {'b': True, 'c': YELLOW}), (' of brass fittings per week. It generates ', {}), ('320 kg', {'b': True, 'c': YELLOW}),
     (' of swarf and recovers ', {}), ('248 kg', {'b': True, 'c': YELLOW}), (' as clean, sorted swarf for remelting. Illustrative factors: new brass ', {}),
     ('3.8 kg CO₂e/kg', {'b': True, 'c': YELLOW}), ('; remelting clean swarf ', {}), ('0.5 kg CO₂e/kg', {'b': True, 'c': YELLOW}), ('.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the material recovery rate.', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Calculate the recovered swarf as a share of output, and explain why it differs from (a).', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('Calculate the gross and net carbon avoided per week.', {}), ('  (4 marks)', {'b': True, 'c': YELLOW})]],
    '8 marks  ·  10 min', 'PRACTICE PROBLEM 8.6  ·  CALCULATE', size=17)
s = answer(0, 'Answer 8.6: 77.5% recovered; 818.4 kg CO₂e net', kicker='ANSWER  ·  PRACTICE PROBLEM 8.6')
st = [[('(a)  Recovery rate = 248 ÷ 320 × 100 = ', {}), ('77.5%', {'b': True, 'c': DKGREEN})],
      [('(b)  Recovered ÷ output = 248 ÷ 1,600 × 100 = ', {}), ('15.5%', {'b': True, 'c': DKGREEN}), ('  (denominator is output, not waste)', {'c': GREY, 's': 13})],
      [('(c)  Gross avoided = 248 × 3.8 = ', {}), ('942.4 kg CO₂e', {'b': True, 'c': DKGREEN})],
      [('       Net avoided = 248 × (3.8 − 0.5) = 248 × 3.3 = ', {}), ('818.4 kg CO₂e', {'b': True, 'c': DKGREEN})]]
for i, row in enumerate(st):
    y = 1.65 + i * 0.85
    card(s, 0.6, y, 12.1, 0.72, GT if i != 1 else BT, shadow=False)
    tb(s, 0.9, y, 11.5, 0.72, [row], size=17, anchor='m')
card(s, 0.6, 5.2, 12.1, 1.45, YT)
tb(s, 0.9, 5.25, 11.5, 1.35, [[('Meaning: ', {'b': True, 'c': GOLD}), ('about three quarters of the swarf returns as brass. Report the ', {}), ('net', {'b': True}),
                               (' value, because remelting still needs energy. The other 72 kg of swarf (mixed or oily) is the next target.', {})]], size=15, anchor='m')
notes(s, '[Answer] (a) formula + answer. (b) answer + reason (different denominator). (c) gross 2 marks, net 2 marks. Units on every answer.')
S['a86'] = s

# ---- Practice Problem 8.7 (new numbers)
S['q87'] = think('Practice Problem 8.7: starter motors', [
    [('A remanufacturer collects ', {}), ('250', {'b': True, 'c': YELLOW}), (' used starter motors in a month. ', {}), ('190', {'b': True, 'c': YELLOW}),
     (' are rebuilt and sold; the rest have cracked housings and go for recycling. After a redesign of the end cover, disassembly time falls from ', {}),
     ('18 min', {'b': True, 'c': YELLOW}), (' to ', {}), ('12 min', {'b': True, 'c': YELLOW}), (' per unit.', {})],
    [('(a)  ', {'b': True, 'c': YELLOW}), ('Calculate the product reuse rate.', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})],
    [('(b)  ', {'b': True, 'c': YELLOW}), ('Calculate the disassembly time reduction.', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})],
    [('(c)  ', {'b': True, 'c': YELLOW}), ('How many labour hours are saved per month if all 250 units are taken apart?', {}), ('  (2 marks)', {'b': True, 'c': YELLOW})],
    [('(d)  ', {'b': True, 'c': YELLOW}), ('Explain ', {}), ('ONE (1)', {'b': True, 'c': WHITE}), (' reason why the reuse rate alone does not prove the product is circular.', {}),
     ('  (2 marks)', {'b': True, 'c': YELLOW})]],
    '8 marks  ·  10 min', 'PRACTICE PROBLEM 8.7  ·  CALCULATE + EXPLAIN', size=16)
s = answer(0, 'Answer 8.7: 76%, 33.3%, 25 hours', kicker='ANSWER  ·  PRACTICE PROBLEM 8.7')
rows(s, 0.6, 1.75, 7.0, [[B('(a) Reuse rate'), (' = 190 ÷ 250 × 100 = ', {}), ('76%', {'b': True, 'c': DKGREEN})],
                         [B('(b) Time reduction'), (' = (18 − 12) ÷ 18 × 100 = ', {}), ('33.3%', {'b': True, 'c': DKGREEN})],
                         [B('(c) Saved'), (' = 6 min × 250 = 1,500 min = ', {}), ('25 h/month', {'b': True, 'c': DKGREEN})]], gap=0.9, d=0.5, size=16)
box(s, 7.9, 1.65, 4.8, 3.0, '(d) Any one reason', [[('•  It says nothing about the 60 rejected units: are their materials recovered?', {})],
                                                     [('•  A rebuilt unit that fails early is not real reuse.', {})],
                                                     [('•  Use several indicators together.', {'b': True})]], fill=YT, hc=GOLD, size=14)
card(s, 0.6, 4.9, 12.1, 1.75, GT)
tb(s, 0.9, 4.95, 11.5, 1.65, [[('Next step for the company: ', {'b': True, 'c': DKGREEN}),
    ('the cracked housings are the main loss. A tougher housing (design for remanufacturing, R6) would raise the reuse rate; '
     'clean recycling of the rejects (R8) would raise material recovery.', {})]], size=15, anchor='m')
notes(s, '[Answer] (a) and (b): formula + answer. (c) 1 for the 6-minute saving per unit, 1 for the total in hours. (d) reason + why it matters.')
S['a87'] = s

# ---- Tutorial Question 8.8 (new)
S['q88'] = think('Tutorial Question 8.8: a furniture workshop', [
    [('A small workshop makes welded steel chairs and tables. Steel tube offcuts go to a skip. Chairs ship in single-use cardboard and foam. '
      'Powder-coat overspray is wasted. Old chairs returned by a school are thrown away.', {'c': WHITE})],
    [('Propose ', {}), ('THREE (3)', {'b': True, 'c': WHITE}), (' circular measures for the workshop. For each, state the 9R rung and ', {}),
     ('ONE (1)', {'b': True, 'c': WHITE}), (' indicator you would track to prove it works.', {}), ('  (9 marks)', {'b': True, 'c': YELLOW})]],
    '9 marks  ·  12 min', 'TUTORIAL QUESTION 8.8  ·  PROPOSE', size=18)
s = answer(0, 'Answer 8.8: measure + rung + indicator', kicker='ANSWER  ·  TUTORIAL QUESTION 8.8')
tbl(s, 0.6, 1.65, [5.2, 2.4, 4.5], [
    ['Measure', '9R rung', 'Indicator to track'],
    ['Nest tube cuts with software; sell clean offcuts sorted by grade', 'R2 Reduce, R8 Recycle', 'Material recovery rate (%); kg offcut per chair'],
    ['Returnable crates and blankets with school and office customers', 'R3 Reuse', 'Packaging waste reduction (%); trips per crate'],
    ['Refurbish returned chairs: new caps and feet, re-coat the frame', 'R5 Refurbish', 'Product reuse rate (%)'],
    ['Powder-coat booth with overspray recovery', 'R2 Reduce', 'Waste reduction (%) of powder; kg reclaimed']], rowh=0.85, size=14)
card(s, 0.6, 6.0, 12.1, 0.65, YT, shadow=False)
tb(s, 0.9, 6.0, 11.5, 0.65, [[('3 marks each: ', {'b': True, 'c': GOLD}), ('measure linked to the problem in the question (1) + correct rung (1) + a measurable indicator (1).', {})]], size=15, anchor='m')
notes(s, '[Answer] Each measure must answer one problem given in the question. "Use recycled steel" alone does not answer any of the four problems.')
S['a88'] = s

# closing
s = new('DARK', 'NEXT  ·  WEEK 9', 'A design is only a claim until it is tested')
tb(s, 0.6, 1.8, 7.2, 3.6, [[('Week 9 has two parts:', {'b': True, 'c': YELLOW})],
                           [('•  Sustainable prototyping: test circular ideas before money is spent on tooling', {})],
                           [('•  Industrial wastewater: the hierarchy, the rules, treatment and reuse', {})],
                           [('•  Two more indicators for water, and an integrated redesign case', {})]], size=18, color=DIMTXT, spacing=12)
card(s, 8.3, 1.7, 4.4, 4.6, WHITE, line=None)
pic(s, qr_png(PLAYLIST), 9.25, 1.95, 2.5, 2.5)
tb(s, 8.45, 4.55, 4.1, 1.7, [[('Week 8–9 playlist', {'b': True, 'c': NAVY, 's': 17})],
                             [('youtube.com/playlist?list=PLQYr9wJQ0sCk', {'c': BLUE, 's': 11, 'link': PLAYLIST})],
                             [('All videos, unlisted on YouTube', {'c': GREY, 's': 13})]], align='c', spacing=5)
notes(s, '[Close, 1 min] Preview Week 9 and point students to the playlist.')
S['end'] = s

# ================================================================ order + sections
ORDER = [
 ('Opening', [cover, S['lo'], S['map']]),
 ('Set 1 · Why the linear model fails', [S['div1'], S['s1lin'], S['s1def'], S['s1why'], S['s1think'], S['s1ans']]),
 ('Set 2 · The value ladder: 6R to 9R', [S['div2'], S['s2six'], S['s2nine'], S['s2cima'], S['s2nsc'], S['s2think'], S['s2ans']]),
 ('Set 3 · Circular economy in Malaysia', [S['div3'], S['s3tab'], S['s3time'], S['s3hhi'], S['s3think'], S['s3ans']]),
 ('Set 4 · Designing for a circular economy', [S['div4'], S['s4drill'], S['s4tab'], S['s4ex'], S['s4mix'], S['s4flow'], S['s4case'], S['s4think'], S['s4ans']]),
 ('Set 5 · Measuring circularity (Part 1)', [S['div5'], S['s5ind'], S['s5def'], S['s5we'], S['s5think'], S['s5ans'], S['recap']]),
 ('Practice · tutorial questions and problems', [S['pdiv'], S['pcmd'], S['pmarks'], S['q81'], S['a81'], S['q82'], S['a82a'], S['a82b'],
                                                  S['q83'], S['a83'], S['q84'], S['a84'], S['q85'], S['a85'], S['q86'], S['a86'],
                                                  S['q87'], S['a87'], S['q88'], S['a88'], S['end']]),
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

prs.core_properties.title = 'W8 Circular Economy and Product Design · lecture deck matched to the 5 video sets'
prs.save(OUT)
print('saved', OUT, 'slides:', len(prs.slides), '| set 5 link:', u5 or 'PENDING (playlist QR)')
