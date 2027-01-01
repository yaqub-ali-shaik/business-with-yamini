#!/bin/zsh
# waits for any other Blender render, then renders reel 16, numbers, composite, encode (never overwrites)
cd "${0:A:h}"; B=/Applications/Blender.app/Contents/MacOS/Blender; O=/private/tmp/claude-501/s/617374628975/scratchpad/b16
OUT="../../reels/16-current-bill-v2-3d.mp4"; [[ -e $OUT ]] && { echo "exists: $OUT"; exit 1; }
while pgrep -f "Blender.app/Contents/MacOS/Blender -b --python scripts/(reel_ins17|numbers3d)" >/dev/null; do sleep 5; done; sleep 8
while pgrep -f "Blender.app/Contents/MacOS/Blender -b --python scripts/(reel_ins17|numbers3d)" >/dev/null; do sleep 5; done
date; for r in 1-787 787-1573; do caffeinate -i $B -b --python reel_bill16.py -- r:$r 12 >$O/r$r.log 2>&1 & done; wait
date; grep -hE "Error|Traceback|RENDERED" $O/r1-787.log $O/r787-1573.log
$B -b --python numbers3d.py -- r16 all 2>&1 | grep -E "Error|NUMBERS"
n=$(ls ../out/bill16/f*.png | wc -l); echo "frames $n"; [[ $n -eq 1572 ]] || exit 2
~/.venvs/main/bin/python comp_numbers.py ../out/bill16 ../out/num_r16 ../out/bill16_num
ffmpeg -v error -n -framerate 30 -start_number 1 -i ../out/bill16_num/f%04d.png -i ../audio/bill/r16.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -movflags +faststart $OUT && ls -l $OUT; date
