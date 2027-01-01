"""Helpers for a fill-friendly Word form (.docx) built with python-docx and raw WordprocessingML.

Why this shape: people type into the form in Word. Plain tables with empty cells, tabs or
underscores shift text as soon as someone types. Here every fill-in area is a content control
(plain text, date picker or tick box) inside a fixed-width table cell, so typing never moves
anything else and the placeholder text ("Klik untuk isi") vanishes on the first keystroke.

Usage (see assets/example-global-horizons/build_form.py for a full two-page form):
    import sys; sys.path.insert(0, '<skill>/scripts'); from docx_form_kit import *
    start('base.docx')            # any .docx with the wanted page size/margins (e.g. the client's old form)
    section('BAHAGIAN A : MAKLUMAT PESERTA')
    kv([('Nama Penuh', '(seperti dalam pasport)', [para(text_cc(tag='Nama'))], 420)])
    add(table([760, 9320], [row([cell(760, [para(box(), align='center')]), cell(9320, [para(run('Pilihan 1'))])])]))
    save('Borang.docx')
Widths are twentieths of a point (dxa); FULL = 10080 dxa = 7 in, the text width of A4 with 0.6 in margins.
Check the result with: soffice --headless --convert-to pdf Borang.docx && pdftoppm -r 80 -png Borang.pdf chk
"""
import os
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import parse_xml
NAVY, GOLD, LBL, HDR, BORD = '1B365D', 'E6C27A', 'F2F4F8', 'E8EEF5', 'BFC7D5'
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"')
FULL = 10080
_id = [1000]
def nid():
    _id[0] += 1; return _id[0]

doc = sect = None
def start(base_docx):
    """Open a base .docx (keeps its page size, margins and styles) and empty its body."""
    global doc, sect
    doc = Document(base_docx)
    body = doc.element.body
    for el in list(body):
        if el.tag != qn('w:sectPr'): body.remove(el)
    sect = body.find(qn('w:sectPr'))
    return doc
def save(out):
    doc.save(out); print('saved', out)

def rpr(sz=9.5, bold=False, color='3C3C3C', italic=False, font='Arial'):
    return (f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>' + ('<w:b/>' if bold else '') +
            ('<w:i/>' if italic else '') + f'<w:color w:val="{color}"/><w:sz w:val="{int(sz*2)}"/><w:szCs w:val="{int(sz*2)}"/></w:rPr>')
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def run(t, **k): return f'<w:r>{rpr(**k)}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'
def text_cc(ph='Klik untuk isi', sz=9.5, multiline=False, tag='field'):
    return (f'<w:sdt><w:sdtPr>{rpr(sz=sz, color="1E1E1E")}<w:alias w:val="{esc(tag)}"/><w:tag w:val="{esc(tag)}"/><w:id w:val="{nid()}"/>'
            f'<w:showingPlcHdr/><w:text{" w:multiLine=\"1\"" if multiline else ""}/></w:sdtPr>'
            f'<w:sdtContent><w:r>{rpr(sz=sz, color="8C96A8", italic=True)}<w:t xml:space="preserve">{esc(ph)}</w:t></w:r></w:sdtContent></w:sdt>')
def date_cc(sz=9.5):
    return (f'<w:sdt><w:sdtPr>{rpr(sz=sz, color="1E1E1E")}<w:alias w:val="Tarikh"/><w:id w:val="{nid()}"/><w:showingPlcHdr/>'
            f'<w:date><w:dateFormat w:val="d MMMM yyyy"/><w:lid w:val="ms-MY"/><w:storeMappedDataAs w:val="dateTime"/><w:calendar w:val="gregorian"/></w:date></w:sdtPr>'
            f'<w:sdtContent><w:r>{rpr(sz=sz, color="8C96A8", italic=True)}<w:t>Klik untuk pilih tarikh</w:t></w:r></w:sdtContent></w:sdt>')
