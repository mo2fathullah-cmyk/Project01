#!/usr/bin/env bash
# Usage: make_netlify_zip.sh <built index.html> <out.zip> [folder_name=site]
set -e
src=$(realpath "$1"); out=$(realpath -m "$2"); name=${3:-site}
tmp=$(mktemp -d); mkdir "$tmp/$name"; cp "$src" "$tmp/$name/index.html"
(cd "$tmp" && rm -f "$out" && zip -qr "$out" "$name"); rm -rf "$tmp"
echo "zip: $out (folder $name/index.html)"
