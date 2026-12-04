"""Place Blender renders into the approved EP1 frame (1080x1920) and screenshot with Playwright.
Usage: python3 compose.py RENDER_DIR OUT_DIR
"""
import json, os, sys, random
from PIL import Image

RD, OD = sys.argv[1], sys.argv[2]
os.makedirs(OD, exist_ok=True)
SKILL = os.environ.get("VIDEO_SKILL_DIR", "/root/.claude/skills/synced/ba424ed1-a442-47e2-a3ca-b13a1e087457_cd82418a-d360-4072-96e4-60dba0942695/video-explainer-lecture")
LOGO = SKILL + "/assets/logo-unimap.png"
STAGE_TOP = 372          # where the 1080x1100 render sits in the frame

# static grain tile
g = Image.new("L", (540, 960))
g.putdata([random.randint(0, 255) for _ in range(540 * 960)])
g.save(os.path.join(OD, "grain.png"))

COL = {"t": "#2E7D6B", "o": "#D2692A", "u": "#1F5A96", "b": "#8A5A2B", "r": "#C0392B"}

# label: (anchor, text, sub, colour, x, y) – x,y = top-left of pill in frame px; x<0 means right-aligned at -x
SCENES = {
    "kettle": dict(
        head="Design for<br>Disassembly",
        cap='If a part <span class="hl">can\'t come off</span>,<br>it usually ends up in landfill.',
        note="Green = easy to recycle · Orange = needs special handling",
        labels=[
            ("lid", "Lid", "PP plastic", "t", 40, 470),
            ("seal", "Seal", "silicone", "o", 40, 610),
            ("body", "Body", "stainless steel", "t", 40, 860),
            ("element", "Element", "copper", "t", 40, 1090),
            ("handle", "Handle", "PP plastic", "t", -1040, 640),
            ("switch", "Switch", "e-waste", "o", -1040, 1050),
            ("base", "Base", "PCB + ABS", "o", -1040, 1260),
        ]),
    "lifecycle": dict(
        head="Life Cycle<br>Thinking",
        cap='For a kettle, most of the impact<br>comes from the <span class="hl">use phase</span>.',
        note="Bar height = share of life-cycle impact (illustrative values)",
        labels=[
            ("s0", "1 · Materials", "", "b", None, None),
            ("s1", "2 · Factory", "", "u", None, None),
            ("s2", "3 · Transport", "", "u", None, None),
            ("s3", "4 · Use", "", "r", None, None),
            ("s4", "5 · End of life", "", "t", None, None),
        ],
        chips=[("b0", "16%"), ("b1", "18%"), ("b2", "5%"), ("b3", "56%"), ("b4", "5%")],
        centre=("centre", "KETTLE")),
    "chairs": dict(
        head="Same Chair,<br>Different Fate",
        cap='One material + bolts =<br><span class="hl">easy to take apart &amp; recycle</span>.',
        note="Colour = how hard each part is to recover (red = hard, green = easy)",
        labels=[
            ("A", "✗  Design A", "glued · steel + foam + fabric", "r", 40, 430),
            ("B", "✓  Design B", "bolted · one plastic only", "t", -1040, 430),
        ]),
    "tangible": dict(
        head="What Does 1 kWh<br>Look Like?",
        cap='Every kWh saved keeps a box of CO₂<br><span class="hl">this big</span> out of the air.',
        note="≈0.6 kg CO₂/kWh grid factor, CO₂ ≈ 1.9 kg/m³ (illustrative – use the latest official figure)",
        labels=[
            ("bulb", "1 kWh", "of grid electricity", "u", 40, 640),
            ("person", "1.7 m", "for scale", "b", 380, 470),
            ("box_top", "≈ 0.6 kg CO₂", "≈ 0.3 m³ of gas", "o", -1040, 760),
        ],
        dim=("box_side", "68 cm")),
}

