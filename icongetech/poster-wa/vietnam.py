"""IConGETech 2027 poster, Vietnam edition: keeps the original poster design and changes only
what moved (Bangkok -> HCMUT, Ho Chi Minh City, 27-29 July 2027).

Steps on the old 1440x2080 poster (IConGETech2027-poster-bangkok.png):
  1. logo rows (top plate and footer): CEGeoGTech, UniMAP, HCMUT, WIIPA, TUIASI (NRCT and ATIP removed)
  2. the Thai temple artwork on the left is painted out (background continued from the right)
  3. old text is erased: hero date and venue, the Important Dates list, footer email/website
  4. a brush-stroke Vietnam flag is drawn (our own artwork, in the style the organiser chose)
Writes vn-bg.png and vn-flag.png; vn-overlay.html puts the new text and the flag on top.
"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
src = Image.open(os.path.join(H, 'IConGETech2027-poster-bangkok.png')).convert('RGB')
orig = np.asarray(src).astype(np.float32)
im = src.copy()
A = lambda f: Image.open(os.path.join(R, 'combined3', 'assets', f)).convert('RGBA')
LOGOS = [(A('cegeogtech.png'), 1.0), (A('logo-unimap.png'), 1.0),
         (Image.open(os.path.join(H, '..', 'poster-vn', 'assets', 'hcmut.png')).convert('RGBA'), 1.12),
         (A('wiipa.png'), 0.98), (A('tuiasi.png'), 1.08)]

def logo_row(cx, cy, h, gap):
    items = [(a.resize((round(a.width * h * k / a.height), round(h * k)), Image.LANCZOS)) for a, k in LOGOS]
    width = sum(i.width for i in items) + gap * (len(items) - 1)
    x = cx - width / 2
    for i in items:
        im.paste(i, (round(x), round(cy - i.height / 2)), i); x += i.width + gap
    return width

d = ImageDraw.Draw(im)
# 1a. top plate (same height as before, centred on the poster)
items_w = logo_row(-10000, 162, 78, 44)   # measure only (drawn off-canvas)
half = max(items_w / 2 + 46, 459)        # never narrower than the old plate (x 261-1179), so it is fully covered
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((720 - half, 84, 720 + half, 240), radius=22, fill='white')
im.paste(ov, (0, 0), ov)
logo_row(720, 162, 78, 44)
# 1b. footer row in the white band left of the diagonal
d = ImageDraw.Draw(im); d.rectangle((0, 1942, 796, 2080), fill='white')
logo_row(398, 2012, 54, 22)

# 2. paint out the Thai temple (left of the CALL FOR PAPERS ribbon)
a = np.asarray(im).astype(np.float32)
y0, y1 = 548, 924
top_c = np.median(orig[y0 - 4:y0, 0:440].reshape(-1, 3), 0)       # sky just above the artwork
bot_c = np.median(orig[910:918, 470:700].reshape(-1, 3), 0)        # dark river just right of it
t = np.clip((np.arange(orig.shape[0]) - y0) / (y1 - y0), 0, 1)[:, None]
ref = top_c * (1 - t) + bot_c * t                                   # smooth sky-to-river gradient per row
fill = np.repeat(ref[:, None, :], orig.shape[1], axis=1)
xx = np.arange(orig.shape[1])[None, :, None]
fill *= (0.82 + 0.18 * np.clip(xx / 450, 0, 1))                # slightly darker toward the left edge
fill += np.random.default_rng(3).normal(0, 2.2, fill.shape)     # grain, like the photo
m = np.zeros(orig.shape[:2], np.float32)
m[y0:y1, :380] = 1
m[712:y1, 380:460] = 1
m = cv2.GaussianBlur(m, (0, 0), 14)
m[y0 + 30:y1, :350] = 1; m[y1:, :] = 0; m[:y0 - 20, :] = 0
a = a * (1 - m[..., None]) + fill * m[..., None]
gold = (orig[..., 0] > 140) & (orig[..., 1] > 105) & (orig[..., 2] < 150) & (orig[..., 0] - orig[..., 2] > 60)
keep = np.zeros_like(gold); keep[592:708, 370:1070] = True           # the ribbon stays as it was
a[gold & keep] = orig[gold & keep]
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# 3. erase old text (bright glyphs only) and rebuild the background under them
bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
L = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
mask = np.zeros(L.shape, np.uint8)
for (x0, yA, x1, yB, th) in [(425, 726, 1012, 790, 95), (250, 796, 1190, 842, 120), (480, 840, 960, 880, 120),
                             (755, 1040, 1395, 1345, 135), (940, 1972, 1390, 2060, 105)]:
    sub = (L[yA:yB, x0:x1] > th).astype(np.uint8) * 255
    mask[yA:yB, x0:x1] = np.maximum(mask[yA:yB, x0:x1], sub)
mask = cv2.dilate(mask, np.ones((11, 11), np.uint8))
bgr = cv2.inpaint(bgr, mask, 9, cv2.INPAINT_TELEA)
# the dates list sits on a smooth gradient: replace it with a row-wise blend for a clean finish
for y in range(1038, 1348):
    l, r = bgr[y, 748].astype(np.float32), bgr[y, 1398].astype(np.float32)
    t = np.linspace(0, 1, 1398 - 748)[:, None]
    bgr[y, 748:1398] = (l * (1 - t) + r * t).astype(np.uint8)
for y in range(1966, 2066):                                   # footer contact area: same clean row blend
    l, r = bgr[y, 945].astype(np.float32), bgr[y, 1406].astype(np.float32)
    t = np.linspace(0, 1, 1406 - 945)[:, None]
    bgr[y, 945:1406] = (l * (1 - t) + r * t).astype(np.uint8)
im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
# 3b. no payment details on the poster: remove that block and re-arrange the lower half
#     (Scopus badge moves down into that space, the topic list is spaced out to fill the left column)
a = np.asarray(im).astype(np.float32)
def row_blend(x0, x1, y0, y1):
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    l, r = a[y0:y1, x0:x0 + 1].copy(), a[y0:y1, x1:x1 + 1].copy()
    a[y0:y1, x0:x1] = l * (1 - t) + r * t
row_blend(48, 706, 1036, 1648)          # topics + badge area (left column)
row_blend(48, 905, 1676, 1796)          # PAYMENT DETAILS heading and first lines
row_blend(48, 612, 1796, 1912)          # remaining payment lines
Lo = orig.mean(2)
def paste_masked(y0, y1, x0, x1, dx, dy, scale, mask):
    src_ = orig[y0:y1, x0:x1]; m_ = mask[y0:y1, x0:x1].astype(np.float32)
    if scale != 1:
        sz = (round((x1 - x0) * scale), round((y1 - y0) * scale))
        src_ = cv2.resize(src_, sz, interpolation=cv2.INTER_CUBIC); m_ = cv2.resize(m_, sz, interpolation=cv2.INTER_LINEAR)
    h_, w_ = m_.shape
    reg = a[dy:dy + h_, dx:dx + w_]
    reg[:] = reg * (1 - m_[..., None]) + src_ * m_[..., None]
# topics: glyph mask (bright text), grown a little and feathered
tm = (Lo > 105).astype(np.uint8)
tm = cv2.GaussianBlur(cv2.dilate(tm, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2)
starts = [1046, 1085, 1124, 1164, 1203, 1242, 1280, 1320, 1359, 1397, 1436]
for i, y in enumerate(starts):
    paste_masked(y - 5, y + 36, 60, 700, 64, 1042 + i * 52, 1.06, tm)
# Scopus badge: its gold shape, holes filled, feathered; scaled 1.25 into the old payment space
g = ((orig[..., 0] > 110) & (orig[..., 0] - orig[..., 2] > 45)).astype(np.uint8)
g[:1488] = 0; g[1640:] = 0; g[:, :60] = 0; g[:, 680:] = 0
g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
cnts, _ = cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
bm = np.zeros_like(g); cv2.drawContours(bm, cnts, -1, 1, -1)
bm = cv2.GaussianBlur(cv2.dilate(bm, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)
paste_masked(1488, 1640, 60, 680, 64, 1700, 1.25, bm)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
im.save(os.path.join(H, 'vn-bg.png'))

# 4. brush-stroke Vietnam flag (drawn here, not copied)
W, Hh = 1000, 640
rnd = random.Random(11)
fl = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); g = ImageDraw.Draw(fl)
reds = [(226, 35, 26), (210, 24, 30), (238, 52, 30), (196, 18, 32), (230, 40, 36), (244, 66, 34)]
slope, top = -0.16, 250
def yb(x, k): return top + k + slope * x + 14 * math.sin(x / 260)
for k in range(0, 300, 6):
    xs = rnd.uniform(40, 170) + abs(k - 150) * 0.35
    xe = rnd.uniform(820, 960) - abs(k - 150) * 0.25
    th = rnd.uniform(10, 24); col = rnd.choice(reds) + (255,)
    pts_t = [(x, yb(x, k) - th / 2 + rnd.uniform(-1.5, 1.5)) for x in np.linspace(xs, xe, 30)]
    pts_b = [(x, yb(x, k) + th / 2 + rnd.uniform(-1.5, 1.5)) for x in np.linspace(xe, xs, 30)]
    g.polygon(pts_t + pts_b, fill=col)
    for _ in range(rnd.randint(1, 3)):                        # ragged bristle tails at both ends
        e = rnd.choice([xs, xe]); dirn = -1 if e == xs else 1; ln = rnd.uniform(30, 120)
        yy = yb(e, k) + rnd.uniform(-th / 2, th / 2)
        g.line([(e, yy), (e + dirn * ln, yy + slope * dirn * ln)], fill=col, width=rnd.randint(2, 6))
er = ImageDraw.Draw(fl)
alpha = fl.getchannel('A'); ea = ImageDraw.Draw(alpha)
for _ in range(170):                                          # dry-brush gaps
    x = rnd.uniform(120, 900); k = rnd.uniform(10, 290); ln = rnd.uniform(18, 110)
    ea.line([(x, yb(x, k)), (x + ln, yb(x + ln, k))], fill=0, width=rnd.choice([1, 2, 2, 3]))
fl.putalpha(alpha)
for _ in range(60):                                           # splatter
    x = rnd.choice([rnd.uniform(20, 140), rnd.uniform(860, 990)]); k = rnd.uniform(-20, 320); r_ = rnd.uniform(1.5, 4)
    g.ellipse((x - r_, yb(x, k) - r_, x + r_, yb(x, k) + r_), fill=rnd.choice(reds) + (255,))
cx, cy, Rr = 500, yb(500, 150) + 6, 118
star = [(cx + (Rr if i % 2 == 0 else Rr * 0.382) * math.cos(-math.pi / 2 + i * math.pi / 5 + 0.08),
         cy + (Rr if i % 2 == 0 else Rr * 0.382) * math.sin(-math.pi / 2 + i * math.pi / 5 + 0.08)) for i in range(10)]
g.polygon(star, fill=(255, 236, 24, 255))
fl = fl.filter(ImageFilter.GaussianBlur(0.6))
fl.crop(fl.getbbox()).save(os.path.join(H, 'vn-flag.png'))
print('saved vn-bg.png and vn-flag.png')
