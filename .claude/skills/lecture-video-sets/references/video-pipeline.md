# Video pipeline (landscape lecture sets)

## One-time setup in a fresh cloud session (~10 min, ~6 GB)

```bash
uv venv -p /usr/bin/python3.12 ~/.venvs/tts
VIRTUAL_ENV=~/.venvs/tts uv pip install chatterbox-tts faster-whisper soundfile "setuptools<81"
pip install -q python-pptx qrcode pillow lxml          # for the slide deck
```
Hugging Face hosts must be allowed by the environment's network (they are in the Project01 environment).
Node + Playwright Chromium and ffmpeg are already in the cloud image. Fonts: Inter / Inter Display.

## Folder layout of a series

```
videos/<series>/
  MASTERPLAN.md  PUBLISHED.md
  shared/        engine (copy of scripts/engine) + img/ (figures used by spec.js as 'name.png')
  source/        drfath_ref_15s.wav, music_documentary.mp3, music_energy.mp3
  setNN/         index.html, spec.js, timing.js (generated), audio/ (generated), stills/
  final/         approved MP4s: <W#-XX>_Set<n>_<Title-Slug>_1280x720.mp4  (git add -f)
  slides/        build_wN_deck.py, the PPTX and the PDF
```
Number sets continuously across the series (W8 = set01–05, W9 = set06–10); `spec.set` is the number
inside the week (1–5) and `spec.sets` lists that week's five titles (drives the progress dots and chip).

## How a set is made

1. `spec.js` holds everything: narration lines and scenes. Each reveal is tied to a line
   (`at: '14', fr: .3, dt: .2` = 30% into line 14, plus 0.2 s), so animation follows the real voice.
2. `spec2lines.js` → `audio/lines.json` + `cues_base.json`.
3. `tts_chatterbox.py` (via `tts_queue.sh`) → one WAV per line in `audio/clips_raw/` (≈ 20–30 min per set on CPU).
   Emotion is automatic (`!` excited, `?` curious); override per line with `emo: 0.3–0.9`.
4. `produce_when_ready.sh setNN NAME` waits for all clips, then:
   - `fix_short_clips.py`: re-voices clips that stopped after one word;
   - `produce_set.sh`: Whisper QA + trim (`trim_vo.py` → `whisper_check.txt`), voice timeline
     (`build_vo.py`, GAP 0.6 s + per-line `pause`) → `timing.js`, auto sound effects from the page
     (`dump_cues.js` → `sfx.py`), music bed (`music_dual.py`: documentary track throughout, energy track
     crossfaded in at `spec.energy` windows), mix (`mix_bg.sh`, −14 LUFS, limiter, music ducks under voice),
     render (`render.js`, 1920×1080 page captured at 2× and downscaled to 1280×720, x264 CRF 16);
   - copies the result to `final/<NAME>_1280x720.mp4`.

Run 4 in the background and wait for the task notification; do not poll.

## Writing lines

- `text` = what is spoken. Spell numbers and symbols the way they should be said ("forty five minutes",
  "Week Nine", "I D marks", "trade offs"). Abbreviations that should be letters: "B O D", "C O D".
- `cap` = the on-screen caption, short, `*word*` = highlighted. Numbers as digits here.
- `pause` after the line (seconds). Pause & Try: the "Pause the video…" line gets `pause: 10`
  and the quiz scene has a countdown `cd: {at, secs: 10}`.
- Fixed flow per set: hook (real problem, 3–4 lines) → title scene "Week N, Set n of 5" (+ recap of previous set)
  → teaching scenes (one idea each) → KEY POINT → Pause & Try (countdown, then answer) → recap / next set.
- Check caption/voice drift: `node shared/cap_audit.js setNN`.

## Checks

- Stills before voice: `node shared/scene_times.js setNN` prints one time per scene; render them with
  `PAGE_W=1920 PAGE_H=1080 OUT_W=1920 SCALE=1 node shared/render.js setNN/index.html stills <dir> <times>`.
- After production: `ffprobe`, `ffmpeg -i X -af ebur128 -f null -` (I ≈ −14.6 LUFS),
  `grep CHECK setNN/audio/whisper_check.txt` (number-word differences are harmless; real word swaps
  must be reported to him), frame sheet `ffmpeg -i X -vf "fps=1/22,scale=426:-1,tile=4x3" -frames:v 1 sheet.png`.
- Common visual bugs: two notes overlapping when one wraps to two lines (shorten the text), headings
  wrapping, labels hidden behind SVG shapes. Fix in spec.js and re-render video only (reuse `audio/mix.wav`).
- Safety check blocks `rm -f dir/*`: overwrite with `ffmpeg -y` instead of deleting.

## Themes used so far

| Week | Theme (`spec.theme`) |
|---|---|
| W6 | earlier calm engine (`videos/w6-energy-lecture`) |
| W8 | bright yellow-orange pop-art: copy `theme` from `videos/w89-circular-lecture/set01/spec.js` |
| W9 | aqua: `bg1 #8DF7E6`, `bg2 #25A9F2`, ink `#0E1B4D`, acc `#FF5A1F`, acc2 `#6C2BD9` (see `assets/spec_example_W9-5.js`) |

A new week gets a new energetic colour: propose it before building the first set.

## Figures

Figures from the notes go into `shared/img/` and are used by `pics` scenes (`mo: 'tour'` pans and zooms
across a figure line by line). Extra illustrations were made with an image generator and labelled
"Illustrative image (AI-generated)" on the slides. Re-draw any figure that copies an exam figure.
