---
name: video-explainer-lecture
description: Make short vertical (9:16, 1080x1920) animated lecture explainer videos for Dr Fathullah (UniMAP) that are narrated automatically in HIS OWN cloned voice (Chatterbox, with emotion) - standard Malaysian English by default, or casual spoken Malay mixed with English technical terms when he asks for BM - flat illustration + kinetic typography, original bass-heavy music, burned-in subtitles, UniMAP logo and "DrFath" watermark, rendered sharp for Reels/TikTok. Use whenever he asks for a video explainer, video pengajaran, lecture reel/TikTok, "video macam EP1/Every kWh Counts" from slides (PPTX/PDF) or a topic, to split a lecture into a video series, or to continue or fine-tune an episode - even if he does not name the skill or the voice.
---

# Video explainer lecture (in Dr Fathullah's own voice)

Code-built videos: each episode is one HTML page animated with GSAP, captured frame by frame
with Playwright at 2x, then voiced, scored and encoded with ffmpeg. The user is a lecturer
(AP Ir Dr Mohd Fathullah Ghazali, FKTM UniMAP). Talk to him in casual Malay ("bro", short
sentences); he does not read code, so describe results in plain words and send the MP4.

## The user's standing preferences (learned, do not re-ask)

- **Language of the video: 100% simple English** (CEFR ~B1) for Malay students. No Malay lines
  unless he asks. Short sentences, everyday words, explain a term the first time it appears.
- **Never mention exams** in any video: no "exam", "exam-worthy", "final examination" or "marks" in the
  voice, captions or on-screen cards (he asked, 31 Dec 2026). Use "write this down", "remember this" instead.
- **Format per series**: the Design Thinking series (Weeks 13-14) is **landscape 1280x720 (720p)**; set
  `window.FRAME_W=1280; window.FRAME_H=720` in the page (render.js follows it). The Week 6 series stayed 9:16.
- **Teaching style (Design Thinking series)**: like a lecturer, not a summary - stay on one slide longer, give a
  second and third example (lab, hostel, cafeteria, home), point out common mistakes, ask the class mid-video.
- **Illustrative numbers (approved 1 Jan 2027)**: extra examples beyond the slides may use simple made-up
  numbers, always with an "ILLUSTRATIVE EXAMPLE" label on screen and a spoken reminder that students
  must measure their own. Numbers from the slides stay exact.
- **Karaoke captions (from Design Thinking EP3)**: the word being spoken pulses ~14% larger and turns blue,
  one word at a time, timed from `window.VO` (written by build_vo.py: per-line voice start + length);
  words are weighted by length with extra weight on , and . so the highlight pauses naturally.
  Copy drawCaps/splitWords from `videos/w12-design-thinking/ep03/index.html`.
- **No self-introduction** ("I'm Dr Fathullah") - go straight to teaching. Outro shows
  "<course code> · <course name> · UniMAP".
- **Voice: his own cloned voice, always** (see Voice). Earlier experiments with Kokoro voices are history.
  Offline Kokoro voices cannot speak fluent Malay - do not offer Malay-accent hacks again.
  He declined paid TTS that needs a bank card (Azure/Google). ElevenLabs free tier (email
  only) or his own recording are the only upgrade paths; offer them only if he complains.
- **Pronunciation**: "ringgit" = ring-GIT (hard g), never "ring-jit". Fixed words live in
  `LEXICON` in `tts.py`; add any new word he corrects there. EP1's final MP4 still has the
  old "ring-jit" (he chose not to re-render) - fix it if EP1 is ever re-produced.
- **Music: original, bass-heavy lo-fi trap** made by `music.py` (no samples, no copyright
  issue). He dislikes "boring polyphonic" orchestral beds. Music ducks ~9 dB under the voice.
- **Brand**: UniMAP logo on a white plate top-left; "DrFath" watermark bottom-right, raised
  above the Reels/TikTok button zone (top 1748px), 55% opacity. Series pill top-centre,
  course tag pill under it.
- **Pacing he approved**: hook in the first 3 s, one idea per scene, ~3-8 s per scene,
  60-90 s per episode. "Tak laju sangat, tak slow sangat."
- **Anti-blur is mandatory** (he complained earlier videos looked "pecah"): capture at 2x and
  Lanczos-downscale, x264 CRF 16 `-tune animation`, 30 fps, static grain over gradients,
  bold fonts, no hairlines. `render.js` already does all of this.
- **Workflow etiquette**: propose, then wait. Never start the next episode until he says so.
  Deliver every finished MP4 with SendUserFile (he cannot find files in the repo; MP4s are
  git-ignored except `final/`). Commit sources and push after each step.

## Voice (default, always)

