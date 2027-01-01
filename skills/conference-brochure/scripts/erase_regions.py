"""Erase text from a page background image so new text can be laid over it.

The page image is the supplied PDF rasterised at 300 dpi:
    pdftoppm -r 300 -png -f N -l N original.pdf src/pageN     (then rename to src/pageN-bg.png)
Boxes are given in PDF points (from pdf_text_boxes.py); 1 pt = 300/72 px at 300 dpi.

Two modes per box:
  inpaint  (default) rebuilds the background from the pixels around the box; right for
           gradients, photos and textured areas.
  flat     fills the box with the median colour of a thin ring around it; right for plain
           colour bars, where inpaint can leave a faint lighter rectangle.

Usage: python3 erase_regions.py <page-bg.png> x0,y0,x1,y1[:flat] [more boxes ...]
Pad each box by 1-2 pt so anti-aliased edges go too. Look at the result before overlaying.
"""
import sys
import cv2
import numpy as np

K = 300 / 72
path = sys.argv[1]
im = cv2.imread(path)
for spec in sys.argv[2:]:
    box, _, mode = spec.partition(':')
    x0, y0, x1, y1 = [int(float(v) * K) for v in box.split(',')]
    if mode == 'flat':
        ring = np.concatenate([im[max(y0 - 8, 0):max(y0 - 2, 1), x0:x1].reshape(-1, 3),
                               im[y1 + 2:y1 + 8, x0:x1].reshape(-1, 3)])
        im[y0:y1, x0:x1] = np.median(ring, 0).astype(np.uint8)
        print(f'flat   {box}  colour BGR {np.median(ring, 0)}  spread {ring.std(0).round(1)}')
    else:
        m = np.zeros(im.shape[:2], np.uint8)
        m[y0:y1, x0:x1] = 255
        im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
        print(f'inpaint {box}')
cv2.imwrite(path, im)
print('saved', path)
