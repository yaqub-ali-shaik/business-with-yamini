#!/bin/sh
# get1.sh name id : download one Pexels clip, up to 6 tries
o="footage/$1-$2.mp4"
for i in 1 2 3 4 5 6; do [ -f "$o" ] && exit 0; python ../tools/pexels_landscape.py get "$2" --out "$o.part.mp4" >/dev/null 2>&1 && mv "$o.part.mp4" "$o" && echo "ok $o" && exit 0; sleep $((i*5)); done; echo "FAILED $o"
