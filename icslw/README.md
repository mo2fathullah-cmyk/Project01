# IConGLOW 2027: International Conference on Student Living & Well-being

Renamed from IConGLOW (Dec 2026, organiser's decision): acronym IConGLOW (the "on" is set smaller in Bebas Neue, which has no lowercase), no "1st", full name and theme unchanged, site https://iconglow.netlify.app. The folder keeps the old name `icslw/`.

## Facts (confirmed by the user)
- Theme: Beyond Accommodation: Creating Safe, Inclusive and Thriving Student Communities
- Tagline: Better Living. Healthier Students. Stronger Communities.
- 4–5 February 2027, BITEC, Bang Na, Bangkok, Thailand. Physical conference only.
- Organised by: Universiti Malaysia Perlis (UniMAP logo, no department), WIIPA, NRCT. No co-organisers.
- Enquiries email: icareconf@unimap.edu.my (same as ICPC), on the site (step 4 and footer) and the poster footer.
- Fees (USD shown first, RM below): Presenter USD240 / RM1,000; Non-Presenting USD170 / RM700 (*RM for Malaysian participants · USD for international participants). Website only for bank details.
- Full paper only; deadline 15 Jan 2027; notification within 2 weeks. Poster shows no page count; website: 5–8 pages.
- Publication: e-Proceedings. Ethics policy as ICPC.
- Paper submission (since 28 Dec 2026): ScholarFlow portal https://scholarflow-submission.web.app (replaced the Google Form) · Site: https://iconglow.netlify.app
- No speakers, no committee tab, no programme, no enquiry email.
- 3 tracks; 20 scopes on the website.
- Submission guidelines: WEBSITE ONLY (removed from the poster to keep it clean; site states 5–8 pages).
- Paper categories: WEBSITE ONLY, not on the poster. Use the 7 categories from the original proposal (the boss's guideline), unchanged: Full research papers; Conceptual and theoretical papers; Empirical research studies; Case studies and best practices; Institutional policies and professional practices; Innovation and industry-related papers; Academic posters.
- Poster QR = website https://iconglow.netlify.app ("Scan for more info", assets/qr-web.svg). The form QR (assets/qr.svg) is for the website.
- Look: Berry & Sunshine with a touch of red: berry #C2185B / #7A0F3A, navy #1F2A55, sunshine #FFD54F / #F9A825, red #E53935 accents, cream #FFF9F5; Bebas Neue + Barlow Condensed + Plus Jakarta Sans.
  Own identity, not the ICPC layout: IConGLOW 2027 is the headline; full berry hero with sun rings; "doorway" arch with a real Grand Palace Bangkok photo (assets/art-bangkok.webp, cropped from the user's own IConGETech banner) and HOSTED IN BANGKOK; white fact cards over the hero edge; tracks in a row; no categories strip. Text kept large (body 20 px+).

## Poster
- `poster.html` → `node ../skills/unimap-conference-kit/scripts/render_poster.js poster.html IConGLOW2027-poster.png 2`
- `IConGLOW2027-poster-whatsapp.jpg` is the 1414×2000 copy.

## Decisions (Dec 2026, user agreed)
- Abstract 250–300 words (from the proposal), state the track, purpose, methodology, findings, implications.
- Poster says PEER REVIEWED (not double-blind). Ethics: peer review by at least two independent reviewers + Turnitin ≤ 15%.
- Publication wording: "Accepted and registered papers will be published in the e-Proceedings."
- Scope on the website = the proposal's original topics, unchanged (Track 1: 8, Track 2: 9, Track 3: 9 = 26).
- Overview adds the proposal's aim, 8 objectives, Safe/Inclusive/Thriving and Who should attend (12 groups).

## Website (site/)
- `site/site.html` → `python3 ../skills/unimap-conference-kit/scripts/build_site.py site` → `site/index.html`.
- Tabs: Overview, Conference scope, Submission & payment (no speakers, committee, programme or e-mail).
- Submission: https://scholarflow-submission.web.app (button only; the old form QR was removed from Step 2). No proof-of-payment box.
- Hero: own layout (option A): logo plate + CALL FOR PAPERS on top row, arch photo of the Grand Palace with HOSTED IN BANGKOK on the right, white fact cards over the hero edge. The poster sits in Overview (View / Download, file IConGLOW2027-Poster.jpg next to index.html).
- Previews in `preview/`. Zip only after the user approves the preview.
