"""Build index.html (self-contained: artifact and Google Sites embed code) from site.html and img/."""
import base64, pathlib
d = pathlib.Path(__file__).parent
s = (d / 'site.html').read_text()
for key, f in [('__BANNER__', 'img/banner.webp'), ('__POSTER__', 'img/poster.webp'), ('__LOGO__', 'img/cegeogtech.webp')] + [(f'__SPK_{k.upper()}__', f'img/speakers/{k}.webp') for k in ('ks1','ks2','ks3','is1','is2','is3')] + [(f'__ORG_{k.upper()}__', f'img/orgs/{k}.webp') for k in ('unimap','cegeogtech','wiipa','nrct','tuiasi','atip')]:
    s = s.replace(key, 'data:image/webp;base64,' + base64.b64encode((d / f).read_bytes()).decode())
s = s.replace('__QR_SUBMIT__', 'data:image/svg+xml;base64,' + base64.b64encode((d / 'img/qr-submit.svg').read_bytes()).decode())
(d / 'index.html').write_text(s)
print('index.html', len(s), 'bytes')
