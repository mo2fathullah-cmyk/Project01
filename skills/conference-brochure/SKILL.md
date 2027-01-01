---
name: conference-brochure
description: Build or amend a multi-page A4 conference / delegation brochure (PDF + WhatsApp JPGs) in Dr Fathullah's approved "Global Horizons 2027" look — navy/yellow/crimson, Anton headings, numbered package cards, special-offer strip with a struck-through price, "What is included" tick table, how-to-confirm steps and payment pills — plus a matching fill-friendly Word participation/confirmation form. Use it whenever he asks for a brochure, brosur, risalah, delegation or study-visit package, tentative programme or conference guide page, a "special edition" of an existing brochure for a member group (e.g. MAKUMA, MAPENA, MAPUM), price or package changes on such a brochure, or a borang pengesahan penyertaan in Word, even if he does not name this skill. Also use it to edit a supplied brochure PDF (Canva export) that has no source file.
---

# Conference brochure

Produces a print-ready A4 brochure as **HTML → PDF (clickable) → one JPG per page**, and,
when needed, a **Word form** participants fill in. The approved example is the Global Horizons
2027 – Thailand brochure (3 pages: itinerary, conference guide, delegation packages) in
`assets/example-global-horizons/`.

Talk to Dr Fathullah in casual Bahasa Melayu. Brochure text is English with British spelling;
the form follows the language of the original form (usually Bahasa Melayu).

## Before building

1. **Collect the facts, don't invent them.** Dates, venue, prices per package and room type,
   what each package includes, closing date, payment methods, target groups, conference fee and
   deadlines. If something is missing or the old material disagrees with the new brief, ask
   first ("Apa maklumat yang tak ada, engkau tanyakan aku dulu"). Placeholders go in
   `[BRACKETS]` with `class="ph"` (red) so they cannot slip through.
2. **Decide per page: amend or build.**
   - *Amend* a page he supplied as PDF (no source): raster + erase + overlay
     (`references/design-system.md`, "Amending a supplied page").
   - *Build* a new page: start from `assets/packages-page-template.html` and the components
     in `references/design-system.md`.
3. Read `references/lessons.md` — his past corrections (equal treatment of groups, no invented
   inclusions, non-cheap wording for paper-only, no empty space).

## Build

Work in a project folder, e.g. `<event>/` with `brochure.html`, `src/` (original PDF, page
backgrounds), `borang/` (form builder and .docx).

```bash
S=<skill-dir>/scripts
# supplied pages → backgrounds (300 dpi) and text positions
pdftoppm -r 300 -png original.pdf src/page          # src/page-1.png ... rename to src/page1-bg.png
python3 $S/pdf_text_boxes.py original.pdf 1 "INVITATION"   # pt boxes of text to replace
python3 $S/erase_regions.py src/page1-bg.png 26,24,330,52 400,14,580,56:flat
# render and export
node $S/render_brochure.js brochure.html Brochure.pdf .     # PDF + page1..N.png + fit report
python3 $S/pages_to_jpg.py . Brochure                        # Brochure-page1.jpg ... (PNGs deleted)
```

`brochure.html` holds one `<section class="page pN">` per page (595.28 × 841.89 pt,
`overflow:hidden`, `break-after:page`). Amended pages use the cleaned background plus
`.abs` overlays in pt; built pages use the flex skeleton (top / strip / body / foot).

**Fit check is part of every render.** render_brochure.js prints, per page, `overflow`,
`bodyOverflow` and elements sticking out. All must be 0 / empty before showing anything. Then
look at the JPG (crop to the changed area) — a page can fit and still look wrong (a line
breaking mid-route, a struck price that's hard to read, a gap where text was removed).

## Word form (borang)

Use `scripts/docx_form_kit.py`; the full worked example is
`assets/example-global-horizons/build_form.py` (two A4 pages: title block, summary, Bahagian A
participant details, Bahagian B package choice table with tick boxes, inclusions, paper-only
details, payment method, Bahagian C endorsement with signature/name/date, notes).

Why this way: fields are Word content controls in **fixed-layout tables**, so text never shifts
when someone types ("mesra diisi, tak berganjak"). Tick boxes are real clickable checkboxes, dates
use a date picker. Start from the client's old form as the base .docx to keep page size and
margins. Check with `soffice --headless --convert-to pdf` + `pdftoppm`, and keep it to the page
count of the original. Escape `&` in alias/tag values (the kit's `esc()` does it). Keep the form's
packages, prices, inclusions and payment methods word-for-word consistent with the brochure.

## Deliver

- First a preview: the page JPG(s), cropped to what changed when the change is small. Final
  files only after he says "setuju".
- Regenerate everything together after each change (PDF, all page JPGs, Word form) so no file
  is stale, keep file names stable, commit and push if the project is in a repo.
- Send: the PDF (print/email, links clickable), `-page1..N.jpg` (WhatsApp, send in order),
  and the `.docx` form.

## Files in this skill

- `scripts/render_brochure.js` — HTML → A4 PDF + page PNGs + fit report.
- `scripts/pages_to_jpg.py` — page PNGs → 1240-px JPGs.
- `scripts/pdf_text_boxes.py` — where text sits on a supplied PDF page, in pt.
- `scripts/erase_regions.py` — remove text from a page background (inpaint or flat fill).
- `scripts/docx_form_kit.py` — content-control helpers for the Word form.
- `assets/packages-page-template.html` — the Delegation Packages page with placeholders.
- `assets/example-global-horizons/` — the approved 3-page brochure and its form builder
  (page 1–2 backgrounds live in the project repo under `global-horizons/src/`).
- `references/design-system.md` — tokens, skeleton, components, amend workflow.
- `references/lessons.md` — corrections Dr Fathullah made; read before the first preview.
