"""Compare this folder with the list made on the Mac. Shows missing or damaged files."""
import hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def one(x):
    n, (size, want) = x; p = os.path.join(H, n)
    return None if os.path.exists(p) and os.path.getsize(p) == size and sha(p) == want else n
bad = 0
for l in ("files-main.json", "files-frames.json"):
    if l == "files-frames.json" and not os.path.exists(os.path.join(H, "frame-links.json")): print("optional frames were not copied, skipping them"); continue
    L = json.load(open(os.path.join(H, "setup", l), encoding="utf-8"))
    with ThreadPoolExecutor(8) as ex: r = [n for n in ex.map(one, L.items()) if n]
    bad += len(r); print(l, len(L), "files,", len(r), "missing, damaged or edited since"); [print("  ", n) for n in r[:40]]
sys.exit(1 if bad else 0)
