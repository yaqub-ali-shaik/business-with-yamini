"""In-world screens for reel 09 (normal Python): stadium big screen and a ticket-refund phone screen (generic, no real app)."""
import os
from PIL import Image, ImageDraw, ImageFont
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
F = __import__("bwy_paths").UI


def font(size, wt):
    f = ImageFont.truetype(F, size)
    try:
        __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception:
        pass
    return f


def centered(d, W, y, text, f, fill):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)


# big screen: 2.4 : 1
W, H = 2400, 1000
im = Image.new("RGB", (W, H), (6, 8, 22)); d = ImageDraw.Draw(im)
for k, n in enumerate(("logo-rcb", "logo-kkr")):
    lg = Image.open(os.path.join(LOGOS, n + ".png")).convert("RGBA"); lg.thumbnail((300, 300))
    im.paste(lg, (int(W * (0.3 + 0.4 * k)) - lg.width // 2, 90), lg)
centered(d, W, 470, "MATCH ABANDONED", font(190, 800), (255, 255, 255))
centered(d, W, 720, "DUE TO RAIN", font(110, 600), (120, 190, 255))
im.save(os.path.join(UI, "big_abandoned.png"))

# phone: refund screen (generic ticket app)
W, H = 540, 1170
im = Image.new("RGB", (W, H), (245, 246, 250)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 150], fill=(25, 30, 60))
d.text((36, 70), "My Tickets", font=font(44, 700), fill=(255, 255, 255))
d.rounded_rectangle([30, 200, W - 30, 640], 28, fill=(255, 255, 255), outline=(225, 228, 235), width=3)
for k, n in enumerate(("logo-rcb", "logo-kkr")):
    lg = Image.open(os.path.join(LOGOS, n + ".png")).convert("RGBA"); lg.thumbnail((120, 120))
    im.paste(lg, (90 + k * 240, 235), lg)
d.text((220, 270), "vs", font=font(40, 600), fill=(90, 95, 110))
d.text((60, 400), "Bengaluru · Night match", font=font(30, 500), fill=(90, 95, 110))
d.text((60, 450), "2 tickets · Stand C", font=font(30, 500), fill=(90, 95, 110))
d.rounded_rectangle([60, 520, W - 60, 600], 18, fill=(225, 245, 232))
d.text((90, 540), "Match abandoned", font=font(32, 700), fill=(20, 120, 60))
d.rounded_rectangle([30, 690, W - 30, 900], 28, fill=(20, 140, 70))
d.text((60, 730), "Refund initiated", font=font(46, 800), fill=(255, 255, 255))
d.text((60, 800), "Money will reach your account", font=font(28, 500), fill=(220, 255, 230))
im.save(os.path.join(UI, "phone_refund.png"))
print("ok")
