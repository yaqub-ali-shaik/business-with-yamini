"""Rebuild the repeated frames from frame-links.json without using more space. Run after copying the optional frames."""
import json, os, shutil
H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); todo = json.load(open(os.path.join(H, "frame-links.json"), encoding="utf-8")); made = there = 0
while todo:                                   # some links point to other links, so go round until all are done
    left = []
    for dst, src in todo:
        d, s = os.path.join(H, dst), os.path.join(H, src)
        if os.path.exists(d): there += 1; continue
        if not os.path.exists(s): left.append((dst, src)); continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        try: os.link(s, d)
        except OSError: shutil.copyfile(s, d)
        made += 1
    if len(left) == len(todo): print("source missing for", len(left), "e.g.", left[0]); break
    todo = left
print("made", made, "already there", there)
