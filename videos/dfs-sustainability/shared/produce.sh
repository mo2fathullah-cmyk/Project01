#!/usr/bin/env bash
# One command to voice, check, time, score, mix and render an episode (v2 defaults, approved Dec 2026).
#   shared/produce.sh <episode_dir> [music_file]
# Defaults (override with env): EMO=0.75 (voice emotion), PACE=1.04 (voice speed-up), GAP=0.35 (s between lines),
#   OUT_W=720 (720x1280), REF=<series>/source/drfath_ref_15s.wav. Per-line "pause" and "emo" live in audio/lines.json.
# music_file given -> user track via extend_music.py + mix_bg.sh; omitted -> original beat from music.py.
# Steps: Chatterbox clips -> Whisper QA trim (prints transcripts, "<-- CHECK" lines need a look) -> atempo PACE
#   -> build_vo (time-warp + timing.js + VOX) -> music -> mix (-14 LUFS) -> render.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
EP=$1; MUSIC=${2:-}
PY=${TTS_PY:-$HOME/.venvs/tts/bin/python}
REF=${REF:-$HERE/../source/drfath_ref_15s.wav}
[ -f "$REF" ] || { echo "missing voice reference: $REF"; exit 1; }
A=$EP/audio
BASE=$(python3 -c "import json;print(json.load(open('$A/cues_base.json'))['base'])")
if [ -z "${SKIP_TTS:-}" ]; then
  rm -rf "$A/clips_raw"; "$PY" "$HERE/tts_chatterbox.py" "$A/lines.json" "$A/clips_raw" "$REF" "${EMO:-0.75}" 2>&1 | grep -E "^[0-9]"
fi
"$PY" "$HERE/trim_vo.py" "$A/lines.json" "$A/clips_raw" "$A/clips" 2>&1 | grep -E "^[0-9]"
rm -rf "$A/clips_fast"; mkdir -p "$A/clips_fast"
for f in "$A"/clips/*.wav; do ffmpeg -loglevel error -y -i "$f" -af "atempo=${PACE:-1.04}" "$A/clips_fast/$(basename "$f")"; done
GAP=${GAP:-0.35} python3 "$HERE/build_vo.py" "$A/lines.json" "$A/clips_fast" "$BASE" "$EP/timing.js" "$A/voice.wav" \
  "$A/cues_base.json" "$A/cues.json" | head -1
DUR=$(python3 -c "import json;print(json.load(open('$A/cues.json'))['duration'])")
if [ -n "$MUSIC" ]; then
  TEND=$(python3 "$HERE/extend_music.py" "$MUSIC" "$A/music_src.wav" "$DUR" | tee /dev/stderr | awk '/^TEND/{print $2}')
  bash "$HERE/mix_bg.sh" "$EP" "$A/music_src.wav" "$TEND"
else
  python3 "$HERE/music.py" "$A/music.wav" "$DUR" "$A/cues.json"
  ffmpeg -loglevel error -y -i "$A/voice.wav" -i "$A/music.wav" -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,asplit=2[v][key];
[1:a]volume=0.58[m];
[m][key]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400:makeup=1[md];
[v][md]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11:linear=true[out]" \
    -map "[out]" -ar 48000 "$A/mix.wav"
fi
NAME=$(basename "$EP")
node "$HERE/render.js" "$EP/index.html" video "$EP/${NAME}_EN-drfath_${OUT_W:-720}p.mp4" 4 "$A/mix.wav" | tail -1
