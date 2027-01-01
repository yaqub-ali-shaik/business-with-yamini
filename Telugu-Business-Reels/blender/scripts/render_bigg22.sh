#!/bin/zsh
# Reel 22: waits for other reels' full renders, renders in two halves, numbers on top, encodes. Never overwrites a finished reel.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - 22 - Bigg Boss Money.mp4"; F=1570
[[ -e $O ]] && { echo "exists: $O"; exit 1; }
busy() { pgrep -f "MacOS/Blender -b --python scripts/reel_(rcb20|dhoni21).py -- all" >/dev/null }
while busy; do sleep 10; done; date
caffeinate -i $B -b --python scripts/numbers_bigg22.py -- r22 all 2>&1 | grep -E "Error|NUMBERS"
for k in 0 1; do caffeinate -i $B -b --python scripts/reel_bigg22.py -- all:$k/2 12 >out/bigg22_$k.log 2>&1 & done; wait; date
grep -hE "Error|Traceback|RENDERED" out/bigg22_*.log; [[ $(ls out/bigg22 | wc -l) -eq $F ]] || { echo "frames missing"; exit 2; }
for k in 1 2 3 4 5; do ~/.venvs/main/bin/python scripts/comp_numbers.py out/bigg22 out/num_r22 out/bigg22_final $(seq -s, $k 5 $F | sed 's/,$//') & done; wait
[[ $(ls out/bigg22_final | wc -l) -eq $F ]] || { echo "final frames missing"; exit 3; }
ffmpeg -v error -n -framerate 30 -i out/bigg22_final/f%04d.png -i audio/biggboss/r22.wav -af apad -t 52.3333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; date
