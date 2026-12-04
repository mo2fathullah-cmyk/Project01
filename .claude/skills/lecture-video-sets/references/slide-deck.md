# Lecture deck (PPTX + PDF) matched to the video sets

Built with python-pptx from `assets/deck_template.pptx` (the finished Week 6 deck): its layouts
**COVER**, **CONTENT** and **DARK**, fonts, colours, UniMAP logo and footer. Slide size 13.333 × 7.5 in.
The builder keeps only the template's cover (re-texted) and drops the other original slides.
Real builders: `videos/w89-circular-lecture/slides/build_w8_deck.py` and `build_w9_deck.py`
(the W9 one is copied here as `scripts/deck/build_deck_template.py`).

## Make a new week's deck

1. Copy `scripts/deck/build_deck_template.py` to `<series>/slides/build_wN_deck.py`.
2. Change: header comment, `PLAYLIST`, the `vid()` regex (`^\| WN-{n} \|`), the footer replacement
   (`'Week 6' → 'Week N'`), the cover texts, `prs.core_properties.title`, and the `dur()` file glob.
3. Rewrite everything between `# ==== OPENING` and `# ==== order + sections` for the new week.
4. Build:
   ```bash
   python3 build_wN_deck.py <skill>/assets/deck_template.pptx ../shared/img ../PUBLISHED.md WN_<Topic>_Video_Sets.pptx
   ```
   It prints the slide count, which sets have links (missing ones fall back to the playlist QR, labelled pending)
   and the durations read from `final/`.

## Helpers in the builder

```python
new(layout, kicker, title)                      # 'CONTENT' (light) or 'DARK'
card(s,x,y,w,h,fill,line=BORDER,shadow=True,shape='round'|'rect'|'oval'|'chev'|'arrow'|'pent')
tb(s,x,y,w,h,paras,size=16,color=INK,bold=False,align='l',anchor='t',spacing=4)
#    paras = 'text' or [[(text,{'b','c','s','i','link'}), ...], ...]   one inner list per paragraph
num(s,x,y,d,label,fill=GREEN,color=WHITE,size=16)          # numbered circle
pic(s,name,x,y,w,h,frame=None)                              # image from img_dir, or a PNG path (qr_png)
rows(s,x,y,w,items,gap=0.72,d=0.52,size=16,fill=GREEN)      # numbered rows
box(s,x,y,w,h,head,body,fill=GT,hc=DKGREEN,size=14,hsize=16)
tbl(s,x,y,widths,data,rowh=0.5,size=13,hdr=NAVY)           # first row = header; a cell may be a run list
line(...), arrow(...), pill(...), notes(s,text)             # notes = speaker notes
divider(n,title,url,dur,key,items,pending=False)            # video divider: QR + youtu.be link + duration
think(title, question_paras, badge, kicker, image=None)     # dark question slide (Pause & Try / practice)
answer(n,title,kicker=None)                                 # light answer slide
B = lambda t: (t, {'b': True})
```
Colours: NAVY, INK, GREEN, DKGREEN, YELLOW, RED, BLUE, GREY, GOLD, TEAL, DKRED, WHITE and tints GT, BT, LT, YT, RT, TT.

## Flow of the deck (W8 59 slides, W9 57 slides)

1. Opening: cover (week, title, sections, one figure, tagline), learning outcomes (verb + Bloom level + CO),
   lecture map (5 sets + Practice, each with its video length).
2. Per set: **divider** (VIDEO LECTURE · SET n OF 5, "In this set" bullets, KEY IDEA, QR + link + duration),
   4–7 content slides that follow the video (tables from the notes, figures, case study, common mistake),
   the set's Pause & Try (`think`) and its answer slide.
3. Week summary (points + exit ticket + next week).
4. Practice: section divider, command-words slide, then each question slide followed by its answer slide.
   Labels: "Tutorial Question 9.x" (explain/compare/evaluate/recommend) and "Practice Problem 9.x"
   (calculate) with marks in brackets, e.g. `(8 marks)`. Answers show the marking split in the notes.
5. Closing slide with the playlist QR.
6. Sections (p14:sectionLst) named after the sets so PowerPoint shows them in the slide sorter.

## QA (every build)

```bash
SK=<pptx skill dir>/scripts
python3 $SK/office/validate.py WN.pptx --original <template.pptx>
python3 $SK/office/soffice.py --headless --convert-to pdf WN.pptx
pdftoppm -r 55 -png WN.pdf qa/p      # then tile 9 pages per sheet with PIL and look at every sheet
```
Look for: titles wrapping onto content (keep ≤ ~45 characters), table rows running into the box below,
text overflowing cards. Then run the SULIT scan (`sulit-and-practice.md`). Commit builder + PPTX + PDF,
SendUserFile the PPTX and PDF. When a missing video link is published later, rebuild and resend.
