"""Build index.html (self-contained: Netlify and Google Sites embed code) from site.html and img/."""
import base64, pathlib
d = pathlib.Path(__file__).parent
s = (d / 'site.html').read_text()
pairs = [('__POSTER__', 'img/poster.webp'), ('__VNFLAG__', 'img/vn-flag.webp'), ('__LOGO__', 'img/cegeogtech.webp')]
pairs += [(f'__SPK_{k.upper()}__', f'img/speakers/{k}.webp') for k in ('ks1', 'ks2', 'ks3', 'is1', 'is2', 'is3')]
pairs += [(f'__ORG_{k.upper()}__', f'img/orgs/{k}.webp') for k in ('unimap', 'cegeogtech', 'hcmut', 'wiipa', 'tuiasi')]
for key, f in pairs:
    s = s.replace(key, 'data:image/webp;base64,' + base64.b64encode((d / f).read_bytes()).decode())
s = s.replace('__QR_SUBMIT__', 'data:image/svg+xml;base64,' + base64.b64encode((d / 'img/qr-submit.svg').read_bytes()).decode())
left = [t for t in ('__POSTER__', '__VNFLAG__', '__ORG_', '__SPK_', '__BANNER__') if t in s]
assert not left, f'unreplaced placeholders: {left}'
(d / 'index.html').write_text(s)
print('index.html', len(s), 'bytes')