def box(sz=11):
    f = 'MS Gothic'
    r = f'<w:rPr><w:rFonts w:ascii="{f}" w:eastAsia="{f}" w:hAnsi="{f}" w:hint="eastAsia"/><w:color w:val="{NAVY}"/><w:sz w:val="{sz*2}"/></w:rPr>'
    return (f'<w:sdt><w:sdtPr>{r}<w:id w:val="{nid()}"/><w14:checkbox><w14:checked w14:val="0"/>'
            f'<w14:checkedState w14:val="2612" w14:font="{f}"/><w14:uncheckedState w14:val="2610" w14:font="{f}"/></w14:checkbox></w:sdtPr>'
            f'<w:sdtContent><w:r>{r}<w:t>☐</w:t></w:r></w:sdtContent></w:sdt>')
def para(inner, align=None, before=0, after=0, line=None, keep=False, border_bottom=None):
    pp = f'<w:spacing w:before="{before}" w:after="{after}"' + (f' w:line="{line}" w:lineRule="auto"' if line else '') + '/>'
    if align: pp += f'<w:jc w:val="{align}"/>'
    if keep: pp += '<w:keepNext/>'
    if border_bottom: pp = f'<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="{border_bottom}"/></w:pBdr>' + pp
    return f'<w:p><w:pPr>{pp}</w:pPr>{inner}</w:p>'
def cell(w, paras, fill=None, valign='center', mar=(80, 80, 120, 120), span=1, borders=None):
    tcpr = f'<w:tcW w:type="dxa" w:w="{w}"/>' + (f'<w:gridSpan w:val="{span}"/>' if span > 1 else '')
    if borders: tcpr += borders
    if fill: tcpr += f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
    t, b, l, r = mar
    tcpr += f'<w:tcMar><w:top w:w="{t}" w:type="dxa"/><w:bottom w:w="{b}" w:type="dxa"/><w:left w:w="{l}" w:type="dxa"/><w:right w:w="{r}" w:type="dxa"/></w:tcMar><w:vAlign w:val="{valign}"/>'
    return f'<w:tc><w:tcPr>{tcpr}</w:tcPr>{"".join(paras)}</w:tc>'
def row(cells, h=None, cant_split=True, header=False):
    trpr = ('<w:cantSplit/>' if cant_split else '') + (f'<w:trHeight w:val="{h}" w:hRule="atLeast"/>' if h else '') + ('<w:tblHeader/>' if header else '')
    return f'<w:tr><w:trPr>{trpr}</w:trPr>{"".join(cells)}</w:tr>'
def table(grid, rows, color=BORD, sz=4, outer=None):
    o = outer or color
    bd = ''.join(f'<w:{s} w:val="single" w:sz="{sz}" w:space="0" w:color="{o if s in ("top","bottom","left","right") else color}"/>'
                 for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    g = ''.join(f'<w:gridCol w:w="{x}"/>' for x in grid)
    return parse_xml(f'<w:tbl {NS}><w:tblPr><w:tblW w:type="dxa" w:w="{sum(grid)}"/><w:jc w:val="center"/><w:tblBorders>{bd}</w:tblBorders>'
                     f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
                     f'<w:tblLook w:val="0000" w:firstRow="0" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="1" w:noVBand="1"/></w:tblPr>'
                     f'<w:tblGrid>{g}</w:tblGrid>{"".join(rows)}</w:tbl>')
def add(x): sect.addprevious(x)
def gap(pt=6): add(parse_xml(f'<w:p {NS}><w:pPr><w:spacing w:before="0" w:after="0" w:line="{int(pt*20)}" w:lineRule="exact"/></w:pPr></w:p>'))
def section(title):
    add(table([FULL], [row([cell(FULL, [para(run(title, sz=10.5, bold=True, color='FFFFFF'), keep=True)], fill=NAVY, mar=(90, 90, 160, 160))])], color=NAVY))
    gap(5)
def lbl(t, sub=None):
    ps = [para(run(t, bold=True, color='1E1E1E'), keep=True)]
    if sub: ps.append(para(run(sub, sz=8, color='5B6478', italic=True)))
    return ps
def kv(rows_):
    out = []
    for label, sub, content, h in rows_:
        out.append(row([cell(3200, lbl(label, sub), fill=LBL), cell(FULL - 3200, content)], h=h))
    add(table([3200, FULL - 3200], out))
def opt(text, sub=None, sz=9.5):
    return para(box() + run('  ' + text, sz=sz, color='1E1E1E') + (run('  ' + sub, sz=8.5, color='5B6478') if sub else ''), before=20, after=20)

