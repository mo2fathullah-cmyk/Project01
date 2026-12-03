"""Enjin render video sinematik Tasnim (720x1280, 30fps, sesuai Instagram Reels).

Cara guna:
    python3 bina_video.py [projek.json] [--cepat] [--dari S --hingga S]

Setiap babak dalam fail projek boleh senaraikan "media" sendiri:
    {"fail": "video/klip.mp4", "mula": 2.0, "tamat": 9.5,   # potong klip
     "beku": 6.8,                 # bekukan satu bingkai (jadi gambar)
     "zum": [1.0, 1.1], "fokus": [0.5, 0.4],   # gerakan kamera perlahan
     "penuh": true,               # isi skrin walaupun media melintang
     "durasi": 4.8, "asal": true} # tempoh syot, kekalkan bunyi asal
Tanpa "media", fail diambil dari rakaman/<id_babak>/ (papan cerita jika kosong).

Peralihan antara babak ("peralihan": {"jenis": ..., "saat": ...}):
    pudar, hitam, cahaya (kebocoran cahaya), putih (kilat), sapu (whip pan), zum
Potongan dalam babak: "potong": "kilau" (kilauan cahaya di setiap potongan).

Lagu ("lagu"): dimainkan berterusan; babak "muzik": "senyap" menjeda lagu
(lagu pudar keluar, kemudian bersambung dari titik yang sama). Sempadan babak
dikunci pada grid rentak lagu ("grid": {"tempoh": 1.2, "fasa": 0.45}).
"""
import json
import subprocess
import sys
import textwrap
import wave
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import muzik

ROOT = Path(__file__).resolve().parent
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
CFG_PATH = Path(_args[0]).resolve() if _args and _args[0].endswith(".json") else ROOT / "projek.json"
CFG = json.loads(CFG_PATH.read_text(encoding="utf-8"))
BASE = CFG_PATH.parent
OUT = CFG["keluaran"]
W, H, FPS = OUT["lebar"], OUT["tinggi"], OUT["fps"]
SR = muzik.SR
VID_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".3gp", ".webm"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".heic", ".webp"}

GOLD = np.array([0.93, 0.76, 0.45], np.float32)
CREAM = (246, 238, 226)
GOLD8 = (236, 194, 116)
SOFT8 = (210, 204, 194)

FONT_SERIF = ROOT / "fon" / "CormorantGaramond[wght].ttf"
FONT_ITAL = ROOT / "fon" / "CormorantGaramond-Italic[wght].ttf"
FONT_SANS = ROOT / "fon" / "Montserrat[wght].ttf"
FONT_ARAB = ROOT / "fon" / "Amiri-Bold.ttf"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade_win(t, t_in, t_out, dur_in=0.8, dur_out=0.6):
    return ease((t - t_in) / dur_in) * (1 - ease((t - t_out) / dur_out))


def bell(u):
    return float(np.sin(np.pi * min(max(u, 0), 1)) ** 1.5)


# ---------------------------------------------------------------- teks
_fcache, _tcache = {}, {}


def font(path, size, wght):
    key = (path, size, wght)
    if key not in _fcache:
        f = ImageFont.truetype(str(path), size)
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
        _fcache[key] = f
    return _fcache[key]


def _premul(img, blur=9, strength=0.55):
    arr = np.asarray(img).astype(np.float32) / 255
    a = arr[..., 3:]
    sh = np.asarray(img.split()[3].filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)[..., None] / 255 * strength
    return np.concatenate([arr[..., :3] * a, a + sh * (1 - a)], 2)


def text_img(text, path, size, wght=500, fill=CREAM, track=0, shadow=True):
    key = (text, str(path), size, wght, fill, track, shadow)
    if key in _tcache:
        return _tcache[key]
    f = font(path, size, wght)
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + track * max(len(text) - 1, 0)) + 4
    asc, desc = f.getmetrics()
    pad = 30
    img = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for ch, w_ in zip(text, widths):
        d.text((x, pad), ch, font=f, fill=fill + (255,))
        x += w_ + track
    out = _premul(img, strength=0.55 if shadow else 0.0)
    _tcache[key] = out
    return out


def arab_img(text, size, fill=CREAM):
    key = ("ar", text, size, fill)
    if key in _tcache:
        return _tcache[key]
    f = ImageFont.truetype(str(FONT_ARAB), size)
    l, t, r, b = f.getbbox(text, direction="rtl")
    pad = 40
    img = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t), text, font=f, fill=fill + (255,), direction="rtl")
    _tcache[key] = _premul(img, 10, 0.65)
    return _tcache[key]


