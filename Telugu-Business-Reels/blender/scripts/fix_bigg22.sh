#!/bin/zsh
# Re-renders three shots of reel 22 with a slow camera drift, then rebuilds the video. Old video is kept in out/b22qc.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - 22 - Bigg Boss Money.mp4"; N=out/b22qc/new.mp4
mkdir -p out/bigg22_fix; export OUTDIR=$PWD/out/bigg22_fix
L=($(python3 -c "
f=[*range(279,375),*range(461,511),*range(1316,1377)]
for k in (0,1): print(','.join(f'{(i-1)/30:.4f}' for i in f[k::2]))"))
for k in 1 2; do caffeinate -i $B -b --python scripts/reel_bigg22.py -- t:$L[$k] 12 >out/bigg22_fix_$k.log 2>&1 & done; wait
grep -hE "Error|Traceback|RENDERED" out/bigg22_fix_*.log; n=$(ls out/bigg22_fix | wc -l); echo "fix frames $n"; [[ $n -eq 207 ]] || exit 2
cp out/bigg22_fix/f*.png out/bigg22/
F=($(ls out/bigg22_fix | tr -dc '0-9\n' | sed 's/^0*//'))
~/.venvs/main/bin/python scripts/comp_numbers.py out/bigg22 out/num_r22 out/bigg22_final ${(j:,:)F}
ffmpeg -v error -y -framerate 30 -i out/bigg22_final/f%04d.png -i audio/biggboss/r22.wav -af apad -t 52.3333 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $N || exit 3
mv -n $O out/b22qc/v1.mp4 && mv -n $N $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration -of compact $O
