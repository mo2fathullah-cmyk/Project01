"""Build the fill-friendly Global Horizons 2027 participation form (.docx).
Base: the original form (keeps page size, margins and styles); the body is rebuilt.
Fill-in areas are Word content controls inside fixed-width table cells, so typing never pushes other text."""
import copy, os, sys
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import parse_xml
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, '..', 'src', 'original-Borang-v2.docx')
OUT = os.path.join(H, 'Borang_Pengesahan_Penyertaan_Global_Horizons_Bangkok_2027-v3.docx')
NAVY, GOLD, LBL, HDR, BORD = '1B365D', 'E6C27A', 'F2F4F8', 'E8EEF5', 'BFC7D5'
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"')
FULL = 10080
_id = [1000]
def nid():
    _id[0] += 1; return _id[0]

doc = Document(SRC)
body = doc.element.body
for el in list(body):
    if el.tag != qn('w:sectPr'): body.remove(el)
sect = body.find(qn('w:sectPr'))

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

# ---------- Title ----------
add(table([FULL], [row([cell(FULL, [
    para(run('BORANG PENGESAHAN PENYERTAAN', sz=15, bold=True, color='FFFFFF'), align='center'),
    para(run('PROGRAM GLOBAL HORIZONS: ADVANCING STUDENT EXPERIENCE & INCLUSION 2027 – THAILAND', sz=9.5, bold=True, color=GOLD), align='center', before=60),
    para(run('2 – 6 Februari 2027  |  Bangkok, Thailand  |  Khas untuk Ahli MAPENA, MAPUM & MAKUMA', sz=9, color='FFFFFF'), align='center', before=40),
], fill=NAVY, mar=(170, 170, 200, 200))])], color=NAVY))
gap(8)
# ---------- Summary ----------
w3 = [3360, 3360, 3360]
hd = lambda t: cell(3360, [para(run(t, sz=8.5, bold=True, color=NAVY), align='center')], fill=HDR, mar=(60, 60, 80, 80))
vc = lambda a, b: cell(3360, [para(run(a, sz=10, bold=True, color='1E1E1E'), align='center'), para(run(b, sz=8.5, color='3C3C3C'), align='center', before=20)], mar=(80, 80, 100, 100))
add(table(w3, [row([hd('PAKEJ PENYERTAAN'), hd('TARIKH TUTUP PENGESAHAN'), hd('SASARAN PESERTA')]),
               row([vc('RM2,250 – RM3,900 / seorang', 'Full Board atau Ground Only (termasuk yuran persidangan). Hantar kertas sahaja: RM500 / kertas'),
                    vc('5 Januari 2027', '(Tempat terhad & tertakluk kepada kekosongan)'),
                    vc('Ahli MAPENA, MAPUM & MAKUMA', '(Universiti Awam Malaysia)')], h=760)], color=NAVY, sz=6))
gap(10)
# ---------- A ----------
section('BAHAGIAN A : MAKLUMAT PERIBADI PESERTA')
T = lambda ph='Klik untuk isi', tag='field': [para(text_cc(ph, tag=tag))]
kv([('Nama Penuh', '(mengikut pasport)', T(tag='Nama'), 440),
    ('Gelaran', '(cth: Prof. / Dr. / Encik / Puan)', T(tag='Gelaran'), 440),
    ('No. Kad Pengenalan (MyKad)', None, T(tag='MyKad'), 400),
    ('No. Pasport Antarabangsa', None, T(tag='Pasport'), 400),
    ('Jawatan & Gred', None, T(tag='Jawatan'), 400),
    ('Universiti / Institusi', None, T(tag='Universiti'), 400),
    ('Keahlian', '(tandakan yang berkenaan)',
     [para(box() + run('  MAPENA', color='1E1E1E') + run('\u00a0' * 10) + box() + run('  MAPUM', color='1E1E1E') + run('\u00a0' * 10) + box() + run('  MAKUMA', color='1E1E1E'), before=20, after=40),
      para(box() + run('  Lain-lain:  ', color='1E1E1E') + text_cc('nyatakan', tag='Keahlian lain'), after=20)], 600),
    ('Alamat E-mel Rasmi', None, T(tag='Emel'), 400),
    ('No. Telefon Bimbit', None, T(tag='Telefon bimbit'), 400),
    ('No. Telefon Pejabat', None, T(tag='Telefon pejabat'), 400)])
