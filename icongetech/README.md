# IConGETech 2027 — Conference Website

International Conference on Green Engineering & Technology
27 – 29 July 2027 · Ho Chi Minh City University of Technology (HCMUT), Ho Chi Minh City, Vietnam

(Moved from Bangkok in January 2027: IConGETech now runs on its own in Vietnam. See "Vietnam edition" below.)

Status: **live on Netlify** (deployed manually with Netlify Drop, December 2026).

## Files

| File | What it is |
|---|---|
| `site.html` | Source page. **Edit this file**, not `index.html`. Images are placeholders (`__BANNER__`, `__POSTER__`, `__LOGO__`). |
| `build.py` | Builds `index.html` from `site.html`, inlining the images as base64. |
| `index.html` | Built, self-contained page (about 340 KB). Upload this to Netlify, or paste it into Google Sites as embed code. |
| `img/banner.webp` | Landscape banner poster (landing headline), 1600 × 544. |
| `img/poster.webp` | Portrait call-for-papers poster, 720 × 1040. |
| `img/cegeogtech.webp` | CEGeoGTech logo, transparent background. |

## Update and redeploy

```bash
python3 icongetech/build.py
```

Then on Netlify: site → **Deploys** → drag a folder that contains only the new `index.html`.

Links and dates you may need to change are in the `EDIT HERE` block at the top of the script in `site.html`:
`FORM_URL`, `TEMPLATE_URL`, `CONFERENCE_START`.

## Content rules (agreed with the organiser)

