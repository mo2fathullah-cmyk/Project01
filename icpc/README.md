# ICPC 2027: 1st International Conference on Psychology & Counselling

Organised by Pusat Kaunseling, Universiti Malaysia Perlis. 4–5 Feb 2027, BITEC, Bang Na, Bangkok.

## Poster
- `poster.html` is the source (1414x2000, brand: navy/blue/yellow, Anton/Oswald/Poppins).
- `ICPC2027-poster.png` is the render (2828x4000, rendered at deviceScaleFactor 2 after `document.fonts.ready`).
- `assets/qr.svg` links to https://forms.gle/paxA6Nt3BAkY11eG9 (generated with segno).
- Rebuilt from the earlier ISPC 2027 poster: "Symposium" was changed to "Conference", ISPC to ICPC, and the venue to BITEC, Bang Na.

## Fixed details
- Fee: RM550 / USD135, one fixed fee for all participants (*USD indicative).
- Full paper deadline: 15 Jan 2027. Acceptance within 2 weeks.
- Publication: Peer-Reviewed Journal (indexed in Google Scholar, Crossref, RePEc) + Book Chapter (with ISBN).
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
- **Peer-Review & Publication Ethics Policy:** full card in Submission & payment (`#ethics`), one-line summary + link on Overview, footer quick link. Submission text now says journal **or** book chapter, matching the policy.
- Dr. Ninik's talk: "Leading Minds in a Digital Campus: A Systematic Review of Digital Leadership and Lecturers' Psychological Wellbeing" (new abstract).
- `<head>`: title "1st International Conference on Psychology & Counselling (ICPC 2027) | UniMAP", meta description, robots index/follow, canonical, Open Graph + Twitter card (`og-image.jpg`, 1200x630, source `site/og/og.html`), JSON-LD Event.
- Crawlable without JavaScript: scope list, paper categories and form links are now static HTML. `robots.txt` (allow all) and `sitemap.xml` ship with the site.
- Netlify zip now holds 4 files: `index.html`, `og-image.jpg`, `robots.txt`, `sitemap.xml`.
