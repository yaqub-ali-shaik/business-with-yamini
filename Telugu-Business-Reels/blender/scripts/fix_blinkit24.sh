#!/bin/zsh
# Reel 24 fix: phone held in the hand in the 'scroll' and 'family' shots. First version kept in out/blinkit24_v1.mp4.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - 24 - Blinkit Five Rupees.mp4"; N=out/blinkit24_v2.mp4
export GRIP=.05,0,22 OUTDIR="$PWD/out/blinkit24_fix"; mkdir -p $OUTDIR
L() { python3 -c "print(','.join(f'{(f-1)/30:.4f}' for f in range($1,$2+1)))" }
$B -b --python scripts/reel_blinkit24.py -- t:$(L 964 1041) 12 2>&1 | grep -E "Error|RENDERED" &
$B -b --python scripts/reel_blinkit24.py -- t:$(L 1439 1504) 12 2>&1 | grep -E "Error|RENDERED" & wait
[[ $(ls $OUTDIR | wc -l) -eq 144 ]] || { echo "frames missing"; exit 2; }
for f in $OUTDIR/f*.png; do ln -sfn "$f" out/blinkit24_final/${f:t}; done
[[ $(ls out/blinkit24_final | wc -l) -eq 1642 ]] || exit 3
ffmpeg -v error -n -framerate 30 -i out/blinkit24_final/f%04d.png -i audio/blinkit/r24.wav -af apad -t 54.7333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $N || exit 4
mv -n "$O" out/blinkit24_v1.mp4 && mv -n $N "$O"
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact "$O"
