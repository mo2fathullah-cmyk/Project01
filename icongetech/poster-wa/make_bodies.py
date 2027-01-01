# Builds two alternative poster bodies (A, B) over the original hero (vn-overlay.html in an iframe).
TOPICS=["Green Engineering &amp; Technology","Sustainable Energy &amp; Materials","Geopolymer &amp; Green Construction Materials",
"Environmental Engineering &amp; Management","Renewable Energy Systems &amp; Solar Technology","Waste Management &amp; Circular Economy",
"Clean Energy &amp; Eco-Manufacturing","Water &amp; Wastewater Treatment","Biomaterials &amp; Green Chemistry",
"Smart Grid &amp; Energy Efficiency","Environmental Impact &amp; Sustainability"]
DATES=[("Paper Submission Deadline","15 July 2027"),("Notification of Acceptance","Within two weeks of submission"),
("Registration &amp; Final Payment","22 July 2027")]
FEES=[("UniMAP Staff / Student","","RM 1,000 / USD 300"),("Local Participant","Online / Physical","RM 1,000"),("International Participant","Online / Physical","USD 300")]
INTRO=('The International Conference on Green Engineering &amp; Technology (IConGETech 2027) is organised by <b>Universiti Malaysia Perlis (UniMAP)</b> '
 'through <b>CEGeoGTech</b>, together with <b>Ho Chi Minh City University of Technology (HCMUT)</b> and <b>WIIPA</b>. It brings together researchers, '
 'academics and industry practitioners working on green engineering, sustainable energy and materials, environmental engineering and the circular economy.')
