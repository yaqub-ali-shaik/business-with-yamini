#!/bin/zsh
# CADOA ad: renders every scene in its own process (two at a time), checks the count, joins with the voice. Never overwrites a finished video.
cd "${0:A:h}/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; O="../reels/Final Reels/FINAL - CADOA Ad.mp4"; F=1454; D=out/cado/frames
[[ -e $O ]] && { echo "exists: $O"; exit 1; }; mkdir -p $D out/cado/log; date
print -l ${=SHOTS:-ac wed mud ask open repair electric plumb pest beauty clean plan photo music cater build mater wash bike tow select slot expert rate prov join form docs submit team end} | xargs -P 2 -I{} caffeinate -i zsh -c "$B -b --python scripts/reel_cado.py -- {} all ${SMP:-20} > out/cado/log/{}.log 2>&1"
grep -hE "Traceback|RENDERED|[A-Za-z]Error" out/cado/log/*.log; date; n=$(ls $D/f*.png | wc -l); [[ $n -eq $F ]] || { echo "frames missing: $n of $F"; exit 2; }
ffmpeg -v error -n -framerate 30 -i $D/f%04d.png -i audio/cado/cado.wav -af "volume=15dB,alimiter=limit=0.75:attack=3:release=60:level=false,apad" -t 48.4667 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "eq=contrast=1.07:saturation=1.12:brightness=-.008,vignette=PI/9,scale=out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames:format=duration,size -of compact $O; date
