#!/bin/zsh
set -e
cd "/Users/shaikyaqubali/Desktop/Ali's Universe___of\$\$\$/Telugu-Business-Reels/blender"
B=/Applications/Blender.app/Contents/MacOS/Blender
# wait until no other Blender render is running
while pgrep -x Blender >/dev/null; do sleep 30; done; sleep 60; while pgrep -x Blender >/dev/null; do sleep 30; done
echo "start $(date)"
cd scripts
$B -b --python reel_zm13.py -- all 12 > ../qc/zm13_render.log 2>&1
$B -b --python numbers3d.py -- r13 all > ../qc/num13_render.log 2>&1
cd ..
cp out/photo_r13/f*.png out/zm13/
python3 scripts/comp_numbers.py out/zm13 out/num_r13 out/zm13_final
N=$(ls out/zm13_final | wc -l | tr -d ' ')
echo "frames $N"
ffmpeg -y -loglevel error -framerate 30 -i out/zm13_final/f%04d.png -i audio/zomato/r13.wav -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest ../reels/13-zomato-app-price.mp4
echo "done $(date)"
