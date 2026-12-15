"""Build the ICPC 2027 committee invitation email (HTML).
Writes invite.html (images/ relative) and invite-standalone.html (images embedded)."""
import base64, re, os
H = os.path.dirname(os.path.abspath(__file__))

NAVY, BLUE, YEL, RED = '#041244', '#0A3CC8', '#FFD21F', '#E3262E'
F = 'font-family:Arial,Helvetica,sans-serif'

def item(n, title, body):
    return f'''<tr><td style="padding:0 0 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f8ff;border-left:5px solid {BLUE};border-radius:10px"><tr>
<td class="num" width="64" valign="top" style="padding:16px 0 16px 18px"><div style="width:40px;height:40px;line-height:40px;border-radius:50%;background:{YEL};color:{NAVY};font-weight:900;font-size:18px;text-align:center">{n}</div></td>
<td valign="top" style="padding:16px 20px 16px 6px"><div style="font-size:13px;letter-spacing:1.5px;font-weight:800;color:{BLUE}">{title}</div><div style="font-size:15px;line-height:1.6;color:#222;margin-top:4px">{body}</div></td></tr></table></td></tr>'''

def fact(label, value, bg):
    return f'''<td class="qf" width="25%" valign="top" style="padding:0 5px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{bg};border-radius:10px"><tr><td style="padding:12px 10px;text-align:center"><div style="font-size:10.5px;letter-spacing:1.3px;font-weight:700;color:#5b6478">{label}</div><div style="font-size:15px;font-weight:800;color:#0b1b3a;margin-top:4px">{value}</div></td></tr></table></td>'''

html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Invitation: International Technical &amp; Scientific Committee, ICPC 2027</title>
<style>
.wrap{{width:70%;max-width:1100px}}
@media only screen and (max-width:900px){{.wrap{{width:100%!important;max-width:100%!important}}.outer{{padding:10px 6px!important}}.pad{{padding-left:18px!important;padding-right:18px!important}}.qf{{display:block!important;width:100%!important;padding:0 0 8px!important}}.num{{width:52px!important;padding-left:14px!important}}}}
</style></head>
<body style="margin:0;background:#eef1f7;{F}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f7"><tr><td class="outer" align="center" style="padding:28px 12px">
<!--[if mso]><table role="presentation" width="860" align="center" cellpadding="0" cellspacing="0"><tr><td><![endif]-->
<table class="wrap" role="presentation" width="70%" cellpadding="0" cellspacing="0" style="width:70%;max-width:1100px;background:#ffffff;border-radius:14px;{F}">

<tr><td style="padding:0;line-height:0;font-size:0"><a href="https://icpcconference.netlify.app/" target="_blank"><img src="images/ICPC2027-banner.jpg" width="1200" alt="ICPC 2027: 1st International Conference on Psychology &amp; Counselling, 4–5 February 2027, BITEC, Bangkok" style="display:block;width:100%;height:auto;border:0;border-radius:14px 14px 0 0"></a></td></tr>
<tr><td style="background:{NAVY};padding:14px 24px;text-align:center;border-top:4px solid {YEL}"><span style="display:inline-block;background:{YEL};color:{NAVY};font-weight:900;font-size:12px;letter-spacing:2px;padding:5px 12px;border-radius:4px">PERSONAL INVITATION</span><span style="color:#fff;font-size:15px;font-weight:700;letter-spacing:.5px">&nbsp; International Technical &amp; Scientific Committee</span></td></tr>
<tr><td style="height:3px;background:{RED};font-size:0;line-height:0">&nbsp;</td></tr>

<tr><td class="pad" style="padding:30px 40px 6px;font-size:15.5px;line-height:1.65;color:#222">
<p style="margin:0 0 14px">Dear <b>Mr. Pasyn Synchaisuksawat</b>,</p>
<p style="margin:0 0 14px">Warm greetings from Universiti Malaysia Perlis (UniMAP), Malaysia.</p>
<p style="margin:0 0 14px">I am Associate Professor Dr Mohd Fathullah Ghazali, Director of the Counselling Centre at UniMAP. Given your expertise in <b>positive psychology and mental well-being</b> at the Department of Psychology, Faculty of Liberal Arts, Thammasat University, I am pleased to invite you to join our <b>International Technical &amp; Scientific Committee</b> for the <b>1st International Conference on Psychology &amp; Counselling (ICPC 2027)</b>, held on <b>4–5 February 2027 at BITEC, Bangkok</b>, and to initiate a long-term partnership for our future annual series.</p>
<p style="margin:0 0 20px">At this stage, we seek your kind agreement to feature your name and affiliation on our official conference website as a committee member.</p>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px"><tr>
{fact('CONFERENCE','4–5 Feb 2027','#eef3ff')}{fact('VENUE','BITEC, Bangkok','#fff6df')}{fact('FULL PAPER DEADLINE','15 Jan 2027','#ffecee')}{fact('PUBLICATION','Journal / ISBN Chapter','#eaf8f0')}
</tr></table>

