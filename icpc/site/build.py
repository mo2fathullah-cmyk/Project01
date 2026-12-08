"""Build a self-contained index.html from site.html by inlining the images."""
import base64, pathlib
d = pathlib.Path(__file__).parent
s = (d / 'site.html').read_text()
for key, f, mime in [('__POSTER__', 'img/poster.webp', 'image/webp'),
                     ('__LOGO__', 'img/logo-unimap.webp', 'image/webp'),
                     ('__QR__', '../assets/qr.svg', 'image/svg+xml')]:
    s = s.replace(key, f'data:{mime};base64,' + base64.b64encode((d / f).read_bytes()).decode())
(d / 'index.html').write_text(s)
print('index.html', len(s) // 1024, 'KB')
