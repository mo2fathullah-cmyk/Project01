"""Build the ICPC 2027 general call-for-papers email (HTML).
Writes cfp-email.html (images/ relative) and ICPC2027-call-for-papers-email.html (image embedded)."""
import base64, re, os
H = os.path.dirname(os.path.abspath(__file__))
NAVY, BLUE, YEL, RED = '#041244', '#0A3CC8', '#FFD21F', '#E3262E'
F = 'font-family:Arial,Helvetica,sans-serif'
WEB = 'https://icpcconference.netlify.app/'

def fact(label, value, bg):
    return f'''<td class="qf" width="25%" valign="top" style="padding:0 5px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{bg};border-radius:10px"><tr><td style="padding:12px 10px;text-align:center"><div style="font-size:11px;letter-spacing:1.5px;font-weight:800;color:#5b6478">{label}</div><div style="font-size:15px;font-weight:800;color:#0b1b3a;margin-top:4px">{value}</div></td></tr></table></td>'''

SCOPE = ['Mental Health &amp; Psychological Wellbeing', 'University Student Mental Health &amp; Wellbeing',
         'Counselling Theories, Practices &amp; Innovations', 'Psychological Assessment, Crisis Intervention &amp; Resilience',
         'Career Development &amp; Workplace Psychology', 'Digital Psychology, AI &amp; Technology in Counselling',
         'Inclusive, Cross-Cultural &amp; Community Psychology', 'Counsellor Development, Ethics &amp; Supervision']
def scope_rows():
    out = []
    for i in range(0, 8, 2):
        cells = ''.join(f'<td class="sc" width="50%" valign="top" style="padding:0 5px 8px"><div style="background:#f5f8ff;border-left:4px solid {BLUE};border-radius:8px;padding:10px 12px;font-size:14px;line-height:1.4;color:#1b2a55"><b style="color:{BLUE}">{i+j+1:02d}</b>&nbsp; {SCOPE[i+j]}</div></td>' for j in (0, 1))
        out.append(f'<tr>{cells}</tr>')
    return ''.join(out)

def key(label, value):
    return f'<tr><td style="padding:9px 0;border-bottom:1px solid #e6ebf5;font-size:14px;color:#5b6478;width:38%" class="kl">{label}</td><td style="padding:9px 0;border-bottom:1px solid #e6ebf5;font-size:15px;color:#0b1b3a;font-weight:700">{value}</td></tr>'

html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Call for Papers: ICPC 2027, 4–5 February 2027, Bangkok</title>
<style>
.wrap{{width:70%;max-width:1100px}}
@media only screen and (max-width:900px){{.wrap{{width:100%!important;max-width:100%!important}}.outer{{padding:10px 6px!important}}.pad{{padding-left:18px!important;padding-right:18px!important}}.qf,.sc{{display:block!important;width:100%!important;padding:0 0 8px!important}}.kl{{width:44%!important}}}}
</style></head>
<body style="margin:0;background:#eef1f7;{F}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f7"><tr><td class="outer" align="center" style="padding:28px 12px">
<!--[if mso]><table role="presentation" width="860" align="center" cellpadding="0" cellspacing="0"><tr><td><![endif]-->
<table class="wrap" role="presentation" width="70%" cellpadding="0" cellspacing="0" style="width:70%;max-width:1100px;background:#ffffff;border-radius:14px;{F}">

<tr><td style="padding:0;line-height:0;font-size:0"><a href="{WEB}" target="_blank"><img src="images/ICPC2027-banner.jpg" width="1200" alt="ICPC 2027: 1st International Conference on Psychology &amp; Counselling, 4–5 February 2027, BITEC, Bangkok" style="display:block;width:100%;height:auto;border:0;border-radius:14px 14px 0 0"></a></td></tr>
<tr><td style="background:{NAVY};padding:14px 24px;text-align:center;border-top:4px solid {YEL}"><span style="display:inline-block;background:{YEL};color:{NAVY};font-weight:900;font-size:12px;letter-spacing:2px;padding:5px 12px;border-radius:4px">CALL FOR PAPERS</span>&nbsp;&nbsp;<span style="color:#fff;font-weight:700;font-size:15px">Full paper deadline: <span style="color:{YEL}">15 January 2027</span></span></td></tr>
<tr><td style="height:3px;background:{RED};font-size:0;line-height:0">&nbsp;</td></tr>

