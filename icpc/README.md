# ICPC 2027: 1st International Conference on Psychology & Counselling

Organised by Pusat Kaunseling, Universiti Malaysia Perlis. 4–5 Feb 2027, BITEC, Bang Na, Bangkok.

## Poster
- `poster.html` is the source (1414x2000, brand: navy/blue/yellow, Anton/Oswald/Poppins).
- `ICPC2027-poster.png` is the render (2828x4000, rendered at deviceScaleFactor 2 after `document.fonts.ready`).
- Poster QR: `assets/qr-web.svg` → https://icpcconference.netlify.app ("SCAN TO SUBMIT & INFO"), since 28 Dec 2026. The old `assets/qr.svg` (Google Form) is no longer used.
- Paper submission (since 28 Dec 2026): ScholarFlow portal https://scholarflow-submission.web.app, replacing the Google Form.
- Rebuilt from the earlier ISPC 2027 poster: "Symposium" was changed to "Conference", ISPC to ICPC, and the venue to BITEC, Bang Na.

## Fixed details
- Fees: Presenter USD240 / RM1,000 (attend and present); Non-Presenting USD170 / RM700 (paper published, no attendance). *RM for Malaysian participants · USD for international participants.
- Full paper deadline: 15 Jan 2027. Acceptance within 2 weeks.
- Publication: Conference Proceedings (no indexing claimed) + Book Chapter (with ISBN).
- Keynote speakers: 1) Prof. Dr. Huzili bin Hussin (Universiti Malaysia Kelantan, UMK, Malaysia); 2) Dr. Ninik Setiyowati, S.Psi., M.Psi., Psikolog (Universitas Negeri Malang, Indonesia). Photos upscaled 4x (Real-ESRGAN ONNX, tiled) and background replaced with ICPC brand-blue gradient (rembg isnet-general-use); ks1.webp = Ninik, ks2.webp = Huzili. Site has a Speakers tab + arch strip on Overview (same concept as IConGETech).
- Enquiries: icareconf@unimap.edu.my

## Website (Netlify)
- Source: `site/site.html`. Edit this file, not `index.html`.
- Build: `python3 site/build.py` inlines `site/img/poster.webp`, `site/img/logo-unimap.webp` and `assets/qr.svg` into `site/index.html`, a single self-contained file of about 280 KB.
- Deploy: drag a folder that contains only `index.html` onto Netlify (Deploys → drag and drop), or zip it.
- EDIT HERE block in the script: `FORM_URL` (submission and registration form, the same as the QR) and `CONFERENCE_START` (countdown).
- Tabs: Overview, Conference scope, Submission & payment. A floating SUBMIT NOW button is always visible, bottom-left (the Netlify badge covers bottom-right).
- Payment details appear on the website only, not on the poster. They are the same as IConGETech: Koperasi UniMAP Perlis (kounimap) Berhad, Bank Islam Malaysia Berhad, 09010010062696, SWIFT BIMBMYKL.
- When the poster changes: re-render `ICPC2027-poster.png`, regenerate `site/img/poster.webp` (800x1131 WebP q80), then rebuild.

## Reusable skill
The whole workflow (poster template, site template, build/render/QR/test/zip scripts, content rules) is saved as the
`unimap-conference-kit` skill in `skills/unimap-conference-kit/` (packaged: `skills/unimap-conference-kit.skill`).

## Update (Dec 2026): ethics policy, committee, organisers, SEO
- Organiser name is now **Counselling Centre, Universiti Malaysia Perlis (UniMAP), Malaysia** (British spelling), on the site, the ICPC poster and the joint poster.
- **Co-organised by:** CEGeoGTech (UniMAP), WIIPA, NRCT (วช.), ATIP. Logos in `site/img/orgs/` (site) and `assets/` (poster). TUIASI (Romania) is not included.
- New **Committee Members** tab: Advisory Board (3, with flags), Organising Committee (Chairman), Technical Committee (13, no flags). Titles standardised (Assoc. Prof., Ir., Dr.; "Mr." dropped).
- **Peer-Review & Publication Ethics Policy:** full card in Submission & payment (`#ethics`), one-line summary + link on Overview, footer quick link. Submission text now says conference proceedings **or** book chapter, matching the policy.
- Dr. Ninik's talk: "Leading Minds in a Digital Campus: A Systematic Review of Digital Leadership and Lecturers' Psychological Wellbeing" (new abstract).
- `<head>`: title "1st International Conference on Psychology & Counselling (ICPC 2027) | UniMAP", meta description, robots index/follow, canonical, Open Graph + Twitter card (`og-image.jpg`, 1200x630, source `site/og/og.html`), JSON-LD Event.
- Crawlable without JavaScript: scope list, paper categories and form links are now static HTML. `robots.txt` (allow all) and `sitemap.xml` ship with the site.
- Netlify zip now holds 4 files: `index.html`, `og-image.jpg`, `robots.txt`, `sitemap.xml`.

## Update (Dec 2026): proceedings submission guidelines + template
- Submission tab card is now **Conference Proceedings Submission Guidelines** (7 items: language & originality, thematic focus, eligible categories, 5–7 pages Crown Quarto 189 × 246 mm 10 pt TNR single-spaced, abstract 150–250 words + 3–5 keywords separated by ·, numbered citations [1], quality screening < 15% excl. references). Old rules (6–10 pages, A4, 12 pt, 1.5 spacing, APA 7th) removed from the site and the poster.
- Paper categories: the 7 categories stay (Conference scope tab); the guideline says "e.g." for the 4 it names.
- Template download: `site/ICPC2027-Paper-Template.docx` is the user's Springer template (originally "Mine Water and the Environment", A4, author-year references, 4–6 keywords). Kept as-is at the user's request; it does not match the Crown Quarto / numbered-citation rules.
- Netlify zip now has 5 files: index.html, og-image.jpg, robots.txt, sitemap.xml, ICPC2027-Paper-Template.docx.

## Update (Dec 2026): Submission tab simplified + proof of payment
- Submission tab is now "Four steps to ICPC 2027": a 4-tile roadmap (Prepare · Submit · Review · Pay) linking to 4 step cards.
  01 Prepare: 5-point checklist + Download template; the full 7-point proceedings guidelines sit in a collapsible "Read the full proceedings guidelines".
  02 Submit & register: button only → https://scholarflow-submission.web.app (no QR).
  03 Review & result: one sentence + collapsible ethics policy (`#ethics`, opened by `goEthics()` from Overview and footer).
  04 Pay & upload proof: fee, bank details, then "Then upload your proof of payment" box with a "Go to submission portal" button (proof is uploaded in the ScholarFlow portal since 28 Dec 2026; the old payment Google Form and its QR were removed). Payment details stay off the poster.
- `build.py` `{{inline:...}}` now picks the MIME type from the file extension (svg/png/jpg/webp).
