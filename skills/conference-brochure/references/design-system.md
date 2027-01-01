# Brochure design system (Global Horizons 2027 look)

The look Dr Fathullah approved ("aku suka sungguh design brosur kau ni"). Reuse these tokens
and components so every brochure page feels like the same family. All sizes are in `pt` on an
A4 page (595.28 × 841.89 pt), because the PDF is printed at true A4 and pt keeps the PDF,
the PNG and the JPG identical.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--navy` | `#071B3C` | Top bar, footer, table header, dark chips |
| `--navy2` | `#0B2A5B` | Prices of package 1, big step numbers, bold names in the intro |
| `--yel` | `#FFCF37` | Date strip, number badges, chips on navy, the highlighted word in a title |
| `--crim` | `#B0123F` | Section labels, package 2, the "now" price, emphasis (`<strong>`) |
| `--ink` | `#13213F` | Body text |
| `--mut` | `#55617A` | Secondary text (sub-labels, baggage note) |
| `--line` | `#D9DEE8` | Card and table borders |
| `--cream` | `#FFFDF6` | Page background |
| tick / cross | `#13853F` / `#C3203F` | ✓ and ✗ in the comparison table |

Fonts: **Impact → Anton** (Google Fonts) for display words and numbers, **Arial → Liberation
Sans** for everything else. Load Google Fonts with `display=block` and wait for
`document.fonts.ready` before rendering (render_brochure.js does this).

## Page skeleton (flex column, header and footer never shrink)

```
.page.pX  (595.28 × 841.89 pt, overflow hidden)
├── .top    navy, 72 pt: H1 "WORD <em>WORD</em>" left (33 pt Anton, em in yellow);
│           right block: programme name + optional .ex line (exclusive offer for …)
├── .strip  yellow, 43 pt: dates left, city right (17.6 pt Anton, navy)
├── .body   flex:1, padding 13pt 28.4pt 10pt — the content
└── .foot   navy, 63 pt: two short lines left, "03 / 03" page number right (yellow Anton)
```
`.top, .strip, .foot {flex-shrink:0}` — without it, extra content squashes the header and
footer instead of showing an overflow you can see and fix.

## Components (in `assets/packages-page-template.html`)

- **Section label** `.sec` — 10.3 pt bold, letter-spacing .18em, crimson, caps.
- **Package cards** `.pk > .card.fb / .card.go` — two columns; coloured header (navy or
  crimson gradient) with a yellow number badge `.no`, Anton name and a yellow chip
  ("WITH RETURN FLIGHT"); rows `.rw` with label + small sub-label left, big Anton price right
  (`<sup>RM</sup>` small).
- **Special-offer strip** `.po` — full width, pale yellow with gold border; left: navy number
  badge, Anton name, navy chip, one or two lines of text; right panel: red tab "SPECIAL RATE",
  struck old price `.was` (red rotated line through it) and big new price `.now` with "PER PAPER".
- **Comparison table** `table.cmp` — navy header with numbered badges `.hn` above each
  package name; zebra rows; ✓/✗ centred; the last row (the item only some packages include)
  highlighted `#FFF8E1`. Use a `<colgroup>` (e.g. 61/13/13/13 %) so columns never jump.
- **Note** `.note` — one line, bold crimson lead-in ("Ground Only: …").
- **Steps** `.how > .st` ×3 — white cards with a yellow left border, big Anton "01/02/03".
- **Payment pills** `.pay` — dashed gold box, crimson label, white rounded pills.

## Amending a supplied page (raster + erase + overlay)

When the client gives a finished PDF (often from Canva) with no source file:
1. `pdftoppm -r 300 -png -f N -l N original.pdf src/pageN` → page background.
2. `scripts/pdf_text_boxes.py original.pdf N "words"` → exact pt box, font size, colour hint.
3. `scripts/erase_regions.py src/pageN-bg.png x0,y0,x1,y1[:flat]` → remove the old text
   (`flat` for plain colour bars, inpaint for gradients/photos).
4. In the HTML, `.pN{background-image:url(src/pageN-bg.png)}` and place new text with
   `.abs{position:absolute}` at the measured `left/top` in pt, matching size, weight, colour
   and letter-spacing. Measure the overlay in the browser (getBoundingClientRect × 0.75 = pt)
   and compare with the original box.
5. Replace text **inside the same box**; if the new text is shorter, centre or re-balance it so no
   empty gap is left (e.g. a header that lost its second line gets its first line re-centred).
6. Links on a raster page: add transparent `<a class="hot">` boxes over buttons, QR codes and
   emails so the PDF stays clickable.

Matching fonts: Segoe UI Bold headings → Noto Sans 700 at about 96 % of the measured size;
Arial → Liberation Sans. Check side by side with a neighbouring original line.
