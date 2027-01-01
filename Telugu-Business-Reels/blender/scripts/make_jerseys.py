"""Team jerseys: recolour MPFB male_casualsuit06 (white tee + jeans) into IPL team kits with the team logo on the chest."""
import os
import numpy as np
from PIL import Image
SRC = __import__("bwy_paths").mpfb("clothes/male_casualsuit06/male_casualsuit06_diffuse.png")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui", "jersey")
TEAMS = {  # shirt, trousers (linear-ish sRGB 0..1)
    "srh": ((0.97, 0.45, 0.08), (0.08, 0.08, 0.09)),
    "kkr": ((0.24, 0.12, 0.45), (0.24, 0.12, 0.45)),
    "rcb": ((0.75, 0.08, 0.10), (0.10, 0.10, 0.11)),
    "csk": ((0.98, 0.80, 0.10), (0.98, 0.80, 0.10)),
    "mi":  ((0.05, 0.30, 0.65), (0.05, 0.25, 0.55)),
}
def make(team):
    im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = im.shape
    lum = im.mean(axis=2, keepdims=True)
    shirt, trou = TEAMS[team]
    out = im.copy()
    top = int(H * 0.44)
    # shirt: keep the fold shading, drop the old print
    sh = np.clip(lum[:top] / 0.86, 0, 1.15) ** 1.4
    from PIL import ImageFilter
    blur = np.asarray(Image.fromarray((np.clip(sh[..., 0], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(21))).astype(np.float32)[..., None] / 255.0
    sh = np.where(np.abs(sh - blur) > 0.06, blur, sh)   # removes the old MakeHuman print, keeps folds
    out[:top] = np.array(shirt) * sh
    jl = lum[top:]
    out[top:] = np.array(trou) * np.clip(jl / 0.55, 0.3, 1.4) ** 0.8
    o = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    lp = os.path.join(LOGOS, f"logo-{team}.png")
    if os.path.exists(lp):
        lg = Image.open(lp).convert("RGBA"); lg.thumbnail((int(W * 0.075), int(W * 0.075)))
        o.paste(lg, (int(W * 0.215) - lg.width // 2, int(H * 0.145) - lg.height // 2), lg)   # front, left chest
        lg2 = Image.open(lp).convert("RGBA"); lg2.thumbnail((int(W * 0.11), int(W * 0.11)))
        o.paste(lg2, (int(W * 0.53) - lg2.width // 2, int(H * 0.12) - lg2.height // 2), lg2)  # back, below the collar
    os.makedirs(OUT, exist_ok=True)
    o.save(os.path.join(OUT, f"jersey_{team}.png"))
for t in TEAMS:
    make(t)
print("ok", sorted(os.listdir(OUT)))