- **The poster is the source of truth.** If the website and the poster disagree, follow the poster and remove the conflicting text.
- English only.
- Organised by UniMAP through CEGeoGTech, together with HCMUT and WIIPA. Supporting partner: TUIASI (Romania). No Thai organisers or partners.
- Do not show an email or phone placeholder ("to be announced"); show contact details only when they are real (website: https://icongetech.netlify.app; the email was removed from the site and poster in Jan 2027 at the organiser's request).
- No "Modes: physical or online" tile; keep "Online / Physical" only where the poster states it (local and international fees).
- No committee section and no fee perks (kit, meals, certificate) unless the organiser supplies them.
- No slogan above the About section.

## Current content (from the poster)

- **Form (submit now / registration):** https://docs.google.com/forms/d/e/1FAIpQLScf-J-4Mi7XmTpAdOP4rVTeYyuB5XF13XrFImofBxS_fPZQqQ/viewform (decoded from the poster QR code)
- **Dates:** paper submission 15 July 2027 · notification within two weeks of submission · registration & final payment 22 July 2027 · conference 27 – 29 July 2027 (no camera-ready deadline)
- **Fees:** UniMAP staff / student RM 1,000 / USD 300 · local participant (online / physical) RM 1,000 · international participant (online / physical) USD 300
- **Payment:** Koperasi UniMAP Perlis (kounimap) Berhad · Bank Islam Malaysia Berhad · 09010010062696 · SWIFT BIMBMYKL
- **Publication:** all accepted papers will be published in Scopus indexed proceedings / journals
- **Topics:** 11, listed in `TOPICS` in `site.html`

## Still to do

- Paper template link (`TEMPLATE_URL`), currently shown as "to be announced".
- Keynote and invited speakers, currently "will be announced soon".
- The site address is https://icongetech.netlify.app (not icongetech.unimap.edu.my).


## Update: speakers and floating button (Dec 2026)
- Speakers tab now lists 3 keynote and 3 invited speakers (from the Word file "key note dan INVITED SPEAKER bangkok 2027"):
  photo, name, affiliation, country, talk title, and a "Read abstract" toggle (`<details>`). Photos are in `img/speakers/` (ks1–ks3, is1–is3, 400x500 WebP).
- Keynote 2 name shown as "Prof. Dr. Abdellah El-Hadj" (the Word file repeats "Abdellah"; the user confirmed the fix).
- Invited speaker 3 photo was supplied separately by the user and cropped to a portrait.
- Each speaker photo has a flag pill at top-right (flag + country name of the institution). Flags are inline SVG symbols (`#flag-ro`, `#flag-dz`, `#flag-my`, `#flag-th`, `#flag-id`), not emoji, so they render on Windows too.
- Overview tab: a speakers strip at the top (before About the conference), using slim arch-shaped portrait frames (gold = keynote, green = invited) with a small flag under each. It links to the Speakers tab. Photos are copied by JS from the Speakers tab images (`#sp-ks1` etc.), so they are not stored twice.
- Floating SUBMIT NOW button at bottom-left on every tab (the Netlify badge covers bottom-right).
- Netlify zip: `icongetech-netlify.zip` (folder `icongetech-site/index.html`).


## Update: Committee Members tab and organisers (Dec 2026)
- Source: the Word file "Technical Comittees" plus the user's organiser list. This replaces the earlier "no committee section" rule, because the user asked for this tab.
- New tab **Committee Members** (after Speakers), containing:
  - Organized By / Supporting Partners cards with logos
  - Organising Committee (3)
  - International Advisory Board (7, with flags)
  - Technical Committee (17, no flags, as the user asked)
- Organizers follow the user's list exactly, with no other groups (the Word file's "Co-Organized By" was deleted at the user's request):
  - **Organized By:** UniMAP; Center of Excellence Geopolymer and Green Technology (CEGeoGTech), UniMAP; WIIPA; NRCT (วช.).
  - **Supporting Partners:** TUIASI, Romania (through the Faculty of Materials Science and Engineering); ATIP.
  - The Supporting Partners logos are centred.
- Overview: the "Main organiser" card is replaced by an organiser logo box, and the About paragraph names all organisers.
- Footer: a row of 6 logos and three organiser columns.
- Logos are in `img/orgs/` (embedded once in a hidden `#logoStore` and copied by JS to `img[data-logo]`). The NRCT logo was cropped from the banner because the user's separate NRCT file was not saved; replace it if a better file arrives.
- Name fixes agreed with the user:
  - "Abdellah El-Hadj" is used everywhere.
  - "Prof. Madya" is written as "Assoc. Prof.".
  - "Mr." is dropped.

## Update: Submission tab in four steps (Dec 2026)
- The Submission tab now follows the same four-step layout as ICPC: 01 Prepare, 02 Submit, 03 Review, 04 Camera-ready, register & pay.
- **Step 1:** a checklist, the Download template button (`IConGETech2027-Paper-Template.docx`, the same Springer template as ICPC), and the full guidelines in a collapsible panel.
- **Step 2:** the Google Form button and a QR code (`img/qr-submit.svg`, inlined by `build.py` through `__QR_SUBMIT__`).
- **Step 3:** the peer-review and publication ethics policy in a collapsible panel. Publication is in Scopus indexed proceedings / journals.
- **Step 4:** fees and bank details. No proof-of-payment upload link yet; add it when the form exists.
- Removed the `TEMPLATE_URL` / "to be announced" logic. Added a "Paper template (.docx)" link to the footer.
- The Netlify zip must include `IConGETech2027-Paper-Template.docx` next to `index.html`.

## Vietnam edition (Jan 2027)
- Logo order everywhere: CEGeoGTech, UniMAP, HCMUT, WIIPA, TUIASI. NRCT and ATIP removed.
- Poster: the original hero is kept (`poster-wa/vietnam.py` builds `vn-bg.png` and `vn-flag.png`; `vn-overlay.html` adds the text),
  with a brush-stroke Vietnam flag drawn in code in place of the Thai temple. The body below the hero is redrawn:
  design B (emerald with gold ribbons, Bebas Neue + Roboto Condensed), from `poster-wa/make_bodies.py` -> `vn-body-B.html`.
  Render: `node poster-wa/render_body.js IConGETech2027-poster-B.png vn-body-B.html` (run in `poster-wa/`), then copy it to
  `IConGETech2027-poster.png` and make `img/poster.webp` (800 x 1156).
- Poster has no email and no payment details. Its QR opens https://icongetech.netlify.app (decoded and checked).
- Website: ICPC-style header (blue / white / green) with the brush flag, logo plate and a green info band; email removed.
- `icongetech-netlify.zip` = `icongetech-site/index.html` + `IConGETech2027-Paper-Template.docx`.
