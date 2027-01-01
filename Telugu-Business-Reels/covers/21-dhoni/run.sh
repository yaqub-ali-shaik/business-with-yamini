cd "$(dirname "$0")"; ~/.venvs/main/bin/python build21.py
for k in a b c; do node ~/.claude/skills/ig-cover/scripts/cover.mjs render r1/$k/cover.html --guides 2>&1 | tail -8; done
~/.venvs/main/bin/python - <<'P'
from PIL import Image
S=Image.new("RGB",(1680,960),"#222")
for i,k in enumerate("abc"): S.paste(Image.open(f"r1/{k}/cover.png").convert("RGB").resize((540,960)),(i*570,0))
S.save("r1/ALL-3.jpg",quality=92)
P
