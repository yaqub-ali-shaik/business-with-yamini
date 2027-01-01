"""Reel 17 (loan insurance): loan paper, policy sheet, bank screen, calendar pages. Run with normal python.
APEX BANK and all insurers are invented; the loan is a SAMPLE (script: 15,000 premium, 14%, 5 years)."""
import os, calendar
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
INK = (30, 32, 40); GREY = (120, 122, 130); LINE = (205, 208, 215); BLUE = (18, 58, 140); RED = (190, 40, 40)
R = "\u20b9"


def f(s, w="Bold"):
    ft = ImageFont.truetype(__import__("bwy_paths").UI, s)
    __import__("bwy_paths").vary(ft, w)
    return ft


def micro(d, x0, x1, y, n, step=30, seed=1):
    import random
    r = random.Random(seed)
    for i in range(n):
        x = x0
        end = x1 if i < n - 1 else x0 + (x1 - x0) * 0.6
        while x < end - 30:
            w = r.randint(24, 100); d.rectangle([x, y + i * step, min(x + w, end), y + i * step + 9], fill=(186, 188, 196)); x += w + 12


W, H = 1240, 1754
# ---- loan paper; the insurance row centre is at y = 905 px, sign box y 1430-1600 (reel_ins17.py uses these)
im = Image.new("RGB", (W, H), (250, 249, 245)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 150], fill=BLUE); d.text((90, 38), "APEX BANK", font=f(66), fill="white")
d.text((90, 200), "Loan Agreement", font=f(70), fill=INK)
micro(d, 90, 1150, 320, 3)
rows = [("Loan amount", R + "2,00,000"), ("Interest rate", "14%"), ("Loan period", "5 years"), ("Insurance premium", R + "15,000"), ("Total loan", R + "2,15,000")]
for i, (a, b) in enumerate(rows):
    yc = 485 + i * 140
    d.line([90, yc + 70, 1150, yc + 70], fill=LINE, width=3)
    w = "Bold" if i >= 3 else "Medium"
    d.text((90, yc), a, font=f(56, w), fill=INK, anchor="lm"); d.text((1150, yc), b, font=f(56, w), fill=INK, anchor="rm")
micro(d, 90, 1150, 1180, 7, seed=4)
d.rectangle([640, 1430, 1150, 1600], outline=INK, width=4); d.text((895, 1635), "Borrower signature", font=f(34, "Medium"), fill=GREY, anchor="mm")
d.text((90, 1690), "SAMPLE", font=f(26, "Medium"), fill=GREY, anchor="lm")
im.save(os.path.join(OUT, "ins_loan.png"))
# ---- policy sheet
im = Image.new("RGB", (W, H), (244, 248, 244)); d = ImageDraw.Draw(im)
G = (12, 104, 84)
d.rectangle([0, 0, W, 420], fill=G); d.text((W / 2, 170), "INSURANCE", font=f(130), fill="white", anchor="mm"); d.text((W / 2, 310), "Policy form", font=f(70, "Medium"), fill=(210, 240, 228), anchor="mm")
d.text((90, 540), "Premium", font=f(70, "Medium"), fill=INK, anchor="lm"); d.text((1150, 540), R + "15,000", font=f(90), fill=G, anchor="rm")
micro(d, 90, 1150, 680, 12, 44, 7); micro(d, 90, 1150, 1290, 5, 44, 9)
d.text((90, 1690), "SAMPLE", font=f(26, "Medium"), fill=GREY, anchor="lm")
im.save(os.path.join(OUT, "ins_policy.png"))
# ---- bank software
im = Image.new("RGB", (1600, 1000), (236, 240, 247)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1600, 110], fill=BLUE); d.text((50, 55), "APEX BANK   Loan entry", font=f(48), fill="white", anchor="lm")
for i, (a, b) in enumerate(rows):
    y = 160 + i * 155
    on = i == 3
    d.text((60, y + 60), a, font=f(52, "Medium"), fill=INK, anchor="lm")
    d.rectangle([800, y, 1540, y + 120], fill=(255, 244, 205) if on else "white", outline=(200, 150, 20) if on else LINE, width=5)
    d.text((1510, y + 60), b, font=f(60), fill=INK, anchor="rm")
im.save(os.path.join(OUT, "ins_monitor.png"))
# ---- wall calendar pages
for fn, y, m, nm, col in (("ins_cal_dec", 2026, 12, "DECEMBER", (60, 66, 82)), ("ins_cal_jan", 2027, 1, "JANUARY", (178, 30, 36))):
    im = Image.new("RGB", (1000, 1200), (252, 251, 247)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1000, 260], fill=col); d.text((500, 100), nm, font=f(110), fill="white", anchor="mm"); d.text((500, 205), str(y), font=f(64, "Medium"), fill="white", anchor="mm")
    for c, s in enumerate("SMTWTFS"):
        d.text((100 + c * 133, 330), s, font=f(48), fill=RED if c == 0 else GREY, anchor="mm")
    for r, wk in enumerate(calendar.Calendar(6).monthdayscalendar(y, m)):
        for c, day in enumerate(wk):
            if not day:
                continue
            x, yy = 100 + c * 133, 440 + r * 130
            hot = m == 1 and day == 1
            if hot:
                d.ellipse([x - 58, yy - 58, x + 58, yy + 58], fill=RED)
            d.text((x, yy), str(day), font=f(62), fill="white" if hot else (RED if c == 0 else INK), anchor="mm")
    im.save(os.path.join(OUT, fn + ".png"))
# ---- insurance office fronts (glass, two desks, one plain poster)
for k, col in (("g", (8, 92, 62)), ("r", (176, 44, 28)), ("p", (92, 24, 110))):
    im = Image.new("RGB", (1600, 1160), (196, 208, 214)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1600, 150], fill=(238, 241, 243)); d.rectangle([0, 860, 1600, 1160], fill=(150, 146, 140))
    for x in range(120, 1600, 300):
        d.rectangle([x, 60, x + 160, 80], fill=(255, 255, 250))
    d.rectangle([90, 250, 760, 330], fill=col); d.text((425, 290), "INSURANCE", font=f(54), fill="white", anchor="mm")
    for x in (120, 520):
        d.rectangle([x, 640, x + 330, 670], fill=col); d.rectangle([x + 10, 670, x + 320, 880], fill=(232, 228, 220)); d.rectangle([x + 90, 540, x + 230, 640], fill=(36, 38, 46))
    d.rectangle([900, 300, 1130, 640], fill="white"); d.rectangle([900, 300, 1130, 420], fill=col); micro(d, 925, 1105, 460, 5, 32, 3)
    for x in (0, 800, 1185, 1585):
        d.rectangle([x, 0, x + 15, 1160], fill=(70, 74, 82))
    d.rectangle([0, 0, 1600, 16], fill=(70, 74, 82)); d.rectangle([1500, 560, 1518, 760], fill=(90, 92, 98))
    im.save(os.path.join(OUT, f"ins_front_{k}.png"))
print("ok")
