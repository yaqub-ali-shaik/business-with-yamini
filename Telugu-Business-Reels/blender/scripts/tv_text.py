"""Adds the invented brand lines to the ad renders (normal Python, PIL)."""
import os
from PIL import Image, ImageDraw, ImageFont
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
F = __import__("bwy_paths").UI


def font(size, wt):
    f = ImageFont.truetype(F, size)
    try:
        __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception:
        pass
    return f


ADS = {"tv_ad1": ("FIZZUP", "Thanda. Every over."), "tv_ad2": ("NOVA 5G", "Faster than a yorker."),
       "tv_ad3": ("VEGA EV AUTO", "Zero petrol. Full josh.")}
for n, (brand, line) in ADS.items():
    im = Image.open(os.path.join(UI, n + "_raw.png")).convert("RGB"); d = ImageDraw.Draw(im)
    W, H = im.size
    x0 = W * 0.06 if n == "tv_ad3" else W * 0.60
    d.text((x0, H * 0.36), brand, font=font(92, 800), fill=(255, 255, 255))
    d.text((x0, H * 0.36 + 110), line, font=font(38, 500), fill=(255, 255, 255))
    im.save(os.path.join(UI, n + ".png"))
print("ok")
