#!/usr/bin/env bash
# Generate the cloned-voice clips for several sets, one at a time (waits for any running Chatterbox job first).
#   shared/tts_queue.sh set03 set04 ...
cd "$(dirname "$0")/.."
while pgrep -f tts_chatterbox.py >/dev/null; do sleep 20; done
for S in "$@"; do
  node shared/spec2lines.js "$S"
  N=$(python3 -c "import json;print(len(json.load(open('$S/audio/lines.json'))))")
  [ "$(ls $S/audio/clips_raw 2>/dev/null | wc -l)" -ge "$N" ] && continue
  SKIP_EXISTING=1 ~/.venvs/tts/bin/python shared/tts_chatterbox.py "$S/audio/lines.json" "$S/audio/clips_raw" source/drfath_ref_15s.wav > "$S/audio/tts.log" 2>&1
  touch "$S/audio/.tts_done"
done
