"""Build the A4 Word letter template and the keynote invitation draft.
The full-page PNG (letterhead + footer) is anchored behind the text in the header,
so it appears on every page and stays out of the way of typing."""
import copy, os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from lxml import etree

H = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(H, '..', 'IConGLOW-ICPC-A4-letter-template.png')
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'

def base_doc():
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(4.0), Cm(2.0)
    s.left_margin, s.right_margin = Cm(2.5), Cm(2.5)
    s.header_distance, s.footer_distance = Cm(0), Cm(0)
    st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
    pf = st.paragraph_format; pf.space_after = Pt(5); pf.line_spacing = 1.1
    # background picture in the header, converted from inline to a page-anchored image behind text
    hp = s.header.paragraphs[0]
    run = hp.add_run(); run.add_picture(BG, width=Cm(21.0), height=Cm(29.7))
    inline = run._r.find('.//' + qn('wp:inline'))
    ext = inline.find(qn('wp:extent')); docpr = inline.find(qn('wp:docPr'))
    graphic = inline.find(qn('a:graphic'))
    anchor = etree.SubElement(etree.Element('dummy'), f'{{{WP}}}anchor', nsmap=inline.nsmap)
    for k, v in dict(distT='0', distB='0', distL='0', distR='0', simplePos='0', relativeHeight='0',
                     behindDoc='1', locked='1', layoutInCell='1', allowOverlap='1').items():
        anchor.set(k, v)
    sp = etree.SubElement(anchor, f'{{{WP}}}simplePos'); sp.set('x', '0'); sp.set('y', '0')
    for tag, rel in (('positionH', 'page'), ('positionV', 'page')):
        e = etree.SubElement(anchor, f'{{{WP}}}{tag}'); e.set('relativeFrom', rel)
        etree.SubElement(e, f'{{{WP}}}posOffset').text = '0'
    anchor.append(copy.deepcopy(ext))
    ee = etree.SubElement(anchor, f'{{{WP}}}effectExtent')
    for k in ('l', 't', 'r', 'b'): ee.set(k, '0')
    etree.SubElement(anchor, f'{{{WP}}}wrapNone')
    anchor.append(copy.deepcopy(docpr))
    etree.SubElement(anchor, f'{{{WP}}}cNvGraphicFramePr')
    anchor.append(copy.deepcopy(graphic))
    inline.getparent().replace(inline, anchor)
    hp.paragraph_format.space_after = Pt(0)
    return d

def para(d, text='', bold=False, align=None, after=None, size=None, color=None, italic=False):
    p = d.add_paragraph()
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def rich(d, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=None):
    p = d.add_paragraph(); p.alignment = align
    for t in parts:
        if isinstance(t, tuple): r = p.add_run(t[0]); r.bold = 'b' in t[1]; r.italic = 'i' in t[1]
        else: p.add_run(t)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

# 1. blank template
t = base_doc()
t.save(os.path.join(H, 'IConGLOW-ICPC-Letter-Template.docx'))

# 2. keynote invitation draft
import re
RED = RGBColor(0xC8, 0x10, 0x1B)
def line(d, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=None, bold_all=False):
    """parts: list of str or (str, flags). Any [placeholder] is shown in red for the editor."""
    p = d.add_paragraph(); p.alignment = align
    for t in parts:
        txt, fl = (t, '') if isinstance(t, str) else t
        for piece in re.split(r'(\[[^\]]*\])', txt):
            if not piece: continue
            r = p.add_run(piece); r.bold = bold_all or 'b' in fl; r.italic = 'i' in fl
            if piece.startswith('['): r.font.color.rgb = RED
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

d = base_doc()
L = WD_ALIGN_PARAGRAPH.LEFT
line(d, ['[Date]'], align=L, after=8)
for t in ['[Full Name of Professor]', '[Position / Title]', '[Department / Faculty]', '[University]', '[Country]']:
    line(d, [t], align=L, after=0)
line(d, [''], align=L, after=0)
line(d, ['Dear Professor [Surname],'], align=L, after=8)
line(d, ['INVITATION AS KEYNOTE SPEAKER: IConGLOW 2027 AND ICPC 2027, 4–5 FEBRUARY 2027, BANGKOK, THAILAND'], bold_all=True, after=8)
line(d, ['Warm greetings from Universiti Malaysia Perlis (UniMAP), Malaysia.'])
line(d, ['It is my great pleasure to invite you to deliver a ', ('Keynote Address', 'b'),
         ' at our international conferences, the ', ('International Conference on Student Living & Well-being (IConGLOW 2027)', 'b'),
         ' and the ', ('1st International Conference on Psychology & Counselling (ICPC 2027)', 'b'),
         ', to be held on ', ('4–5 February 2027', 'b'), ' at ', ('BITEC, Bang Na, Bangkok, Thailand', 'b'), '.'])
line(d, ['Organised by UniMAP together with partners in Malaysia and Thailand, including the National Research Council of Thailand (NRCT), the conferences carry the themes ',
         ('“Beyond Accommodation: Creating Safe, Inclusive and Thriving Student Communities”', 'i'), ' and ',
         ('“Psychology & Counselling in a Changing World”', 'i'), '.'])
line(d, ['In recognition of your distinguished contributions to [field of expertise], we would be honoured if you could deliver a keynote address of approximately [duration] minutes, [in person / online], on a topic related to the conference themes.'])
line(d, ['[Support provided by the organiser, e.g. registration fee waiver, accommodation or travel.]'])
line(d, ['Kindly confirm your acceptance by ', ('[reply date]', 'b'), ', together with your ', ('presentation title and abstract', 'b'), ', a short biography and a photograph. For enquiries, please contact [contact person] at [email address].'])
line(d, ['We look forward to your favourable reply and to welcoming you to Bangkok.'], after=10)
line(d, ['Yours sincerely,'], align=L, after=30)
line(d, [('PROF. TS. DR. MOHD MUSTAFA AL BAKRI ABDULLAH', 'b')], align=L, after=0)
for t in ['Honorary Chair', 'IConGLOW 2027 & ICPC 2027', 'Universiti Malaysia Perlis (UniMAP), Malaysia']:
    line(d, [t], align=L, after=0)
d.save(os.path.join(H, 'Keynote-Invitation-Letter-DRAFT.docx'))
print('ok')
