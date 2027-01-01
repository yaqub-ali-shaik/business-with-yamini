#!/bin/zsh
# Re-render shots "loss" and "pack" of reel 24 v2, swap them in, encode again (slightly brighter grade).
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; export OUTDIR="$PWD/out/blinkit24_v2_fix"; mkdir -p $OUTDIR; F=out/blinkit24_v2_final2
(ONLY=loss PART=0/2 $B -b --python scripts/reel_blinkit24_v2.py -- bay all 24 > out/b24fix_1.log 2>&1) & (ONLY=loss PART=1/2 $B -b --python scripts/reel_blinkit24_v2.py -- bay all 24 > out/b24fix_2.log 2>&1) & (ONLY=pack $B -b --python scripts/reel_blinkit24_v2.py -- store all 24 > out/b24fix_3.log 2>&1) & wait
grep -hE "RENDERED|Error|Traceback" out/b24fix_*.log; ids=($(ls $OUTDIR | sed 's/f0*\([0-9]*\).png/\1/')); echo "frames ${#ids} from $ids[1] to $ids[-1]"
mkdir -p $F ${F}_new; for f in out/blinkit24_v2_final/*.png; do ln -sf "$PWD/$f" $F/; done
~/.venvs/main/bin/python scripts/comp_numbers.py out/blinkit24_v2_fix out/num_r24 ${F}_new ${(j:,:)ids} > /dev/null
for f in ${F}_new/*.png; do ln -sf "$(cd -P ${f:h} && pwd)/${f:t}" $F/${f:t}; done
echo "final $(ls $F | wc -l), new $(ls ${F}_new | wc -l)"
ffmpeg -v error -n -framerate 30 -i $F/f%04d.png -i audio/blinkit/r24.wav -af apad -t 54.7333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "eq=contrast=1.06:saturation=1.12:brightness=.02:gamma=1.06,vignette=PI/11,scale=out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -movflags +faststart out/blinkit24_v2b.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact out/blinkit24_v2b.mp4