**Narration is Dr Fathullah's own cloned voice, automatically** - do not ask which voice.
Accent: standard Malaysian English, as he speaks it - NOT pure British or American. This comes from
cloning his reference recording with `cfg_weight` 0.3 (`CFG` env, default 0.3 in `tts_chatterbox.py`):
lower follows his own accent and rhythm more closely; raise toward 0.5 only if words get unclear.
The reference WAV ships with this skill (`assets/drfath_ref_15s.wav`); `new_episode.sh` copies it to
`<series>/source/`. `produce.sh <ep>` now defaults to this voice (`drfath`, output suffix `EN-drfath`).
Write the script in simple Malaysian-classroom English (short sentences, everyday words); avoid
Britishisms/Americanisms and idioms. Kokoro/ElevenLabs remain only as backups if he asks.

## Casual-Malay mode ("versi BM", "BM santai")

When he asks for BM, run `shared/produce.sh <ep> drfath-bm none BM-drfath`. It clones his casual-Malay
teaching recording (`assets/drfath_ref_bm_15s.wav`, he picked this take) with Malay phonetics.
Write the script the way he teaches, NOT formal/baku Malay:
- relaxed spoken Malay: "dah", "je", "jom", "tak", "dengan" (not "dan" every time), "korang", "kita tengok",
  short sentences, a question now and then ("Rugi tak? Mestilah rugi!").
- keep technical terms in English: idle, energy efficiency, kWh, power, spindle, smart meter, payback,
  VSD, KEY POINT... (students sit the exam in English).
- numbers in Malay words in lines.json ("sembilan ratus kilowatt-hour"), digits on screen.
- subtitles (CAPS) in the same casual Malay with the English terms highlighted.
If a word sounds wrong he will say so: respell it in lines.json only (subtitles keep the right spelling).

## Voice details (2 Dec 2026)

**All episodes use Dr Fathullah's own cloned voice** (Chatterbox Multilingual, offline, free, MIT):
`REF=<ref.wav> shared/produce.sh <ep> drfath none EN-drfath`. The reference WAV is
`<series>/source/drfath_ref_15s.wav` (copied from this skill's assets; never copy his voice
anywhere else or use it for anything but his lecture videos). Emotion is automatic per line in
`tts_chatterbox.py` (`!` excited, `?` curious, "Remember/But/Never" calm); override with `"emo": 0.3-0.9`.
Setup in a fresh session (about 10 min, ~6 GB):
`uv venv -p /usr/bin/python3.12 ~/.venvs/tts && VIRTUAL_ENV=~/.venvs/tts uv pip install chatterbox-tts "setuptools<81"`.
Hugging Face hosts (incl. `us.aws.cdn.hf.co`) are allowed in the Project01 environment.
Other engines kept as backups: ElevenLabs connector (voice "Zain", `eleven_v4` with emotion tags,
free tier ~10k chars/month), Malaya-Speech (`~/.venvs/malaya`, Python 3.11 + tensorflow-cpu 2.15),
Kokoro (`af_heart`, `bm_george`).

## Scheduled daily mode (weekday mornings)

A scheduled task starts a fresh session each weekday morning to make the next 2 episodes of the
current series without asking for approval. In that mode:
- Setup: `pip install -q kokoro-onnx soundfile scipy numpy` (Kokoro models download on first produce).
- Work out what is next from `references/w6-series-plan.md` (status column) and `<series>/final/`.
  If an episode folder already has a built `index.html` (e.g. ep06), check stills and produce it.
- Write the script yourself following the approved fixed flow - no approval step.
- Voice: Dr Fathullah's cloned voice (`drfath`, see Voice). If the reference WAV is missing, stop and say so.
- Commit + push each finished episode (MP4 into `final/`), update the plan's status lines,
  then SendUserFile the MP4s and end with a short Malay summary listing the files to download.
- Stop after 2 episodes. If the series is finished, say so and make nothing.

## Orbit reveal (3D camera move) - one scene per 3 episodes

The user wants ONE orbit-reveal scene in every third episode (EP6, EP9, EP12, ...), only on the
most important scene (a machine or system the episode is about). Not more - it costs render time and tokens.
- Load `../shared/three.min.js` (r149) and `../shared/orbit.js` (scaffolded by `new_episode.sh`).
  Put a `<div id="orbit">` (e.g. left 0, top 400, 1080x760) in the stage, fade it in/out with GSAP like a panel.
- `Orbit.mount('#orbit', {t0, t1, from, to, target, focusFrom, build})` and call `Orbit.render(t)` inside
  `window.seek` (base time). See `templates/orbit-example.html` (flat CNC from boxes/cylinders, 3 pill labels).
- Camera recipe: start close on one detail (`focusFrom`, r ≈ 2.5, outside the body), pull back to r ≈ 13-15 while
  orbiting 270 deg, and END on a 3/4 front view (to.theta ≈ 30, phi ≈ 24) so labels do not overlap.
  Move lasts 5-7 s; narration names the parts as the camera passes them.
- `render.js` already launches Chromium with SwiftShader WebGL flags; 3D frames render slower (fine).

## Workflow

