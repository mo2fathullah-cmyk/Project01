# Site sections: what each part does and what to edit

Applies to `templates/site.html` (ICPC). The banner variant (IConGETech) has the same Submission tab and
committee/organiser blocks, with its own colours and the user's banner/poster as the headline.

## Head (SEO): edit for every conference
- `<title>`: "<Full name> (<SHORT YEAR>) | UniMAP", e.g. "1st International Conference on Psychology & Counselling (ICPC 2027) | UniMAP".
- `meta description` (about 150–160 characters), `robots` = `index, follow, max-image-preview:large`, `canonical` = the Netlify URL.
- Open Graph and Twitter tags: `og:image` = `https://<site>/og-image.jpg` (1200×630, render `templates/extras/og.html`, save as JPG q88).
- JSON-LD `Event`: name, dates (ISO), BITEC/venue, organiser, offer (price, currency, form URL).
- No bot-blocking and no prerender settings. Put `robots.txt` (Allow all + Sitemap line) and `sitemap.xml` next to `index.html`.
- Scope list, categories and form links are also in static HTML, not only rendered by JS, so crawlers see them.

## Overview tab
- About text, three stats, important dates, fee card, publication card (wording exactly as on the poster).
- `.ethline`: one line on double-blind review + Turnitin, with "Read the ethics policy →" (`goEthics()` opens and scrolls to `details#ethics`).
- `.orgs`: two cards, "Organised by" (UniMAP logo + organiser name) and "Co-organised by" (`.co` grid of logos + full names; 4 columns, 2×2 on phones).

## Conference scope tab
- `SCOPE` and `CATS` arrays in the script plus the matching static HTML lists. Keep the categories he gives (do not invent).

## Speakers tab
- Keynote order as he states it. Photos 800×1000 WebP (`scripts/speaker_photo.py`). Talk title + abstract copied exactly.

## Committee Members tab (only with names he gives)
- `.ogs` organiser cards (same as Overview).
- **Advisory Board**: `ul.cms.iab`, each `li.cm.card` with a flag `<svg class="cf"><use href="#flag-my"/></svg>` (flags are symbols in the SVG sprite: `#flag-my`, `#flag-id`, `#flag-th`… add a symbol for a new country).
- **Organising Committee**: `.chairs` / `.chair` (e.g. Chairman).
- **Technical Committee**: `ul.cms.tc.card`, names only, **no flags** (his rule).
- Section headings `.st` show the member count.

## Submission & payment tab: "Four steps to <SHORT YEAR>"
Road tiles at the top (`ol.road`, each calls `toStep('s1'..'s4')`), then four `.step` cards:
1. **#s1 Prepare your paper**: `ul.chk` checklist (5 short lines: length, template/page size/font, abstract + keywords,
   citation style, originality/similarity), **Download template** button (`href="<SHORT>2027-Paper-Template.docx" download`),
   and `details.more-d` "Read the full … guidelines" with `ol.gl` (Language & Originality, Thematic Focus, Eligible
   Categories, Length & Formatting, Abstract & Keywords, Referencing Style, Quality Screening).
2. **#s2 Submit & register**: deadline sentence, form button (`.form-link`, href set from `FORM_URL`) + `.qrbox` QR.
3. **#s3 Review & result**: one sentence (double-blind, notification timing) + `details.more-d#ethics` with three `.ei`
   blocks: Double-Blind Peer Review, Originality & Plagiarism Screening, Publication Pathways (exact publication wording).
4. **#s4 Pay & upload proof**: fees, `dl.kv` bank details with COPY buttons, and `.upl` box with the proof-of-payment form
   button + QR (`img/qr-payment.svg`). **Leave the `.upl` box out if there is no proof form yet** (IConGETech had none).

Rules he set for this page: clear and not overloaded; checklist first, long text collapsed; the same official form is used
for submission and registration; publication wording must match the poster.

## Footer
- Quick links: scope, submission, committee members, peer-review & ethics policy, paper template (.docx), upload proof of
  payment (only if it exists), submit now.
- `.f-orgs`: organiser and co-organiser logos **centred**, each institution name on its **own line** (`<p>` per name).

## Script (EDIT HERE block)
- `FORM_URL`, `CONFERENCE_START` (venue time zone, for the countdown).
- `window.go(id)` hash routing for tabs, `window.toStep(id)`, `window.goEthics()`.
- `img[data-logo]` copies its `src` from the hidden `#logoStore` (`<img id="lg-x">`), so each logo is embedded once.
