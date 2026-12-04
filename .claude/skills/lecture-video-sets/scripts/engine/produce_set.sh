#!/usr/bin/env bash
# Produce one lecture set end to end (voice clips must already exist in <set>/audio/clips_raw from tts_chatterbox.py).
#   shared/produce_set.sh set01
# Whisper QA trim -> voice timeline (GAP between lines + per-line pause) -> auto sound-effect cues from the page
# -> documentary music bed + energy track crossfaded in at peak moments (music_dual.py) -> mix (voice + soft music + bass SFX, -14 LUFS, limiter) -> 1280x720 render.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); SET=$1; A=$SET/audio
node "$HERE/spec2lines.js" "$SET"
"${TTS_PY:-$HOME/.venvs/tts/bin/python}" "$HERE/trim_vo.py" "$A/lines.json" "$A/clips_raw" "$A/clips" 2>&1 | grep -E "^[0-9]" > "$A/whisper_check.txt"
grep -c CHECK "$A/whisper_check.txt" || true
BASE=$(python3 -c "import json;print(json.load(open('$A/cues_base.json'))['base'])")
GAP=${GAP:-0.6} python3 "$HERE/build_vo.py" "$A/lines.json" "$A/clips" "$BASE" "$SET/timing.js" "$A/voice.wav" > "$A/build_vo.log"; head -1 "$A/build_vo.log"
node "$HERE/dump_cues.js" "$SET/index.html" > "$A/sfx_cues.json"
DUR=$(python3 -c "import json;print(json.load(open('$A/sfx_cues.json'))['duration'])")
printf 'window.WARP=[[0,0],[%s,%s]];window.NEW_DUR=%s;\n' "$DUR" "$DUR" "$DUR" > "$A/sfx_timing.js"
printf '{"duration": %s}' "$DUR" > "$A/cues.json"   # mix_bg.sh reads the duration (and optional break) from here
python3 -c "import json;d=json.load(open('$A/sfx_cues.json'));d.pop('duration');json.dump(d.pop('energy',[]),open('$A/energy.json','w'));json.dump(d,open('$A/sfx_cues.json','w'))"
python3 "$HERE/sfx.py" "$A/sfx_timing.js" "$A/sfx_cues.json" "$A/sfx.wav"
python3 "$HERE/music_dual.py" "$HERE/../source/music_documentary.mp3" "$HERE/../source/music_energy.mp3" "$DUR" "$A/energy.json" "$A/music_src.wav"
MUSIC_VOL=${MUSIC_VOL:-0.3} SFX=$A/sfx.wav bash "$HERE/mix_bg.sh" "$SET" "$A/music_src.wav" "$DUR"
PAGE_W=1920 PAGE_H=1080 OUT_W=1280 node "$HERE/render.js" "$SET/index.html" video "$SET/$(basename "$SET")_1280x720.mp4" 4 "$A/mix.wav" | tail -1