gap(10)
# ---------- B ----------
section('BAHAGIAN B : PENGESAHAN PENYERTAAN, PAKEJ & PEMBAYARAN')
kv([('Status Penyertaan', None, [opt('SAYA BERSETUJU untuk menyertai program ini.'), opt('SAYA HANYA MENGHANTAR KERTAS untuk penerbitan (tanpa hadir).'), opt('SAYA TIDAK DAPAT menyertai program ini.')], 700)])
gap(6)
pg = [760, 2620, 2420, 1700, 2580]
th = lambda t, w, a='left': cell(w, [para(run(t, sz=8.5, bold=True, color='FFFFFF'), align=a)], fill=NAVY, mar=(70, 70, 110, 110))
pk = lambda w, inner, a='left', fill=None: cell(w, inner, fill=fill, mar=(70, 70, 110, 110))
def prow(name, room, price, note, fill):
    return row([pk(760, [para(box(12), align='center')], fill=fill),
                pk(2620, [para(run(name, bold=True, color=NAVY))], fill=fill),
                pk(2420, [para(run(room, color='1E1E1E'))], fill=fill),
                pk(1700, [para(run(price, sz=11, bold=True, color='1E1E1E'), align='right')], fill=fill),
                pk(2580, [para(run(note, sz=8.5, color='3C3C3C'))], fill=fill)], h=420)
rows_ = [row([th('PILIH', 760, 'center'), th('PAKEJ', 2620), th('JENIS BILIK', 2420), th('HARGA', 1700, 'right'), th('CATATAN', 2580)], header=True),
         prow('1.  FULL BOARD', 'Twin sharing (2 orang sebilik)', 'RM3,500.00', 'Termasuk tiket penerbangan', 'FFFFFF'),
         prow('1.  FULL BOARD', 'Single room (1 orang sebilik)', 'RM3,900.00', 'Termasuk tiket penerbangan', 'FFFFFF'),
         prow('2.  GROUND ONLY', 'Twin sharing (2 orang sebilik)', 'RM2,250.00', 'Tidak termasuk tiket penerbangan', 'FBF3F5'),
         prow('2.  GROUND ONLY', 'Single room (1 orang sebilik)', 'RM2,650.00', 'Tidak termasuk tiket penerbangan', 'FBF3F5'),
         prow('3.  HANTAR KERTAS SAHAJA', 'Tanpa hadir (penerbitan sahaja)', 'RM500.00', 'Setiap kertas. Harga khas ahli MAPENA, MAPUM & MAKUMA', 'FFF8E6'),
         row([cell(FULL, [
             para(run('Full Board merangkumi: ', sz=8.5, bold=True, color=NAVY) + run('tiket penerbangan Malaysia Airlines (MAS) bagi laluan Kuala Lumpur–Bangkok–Kuala Lumpur, kelas ekonomi (termasuk bagasi 30 kg), penginapan hotel 3 bintang/setaraf, makan minum sepanjang program, pengangkutan darat menggunakan bas berhawa dingin sepanjang program dan yuran Persidangan Antarabangsa (bernilai RM1,100), termasuk penerbitan kertas dalam prosiding dan bab buku.', sz=8.5)),
             para(run('Ground Only merangkumi: ', sz=8.5, bold=True, color='B40000') + run('penginapan hotel 3 bintang/setaraf, makan minum sepanjang program, pengangkutan darat menggunakan bas berhawa dingin sepanjang program dan yuran Persidangan Antarabangsa (bernilai RM1,100), termasuk penerbitan kertas dalam prosiding dan bab buku. Tidak termasuk tiket penerbangan.', sz=8.5), before=50),
             para(run('Hantar Kertas Sahaja: ', sz=8.5, bold=True, color='8A5A00') + run('kertas penuh dinilai secara double-blind dan, jika diterima, diterbitkan dalam prosiding dan bab buku tanpa perlu hadir ke persidangan.', sz=8.5), before=50),
         ], fill=LBL, span=5, mar=(90, 90, 120, 120))])]
