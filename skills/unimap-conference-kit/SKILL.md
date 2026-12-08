---
name: unimap-conference-kit
description: Build a conference call-for-papers poster (PNG) and a matching one-file conference website for Netlify or a Google Sites embed, from the ICPC 2027 and IConGETech 2027 projects of Dr Fathullah (UniMAP). Use it whenever he asks for a conference, symposium, seminar or colloquium poster, a "call for papers", a conference landing page or website, Netlify code, a Google Sites embed for an event, or to rename, update or re-skin an existing conference (ICPC, IConGETech or a new one), even if he does not name this skill. It covers the poster, the site with tabs and a floating SUBMIT NOW button, payment details, mobile testing, the Netlify zip and his content rules.
---

# UniMAP conference kit: poster + Netlify website

This skill comes from two finished projects the user liked a lot: **ICPC 2027** (Pusat Kaunseling, UniMAP) and **IConGETech 2027** (CEGeoGTech, UniMAP). The templates here are the ICPC files as they were delivered. Start from them rather than from scratch: the layout, spacing and mobile fixes took several review rounds to get right.

Talk to the user in Bahasa Melayu (casual is fine). Write all conference content (poster and website) in **English** unless he asks otherwise.

## How the user likes to work
- **One step at a time.** Poster first, then the website. Show each result, then ask before moving on.
- **Ask when something is unclear.** Use a short multiple-choice question (with a recommended option) rather than guessing. Never invent dates, fees, emails, phone numbers, links, speakers or indexing claims.
- **The poster is the source of truth.** The website must match the poster. If old website text conflicts with the poster, delete the old text. If the poster has a statement (e.g. "Scopus indexed"), use that exact statement.
- **No "TBA" placeholders for contact details.** If there is no phone or email yet, leave the item out. Speakers that are not known get one short line ("will be announced"), not a fake list.
- **Payment details go on the website only, never on the poster** (see `references/payment.md`).
- **No slogans, perks or committee lists** unless he gives them.
- **Mobile friendly is required** (Android and iPhone). Always run the device test before delivering.
- **Floating SUBMIT NOW button at bottom-LEFT**, always visible on every tab while scrolling. It sits on the left because Netlify's "Powered by Netlify" badge covers the bottom-right corner.
- Deliverables: the PNG poster, `index.html`, and a Netlify zip. Commit everything to the repo so he can recall it later, and give short step-by-step Netlify instructions if he has not deployed before.

## Brand
- For a **Pusat Kaunseling** conference, also follow the `unimap-kaunseling-jenama` skill if it is available:
  - Colours: navy #041244 → #072787, blue #0A3CC8 / #1F63F0, yellow #FFD21F, with thin red #E3262E accents only.
  - Fonts: Anton, Oswald and Poppins.
  - The UniMAP logo always sits on a white plate next to "PUSAT KAUNSELING", at a moderate size.
  - The templates already follow these rules.
- For **another organiser** (e.g. CEGeoGTech), take the colours from their poster or logo and swap the CSS variables at the top of each template. Keep the structure. Put the main organiser's logo where the plate is.

## Step 1: Poster (PNG)
1. Collect the facts (ask for the missing ones):
   - full name, short name and year
   - edition (1st, 2nd…)
   - theme
   - dates and venue
   - full paper deadline and notification timing
   - fee
   - publication (e-Proceedings / ISBN / Scopus)
   - scope list and paper categories
   - submission guidelines
   - form link (for the QR)
   - enquiry email
   - organiser
2. Copy `templates/poster.html` into the project folder as `poster.html`, and copy `assets/logo-unimap.png` to `assets/` beside it.
3. Make the QR: `python3 <skill>/scripts/make_qr.py <form-url> assets/qr.svg`. It prints `decoded: … OK` when the QR scans correctly. Install the tools first if needed: `pip install segno opencv-python-headless`.
4. Edit the text in `poster.html`. The canvas is 1414×2000 (A-series portrait), split into:
   - hero (fixed positions)
   - date band
   - three stat tiles
   - two card columns (`.col`, which stretch to fill 1008 px)
   - navy footer

   When content gets longer, shrink the card font sizes instead of letting the cards overflow. For a much shorter or longer wordmark (the template has 4 letters, "ICPC"), adjust `.name` font-size and the `.year` left position.
