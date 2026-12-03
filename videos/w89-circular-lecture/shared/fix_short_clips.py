# Re-generate voice clips that came out far too short (Chatterbox sometimes stops after the first word).
#   ~/.venvs/tts/bin/python shared/fix_short_clips.py setNN
import json, os, subprocess, sys, tempfile, shutil, soundfile as sf
S = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(f'{S}/audio/lines.json'))
def short(l):
    d = sf.info(f'{S}/audio/clips_raw/{l["id"]}.wav').duration
    return d < 0.45 * len(l['text'].split()) / 2.7 + 0.3, d
for l in L:
    for k in range(3):
        bad, d = short(l)
        if not bad: break
        print(f'{l["id"]} too short ({d:.2f}s): retry {k+1}', flush=True)
        t = tempfile.mkdtemp(); json.dump([l], open(f'{t}/l.json', 'w'))
        subprocess.run([sys.executable, f'{here}/tts_chatterbox.py', f'{t}/l.json', f'{t}/c', f'{here}/../source/drfath_ref_15s.wav'], capture_output=True)
        if os.path.exists(f'{t}/c/{l["id"]}.wav'): shutil.copy(f'{t}/c/{l["id"]}.wav', f'{S}/audio/clips_raw/{l["id"]}.wav')
        shutil.rmtree(t)
