#!/bin/zsh
# reel 21: waits until no other Blender render runs, then renders in two halves, numbers, composite, encode. Never overwrites a finished reel.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/21-dhoni-four-crores.mp4"; [[ -e $O ]] && { echo "exists: $O"; exit 1; }
quiet=0; while (( quiet < 6 )); do if pgrep -f "Blender -b --python" >/dev/null; then quiet=0; else (( quiet++ )); fi; sleep 5; done
echo "start $(date +%T)"; mkdir -p out/dhoni21; rm -rf out/num_r21      # only this reel's own test numbers
for k in 0 1; do caffeinate -i $B -b --python scripts/reel_dhoni21.py -- all:$k/2 12 >out/dhoni21_log$k.txt 2>&1 & done; wait
grep -hE "Error|Traceback|RENDERED" out/dhoni21_log?.txt; $B -b --python scripts/numbers_dhoni21.py -- r21 all 2>&1 | grep -E "Error|NUMBERS"
P=~/.venvs/main/bin/python; for k in 1 2 3 4 5; do $P scripts/comp_numbers.py out/dhoni21 out/num_r21 out/dhoni21_final $(seq -s, $k 5 1173 | sed 's/,$//') & done; wait
n=$(ls out/dhoni21_final | wc -l | tr -d ' '); [[ $n == 1173 ]] || { echo "frame count $n, expected 1173"; exit 1; }
ffmpeg -v error -n -framerate 30 -i out/dhoni21_final/f%04d.png -i audio/dhoni/r21.wav -af apad -t 39.1 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; echo "done $(date +%T)"
