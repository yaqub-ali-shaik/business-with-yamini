#!/bin/zsh
# Reel 23: waits its turn behind the other reels' full renders, renders in two halves, puts the numbers on top, encodes. Never overwrites a finished reel.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - 23 - Movie Ticket 28 Rupees.mp4"; F=1450
[[ -e $O ]] && { echo "exists: $O"; exit 1; }
busy() { pgrep -f "render_(dhoni21|bigg22).sh" >/dev/null || pgrep -f "MacOS/Blender -b --python scripts/reel_[a-z0-9]+.py -- all" >/dev/null }
quiet=0; while (( quiet < 3 )); do if busy; then quiet=0; else (( quiet++ )); fi; sleep 7; done; date
caffeinate -i $B -b --python scripts/numbers_movie23.py -- r23 all 2>&1 | grep -E "Error|NUMBERS"
for k in 0 1; do caffeinate -i $B -b --python scripts/reel_movie23.py -- all:$k/2 12 >out/movie23_$k.log 2>&1 & done; wait; date
grep -hE "Error|Traceback|RENDERED" out/movie23_*.log; [[ $(ls out/movie23 | wc -l) -eq $F ]] || { echo "frames missing"; exit 2; }
for k in 1 2 3 4 5; do ~/.venvs/main/bin/python scripts/comp_numbers.py out/movie23 out/num_r23 out/movie23_final $(seq -s, $k 5 $F | sed 's/,$//') & done; wait
[[ $(ls out/movie23_final | wc -l) -eq $F ]] || { echo "final frames missing"; exit 3; }
ffmpeg -v error -n -framerate 30 -i out/movie23_final/f%04d.png -i audio/movie/r23.wav -af apad -t 48.3333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; date