add(table(pg, rows_))
gap(6)
kv([('Bagi Hantar Kertas Sahaja', '(isi jika berkenaan)',
     [para(run('Persidangan:  ', bold=True, color='1E1E1E') + box() + run('  ICPC 2027', color='1E1E1E') + run('\u00a0' * 8) + box() + run('  IConGLOW 2027', color='1E1E1E'), before=20, after=50),
      para(run('Bilangan kertas:  ', bold=True, color='1E1E1E') + text_cc('cth: 1', tag='Bilangan kertas'), after=20)], 600),
    ('Nama Rakan Sebilik', '(bagi pakej Twin sharing, jika ada)', T('Klik untuk isi (jika ada)', tag='Rakan sebilik'), 440),
    ('Kaedah Pembayaran', '(tandakan satu)', [opt('Pesanan Tempatan (LO)'), opt('Pindahan Bank / EFT'), opt('Tuntutan / Pembiayaan Universiti'), opt('Persendirian')], 900)])
gap(10)
# ---------- C ----------
section('BAHAGIAN C : PERAKUAN PESERTA & PENGESAHAN KETUA JABATAN')
half = FULL // 2
half = FULL // 2
def sign_top(title, text):
    return [para(run(title, sz=9, bold=True, color=NAVY)), para(run(text, sz=8.8, color='3C3C3C'), before=60)]
def sign_bot(name_label):
    return [para(run(' '), before=480, border_bottom='7A8499'), para(run('Tandatangan', sz=8, color='5B6478', italic=True), after=80),
            para(run(name_label + '  ', sz=9, bold=True, color='1E1E1E') + text_cc('Klik untuk isi', tag=name_label), before=40),
            para(run('Tarikh :  ', sz=9, bold=True, color='1E1E1E') + date_cc(), before=80)]
M = (110, 110, 140, 140)
NB = '<w:tcBorders><w:top w:val="nil"/></w:tcBorders>'
NT = '<w:tcBorders><w:bottom w:val="nil"/></w:tcBorders>'
add(table([half, FULL - half], [
    row([cell(half, sign_top('PERAKUAN PESERTA', 'Saya dengan ini mengesahkan bahawa maklumat yang diberikan adalah benar dan bersetuju mematuhi syarat penyertaan program.'), valign='top', mar=M, borders=NT),
         cell(FULL - half, sign_top('PENGESAHAN KETUA JABATAN / DEKAN / PENDAFTAR', 'Adalah disahkan bahawa pegawai di atas merupakan ahli MAPENA / MAPUM / MAKUMA dan dibenarkan untuk menyertai program ini.'), valign='top', mar=M, borders=NT)]),
    row([cell(half, sign_bot('Nama :'), valign='bottom', mar=M, borders=NB), cell(FULL - half, sign_bot('Nama & Cop :'), valign='bottom', mar=M, borders=NB)])]))
gap(10)
# ---------- Notes ----------
notes = ['Sila kembalikan borang yang telah lengkap diisi selewat-lewatnya pada 5 Januari 2027 bagi tujuan penyelarasan tiket penerbangan dan penginapan.',
         'Sila lampirkan bersama salinan muka depan pasport antarabangsa yang masih sah tempoh.',
         'Tempat adalah terhad dan penyertaan adalah tertakluk kepada kekosongan.',
         'Peserta pakej Ground Only perlu menguruskan tiket penerbangan sendiri, dan tiba di Bangkok pada 2 Februari 2027 sebelum taklimat jam 4.00 petang.',
         'Pilihan Hantar Kertas Sahaja (RM500 / kertas) adalah harga khas untuk ahli MAPENA, MAPUM & MAKUMA. Kertas penuh perlu dihantar melalui laman web persidangan selewat-lewatnya pada 15 Januari 2027.']
add(table([FULL], [row([cell(FULL, [para(run('NOTA PENTING', sz=9, bold=True, color='B40000'))] +
    [para(run(f'{i}.  ', sz=8.8, bold=True, color='1E1E1E') + run(n, sz=8.8, color='282828'), before=50) for i, n in enumerate(notes, 1)],
    fill='FFF8E6', mar=(110, 110, 160, 160))])], color=GOLD, sz=6))

# settings: keep form fields visible; no protection so anyone can type
doc.core_properties.title = 'Borang Pengesahan Penyertaan Global Horizons 2027 (MAPENA · MAPUM · MAKUMA)'
doc.save(OUT); print('saved', OUT)
