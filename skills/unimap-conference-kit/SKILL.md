---
name: unimap-conference-kit
description: Build a conference call-for-papers poster (PNG), a combined poster for parallel events, and a matching one-file conference website for Netlify or a Google Sites embed, from the ICPC 2027 and IConGETech 2027 projects of Dr Fathullah (UniMAP). Use it whenever he asks for a conference, symposium, seminar or colloquium poster, a "call for papers", a conference landing page or website, Netlify code or zip, a Google Sites embed for an event, a submission/payment page, committee list, ethics policy, speaker photos, a WhatsApp broadcast for a conference, or to rename, update or re-skin an existing conference (ICPC, IConGETech or a new one), even if he does not name this skill. It covers the poster, the site with tabs, a four-step submission page and a floating SUBMIT NOW button, payment details, SEO, mobile testing, the Netlify zip and his content rules.
---

# UniMAP conference kit: poster + Netlify website

This skill comes from two finished projects the user liked a lot: **ICPC 2027** (Counselling Centre, UniMAP) and **IConGETech 2027** (CEGeoGTech, UniMAP). The templates are the final, approved files of those projects (December 2026), so they already contain every fix from many review rounds. Start from them, not from scratch.

Talk to the user in Bahasa Melayu (casual is fine). Write all conference content (poster, website, broadcasts) in **English** with **British spelling** (Counselling Centre, counselling, organised, programme) unless he asks otherwise.

