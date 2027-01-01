#!/bin/zsh
# Reel 24 v2 (PRO look): waits for other reels, renders each part in its own process (two at a time), numbers, grade, encode. Never overwrites. Version 1 stays.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - 24 - Blinkit Five Rupees v2.mp4"; F=1642; D=out/blinkit24_v2
[[ -e $O ]] && { echo "exists: $O"; exit 1; }
while pgrep -f "MacOS/Blender -b --python scripts/reel_(rcb20|dhoni21|bigg22|movie23).*py -- all" >/dev/null; do sleep 10; done; date
print -l night bay morning phone table store home door shelf | xargs -P 2 -I{} caffeinate -i zsh -c "$B -b --python scripts/reel_blinkit24_v2.py -- {} all 24 > out/b24v2_{}.log 2>&1"
grep -hE "Traceback|RENDERED|[A-Za-z]Error" out/b24v2_*.log; echo "shadow warnings $(cat out/b24v2_*.log | grep -c 'buffer full')"; date
[[ $(ls $D | wc -l) -eq $F ]] || { echo "frames missing: $(ls $D | wc -l)"; exit 2; }
[[ $(ls out/num_r24 | wc -l) -ge 397 ]] || { echo "numbers missing"; exit 3; }
for k in 1 2 3 4 5; do ~/.venvs/main/bin/python scripts/comp_numbers.py $D out/num_r24 ${D}_final $(seq -s, $k 5 $F | sed 's/,$//') >/dev/null & done; wait
ffmpeg -v error -n -framerate 30 -i ${D}_final/f%04d.png -i audio/blinkit/r24.wav -af apad -t 54.7333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "eq=contrast=1.07:saturation=1.12:brightness=-.008,vignette=PI/9,scale=out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; date
