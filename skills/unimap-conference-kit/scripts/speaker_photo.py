#!/usr/bin/env python3
"""Speaker photo: upscale x4 (Real-ESRGAN ONNX), cut out the person (rembg), and put it on a brand background.

Usage:
  python3 speaker_photo.py <in.png|jpg> <out.webp> [--crop x0,y0,x1,y1] [--size 800x1000]
                           [--stops "#1F63F0,#0A3CC8,#072787,#041244"] [--accent "#E3262E"] [--no-bg]

- First run downloads the model to ~/.cache/realesrgan-x4.onnx (about 67 MB) from
  https://huggingface.co/AXERA-TECH/Real-ESRGAN/resolve/main/onnx/realesrgan-x4.onnx
  (fixed 64x64 input, so the image is processed in tiles with an 8 px overlap).
- rembg downloads its 'isnet-general-use' model on first use.
- Needs: pip install onnxruntime rembg pillow numpy
- --stops is the radial gradient (light corner -> dark edge). Default is the Pusat Kaunseling / ICPC palette.
  For another brand pass its own colours (e.g. IConGETech navy/green).
- --no-bg keeps only the upscale (no cut-out) and writes the sharpened photo as is.
Always look at the result: check hair edges and that glasses or hands were not cut away.
"""
import argparse, os, pathlib, urllib.request
import numpy as np
from PIL import Image, ImageFilter

URL = 'https://huggingface.co/AXERA-TECH/Real-ESRGAN/resolve/main/onnx/realesrgan-x4.onnx'

def model_path():
    p = pathlib.Path.home() / '.cache' / 'realesrgan-x4.onnx'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        print('downloading model ...'); urllib.request.urlretrieve(URL, p)
    return str(p)

def upscale(img, T=64, P=8):
    import onnxruntime as ort
    s = ort.InferenceSession(model_path()); name = s.get_inputs()[0].name; C = T - 2 * P
    a = np.asarray(img.convert('RGB'), dtype=np.float32) / 255.; H, W, _ = a.shape
    nh, nw = -(-H // C), -(-W // C)
    pad = np.pad(a, ((P, nh * C - H + P), (P, nw * C - W + P), (0, 0)), mode='reflect')
    out = np.zeros((nh * C * 4, nw * C * 4, 3), np.float32)
    for y in range(nh):
        for x in range(nw):
            t = pad[y * C:y * C + T, x * C:x * C + T].transpose(2, 0, 1)[None]
            r = s.run(None, {name: t})[0][0].transpose(1, 2, 0)
            out[y * C * 4:(y + 1) * C * 4, x * C * 4:(x + 1) * C * 4] = r[P * 4:P * 4 + C * 4, P * 4:P * 4 + C * 4]
    return Image.fromarray((np.clip(out[:H * 4, :W * 4], 0, 1) * 255 + .5).astype(np.uint8))

def hexrgb(h): h = h.strip().lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def background(W, H, stops, accent):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.clip(np.sqrt(((x - W * .78) / W) ** 2 + ((y - H * .12) / H) ** 2) / 1.15, 0, 1)
    pos = np.linspace(0, 1, len(stops)); img = np.zeros((H, W, 3), np.float32)
    for i in range(3): img[..., i] = np.interp(d, pos, [c[i] for c in stops])
    g = np.exp(-(((x - W * .5) / (W * .36)) ** 2 + ((y - H * .36) / (H * .30)) ** 2))   # glow behind the head
    img += (np.array([90, 140, 255]) - img) * g[..., None] * .45
    img += (255 - img) * (((x % 40 < 1.2) | (y % 40 < 1.2)).astype(np.float32) * .05)[..., None]   # faint grid
    if accent:   # thin diagonal pinstripes, bottom-left corner
        pin = (((x + y) % 26 < 1.6) & (x + (H - y) < 420)).astype(np.float32) * .35
        img += (np.array(accent) - img) * pin[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--crop'); ap.add_argument('--size', default='800x1000')
    ap.add_argument('--stops', default='#1F63F0,#0A3CC8,#072787,#041244'); ap.add_argument('--accent', default='#E3262E')
    ap.add_argument('--no-bg', action='store_true'); a = ap.parse_args()
    im = Image.open(a.inp).convert('RGB')
    if a.crop: im = im.crop(tuple(int(v) for v in a.crop.split(',')))
    big = upscale(im); print('upscaled', im.size, '->', big.size)
    W, H = (int(v) for v in a.size.split('x'))
    if a.no_bg:
        big.save(a.out, quality=85); return
    from rembg import remove, new_session
    cut = remove(big, session=new_session('isnet-general-use'), post_process_mask=True).convert('RGBA')
    cut = cut.resize((W, H), Image.LANCZOS)   # keep the crop at the same aspect ratio as --size
    alpha = cut.getchannel('A').filter(ImageFilter.GaussianBlur(.6)); cut.putalpha(alpha)
    bg = background(W, H, [hexrgb(c) for c in a.stops.split(',')], hexrgb(a.accent) if a.accent else None)
    sh = Image.new('RGBA', (W, H), (2, 8, 40, 0)); sh.putalpha(alpha.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .55))
    bg.alpha_composite(sh, (10, 6)); bg.alpha_composite(cut)
    bg.convert('RGB').save(a.out, 'WEBP', quality=82, method=6); print('saved', a.out, (W, H))

main()
