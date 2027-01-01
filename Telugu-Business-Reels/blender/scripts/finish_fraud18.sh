#!/bin/zsh
# reel 18: numbers + RBI photo on top, encode with the voice. Never overwrites an existing output.
set -e
cd "$(dirname "$0")/.."; O=${1:-../reels/18-otp-fraud-money-back.mp4}; [ -e $O ] && { echo "exists: $O"; exit 1; }
for f in out/photo_r18/f*.png; do [ -e out/fraud18/${f:t} ] || ln -s "$PWD/$f" out/fraud18/${f:t}; done
export PHOTOS="$PWD/out/photo_r18"
for k in 1 2 3 4 5; do python scripts/comp_numbers.py out/fraud18 out/num_r18 out/fraud18_final $(seq -s, $k 5 1422 | sed 's/,$//') & done; wait
n=$(ls out/fraud18_final | wc -l | tr -d ' '); [ "$n" = 1422 ] || { echo "frame count $n, expected 1422"; exit 1; }
ffmpeg -v error -framerate 30 -i out/fraud18_final/f%04d.png -i audio/fraud/r18.wav -af apad -t 47.4 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O
