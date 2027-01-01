"""Turn page1.png, page2.png ... (from render_brochure.js) into WhatsApp-ready JPGs.

Usage: python3 pages_to_jpg.py <png-dir> <name-prefix> [width=1240]
Writes <name-prefix>-page1.jpg ... (A4 ratio, quality 88) and deletes the PNGs,
which are only working files and are large.
"""
import glob, os, re, sys
from PIL import Image

d, prefix = sys.argv[1], sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 1240
pngs = sorted(glob.glob(os.path.join(d, 'page*.png')), key=lambda p: int(re.findall(r'(\d+)', os.path.basename(p))[0]))
for p in pngs:
    n = re.findall(r'(\d+)', os.path.basename(p))[0]
    im = Image.open(p).convert('RGB')
    im.resize((width, round(width * im.height / im.width)), Image.LANCZOS).save(f'{prefix}-page{n}.jpg', quality=88)
    os.remove(p)
    print('saved', f'{prefix}-page{n}.jpg')
