#!/bin/zsh
# still_v2.sh <outdir> <groups...> : test stills of reel 24 v2, three parts at a time. env AT=.3,.8 PCT ONLY
cd "${0:A:h}/.."; export OUTDIR="$PWD/out/$1" PCT=${PCT:-40}; mkdir -p "$OUTDIR"; shift
print -l $@ | xargs -P 3 -I{} zsh -c '/Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/reel_blinkit24_v2.py -- {} still 24 2>&1 | grep -E "^Error|Traceback|line [0-9]|[A-Za-z]Error|buffer full|RENDERED" | sort | uniq -c | head -8'
~/.venvs/main/bin/python - "$OUTDIR" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+"/f*.png")); c=min(6,max(1,len(fs))); w,h=380,676; S=Image.new("RGB",(c*w,((len(fs)+c-1)//c)*h)); d=ImageDraw.Draw(S)
for k,f in enumerate(fs): S.paste(Image.open(f).convert("RGB").resize((w,h)),(k%c*w,k//c*h)); d.text((k%c*w+6,k//c*h+6),f"{(int(os.path.basename(f)[1:5])-1)/30:.2f}s",fill="red")
S.save(sys.argv[1]+"/sheet.jpg",quality=88)
P
