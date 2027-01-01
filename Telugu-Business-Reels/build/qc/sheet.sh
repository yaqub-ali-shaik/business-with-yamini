#!/bin/zsh
cd "${0:A:h}/.."
COMP=$1; NAME=$2; shift 2
npx remotion bundle src/index.ts --out-dir=build-bundle --log=error >/dev/null 2>&1
rm -f qc/f_*.png(N)
for f in "$@"; do npx remotion still build-bundle $COMP qc/f_$(printf %05d $f).png --frame=$f --gl=angle --scale=0.35 --log=error >/dev/null 2>&1 || echo "fail $f"; done
ffmpeg -y -loglevel error -pattern_type glob -i 'qc/f_*.png' -vf "tile=6x4:padding=4" -frames:v 1 qc/$NAME.jpg
