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
