#!/bin/zsh
# still_cado.sh <outname> <shots...> : quick test stills, J at a time (default 2). env AT=.3,.8 PCT
cd "${0:A:h}/.."; export OUTDIR="$PWD/out/cado/$1" PCT=${PCT:-40}; mkdir -p "$OUTDIR"; shift
print -l $@ | xargs -P ${J:-2} -n 1 scripts/one_cado.sh
~/.venvs/main/bin/python - "$OUTDIR" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+"/f*.png")); c=min(6,max(1,len(fs))); w,h=380,676; S=Image.new("RGB",(c*w,((len(fs)+c-1)//c)*h)); d=ImageDraw.Draw(S)
for k,f in enumerate(fs): S.paste(Image.open(f).convert("RGB").resize((w,h)),(k%c*w,k//c*h)); d.text((k%c*w+6,k//c*h+6),f"{(int(os.path.basename(f)[1:5])-1)/30:.2f}s",fill="red")
S.save(sys.argv[1]+"/sheet.jpg",quality=88)
P
