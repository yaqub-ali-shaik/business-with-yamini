"""Reel 19 (forgotten bank money): passbooks, year calendar, ID card, phone screens. Run with normal python.
APEX BANK and every name/number here are invented samples."""
import os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
INK = (30, 32, 40); GREY = (120, 122, 130); LINE = (205, 208, 215); BLUE = (18, 58, 140); GREEN = (20, 130, 80)
R = "\u20b9"


def f(s, w="Bold"):
    ft = ImageFont.truetype(__import__("bwy_paths").UI, s); __import__("bwy_paths").vary(ft, w); return ft


def save(im, n):
    im.save(os.path.join(OUT, "b19_" + n + ".png"))


# ---- father's photo, cropped to head and shoulders (father_photo19.py renders b19_father_full.png)
_p = Image.open(os.path.join(OUT, "b19_father_full.png")).convert("RGB"); _w, _h = _p.size
save(_p.crop((int(_w * .20), int(_h * .16), int(_w * .80), int(_h * .76))), "father")
# ---- stylised cash note (invented design, not a copy of a real note)
im = Image.new("RGB", (1200, 860), (150, 156, 138)); d = ImageDraw.Draw(im)
for i in range(0, 1200, 24):
    d.line([i, 0, i + 200, 860], fill=(142, 149, 130), width=5)
d.rectangle([40, 40, 1160, 820], outline=(84, 92, 78), width=12)
d.ellipse([720, 200, 1010, 660], fill=(116, 124, 108), outline=(84, 92, 78), width=10)
d.text((90, 170), R + "500", font=f(190), fill=(62, 72, 60), anchor="lm"); d.text((90, 700), "500", font=f(120), fill=(84, 92, 78), anchor="lm"); d.rectangle([600, 40, 624, 820], fill=(60, 110, 84))
save(im, "note")
# ---- passbook covers (105 x 150 mm)
for n, bank, col in (("cover_a", "APEX BANK", (22, 52, 112)), ("cover_b", "GODAVARI BANK", (120, 34, 30)), ("cover_c", "DECCAN BANK", (26, 92, 66))):
    im = Image.new("RGB", (1050, 1500), col); d = ImageDraw.Draw(im)
    lt = tuple(min(255, c + 150) for c in col)
    d.rectangle([50, 50, 1000, 1450], outline=lt, width=6)
    d.text((525, 330), bank, font=f(104), fill=(235, 225, 195), anchor="mm")
    d.text((525, 640), "PASS BOOK", font=f(120), fill=(235, 225, 195), anchor="mm")
    d.text((525, 780), "Savings account", font=f(56, "Medium"), fill=lt, anchor="mm")
    d.rectangle([150, 1010, 900, 1280], fill=(228, 220, 198))
    d.text((190, 1085), "K. Ramesh", font=f(74), fill=INK, anchor="lm"); d.text((190, 1195), "A/c  XXXX 4821", font=f(54, "Medium"), fill=(80, 80, 85), anchor="lm")
    save(im, n)

# ---- open passbook (two pages, 210 x 150 mm); entries stop in 2016
im = Image.new("RGB", (2100, 1500), (186, 174, 146)); d = ImageDraw.Draw(im)
d.rectangle([1046, 0, 1054, 1500], fill=(200, 190, 165))
d.text((90, 110), "APEX BANK", font=f(62), fill=BLUE, anchor="lm"); d.text((90, 200), "K. Ramesh   XXXX 4821", font=f(46, "Medium"), fill=INK, anchor="lm")
rows = [("12 MAR 2015", "6,000", "31,500"), ("08 JUL 2015", "4,500", "36,000"), ("21 NOV 2015", "7,000", "43,000"), ("15 FEB 2016", "5,000", "48,000")]
for i, h in enumerate(("Date", "Deposit", "Balance")):
    d.text((90 if i == 0 else (660 if i == 1 else 990), 320), h, font=f(44), fill=GREY, anchor="lm" if i == 0 else "rm")
for k in range(9):
    y = 370 + k * 120; d.line([90, y, 990, y], fill=(140, 130, 106), width=3)
    if k < 4:
        a, b, c = rows[k]
        d.text((90, y + 62), a, font=f(46, "Medium"), fill=INK, anchor="lm"); d.text((660, y + 62), b, font=f(46, "Medium"), fill=INK, anchor="rm"); d.text((990, y + 62), c, font=f(50), fill=INK, anchor="rm")
for k in range(10):
    y = 250 + k * 120; d.line([1110, y, 2010, y], fill=(140, 130, 106), width=3)
save(im, "open")

