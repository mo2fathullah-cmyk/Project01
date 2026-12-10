"""Build a self-contained index.html from site.html by inlining the images."""
import base64, pathlib
d = pathlib.Path(__file__).parent
s = (d / 'site.html').read_text()
for key, f, mime in [('__POSTER__', 'img/poster.webp', 'image/webp'),
                     ('__LOGO__', 'img/logo-unimap.webp', 'image/webp'),
                     ('__QR__', '../assets/qr.svg', 'image/svg+xml')]:
    s = s.replace(key, f'data:{mime};base64,' + base64.b64encode((d / f).read_bytes()).decode())
import re
MIME = {'.webp': 'image/webp', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg'}
s = re.sub(r'\{\{inline:([^}]+)\}\}', lambda m: f'data:{MIME[pathlib.Path(m.group(1)).suffix]};base64,' + base64.b64encode((d / m.group(1)).read_bytes()).decode(), s)
(d / 'index.html').write_text(s)
print('index.html', len(s) // 1024, 'KB')
