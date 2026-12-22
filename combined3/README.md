# Joint poster (IConGLOW was ICSLW): IConGETech 2027 + ICPC 2027 + IConGLOW 2027

Three conferences, same dates (4–5 Feb 2027) and venue (BITEC, Bang Na, Bangkok). Order: IConGETech, ICPC, IConGLOW.

| File | What it is |
|---|---|
| `poster.html` → `combined3-vertical.png` / `-whatsapp.jpg` | Three stacked strips, top to bottom (the organiser chose this over a 3-column version) |
| `whatsapp-broadcast.txt` | Joint WhatsApp broadcast (English) |
| `assets/` | Logos, art, QR codes (`qr-icongetech.svg`, `qr-icpc.svg`, `qr-iconglow.svg`, each to the conference website) |

Rules agreed with the organiser:
- No fees for any of the three conferences, on the poster or in the broadcast. No bank details.
- Each QR goes to that conference's website. All 6 QR codes on both versions decode.
- Content follows each conference's own poster (IConGETech has no theme line; IConGLOW has no email).

Render: `node skills/unimap-conference-kit/scripts/render_poster.js combined3/poster.html combined3/combined3-vertical.png 2`

## Banner version (Dec 2026)
`poster-banners.html` → `combined3-banners.png` / `combined3-banners-whatsapp.jpg` (1600 × 2000).
Three banners in the style of the Google Form headers (`../form-headers/`), each with a QR on the right to its website.
Shared CALL FOR PAPERS header with dates and venue on top. No fees, no deadlines.

## Two-conference banner version (22 Dec 2026)
IConGETech is no longer held in Bangkok at that time, so a two-conference version was made: ICPC 2027 + IConGLOW 2027.
`poster-banners-2.html` → `combined2-banners.png` / `combined2-banners-whatsapp.jpg` (1600 × 1465). One organiser logo strip at the top only; a gold/red/white diagonal slash divides the two banners. Both QR codes decode.
Render: `node skills/unimap-conference-kit/scripts/render_poster.js combined3/poster-banners-2.html combined3/combined2-banners.png 2 1600 1465`
The three-conference files are kept unchanged for reference.
