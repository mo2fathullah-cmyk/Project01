#!/usr/bin/env bash
# Usage: make_netlify_zip.sh <built index.html> <out.zip> [folder_name=site] [extra files...]
# Extra files (paper template .docx, og-image.jpg, robots.txt, sitemap.xml) are copied next to index.html.
set -e
src=$(realpath "$1"); out=$(realpath -m "$2"); name=${3:-site}; shift $(( $# < 3 ? $# : 3 ))
tmp=$(mktemp -d); mkdir "$tmp/$name"; cp "$src" "$tmp/$name/index.html"
for f in "$@"; do cp "$f" "$tmp/$name/"; done
(cd "$tmp" && rm -f "$out" && zip -qr "$out" "$name"); unzip -l "$out" | sed -n '4,$p' | head -20; rm -rf "$tmp"
