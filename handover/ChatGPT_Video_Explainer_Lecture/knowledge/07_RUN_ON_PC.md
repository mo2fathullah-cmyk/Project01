# Render the videos on your own PC (one-time setup, then one command per episode)

ChatGPT writes the episode files; the engine on your PC turns them into the MP4
(animation capture + your cloned voice + bass music + mix). ChatGPT's own sandbox cannot do this
(no browser, no internet to download the voice model).

## 1. Install once (Windows: use WSL Ubuntu or Git Bash; Mac/Linux: Terminal)
1. **Node.js 18+** - https://nodejs.org , then in a terminal:
   `npm install -g playwright` and `npx playwright install chromium`
2. **ffmpeg** - Windows: `winget install ffmpeg` · Mac: `brew install ffmpeg` · Ubuntu/WSL: `sudo apt install ffmpeg`
3. **Python 3.12** and the audio tools:
   ```
   python3 -m venv ~/.venvs/tts
   ~/.venvs/tts/bin/pip install chatterbox-tts "setuptools<81" soundfile scipy numpy
   pip install soundfile scipy numpy
   ```
   (about 6 GB; the voice model downloads from Hugging Face the first time you render)
4. **Fonts**: install **Inter** and **Inter Display** (free, https://rsms.me/inter/) so text renders like the series.

## 2. Folder layout
```
videos/<series>/
  shared/   <- everything from engine/scripts + engine/assets
  source/   <- drfath_ref_15s.wav (English voice) and drfath_ref_bm_15s.wav (BM voice)
  ep07/     <- the 3 files ChatGPT gives you: index.html, audio/lines.json, audio/cues_base.json
```
`engine/example-episode` is a complete working episode (EP6) to test the setup with.

## 3. Make a video
From `videos/<series>`:
```
./shared/produce.sh ep07 drfath none EN-drfath        # English, your voice
./shared/produce.sh ep07 drfath-bm none BM-drfath     # BM santai, your voice
```
Result: `ep07/ep07_EN-drfath.mp4` (1080x1920, about -14 LUFS). Takes roughly 10-15 min on a normal laptop
(voice ~5 min, render ~6 min). A GPU makes the voice much faster.

Preview stills before a full render (quick check for overlapping text):
`node shared/render.js ep07/index.html stills preview 3,10,20,40`

## 4. Settings you may want to change
- Emotion level: `EMO=0.7 ./shared/produce.sh ...` (default 0.55)
- Accent follows your reference more closely with a lower value: `CFG=0.25 ...` (default 0.3)
- Music louder/softer: `volume=0.58` inside produce.sh
- Sharper after upload: send on WhatsApp as *Document*, FB "Upload HD".
