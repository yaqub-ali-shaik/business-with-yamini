#!/bin/zsh
# reel 19: waits for reel 18's Blender work, renders in two halves, numbers, composite, encode. Never overwrites a finished reel.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O=../reels/19-forgotten-bank-money.mp4; [[ -e $O ]] && { echo "exists: $O"; exit 1; }
quiet=0; while (( quiet < 3 )); do if pgrep -f "Blender -b --python .*(reel_fraud18|numbers3d)" >/dev/null; then quiet=0; else (( quiet++ )); fi; sleep 5; done
echo "start $(date +%T)"; mkdir -p out/bank19
for k in 0 1; do caffeinate -i $B -b --python scripts/reel_bank19.py -- all:$k/2 12 >out/bank19_log$k.txt 2>&1 & done; wait
grep -hE "Error|Traceback|RENDERED" out/bank19_log?.txt; $B -b --python scripts/numbers3d.py -- r19 all 2>&1 | grep -E "Error|NUMBERS"
for f in out/photo_r19/f*.png; do [[ -e out/bank19/${f:t} ]] || ln -s "$PWD/$f" out/bank19/${f:t}; done
export PHOTOS="$PWD/out/photo_r19"; P=~/.venvs/main/bin/python
for k in 1 2 3 4 5; do $P scripts/comp_numbers.py out/bank19 out/num_r19 out/bank19_final $(seq -s, $k 5 1591 | sed 's/,$//') & done; wait
n=$(ls out/bank19_final | wc -l | tr -d ' '); [[ $n == 1591 ]] || { echo "frame count $n, expected 1591"; exit 1; }
ffmpeg -v error -n -framerate 30 -i out/bank19_final/f%04d.png -i audio/bankmoney/r19.wav -af apad -t 53.0333 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; echo "done $(date +%T)"
