#!/bin/zsh
# reel 17: numbers + RBI photo on top, encode with the voice, then checks. Never overwrites an existing output.
set -e
cd "$(dirname "$0")/.."; O=../reels/17-loan-insurance-v2.mp4; [ -e $O ] && { echo "exists: $O"; exit 1; }
# photo frames also stand in for the frames the 3D render skipped
for f in out/photo_r17/f*.png; do [ -e out/ins17/${f:t} ] || ln -s "$PWD/$f" out/ins17/${f:t}; done
export PHOTOS="$PWD/out/photo_r17"
for k in 0 1 2 3 4; do python scripts/comp_numbers.py out/ins17 out/num_r17 out/ins17_final $(seq -s, $((k+1)) 5 1719 | sed 's/,$//') & done; wait
n=$(ls out/ins17_final | wc -l | tr -d ' '); [ "$n" = 1719 ] || { echo "frame count $n, expected 1719"; exit 1; }
ffmpeg -v error -framerate 30 -i out/ins17_final/f%04d.png -i audio/insurance/r17.wav -af apad -t 57.3 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,nb_frames:format=duration,size -of compact $O
