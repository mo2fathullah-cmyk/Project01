# Voice-over clips with Chatterbox Multilingual, cloning the lecturer's voice from a reference WAV.
# Runs in the separate venv ~/.venvs/tts (see SKILL.md "Voice"). Same output contract as tts.py:
# one <id>.wav per line in lines.json, so build_vo.py works unchanged.
#   ~/.venvs/tts/bin/python tts_chatterbox.py <lines.json> <outdir> <ref.wav> [exaggeration=0.55]
# Per line: "lang" ("en" default, "ms" for Malay) and optional "emo" (0.3 calm .. 0.9 very excited).
import json, os, re, sys, time
import torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

lines_path, out, ref = sys.argv[1:4]
emo_default = float(sys.argv[4]) if len(sys.argv) > 4 else 0.75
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

for ln in json.load(open(lines_path)):
    if os.environ.get('SKIP_EXISTING') and os.path.exists(os.path.join(out, f"{ln['id']}.wav")): continue
    lang = {'en-us': 'en', 'en-gb': 'en'}.get(ln.get('lang', 'en'), ln.get('lang', 'en'))
    t = time.time()
    w = m.generate(plain(ln['text']), language_id=lang, audio_prompt_path=ref,
                   exaggeration=ln.get('emo', auto_emo(ln['text'])), cfg_weight=CFG)
    torchaudio.save(os.path.join(out, f"{ln['id']}.wav"), w, m.sr)
    d = w.shape[-1] / m.sr
    print(ln['id'], ln['t'], round(d, 2), round(ln['end'] - ln['t'], 2), f'gen {time.time() - t:.0f}s', sep='\t', flush=True)
