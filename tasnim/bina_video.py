"""Enjin render video sinematik Tasnim (720x1280, 30fps, sesuai Instagram Reels).

Cara guna:
    python3 bina_video.py              # render penuh -> keluaran/<fail>.mp4
    python3 bina_video.py --cepat      # render pantas untuk semakan

Letak rakaman dalam rakaman/<id_babak>/ (lihat projek.json). Babak tanpa
rakaman akan dipaparkan sebagai papan cerita (animatik) supaya struktur
video tetap boleh dilihat.

Konvensyen nama fail (pilihan):
    *_asal*   main kelajuan biasa + kekalkan bunyi asal
    *_slow*   paksa slow-mo (jika rakaman 50/60/120fps)
"""
import json
import os
import subprocess
import sys
import textwrap
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import muzik

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "projek.json").read_text(encoding="utf-8"))
OUT = CFG["keluaran"]
W, H, FPS = OUT["lebar"], OUT["tinggi"], OUT["fps"]
SR = muzik.SR
XF = 18  # bingkai lintas-pudar antara babak (0.6 s)
VID_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".3gp", ".webm"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".heic", ".webp"}

GOLD = np.array([0.93, 0.76, 0.45], np.float32)
CREAM = (246, 238, 226)
GOLD8 = (236, 194, 116)

FONT_SERIF = ROOT / "fon" / "CormorantGaramond[wght].ttf"
FONT_ITAL = ROOT / "fon" / "CormorantGaramond-Italic[wght].ttf"
FONT_SANS = ROOT / "fon" / "Montserrat[wght].ttf"
FONT_ARAB = ROOT / "fon" / "Amiri-Bold.ttf"


# ---------------------------------------------------------------- teks
_fcache = {}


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


_tcache = {}


def text_img(text, path, size, wght=500, fill=CREAM, track=0, shadow=True):
    """Pulangkan RGBA float32 (h, w, 4) berpremultiply untuk satu baris teks."""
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
    arr = np.asarray(img).astype(np.float32) / 255
    if shadow:
        a = img.split()[3].filter(ImageFilter.GaussianBlur(9))
        sh = np.asarray(a).astype(np.float32)[..., None] / 255 * 0.55
        rgb = arr[..., :3] * arr[..., 3:]
        alpha = arr[..., 3:] + sh * (1 - arr[..., 3:])
        out = np.concatenate([rgb, alpha], 2)
    else:
        out = np.concatenate([arr[..., :3] * arr[..., 3:], arr[..., 3:]], 2)
    _tcache[key] = out
    return out


def arab_img(text, size, fill=CREAM):
    """Teks Arab (dibentuk dengan libraqm, kanan-ke-kiri) dengan bayang lembut."""
    key = ("ar", text, size, fill)
    if key in _tcache:
        return _tcache[key]
    f = ImageFont.truetype(str(FONT_ARAB), size)
    l, t, r, b = f.getbbox(text, direction="rtl")
    pad = 40
    img = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t), text, font=f, fill=fill + (255,), direction="rtl")
    arr = np.asarray(img).astype(np.float32) / 255
    sh = np.asarray(img.split()[3].filter(ImageFilter.GaussianBlur(10))).astype(np.float32)[..., None] / 255 * 0.6
    a = arr[..., 3:]
    out = np.concatenate([arr[..., :3] * a, a + sh * (1 - a)], 2)
    _tcache[key] = out
    return out


