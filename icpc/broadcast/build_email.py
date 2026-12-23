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
    return f'<tr><td style="padding:9px 0;border-bottom:1px solid #e6ebf5;font-size:14px;color:#5b6478;width:38%" class="kl">{label}</td><td class="kv" style="padding:9px 0;border-bottom:1px solid #e6ebf5;font-size:15px;color:#0b1b3a;font-weight:700">{value}</td></tr>'

html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Call for Papers: ICPC 2027, 4–5 February 2027, Bangkok</title>
<style>
.wrap{{width:70%;max-width:1100px}}
@media only screen and (max-width:900px){{.wrap{{width:100%!important;max-width:100%!important}}.outer{{padding:10px 6px!important}}.pad{{padding-left:18px!important;padding-right:18px!important}}.qf{{display:inline-block!important;width:50%!important;padding:0 4px 8px!important;box-sizing:border-box}}.qf td{{padding:9px 6px!important}}.qf div{{font-size:13px!important}}.qf div+div{{font-size:14px!important}}.sc{{padding:0 3px 6px!important}}.sc div{{font-size:12.5px!important;padding:8px 8px!important;line-height:1.35!important}}.kl,.kv{{display:block!important;width:100%!important;border-bottom:0!important}}.kl{{padding:10px 0 0!important;font-size:12px!important;letter-spacing:1px;text-transform:uppercase}}.kv{{padding:2px 0 10px!important;border-bottom:1px solid #e6ebf5!important}}.desk{{display:none!important;max-height:0!important;overflow:hidden!important}}.mob{{display:block!important;max-height:none!important;width:100%!important;height:auto!important}}.bar,.barline{{display:none!important}}.foot{{font-size:10.5px!important;padding:10px 12px!important}}.cta div{{font-size:15px!important}}.cta a.btn{{display:block!important;padding:13px 10px!important}}.pad{{padding-top:16px!important}}p,.pad{{font-size:14.5px!important}}.gl{{font-size:13px!important;line-height:1.6!important}}}}
</style></head>
<body style="margin:0;background:#eef1f7;{F}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f7"><tr><td class="outer" align="center" style="padding:28px 12px">
<!--[if mso]><table role="presentation" width="860" align="center" cellpadding="0" cellspacing="0"><tr><td><![endif]-->
<table class="wrap" role="presentation" width="70%" cellpadding="0" cellspacing="0" style="width:70%;max-width:1100px;background:#ffffff;border-radius:14px;{F}">

<tr><td style="padding:0;line-height:0;font-size:0"><a href="{WEB}" target="_blank"><img class="desk" src="images/ICPC2027-banner.jpg" width="1200" alt="ICPC 2027: 1st International Conference on Psychology &amp; Counselling, 4–5 February 2027, BITEC, Bangkok" style="display:block;width:100%;height:auto;border:0;border-radius:14px 14px 0 0"></a><!--[if !mso]><!--><a href="{WEB}" target="_blank"><img class="mob" src="images/ICPC2027-banner-mobile.jpg" width="1200" alt="ICPC 2027: 1st International Conference on Psychology &amp; Counselling, 4–5 February 2027, BITEC, Bangkok" style="display:none;max-height:0;overflow:hidden;width:100%;height:auto;border:0;border-radius:14px 14px 0 0;mso-hide:all"></a><!--<![endif]--></td></tr>
<tr><td class="bar" style="background:{NAVY};padding:14px 24px;text-align:center;border-top:4px solid {YEL}"><span class="chip" style="display:inline-block;background:{YEL};color:{NAVY};font-weight:900;font-size:12px;letter-spacing:2px;padding:5px 12px;border-radius:4px">CALL FOR PAPERS</span>&nbsp;&nbsp;<span style="color:#fff;font-weight:700;font-size:15px">Full paper deadline: <span style="color:{YEL}">15 January 2027</span></span></td></tr>
<tr><td class="barline" style="height:3px;background:{RED};font-size:0;line-height:0">&nbsp;</td></tr>

<tr><td class="pad" style="padding:22px 36px 4px;font-size:15px;line-height:1.65;color:#222">
<p style="margin:0 0 10px">Dear Colleagues,</p>
<p style="margin:0 0 16px">Warm greetings from UniMAP, Malaysia. You are warmly invited to submit your full paper to the <b>1st International Conference on Psychology &amp; Counselling (ICPC 2027)</b> in Bangkok.</p>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 14px"><tr>
{fact('CONFERENCE','4–5 Feb 2027','#eef3ff')}{fact('VENUE','BITEC, Bangkok','#fff6df')}{fact('FULL PAPER DEADLINE','15 Jan 2027','#ffecee')}{fact('REGISTRATION FEE','USD200 – USD250','#eaf8f0')}
</tr></table>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" class="cta" style="margin:0 0 20px;background:{NAVY};border-radius:12px;border-bottom:5px solid {YEL}"><tr><td style="padding:16px 18px;text-align:center">
<div style="color:#fff;font-size:15px;font-weight:700;line-height:1.4">Guidelines, paper template and registration are on our website.</div>
<div style="margin-top:12px"><a class="btn" href="{WEB}" target="_blank" style="display:inline-block;background:{YEL};color:{NAVY};text-decoration:none;font-weight:900;font-size:15px;letter-spacing:1px;padding:12px 26px;border-radius:8px">VISIT THE ICPC 2027 WEBSITE</a></div>
</td></tr></table>

<div style="font-size:17px;font-weight:900;color:{NAVY};margin:0 0 8px">Conference scope</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px">{scope_rows()}</table>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 18px;background:#f5f8ff;border-radius:10px"><tr><td class="gl" style="padding:12px 16px;font-size:14px;line-height:1.7;color:#1b2a55">
<b style="color:{BLUE}">Paper:</b> full paper, 5–7 pages &nbsp;·&nbsp; <b style="color:{BLUE}">Review:</b> double-blind &nbsp;·&nbsp; <b style="color:{BLUE}">Notification:</b> within 2 weeks &nbsp;·&nbsp; <b style="color:{BLUE}">Publication:</b> Conference Proceedings or Book Chapter with ISBN &nbsp;·&nbsp; <b style="color:{BLUE}">Fee:</b> Presenter USD250 / RM1,100, Non-Presenting USD200 / RM900
</td></tr></table>

<p style="margin:0 0 6px">The poster is attached. Kindly share this invitation with your colleagues and students.</p>
<p style="margin:12px 0 22px;line-height:1.5">Warm regards,<br><b>ICPC 2027 Secretariat</b><br>Counselling Centre, Universiti Malaysia Perlis (UniMAP)<br><a href="mailto:icareconf@unimap.edu.my" style="color:{BLUE}">icareconf@unimap.edu.my</a></p>
</td></tr>
<tr><td class="foot" style="background:{NAVY};padding:14px 24px;border-radius:0 0 14px 14px;text-align:center;font-size:12px;letter-spacing:1px;color:#cfe0ff">ICPC 2027 · <span style="color:{YEL}">PSYCHOLOGY &amp; COUNSELLING IN A CHANGING WORLD</span> · 4–5 FEBRUARY 2027 · BITEC, BANGKOK</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></body></html>'''

open(os.path.join(H, 'cfp-email.html'), 'w').write(html)
emb = lambda m: 'src="data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(H, m.group(1)), 'rb').read()).decode() + '"'
open(os.path.join(H, 'ICPC2027-call-for-papers-email.html'), 'w').write(re.sub(r'src="(images/[^"]+)"', emb, html))
print('ok')
