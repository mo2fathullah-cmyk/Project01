# Two-track music bed: the documentary track plays throughout; the energy track crossfades in during "peak / happy"
# windows (SPEC.energy in spec.js, exported by the page as window.MUSIC_ENERGY in voiced seconds).
#   python3 music_dual.py <documentary.mp3> <energy.mp3> <duration> <energy.json> <out.wav>
# Both tracks are extended to the episode length with extend_music.py (bar-aligned loops). The documentary track
# is trimmed so its natural ending lands on the last frame; the energy track is level-matched (it is ~3 LU louder).
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
doc, eng, dur, win_p, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); SR = 48000
FADE = float(os.environ.get('XFADE', '1.2')); EGAIN = float(os.environ.get('ENERGY_GAIN', '0.62')); DOC_UNDER = float(os.environ.get('DOC_UNDER', '0.15'))

def extended(src, name, skip=None):
    o = os.path.join(tmp, name + '.wav')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'extend_music.py'), src, o, str(dur + 6)] + ([str(skip)] if skip is not None else []),
                       capture_output=True, text=True, check=True)
    tend = float([l for l in r.stdout.splitlines() if l.startswith('TEND')][0].split()[1])
    x, sr = sf.read(o, always_2d=True); assert sr == SR
    return x, tend

d, dend = extended(doc, 'doc')
d = d[int(max(0, dend - dur) * SR):][:int(dur * SR)]           # natural ending on the last frame
e, _ = extended(eng, 'eng', 5.0)                                # skip the soft intro: start on the full groove
e = e[:int(dur * SR)]
n = int(dur * SR); d = np.pad(d, ((0, max(0, n - len(d))), (0, 0)))[:n]; e = np.pad(e, ((0, max(0, n - len(e))), (0, 0)))[:n]
t = np.arange(n) / SR; env = np.zeros(n)
for a, b in json.load(open(win_p)):
    up = np.clip((t - a) / FADE, 0, 1); down = np.clip((b - t) / FADE, 0, 1)
    env = np.maximum(env, np.minimum(up, down) if b < dur - .01 else up)
env = 0.5 - 0.5 * np.cos(np.pi * env)                           # equal-ish power S-curve
mix = d * (1 - (1 - DOC_UNDER) * env)[:, None] + EGAIN * e * env[:, None]
mix /= max(1.0, np.abs(mix).max() / .95)
sf.write(out, mix.astype(np.float32), SR)
print(f'music: documentary bed {dur:.1f}s, energy windows', json.load(open(win_p)))
