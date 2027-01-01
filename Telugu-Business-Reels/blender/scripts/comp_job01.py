"""photo or 3D frame + gold number (soft shadow) + tiny caption. python comp_job01.py <frames_dir> <out_dir> [k/m]"""
import os, sys, json
from PIL import Image, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"); src, out = sys.argv[1:3]; k, m = map(int, (sys.argv[3] if len(sys.argv) > 3 else "0/1").split("/")); os.makedirs(out, exist_ok=True)
L = json.load(open(R + "/cap_c01/list.json")); C = [Image.open(f"{R}/cap_c01/{i:02d}.png").convert("RGBA") for i in range(len(L))]; miss = []
for f in range(1, 1024):
    if f % m != k: continue
    n = f"f{f:04d}.png"; b = f"{R}/photo_c01/{n}"; b = b if os.path.exists(b) else os.path.join(src, n)
    if not os.path.exists(b): miss.append(f); continue
    base = Image.open(b).convert("RGBA").resize((1080, 1920)); o = f"{R}/num_c01/{n}"; T = (f - 1) / 30
    if os.path.exists(o):
        top = Image.open(o).convert("RGBA"); sh = top.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.62)); s = Image.new("RGBA", base.size, (0, 0, 0, 0)); s.putalpha(sh); base = Image.alpha_composite(Image.alpha_composite(base, s.transform(base.size, Image.AFFINE, (1, 0, 0, 0, 1, -10))), top)
    for i, (t, a, e) in enumerate(L):
        if a <= T < e: base.alpha_composite(C[i], (0, 1395))
    base.convert("RGB").save(os.path.join(out, n), compress_level=1)
print("comp", k, "missing", len(miss), miss[:8])
