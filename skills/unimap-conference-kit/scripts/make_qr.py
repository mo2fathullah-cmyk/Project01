#!/usr/bin/env python3
"""Make a QR SVG for the submission form and verify it decodes.
Usage: python3 make_qr.py <url> <out.svg> [dark_hex=#0b1f5c]
Needs: pip install segno opencv-python-headless (opencv only for the check)."""
import sys, segno
url, out = sys.argv[1], sys.argv[2]
dark = sys.argv[3] if len(sys.argv) > 3 else '#0b1f5c'
q = segno.make(url, error='m')
q.save(out, scale=10, border=0, dark=dark)
try:
    import cv2, numpy as np, io
    buf = io.BytesIO(); q.save(buf, kind='png', scale=10, border=4); buf.seek(0)
    img = cv2.imdecode(np.frombuffer(buf.read(), np.uint8), cv2.IMREAD_GRAYSCALE)
    got = cv2.QRCodeDetector().detectAndDecode(img)[0]
    print('decoded:', got, 'OK' if got == url else 'MISMATCH')
except ImportError:
    print('saved (install opencv-python-headless to verify)')