<div style="font-size:20px;font-weight:900;color:{NAVY};margin:0 0 12px">Your involvement</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">
{item(1,'RECOGNITION','Official Appointment Letter as a Member of the International Technical Committee.')}
{item(2,'LIGHT REVIEW SUPPORT','You may only be invited to review manuscripts if needed, and the workload will be kept very minimal.')}
{item(3,'PAPER CONTRIBUTION &amp; PUBLICATION','Committee members are required to submit at least <b>1 full paper</b> (deadline: <b style="color:#c8201b">15 January 2027</b>). Accepted papers will be published in our <b>Peer-Reviewed Journal</b> or <b>ISBN Book Chapter</b>.')}
</table>

<div style="font-size:20px;font-weight:900;color:{NAVY};margin:16px 0 4px">Optional institutional bundle</div>
<div style="font-size:14px;color:#5b6478;margin:0 0 12px">For your department or students</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px;background:{NAVY};border-radius:12px"><tr>
<td class="pad" style="padding:22px 26px;color:#fff">
<span style="display:inline-block;background:{YEL};color:{NAVY};font-weight:900;font-size:13px;letter-spacing:1.5px;padding:5px 12px;border-radius:4px">4-PAPER BUNDLE · 3 + 1</span>
<div style="font-size:24px;font-weight:900;margin-top:12px">Submit 4 full papers, pay for only 3</div>
<div style="font-size:15px;line-height:1.6;margin-top:6px;color:#dfe7ff">USD 135 × 3 = <b style="color:{YEL}">USD 405 total</b>; the 4th paper is <b style="color:{YEL}">free of charge</b>.</div>
</td></tr></table>

<p style="margin:0 0 14px">Please find attached the official ICPC 2027 Call for Papers poster, and feel free to review our full conference details on the official website:</p>
<p style="margin:0 0 22px"><a href="https://icpcconference.netlify.app/" target="_blank" style="display:inline-block;background:{BLUE};color:#fff;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:8px">Visit the ICPC 2027 website</a>&nbsp; <a href="https://icpcconference.netlify.app/" style="color:{BLUE}">icpcconference.netlify.app</a></p>

<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px;background:#fff8dc;border:2px dashed #E8B53A;border-radius:12px"><tr><td style="padding:16px 22px;font-size:15.5px;line-height:1.6;color:#222">
Kindly let us know your interest by <b style="color:#c8201b">Thursday, 17 December 2026</b> so we may update our website and issue your official appointment letter.</td></tr></table>

<p style="margin:0 0 4px">Warm regards,</p>
<p style="margin:14px 0 26px;line-height:1.55"><b>Associate Professor Dr Mohd Fathullah Ghazali</b><br>Director, Counselling Centre<br>Universiti Malaysia Perlis (UniMAP), Malaysia<br><span style="color:#5b6478">ICPC 2027 Secretariat · <a href="mailto:icareconf@unimap.edu.my" style="color:{BLUE}">icareconf@unimap.edu.my</a></span></p>
</td></tr>
<tr><td style="background:{NAVY};padding:14px 24px;border-radius:0 0 14px 14px;text-align:center;font-size:12px;letter-spacing:1px;color:#cfe0ff">ICPC 2027 · <span style="color:{YEL}">PSYCHOLOGY &amp; COUNSELLING IN A CHANGING WORLD</span> · 4–5 FEBRUARY 2027 · BITEC, BANGKOK</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></body></html>'''

open(os.path.join(H, 'invite.html'), 'w').write(html)
emb = lambda m: 'src="data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(H, m.group(1)), 'rb').read()).decode() + '"'
open(os.path.join(H, 'invite-standalone.html'), 'w').write(re.sub(r'src="(images/[^"]+)"', emb, html))