A='../poster-vn/assets/'
FOOT=f'''<div class="foot"><div class="lg"><img src="{A}cegeogtech.png"><img src="{A}logo-unimap.png"><img class="hc" src="{A}hcmut.png"><img class="wi" src="{A}wiipa.png"><img class="tu" src="{A}tuiasi.png"></div>
<div class="web">Website: <b>icongetech.netlify.app</b></div></div>'''
BASE='''*{margin:0;padding:0;box-sizing:border-box}html,body{width:1440px;height:2080px;overflow:hidden}
body{position:relative}.top{position:absolute;left:0;top:0;width:1440px;height:2080px;border:0}
.body{position:absolute;left:0;right:0;top:934px;bottom:0;overflow:hidden}
.foot{position:absolute;left:0;right:0;bottom:0;height:86px;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 56px}
.foot .lg{display:flex;align-items:center;gap:26px}.foot .lg img{height:50px;width:auto}.foot .lg .hc,.foot .lg .tu{height:58px}.foot .lg .wi{height:44px}
.foot .web{font:500 29px/1 'Roboto Condensed';color:#0a2a44}.foot .web b{font-weight:700;color:#05666c}
.seal{flex:none;border-radius:50%;display:grid;place-items:center;position:relative;background:radial-gradient(circle at 35% 30%,#fff7d1,#f1c95a 48%,#a87a22 100%);box-shadow:0 6px 14px rgba(0,0,0,.35),inset 0 0 0 5px rgba(255,255,255,.5),inset 0 0 0 8px rgba(168,122,34,.6)}
.seal b{font:900 16px/1 Montserrat;color:#5a3a05}.seal i{position:absolute;top:15px;left:0;right:0;text-align:center;font-style:normal;font-size:11px;color:#7a5208;letter-spacing:3px}.seal u{position:absolute;bottom:17px;left:0;right:0;text-align:center;text-decoration:none;font:800 8px/1 Montserrat;color:#6b4708;letter-spacing:.14em}
.gtx{background:linear-gradient(180deg,#fffbe0,#f3dc86 45%,#d4a23c);-webkit-background-clip:text;background-clip:text;color:transparent}
'''
REPORT='''<script>window.report=()=>{const b=document.querySelector('.body').getBoundingClientRect();return [...document.querySelectorAll('[data-m]')].map(e=>{const r=e.getBoundingClientRect();return e.dataset.m+' '+Math.round(r.top-b.top)+'-'+Math.round(r.bottom-b.top)})}</script>'''
def page(fonts,css,inner):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><link href="https://fonts.googleapis.com/css2?{fonts}&display=block" rel="stylesheet"><style>{BASE}{css}</style></head><body>
<iframe class="top" src="vn-overlay.html" scrolling="no"></iframe><div class="body">{inner}{FOOT}</div>{REPORT}</body></html>'''
def seal(n): return f'<div class="seal" style="width:{n}px;height:{n}px"><i>★★★</i><b>SCOPUS</b><u>INDEXED</u></div>'
QR=f'<img src="{A}qr-website.svg" alt="">'

# ---------- Design A: Midnight teal, Oswald + Barlow Condensed ----------
cssA='''.body{background:linear-gradient(180deg,#022c4f 0%,#033b55 45%,#04484f 100%);font-family:'Barlow Condensed',sans-serif;color:#e8f3f5}
.body:before{content:"";position:absolute;inset:0;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cg fill='none' stroke='%2363d2c9' stroke-opacity='.10' stroke-width='2'%3E%3Cpath d='M0 40h60l20 20h60M220 120h-70l-20-20H70M40 220v-60l20-20v-50M180 0v50l-20 20v60'/%3E%3C/g%3E%3Cg fill='%2363d2c9' fill-opacity='.16'%3E%3Ccircle cx='140' cy='60' r='4'/%3E%3Ccircle cx='70' cy='100' r='4'/%3E%3Ccircle cx='60' cy='90' r='4'/%3E%3Ccircle cx='160' cy='130' r='4'/%3E%3C/g%3E%3C/svg%3E")}
.gl{position:absolute;left:0;right:0;top:0;height:6px;background:linear-gradient(90deg,transparent,#d4a23c 15%,#fff1b0 50%,#d4a23c 85%,transparent)}
.intro{position:absolute;left:56px;right:56px;top:30px;padding:16px 30px 16px 34px;border-left:6px solid #e9c763;background:linear-gradient(90deg,rgba(255,255,255,.08),rgba(255,255,255,.02));border-radius:0 18px 18px 0}
.intro h4{font:600 26px/1 Oswald;letter-spacing:.16em;color:#8fe08a}.intro h4 span{color:#f3dc86}
.intro p{margin-top:8px;font:500 24px/1.28 'Barlow Condensed';color:#d6e6ea}.intro b{color:#fff;font-weight:700}
.cols{position:absolute;left:56px;right:56px;top:226px;bottom:108px;display:grid;grid-template-columns:1fr 1fr;gap:34px}
.col{display:flex;flex-direction:column;gap:18px}
.pn{background:rgba(3,22,40,.55);border:1.5px solid rgba(233,199,99,.45);border-radius:20px;padding:18px 28px 18px;box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
h2{font:700 34px/1 Oswald;letter-spacing:.06em;text-transform:uppercase;margin-bottom:10px;display:flex;align-items:center;gap:14px}
h2:after{content:"";flex:1;height:2px;background:linear-gradient(90deg,#d4a23c,transparent)}
.tp{flex:1;display:flex;flex-direction:column}.tp ol{list-style:none;flex:1;display:flex;flex-direction:column;justify-content:space-between;counter-reset:t}
.tp li{counter-increment:t;font:500 26px/1.12 'Barlow Condensed';color:#eef7f8;display:flex;gap:16px;align-items:baseline}
.tp li:before{content:counter(t,decimal-leading-zero);font:700 22px/1 Oswald;color:#8fe08a;min-width:30px}
.tl{position:relative;padding-left:34px}.tl:before{content:"";position:absolute;left:9px;top:10px;bottom:10px;width:2px;background:linear-gradient(#e9c763,#8fe08a)}
.tl .it{position:relative;padding:8px 0 10px}.tl .it:before{content:"";position:absolute;left:-32px;top:15px;width:16px;height:16px;border-radius:50%;background:#022c4f;border:3px solid #e9c763}
.tl .it span{display:block;font:500 22px/1.1 'Barlow Condensed';color:#9fc3cc;letter-spacing:.03em;text-transform:uppercase}
.tl .it b{display:block;font:600 29px/1.12 Oswald;color:#fff}
.tl .it.k:before{background:#8fe08a;border-color:#8fe08a}.tl .it.k b{color:#8fe08a}
.fee{display:grid;grid-template-columns:1fr auto;align-items:center;padding:10px 0;border-bottom:1px solid rgba(255,255,255,.12)}.fee:last-child{border:0}
.fee span{font:500 25px/1.1 'Barlow Condensed';color:#e8f3f5}.fee small{display:block;font-size:19px;color:#8fb3bd}
.fee b{font:600 29px/1 Oswald}
.sc{display:flex;align-items:center;gap:18px;padding:14px 22px;border-radius:18px;background:linear-gradient(100deg,rgba(233,199,99,.22),rgba(233,199,99,.06));border:1.5px solid #e9c763}
.sc .a{font:500 18px/1.1 'Barlow Condensed';letter-spacing:.08em;color:#f3e6b5}.sc .b{font:700 40px/1 Oswald;letter-spacing:.03em;margin:3px 0}.sc .c{font:600 20px/1 Oswald;letter-spacing:.08em;color:#fff}
.qr{display:flex;align-items:center;gap:22px;padding:14px 18px 14px 28px;border-radius:20px;background:linear-gradient(100deg,#0d7a5f,#0b5e6b);box-shadow:0 10px 24px rgba(0,0,0,.3)}
.qr h3{font:700 34px/1.02 Oswald;text-transform:uppercase}.qr h3 em{font-style:normal;color:#f3dc86}
.qr p{font:500 22px/1.25 'Barlow Condensed';color:#d8f1ea;margin:8px 0 12px}.qr p b{color:#fff}
.qr .btn{display:inline-block;padding:10px 24px;border-radius:999px;background:linear-gradient(180deg,#f0453f,#b81c21);font:700 22px/1 Oswald;letter-spacing:.08em;box-shadow:0 5px 14px rgba(0,0,0,.35)}
.qr .code{margin-left:auto;flex:none;width:160px;height:160px;background:#fff;border-radius:14px;padding:10px}.qr .code img{width:100%;height:100%;display:block}
'''
tl=''.join(f'<div class="it"><span>{a}</span><b>{b}</b></div>' for a,b in DATES)+'<div class="it k"><span>Conference Dates</span><b>27 – 29 July 2027</b></div>'
fees=''.join(f'<div class="fee"><span>{a}{f"<small>{s}</small>" if s else ""}</span><b class="gtx">{v}</b></div>' for a,s,v in FEES)
innerA=f'''<div class="gl"></div>
<div class="intro" data-m="intro"><h4>ABOUT <span>ICONGETECH 2027</span></h4><p>{INTRO}</p></div>
<div class="cols" data-m="cols">
 <div class="col"><div class="pn tp" data-m="topics"><h2 class="gtx">Conference Topics</h2><ol>{''.join(f"<li>{t}</li>" for t in TOPICS)}</ol></div>
  <div class="qr" data-m="qr"><div><h3>Scan to visit<br><em>our website</em></h3><p>Guidelines, submission &amp; registration.<br>Full paper by <b>15 July 2027</b></p><span class="btn">SUBMIT NOW</span></div><div class="code">{QR}</div></div></div>
 <div class="col"><div class="pn" data-m="dates"><h2 class="gtx">Important Dates</h2><div class="tl">{tl}</div></div>
  <div class="pn" data-m="fees"><h2 class="gtx">Registration Fees</h2>{fees}</div>
  <div class="sc" data-m="scopus">{seal(84)}<div><div class="a">ALL ACCEPTED PAPERS WILL BE PUBLISHED IN</div><div class="b gtx">SCOPUS INDEXED</div><div class="c">PROCEEDINGS / JOURNALS</div></div></div></div>
</div>'''
open('vn-body-A.html','w').write(page('family=Oswald:wght@500;600;700&family=Barlow+Condensed:wght@500;600;700&family=Montserrat:wght@800;900&family=Roboto+Condensed:wght@500;700',cssA,innerA))

# ---------- Design B: Emerald & gold ribbons, Bebas Neue + Roboto Condensed (matches the hero type) ----------
cssB='''.body{background:radial-gradient(900px 600px at 85% 10%,rgba(18,140,110,.55),transparent 70%),radial-gradient(800px 600px at 0% 100%,rgba(5,102,108,.6),transparent 70%),linear-gradient(180deg,#05333f,#063d3a 60%,#052f36);font-family:'Roboto Condensed',sans-serif;color:#eaf6f1}
.body:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(243,220,134,.14) 1.5px,transparent 1.7px);background-size:24px 24px;-webkit-mask-image:linear-gradient(180deg,#000,transparent 40%,transparent 70%,#000);mask-image:linear-gradient(180deg,#000,transparent 40%,transparent 70%,#000)}
.gl{position:absolute;left:0;right:0;top:0;height:10px;background:linear-gradient(90deg,#a87a22,#f3dc86 30%,#fff5c6 50%,#f3dc86 70%,#a87a22)}
.rib{display:inline-block;position:relative;padding:8px 34px 6px 26px;font:400 38px/1 'Bebas Neue';letter-spacing:.06em;color:#173b12;background:linear-gradient(180deg,#fff2b0,#e9c763 55%,#c9962f);clip-path:polygon(0 0,100% 0,calc(100% - 18px) 50%,100% 100%,0 100%);box-shadow:0 4px 10px rgba(0,0,0,.3)}
.intro{position:absolute;left:56px;right:56px;top:36px;display:grid;grid-template-columns:auto 1fr;gap:26px;align-items:center}
.intro .rib{font-size:34px;line-height:1.05;padding:16px 40px 14px 24px;text-align:left}
.intro p{font:400 25px/1.34 'Roboto Condensed';color:#d4ebe3}.intro b{color:#fff;font-weight:700}
.cols{position:absolute;left:56px;right:56px;top:246px;bottom:112px;display:grid;grid-template-columns:1fr 1fr;gap:34px}
.col{display:flex;flex-direction:column;gap:22px}
.bx{position:relative;border-radius:16px;padding:0 26px 20px;background:linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,.04));border:2px solid transparent;background-clip:padding-box;box-shadow:0 0 0 2px rgba(233,199,99,.55),0 12px 26px rgba(0,0,0,.25)}
.bx .rib{margin:-18px 0 14px -10px}
.tp{flex:1;display:flex;flex-direction:column}.tp ul{list-style:none;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding-bottom:4px}
.tp li{font:500 27px/1.15 'Roboto Condensed';padding-left:38px;position:relative}
.tp li:before{content:"";position:absolute;left:0;top:4px;width:22px;height:22px;background:linear-gradient(135deg,#9be38f,#3fb56b);border-radius:0 70% 0 70%}
.dt{display:grid;grid-template-columns:1fr auto;gap:12px;align-items:center;padding:16px 0;border-bottom:1px dashed rgba(233,199,99,.35)}
.dt span{font:400 24px/1.15 'Roboto Condensed';color:#cfe5de}.dt b{font:400 32px/1 'Bebas Neue';letter-spacing:.04em;color:#fff3c0}.dt b.s{font:700 22px/1.15 'Roboto Condensed';color:#fff3c0;text-align:right}
.dt.k{border:0;margin-top:10px;padding:10px 16px;border-radius:12px;background:linear-gradient(90deg,#2fa86a,#1e8a63)}.dt.k span{color:#fff;font-weight:700}.dt.k b{color:#fff}
.fe{display:grid;grid-template-columns:1fr auto;align-items:center;padding:15px 0;border-bottom:1px dashed rgba(233,199,99,.35)}.fe:last-child{border:0}
.fe span{font:500 24px/1.1 'Roboto Condensed'}.fe small{display:block;font-size:19px;color:#9ec7bb;font-weight:400}
.fe b{font:400 34px/1 'Bebas Neue';letter-spacing:.04em;color:#fff3c0}
.sc{display:flex;align-items:center;gap:18px;padding:14px 22px;border-radius:16px;background:linear-gradient(100deg,#0b2f4f,#0a4a63);box-shadow:0 0 0 2px #e9c763,0 10px 22px rgba(0,0,0,.3)}
.sc .a{font:500 18px/1.1 'Roboto Condensed';letter-spacing:.08em;color:#cfe3ee}.sc .b{font:400 48px/1 'Bebas Neue';letter-spacing:.04em;margin:2px 0}.sc .c{font:700 19px/1 'Roboto Condensed';letter-spacing:.1em}
.qr{display:flex;align-items:center;gap:22px;padding:18px 20px 18px 28px;border-radius:16px;background:linear-gradient(100deg,#f3dc86,#e2b64c);color:#0c3a2c;box-shadow:0 10px 24px rgba(0,0,0,.3)}
.qr h3{font:400 44px/.95 'Bebas Neue';letter-spacing:.03em}.qr h3 em{font-style:normal;color:#0d7a4f}
.qr p{font:500 22px/1.25 'Roboto Condensed';margin:8px 0 12px}.qr p b{font-weight:700}
.qr .btn{display:inline-block;padding:10px 24px 8px;border-radius:999px;background:linear-gradient(180deg,#f0453f,#b81c21);color:#fff;font:400 26px/1 'Bebas Neue';letter-spacing:.08em;box-shadow:0 5px 14px rgba(0,0,0,.3)}
.qr .code{margin-left:auto;flex:none;width:170px;height:170px;background:#fff;border-radius:12px;padding:10px;box-shadow:0 0 0 3px #0c3a2c}.qr .code img{width:100%;height:100%;display:block}
'''
dts=''.join(f'<div class="dt"><span>{a}</span><b{" class=s" if "weeks" in b else ""}>{b}</b></div>' for a,b in DATES)+'<div class="dt k"><span>Conference Dates</span><b>27 – 29 July 2027</b></div>'
fes=''.join(f'<div class="fe"><span>{a}{f"<small>{s}</small>" if s else ""}</span><b>{v}</b></div>' for a,s,v in FEES)
innerB=f'''<div class="gl"></div>
<div class="intro" data-m="intro"><span class="rib">ABOUT<br>ICONGETECH 2027</span><p>{INTRO}</p></div>
<div class="cols" data-m="cols">
 <div class="col"><div class="bx tp" data-m="topics"><span class="rib">CONFERENCE TOPICS</span><ul>{''.join(f"<li>{t}</li>" for t in TOPICS)}</ul></div>
  <div class="qr" data-m="qr"><div><h3>Scan to visit<br><em>our website</em></h3><p>Guidelines, submission &amp; registration.<br>Full paper by <b>15 July 2027</b></p><span class="btn">SUBMIT NOW</span></div><div class="code">{QR}</div></div></div>
 <div class="col"><div class="bx" data-m="dates"><span class="rib">IMPORTANT DATES</span>{dts}</div>
  <div class="bx" data-m="fees"><span class="rib">REGISTRATION FEES</span>{fes}</div>
  <div class="sc" data-m="scopus">{seal(84)}<div><div class="a">ALL ACCEPTED PAPERS WILL BE PUBLISHED IN</div><div class="b gtx">SCOPUS INDEXED</div><div class="c">PROCEEDINGS / JOURNALS</div></div></div></div>
</div>'''
open('vn-body-B.html','w').write(page('family=Bebas+Neue&family=Roboto+Condensed:wght@400;500;700&family=Montserrat:wght@800;900',cssB,innerB))