5. Render: `node <skill>/scripts/render_poster.js poster.html <Name>-poster.png 2`. This gives 2828×4000. The script prints overlap warnings.
6. **Look at the PNG** with the Read tool and check:
   - the wordmark does not touch the "INTERNATIONAL CONFERENCE ON" line or the field name
   - the circular badge text is complete (shorten its `textPath` or reduce font-size/letter-spacing if not)
   - cards end above the footer
   - no line wraps awkwardly

   Fix and re-render until it is clean, then send the PNG.

## Step 2: Website (Netlify / Google Sites)
1. Make `site/img/` and fill it:
   - `poster.webp`: the poster PNG resized to 800 px wide, WebP q80
   - `logo.webp`: the logo, about 360 px wide
   - `qr.svg`: the same QR as the poster

   PIL example: `Image.open(png).convert('RGB').resize((800,round(800*h/w))).save(...,'WEBP',quality=80,method=6)`.
2. Copy `templates/site.html` to `site/site.html` and edit it:
   - the hero text
   - the band (date / venue / deadline / countdown)
   - the Overview tab: about, the three stats, important dates with the conference programme tiles, the fee card and the publication card
   - the Conference scope tab: `SCOPE` and `CATS` arrays in the script
   - the Submission & payment tab: guidelines, 3 steps, bank details with COPY buttons
   - the footer
   - the **EDIT HERE** block: `FORM_URL` and `CONFERENCE_START` (with the venue's time zone)

   Keep the `{{inline:...}}` image tokens.
3. Build: `python3 <skill>/scripts/build_site.py site`. This writes `site/index.html`, a single file of about 280 KB with the images inlined, which works on Netlify and in a Google Sites embed.
4. Test: `node <skill>/scripts/test_site.js site/index.html <screenshot-dir>`.
   - The script checks iPhone SE, iPhone 14 Pro Max, Pixel 7, Galaxy S9+, iPhone landscape and desktop on every tab, for horizontal overflow, JS errors, and whether the floating button is visible at the top, middle and bottom.
   - It must print `all checks passed`.
   - Look at least at the desktop overview and the iPhone SE screenshots yourself.
5. Zip: `bash <skill>/scripts/make_netlify_zip.sh site/index.html <short>-netlify.zip <short>-site`.
6. Send the zip and `index.html`. Netlify steps for the user:
   1. Unzip the file.
   2. On Netlify, choose **Add new site → Deploy manually** and drag the folder in.
   3. To rename the site, use **Site configuration → Change site name**.

   To update the site later, open **Deploys** and drag the new folder in again.

### Variant: the user already has finished posters
If he supplies the posters (e.g. a landscape banner and a portrait CFP), use `templates/site-banner-variant.html`, which is the IConGETech site:
- The banner is the landing headline, and the portrait poster sits beside the dates and fees.
- Transparent `.hot` links sit over the posters' QR or SUBMIT NOW areas, positioned in % of the image.

This variant has no floating button yet. Add the `.fab` block from `templates/site.html` (CSS, the `<a class="fab form-link">` element and the footer padding).

### Google Sites embed note
Google Sites always keeps side margins around an embed, so it cannot be fully borderless. Suggest setting the Sites theme colour to the page's navy so the margins blend in, or Netlify for a full-width page.

## Gotchas already solved in the templates (keep them)
- `*{min-width:0}` makes the tabs shrink, so `.tab{flex:none}` is needed. The tab list scrolls sideways on phones with a fade mask.
- `[hidden]` must win over `display` rules: `img[hidden],[hidden]{display:none!important}`.
- `history.replaceState` is wrapped in try/catch because it throws inside some embeds.
- Buttons wrap below 520 px, and the floating button keeps `white-space:nowrap`.
- The footer has extra bottom padding so the floating button never covers the last links.
- Some hosts (forms.gle, sites.google.com) may be blocked from the sandbox. Do not try to "verify" those links by fetching them; decode the QR instead.

## Saving the project
Commit the conference folder (poster.html, assets/, PNG, site/site.html, site/index.html, zip, and a README listing the facts and how to rebuild) to the user's repo on the working branch. Add a line to `references/projects.md` in this skill when you update it. Past projects: `references/projects.md`.
