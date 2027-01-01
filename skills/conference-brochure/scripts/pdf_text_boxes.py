"""Find where text sits on an existing PDF page, in PDF points (1 pt = 1/72 in).

Use it before amending a supplied brochure: it tells you the exact box to erase and where
to place the replacement text, and its font size (the box height is roughly 1.15-1.3 x the
font size). Page size is printed too (A4 = 595.28 x 841.89 pt).

Usage: python3 pdf_text_boxes.py <file.pdf> <page-number> [word-or-phrase ...]
With no phrase it lists every line on the page. Needs poppler-utils (pdftotext).
"""
import re, subprocess, sys

pdf, page = sys.argv[1], sys.argv[2]
needles = [n.lower() for n in sys.argv[3:]]
xml = subprocess.run(['pdftotext', '-bbox-layout', '-f', page, '-l', page, pdf, '-'],
                     capture_output=True, text=True, check=True).stdout
pw, ph = re.search(r'<page width="([\d.]+)" height="([\d.]+)"', xml).groups()
print(f'page {page}: {float(pw):.2f} x {float(ph):.2f} pt')
for line in re.findall(r'<line [^>]*>.*?</line>', xml, re.S):
    words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', line)
    if not words:
        continue
    text = ' '.join(w[4] for w in words)
    if needles and not any(n in text.lower() for n in needles):
        continue
    x0 = min(float(w[0]) for w in words); y0 = min(float(w[1]) for w in words)
    x1 = max(float(w[2]) for w in words); y1 = max(float(w[3]) for w in words)
    print(f'x {x0:7.1f}-{x1:7.1f}  y {y0:7.1f}-{y1:7.1f}  h {y1 - y0:5.1f}  {text}')