def blit(frame, rgba, cx, cy, alpha, anchor="c"):
    """Tampal imej RGBA berpremultiply pada frame (float32) di tengah (cx, cy)."""
    if alpha <= 0.001:
        return
    h, w = rgba.shape[:2]
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2)
    fx0, fy0 = max(x0, 0), max(y0, 0)
    fx1, fy1 = min(x0 + w, W), min(y0 + h, H)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    src = rgba[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    reg = frame[fy0:fy1, fx0:fx1]
    a = src[..., 3:] * alpha
    reg *= 1 - a
    reg += src[..., :3] * alpha


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade_win(t, t_in, t_out, dur_in=0.8, dur_out=0.6):
    """Nilai alfa 0..1 untuk teks yang masuk pada t_in dan keluar pada t_out."""
    return ease((t - t_in) / dur_in) * (1 - ease((t - t_out) / dur_out))


def wrap_lines(text, width):
    return textwrap.wrap(text, width) or [""]


# ---------------------------------------------------------------- rupa
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
VIGNETTE = (1 - 0.42 * np.clip(_r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
_g = np.random.default_rng(3)
GRAIN = [(_g.normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for _ in range(6)]
_sy = np.linspace(0, 1, H, dtype=np.float32)
SCRIM = (1 - 0.5 * np.clip((_sy - 0.62) / 0.38, 0, 1) ** 1.3
         - 0.25 * np.clip((0.16 - _sy) / 0.16, 0, 1))[:, None, None]  # gelap bawah/atas untuk teks
GRAIN = [np.kron(g, np.ones((2, 2), np.float32))[..., None] for g in GRAIN]


def grade(f):
    """Gred sinematik: hitam diangkat, lengkung-S lembut, bayang teal, sorotan hangat."""
    f = f * 0.93 + 0.035
    s = f * f * (3 - 2 * f)
    f = f * 0.62 + s * 0.38
    lum = (f[..., 0:1] * 0.3 + f[..., 1:2] * 0.59 + f[..., 2:3] * 0.11)
    f = lum + (f - lum) * 0.86
    f = f + (1 - lum) * np.array([-0.012, 0.006, 0.022], np.float32) \
          + lum * np.array([0.03, 0.012, -0.022], np.float32)
    return np.clip(f, 0, 1)


def finish(f, i):
    f = f * VIGNETTE
    lum = f.mean(2, keepdims=True)
    f = f + GRAIN[i % len(GRAIN)] * (0.018 + 0.02 * (1 - lum))
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


class Bokeh:
    """Zarah cahaya kabur yang terapung perlahan (latar kad)."""

    def __init__(self, seed, n=26, color=GOLD, strength=0.5):
        r = np.random.default_rng(seed)
        self.p = [dict(x=r.uniform(0, W), y=r.uniform(0, H), rad=r.uniform(8, 46),
                       vy=r.uniform(-14, -4), vx=r.uniform(-4, 4), ph=r.uniform(0, 6),
                       a=r.uniform(0.15, 0.6)) for _ in range(n)]
        self.color = color
        self.strength = strength
        self.spr = {}

    def sprite(self, rad):
        k = int(rad)
        if k not in self.spr:
            s = np.arange(-2 * k, 2 * k + 1, dtype=np.float32)
            d = np.sqrt(s[None] ** 2 + s[:, None] ** 2) / k
            disc = np.clip(1.15 - d, 0, 1) ** 0.6 * np.exp(-d * d * 0.6)
            self.spr[k] = disc[..., None]
        return self.spr[k]

    def draw(self, f, t):
        for q in self.p:
            x = (q["x"] + q["vx"] * t) % W
            y = (q["y"] + q["vy"] * t) % H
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


LOGO = None


def logo_img(size):
    global LOGO
    key = ("logo", size)
    if key in _tcache:
        return _tcache[key]
    im = Image.open(ROOT / "logo.png").convert("RGBA")
    im = im.resize((size - 16, size - 16), Image.LANCZOS)
    disc = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    d.ellipse((20, 20, 20 + size, 20 + size), fill=(255, 255, 255, 255))
    glow = disc.split()[3].filter(ImageFilter.GaussianBlur(14))
    disc.alpha_composite(im, (28, 28))
    arr = np.asarray(disc).astype(np.float32) / 255
    g = np.asarray(glow).astype(np.float32)[..., None] / 255 * 0.35
    rgb = arr[..., :3] * arr[..., 3:] + GOLD * g * (1 - arr[..., 3:])
    a = arr[..., 3:] + g * (1 - arr[..., 3:])
    _tcache[key] = np.concatenate([rgb, a], 2)
    return _tcache[key]


# ---------------------------------------------------------------- media
def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                        "-show_format", str(path)], capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))
    w, h = vs.get("width", W), vs.get("height", H)
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    rot = int(vs.get("tags", {}).get("rotate", rot))
    if abs(rot) % 180 == 90:
        w, h = h, w
    num, den = (vs.get("avg_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    dur = float(info.get("format", {}).get("duration") or vs.get("duration") or 0)
    hdr = vs.get("color_transfer") in ("arib-std-b67", "smpte2084")
    return dict(w=w, h=h, fps=fps, dur=dur, audio=has_audio, hdr=hdr)


def layout_filter(info, penuh=False):
    """Rangka penapis ffmpeg: isi penuh untuk menegak, latar kabur untuk melintang."""
    pre = ""
    if info["hdr"]:
        pre = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
               "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
    if info["w"] / max(info["h"], 1) > 0.8 and not penuh:  # melintang / segi empat
        return (f"[0:v]{pre}{{speed}}split[a][b];"
                f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"boxblur=24:2,eq=brightness=-0.12:saturation=0.8[bg];"
                f"[b]scale={W}:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,format=rgb24")
    return (f"[0:v]{pre}{{speed}}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={W}:{H},format=rgb24")


class Shot:
    def __init__(self, path, scene):
        self.path = path
        self.scene = scene
        self.is_img = path.suffix.lower() in IMG_EXT
        name = path.stem.lower()
        if self.is_img:
            self.info, self.speed = None, 1.0
            self.avail = 10 ** 6
            self.keep_audio = False
            return
        self.info = probe(path)
        forced_slow = "_slow" in name
        forced_real = "_asal" in name
        slow_ok = self.info["fps"] >= 47
        if forced_real or (scene.get("audio_asal") and not forced_slow):
            self.speed = 1.0
        else:
            self.speed = min(self.info["fps"] / FPS, 4.0) if slow_ok else 1.0
        self.skip = min(0.4, self.info["dur"] * 0.1)  # elak goncang awal rakaman
        self.avail = int((self.info["dur"] - self.skip) * self.speed * FPS)
        self.keep_audio = self.speed == 1.0 and self.info["audio"] and (bool(scene.get("audio_asal")) or forced_real)

    def frames(self, n, idx):
        if self.is_img:
            yield from kenburns(self.path, n, idx)
            return
        vf = layout_filter(self.info, "_penuh" in self.path.stem.lower()).replace(
            "{speed}", f"setpts={self.speed:.4f}*PTS,fps={FPS}," if self.speed != 1 else f"fps={FPS},")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.skip:.3f}", "-i", str(self.path), "-an",
               "-filter_complex", vf, "-frames:v", str(n), "-f", "rawvideo", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        size = W * H * 3
        last = None
        got = 0
        while got < n:
            buf = p.stdout.read(size)
            if len(buf) < size:
                break
            last = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            got += 1
            yield last
        p.stdout.close()
        p.wait()
        while got < n:
            got += 1
            yield last if last is not None else np.zeros((H, W, 3), np.float32)


def load_image(path):
    try:
        im = Image.open(path)
    except Exception:
        # HEIC dan format lain: tukar melalui ffmpeg
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        from io import BytesIO
        im = Image.open(BytesIO(r.stdout))
    from PIL import ImageOps
    return ImageOps.exif_transpose(im).convert("RGB")


def kenburns(path, n, idx, zoom=(1.0, 1.09)):
    im = load_image(path)
    iw, ih = im.size
    if iw / ih > 0.8:  # foto melintang: latar kabur + foto penuh lebar
        bg = im.resize((int(iw * H / ih), H), Image.LANCZOS)
        bx = (bg.width - W) // 2
        bg = bg.crop((bx, 0, bx + W, H)).filter(ImageFilter.GaussianBlur(28))
        bg = Image.eval(bg, lambda v: int(v * 0.72))
        fg = im.resize((W, int(ih * W / iw)), Image.LANCZOS)
        bg.paste(fg, (0, (H - fg.height) // 2))
        im = bg
        iw, ih = im.size
    s = max(W / iw, H / ih) * 1.12
    base = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    bw, bh = base.size
    d = 1 if idx % 2 == 0 else -1
    for i in range(n):
        u = ease(i / max(n - 1, 1)) * 0.85 + (i / max(n - 1, 1)) * 0.15
        z = zoom[0] + (zoom[1] - zoom[0]) * (u if d > 0 else 1 - u)
        cw, ch = W / z, H / z
        cx = bw / 2 + d * (u - 0.5) * (bw - cw) * 0.35
        cy = bh / 2
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        fr = base.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
        yield np.asarray(fr).astype(np.float32) / 255


def allocate(avail, n):
    """Agih n bingkai kepada syot, menghormati panjang maksimum setiap syot."""
    k = len(avail)
    alloc = [0] * k
    left, open_ = n, list(range(k))
    while left > 0 and open_:
        share = left // len(open_)
        if share == 0:
            alloc[open_[0]] += left
            break
        nxt = []
        for i in open_:
            g = min(share, avail[i] - alloc[i])
            alloc[i] += g
            left -= g
            if alloc[i] < avail[i]:
                nxt.append(i)
        if len(nxt) == len(open_) and left < len(open_):
            for i in nxt[:left]:
                alloc[i] += 1
            left = 0
        open_ = nxt
    if left > 0:
        alloc[-1] += left  # rakaman tak cukup panjang: tahan bingkai terakhir
    return alloc


# ---------------------------------------------------------------- babak
def pretty(sid):
    return sid.split("_", 1)[1].replace("_", " ").upper()


class Scene:
    def __init__(self, cfg, index, t0, dur):
        self.c, self.i, self.t0, self.dur = cfg, index, t0, dur
        self.dir = ROOT / "rakaman" / cfg["id"]
        files = sorted(p for p in self.dir.glob("*") if p.suffix.lower() in VID_EXT | IMG_EXT) \
            if self.dir.exists() else []
        self.shots = [Shot(p, cfg) for p in files]
        self.bokeh = Bokeh(index * 11 + 5)

    # n = jumlah bingkai yang perlu dihasilkan; lead = bingkai sebelum t0
    def plan(self, n, lead):
        self.n, self.lead = n, lead
        self.timeline_audio = []
        if self.c["jenis"] == "rakaman" and self.shots:
            self.alloc = allocate([s.avail for s in self.shots], n)
            t = self.t0 - lead / FPS
            for s, k in zip(self.shots, self.alloc):
                if s.keep_audio and k > 0:
                    self.timeline_audio.append((t, s.path, s.skip, k / FPS))
                t += k / FPS

    def frames(self):
        kind = self.c["jenis"]
        if kind == "rakaman" and self.shots:
            gen = self._footage()
        else:
            gen = self._card()
        for j, f in enumerate(gen):
            lt = (j - self.lead) / FPS  # masa tempatan relatif kepada mula babak
            self.overlay(f, lt)
            yield f

    def _footage(self):
        for idx, (s, k) in enumerate(zip(self.shots, self.alloc)):
            if k <= 0:
                continue
            for f in s.frames(k, idx):
                yield grade(f) * SCRIM

    def _card(self):
        kind = self.c["jenis"]
        bg_photo = None
        if kind == "kad_penutup" and self.shots:
            bg_photo = self.shots[0]
        if bg_photo is not None:
            src = bg_photo.frames(self.n, 0)
        for j in range(self.n):
            lt = (j - self.lead) / FPS
            if kind == "kad_pembukaan":
                f = np.zeros((H, W, 3), np.float32)
                self.bokeh.strength = 0.18 * ease(lt / 3)
                self.bokeh.draw(f, lt)
            elif bg_photo is not None:
                f = grade(next(src)) * 0.45
            elif kind == "rakaman":
                f = gradient(*PH_COLORS[self.i % len(PH_COLORS)])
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
            a1 = fade_win(t, 0.5, 2.9, 1.1, 0.7)
            a2 = fade_win(t, 3.3, D + 5, 1.2)
            blit(f, text_img(l1, FONT_ITAL, 50, 450), W / 2, H * 0.46 - 6 * ease(t / 3), a1)
            blit(f, text_img(l2, FONT_ITAL, 50, 450), W / 2, H * 0.5 - 6 * ease((t - 3.3) / 3), a2)
            return
        if kind == "kad_judul":
            self._title(f, t)
            return
        if kind == "kad_penutup":
            self._ending(f, t)
            return
        # babak rakaman
        if not self.shots:
            self._placeholder(f, t)
        if c.get("label"):
            a = fade_win(t, 0.3, 2.8, 0.7, 0.6)
            blit(f, text_img(c["label"].upper(), FONT_SANS, 19, 600, GOLD8, track=6), W / 2, 150, a)
        if c.get("kapsyen"):
            caps = c["kapsyen"] if isinstance(c["kapsyen"], list) else [c["kapsyen"]]
            seg = (D - 0.6) / len(caps)
            for ci, cap in enumerate(caps):
                t_in = 0.9 if ci == 0 else 0.3 + ci * seg
                t_out = D - 0.7 if ci == len(caps) - 1 else 0.2 + (ci + 1) * seg
                a = fade_win(t, t_in, t_out, 1.0, 0.6)
                lines = wrap_lines(cap, 30)
                for k, ln in enumerate(lines):
                    y = 1035 + k * 58 - len(lines) * 29 - 8 * ease((t - t_in) / 1.6)
                    blit(f, text_img(ln, FONT_ITAL, 54, 500), W / 2, y, a)
        if c.get("tilawah"):
            self._tilawah(f, t)
        if c.get("lower_third"):
            self._lower_third(f, t)
        if c.get("sarikata"):
            a = fade_win(t, 0.6, D - 0.4, 0.4, 0.3)
            for k, ln in enumerate(wrap_lines(c["sarikata"], 34)):
                blit(f, text_img(ln, FONT_SANS, 28, 500), W / 2, 1140 + k * 38, a)

    def _placeholder(self, f, t):
        c = self.c
        a = fade_win(t, 0.1, self.dur - 0.1, 0.5, 0.4) * 0.92
        blit(f, text_img("RAKAMAN " + c["id"].split("_")[0], FONT_SANS, 17, 600, GOLD8, track=6),
             W / 2, 470, a)
        blit(f, text_img(pretty(c["id"]), FONT_SERIF, 54 if len(c["id"]) > 16 else 64, 600), W / 2, 530, a)
        for k, ln in enumerate(wrap_lines(c.get("cadangan", ""), 34)):
            blit(f, text_img(ln, FONT_SANS, 22, 400, (205, 200, 190), shadow=False), W / 2, 610 + k * 34, a * 0.85)

    def _lower_third(self, f, t):
        a = fade_win(t, 2.2, self.dur - 1.0, 0.9, 0.7)
        if a <= 0:
            return
        x = 64
        grow = ease((t - 2.0) / 1.2)
        y0 = 1000
        f[y0:y0 + 2, x:x + int(260 * grow)] = f[y0:y0 + 2, x:x + int(260 * grow)] * (1 - a) + GOLD * a
        name = text_img(CFG["nama"], FONT_ITAL, 82, 500)
        blit(f, name, x - 30, y0 - 52, a, anchor="l")
        sub = CFG.get("anugerah") or CFG["gelaran"]
        blit(f, text_img(sub.upper(), FONT_SANS, 20, 600, GOLD8, track=4), x - 30, y0 + 36,
             fade_win(t, 2.8, self.dur - 1.0, 0.9, 0.7), anchor="l")

    def _title(self, f, t):
        D = self.dur
        out = D - 0.3
        blit(f, logo_img(150), W / 2, 380 - 10 * ease(t / 1.5), fade_win(t, 0.1, out, 1.0))
        a = fade_win(t, 0.7, out, 1.1)
        name = CFG["nama"].upper()
        blit(f, text_img(name, FONT_SERIF, 112, 600, track=22), W / 2, 590 - 12 * ease((t - 0.7) / 1.8), a)
        lw = int(90 * ease((t - 1.2) / 1.0))
        for sx in (-1, 1):
            x0 = int(W / 2 + sx * 70)
            xa, xb = (x0, x0 + lw) if sx > 0 else (x0 - lw, x0)
            f[676:678, xa:xb] = f[676:678, xa:xb] * (1 - a) + GOLD * a
        blit(f, text_img("•", FONT_SANS, 18, 400, GOLD8, shadow=False), W / 2, 677, a)
        blit(f, text_img(CFG["gelaran"], FONT_ITAL, 50, 500, GOLD8), W / 2, 740, fade_win(t, 1.4, out, 1.0))
        a3 = fade_win(t, 2.1, out, 1.0)
        blit(f, text_img(CFG["majlis"].upper(), FONT_SANS, 21, 600, track=5), W / 2, 830, a3)
        blit(f, text_img(CFG["tadika"].upper(), FONT_SANS, 21, 500, (210, 204, 194), track=5), W / 2, 866, a3)
        if CFG.get("tarikh"):
            blit(f, text_img(CFG["tarikh"], FONT_ITAL, 34, 500, (210, 204, 194)), W / 2, 920,
                 fade_win(t, 2.5, out, 1.0))

    def _tilawah(self, f, t):
        tl = self.c["tilawah"]
        a = fade_win(t, 0.8, 7.0, 1.4, 1.2)
        blit(f, arab_img(tl["arab"], 96), W / 2, 250 - 8 * ease((t - 0.8) / 2), a)
        blit(f, text_img(tl["ayat"].upper(), FONT_SANS, 20, 600, GOLD8, track=6), W / 2, 345, a)
        blit(f, text_img(tl["oleh"], FONT_ITAL, 40, 500), W / 2, 1080, fade_win(t, 1.6, 7.0, 1.2, 1.2))
        # label kecil kekal selepas tajuk hilang
        small = f"SURAH AL-MULK · {tl['ayat'].upper().replace('AYAT ', '')}"
        blit(f, text_img(small, FONT_SANS, 16, 600, GOLD8, track=5), W / 2, 120, fade_win(t, 7.6, self.dur - 0.8, 1.0))

    def _ending(self, f, t):
        D = self.dur
        msgs = self.c["teks"]
        seg = 3.6
        for i, msg in enumerate(msgs):
            t_in = 0.4 + i * seg
            lines = msg.split("|")
            for k, ln in enumerate(lines):
                y = H * 0.47 + (k - (len(lines) - 1) / 2) * 62 - 8 * ease((t - t_in) / 3)
                blit(f, text_img(ln, FONT_ITAL, 54, 500), W / 2, y, fade_win(t, t_in, t_in + seg - 0.6, 1.1, 0.8))
        e = 0.4 + len(msgs) * seg + 0.2
        out = D + 5
        blit(f, logo_img(120), W / 2, 450, fade_win(t, e, out, 1.0))
        blit(f, text_img(CFG["nama"], FONT_ITAL, 96, 500), W / 2, 600, fade_win(t, e + 0.3, out, 1.1))
        blit(f, text_img(CFG["gelaran"].upper(), FONT_SANS, 21, 600, GOLD8, track=6), W / 2, 680, fade_win(t, e + 0.7, out, 1.0))
        blit(f, text_img(CFG["tadika"], FONT_SANS, 21, 400, (210, 204, 194), track=2), W / 2, 716, fade_win(t, e + 0.7, out, 1.0))
        blit(f, text_img(CFG["dari"], FONT_ITAL, 36, 500), W / 2, 1060, fade_win(t, e + 1.3, out, 1.2))
        fo = ease((t - (D - 1.3)) / 1.3)
        if fo > 0:
            f *= 1 - fo


PH_COLORS = [((0.06, 0.07, 0.09), (0.16, 0.14, 0.13)), ((0.05, 0.07, 0.08), (0.12, 0.15, 0.14)),
             ((0.07, 0.06, 0.08), (0.17, 0.12, 0.11)), ((0.05, 0.06, 0.09), (0.11, 0.12, 0.17))]


# ---------------------------------------------------------------- audio
def read_audio(path, start, dur):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(path),
                        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def build_audio(scenes, total, path):
    n = int(total * SR)
    if CFG.get("lagu"):
        print(f"· guna lagu: {CFG['lagu']}", flush=True)
        mus = read_audio(ROOT / CFG["lagu"], float(CFG.get("lagu_mula", 0)), total + 1)
        # senyapkan lagu pada babak "senyap" (contoh: bacaan Al-Quran)
        gate = np.ones(n)
        for s in scenes:
            if s.c.get("muzik") == "senyap":
                gate[int(s.t0 * SR):int((s.t0 + s.dur) * SR)] = 0
        k = int(1.2 * SR)
        gate = np.convolve(gate, np.ones(k) / k, mode="same")
        mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))[:n] * gate[:, None]
    else:
        print("· menggubah muzik…", flush=True)
        mus = muzik.build(muzik.sections_from_project(CFG))
    mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))[:n]
    fade = int(2.2 * SR)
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
            rms = np.sqrt(np.mean(a ** 2)) + 1e-9
            a = a * min(0.1 / rms, 4.0)  # sasaran ~ -20 dBFS, had +12 dB
            r = min(int(0.15 * SR), len(a) // 2)
            env = np.ones(len(a))
            env[:r] = np.linspace(0, 1, r)
            env[-r:] = np.linspace(1, 0, r)
            voice[i0:i0 + len(a)] += a * env[:, None]
            duck[i0:i0 + len(a)] = 0.22
    k = int(0.4 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    mix = mus * duck[:, None] * 0.9 + voice
    peak = np.max(np.abs(mix))
    if peak > 0.98:
        mix *= 0.98 / peak
    data = (mix * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


# ---------------------------------------------------------------- utama
def main():
    fast = "--cepat" in sys.argv
    bar = muzik.BAR
    scenes, t = [], 0.0
    for i, c in enumerate(CFG["babak"]):
        d = c["bar"] * bar
        scenes.append(Scene(c, i, t, d))
        t += d
    total = t
    total_f = int(round(total * FPS))
    half = XF // 2
    for s in scenes:
        a = int(round(s.t0 * FPS))
        b = int(round((s.t0 + s.dur) * FPS))
        ea, eb = max(0, a - half), min(total_f, b + half)
        s.fa, s.fb, s.ca, s.cb = ea, eb, a, b
        s.plan(eb - ea, a - ea)
        got = f"{len(s.shots)} fail" if s.shots else "papan cerita"
        print(f"  {s.c['id']:<20} {s.t0:6.1f}s  {s.dur:4.1f}s  {got}")

    outdir = ROOT / "keluaran"
    outdir.mkdir(exist_ok=True)
    wav = outdir / "_audio.wav"
    build_audio(scenes, total, wav)
    mp4 = outdir / OUT["fail"]
    enc = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav),
           "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "veryfast" if fast else "slow", "-crf", "20" if fast else "17",
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-g", str(FPS * 2),
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(mp4)]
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
            u = ease((fi - s2.fa + 0.5) / (s1.fb - s2.fa))
            f = f1 * (1 - u) + f2 * u
        for s in scenes:
            if s.i in gens and fi >= s.fb - 1:
                gens.pop(s.i).close()
        p.stdin.write(finish(f, fi).tobytes())
        if fi % (FPS * 5) == 0:
            print(f"  render {fi / FPS:5.1f}s / {total:.1f}s", flush=True)
    p.stdin.close()
    p.wait()
    wav.unlink(missing_ok=True)
    print(f"Siap: {mp4}")


if __name__ == "__main__":
    main()
