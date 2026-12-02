# Whisper QA + trim for voice clips (Chatterbox sometimes adds a stray word, repeats a phrase, or leaves noise at the end).
#   ~/.venvs/tts/bin/python trim_vo.py <lines.json> <raw_dir> <out_dir>
# For each line: trim leading silence gently (-50 dB, keep 60 ms), transcribe with faster-whisper (small.en, CPU),
# cut 0.2 s after the FIRST time the script's last word is spoken (so "But be careful. Be careful." keeps one),
# and print the transcript. Lines marked "<-- CHECK" need a look (last word not heard, or extra words before it).
import json, re, sys, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
lines_p, raw, out = sys.argv[1:4]
import os; os.makedirs(out, exist_ok=True)
m = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
num = {'fourteen': '14'}
for l in json.load(open(lines_p)):
    i = l['id']; a, sr = sf.read(f'{raw}/{i}.wav', dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    idx = np.argmax(np.abs(a) > 10 ** (-50 / 20)); a = a[max(0, idx - int(.06 * sr)):]
    a16 = np.interp(np.arange(0, len(a) * 16000 / sr) * sr / 16000, np.arange(len(a)), a).astype('float32')
    segs, _ = m.transcribe(a16, word_timestamps=True, language='en')
    ws = [w for s in segs for w in s.words]
    last = norm(l['text'].split()[-1]); last = num.get(last, last)
    n_script = len(l['text'].split())
    hits = [(k, w) for k, w in enumerate(ws) if norm(w.word) == last or (len(last) > 4 and norm(w.word)[:4] == last[:4])]
    # the line's own last word = the hit nearest its expected position (skips an earlier use of the same word,
    # and a repeated phrase after it: "Preventing waste beats recycling waste" / "But be careful. Be careful.")
    best = min(hits, key=lambda kw: (abs(kw[0] - (n_script - 1)), kw[0])) if hits else None
    cut = best[1].end if best else (ws[-1].end if ws else len(a) / sr)
    hits = [w for k, w in hits]
    b = a[:min(len(a), int((cut + .2) * sr))].copy(); f = int(.04 * sr); b[-f:] *= np.linspace(1, 0, f)
    sf.write(f'{out}/{i}.wav', b, sr)
    heard = ' '.join(w.word.strip() for w in ws if w.end <= cut + .01)
    flag = '' if hits and abs(len(heard.split()) - n_script) <= 2 else '  <-- CHECK'
    print(i, f'{len(b) / sr:.2f}s', heard, '||', l['text'], flag, flush=True)
