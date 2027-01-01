#!/bin/zsh
# test stills of reel 18, two Blenders side by side: still18.sh <outdir> [list list]
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender; export OUTDIR="$PWD/out/$1" PCT=${PCT:-40}; mkdir -p "$OUTDIR"
for a in ${2:-mid:0/2} ${3:-mid:1/2}; do $B -b --python scripts/reel_fraud18.py -- $a 8 2>&1 | grep -E "Error|Traceback|  File|HEAD|BUILD|RENDERED" & done; wait
