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
d = base_doc()
J = WD_ALIGN_PARAGRAPH.JUSTIFY
para(d, 'Our Ref.\t: [Reference No.]', after=0)
para(d, 'Date\t\t: [Date]', after=8)
for line in ['[Full Name of Professor]', '[Position / Title]', '[Department / Faculty]', '[University]', '[Country]']:
    para(d, line, after=0)
para(d, '', after=0)
para(d, 'Dear Professor [Surname],', after=8)
para(d, 'INVITATION AS KEYNOTE SPEAKER: IConGLOW 2027 AND ICPC 2027, 4–5 FEBRUARY 2027, BANGKOK, THAILAND', bold=True, align=J, after=10)
rich(d, ['Warm greetings from Universiti Malaysia Perlis (UniMAP), Malaysia.'])
rich(d, ['It is my great pleasure and honour to invite you to deliver a ', ('Keynote Address', 'b'),
         ' at our international conferences, the ', ('International Conference on Student Living & Well-being (IConGLOW 2027)', 'b'),
         ' and the ', ('1st International Conference on Psychology & Counselling (ICPC 2027)', 'b'),
         ', to be held on ', ('4–5 February 2027', 'b'), ' at the ', ('Bangkok International Trade & Exhibition Centre (BITEC), Bang Na, Bangkok, Thailand', 'b'), '.'])
rich(d, ['The conferences are organised by Universiti Malaysia Perlis (UniMAP) together with partners in Malaysia and Thailand, including the National Research Council of Thailand (NRCT). IConGLOW 2027 carries the theme ',
         ('“Beyond Accommodation: Creating Safe, Inclusive and Thriving Student Communities”', 'i'),
         ', while ICPC 2027 carries the theme ', ('“Psychology & Counselling in a Changing World”', 'i'),
         '. Together, they bring academics, researchers, practitioners and policymakers to share research and practice on student well-being, psychology and counselling.'])
rich(d, ['In recognition of your distinguished contributions to [field of expertise], we would be honoured if you could share your insights with our delegates in a keynote address of approximately [duration] minutes, [in person / online], on a topic of your choice related to the conference themes.'])
rich(d, ['[Details of the support provided by the organiser, for example registration fee waiver, accommodation or travel, to be confirmed before sending.]'])
rich(d, ['We would be most grateful if you could kindly confirm your acceptance by ', ('[reply date]', 'b'),
         ', together with your presentation title, a short biography and a recent photograph. For any enquiries, please contact [contact person] at [email address].'])
rich(d, ['We very much look forward to your favourable reply and to welcoming you to Bangkok.'], after=10)
para(d, 'Yours sincerely,', after=30)
para(d, 'PROF. TS. DR. MOHD MUSTAFA AL BAKRI ABDULLAH', bold=True, after=0)
para(d, 'Honorary Advisor', after=0)
para(d, 'IConGLOW 2027 & ICPC 2027', after=0)
para(d, 'Universiti Malaysia Perlis (UniMAP), Malaysia', after=0)
d.save(os.path.join(H, 'Keynote-Invitation-Letter-DRAFT.docx'))
print('ok')
