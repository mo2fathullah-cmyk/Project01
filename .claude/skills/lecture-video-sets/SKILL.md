---
name: lecture-video-sets
description: Make a full week of landscape (1280x720) lecture video sets for Dr Fathullah (UniMAP, MMJ46102 Design for Sustainability and other courses) in his own cloned voice, upload them to YouTube, and build the matching PowerPoint lecture deck with QR/YouTube links per set plus a practice section (tutorial questions and practice problems with answers). Use whenever he asks for "video mengajar", "video set week N", "slide macam week sebelum", a lecture deck with YouTube links, or to continue the W6/W8/W9 series, even if he does not name this skill.
---

# Lecture video sets + matching slide deck (Dr Fathullah, UniMAP)

This is the workflow that produced Week 6 (Energy Efficiency), Week 8 (Circular Economy) and Week 9
(Prototyping & Wastewater) of MMJ46102. One week = about 5 sets of 4–6 min each, landscape 1280×720,
narrated in his cloned voice, uploaded unlisted to YouTube, then one PPTX deck that follows the same flow.

## Talking to him (standing preferences)

- Reply in **casual Malay** ("bro", short sentences). He does not read code: describe results, send files.
- **Video language: simple English** (CEFR ~B1) for Malaysian students. No self-introduction.
- **Voice: his own cloned voice, always** (Chatterbox, reference WAV in the `video-explainer-lecture`
  skill `assets/drfath_ref_15s.wav`, copied to `<series>/source/`). Never use his voice for anything else.
- **You cannot hear audio.** After every video, say so and ask him to check with earphones.
  Report Whisper mismatches (e.g. "Effluent" heard as "Affluent") so he knows where to listen.
- **One set at a time** ("Jangan jalan serentak"): finish, verify, send, then the next.
- Deliver every MP4/PPTX/PDF with **SendUserFile**. Commit and push after every step
  (`git add -f` for final MP4s; a Stop hook refuses untracked files).
- No paid services. Keep his email and personal details out of any external request.
- Never use the female-student photo in any slide or video.

## Phase 1 · Plan the week (wait for approval)

1. Read the notes (DOCX/PPTX) and list every table, figure, equation, worked example, case and number.
2. Write `<series>/MASTERPLAN.md`: table `Set | Title | Hook | Main content (notes §) | Example/case | Pause & Try | ≈Min | Status`.
   Rules: ~5 sets per week, ~4.8 min each, one Pause & Try per set, each set opens with a short recap,
   misconceptions get their own beat, worked examples split into steps, the last set is an integrated case.
3. Propose a **theme colour** for the week (each week a new energetic colour; every set in a week keeps it).
4. Apply the **SULIT rules** (`references/sulit-and-practice.md`) before writing any number.

## Phase 2 · Build and produce one set

Full detail: `references/video-pipeline.md`. Spec format and all 12 scene types: `references/spec-reference.md`.

1. New series: `mkdir <series>/{shared,source,final,slides}`; copy `scripts/engine/*` to `<series>/shared/`,
   figures to `<series>/shared/img/`, `assets/music/*.mp3` and his reference WAV to `<series>/source/`.
2. New set: `mkdir <series>/setNN`, copy `assets/set_index.html` to `setNN/index.html` (edit the `<title>`),
   write `setNN/spec.js` (start from `assets/spec_example_W9-5.js`): `lines` (voice + caption) and `scenes`.
3. Stills check before any voice work:
   `PAGE_W=1920 PAGE_H=1080 OUT_W=1920 SCALE=1 node shared/render.js setNN/index.html stills <dir> 5,20,45,...`
   Tile them into a contact sheet and look for overlaps, wrapped headings, text hidden behind shapes.
4. Voice + full production (background, ~25–40 min):
   `bash shared/tts_queue.sh setNN && bash shared/produce_when_ready.sh setNN "<W#-XX_SetN_Title-Slug>"`
5. Verify: ffprobe (1280×720 h264 + aac), `ebur128` ≈ −14.6 LUFS, read `CHECK` lines in
   `setNN/audio/whisper_check.txt`, frame sheet (`ffmpeg -vf "fps=1/22,scale=426:-1,tile=4x3"`).
6. Fix a visual bug without re-voicing: edit spec.js, then render only with the existing mix:
   `PAGE_W=1920 PAGE_H=1080 OUT_W=1280 node shared/render.js setNN/index.html video setNN/setNN_1280x720.mp4 4 setNN/audio/mix.wav`
   and copy to `final/`.

## Phase 3 · Publish

`references/youtube.md`: unlisted, category 27, title `Week N - Part 0n: <topic>`, add to the week's own
playlist, record every link in `<series>/PUBLISHED.md` and the MASTERPLAN status column.
Ask before uploading unless he has said "upload terus automatik" for that series.
YouTube's daily quota often blocks playlist inserts while uploads still work: mark the row
"(playlist add pending: YouTube daily quota)" and retry the next day (a scheduled task works well).

## Phase 4 · Lecture deck (PPTX + PDF)

`references/slide-deck.md`. Copy `scripts/deck/build_deck_template.py` to `<series>/slides/build_wN_deck.py`,
change the week number, PLAYLIST and the `vid()` regex, then rewrite the content block to follow the
videos: opening (cover, learning outcomes, lecture map) → per set: divider with QR + YouTube link →
content slides → Pause & Try → answer → week summary → Practice section (command words, 6–7 questions,
each followed by an answer slide) → closing slide with the playlist QR.
Template: `assets/deck_template.pptx` (the W6 deck: its layouts, fonts, colours and logo).
Validate, convert to PDF, render a 3×3 contact sheet and fix every wrapped title (keep titles ≤ ~45 characters).

## Phase 5 · Report

Short Malay summary: what was made, durations, links, what is pending (playlist quota), the earphone
reminder, and the Whisper words to listen for.

## Records kept per series

`MASTERPLAN.md` (plan + status), `PUBLISHED.md` (links), `final/` (approved MP4s, force-added),
`slides/` (deck builder + PPTX + PDF). Past series and their links: `references/series-log.md`.