# ---- year pages for the wall calendar
for y in list(range(2016, 2037)):
    im = Image.new("RGB", (900, 1100), (252, 250, 244)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 900, 90], fill=(178, 30, 36)); d.text((450, 330), str(y), font=f(300), fill=INK, anchor="mm")
    for m in range(12):
        c, r = m % 4, m // 4; x0, y0 = 60 + c * 205, 560 + r * 170
        d.rectangle([x0, y0, x0 + 165, y0 + 24], fill=(178, 30, 36))
        for q in range(20):
            d.rectangle([x0 + (q % 7) * 24, y0 + 40 + (q // 7) * 28, x0 + (q % 7) * 24 + 13, y0 + 52 + (q // 7) * 28], fill=(150, 152, 160))
    save(im, f"y{y}")

# ---- ID card (generic sample, no emblem)
im = Image.new("RGB", (1712, 1080), (138, 164, 182)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1712, 170], fill=(38, 84, 134)); d.text((70, 88), "PAN", font=f(110), fill="white", anchor="lm"); d.text((1640, 88), "SAMPLE", font=f(60, "Medium"), fill=(200, 220, 240), anchor="rm")
try:
    p = Image.open(os.path.join(OUT, "b19_father.png")).convert("RGB"); w, h = p.size; p = p.resize((400, 500)); im.paste(p, (70, 260))
except FileNotFoundError:
    d.rectangle([70, 260, 470, 760], fill=(150, 160, 170))
d.text((540, 330), "K. RAMESH", font=f(100), fill=INK, anchor="lm"); d.text((540, 470), "Date of birth", font=f(54, "Medium"), fill=(80, 90, 105), anchor="lm")
d.text((540, 560), "14 / 08 / 1958", font=f(96), fill=INK, anchor="lm"); d.text((540, 730), "ABCDE1234F", font=f(120), fill=INK, anchor="lm")
save(im, "pan")

# ---- phone screens 900 x 1957
W, H = 900, 1957


def base(bar="UDGAM"):
    im = Image.new("RGB", (W, H), (243, 246, 250)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(20, 24, 34)); d.text((60, 48), "9:41", font=f(38), fill="white", anchor="lm")
    d.rounded_rectangle([40, 115, W - 40, 205], 45, fill="white", outline=LINE, width=3); d.text((W / 2, 160), "udgam.rbi.org.in", font=f(42, "Medium"), fill=INK, anchor="mm")
    d.rectangle([0, 235, W, 385], fill=BLUE); d.text((50, 310), bar, font=f(76), fill="white", anchor="lm")
    return im, d


def form(name, bank, pid, press=False):
    im, d = base()
    for i, (lab, v) in enumerate((("Name", name), ("Bank", bank), ("PAN / Date of birth", pid))):
        y = 470 + i * 320
        d.text((50, y), lab, font=f(54, "Medium"), fill=GREY, anchor="lm")
        d.rounded_rectangle([50, y + 50, W - 50, y + 210], 22, fill="white", outline=BLUE if v else LINE, width=6)
        d.text((90, y + 130), v, font=f(76), fill=INK, anchor="lm")
    d.rounded_rectangle([50, 1470, W - 50, 1650], 30, fill=(12, 40, 105) if press else BLUE); d.text((W / 2, 1560), "Search", font=f(84), fill="white", anchor="mm")
    d.text((W / 2, 1870), "SAMPLE", font=f(34, "Medium"), fill=(170, 174, 184), anchor="mm")
    return im


N_, B_, P_ = "K. Ramesh", "Apex Bank", "14/08/1958"
save(form("", "", ""), "s0"); save(form("K. Ra", "", ""), "s1"); save(form(N_, "", ""), "s2"); save(form(N_, B_, ""), "s3"); save(form(N_, B_, P_), "s4"); save(form(N_, B_, P_, True), "s5")
im, d = base()
d.rounded_rectangle([40, 470, W - 40, 1120], 30, fill="white", outline=GREEN, width=8)
d.text((90, 570), "1 account found", font=f(66), fill=GREEN, anchor="lm"); d.line([90, 650, W - 90, 650], fill=LINE, width=4)
for i, t in enumerate(("K. Ramesh", "Apex Bank", "Hyderabad")):
    d.text((90, 750 + i * 125), t, font=f(80 if i == 0 else 66, "Bold" if i == 0 else "Medium"), fill=INK, anchor="lm")
d.text((W / 2, 1870), "SAMPLE", font=f(34, "Medium"), fill=(170, 174, 184), anchor="mm")
save(im, "s6")
# family group chat: before / after the video is sent
for n, sent in (("c0", 0), ("c1", 1), ("c2", 2)):
    im = Image.new("RGB", (W, H), (232, 226, 216)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(14, 60, 54)); d.rectangle([0, 90, W, 270], fill=(18, 88, 78)); d.ellipse([50, 120, 170, 240], fill=(230, 190, 110)); d.text((205, 180), "Family", font=f(76), fill="white", anchor="lm")
    for y, w_ in ((340, 480), (500, 380)):
        d.rounded_rectangle([40, y, 40 + w_, y + 120], 28, fill="white"); d.rectangle([80, y + 40, 40 + w_ - 60, y + 56], fill=(190, 192, 198)); d.rectangle([80, y + 72, 40 + w_ - 160, y + 88], fill=(190, 192, 198))
    if sent:
        d.rounded_rectangle([250, 690, 860, 1500], 34, fill=(214, 246, 200)); d.rounded_rectangle([275, 715, 835, 1420], 22, fill=(26, 40, 70))
        try:
            p = Image.open(os.path.join(OUT, "b19_cover_a.png")).resize((330, 471)); im.paste(p, (390, 830))
        except FileNotFoundError:
            pass
        d.ellipse([485, 995, 625, 1135], fill="white"); d.polygon([(535, 1025), (535, 1105), (598, 1065)], fill=(26, 40, 70))
        c = (60, 150, 230) if sent == 2 else (140, 146, 150)
        for dx in ((0, 26) if sent == 2 else (0,)):
            d.line([(760 + dx, 1462), (774 + dx, 1478), (800 + dx, 1444)], fill=c, width=7)
    d.rounded_rectangle([40, 1760, 740, 1880], 60, fill="white"); d.ellipse([765, 1760, 885, 1880], fill=(18, 140, 110)); d.polygon([(803, 1790), (803, 1850), (858, 1820)], fill="white")
    save(im, n)
# the real public page of the site, if the screenshot was taken
src = os.environ.get("UDGAM_SHOT")
if src and os.path.exists(src):
    im = Image.open(src).convert("RGB"); w, h = im.size; k = W / w; im = im.resize((W, int(h * k)), Image.LANCZOS)
    b, d = base(); c = Image.new("RGB", (W, H), "white"); c.paste(b.crop((0, 0, W, 225)), (0, 0)); c.paste(im, (0, 225)); save(c, "site")
print("ok")
