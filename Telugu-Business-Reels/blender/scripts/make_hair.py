"""Black hair variants of MPFB CC0 hair (keeps alpha)."""
import os, shutil, uuid, numpy as np
from PIL import Image
D = __import__("bwy_paths").mpfb("hair")
def black(base, new, tint=(30, 25, 22)):
    sd, nd = f"{D}/{base}", f"{D}/{new}"; os.makedirs(nd, exist_ok=True)
    for f in os.listdir(sd):
        shutil.copy(f"{sd}/{f}", f"{nd}/" + f.replace(base, new))
    for ext in (".mhclo", ".mhmat"):
        p = f"{nd}/{new}{ext}"; t = open(p).read().replace(base, new)
        if ext == ".mhclo":
            t = "\n".join(("uuid " + str(uuid.uuid4())) if l.startswith("uuid ") else l for l in t.split("\n"))
        open(p, "w").write(t)
    p = f"{nd}/{new}_diffuse.png"; im = Image.open(p).convert("RGBA"); a = np.asarray(im).astype(np.float32)
    lum = a[..., :3].mean(2, keepdims=True); det = lum / max(np.median(lum[a[..., 3] > 10]), 1)
    a[..., :3] = np.clip(det * np.array(tint, np.float32), 0, 255)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p); print("hair", new)
for b in ["short02", "short04", "short01", "bob01", "long01", "ponytail01", "braid01"]:
    black(b, b + "_black", (26, 22, 20) if b.startswith("short") else (22, 18, 17))
