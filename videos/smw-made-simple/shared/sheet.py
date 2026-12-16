import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(d + '/t*.png'), key=lambda f: float(os.path.basename(f)[1:-4].replace('_', '.')))
n = len(fs); cols = 4; rows = (n + cols - 1) // cols; w, h = 640, 360
s = Image.new('RGB', (cols * w, rows * (h + 24)), 'white'); dr = ImageDraw.Draw(s)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS)
    x, y = (i % cols) * w, (i // cols) * (h + 24); s.paste(im, (x, y + 24)); dr.text((x + 6, y + 6), os.path.basename(f), fill='red')
s.save(out, quality=88)
