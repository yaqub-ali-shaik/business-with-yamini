#!/bin/zsh
# one_cado.sh <shot> : one test still, short log
cd "${0:A:h}/.."
/Applications/Blender.app/Contents/MacOS/Blender -b --python scripts/reel_cado.py -- $1 still ${SMP:-12} > "$OUTDIR/$1.log" 2>&1
echo "[$1] $(grep -hE 'reel_cado.py", line|cado_kit.py", line|^[A-Za-z]+Error|buffer full|BUILT|RENDERED' "$OUTDIR/$1.log" | sort | uniq -c | head -9)"
