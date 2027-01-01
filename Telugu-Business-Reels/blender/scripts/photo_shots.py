"""Real-photo shots cut into a reel (normal Python). Slow push-in on a 9:16 crop of a free-licence photo.
python photo_shots.py <reel>   -> out/photo_<reel>/f####.png (frame numbers match the reel)
Photos: Wikimedia Commons, credited in the brand CREDITS.md.
"""
import os, sys
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BRAND = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
FPS = 30
W, H = 1080, 1920
# photo, start s, end s, crop centre x (0..1), crop box height fraction, zoom end, drift x (fraction of crop), grade
SHOTS = {
    "r09": [("photo-chinnaswamy.jpg", 19.37, 23.40, 0.46, 0.94, 1.10, 0.04, "rain")],
    "r11": [("photo-uppal-seats.jpg", 8.0, 10.90, 0.42, 1.0, 1.12, 0.05, ""),
            ("photo-uppal-2.jpg", 36.4, 38.25, 0.55, 1.0, 1.10, -0.04, "")],
    "r13": [(os.path.join(ROOT, "assets", "photos", "zomato", "eternal_hq.jpg"), 8.75, 11.70, 0.72, 1.0, 1.10, -0.03, ""),
            (os.path.join(ROOT, "assets", "photos", "zomato", "delivery_yulu.jpg"), 43.25, 48.05, 0.40, 1.0, 1.12, 0.04, "")],
    "r12": [(os.path.join(ROOT, "assets", "photos", "emi", "rbi_tower_01.jpg"), 5.40, 8.80, 0.42, 1.0, 1.12, 0.03, "")],
    "r17": [(os.path.join(ROOT, "assets", "photos", "emi", "rbi_pinakpani_17.jpg"), 24.50, 26.20, 0.50, 1.0, 1.10, 0.03, "")],
    "r18": [(os.path.join(ROOT, "assets", "photos", "emi", os.environ.get("RBI", "rbi_sailko_01.jpg")), 6.45, 8.20, 0.50, 1.0, 1.10, 0.03, "")],
    "c01": [(os.path.join(ROOT, "assets", "photos", "careers", n + ".jpg"), a, b, cx, 1.0, z, d, "") for n, a, b, cx, z, d in (
        ("amazon_gachibowli", 0.0, 1.10, 0.66, 1.08, 0.03), ("hyd_charminar", 7.1667, 7.9667, 0.48, 1.08, 0.0), ("blr_tower", 7.9667, 8.70, 0.50, 1.08, 0.0), ("chn_central2", 8.70, 9.9667, 0.80, 1.10, -0.04), ("amazon_spheres2", 9.9667, 11.70, 0.52, 1.10, 0.03))],
    "r19": [(os.path.join(ROOT, "assets", "photos", "emi", "rbi_tower_02.jpg"), 7.3333, 8.4667, 0.46, 1.0, 1.08, 0.02, "")],
}[sys.argv[1]]
OUT = os.path.join(ROOT, "out", "photo_" + sys.argv[1])
os.makedirs(OUT, exist_ok=True)


def vignette(size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([-size[0] * 0.25, -size[1] * 0.12, size[0] * 1.25, size[1] * 1.12], fill=255)
    return m.filter(ImageFilter.GaussianBlur(size[0] // 5))


VIG = vignette((W, H))
n = 0
for name, a, b, cx, hf, zoom, drift, grade in SHOTS:
    src = Image.open(os.path.join(BRAND, name)).convert("RGB")
    sw, sh = src.size
    ch0 = sh * hf; cw0 = ch0 * W / H
    f0, f1 = int(round(a * FPS)) + 1, int(round(b * FPS))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        e = u * u * (3 - 2 * u) * 0.3 + u * 0.7          # mostly linear, soft start
        z = 1 + (zoom - 1) * e
        cw, ch = cw0 / z, ch0 / z
        x = cx * sw + drift * cw0 * (e - 0.5) - cw / 2
        x = max(0, min(sw - cw, x))
        y = (sh - ch0) * 0.5 + (ch0 - ch) * 0.5
        im = src.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch))      # exact crop: no 1-pixel steps
        if grade == "rain":
            im = ImageEnhance.Color(im).enhance(0.75)
            im = ImageEnhance.Brightness(im).enhance(0.82)
            im = Image.blend(im, Image.new("RGB", im.size, (40, 55, 75)), 0.12)
        dark = Image.new("RGB", im.size, (0, 0, 0))
        im = Image.composite(im, Image.blend(im, dark, 0.45), VIG)
        im.save(os.path.join(OUT, f"f{f:04d}.png"), compress_level=1); n += 1
print("photo frames", n)
