#!/bin/zsh
# one still per shot of reel 17, two Blenders side by side: still17.sh <outdir> [t:list t:list]
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; export OUTDIR="$PWD/out/$1" PCT=${PCT:-50}; mkdir -p "$OUTDIR"
for a in ${2:-mid:0/2} ${3:-mid:1/2}; do $B -b --python scripts/reel_ins17.py -- $a 12 2>&1 | grep -E "Error|Traceback|  File|BANK X|RENDERED" & done; wait