1. **Read the source.** For a PPTX use the pptx skill's `slide_text.py` (includes speaker
   notes - they hold the worked numbers). Note every number; videos must match slides exactly.
2. **Propose the series breakdown** (table: #, title, slides, length), grouped by lecture
   section. Rules: common misconceptions get their own episode; worked examples the
   assignment depends on are split into steps; units before formulas. See
   `references/w6-series-plan.md` for the approved Week 6 plan as a model.
3. **Script one episode** as a table: scene · time · visual · on-screen text · voice-over.
   Fixed flow: Hook (real scene) → Idea → Build (formula appears term by term) →
   KEY POINT card → Pause & Try (5 s countdown, then answer) → Outro with "NEXT · EP n".
   Wait for approval.
4. **Scaffold**: `scripts/new_episode.sh <series_dir> <epNN>` (series dir e.g.
   `videos/w6-every-kwh`). It copies the engine into `<series>/shared` and the EP1 page as the
   starting point.
5. **Build the page** (`<ep>/index.html`). Keep the frame (brand, meters, captions, grain,
   seek/warp code); replace the scenes. Read `references/style-guide.md` for layout zones,
   palette and components. Write captions in `CAPS` ([start, end, html] on the base
   timeline) and the matching voice lines in `audio/lines.json` (same ids/times; spell numbers
   and units the way they should be spoken: "nine hundred kilowatt hours"). Set music cues in
   `audio/cues_base.json` on the base timeline (`base` = DUR, `lift` = energy up,
   `break` = drums out under KEY POINT, `riser`/`drop` = countdown into the answer).
6. **Check stills before any full render**:
   `node shared/render.js <ep>/index.html stills <dir> 3,9.5,19,...` then hstack them into a
   contact sheet and look at it. Typical bugs: text wrapping/overflow, a label hidden behind
   an SVG shape (draw connectors after the shape), badges overlapping grids, missing spaces
   between caption spans (captions must be wrapped in an inner `<div>`, already done).
7. **Produce** (voice → time-warp → music → mix → render, ~6 min, run in background):
   `shared/produce.sh <ep_dir>` (defaults to his cloned voice, output `<ep>_EN-drfath.mp4`).
   The voice sets the pace: `build_vo.py` stretches any caption segment the voice needs more
   room for and writes `timing.js` (the page maps voiced time → base time), so animations,
   subtitles and music cues stay in sync without hand-retiming.
8. **Verify**: ffprobe (1080x1920, h264 + aac), `ebur128` ≈ -14 LUFS / peak ≤ -1.3 dBFS,
   grab 5 frames from the MP4 and look at them. You cannot hear audio: say so, and ask him
   to check with earphones.
9. **Deliver**: SendUserFile the MP4, short Malay summary, copy the approved final to
   `<series>/final/` (force-add, it is allowed in git), commit + push.

## Engine reference (`scripts/`)

| File | What it does |
|---|---|
| `render.js` | `stills` mode (1x PNGs for review) and `video` mode (4 parallel 2x workers → ffmpeg segments → concat + audio). Page must expose `window.ready` (resolves to duration) and `window.seek(t)` |
| `tts.py` | Kokoro TTS per line. `accent my` = Malaysian-English phoneme reshaping (kept for reference; the user rejected it) |
| `build_vo.py` | Places clips, computes the time-warp, writes `timing.js`, `voice.wav`, mapped `cues.json` |
| `music.py` | Synthesises the 88 BPM A-minor bed (kick, saturated 808 following Am9-Fmaj7-Cmaj7-G6, clap, swung hats, FM keys, 4-note pluck hook, riser, impacts) from cue times |
| `produce.sh` | Runs everything above + the mix (voice EQ/comp, sidechain duck, loudnorm -14 LUFS) |
| `new_episode.sh` | Scaffolds a series/episode |

Environment notes: needs Node + Playwright Chromium, ffmpeg, Python with
`kokoro-onnx soundfile scipy numpy` (`pip install` them if missing). Kokoro model files
(~350 MB) are fetched from GitHub releases into `~/.cache/kokoro` on first use.
Fonts: Inter / Inter Display must be installed locally (they are in Claude Code cloud images).

## Fine-tuning requests and where to change them

| He says | Change |
|---|---|
| "versi lelaki / perempuan" | rerun `produce.sh` with another voice (female `af_heart`, `af_bella`, `bf_emma`; male `am_michael`, `am_fenrir`, `bm_lewis`) |
| "laju sangat / slow sangat" | `speed` in `produce.sh`'s tts call (0.9-1.1) or per line `"speed"` in `lines.json`; scene gaps in `CAPS` |
| "bass kuat/kurang", "muzik perlahan" | `volume=0.58` in the mix; instrument gains in `music.py` |
| "pecah lagi" | check he sent it as a WhatsApp *Document*, FB "Upload HD"; raise CRF quality (lower number) in `render.js` |
| "buang watermark/logo" | `#wm` / `#logo` in the page |
