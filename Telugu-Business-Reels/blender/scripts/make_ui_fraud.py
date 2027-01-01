"""Reel 18 (OTP fraud): phone screens, papers, bank screen. Normal python. APEX BANK is invented; amounts are the script's example."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
INK = (30, 32, 40); GREY = (120, 122, 130); LINE = (205, 208, 215); BLUE = (18, 58, 140); RED = (200, 34, 34); GREEN = (16, 140, 74)
R = "\u20b9"


def f(s, w="Bold"):
    ft = ImageFont.truetype(__import__("bwy_paths").UI, s); __import__("bwy_paths").vary(ft, w); return ft


def micro(d, x0, x1, y, n, step=44, seed=1):
    import random
    r = random.Random(seed)
    for i in range(n):
        x = x0; end = x1 if i < n - 1 else x0 + (x1 - x0) * 0.6
        while x < end - 30:
            w = r.randint(30, 120); d.rectangle([x, y + i * step, min(x + w, end), y + i * step + 11], fill=(186, 188, 196)); x += w + 14


def save(im, n):
    im.save(os.path.join(OUT, n + ".png"))


W, H = 920, 2000                                   # phone screens
def scr(bg):
    im = Image.new("RGB", (W, H), bg); return im, ImageDraw.Draw(im)
# debit alert
im, d = scr((22, 30, 52))
d.text((W / 2, 330), "10:42", font=f(200, "Medium"), fill="white", anchor="mm")
d.rounded_rectangle([40, 620, W - 40, 1230], 56, fill=(245, 246, 250))
d.text((95, 700), "APEX BANK", font=f(58), fill=BLUE, anchor="lm"); d.text((W - 95, 700), "now", font=f(46, "Medium"), fill=GREY, anchor="rm")
d.text((W / 2, 890), "- " + R + "10,000", font=f(168), fill=RED, anchor="mm")
d.text((W / 2, 1050), "debited from", font=f(66, "Medium"), fill=INK, anchor="mm"); d.text((W / 2, 1135), "your account", font=f(66, "Medium"), fill=INK, anchor="mm")
save(im, "fr_debit")
# dial pad, 0..4 digits typed
for n in range(5):
    im, d = scr((250, 250, 252))
    d.text((W / 2, 400), "1930"[:n], font=f(270), fill=INK, anchor="mm")
    for i, k in enumerate("123456789*0#"):
        r, c = divmod(i, 3); x, y = 190 + c * 270, 760 + r * 250; hot = n and k == "1930"[n - 1]
        d.ellipse([x - 105, y - 105, x + 105, y + 105], fill=(120, 170, 255) if hot else (228, 230, 236)); d.text((x, y), k, font=f(104, "Medium"), fill=INK, anchor="mm")
    d.ellipse([W / 2 - 110, 1690, W / 2 + 110, 1910], fill=(40, 190, 90)); d.text((W / 2, 1800), "CALL", font=f(58), fill="white", anchor="mm")
    save(im, f"fr_dial{n}")
# family phone: the helpline saved as a contact
im, d = scr((240, 244, 250)); d.rectangle([0, 0, W, 620], fill=BLUE); d.text((W / 2, 330), "1930", font=f(300), fill="white", anchor="mm")
d.text((W / 2, 780), "Cyber Helpline", font=f(100), fill=INK, anchor="mm"); d.rounded_rectangle([180, 980, W - 180, 1180], 90, fill=(40, 190, 90)); d.text((W / 2, 1080), "CALL", font=f(90), fill="white", anchor="mm"); save(im, "fr_save")
# the two phones on the table: hers and the thief's
im, d = scr((236, 241, 250)); d.rectangle([0, 0, W, 330], fill=BLUE); d.text((W / 2, 190), "APEX BANK", font=f(120), fill="white", anchor="mm")
d.text((W / 2, 800), R + "10,000", font=f(190), fill=INK, anchor="mm"); d.text((W / 2, 1010), "sending", font=f(100, "Medium"), fill=RED, anchor="mm"); micro(d, 120, 800, 1300, 6, 70, 3); save(im, "fr_send")
im, d = scr((34, 6, 8)); d.ellipse([W / 2 - 210, 420, W / 2 + 210, 840], fill=(120, 18, 20)); d.text((W / 2, 630), "?", font=f(330), fill=(255, 210, 205), anchor="mm")
d.text((W / 2, 1060), "UNKNOWN", font=f(140), fill=(255, 210, 205), anchor="mm"); d.text((W / 2, 1220), "ACCOUNT", font=f(140), fill=(255, 210, 205), anchor="mm"); save(im, "fr_thief")
# papers
W, H = 1240, 1754
def paper(name, col, head, big, rows):
    im = Image.new("RGB", (W, H), (250, 249, 245)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 210], fill=col); d.text((W / 2, 105), head, font=f(100), fill="white", anchor="mm")
    if big: d.text((W / 2, 430), big, font=f(250), fill=col, anchor="mm")
    y0 = 700 if big else 380
    for i, (a, b) in enumerate(rows):
        y = y0 + i * 150; d.line([90, y + 75, 1150, y + 75], fill=LINE, width=3)
        d.text((90, y), a, font=f(62, "Medium"), fill=INK, anchor="lm"); d.text((1150, y), b, font=f(66), fill=INK, anchor="rm")
    micro(d, 90, 1150, y0 + len(rows) * 150 + 20, 5, 44, 5); d.text((90, 1700), "SAMPLE", font=f(26, "Medium"), fill=GREY, anchor="lm")
    save(im, name)
ex = [("Amount lost", R + "10,000"), ("Complaint", "OTP fraud")]
paper("fr_claim", BLUE, "FRAUD CLAIM", "", [("Amount lost", R + "10,000"), ("Claim", R + "8,500")])
paper("fr_claim50", BLUE, "FRAUD CLAIM", "", [("Amount lost", R + "60,000"), ("Claim", "Not covered")])
paper("fr_c1", (168, 34, 30), "COMPLAINT 1", "1930", ex); paper("fr_c2", BLUE, "COMPLAINT 2", "BANK", ex)
# bank screen
for n, (t, c) in enumerate((("ACTIVE", GREEN), ("BLOCKED", RED))):
    im = Image.new("RGB", (1600, 1000), (236, 240, 247)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1600, 130], fill=BLUE); d.text((50, 65), "APEX BANK   Account", font=f(64), fill="white", anchor="lm")
    d.text((60, 260), "Savings account", font=f(66, "Medium"), fill=INK, anchor="lm"); d.text((1540, 260), "XXXX 4127", font=f(66), fill=INK, anchor="rm")
    d.rounded_rectangle([60, 400, 1540, 850], 40, fill=c); d.text((800, 625), t, font=f(270), fill="white", anchor="mm"); save(im, f"fr_mon{n}")
print("ok")