def logo_img(size):
    key = ("logo", size)
    if key in _tcache:
        return _tcache[key]
    im = Image.open(ROOT / "logo.png").convert("RGBA").resize((size - 16, size - 16), Image.LANCZOS)
    disc = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse((20, 20, 20 + size, 20 + size), fill=(255, 255, 255, 255))
    glow = disc.split()[3].filter(ImageFilter.GaussianBlur(14))
    disc.alpha_composite(im, (28, 28))
    arr = np.asarray(disc).astype(np.float32) / 255
    g = np.asarray(glow).astype(np.float32)[..., None] / 255 * 0.35
    rgb = arr[..., :3] * arr[..., 3:] + GOLD * g * (1 - arr[..., 3:])
    _tcache[key] = np.concatenate([rgb, arr[..., 3:] + g * (1 - arr[..., 3:])], 2)
    return _tcache[key]


def blit(frame, rgba, cx, cy, alpha, anchor="c"):
    if alpha <= 0.001:
        return
    h, w = rgba.shape[:2]
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2)
    fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    src = rgba[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    reg = frame[fy0:fy1, fx0:fx1]
    reg *= 1 - src[..., 3:] * alpha
    reg += src[..., :3] * alpha


def wrap_lines(text, width):
    return textwrap.wrap(text, width) or [""]


# ---------------------------------------------------------------- rupa
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
VIGNETTE = (1 - 0.42 * np.clip(_r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
_sy = np.linspace(0, 1, H, dtype=np.float32)
SCRIM = (1 - 0.5 * np.clip((_sy - 0.62) / 0.38, 0, 1) ** 1.3
         - 0.25 * np.clip((0.16 - _sy) / 0.16, 0, 1))[:, None, None]
_g = np.random.default_rng(3)
GRAIN = [np.kron(_g.normal(0, 1, (H // 2, W // 2)).astype(np.float32), np.ones((2, 2), np.float32))[..., None]
         for _ in range(6)]


def grade(f):
    """Gred sinematik: hitam diangkat, lengkung-S lembut, bayang teal, sorotan hangat."""
    f = f * 0.93 + 0.035
    s = f * f * (3 - 2 * f)
    f = f * 0.62 + s * 0.38
    lum = f[..., 0:1] * 0.3 + f[..., 1:2] * 0.59 + f[..., 2:3] * 0.11
    f = lum + (f - lum) * 0.86
    f = f + (1 - lum) * np.array([-0.012, 0.006, 0.022], np.float32) \
          + lum * np.array([0.03, 0.012, -0.022], np.float32)
    return np.clip(f, 0, 1)


def finish(f, i):
    f = f * VIGNETTE
    lum = f.mean(2, keepdims=True)
    f = f + GRAIN[i % len(GRAIN)] * (0.011 + 0.014 * (1 - lum))
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


class Bokeh:
    def __init__(self, seed, n=26, color=GOLD, strength=0.5):
        r = np.random.default_rng(seed)
        self.p = [dict(x=r.uniform(0, W), y=r.uniform(0, H), rad=r.uniform(8, 46), vy=r.uniform(-14, -4),
                       vx=r.uniform(-4, 4), ph=r.uniform(0, 6), a=r.uniform(0.15, 0.6)) for _ in range(n)]
        self.color, self.strength, self.spr = color, strength, {}

    def sprite(self, rad):
        k = int(rad)
        if k not in self.spr:
            s = np.arange(-2 * k, 2 * k + 1, dtype=np.float32)
            d = np.sqrt(s[None] ** 2 + s[:, None] ** 2) / k
            self.spr[k] = (np.clip(1.15 - d, 0, 1) ** 0.6 * np.exp(-d * d * 0.6))[..., None]
        return self.spr[k]

    def draw(self, f, t):
        for q in self.p:
            x, y = (q["x"] + q["vx"] * t) % W, (q["y"] + q["vy"] * t) % H
            a = q["a"] * (0.6 + 0.4 * np.sin(t * 0.8 + q["ph"])) * self.strength
            spr = self.sprite(q["rad"])
            h = spr.shape[0]
            x0, y0 = int(x - h / 2), int(y - h / 2)
            fx0, fy0, fx1, fy1 = max(x0, 0), max(y0, 0), min(x0 + h, W), min(y0 + h, H)
            if fx1 > fx0 and fy1 > fy0:
                f[fy0:fy1, fx0:fx1] += spr[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0] * self.color * a


def gradient(top, bottom):
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    return (np.array(top, np.float32) * (1 - t) + np.array(bottom, np.float32) * t) * np.ones((1, W, 1), np.float32)


# ---------------------------------------------------------------- peralihan
_LW, _LH = 90, 160


def light_leak(u, seed):
    """Kebocoran cahaya filem: tompok hangat yang melintas skrin."""
    r = np.random.default_rng(seed)
    ys, xs = np.mgrid[0:_LH, 0:_LW].astype(np.float32)
    out = np.zeros((_LH, _LW, 3), np.float32)
    cols = [(1.0, 0.55, 0.22), (1.0, 0.82, 0.45), (1.0, 0.45, 0.42)]
    for k in range(3):
        cx = (r.uniform(-0.3, 0.2) + u * r.uniform(0.8, 1.4)) * _LW
        cy = r.uniform(0.1, 0.9) * _LH
        rad = r.uniform(0.45, 0.8) * _LW
        d2 = ((xs - cx) ** 2 + (ys - cy) ** 2) / rad ** 2
        out += np.exp(-d2 * 1.6)[..., None] * np.array(cols[k], np.float32) * r.uniform(0.6, 1.0)
    img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return np.asarray(img).astype(np.float32) / 255


def screen(base, layer, amt):
    return 1 - (1 - base) * (1 - np.clip(layer * amt, 0, 1))


def hblur(f, k):
    k = int(k)
    if k < 2:
        return f
    c = np.cumsum(np.pad(f, ((0, 0), (k, k), (0, 0)), mode="edge"), axis=1)
    return (c[:, 2 * k:] - c[:, :-2 * k]) / (2 * k)


def zoom_frame(f, z, fx=0.5, fy=0.5):
    if abs(z - 1) < 1e-3:
        return f
    cw, ch = W / z, H / z
    cx = min(max(fx * W, cw / 2), W - cw / 2)
    cy = min(max(fy * H, ch / 2), H - ch / 2)
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    im = im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)
    return np.asarray(im).astype(np.float32) / 255


def transition(f1, f2, u, kind, seed):
    e = ease(u)
    if kind == "hitam":
        return f1 * (1 - ease(u * 2)) if u < 0.5 else f2 * ease(u * 2 - 1)
    if kind == "putih":
        return screen(f1 * (1 - e) + f2 * e, np.ones_like(f1), 0.95 * bell(u))
    if kind == "cahaya":
        base = f1 * (1 - e) + f2 * e
        return screen(base, light_leak(u, seed), 1.1 * bell(u))
    if kind == "sapu":
        off = int(e * W)
        out = np.empty_like(f1)
        out[:, :W - off] = f1[:, off:]
        out[:, W - off:] = f2[:, :off]
        speed = 6 * u * (1 - u)  # terbitan ease (maks 1.5)
        return hblur(out, 70 * speed)
    if kind == "zum":
        a = zoom_frame(f1, 1 + 0.45 * e)
        b = zoom_frame(f2, 1.3 - 0.3 * e)
        m = ease((u - 0.3) / 0.4)
        return screen(a * (1 - m) + b * m, np.ones_like(a), 0.35 * bell(u))
    return f1 * (1 - e) + f2 * e


# ---------------------------------------------------------------- media
def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                       capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = vs.get("width", W), vs.get("height", H)
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if abs(int(vs.get("tags", {}).get("rotate", rot))) % 180 == 90:
        w, h = h, w
    num, den = (vs.get("avg_frame_rate") or "30/1").split("/")
    return dict(w=w, h=h, fps=float(num) / float(den) if float(den) else 30.0,
                dur=float(info.get("format", {}).get("duration") or 0),
                audio=any(s.get("codec_type") == "audio" for s in info.get("streams", [])),
                hdr=vs.get("color_transfer") in ("arib-std-b67", "smpte2084"))


def load_image(path):
    try:
        im = Image.open(path)
    except Exception:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1", "-f", "image2pipe",
                            "-vcodec", "png", "-"], capture_output=True)
        im = Image.open(BytesIO(r.stdout))
    return ImageOps.exif_transpose(im).convert("RGB")


def grab_frame(path, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(BytesIO(r.stdout)).convert("RGB")


S = 1.5  # skala komposisi gambar (lebih tajam bila dizum)


def compose(im, penuh=False):
    """Susun gambar ke kanvas 9:16 (W*S x H*S). Melintang: latar kabur + gambar penuh lebar."""
    CW, CH = int(W * S), int(H * S)
    iw, ih = im.size
    if iw / ih > 0.8 and not penuh:
        sc = CH / ih
        bg = im.resize((int(iw * sc), CH), Image.LANCZOS)
        bx = (bg.width - CW) // 2
        bg = bg.crop((bx, 0, bx + CW, CH)).filter(ImageFilter.GaussianBlur(30))
        bg = Image.eval(bg, lambda v: int(v * 0.62))
        fg = im.resize((CW, int(ih * CW / iw)), Image.LANCZOS)
        bg.paste(fg, (0, (CH - fg.height) // 2))
        return bg
    sc = max(CW / iw, CH / ih)
    im = im.resize((max(CW, int(iw * sc)), max(CH, int(ih * sc))), Image.LANCZOS)
    x, y = (im.width - CW) // 2, (im.height - CH) // 2
    return im.crop((x, y, x + CW, y + CH))


def kenburns(base, n, zoom, focus):
    CW, CH = base.size
    for i in range(n):
        u = i / max(n - 1, 1)
        u = ease(u) * 0.7 + u * 0.3
        z = zoom[0] + (zoom[1] - zoom[0]) * u
        cw, ch = CW / z, CH / z
        cx = min(max(focus[0] * CW, cw / 2), CW - cw / 2)
        cy = min(max(focus[1] * CH, ch / 2), CH - ch / 2)
        fr = base.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC)
        yield np.asarray(fr).astype(np.float32) / 255


class Shot:
    def __init__(self, spec, scene):
        if isinstance(spec, (str, Path)):
            spec = {"fail": str(spec)}
        self.spec = spec
        p = Path(spec["fail"])
        self.path = p if p.is_absolute() else (BASE / p)
        if not self.path.exists():
            self.path = ROOT / p
        self.is_img = self.path.suffix.lower() in IMG_EXT or "beku" in spec
        self.zoom = spec.get("zum", [1.0, 1.08] if self.is_img else [1.0, 1.04])
        self.focus = spec.get("fokus", [0.5, 0.5])
        self.keep_audio = False
        self.mula = float(spec.get("mula", 0))
        if self.path.suffix.lower() in VID_EXT:
            self.info = probe(self.path)
            tamat = float(spec.get("tamat", self.info["dur"]))
            self.laju = float(spec.get("laju", 1.0))
            self.avail = 10 ** 6 if self.is_img else int((tamat - self.mula) / self.laju * FPS)
            self.keep_audio = bool(spec.get("asal")) and self.info["audio"] and self.laju == 1.0 and not self.is_img
        else:
            self.info, self.avail = None, 10 ** 6

    def frames(self, n):
        if self.is_img:
            im = grab_frame(self.path, float(self.spec["beku"])) if "beku" in self.spec else load_image(self.path)
            yield from kenburns(compose(im, self.spec.get("penuh", False)), n, self.zoom, self.focus)
            return
        info = self.info
        pre = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
               "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,") if info["hdr"] else ""
        sp = f"setpts={self.laju:.4f}*PTS," if self.laju != 1 else ""
        if info["w"] / max(info["h"], 1) > 0.8 and not self.spec.get("penuh"):
            vf = (f"[0:v]{pre}{sp}fps={FPS},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,"
                  f"crop={W}:{H},boxblur=24:2,eq=brightness=-0.12:saturation=0.8[bg];"
                  f"[b]scale={W}:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,format=rgb24")
        else:
            vf = (f"[0:v]{pre}{sp}fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W}:{H},format=rgb24")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.mula:.3f}", "-i", str(self.path), "-an",
               "-filter_complex", vf, "-frames:v", str(n), "-f", "rawvideo", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        size, last, got = W * H * 3, None, 0
        while got < n:
            buf = p.stdout.read(size)
            if len(buf) < size:
                break
            last = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            u = got / max(n - 1, 1)
            z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * (ease(u) * 0.7 + u * 0.3)
            got += 1
            yield zoom_frame(last, z, *self.focus)
        p.stdout.close()
        p.wait()
        while got < n:  # klip terlalu pendek: tahan bingkai terakhir
            got += 1
            yield zoom_frame(last, self.zoom[1], *self.focus) if last is not None else np.zeros((H, W, 3), np.float32)


def allocate(shots, n):
    """Agih bingkai: syot dengan "durasi" dahulu, baki dibahagi sama rata (hormat panjang klip)."""
    alloc = [0] * len(shots)
    fixed = [i for i, s in enumerate(shots) if "durasi" in s.spec]
    for i in fixed:
        alloc[i] = int(round(float(shots[i].spec["durasi"]) * FPS))
    free = [i for i in range(len(shots)) if i not in fixed]
    left = n - sum(alloc)
    while free and left > 0:
        share = left // len(free)
        nxt = []
        for i in free:
            g = min(max(share, 1), shots[i].avail - alloc[i], left)
            alloc[i] += g
            left -= g
            if alloc[i] < shots[i].avail:
                nxt.append(i)
        if not nxt or share == 0:
            break
        free = nxt
    diff = n - sum(alloc)
    alloc[-1] += diff  # pastikan jumlah tepat
    return alloc


# ---------------------------------------------------------------- babak
def pretty(sid):
    return sid.split("_", 1)[1].replace("_", " ").upper()


class Scene:
    def __init__(self, cfg, index):
        self.c, self.i = cfg, index
        if "media" in cfg:
            specs = cfg["media"]
        else:
            d = ROOT / "rakaman" / cfg["id"]
            specs = sorted(str(p) for p in d.glob("*") if p.suffix.lower() in VID_EXT | IMG_EXT) if d.exists() else []
        self.shots = [Shot(s, cfg) for s in specs]
        self.bokeh = Bokeh(index * 11 + 5)
        tr = cfg.get("peralihan", {})
        self.tr_kind = tr.get("jenis", "pudar")
        self.tr_half = int(round(float(tr.get("saat", 0.6)) * FPS / 2))

    def plan(self, n, lead):
        self.n, self.lead = n, lead
        self.timeline_audio, self.cuts = [], []
        self.alloc = allocate(self.shots, n) if self.shots else []
        t = self.t0 - lead / FPS
        acc = 0
        for s, k in zip(self.shots, self.alloc):
            if s.keep_audio and k > 0:
                self.timeline_audio.append((t, s.path, s.mula, k / FPS))
            t += k / FPS
            acc += k
            self.cuts.append(acc)
        self.cuts = self.cuts[:-1]

    def frames(self):
        kind = self.c["jenis"]
        gen = self._media() if (kind == "rakaman" and self.shots) else self._card()
        kilau = self.c.get("potong") == "kilau"
        for j, f in enumerate(gen):
            if kilau:
                for ci, cut in enumerate(self.cuts):
                    d = j - cut
                    if -7 <= d <= 7:
                        f = screen(f, light_leak((d + 7) / 14, self.i * 31 + ci), 0.9 * bell((d + 7) / 14))
            self.overlay(f, (j - self.lead) / FPS)
            yield f

    def _media(self):
        g = float(self.c.get("gelap_atas", 0))
        mask = SCRIM * (1 - g * np.clip((0.45 - _sy) / 0.45, 0, 1) ** 0.6)[:, None, None] if g else SCRIM
        for s, k in zip(self.shots, self.alloc):
            if k > 0:
                for f in s.frames(k):
                    yield grade(f) * mask

    def _card(self):
        kind = self.c["jenis"]
        src = None
        if self.shots:
            src = self.shots[0].frames(self.n)
        for j in range(self.n):
            lt = (j - self.lead) / FPS
            if kind == "kad_pembukaan":
                f = np.zeros((H, W, 3), np.float32)
                self.bokeh.strength = 0.18 * ease(lt / 3)
                self.bokeh.draw(f, lt)
            elif src is not None:
                dim = {"kad_penutup": 0.62, "kad_judul": 0.85}.get(kind, 1.0)
                f = grade(next(src)) * dim * (SCRIM if kind == "kad_penutup" else 1)
            elif kind == "rakaman":
                f = gradient((0.06, 0.07, 0.09), (0.16, 0.14, 0.13))
                self.bokeh.strength = 0.35
                self.bokeh.draw(f, lt)
            else:
                f = gradient((0.05, 0.035, 0.03), (0.13, 0.085, 0.055))
                self.bokeh.strength = 0.5
                self.bokeh.draw(f, lt)
            yield f

    # ------------------------------------------------ hamparan teks
    def overlay(self, f, t):
        c, kind, D = self.c, self.c["jenis"], self.dur
        if kind == "kad_pembukaan":
            l1, l2 = c["teks"]
            blit(f, text_img(l1, FONT_ITAL, 50, 450), W / 2, H * 0.46 - 6 * ease(t / 3), fade_win(t, 0.5, D / 2 - 0.5, 1.1, 0.7))
            blit(f, text_img(l2, FONT_ITAL, 50, 450), W / 2, H * 0.5 - 6 * ease((t - D / 2) / 3), fade_win(t, D / 2, D + 5, 1.2))
            return
        if kind == "kad_judul":
            return self._title(f, t)
        if kind == "kad_penutup":
            return self._ending(f, t)
        if not self.shots:
            self._placeholder(f, t)
        if c.get("label"):
            blit(f, text_img(c["label"].upper(), FONT_SANS, 19, 600, GOLD8, track=6), W / 2, 150,
                 fade_win(t, 0.3, min(3.2, D - 0.6), 0.7, 0.6))
        if c.get("kapsyen"):
            caps = c["kapsyen"] if isinstance(c["kapsyen"], list) else [c["kapsyen"]]
            wts = np.cumsum([0] + [len(x) + 18 for x in caps], dtype=float)
            edges = 0.2 + (D - 0.4) * wts / wts[-1]  # baris panjang dapat masa lebih
            for ci, cap in enumerate(caps):
                t_in = 0.6 if ci == 0 else edges[ci]
                t_out = D - 0.6 if ci == len(caps) - 1 else edges[ci + 1] - 0.1
                a = fade_win(t, t_in, t_out, 0.8, 0.5)
                lines = wrap_lines(cap, 30)
                for k, ln in enumerate(lines):
                    y = 1040 + k * 58 - (len(lines) - 1) * 29 - 8 * ease((t - t_in) / 1.6)
                    blit(f, text_img(ln, FONT_ITAL, 54, 500), W / 2, y, a)
        if c.get("tilawah"):
            self._tilawah(f, t)

    def _placeholder(self, f, t):
        c = self.c
        a = fade_win(t, 0.1, self.dur - 0.1, 0.5, 0.4) * 0.92
        blit(f, text_img("RAKAMAN " + c["id"].split("_")[0], FONT_SANS, 17, 600, GOLD8, track=6), W / 2, 470, a)
        blit(f, text_img(pretty(c["id"]), FONT_SERIF, 54 if len(c["id"]) > 16 else 64, 600), W / 2, 530, a)
        for k, ln in enumerate(wrap_lines(c.get("cadangan", ""), 34)):
            blit(f, text_img(ln, FONT_SANS, 22, 400, (205, 200, 190), shadow=False), W / 2, 610 + k * 34, a * 0.85)

    def _tilawah(self, f, t):
        tl, D = self.c["tilawah"], self.dur
        y = tl.get("y", 250)
        a = fade_win(t, tl.get("mula", 0.8), D - 0.8, 1.4, 0.8)
        blit(f, arab_img(tl["arab"], 92), W / 2, y - 8 * ease((t - 0.8) / 2), a)
        blit(f, text_img(tl["ayat"].upper(), FONT_SANS, 20, 600, GOLD8, track=6), W / 2, y + 92, a)
        blit(f, text_img(tl["oleh"], FONT_ITAL, 42, 500), W / 2, y + 160, fade_win(t, tl.get("mula", 0.8) + 0.8, D - 0.8, 1.2, 0.8))

    def _title(self, f, t):
        D, out = self.dur, self.dur - 0.3
        a = fade_win(t, 0.5, out, 1.2)
        if self.shots:  # latar banner majlis: nama di atas, gelaran di bawah
            blit(f, text_img(CFG["nama"].upper(), FONT_SERIF, 112, 600, track=22), W / 2, 300 - 12 * ease((t - 0.5) / 1.8), a)
            lw = int(90 * ease((t - 1.0) / 1.0))
            for sx in (-1, 1):
                x0 = int(W / 2 + sx * 70)
                xa, xb = (x0, x0 + lw) if sx > 0 else (x0 - lw, x0)
                f[384:386, xa:xb] = f[384:386, xa:xb] * (1 - a) + GOLD * a
            blit(f, text_img(CFG["gelaran"], FONT_ITAL, 50, 500, GOLD8), W / 2, 960, fade_win(t, 1.2, out, 1.0))
            return
        blit(f, logo_img(150), W / 2, 380 - 10 * ease(t / 1.5), fade_win(t, 0.1, out, 1.0))
        blit(f, text_img(CFG["nama"].upper(), FONT_SERIF, 112, 600, track=22), W / 2, 590, a)
        blit(f, text_img(CFG["gelaran"], FONT_ITAL, 50, 500, GOLD8), W / 2, 740, fade_win(t, 1.4, out, 1.0))
        a3 = fade_win(t, 2.1, out, 1.0)
        blit(f, text_img(CFG["majlis"].upper(), FONT_SANS, 21, 600, track=5), W / 2, 830, a3)
        blit(f, text_img(CFG["tadika"].upper(), FONT_SANS, 21, 500, SOFT8, track=5), W / 2, 866, a3)

    def _ending(self, f, t):
        D, msgs, seg = self.dur, self.c["teks"], self.c.get("saat_teks", 3.2)
        dy = 400 if self.shots else 0  # ada foto di belakang: teks di bawah muka
        for i, msg in enumerate(msgs):
            t_in = 0.4 + i * seg
            lines = msg.split("|")
            for k, ln in enumerate(lines):
                y = H * 0.47 + dy * 1.1 + (k - (len(lines) - 1) / 2) * 62 - 8 * ease((t - t_in) / 3)
                blit(f, text_img(ln, FONT_ITAL, 54, 500), W / 2, y, fade_win(t, t_in, t_in + seg - 0.6, 1.0, 0.7))
        e, out = 0.4 + len(msgs) * seg + 0.1, D + 5
        if dy:
            dy = 360
            blit(f, text_img(CFG["nama"], FONT_ITAL, 96, 500), W / 2, 600 + dy, fade_win(t, e, out, 1.1))
        else:
            blit(f, logo_img(120), W / 2, 450, fade_win(t, e, out, 1.0))
            blit(f, text_img(CFG["nama"], FONT_ITAL, 96, 500), W / 2, 600, fade_win(t, e + 0.3, out, 1.1))
        blit(f, text_img(CFG["gelaran"].upper(), FONT_SANS, 21, 600, GOLD8, track=6), W / 2, 680 + dy, fade_win(t, e + 0.7, out, 1.0))
        blit(f, text_img(CFG["tadika"], FONT_SANS, 21, 400, SOFT8, track=2), W / 2, 716 + dy, fade_win(t, e + 0.7, out, 1.0))
        blit(f, text_img(CFG["dari"], FONT_ITAL, 36, 500), W / 2, 1060 + (150 if dy else 0), fade_win(t, e + 1.3, out, 1.2))
        fo = ease((t - (D - 1.4)) / 1.4)
        if fo > 0:
            f *= 1 - fo


# ---------------------------------------------------------------- garis masa & audio
def build_timeline():
    scenes = [Scene(c, i) for i, c in enumerate(CFG["babak"])]
    grid = CFG.get("grid")
    t = song = 0.0
    for s in scenes:
        c = s.c
        dur = float(c["durasi"]) if "durasi" in c else (
            sum(sh.avail for sh in s.shots) / FPS if c.get("muzik") == "senyap" and s.shots else c.get("bar", 2) * muzik.BAR)
        if grid and c.get("muzik") != "senyap":
            P, ph = grid["tempoh"], grid["fasa"]
            end = ph + round((song + dur - ph) / P) * P
            dur = max(end - song, P)
            song = end
        s.t0, s.dur = t, dur
        s.song0 = song - dur if (grid and c.get("muzik") != "senyap") else None
        t += dur
    # lompat ke pengakhiran lagu supaya video tamat bersama nota terakhir
    jump = next((k for k, s in enumerate(scenes) if s.c.get("lagu_lompat")), None)
    if grid and jump is not None and CFG.get("lagu_tamat"):
        P, ph = grid["tempoh"], grid["fasa"]
        rem = sum(s.dur for s in scenes[jump:] if s.c.get("muzik") != "senyap")
        clock = ph + round((float(CFG["lagu_tamat"]) - rem - ph) / P) * P
        for s in scenes[jump:]:
            if s.c.get("muzik") != "senyap":
                s.song0 = clock
                clock += s.dur
    return scenes, t


def read_audio(path, start, dur):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(start, 0):.3f}", "-t", f"{dur:.3f}", "-i", str(path),
                        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def build_audio(scenes, total, path):
    n = int(total * SR)
    mus = np.zeros((n, 2))
    if CFG.get("lagu"):
        song = read_audio(BASE / CFG["lagu"], float(CFG.get("lagu_mula", 0)), 900)
        clock, prev_end, X = 0.0, None, int(1.5 * SR)
        for s in scenes:
            if s.c.get("muzik") == "senyap":
                continue
            s0 = s.song0 if s.song0 is not None else clock
            i0, k, j0 = int(s.t0 * SR), int(s.dur * SR), int(s0 * SR)
            seg = song[j0:j0 + k]
            mus[i0:i0 + len(seg)] = seg
            if prev_end is not None and abs(s0 - prev_end) > 0.05:  # lompatan: lintas-pudar kuasa-sama
                pe, h = int(prev_end * SR), X // 2
                out_t, in_t = song[pe - h:pe + h], song[j0 - h:j0 + h]
                L = min(len(out_t), len(in_t), 2 * h)
                th = np.linspace(0, np.pi / 2, L)[:, None]
                mus[i0 - h:i0 - h + L] = out_t[:L] * np.cos(th) + in_t[:L] * np.sin(th)
            prev_end = s0 + s.dur
            clock = prev_end
        # pudar di sekitar babak senyap (lagu dijeda, kemudian bersambung)
        gate = np.ones(n)
        for s in scenes:
            if s.c.get("muzik") == "senyap":
                gate[int(s.t0 * SR):int((s.t0 + s.dur) * SR)] = 0
        k = int(1.0 * SR)
        gate = np.convolve(gate, np.ones(k) / k, mode="same")
        mus *= gate[:, None]
    else:
        m = muzik.build(muzik.sections_from_project(CFG))
        mus[:min(n, len(m))] = m[:n]
    fade = int(2.5 * SR)
    mus[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
    duck = np.ones(n)
    voice = np.zeros((n, 2))
    for s in scenes:
        for t, p, skip, d in s.timeline_audio:
            a = read_audio(p, skip, d)
            i0 = int(max(t, 0) * SR)
            a = a[: n - i0]
            if not len(a):
                continue
            a = a * min(0.12 / (np.sqrt(np.mean(a ** 2)) + 1e-9), 4.0)
            r = min(int(0.25 * SR), len(a) // 2)
            env = np.ones(len(a))
            env[:r], env[-r:] = np.linspace(0, 1, r), np.linspace(1, 0, r)
            voice[i0:i0 + len(a)] += a * env[:, None]
            duck[i0:i0 + len(a)] = 0.2
    k = int(0.4 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    mix = mus * duck[:, None] * 0.9 + voice
    peak = np.max(np.abs(mix))
    if peak > 0.98:
        mix *= 0.98 / peak
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    fast = "--cepat" in sys.argv
    scenes, total = build_timeline()
    total_f = int(round(total * FPS))
    for k, s in enumerate(scenes):
        a, b = int(round(s.t0 * FPS)), int(round((s.t0 + s.dur) * FPS))
        h_in = s.tr_half if k > 0 else 0
        h_out = scenes[k + 1].tr_half if k + 1 < len(scenes) else 0
        s.fa, s.fb = max(0, a - h_in), min(total_f, b + h_out)
        s.plan(s.fb - s.fa, a - s.fa)
        got = f"{len(s.shots)} media" if s.shots else "papan cerita"
        print(f"  {s.c['id']:<22} {s.t0:6.2f}s  {s.dur:5.2f}s  {s.tr_kind:<7} {got}")
    print(f"  jumlah: {total:.1f}s")

    outdir = BASE / "keluaran"
    outdir.mkdir(exist_ok=True)
    wav = outdir / "_audio.wav"
    build_audio(scenes, total, wav)
    mp4 = outdir / OUT["fail"]
    enc = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "veryfast" if fast else "slow", "-crf", "21",
           "-maxrate", "7M", "-bufsize", "14M",
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-colorspace", "bt709", "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", "-shortest", str(mp4)]
    p = subprocess.Popen(enc, stdin=subprocess.PIPE)
    gens = {}
    for fi in range(total_f):
        active = [s for s in scenes if s.fa <= fi < s.fb]
        frames = []
        for s in active:
            if s.i not in gens:
                gens[s.i] = s.frames()
            frames.append((s, next(gens[s.i])))
        if len(frames) == 1:
            f = frames[0][1]
        else:
            (s1, f1), (s2, f2) = frames[:2]
            u = (fi - s2.fa + 0.5) / max(s1.fb - s2.fa, 1)
            f = transition(f1, f2, u, s2.tr_kind, s2.i * 7 + 1)
        for s in scenes:
            if s.i in gens and fi >= s.fb - 1:
                gens.pop(s.i).close()
        p.stdin.write(finish(f, fi).tobytes())
        if fi % (FPS * 10) == 0:
            print(f"  render {fi / FPS:5.1f}s / {total:.1f}s", flush=True)
    p.stdin.close()
    p.wait()
    wav.unlink(missing_ok=True)
    print(f"Siap: {mp4}")


if __name__ == "__main__":
    main()
