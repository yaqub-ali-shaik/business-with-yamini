"""In-world screens for reel 10 (auction hall). Normal Python (PIL).
auction_idle.png / auction_sold.png : stage LED wall (2.4:1)
purse_mi_on.png / purse_mi_off.png  : MI table monitor (16:9)
placard_<team>.png                  : table front placards
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
F = __import__("bwy_paths").UI
TEAMS = ["mi", "csk", "rcb", "kkr", "srh", "dc", "pbks", "rr", "gt", "lsg"]


def font(size, wt):
    f = ImageFont.truetype(F, size)
    try:
        __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception:
        pass
    return f


def logo(n, box):
    lg = Image.open(os.path.join(LOGOS, f"logo-{n}.png")).convert("RGBA"); lg.thumbnail(box, Image.LANCZOS)
    return lg


def centered(d, W, y, text, f, fill):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)


def glow_bg(W, H, c0, c1):
    im = Image.new("RGB", (W, H), c0)
    g = Image.new("L", (W, H), 0); dg = ImageDraw.Draw(g)
    dg.ellipse([W * 0.15, -H * 0.4, W * 0.85, H * 1.2], fill=255)
    g = g.filter(ImageFilter.GaussianBlur(W // 8))
    im.paste(Image.new("RGB", (W, H), c1), (0, 0), g)
    return im


W, H = 2400, 1000
im = glow_bg(W, H, (4, 6, 20), (18, 30, 80)); d = ImageDraw.Draw(im)
lg = logo("ipl", (620, 620)); lg = Image.merge("RGBA", (*Image.new("RGB", lg.size, (235, 240, 255)).split(), lg.getchannel("A"))); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2 - 40), lg)
centered(d, W, H - 170, "PLAYER AUCTION 2027", font(70, 700), (170, 190, 255))
im.save(os.path.join(UI, "auction_idle.png"))

im = glow_bg(W, H, (2, 10, 34), (0, 70, 160)); d = ImageDraw.Draw(im)
lg = logo("mi", (560, 560)); im.paste(lg, (int(W * 0.27) - lg.width // 2, (H - lg.height) // 2), lg)
d.text((W * 0.50, H * 0.30), "SOLD", font=font(360, 900), fill=(255, 255, 255))
im.save(os.path.join(UI, "auction_sold.png"))

for on in (True, False):
    W, H = 960, 540
    im = Image.new("RGB", (W, H), (0, 40, 110) if on else (6, 10, 18)); d = ImageDraw.Draw(im)
    lg = logo("mi", (300, 300))
    if not on:
        a = lg.getchannel("A").point(lambda v: v // 5); lg.putalpha(a)
    im.paste(lg, ((W - lg.width) // 2, 70), lg)
    centered(d, W, 410, "PURSE", font(64, 700), (200, 225, 255) if on else (50, 60, 80))
    im.save(os.path.join(UI, f"purse_mi_{'on' if on else 'off'}.png"))

for t in TEAMS + ["bcci"]:
    W, H = 900, 300
    im = Image.new("RGB", (W, H), (245, 245, 248))
    lg = logo(t, (240, 240)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
    im.save(os.path.join(UI, f"placard_{t}.png"))
W = H = 600
im = Image.new("RGB", (W, H), (255, 255, 255))
lg = logo("mi", (520, 520)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
im.save(os.path.join(UI, "paddle_mi.png"))
print("ok")

# --- real photos (added 2026-12-17): Pathirana on the SOLD screen, RCB champions wall
PH = os.path.join(UI, "..", "photos")
W, H = 2400, 1000
im = glow_bg(W, H, (2, 10, 34), (0, 70, 160)); d = ImageDraw.Draw(im)
p = Image.open(os.path.join(PH, "pathirana_kkr.png")).convert("RGBA").crop((0, 0, 600, 640))
p = p.resize((int(600 * H / 640), H), Image.LANCZOS)
im.paste(p, (230, 0), p)
lg = logo("mi", (380, 380)); im.paste(lg, (1420, 90), lg)
d.text((1330, 470), "SOLD", font=font(300, 900), fill=(255, 255, 255))
im.save(os.path.join(UI, "auction_sold.png"))

im = glow_bg(W, H, (30, 4, 6), (150, 20, 25)); d = ImageDraw.Draw(im)
k = Image.open(os.path.join(PH, "kohli_rcb.png")).convert("RGBA").crop((150, 0, 900, 760))
k = k.resize((int(750 * H / 760), H), Image.LANCZOS)
im.paste(k, (120, 0), k)
lg = logo("rcb", (330, 330)); im.paste(lg, (1500, 60), lg)
d.text((1240, 470), "CHAMPIONS", font=font(170, 900), fill=(255, 215, 120))
d.text((1530, 690), "2025", font=font(170, 900), fill=(255, 255, 255))
im.save(os.path.join(UI, "rcb_champs.png"))
print("photos ok")
