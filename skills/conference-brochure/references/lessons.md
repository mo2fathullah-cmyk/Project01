# Lessons from the Global Horizons 2027 brochure (Dr Fathullah's corrections)

Read this before the first preview. Each item is a correction he actually made; following them
up front saves a round trip.

## Facts and wording
- **Never add an inclusion, fee, organiser or date he did not give.** Travel insurance was copied
  from an old form into the packages and he was annoyed ("kau memandai2 je ni"). If the old
  material says something the new brief does not, ask before carrying it over.
- The organiser line stays off unless he names one ("kekalkan kami sendiri anjur").
- Treat partner groups **equally**: if one group gets its full name spelled out, the others
  feel slighted. Use short names for all (MAPENA, MAPUM, MAKUMA), in the order he gives.
- Put group names only where he asks (here: page 3 "Exclusive offer for … members"), not on
  every page.
- A "publish without attending" option must not sound cheap. Avoid "Can't travel?" and
  "without attending"; say "Non-presenting author" and stress double-blind peer review and
  where it is published.
- Struck-through "was" prices must be the real regular rate (he changed it twice as fees moved:
  RM1,100 → RM900 → RM700). Keep the "worth RMx" line in the table in step with the current
  conference fee.
- Flight rows spell the airline and route in full ("Malaysia Airlines (MAS) return flight,
  Kuala Lumpur–Bangkok–Kuala Lumpur, economy class (with 30 kg checked baggage)"); baggage is
  part of the flight row, not its own row.
- Remove payment options he does not offer (he dropped "Personal").
- Language: brochure in English with British spelling ("programme"); the Word form in Bahasa
  Melayu when the original form was.

## Layout
- **No empty space** ("aku tak suka dikosongkan"). When text is removed, re-balance what is left.
- Every page must fit: run render_brochure.js and keep overflow at 0. Fix overflow by trimming
  padding (e.g. table cell 5.4 → 4.4 pt), tightening a line, or `white-space:nowrap` on a route
  or "Double-blind" so a line breaks in a better place — not by shrinking body text below ~8.5 pt.
- Number the packages (1, 2, 3) and repeat the numbers as badges in the table header.
- Struck price must stay readable (dark, thin red strike line).

## Process
- Show a preview (the page JPG, cropped to the change when useful) before sending final files;
  produce final files only after "setuju".
- After each change: PDF + the three page JPGs + the Word form, all regenerated together, so the
  files never disagree.
- Keep the PDF filename stable between rounds so he does not end up with look-alike files.
