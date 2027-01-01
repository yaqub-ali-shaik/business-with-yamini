"""In-world screens for reel 22 (Bigg Boss Telugu money). Normal Python.
Nagarjuna photo: Bollywood Hungama, CC BY 3.0 (Commons). Logos: editorial use. See assets/photos/bigg22/CREDITS.md"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops, ImageEnhance
H0 = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(H0, "..", "assets", "ui"); PH = os.path.join(H0, "..", "assets", "photos", "bigg22")


def font(s, wt=900):
    f = ImageFont.truetype(__import__("bwy_paths").UI, s)
    try: __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception: pass
    return f


def save(im, n): im.convert("RGB").save(os.path.join(UI, "r22_" + n + ".png"))
def text(im, s, cx, cy, size, col, wt=900, f=None): ImageDraw.Draw(im).text((cx, cy), s, font=f or font(size, wt), fill=col, anchor="mm")
def put(im, lg, cx, cy): im.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)


def glow(W, H, c0, c1, cx=.5, cy=.5, r=.55):
    im = Image.new("RGB", (W, H), c0); g = Image.new("L", (W // 4, H // 4), 0); w, h = g.size
    ImageDraw.Draw(g).ellipse([w * (cx - r), h * (cy - r), w * (cx + r), h * (cy + r)], fill=255)
    im.paste(Image.new("RGB", (W, H), c1), (0, 0), g.filter(ImageFilter.GaussianBlur(w // 7)).resize((W, H))); return im


def cut(n, box):                                   # logo file -> trimmed, transparent, scaled
    im = Image.open(os.path.join(PH, n)).convert("RGBA")
    if im.getchannel("A").getextrema()[0] == 255:  # opaque white background: flood it out from the corners
        rgb = im.convert("RGB"); 
        for c in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)): ImageDraw.floodfill(rgb, c, (255, 0, 255), thresh=40)
        d = ImageChops.difference(rgb, Image.new("RGB", im.size, (255, 0, 255))).convert("L").point(lambda v: 255 if v > 3 else 0); im.putalpha(d.filter(ImageFilter.GaussianBlur(.6)))
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()); return ImageOps.contain(im, box, Image.LANCZOS)


bb = lambda w: cut("Bigg_Boss_Telugu_10.png", (w, w))
LG = {"maruti": "Maruti_Suzuki_logo.svg.png", "amazon": "Amazon_logo.svg.png", "asian": "Asian_Paints_Logo.svg.png", "hero": "Hero_MotoCorp_Logo.svg.png", "phonepe": "PhonePe_Logo.svg.png"}
D0, D1 = (10, 6, 26), (96, 24, 92)
nag = Image.open(os.path.join(PH, "Nagarjuna_Akkineni_at_ANR_Awards.jpg")).convert("RGB")


def host(W, H, zoom=1.0, cx=.5, y=.10):             # the photo filling a panel, edges falling into the set colour
    s = max(W / nag.width, H / nag.height) * zoom; p = nag.resize((int(nag.width * s), int(nag.height * s)), Image.LANCZOS); p = ImageEnhance.Brightness(p).enhance(1.18)
    x = int((p.width - W) * cx); yy = int((p.height - H) * y); return p.crop((x, yy, x + W, yy + H))


W, H = 2400, 1000; im = glow(W, H, D0, D1); put(im, bb(1250), W / 2, H / 2); save(im, "led_logo")
im = glow(W, H, D0, (120, 74, 14)); text(im, "WINNER", W / 2, 170, 120, (255, 214, 120)); text(im, "MUKESH", W / 2, 440, 270, (255, 255, 255)); text(im, "GOWDA", W / 2, 740, 270, (255, 255, 255)); save(im, "led_win")
im = glow(W, H, D0, D1); im.paste(Image.new("RGB", (1060, 230), (246, 246, 248)), ((W - 1060) // 2, 385)); put(im, cut(LG["maruti"], (950, 200)), W / 2, 500); save(im, "led_maruti")
for k in (0, 1):
    im = glow(W, H, D0, D1); put(im, bb(900), W / 2, 350); im.paste(Image.new("RGB", (900, 180), (246, 246, 248) if k else (30, 24, 44)), ((W - 900) // 2, 760))
    if k: put(im, cut(LG["maruti"], (810, 170)), W / 2, 850)
    save(im, f"led_main{k}")
save(host(1000, 1500, 1.0, .52), "nag"); save(host(1500, 1500, 1.0, .5, .08), "nag_sq"); save(host(1600, 900, 1.0, .5, .12), "tv_nag")
W, H = 1600, 900; im = glow(W, H, D0, D1); put(im, bb(1000), W / 2, H / 2); save(im, "tv_logo")
# week panels: five dark days, two lit
for i, d in enumerate(("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")):
    W, H = 600, 1300
    if i < 5: im = Image.new("RGB", (W, H), (20, 21, 28)); text(im, d, W / 2, H / 2, 170, (84, 88, 104))
    else:
        im = host(W, H, 1.0, .5); sh = Image.new("L", (1, H)); sh.putdata([int(235 * max(0, min(1, (y / H - .62) / .22))) for y in range(H)]); im.paste(Image.new("RGB", (W, H), (120, 70, 6)), (0, 0), sh.resize((W, H))); text(im, d, W / 2, 1130, 190, (255, 236, 180))
    save(im, f"day{i}")
# newspaper: a sample front page (no real paper's name)
W, H = 1200, 1600; im = Image.new("RGB", (W, H), (226, 219, 202)); d = ImageDraw.Draw(im); ink = (34, 30, 28); text(im, "TV NEWS", W / 2, 120, 150, ink); d.rectangle([60, 215, W - 60, 223], fill=ink)
text(im, "₹40 CRORES?", W / 2, 350, 165, ink); im.paste(ImageOps.fit(ImageEnhance.Color(nag).enhance(.35), (620, 640), centering=(.5, .1)), (60, 490))
for k in range(17): d.rectangle([730, 500 + k * 38, W - 60 - (k * 53) % 90, 512 + k * 38], fill=(140, 133, 122))
for c in range(3):
    for k in range(10): d.rectangle([60 + c * 370, 1190 + k * 36, 60 + c * 370 + 330 - (k * 37 + c * 19) % 80, 1202 + k * 36], fill=(140, 133, 122))
save(im, "paper")
im = Image.new("RGBA", (1000, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([12, 12, 988, 348], 26, outline=(196, 18, 22, 255), width=20); d.text((500, 118), "NOT", font=font(130), fill=(196, 18, 22, 255), anchor="mm"); d.text((500, 248), "CONFIRMED", font=font(142), fill=(196, 18, 22, 255), anchor="mm"); im.save(os.path.join(UI, "r22_stamp.png"))
save(Image.new("RGB", (64, 36), (5, 5, 7)), "tv_blank")
# sponsor press wall (step and repeat) and one sign per brand
W, H = 3000, 2000; im = Image.new("RGB", (W, H), (244, 244, 246)); names = list(LG); cw, ch = 375, 200
for r in range(10):
    for c in range(9):
        lg = cut(LG[names[(c + r * 2) % 5]], (280, 104)); put(im, lg, c * cw + (0 if r % 2 else cw / 2), r * ch + ch / 2)
save(im, "wall")
for n in LG: im = Image.new("RGB", (1200, 420), (246, 246, 248)); put(im, cut(LG[n], (980, 290)), 600, 210); save(im, "sign_" + n)
# tiny placards for the scale, plate for the car, family chat
for n, a, b in (("pl_season", "105 DAYS", "WINNER"), ("pl_ep", "1 EPISODE", "HOST")):
    im = Image.new("RGB", (900, 360), (16, 14, 24)); text(im, a, 450, 140, 150, (255, 214, 120)); text(im, b, 450, 278, 82, (235, 235, 240), 700); save(im, n)
im = Image.new("RGB", (900, 200), (246, 246, 248)); put(im, cut(LG["maruti"], (800, 150)), 450, 100); save(im, "plate")
def chat(sent):
    W, H = 720, 1560; im = Image.new("RGB", (W, H), (12, 20, 26)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 180], fill=(24, 38, 46)); d.ellipse([36, 70, 126, 160], fill=(120, 60, 130)); d.text((156, 116), "Family", font=font(52, 700), fill=(240, 240, 240), anchor="lm")
    d.rounded_rectangle([40, 250, 500, 350], 28, fill=(32, 48, 56)); d.text((74, 300), "Bigg Boss time!", font=font(46, 500), fill=(230, 230, 230), anchor="lm")
    if sent:
        d.rounded_rectangle([170, 420, 680, 1060], 30, fill=(0, 92, 75)); im.paste(ImageOps.fit(Image.open(os.path.join(UI, "r22_tv_logo.png")), (470, 540)), (190, 440)); d.polygon([(385, 640), (385, 780), (500, 710)], fill=(255, 255, 255)); d.text((655, 1022), "9:30 PM", font=font(30, 500), fill=(190, 220, 210), anchor="rm")
    d.rounded_rectangle([30, 1420, 590, 1510], 45, fill=(32, 48, 56)); d.ellipse([615, 1418, 707, 1510], fill=(0, 168, 132)); d.polygon([(645, 1440), (645, 1488), (690, 1464)], fill=(255, 255, 255)); return im
save(chat(False), "chat0"); save(chat(True), "chat1"); print("ui ok")
