# Global Horizons 2027 – Thailand (MAPENA · MAPUM · MAKUMA edition)

Special edition of the Global Horizons delegation poster and participation form for members of
MAKUMA (Majlis Kaunseling Universiti Awam Malaysia), MAPENA and MAPUM. Made 29 Dec 2026.

## Poster (3 pages, A4)
- `poster.html` → `node render.js` → `Global-Horizons-2027-MAKUMA-MAPENA-MAPUM.pdf` + `Global-Horizons-2027-page1..3.jpg`.
- Pages 1–2 are the original PDF (`src/original-Global-Horizons-2027_Tentative.pdf`) rasterised at 300 dpi
  (`src/page1-bg.png`, `src/page2-bg.png`) with text changed by inpainting + HTML overlay:
  - p1: 4 Feb visit changed from Mahidol University to Kasem Bundit University (heading re-typed in Noto Sans Bold, close to the original Segoe UI). Label: "SPECIAL INVITATION FOR MEMBERS OF / MAPENA · MAPUM · MAKUMA"; page numbers 01/03, 02/03.
  - p2 header: "MAPENA · MAPUM · MAKUMA"; registration-fee line replaced by
    "Conference fee: included in every delegation package • Paper only: RM500 per paper (page 03)".
  - p2 keeps clickable links (both websites, both QR areas, icareconf email) in the PDF.
- Page 3 (new): Delegation packages, per person.
  - Packages are numbered 1 Full Board, 2 Ground Only, 3 Paper Only (same numbers in the form).
  - Full Board (with return flight): twin RM3,500, single RM3,900.
  - Ground Only (without flight and baggage). No travel insurance in any package: twin RM2,250, single RM2,650.
  - Paper Only (publication without attending): RM700 (Non-Presenting Malaysian rate) struck through → RM500 per paper (special rate, user's request).
  - Included table with columns 1 Full Board, 2 Ground Only, 3 Paper Only (rows: MAS flight, hotel, meals, bus, conference fee worth RM1,000, publication in proceedings & book chapter = all three packages; no baggage or insurance rows), Ground Only arrival note, how to confirm (form, passport copy, by 5 Jan 2027), payment methods.
- No organiser line on the poster (user: "kami sendiri anjur").

## Participation form (Word)
- `borang/build_borang.py` → `borang/Borang_Pengesahan_Penyertaan_Global_Horizons_Bangkok_2027-v3.docx`.
- Fill-friendly: every answer is a Word content control inside a fixed-layout table cell; tick boxes are clickable
  check-box controls; dates use a date picker. Typing does not move other text.
- Membership: MAKUMA / MAPENA / MAPUM / other. Status: attend / paper only / cannot attend.
- Package table: 4 packages + Hantar Kertas Sahaja RM500 per paper; paper-only conference (ICPC / IConGLOW) and number of papers;
  room-mate name for twin sharing; payment method.
- Added field: international passport number (passport copy is required).

## Saved as a skill
The design and workflow are saved as the `conference-brochure` skill: `skills/conference-brochure/`
(packaged as `skills/conference-brochure.skill`). `Global-Horizons-2027-project.zip` is a full
archive of this folder (sources, backgrounds, PDF, JPGs, Word form).
