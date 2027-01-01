#!/bin/zsh
# reel 20: numbers over frames, encode with the voice. Never overwrites a finished reel.
cd "${0:A:h}/.."; O="../reels/Final Reels/FINAL - 20 - RCB Sale.mp4"; [[ -e $O ]] && { echo "exists: $O"; exit 1; }
[[ $(ls out/rcb20 | wc -l) -eq 1539 ]] || { echo "frames missing"; exit 1; }
for k in 1 2 3 4 5; do ~/.venvs/main/bin/python scripts/comp_numbers.py out/rcb20 out/num_r20 out/rcb20_final $(seq -s, $k 5 1539 | sed 's/,$//') & done; wait
[[ $(ls out/rcb20_final | wc -l) -eq 1539 ]] || { echo "final frames missing"; exit 1; }
ffmpeg -v error -n -framerate 30 -i out/rcb20_final/f%04d.png -i audio/famous/r20.wav -af apad -t 51.3 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O
