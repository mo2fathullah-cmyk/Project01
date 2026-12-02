# Original bass sound effects synced to on-screen movement (no samples, no copyright issues).
#   python3 sfx.py <timing.js> <sfx_cues.json> <out.wav>
# sfx_cues.json: {"boom": [base times], "whoosh": [...], "thump": [...], "tick": [...], "gain": {"boom": 1.0, ...}}
# Times are on the page's BASE timeline; WARP from timing.js maps them to the voiced (final) timeline.
#   boom   = sub-bass hit (70->32 Hz drop + click): impacts, stamps, big reveals
#   whoosh = band-swept air + low swell, peaks at the cue: scene/subtopic transitions
#   thump  = short soft bass blip: cards, circles, labels popping in
#   tick   = low woody tick: countdown seconds
import json, re, sys
import numpy as np, soundfile as sf
SR = 48000
tjs, cues_p, out = sys.argv[1:4]
s = open(tjs).read()
W = json.loads(re.search(r'WARP=(\[.*?\]);', s).group(1)); DUR = float(re.search(r'NEW_DUR=([\d.]+)', s).group(1))
def warp(o):
    for (o0, n0), (o1, n1) in zip(W, W[1:]):
        if o <= o1: return n0 if o1 == o0 else n0 + (o - o0) * (n1 - n0) / (o1 - o0)
    return W[-1][1]
rng = np.random.default_rng(7)
def env(n, a, tau): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / tau)
def sweep(f0, f1, d, k=6):
    t = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-k * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc = (1 - a) * v + a * acc; y[i] = acc
    return y
def boom():
    d = 1.1; b = sweep(72, 32, d) * env(int(d * SR), .012, .38)
    n = int(.03 * SR); c = lowpass(lowpass(rng.standard_normal(n), 1200), 1200) * np.sin(np.pi * np.arange(n) / n) * 1.5
    b[:len(c)] += c; return np.tanh(1.2 * b) * .9
def whoosh():
    d = .9; n = int(d * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); bright = lowpass(nz, 3000) - lowpass(nz, 400)
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    low = sweep(58, 40, d, 3) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return (bright * shape * .35 + low * .75) * .8
def thump():
    d = .25; return np.tanh(1.3 * sweep(95, 48, d, 5) * env(int(d * SR), .008, .07)) * .6
def tick():
    d = .09; return sweep(210, 150, d, 4) * env(int(d * SR), .004, .025) * .45
GEN = {'boom': boom, 'whoosh': whoosh, 'thump': thump, 'tick': tick}
LEAD = {'whoosh': .45}   # whoosh peaks ON the cue, so it starts earlier
cues = json.load(open(cues_p)); gain = cues.get('gain', {})
bus = np.zeros(int((DUR + 2) * SR))
for kind, ts in cues.items():
    if kind == 'gain': continue
    for tb in ts:
        x = GEN[kind]() * gain.get(kind, 1.0)
        st = int(max(0, warp(tb) - LEAD.get(kind, 0)) * SR); bus[st:st + len(x)] += x[:len(bus) - st]
bus = bus[:int(DUR * SR)]; bus *= .9 / max(1e-9, np.abs(bus).max())
sf.write(out, np.stack([bus, bus], 1).astype('float32'), SR)
print('sfx', {k: len(v) for k, v in cues.items() if k != 'gain'}, f'{DUR:.1f}s')
