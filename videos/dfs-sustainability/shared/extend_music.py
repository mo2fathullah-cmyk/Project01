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
nbars = int(np.ceil((need - usable + .5) / bar)); loop = nbars * bar
split = start + (nat_end - start) * .45                # splice point in the middle of the track
b0 = split - loop
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-filter_complex',
                f'[0:a]atrim={start}:{split + .04},asetpts=N/SR/TB[a];[0:a]atrim={b0},asetpts=N/SR/TB[b];[a][b]acrossfade=d=0.08:c1=tri:c2=tri',
                '-ar', '48000', out], check=True)
print(f'bpm {bpm:.1f}, repeated {nbars} bars ({loop:.2f}s) at {split:.1f}s')
print('TEND', round(nat_end - b0 + (split - start), 2))
