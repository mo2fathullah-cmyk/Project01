#!/usr/bin/env bash
# One command to voice, score, mix and render an episode.
#   shared/produce.sh <episode_dir> <voice> [accent: none|my] [output_suffix]
# Optional env: SPEED=0.92 (calmer narration, Kokoro only)
# Voice "drfath" = Dr Fathullah's cloned voice via Chatterbox (env REF=<ref.wav>, EMO=0.55 default emotion)
# Voices (Kokoro): female  af_heart (young, warm) | af_bella | bf_emma (British)
#                  male    am_michael | am_fenrir | bm_lewis (British)
# Needs <episode_dir>/audio/lines.json and audio/cues_base.json ({"base": <seconds>, "lift", "break", "riser", "drop"}).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
EP=$1; VOICE=${2:-drfath}; ACCENT=${3:-none}; SUF=${4:-EN-drfath}
KDIR=${KOKORO_DIR:-$HOME/.cache/kokoro}
if [ ! -f "$KDIR/kokoro-v1.0.onnx" ]; then
  mkdir -p "$KDIR"
  for f in kokoro-v1.0.onnx voices-v1.0.bin; do
    curl -sSL -o "$KDIR/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
  done
fi
CLIPS=$(mktemp -d)
BASE=$(python3 -c "import json;print(json.load(open('$EP/audio/cues_base.json'))['base'])")
if [ "$VOICE" = "drfath" ] || [ "$VOICE" = "drfath-bm" ]; then
  # Dr Fathullah's cloned voice (Chatterbox, offline, free). REF = his reference WAV.
  # drfath    = English mode (English reference)
  # drfath-bm = casual Malay mode (his casual-Malay teaching reference, Malay phonetics)
  if [ "$VOICE" = "drfath-bm" ]; then export TTS_LANG=ms; REF=${REF:-$HERE/../source/drfath_ref_bm_15s.wav}; fi
  REF=${REF:-$HERE/../source/drfath_ref_15s.wav}
  [ -f "$REF" ] || { echo "missing voice reference: $REF"; exit 1; }
  "${TTS_PY:-$HOME/.venvs/tts/bin/python}" "$HERE/tts_chatterbox.py" "$EP/audio/lines.json" "$CLIPS" "$REF" "${EMO:-0.55}" 2>&1 | grep -E "^[0-9]"
else
  python3 "$HERE/tts.py" "$EP/audio/lines.json" "$CLIPS" "$KDIR" "$VOICE" "${SPEED:-1.0}" "$ACCENT" 2>&1 | grep -v -i warn
fi
python3 "$HERE/build_vo.py" "$EP/audio/lines.json" "$CLIPS" "$BASE" "$EP/timing.js" "$EP/audio/voice.wav" \
  "$EP/audio/cues_base.json" "$EP/audio/cues.json" | tail -1
DUR=$(python3 -c "import json;print(json.load(open('$EP/audio/cues.json'))['duration'])")
python3 "$HERE/music.py" "$EP/audio/music.wav" "$DUR" "$EP/audio/cues.json"
ffmpeg -loglevel error -y -i "$EP/audio/voice.wav" -i "$EP/audio/music.wav" -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,asplit=2[v][key];
[1:a]volume=0.58[m];
[m][key]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=400:makeup=1[md];
[v][md]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11:linear=true[out]" \
  -map "[out]" -ar 48000 "$EP/audio/mix.wav"
NAME=$(basename "$EP")
node "$HERE/render.js" "$EP/index.html" video "$EP/${NAME}_${SUF}.mp4" 4 "$EP/audio/mix.wav" | tail -1
rm -rf "$CLIPS"