<tr><td class="pad" style="padding:30px 40px 6px;font-size:15.5px;line-height:1.65;color:#222">
<p style="margin:0 0 14px">Dear Colleagues,</p>
<p style="margin:0 0 14px">Warm greetings from Universiti Malaysia Perlis (UniMAP), Malaysia.</p>
<p style="margin:0 0 20px">We are pleased to invite you to submit your full paper to the <b>1st International Conference on Psychology &amp; Counselling (ICPC 2027)</b>, an international platform for academicians, researchers, psychologists, counsellors and practitioners to share research, practice and innovation in psychology, counselling and mental wellbeing.</p>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px"><tr>
{fact('CONFERENCE','4–5 Feb 2027','#eef3ff')}{fact('VENUE','BITEC, Bangkok','#fff6df')}{fact('FULL PAPER DEADLINE','15 Jan 2027','#ffecee')}{fact('PUBLICATION','Proceedings / ISBN Chapter','#eaf8f0')}
</tr></table>

<div style="font-size:19px;font-weight:900;color:{NAVY};margin:0 0 10px">Conference scope</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 18px">{scope_rows()}</table>

<div style="font-size:19px;font-weight:900;color:{NAVY};margin:0 0 4px">At a glance</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px">
{key('Paper', 'Full paper only, 5–7 pages (incl. references)')}
{key('Review', 'Double-blind peer review')}
{key('Notification', 'Within 2 weeks of submission')}
{key('Publication', 'Conference Proceedings or Book Chapter with ISBN')}
{key('Registration fee', 'Presenter USD250 / RM1,100<br>Non-Presenting USD200 / RM900')}
</table>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px;background:{NAVY};border-radius:12px;border-bottom:5px solid {YEL}"><tr><td style="padding:22px 24px;text-align:center">
<div style="color:#fff;font-size:17px;font-weight:800;line-height:1.4">Full guidelines, paper template and registration details are on our website.</div>
<div style="margin-top:14px"><a href="{WEB}" target="_blank" style="display:inline-block;background:{YEL};color:{NAVY};text-decoration:none;font-weight:900;font-size:15px;letter-spacing:1px;padding:13px 26px;border-radius:8px">VISIT THE ICPC 2027 WEBSITE</a></div>
<div style="margin-top:10px;font-size:13px"><a href="{WEB}" target="_blank" style="color:#cfe0ff">icpcconference.netlify.app</a></div>
</td></tr></table>

<p style="margin:0 0 14px">The official Call for Papers poster is attached. We would be grateful if you could share this invitation with your colleagues, students and networks.</p>
<p style="margin:0 0 4px">We look forward to welcoming you to Bangkok.</p>
<p style="margin:18px 0 26px;line-height:1.55">Warm regards,<br><br><b>ICPC 2027 Secretariat</b><br>Counselling Centre, Universiti Malaysia Perlis (UniMAP), Malaysia<br><span style="color:#5b6478">Enquiries: <a href="mailto:icareconf@unimap.edu.my" style="color:{BLUE}">icareconf@unimap.edu.my</a></span></p>
</td></tr>
<tr><td style="background:{NAVY};padding:14px 24px;border-radius:0 0 14px 14px;text-align:center;font-size:12px;letter-spacing:1px;color:#cfe0ff">ICPC 2027 · <span style="color:{YEL}">PSYCHOLOGY &amp; COUNSELLING IN A CHANGING WORLD</span> · 4–5 FEBRUARY 2027 · BITEC, BANGKOK</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></body></html>'''

open(os.path.join(H, 'cfp-email.html'), 'w').write(html)
emb = lambda m: 'src="data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(H, m.group(1)), 'rb').read()).decode() + '"'
open(os.path.join(H, 'ICPC2027-call-for-papers-email.html'), 'w').write(re.sub(r'src="(images/[^"]+)"', emb, html))
print('ok')
