#!/bin/zsh
# reel 19 v2: re-render only the shots with a fault (site, and the street/bank signs), then rebuild the reel. v1 is kept in out/.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; P=~/.venvs/main/bin/python; O=../reels/19-forgotten-bank-money.mp4; X=out/bank19_fix; mkdir -p $X out/bank19_fixfinal out/bank19_v2
[[ -e out/bank19_v1.mp4 ]] && { echo "v1 already moved"; exit 1; }
F=($($P -c "
S=[(17.0,18.56),(27.28,29.86),(37.78,38.78),(39.84,41.42),(43.86,44.86)]
print(*[f for a,b in S for f in range(round(a*30)+1,round(b*30)+1)])")); echo "${#F} frames"
for k in 0 1; do L=$($P -c "import sys;F=sys.argv[2:];k=int(sys.argv[1]);h=len(F)//2;print(','.join('%.5f'%((int(f)-.5)/30) for f in (F[h:] if k else F[:h])))" $k $F); OUTDIR=$PWD/$X $B -b --python scripts/reel_bank19.py -- t:$L 12 2>&1 | grep -E "Error|Traceback|RENDERED" & done; wait
[[ $(ls $X | wc -l) -eq ${#F} ]] || { echo "fix frames missing: $(ls $X | wc -l)"; exit 1; }
for k in 1 2 3 4; do $P scripts/comp_numbers.py $X out/num_r19 out/bank19_fixfinal $(for ((i=k;i<=${#F};i+=4)); do echo $F[i]; done | paste -sd, -) & done; wait
for f in out/bank19_final/f*.png; do n=${f:t}; if [[ -e out/bank19_fixfinal/$n ]]; then ln -sf "$PWD/out/bank19_fixfinal/$n" out/bank19_v2/$n; else ln -sf "$PWD/$f" out/bank19_v2/$n; fi; done
n=$(ls out/bank19_v2 | wc -l); r=$(ls -l out/bank19_v2 | grep -c fixfinal); echo "frames $n, replaced $r"; [[ $n -eq 1591 && $r -eq ${#F} ]] || exit 1
mv -n $O out/bank19_v1.mp4
ffmpeg -v error -n -framerate 30 -i out/bank19_v2/f%04d.png -i audio/bankmoney/r19.wav -af apad -t 53.0333 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; date +%T
