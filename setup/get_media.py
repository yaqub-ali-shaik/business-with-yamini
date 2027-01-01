"""Download the big files (videos, voices, pictures) from this repository's Releases and put each one in its place.
No login needed while the repository is public; if it is private: gh auth login first. Safe to run again: it continues and skips what is already correct.
  python setup/get_media.py            everything
  python setup/get_media.py --list     only show the packs"""
import hashlib, json, os, shutil, subprocess, sys, urllib.request, zipfile
H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); J = json.load(open(os.path.join(H, "setup", "media.json"), encoding="utf-8"))
T = os.path.join(H, ".media-download"); ok = lambda p, n: os.path.exists(p) and os.path.getsize(p) == n
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()
def place(src, paths, want):
    for p in paths:
        d = os.path.join(H, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(src, d + ".part")
        if sha(d + ".part") != want: os.remove(d + ".part"); sys.exit("damaged: " + p + ", run this again")
        os.replace(d + ".part", d)
def get(name):
    f = os.path.join(T, name); size, want = J["assets"][name]
    if ok(f, size) and sha(f) == want: return f
    print("downloading", name, round(size / 1e9, 2), "GB", flush=True)
    if public:
        with urllib.request.urlopen(f"https://github.com/{J['repo']}/releases/download/{J['tag']}/{name}", timeout=120) as a, open(f, "wb") as b: shutil.copyfileobj(a, b, 1 << 20)
    else: subprocess.run(["gh", "release", "download", J["tag"], "-R", J["repo"], "-p", name, "-D", T, "--clobber"], check=True)
    if sha(f) != want: sys.exit("download damaged: " + name + ", run this again")
    return f
if "--list" in sys.argv: [print(round(v[0] / 1e9, 2), "GB", k) for k, v in J["assets"].items()]; sys.exit()
os.makedirs(T, exist_ok=True)
try:
    with urllib.request.urlopen(f"https://api.github.com/repos/{J['repo']}/releases/tags/{J['tag']}", timeout=60) as q: found = json.load(q)["assets"]
    public = True
except Exception as e:                                       # private repository: use the signed-in GitHub CLI
    public = False
    try: found = json.loads(subprocess.run(["gh", "release", "view", J["tag"], "-R", J["repo"], "--json", "assets"], capture_output=True, text=True, encoding="utf-8", check=True).stdout)["assets"]
    except Exception: sys.exit(f"cannot open the repository ({e}). Check the internet. If it is private now, sign in with: gh auth login")
online = {a["name"] for a in found if a["state"] == "uploaded"}; later = []
have = lambda n: n in online or ok(os.path.join(T, n), J["assets"][n][0])
for name in J["packs"]:                                     # normal packs: a zip, one entry per different file
    todo = {k: [p for p in v["paths"] if not ok(os.path.join(H, p), v["size"])] for k, v in J["packs"][name].items()}
    if not any(todo.values()): continue
    if not have(name): later.append(name); print("not on GitHub yet, skipped:", name, flush=True); continue
    f = get(name)
    with zipfile.ZipFile(f) as z:
        for k, paths in todo.items():
            if paths:
                x = os.path.join(T, "one"); 
                with z.open(k) as a, open(x, "wb") as b: shutil.copyfileobj(a, b, 1 << 20)
                place(x, paths, k); os.remove(x)
    os.remove(f); print("done", name, flush=True)
for k, v in J["split"].items():                             # files over 2 GB come in pieces
    paths = [p for p in v["paths"] if not ok(os.path.join(H, p), v["size"])]
    if not paths: continue
    if not all(map(have, v["parts"])): later += [n for n in v["parts"] if not have(n)]; print("not on GitHub yet, skipped:", paths[0], flush=True); continue
    fs = [get(n) for n in v["parts"]]; x = os.path.join(T, "one")
    with open(x, "wb") as b:
        for f in fs:
            with open(f, "rb") as a: shutil.copyfileobj(a, b, 1 << 20)
    place(x, paths, k); os.remove(x); [os.remove(f) for f in fs]; print("done", paths[0])
if not os.listdir(T): os.rmdir(T)
print("ALL MEDIA IN PLACE" if not later else f"READY TO WORK. {len(later)} packs are still being uploaded from the Mac; run this again later to get them: " + ", ".join(later))
