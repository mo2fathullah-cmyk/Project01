#!/bin/bash
# build.sh RENDER_DIR OUT_DIR
set -e
cd "$(dirname "$0")"
names=$(python3 compose.py "$1" "$2")
node shoot.js "$2" $names
python3 - "$2" $names <<'PY'
import sys
from PIL import Image
d=sys.argv[1]
for n in sys.argv[2:]:
    Image.open(f"{d}/{n}_2x.png").convert("RGB").resize((1080,1920),Image.LANCZOS).save(f"{d}/{n}.png")
ims=[Image.open(f"{d}/{n}.png").resize((540,960),Image.LANCZOS) for n in sys.argv[2:]]
sh=Image.new("RGB",(len(ims)*540+(len(ims)-1)*16,960),"white")
for i,im in enumerate(ims): sh.paste(im,(i*556,0))
sh.save(f"{d}/sheet.png")
PY
