"""Muzik latar asli (piano + strings) untuk video Tasnim.

Digubah dan disintesis terus dengan numpy, jadi tiada isu hak cipta.
75 bpm, 4/4 (1 bar = 3.2 saat). Muzik dibina ikut babak dalam projek.json:
setiap babak memilih satu "suasana" (lihat SUASANA) dan bilangan bar.
Suasana "senyap" = tiada muzik langsung (contoh: semasa bacaan Al-Quran).

Guna:  python3 muzik.py keluar.wav     # bina ikut projek.json
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 75
BEAT = 60.0 / BPM
BAR = BEAT * 4

CHORDS = {
    "C": (36, [60, 64, 67]), "G/B": (35, [59, 62, 67]), "Am": (33, [57, 60, 64]),
    "F": (29, [57, 60, 65]), "G": (31, [59, 62, 67]), "Em": (28, [59, 64, 67]),
    "C/E": (28, [60, 64, 67]), "Dm": (26, [57, 62, 65]), "F/C": (36, [57, 60, 65]),
}

# Frasa melodi 4 bar: senarai bar -> [(rentak, midi, tempoh rentak, velositi)]
PHRASES = {
    "intro": [[(0, 76, 2, .55), (2, 79, 2, .5)], [(0, 74, 2.5, .5), (2.5, 72, 1.5, .38)],
              [(0, 72, 4, .45)], [(0, 69, 2, .42), (2, 72, 2, .4)]],
    "A": [[(0, 69, 1.5, .6), (1.5, 72, .5, .5), (2, 77, 1.5, .65), (3.5, 76, .5, .5)],
          [(0, 74, 2, .6), (2, 71, 1, .5), (3, 74, 1, .55)],
          [(0, 76, 1.5, .62), (1.5, 79, .5, .55), (2, 76, 1, .55), (3, 74, 1, .5)],
          [(0, 72, 3, .58), (3, 71, 1, .45)]],
    "B": [[(0, 79, 1.5, .72), (1.5, 76, .5, .6), (2, 79, 1, .68), (3, 84, 1, .75)],
          [(0, 83, 2, .72), (2, 79, 1, .6), (3, 74, 1, .58)],
          [(0, 76, 1.5, .66), (1.5, 81, .5, .62), (2, 79, 1, .6), (3, 76, 1, .55)],
          [(0, 77, 2, .62), (2, 76, 1, .5), (3, 74, 1, .5)]],
    "ceria": [[(0, 72, .5, .55), (.5, 76, .5, .55), (1, 79, 1, .62), (2, 76, 1, .55), (3, 79, 1, .6)],
              [(0, 83, 1.5, .65), (1.5, 81, .5, .55), (2, 79, 2, .6)],
              [(0, 81, .5, .6), (.5, 79, .5, .55), (1, 76, 1, .58), (2, 72, 1, .5), (3, 76, 1, .55)],
              [(0, 77, 2, .6), (2, 76, 1, .52), (3, 74, 1, .5)]],
    "jarang": [[(0, 81, 4, .33)], [], [(0, 77, 4, .3)], [(2, 79, 2, .33)]],
    "C": [[(0, 77, 2, .55), (2, 72, 1, .45), (3, 74, 1, .45)], [(0, 74, 2, .5), (2, 71, 2, .45)],
          [(0, 72, 3, .5), (3, 76, 1, .42)], [(0, 76, 2, .45), (2, 72, 2, .4)]],
}

# arp = kekuatan iringan arpeggio, pad = strings, mel = frasa melodi
SUASANA = {
    "intro":  dict(prog=["C", "G/B", "Am", "F"], arp=0, pad=0, mel="intro"),
    "tenang": dict(prog=["C", "G/B", "Am", "F"], arp=.34, pad=0, mel=None),
    "judul":  dict(prog=["Am", "F", "C", "G"], arp=.4, pad=.2, mel=None),
    "ceria":  dict(prog=["C", "G/B", "Am", "F"], arp=.44, pad=.18, mel="ceria", kilau=True),
    "bina":   dict(prog=["F", "G", "Em", "Am"], arp=.42, pad=.26, mel="A"),
    "pad":    dict(prog=["F", "C/E", "Dm", "G"], arp=.15, pad=.3, mel="jarang"),
    "penuh":  dict(prog=["C", "G/B", "Am", "F"], arp=.5, pad=.4, mel="B"),
    "reda":   dict(prog=["F", "G", "C", "Am"], arp=.3, pad=.24, mel="C"),
    "senyap": dict(prog=["C"], arp=0, pad=0, mel=None),
    "outro":  None,
}


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


rng = np.random.default_rng(7)


def piano(m, dur, vel):
    """Satu not piano: harmonik bertingkat dengan reput eksponen."""
    f0 = hz(m)
    ring = min(dur + 1.6, 6.0)
    t = np.arange(int(ring * SR)) / SR
    out = np.zeros_like(t)
    B = 0.00012
    for k in range(1, 10):
        fk = f0 * k * np.sqrt(1 + B * k * k)
        if fk > SR / 2.2:
            break
        amp = (1.0 / k ** 1.6) * (0.6 + 0.4 * vel)
        decay = 0.9 + 0.55 * k + f0 / 900
        out += amp * np.exp(-t * decay) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28))
    rel = np.where(t > dur, np.exp(-(t - dur) * 3.2), 1.0)
    att = np.clip(t / 0.004, 0, 1)
    hammer = rng.normal(0, 1, len(t)) * np.exp(-t * 120) * 0.04
    return (out * rel * att + hammer) * vel


def pad_note(m, start, dur, amp, buf):
    f0 = hz(m)
    n = int((dur + 1.8) * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for det in (-0.07, 0.0, 0.06):
        vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f0 * (1 + det / 12) * vib) / SR
        for k in range(1, 7):
            sig += (1 / k) * np.sin(k * ph) * (0.8 if k % 2 else 0.5)
    env = np.clip(t / 1.2, 0, 1) * np.where(t > dur, np.exp(-(t - dur) * 2.2), 1.0)
    i0 = int(start * SR)
    seg = sig * env * amp / 6
    end = min(len(buf), i0 + n)
    buf[i0:end] += seg[: end - i0]


def lowpass_fft(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def reverb(x, secs=2.6, wet=0.32, seed=1):
    r = np.random.default_rng(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    ir = r.normal(0, 1, n) * np.exp(-t * 3.0 / secs * 2.3)
    ir[: int(0.012 * SR)] = 0
    ir = lowpass_fft(ir, 5200)
    ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return x * (1 - wet) + y * wet * 2.2


def add(buf, sig, start):
    i0 = int(start * SR)
    end = min(len(buf), i0 + len(sig))
    if end > i0:
        buf[i0:end] += sig[: end - i0]


def bar_plan(sections):
    """Tukar [(bar, suasana)] kepada senarai spesifikasi per bar."""
    bars = []
    for n, kind in sections:
        if kind == "outro":
            prog = (["Am", "F", "G", "C", "F/C", "C"])[-n:] if n <= 6 else ["Am"] * (n - 6) + ["Am", "F", "G", "C", "F/C", "C"]
            for j, ch in enumerate(prog):
                left = n - j
                mel = {3: [(0, 72, 4, .5)], 2: [(2, 84, 2, .32)], 1: [(0, 79, 1, .3), (1, 84, 3, .3)]}.get(left, [])
                if left == n and n >= 4:
                    mel = PHRASES["C"][0]
                bars.append(dict(ch=ch, arp=max(0, .3 - .1 * (n - left)) if left > 2 else 0,
                                 pad=.2 if left > 1 else .14, mel=mel, last=left == 1))
            continue
        s = SUASANA[kind]
        for j in range(n):
            mel = PHRASES[s["mel"]][j % 4] if s["mel"] else []
            if kind == "intro" and j >= 2 and n > 2:
                mel = PHRASES["intro"][j % 4]
            bars.append(dict(ch=s["prog"][j % len(s["prog"])], arp=s["arp"], pad=s["pad"], mel=mel,
                             kilau=s.get("kilau", False), intro=kind == "intro", senyap=kind == "senyap"))
    return bars


def build(sections):
    bars = bar_plan(sections)
    total = BAR * len(bars) + 4.0
    n = int(total * SR)
    pno = np.zeros(n)
    pad = np.zeros(n)
    pattern = [0, 1, 2, 3, 2, 1, 2, 3]
    for b, spec in enumerate(bars):
        t0 = b * BAR
        bass, tones = CHORDS[spec["ch"]]
        a = spec["arp"]
        if a:
            add(pno, piano(bass, BAR * 0.95, a * 0.9), t0)
            add(pno, piano(bass + 12, BAR * 0.9, a * 0.5), t0 + BEAT * 2)
            arp = [tones[0], tones[1], tones[2], tones[0] + 12]
            for i, idx in enumerate(pattern):
                v = a * (0.55 + 0.12 * (i % 2 == 0)) * rng.uniform(0.9, 1.08)
                tt = t0 + i * BEAT / 2 + rng.normal(0, 0.006)
                add(pno, piano(arp[idx], BEAT * 0.9, v), max(tt, 0))
            if spec.get("kilau"):  # loceng kecil oktaf tinggi: rasa ceria
                for i in (1, 3, 5, 7):
                    add(pno, piano(tones[(i // 2) % 3] + 24, BEAT * 0.4, a * 0.22), t0 + i * BEAT / 2)
        elif spec.get("intro"):
            add(pno, piano(bass + 12, BAR, 0.22), t0)
        if spec.get("last"):
            for m in [bass, bass + 12] + tones:
                add(pno, piano(m, BAR * 1.5, 0.3), t0)
        for beat, m, d, v in spec["mel"]:
            add(pno, piano(m, d * BEAT, v), t0 + beat * BEAT + rng.normal(0, 0.004))
        if spec["pad"]:
            for m in [bass + 12] + [x - 12 for x in tones] + [tones[2]]:
                pad_note(m, t0, BAR, spec["pad"], pad)
    pad = lowpass_fft(pad, 2400)
    mixL = reverb(pno, seed=1) + reverb(pad, 3.2, 0.45, seed=3) * 0.9
    mixR = reverb(pno, seed=2) + reverb(pad, 3.2, 0.45, seed=4) * 0.9
    st = np.stack([mixL, mixR], 1)
    st /= np.max(np.abs(st)) / 0.89
    # pastikan babak senyap benar-benar senyap (ekor reverb dipudarkan)
    gate = np.ones(n)
    for b, spec in enumerate(bars):
        if spec.get("senyap"):
            i0, i1 = int(b * BAR * SR), int((b + 1) * BAR * SR)
            gate[i0:i1] = 0
    k = int(0.9 * SR)
    gate = np.convolve(gate, np.ones(k) / k, mode="same")
    st *= gate[:, None]
    fade = int(3.0 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    return st


def sections_from_project(cfg):
    return [(b["bar"], b.get("muzik", "tenang")) for b in cfg["babak"]]


def save(path, st):
    data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    cfg = json.loads((Path(__file__).parent / "projek.json").read_text(encoding="utf-8"))
    save(sys.argv[1] if len(sys.argv) > 1 else "muzik.wav", build(sections_from_project(cfg)))
