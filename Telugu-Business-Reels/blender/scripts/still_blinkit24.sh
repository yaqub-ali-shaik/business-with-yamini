#!/bin/zsh
# stills of reel 24 + a contact sheet: still_blinkit24.sh <outdir> [t:list t:list]
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; export OUTDIR="$PWD/out/$1" PCT=${PCT:-40}; mkdir -p "$OUTDIR"
for a in ${2:-mid:0/2} ${3:-mid:1/2}; do $B -b --python scripts/reel_blinkit24.py -- $a 12 2>&1 | grep -E "Error|Traceback|  File|baked|RENDERED" & done; wait
~/.venvs/main/bin/python - "$OUTDIR" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+"/f*.png")); c=6; w,h=300,533; S=Image.new("RGB",(c*w,((len(fs)+c-1)//c)*h)); d=ImageDraw.Draw(S)
for k,f in enumerate(fs): S.paste(Image.open(f).convert("RGB").resize((w,h)),(k%c*w,k//c*h)); d.text((k%c*w+6,k//c*h+6),f"{(int(os.path.basename(f)[1:5])-1)/30:.2f}s",fill="red")
S.save(sys.argv[1]+"/sheet.jpg",quality=88)
P
