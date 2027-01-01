"""In-world textures for reel 11 (normal Python).
big_srh.png, big_sec.png : stadium big screens (2.4:1)
led_srhsun.png           : LED boards with SRH + Sun TV
sign_suntv.png           : rooftop sign (logo on dark, for an emissive panel)
flag_srh.png             : fan flag
"""
import os
from PIL import Image, ImageDraw, ImageFilter
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
ORANGE = (247, 107, 15)


def logo(n, box):
    lg = Image.open(os.path.join(LOGOS, f"logo-{n}.png")).convert("RGBA"); lg.thumbnail(box, Image.LANCZOS)
    return lg


def glow(W, H, c0, c1):
    im = Image.new("RGB", (W, H), c0)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse([W * 0.2, -H * 0.3, W * 0.8, H * 1.3], fill=255)
    im.paste(Image.new("RGB", (W, H), c1), (0, 0), g.filter(ImageFilter.GaussianBlur(W // 9)))
    return im


for name, n, c0, c1 in (("big_srh", "srh", (20, 6, 0), (140, 50, 0)), ("big_sec", "sec", (20, 6, 0), (120, 45, 5))):
    W, H = 2400, 1000
    im = glow(W, H, c0, c1)
    lg = logo(n, (760, 760)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
    im.save(os.path.join(UI, name + ".png"))

W, H = 4096, 160
im = Image.new("RGB", (W, H), (10, 10, 30)); d = ImageDraw.Draw(im)
names = ["suntv", "srh", "suntv", "ipl", "suntv", "srh"]
seg = W // len(names)
for i, n in enumerate(names):
    bg = ORANGE if n == "srh" else ((250, 250, 250) if n == "suntv" else (8, 12, 40))
    d.rectangle([i * seg, 0, (i + 1) * seg - 6, H], fill=bg)
    lg = logo(n, (seg - 120, H - 30))
    im.paste(lg, (i * seg + (seg - lg.width) // 2, (H - lg.height) // 2), lg)
im.save(os.path.join(UI, "led_srhsun.png"))

W, H = 1600, 900
im = Image.new("RGB", (W, H), (250, 250, 250))
lg = logo("suntv", (1400, 760)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
im.save(os.path.join(UI, "sign_suntv.png"))

W, H = 1500, 1000
im = Image.new("RGB", (W, H), ORANGE)
lg = logo("srh", (720, 720)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
im.save(os.path.join(UI, "flag_srh.png"))
print("ok")