## How the user likes to work
- **One step at a time.** Poster first, then the website. Show a preview (screenshots), then wait.
- **Make the zip only after he says "setuju"** (or "ok", "jana"). Previews first, zip second.
- **Ask when something is unclear, and propose before building something new.** Use a short multiple-choice question with a recommended option. Never invent dates, fees, emails, phone numbers, links, speakers, committee members, categories or indexing claims.
- **The poster is the source of truth.** The website must not conflict with the poster. When a fact changes, update both (and the combined poster if there is one).
- **No "TBA" placeholders for contact details.** Leave the item out. A link that does not exist yet (e.g. a proof-of-payment form) is simply left out until he gives it.
- **Payment details go on the website only, never on posters** (see `references/payment.md`).
- **No slogans, perks or committee lists** unless he gives them. When he gives names, copy them exactly.
- **Mobile friendly is required** (Android and iPhone). Always run the device test before delivering.
- **Floating SUBMIT NOW button at bottom-LEFT** on every tab (Netlify's badge covers bottom-right).
- **Clear, not loaded.** Authors must not get confused: short checklists up front, long text (full guidelines, ethics policy) inside collapsible panels.
- Commit everything to his repo on the working branch so he can recall it later. Never put his email in requests to outside services.

## Brand
- **Counselling Centre (ICPC-style)** conferences: also follow the `unimap-kaunseling-jenama` skill if it is available.
  - Colours: navy #041244 → #072787, blue #0A3CC8 / #1F63F0, yellow #FFD21F, thin red #E3262E accents only.
  - Fonts: Anton, Oswald, Poppins.
  - The UniMAP logo sits on a white plate next to **"COUNSELLING CENTRE / UNIVERSITI MALAYSIA PERLIS"** (English, not "Pusat Kaunseling", on English materials), at a moderate size.
- **Other organisers (IConGETech-style)**: navy #061a3f / #0a2c66, blue #1d63c9, green #2fa84f, gold #d3a63b, red #d7262b buttons, Montserrat + Inter. Take colours from the organiser's poster/logo and swap the CSS variables. Keep the structure.

## What is in the kit
| File | What it is |
|---|---|
| `templates/poster.html` | ICPC CFP poster, 1414×2000 → PNG 2828×4000. Footer: e-mail · Organised by · Co-organised by (logo plate). |
| `templates/site.html` | ICPC site (full-featured base). Tabs: Overview, Conference scope, Speakers, Committee Members, Submission & payment. |
| `templates/site-banner-variant.html` | IConGETech site: the user's own banner/poster as the headline, same four-step Submission tab. |
| `templates/combined-poster.html` | Two conferences in one poster (top–bottom with a shared middle band), for one WhatsApp image. Needs in `assets/`: the logos, `qr-<a>.svg` and `qr-<b>.svg` (website QRs), and `art-temple.webp` / `art-green.webp` (artwork cropped from each poster, sharpened with `speaker_photo.py --no-bg`). |
| `templates/extras/og.html` | 1200×630 social preview image (og-image.jpg). Place it at `site/og/og.html`; it loads `../../assets/logo-unimap.png`. Render with Playwright at 1200×630 and save as JPG. |
| `templates/extras/robots.txt`, `sitemap.xml` | SEO files (change the domain). |
| `assets/logo-unimap.png`, `assets/orgs/*` | UniMAP and co-organiser logos: PNG for posters, WebP for sites (unimap, cegeogtech, wiipa, nrct, atip, tuiasi). |
| `assets/Paper-Template-Springer.docx` | The paper template he chose for both conferences. Rename per conference (e.g. `ICPC2027-Paper-Template.docx`). |
| `references/site-sections.md` | How each part of the site works and what to edit (submission steps, ethics, committee, SEO). |
| `references/payment.md` | Bank account and proof-of-payment rules. |
| `references/projects.md` | Facts of past projects. |
| `references/whatsapp.md` | Broadcast message pattern. |

## Step 1: Poster (PNG)
1. Collect the facts (ask for the missing ones): full name, short name, year, edition, theme, dates, venue, full paper deadline, notification timing, fee, publication (wording exactly as he gives it, e.g. "Peer-Reviewed Journal / Book Chapter with ISBN" or "Scopus indexed proceedings / journals"), scope list, paper categories, submission guidelines, form link, enquiry email, organiser and co-organisers.
2. Copy `templates/poster.html` to the project as `poster.html`. Copy `assets/logo-unimap.png` and the needed `assets/orgs/*.png` into `assets/` beside it (the poster uses `assets/<name>.png`).
3. QR: `python3 <skill>/scripts/make_qr.py <url> assets/qr.svg [hex]`. It must print `decoded: … OK`. Tools: `pip install segno opencv-python-headless`.
4. Edit the text. When content gets longer, shrink card fonts instead of letting cards overflow. For a different wordmark length adjust `.name` font-size and `.year` left.
5. Render: `node <skill>/scripts/render_poster.js poster.html <Name>-poster.png 2`. It prints "cards bottom / footer top" and "wordmark right / year box left": cards bottom must be above footer top, and wordmark right must be left of the year box.
6. **Look at the PNG** (badge text complete, no overlaps, no awkward wraps). Also make `site/img/poster.webp` (800 px wide, q80) and a WhatsApp JPG (1414×2000, q90) if he will broadcast it.

**Combined poster** (two events in parallel): use `templates/combined-poster.html`. Keep each conference's own theme in its half, put the shared fact (dates + venue) in the middle band, no speakers, no payment details, and one **website** QR per conference labelled "MORE INFO". Check both QRs decode from the rendered PNG with `cv2.QRCodeDetector`.

## Step 2: Website (Netlify / Google Sites)
1. Make `site/img/`: `poster.webp`, `logo.webp`, `qr.svg` (submission form), `orgs/*.webp`, `speakers/*.webp`, and `qr-payment.svg` if there is a proof-of-payment form.
2. Copy `templates/site.html` (or the banner variant) to `site/site.html` and edit it section by section, following `references/site-sections.md`. Images use `{{inline:img/...}}` tokens.
3. Build: `python3 <skill>/scripts/build_site.py site` → `site/index.html`, one self-contained file (about 500 KB).
4. Test: `timeout 300 node <skill>/scripts/test_site.js <abs path>/site/index.html <screenshot-dir>`. It must print `all checks passed`. Also screenshot the Submission tab with every `<details>` opened, desktop and phone, and look at them.
5. Preview to the user. After "setuju", zip: `bash <skill>/scripts/make_netlify_zip.sh site/index.html <short>-netlify.zip <short>-site site/<Paper-Template>.docx site/og-image.jpg site/robots.txt site/sitemap.xml`. Extra files sit next to `index.html`; the Download template button and the OG image need them.
6. Netlify steps for him: unzip → Netlify **Deploys** → drag the whole folder in (new site: **Add new site → Deploy manually**). The folder must contain all files, not just `index.html`.

When he wants to show the code to another AI (e.g. Gemini), give a readable copy: `site.html` with tokens replaced by the image paths (no base64), plus the real `index.html` if needed.

### Speaker photos
Small or blurry photos: `python3 <skill>/scripts/speaker_photo.py in.jpg site/img/speakers/ks1.webp --crop x0,y0,x1,y1` upscales ×4 (Real-ESRGAN ONNX, tiled), cuts the person out (rembg) and puts them on a brand-gradient background, 800×1000. Pass `--stops` for another brand's colours. Crop to a 4:5 box. Look at the result (hair, glasses, hands).

### Google Sites embed note
Google Sites always keeps side margins around an embed. Suggest matching the Sites theme colour to the page navy, or Netlify for a full-width page.

## Gotchas already solved in the templates (keep them)
- `*{min-width:0}` makes tabs shrink, so `.tab{flex:none}`; the tab list scrolls sideways on phones with a fade mask.
- `[hidden]{display:none!important}` must win over display rules.
- `history.replaceState` is wrapped in try/catch (throws in some embeds).
- Footer has extra bottom padding so the floating button never covers links.
- A paragraph rule like `.step p{margin-bottom}` leaks into cards inside steps: reset margins on nested `p` (e.g. `.ei p{margin:6px 0 0}`).
- Numbered lists inside `.guide` once overlapped the checkmark `::before`: scope list styles narrowly.
- Static HTML for scope, categories and form links (not only JS-rendered) so search engines can read them.
- Some hosts (forms.gle, sites.google.com) may be blocked from the sandbox. Do not "verify" those links by fetching; decode the QR instead.
- When the user's template conflicts with the stated guidelines (e.g. Springer A4/author-year vs Crown Quarto/numbered), point it out once; if he keeps it, note it in the README.

## Saving the project
Commit the conference folder (poster.html, assets/, PNG, site/site.html, site/index.html, extras, zip, README with the facts and how to rebuild) on the working branch. Add a line to `references/projects.md` when a project changes.
