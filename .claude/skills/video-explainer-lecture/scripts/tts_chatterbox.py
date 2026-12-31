# Voice-over clips with Chatterbox Multilingual, cloning the lecturer's voice from a reference WAV.
# Runs in the separate venv ~/.venvs/tts (see SKILL.md "Voice"). Same output contract as tts.py:
# one <id>.wav per line in lines.json, so build_vo.py works unchanged.
#   ~/.venvs/tts/bin/python tts_chatterbox.py <lines.json> <outdir> <ref.wav> [exaggeration=0.55]
# Per line: "lang" ("en" default, "ms" for Malay) and optional "emo" (0.3 calm .. 0.9 very excited).
import json, os, re, sys, time
import torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

lines_path, out, ref = sys.argv[1:4]
emo_default = float(sys.argv[4]) if len(sys.argv) > 4 else 0.55
# Lower cfg_weight = follow the reference speaker's own accent and rhythm more closely.
# 0.3 keeps Dr Fathullah's natural Malaysian English instead of drifting to a neutral US/UK accent.
CFG = float(os.environ.get('CFG', '0.3'))
os.makedirs(out, exist_ok=True)
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')

def plain(text):
    # drop Kokoro-only markup: {ms:word} -> word, {ph:...} -> removed
    text = re.sub(r'\{ms:([^}]*)\}', r'\1', text)
    return re.sub(r'\{ph:[^}]*\}', '', text).strip()

def auto_emo(text):
    # emotion follows the line: punchlines excited, questions curious, reminders calm and serious
    t = text.strip()
    if t.endswith('!'): return min(0.9, emo_default + 0.25)
    if t.endswith('?') or 'Pause now' in t: return emo_default + 0.1
    if t.startswith(('Remember', 'But', 'Never', 'One common mistake')): return max(0.35, emo_default - 0.15)
    return emo_default

# Clip cache: a line whose text, language, emotion, CFG and reference are unchanged is not generated again,
# so editing a few lines of an episode only re-voices those lines.
import hashlib, shutil
CACHE = os.path.expanduser(os.environ.get('TTS_CACHE', '~/.cache/drfath_tts'))
os.makedirs(CACHE, exist_ok=True)
REF_SHA = hashlib.sha1(open(ref, 'rb').read()).hexdigest()[:12]
def cache_key(text, lang, emo):
    return hashlib.sha1(f'{text}|{lang}|{emo:.3f}|{CFG:.3f}|{REF_SHA}'.encode()).hexdigest()

for ln in json.load(open(lines_path)):
    l0 = ln.get('lang', os.environ.get('TTS_LANG', 'en'))   # TTS_LANG=ms for the casual-Malay mode
    lang = {'en-us': 'en', 'en-gb': 'en'}.get(l0, l0)
    t = time.time()
    emo = ln.get('emo', auto_emo(ln['text']))
    ck = os.path.join(CACHE, cache_key(plain(ln['text']), lang, emo) + '.wav')
    dst = os.path.join(out, f"{ln['id']}.wav")
    if os.path.exists(ck):
        shutil.copy(ck, dst); w, sr0 = torchaudio.load(dst); d = w.shape[-1] / sr0
        print(ln['id'], ln['t'], round(d, 2), round(ln['end'] - ln['t'], 2), 'cached', sep='\t', flush=True); continue
    w = m.generate(plain(ln['text']), language_id=lang, audio_prompt_path=ref,
                   exaggeration=emo, cfg_weight=CFG)
    torchaudio.save(dst, w, m.sr); shutil.copy(dst, ck)
    d = w.shape[-1] / m.sr
    print(ln['id'], ln['t'], round(d, 2), round(ln['end'] - ln['t'], 2), f'gen {time.time() - t:.0f}s', sep='\t', flush=True)
