#!/bin/zsh
# careers reel 1: render, put it together, encode. Never overwrites a finished reel.
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; P=~/.venvs/main/bin/python; D="$PWD/../../Telugu-Careers-Channel/reels/01-amazon-sde"; V=${1:-v1}
for k in 0 1; do caffeinate -i $B -b --python scripts/reel_job01.py -- all:$k/2 12 > out/job01_$k.log 2>&1 & done; wait; grep -hE "Error|Traceback|RENDERED" out/job01_*.log
for k in 0 1 2 3 4; do $P scripts/comp_job01.py out/job01 out/job01_final $k/5 & done; wait
n=$(ls out/job01_final/f*.png | wc -l | tr -d ' '); echo "frames $n"; [ "$n" = 1023 ] || exit 1
O="$D/Amazon-SDE-Reel-01-$V.mp4"; [ -e "$O" ] && { echo "exists: $O"; exit 1; }
ffmpeg -n -loglevel error -framerate 30 -i out/job01_final/f%04d.png -i "$D/audio/r01.wav" -af apad -t 34.1 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$O" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$O"
