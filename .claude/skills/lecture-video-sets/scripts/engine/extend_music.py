# Make a user music track long enough for the episode by repeating whole bars from its middle (beat-aligned splice).
#   python3 extend_music.py <music.mp3> <out.wav> <needed_seconds> [start=auto] [natural_end=auto]
# Prints "TEND <t>": pass it to mix_bg.sh so the track's natural ending lands on the last frame.
# start: skip a quiet intro (auto = first time the loudness reaches -20 dB). natural_end: where the track's own
# fade-out reaches -26 dB (auto). Tempo is estimated from the onset autocorrelation (60-180 BPM).
import subprocess, sys, numpy as np
src, out, need = sys.argv[1], sys.argv[2], float(sys.argv[3])
sr = 22050
y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, dtype=np.float32)
dur = len(y) / sr
w = sr // 2; rms = np.array([20 * np.log10(np.sqrt((y[k:k + w] ** 2).mean()) + 1e-9) for k in range(0, len(y) - w, w)])
start = float(sys.argv[4]) if len(sys.argv) > 4 else float(np.argmax(rms > -20) * .5)
loud = np.where(rms > -26)[0]; nat_end = float(sys.argv[5]) if len(sys.argv) > 5 else float(loud[-1] * .5 + .5)
hop, n = 512, 2048
fr = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * np.hanning(n)
S = np.log1p(np.abs(np.fft.rfft(fr, axis=1))); flux = np.maximum(0, np.diff(S, axis=0)).sum(1); flux -= flux.mean()
a0, a1 = int(dur * .3 * sr / hop), int(dur * .9 * sr / hop); seg = flux[a0:a1]
ac = np.correlate(seg, seg, 'full')[len(seg) - 1:]; fps = sr / hop
bpm = max(np.arange(60, 180, .1), key=lambda b: sum(np.interp(60 / b * fps * k, np.arange(len(ac)), ac) for k in (1, 2, 4, 8)))
bar = 240 / bpm
usable = nat_end - start
if usable >= need:
    print(f'bpm {bpm:.1f}: no extension needed'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(start), '-i', src, '-ar', '48000', out], check=True)
    print('TEND', round(nat_end - start, 2)); sys.exit()
# repeat a whole-bar section from the middle as many times as needed (bar-aligned splices, 80 ms crossfades)
a = start + 4 * bar
nb = max(8, int((nat_end - 8 * bar - a) / bar)); b = a + nb * bar; L = b - a
k = int(np.ceil((need - usable + .5) / L))
parts = [(start, b)] + [(a, b)] * k + [(b, None)]
import tempfile, os
tmp = tempfile.mkdtemp(); files = []
for i, (x, y) in enumerate(parts):           # cut each part to its own file (reliable), then crossfade-join
    f = os.path.join(tmp, f'p{i}.wav'); files.append(f)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(x), '-i', src] + (['-t', str(y + .04 - x)] if y else []) + ['-ar', '48000', '-ac', '2', f], check=True)
fc = []; chain = '0:a'
for i in range(1, len(files)):
    fc.append(f'[{chain}][{i}:a]acrossfade=d=0.08:c1=tri:c2=tri[x{i}]'); chain = f'x{i}'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + sum([['-i', f] for f in files], []) + ['-filter_complex', ';'.join(fc), '-map', f'[{chain}]', '-ar', '48000', out], check=True)
print(f'bpm {bpm:.1f}, looped {nb} bars ({L:.2f}s) x{k}')
print('TEND', round(usable + k * L - .08 * (len(parts) - 1), 2))
