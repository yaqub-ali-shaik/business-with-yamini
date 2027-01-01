"""Put the 3D number overlay on top of the reel frames, with a soft shadow so it reads on any background.
python comp_numbers.py <frames_dir> <overlay_dir> <out_dir> [frame numbers comma list]
Frames without a number are linked, not copied.
"""
import os, sys
from PIL import Image, ImageFilter

src, ov, out = sys.argv[1:4]
only = {int(x) for x in sys.argv[4].split(",")} if len(sys.argv) > 4 and sys.argv[4] else None
PH = os.environ.get("PHOTOS")  # optional folder of real-photo frames that replace render frames
os.makedirs(out, exist_ok=True)
for name in sorted(os.listdir(src)):
    if not name.endswith(".png"):
        continue
    f = int(name[1:5])
    if only and f not in only:
        continue
    dst = os.path.join(out, name)
    if os.path.lexists(dst):
        os.remove(dst)
    op = os.path.join(ov, name)
    bp = os.path.join(src, name)
    if PH and os.path.exists(os.path.join(PH, name)):
        bp = os.path.join(PH, name)
    if not os.path.exists(op):
        __import__("bwy_paths").link(bp, dst)
        continue
    base = Image.open(bp).convert("RGBA")
    top = Image.open(op).convert("RGBA")
    a = top.getchannel("A")
    sh = a.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.62))
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0)); shadow.putalpha(sh)
    shadow = shadow.transform(base.size, Image.AFFINE, (1, 0, 0, 0, 1, -10))
    base = Image.alpha_composite(base, shadow)
    base = Image.alpha_composite(base, top)
    base.convert("RGB").save(dst, compress_level=1)
print("comp done")
