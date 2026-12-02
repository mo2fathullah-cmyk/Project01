#!/usr/bin/env bash
# Mix the voice-over with a user-supplied music track instead of music.py.
#   shared/mix_bg.sh <episode_dir> <music_file> [track_end_seconds]
# The music is trimmed so its natural ending lands on the last frame (start = track_end - duration),
# fades in, ducks under the voice (sidechain), dips ~6 dB during the "break" cue (KEY POINT), then loudnorm -14 LUFS.
set -euo pipefail
EP=$1; MUS=$2; TEND=${3:-116.5}
DUR=$(python3 -c "import json;print(json.load(open('$EP/audio/cues.json'))['duration'])")
read B0 B1 < <(python3 -c "import json;c=json.load(open('$EP/audio/cues.json'));b=c.get('break',[0,0]);print(b[0],b[1])")
OFF=$(python3 -c "print(max(0.0,$TEND-$DUR))")
FO=$(python3 -c "print(max(0.0,$DUR-2.5))")
ffmpeg -loglevel error -y -ss "$OFF" -t "$DUR" -i "$MUS" -af "aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.4,afade=t=out:st=$FO:d=2.5,volume=enable='between(t,$B0,$B1)':volume=0.5" "$EP/audio/music.wav"
SFXIN=(); SFXF=""; SFXMIX="[v][md]amix=inputs=2"
if [ -n "${SFX:-}" ] && [ -f "$SFX" ]; then   # optional bass sound-effects bus (sfx.py), lightly ducked under the voice
  SFXIN=(-i "$SFX"); SFXF="[2:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=6000,volume=${SFX_VOL:-0.55}[fx0];"
  SFXMIX="[v][md][fx0]amix=inputs=3"
fi
ffmpeg -loglevel error -y -i "$EP/audio/voice.wav" -i "$EP/audio/music.wav" "${SFXIN[@]}" -filter_complex "$SFXF[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,asplit=2[v][key];
[1:a]volume=${MUSIC_VOL:-0.5}[m];
[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400:makeup=1[md];
${SFXMIX}:normalize=0:duration=longest,loudnorm=I=-14:TP=-2:LRA=11:linear=true,alimiter=limit=0.8:attack=3:release=60:level=false[out]" \
  -map "[out]" -ar 48000 "$EP/audio/mix.wav"
echo "music offset ${OFF}s, duration ${DUR}s"
