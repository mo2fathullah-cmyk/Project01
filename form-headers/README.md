# Google Form header images (1600 × 400, 4:1)

One header per conference, for the top of each registration Google Form.
Upload in Google Forms: Customize theme (palette icon) → Header → Choose image → Upload.

| Source | Output |
|---|---|
| `icongetech-header.html` | `IConGETech2027-form-header.jpg` |
| `icpc-header.html` | `ICPC2027-form-header.jpg` |
| `iconglow-header.html` | `IConGLOW2027-form-header.jpg` |

Content rules (agreed): logos, name + 2027, full name, 4–5 Feb 2027 and venue only.
No QR, no deadline, no "registration / submission" label, no fees.
Images come from `../combined3/assets/`.

Render (2× then downscale to 1600 × 400):
`node skills/unimap-conference-kit/scripts/render_poster.js form-headers/icpc-header.html out.png 2 1600 400`
