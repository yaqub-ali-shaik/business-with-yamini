"""Reel 24 (Blinkit) artwork: logo stickers, Rs 5 coin face, app screens, chips packets, calendar pages, chat.
Real: the Blinkit logo (Wikimedia Commons, public domain). The app screens are our own sample layout; chips brands and prices are INVENTED."""
import os, math, calendar
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); OUT = os.path.join(A, "ui")
FU = __import__("bwy_paths").UI
YEL = (248, 203, 70); INK = (28, 28, 30); GREY = (110, 112, 118); GRN = (12, 131, 31); LINE = (230, 231, 235)
LOGO = Image.open(os.path.join(A, "logos", "blinkit.png")).convert("RGBA"); LOGO = LOGO.crop(LOGO.getchannel("A").getbbox())
_px = LOGO.load()                               # on yellow the brand sets "blink" in black
for _y in range(LOGO.height):
    for _x in range(LOGO.width):
        r, g, b, a = _px[_x, _y]
        if r > 150: _px[_x, _y] = (24, 24, 24, a)
def f(s, w="Bold"):
    ft = ImageFont.truetype(FU, s)
    try: __import__("bwy_paths").vary(ft, w)
    except Exception: pass
    return ft
def save(im, n): im.save(f"{OUT}/r24_{n}.png")
def logo_on(w, h, bg, frac=.78, name=None):
    im = Image.new("RGB", (w, h), bg); lw = int(w * frac); lh = int(LOGO.height * lw / LOGO.width); l = LOGO.resize((lw, lh), Image.LANCZOS); im.paste(l, ((w - lw) // 2, (h - lh) // 2), l); save(im, name)
logo_on(1024, 1024, YEL, .80, "bag"); logo_on(1024, 1200, (196, 150, 98), .74, "paper"); logo_on(2400, 700, YEL, .62, "sign")
# coin face
N = 1024; im = Image.new("RGB", (N, N), (196, 160, 84)); d = ImageDraw.Draw(im); c = N // 2
d.ellipse([10, 10, N - 10, N - 10], outline=(238, 208, 130), width=34); d.ellipse([52, 52, N - 52, N - 52], outline=(120, 90, 36), width=7)
for k in range(72): a = k * math.pi / 36; x, y = c + 432 * math.cos(a), c + 432 * math.sin(a); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(240, 212, 140))
for off, col in ((9, (104, 76, 28)), (0, (250, 226, 160))): d.text((c + off, c - 20 + off), "₹5", font=f(470, "Heavy"), fill=col, anchor="mm")
save(im, "coin")
# chips packets: invented brands
PK = {"kruncho": ("KRUNCHO", "Classic Salted", (206, 32, 40), (255, 214, 70)), "tikha": ("TIKHA POP", "Masala Magic", (24, 92, 190), (255, 170, 40)), "alooji": ("ALOO-JI", "Classic Salted", (244, 150, 24), (120, 20, 30)),
      "crispa": ("CRISPA", "Cream & Onion", (24, 140, 74), (240, 246, 200)), "namkin": ("NAMKIN CO", "Tangy Tomato", (170, 30, 100), (255, 200, 80)), "desi": ("DESI BITE", "Chilli Lime", (96, 44, 150), (190, 235, 80))}
def packet(k):
    t, s, bg, ac = PK[k]; W, H = 700, 1000; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    for r in range(9): d.pieslice([-300 - r * 20, 330 + r * 4, W + 300 + r * 20, 1500 - r * 6], 180, 360, fill=tuple(int(b + (a_ - b) * (.10 + r * .10)) for a_, b in zip(ac, bg)))
    fs = 150
    while d.textlength(t, font=f(fs, "Heavy")) > W - 90: fs -= 4
    d.text((W / 2 + 6, 236), t, font=f(fs, "Heavy"), fill=tuple(int(v * .35) for v in bg), anchor="mm"); d.text((W / 2, 230), t, font=f(fs, "Heavy"), fill="white", anchor="mm"); d.text((W / 2, 350), "POTATO CHIPS", font=f(46), fill="white", anchor="mm")
    for i, (x, y, r, a) in enumerate(((250, 660, 130, 20), (450, 620, 140, -25), (350, 760, 150, 5), (520, 780, 105, 40), (190, 800, 100, -30))):
        ch = Image.new("RGBA", (400, 400)); q = ImageDraw.Draw(ch); q.ellipse([200 - r, 200 - r * .60, 200 + r, 200 + r * .60], fill=(247, 205, 96, 255), outline=(196, 128, 36, 255), width=8); q.arc([200 - r * .7, 200 - r * .5, 200 + r * .7, 200 + r * .4], 200, 330, fill=(255, 236, 170, 255), width=12)
        [q.arc([200 - r * .8, 200 - r * .6 + j * r * .22, 200 + r * .8, 200 + r * .3 + j * r * .22], 215, 325, fill=(226, 172, 62, 255), width=6) for j in range(4)]; ch = ch.rotate(a, resample=Image.BICUBIC); sh = Image.new("RGBA", ch.size, (0, 0, 0, 0)); sh.putalpha(ch.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: v // 2)); im.paste(sh, (x - 192, y - 188), sh); im.paste(ch, (x - 200, y - 200), ch)
    d.text((W / 2, 940), f"{s}  ·  82 g", font=f(42), fill="white", anchor="mm")
    for y in (0, H - 40): d.rectangle([0, y, W, y + 40], fill=tuple(int(v * .8) for v in bg)); [d.line([x, y, x, y + 40], fill=bg, width=3) for x in range(0, W, 14)]
    save(im, "pk_" + k); return im
P = {k: packet(k) for k in PK}
# app screens (sample layout)
W, H = 1080, 2340
def header(d, im, q, cur=False):
    d.rectangle([0, 0, W, 470], fill=YEL); d.text((70, 48), "8:10", font=f(44), fill=INK); l = LOGO.resize((330, int(330 * LOGO.height / LOGO.width)), Image.LANCZOS); im.paste(l, (70, 150), l)
    d.rounded_rectangle([50, 290, W - 50, 430], 34, fill="white"); d.ellipse([92, 332, 136, 376], outline=INK, width=8); d.line([130, 372, 152, 396], fill=INK, width=9)
    d.text((190, 360), q or "Search", font=f(64 if q else 56, "Bold" if q else "Regular"), fill=INK if q else GREY, anchor="lm")
    if cur: x = 196 + (d.textlength(q, font=f(64)) if q else 0); d.line([x, 322, x, 398], fill=GRN, width=7)
def typing(k):
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im); q = "chips"[:k]
    if k > 1:
        for i, t in enumerate(("chips", "chips combo", "chips party pack")[: 3]): d.text((190, 580 + i * 130), t, font=f(54, "Regular"), fill=GREY, anchor="lm"); d.line([60, 645 + i * 130, W - 60, 645 + i * 130], fill=LINE, width=3)
    header(d, im, q, True); d.rectangle([0, 1500, W, H], fill=(208, 211, 218))
    for r, row in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
        kw = 100; x0 = (W - len(row) * 106) / 2
        for i, c_ in enumerate(row):
            on = k and c_ == "chips"[k - 1]; x = x0 + i * 106; y = 1540 + r * 170; d.rounded_rectangle([x + 4, y, x + kw, y + 140], 16, fill=(255, 214, 80) if on else "white"); d.text((x + 52, y + 70), c_, font=f(58, "Regular"), fill=INK, anchor="mm")
    d.rounded_rectangle([260, 2060, 820, 2190], 16, fill="white"); save(im, f"type{k}")
for k in range(6): typing(k)
ITEMS = [("kruncho", "Kruncho Classic Salted", 50, 1), ("tikha", "Tikha Pop Masala", 45, 1), ("namkin", "Namkin Co Tomato", 40, 0), ("desi", "Desi Bite Chilli", 35, 0), ("alooji", "Aloo-Ji Classic Salted", 30, 0), ("crispa", "Crispa Cream & Onion", 35, 0)]
CH, CW = 920, 505
def page(hi=0, press=False):
    im = Image.new("RGB", (W, 3 * CH + 60), (244, 245, 247)); d = ImageDraw.Draw(im)
    for i, (k, n, pr, ad) in enumerate(ITEMS):
        x = 25 + (i % 2) * 525; y = 30 + (i // 2) * CH; dim = hi and not ad
        d.rounded_rectangle([x, y, x + CW, y + CH - 30], 34, fill="white", outline=(YEL if hi and ad else LINE), width=14 if hi and ad else 3)
        p = P[k].resize((340, 486), Image.LANCZOS); im.paste(p, (x + (CW - 340) // 2, y + 40)); d.text((x + 34, y + 575), n if d.textlength(n, font=f(40)) < CW - 50 else n[:19] + "…", font=f(40), fill=INK, anchor="lm"); d.text((x + 34, y + 635), "82 g", font=f(38, "Regular"), fill=GREY, anchor="lm"); d.text((x + 34, y + 760), f"₹{pr}", font=f(78, "Heavy"), fill=INK, anchor="lm")
        on = press and i == 0; d.rounded_rectangle([x + CW - 215, y + 710, x + CW - 34, y + 812], 22, fill=GRN if on else (240, 250, 242), outline=GRN, width=5); d.text((x + CW - 124, y + 761), "ADD", font=f(48), fill="white" if on else GRN, anchor="mm")
        if ad: d.rounded_rectangle([x + 26, y + 26, x + 132, y + 92], 14, fill=YEL if hi else (228, 230, 234)); d.text((x + 79, y + 59), "Ad", font=f(44), fill=INK if hi else GREY, anchor="mm")
        if dim: ov = Image.new("RGB", (CW, CH - 30), (244, 245, 247)); im.paste(Image.blend(im.crop((x, y, x + CW, y + CH - 30)), ov, .55), (x, y))
    return im
PG = {n: page(*a) for n, a in (("res", (0,)), ("hi", (1,)))}
def results(src, off, name):
    im = Image.new("RGB", (W, H), (244, 245, 247)); im.paste(PG[src], (0, 490 - off)); d = ImageDraw.Draw(im); header(d, im, "chips"); save(im, name)
results("res", 0, "res"); results("hi", 0, "hi")
for k in range(25): u = k / 24; u = u * u * (3 - 2 * u); results("res", int(u * 940), f"scr{k:02d}")
im = Image.open(f"{OUT}/r24_scr24.png"); d = ImageDraw.Draw(im); y = 490 - 940 + 30 + 2 * CH; d.rounded_rectangle([25, y, 25 + CW, y + CH - 30], 34, outline=GRN, width=16); save(im, "pick")
# calendar pages, 2026
for m in (7, 8, 9):
    im = Image.new("RGB", (900, 1100), "white"); d = ImageDraw.Draw(im); d.rectangle([0, 0, 900, 270], fill=(200, 34, 40)); d.text((450, 120), calendar.month_name[m].upper(), font=f(104, "Heavy"), fill="white", anchor="mm"); d.text((450, 218), "2026", font=f(58), fill="white", anchor="mm")
    for i, w in enumerate("SMTWTFS"): d.text((90 + i * 120, 340), w, font=f(46), fill=(200, 34, 40) if i == 0 else GREY, anchor="mm")
    for r, wk in enumerate(calendar.Calendar(6).monthdayscalendar(2026, m)): [d.text((90 + i * 120, 450 + r * 118), str(v), font=f(56), fill=(200, 34, 40) if i == 0 else INK, anchor="mm") for i, v in enumerate(wk) if v]
    save(im, f"cal{m}")
# shelf price tags and "Ad" tag
for n, t, bg, fg in (("tag50", "₹50", "white", INK), ("tag30", "₹30", "white", GRN), ("tagad", "Ad", YEL, INK)):
    im = Image.new("RGB", (600, 320), bg); d = ImageDraw.Draw(im); d.text((300, 160), t, font=f(210, "Heavy"), fill=fg, anchor="mm"); save(im, n)
# family chat: the video is shared
def chat(k):
    im = Image.new("RGB", (W, H), (236, 229, 221)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 300], fill=(7, 94, 84)); d.text((70, 48), "8:12", font=f(44), fill="white"); d.ellipse([60, 140, 190, 270], fill=(200, 220, 215)); d.text((125, 205), "F", font=f(70), fill=(7, 94, 84), anchor="mm"); d.text((225, 205), "Family", font=f(66), fill="white", anchor="lm")
    if k:
        d.rounded_rectangle([210, 420, 1030, 1840], 40, fill=(220, 248, 198)); th = Image.new("RGB", (760, 1290), YEL); l = LOGO.resize((600, int(600 * LOGO.height / LOGO.width)), Image.LANCZOS); th.paste(l, (80, 250), l); co = Image.open(f"{OUT}/r24_coin.png").resize((460, 460), Image.LANCZOS); mk = Image.new("L", (460, 460), 0); ImageDraw.Draw(mk).ellipse([2, 2, 458, 458], fill=255); th.paste(co, (150, 620), mk); q = ImageDraw.Draw(th, "RGBA"); q.ellipse([290, 760, 470, 940], fill=(0, 0, 0, 170)); q.polygon([(350, 800), (350, 900), (432, 850)], fill="white"); im.paste(th, (240, 450)); d.text((990, 1795), "8:12 ✓✓".replace("✓✓", ""), font=f(38, "Regular"), fill=GREY, anchor="rm")
    d.rounded_rectangle([40, 2130, W - 200, 2270], 70, fill="white"); d.ellipse([W - 175, 2130, W - 35, 2270], fill=(7, 140, 110)); save(im, f"chat{k}")
chat(0); chat(1)
S = Image.new("RGB", (2300, 1000), "grey"); x = 0
for n in ("bag", "paper", "coin", "pk_kruncho", "pk_alooji", "type3", "res", "hi", "scr12", "pick", "cal7", "chat1"):
    i = Image.open(f"{OUT}/r24_{n}.png").convert("RGB"); i.thumbnail((380, 490)); S.paste(i, (x % 2280, (x // 2280) * 500)); x += 380
S.save(os.environ["SHEET"], quality=88)