CSS = """
:root{--cream:#F3E9D2;--paper:#FFF7E6;--ink:#0B1F35;--orange:#E07B39;--hl:#F7A04B;--teal:#2E7D6B;
--sky:#3FA9E0;--gold:#F2C14E;--grey:#B8C7D9;--muted:#9DB0C8;--brown:#8A5A2B}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#061631}
body{font-family:"Inter",sans-serif;color:var(--cream)}
#frame{position:absolute;inset:0;overflow:hidden;
 background:radial-gradient(ellipse 120% 80% at 50% 38%,#17457A 0%,#0C2B55 42%,#061631 100%)}
#grain{position:absolute;inset:0;width:100%;height:100%;opacity:.09;mix-blend-mode:overlay;z-index:50}
.abs{position:absolute}
#logo{left:44px;top:48px;height:90px;padding:12px 14px;background:#fff;border-radius:16px;box-shadow:0 6px 18px rgba(0,0,0,.35);z-index:40}
#logo img{height:66px;display:block}
#pill{left:0;width:1080px;top:66px;text-align:center;z-index:39}
#pill span{display:inline-block;background:var(--sky);color:#fff;font-weight:800;font-size:30px;padding:12px 30px;border-radius:999px}
#tag{left:0;width:1080px;top:146px;text-align:center;z-index:40}
#tag span{display:inline-block;background:#F6EBD3;color:#5A3B1C;border:3px solid #C9A06B;font-weight:700;font-size:25px;padding:6px 22px;border-radius:999px}
#wm{right:52px;top:1748px;font-family:"Inter Display","Inter";font-weight:800;font-style:italic;font-size:36px;color:rgba(243,233,210,.55);z-index:45;text-shadow:0 2px 6px rgba(0,0,0,.35)}
.hd{left:40px;width:1000px;top:212px;text-align:center;font-family:"Inter Display","Inter";font-weight:800;font-size:74px;letter-spacing:-.02em;line-height:1.05;color:var(--cream)}
#glow{left:90px;width:900px;top:1180px;height:240px;border-radius:50%;background:radial-gradient(ellipse at center,rgba(63,169,224,.22),rgba(63,169,224,0) 70%)}
#render{left:0;top:STAGEpx;width:1080px;height:1100px}
svg{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:20}
.lbl{position:absolute;z-index:30;font-weight:800;font-size:34px;color:#fff;padding:10px 22px;border-radius:14px;white-space:nowrap;box-shadow:0 6px 16px rgba(0,0,0,.3);line-height:1.1}
.lbl small{display:block;font-size:22px;font-weight:700;opacity:.88;margin-top:3px}
.chip{position:absolute;z-index:30;font-family:"Inter Display";font-weight:800;font-size:30px;color:var(--ink);background:var(--paper);padding:4px 14px;border-radius:10px;white-space:nowrap;transform:translate(-50%,-100%)}
.ctr{position:absolute;z-index:30;font-family:"Inter Display";font-weight:800;font-size:34px;letter-spacing:.12em;color:var(--cream);transform:translate(-50%,-50%)}
#note{left:0;width:1080px;top:1438px;text-align:center;font-size:23px;font-weight:600;color:var(--muted);z-index:30}
#cap{left:60px;width:960px;top:1488px;height:180px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:800;font-size:50px;line-height:1.22;color:#EEF3F8;z-index:30}
#cap .hl{color:var(--hl)}
#b3d{left:44px;top:1756px;font-weight:700;font-size:22px;color:rgba(157,176,200,.8);z-index:30}
""".replace("STAGE", str(STAGE_TOP))


def frame_html(name, sc, anchors):
    A = {k: (v[0] * 1080, STAGE_TOP + v[1] * 1100) for k, v in anchors.items()}
    lines, pills = [], []
    for key, text, sub, c, x, y in sc["labels"]:
        ax, ay = A[key]
        if x is None:                         # centred under the anchor
            pills.append(f'<div class="lbl" style="left:{ax:.0f}px;top:{ay + 14:.0f}px;'
                         f'transform:translateX(-50%);background:{COL[c]}">{text}</div>')
            continue
        right = x < 0
        pos = f"right:{1080 + x}px" if right else f"left:{x}px"
        pills.append(f'<div class="lbl" data-a="{ax:.0f},{ay:.0f}" style="{pos};top:{y}px;background:{COL[c]}">'
                     f'{text}{"<small>" + sub + "</small>" if sub else ""}</div>')
    chips = "".join(f'<div class="chip" style="left:{A[k][0]:.0f}px;top:{A[k][1] - 4:.0f}px">{t}</div>'
                    for k, t in sc.get("chips", []))
    ctr = ""
    if "centre" in sc:
        k, t = sc["centre"]
        ctr = f'<div class="ctr" style="left:{A[k][0]:.0f}px;top:{A[k][1]:.0f}px">{t}</div>'
    dim = ""
    if "dim" in sc:
        k, t = sc["dim"]
        dim = (f'<div class="chip" style="left:{A[k][0] + 70:.0f}px;top:{A[k][1] + 22:.0f}px;'
               f'background:#F6EBD3">{t}</div>')
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="frame">
 <div class="abs" id="logo"><img src="file://{LOGO}"></div>
 <div class="abs" id="pill"><span>DESIGN FOR SUSTAINABILITY</span></div>
 <div class="abs" id="tag"><span>MMJ46102 · 3D sample (Blender)</span></div>
 <div class="abs hd">{sc['head']}</div>
 <div class="abs" id="glow"></div>
 <img class="abs" id="render" src="file://{os.path.abspath(os.path.join(RD, name + '.png'))}">
 <svg id="ln"></svg>
 {''.join(pills)}{chips}{ctr}{dim}
 <div class="abs" id="note">{sc['note']}</div>
 <div class="abs" id="cap"><div>{sc['cap']}</div></div>
 <div class="abs" id="wm">DrFath</div>
 <img id="grain" src="file://{os.path.abspath(os.path.join(OD, 'grain.png'))}">
</div>
<script>
// dashed connectors from each pill's nearest edge to its 3D anchor
const svg=document.getElementById('ln');let s='';
document.querySelectorAll('.lbl[data-a]').forEach(el=>{{
 const [ax,ay]=el.dataset.a.split(',').map(Number);const r=el.getBoundingClientRect();
 const px = ax < r.left ? r.left : r.right; const py = r.top + r.height/2;
 s+=`<path d="M${{px}},${{py}} L${{ax}},${{ay}}" stroke="#F3E9D2" stroke-width="4" stroke-dasharray="10 9" fill="none" stroke-linecap="round" opacity=".9"/>`;
 s+=`<circle cx="${{ax}}" cy="${{ay}}" r="9" fill="#F7A04B" stroke="#F3E9D2" stroke-width="4"/>`;
}});
svg.innerHTML=s;
</script></body></html>"""


names = [n for n in SCENES if os.path.exists(os.path.join(RD, n + ".png"))]
for n in names:
    anchors = json.load(open(os.path.join(RD, n + ".json")))
    open(os.path.join(OD, n + ".html"), "w").write(frame_html(n, SCENES[n], anchors))
print(" ".join(names))
