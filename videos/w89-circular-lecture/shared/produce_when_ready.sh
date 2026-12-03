#!/usr/bin/env bash
# Wait until a set's voice clips are complete, then run the full production and copy the MP4 to final/.
#   shared/produce_when_ready.sh set02 "W8-CE_Set2_The-Value-Ladder"
cd "$(dirname "$0")/.."; S=$1; NAME=$2
N=$(python3 -c "import json;print(len(json.load(open('$S/audio/lines.json'))))")
until [ "$(ls $S/audio/clips_raw 2>/dev/null | wc -l)" -ge "$N" ] && ! pgrep -f "tts_chatterbox.py $S/" >/dev/null; do sleep 20; done
~/.venvs/tts/bin/python shared/fix_short_clips.py "$S"
bash shared/produce_set.sh "$S" > "$S/audio/produce.log" 2>&1 || { echo FAILED; tail -5 "$S/audio/produce.log"; exit 1; }
mkdir -p final && cp "$S/${S}_1280x720.mp4" "final/${NAME}_1280x720.mp4" && rm -rf "$S/${S}_1280x720.mp4.parts"
ffprobe -v error -show_entries format=duration -of csv=p=0 "final/${NAME}_1280x720.mp4"; tail -2 "$S/audio/produce.log"
