#!/usr/bin/env python3
"""Build a single self-contained index.html for Netlify / Google Sites embed.

Usage: python3 build_site.py <site_dir>
Reads <site_dir>/site.html and replaces every {{inline:relative/path}} token with a
base64 data URI of that file (webp, png, jpg, svg). Writes <site_dir>/index.html.
"""
import base64, pathlib, re, sys

MIME = {'.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml'}

def main():
    d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
    s = (d / 'site.html').read_text()
    def inline(m):
        f = (d / m.group(1)).resolve()
        if not f.exists():
            sys.exit(f'missing file for token: {m.group(0)}')
        return f'data:{MIME[f.suffix.lower()]};base64,' + base64.b64encode(f.read_bytes()).decode()
    out = re.sub(r'\{\{inline:([^}]+)\}\}', inline, s)
    left = re.findall(r'\{\{[^}]*\}\}', out)
    if left:
        sys.exit(f'unresolved tokens: {left[:5]}')
    (d / 'index.html').write_text(out)
    print(f'index.html {len(out)//1024} KB')

main()
