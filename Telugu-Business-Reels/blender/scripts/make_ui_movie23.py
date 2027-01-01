"""In-world pictures for reel 23 (movie ticket). Normal Python. The film and theatre are invented; no real film is shown.
Needs assets/ui/r23_hero.png first (reel_movie23.py -- hero). Credits: assets/photos/movie23/CREDITS.md"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
H0 = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(H0, "..", "assets", "ui"); PH = os.path.join(H0, "..", "assets", "photos", "movie23")
def font(s, wt=900):
    f = ImageFont.truetype(__import__("bwy_paths").UI, s)
    try: __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception: pass
    return f
def save(im, n): im.convert("RGB").save(os.path.join(UI, "r23_" + n + ".png"))
def text(im, s, cx, cy, size, col, wt=900, w=None):
    d = ImageDraw.Draw(im)
    while w and d.textlength(s, font=font(size, wt)) > w: size -= 4
    d.text((cx, cy), s, font=font(size, wt), fill=col, anchor="mm")
def vgrad(W, H, stops):
    im = Image.new("RGB", (1, H))
    for y in range(H):
        u = y / (H - 1)
        for (a, c), (b, e) in zip(stops, stops[1:]):
            if a <= u <= b: k = (u - a) / (b - a); im.putpixel((0, y), tuple(int(p + (q - p) * k) for p, q in zip(c, e))); break
    return im.resize((W, H))
def sunburst(W, H, cx, cy):
    im = vgrad(W, H, [(0, (92, 12, 16)), (.45, (214, 62, 18)), (.75, (246, 150, 34)), (1, (60, 12, 14))])
    r = Image.new("L", (W, H), 0); d = ImageDraw.Draw(r); import math
    for k in range(0, 36, 2):
        a, b = math.radians(k * 10), math.radians(k * 10 + 9); L = W + H; d.polygon([(cx, cy), (cx + L * math.cos(a), cy + L * math.sin(a)), (cx + L * math.cos(b), cy + L * math.sin(b))], fill=46)
    im.paste(Image.new("RGB", (W, H), (255, 214, 90)), (0, 0), r.filter(ImageFilter.GaussianBlur(5)))
    g = Image.new("L", (W, H), 0); R_ = int(min(W, H) * .33); ImageDraw.Draw(g).ellipse([cx - R_, cy - R_, cx + R_, cy + R_], fill=235); im.paste(Image.new("RGB", (W, H), (255, 226, 130)), (0, 0), g.filter(ImageFilter.GaussianBlur(24)))
    return im
hero = Image.open(os.path.join(UI, "r23_hero.png")).convert("RGBA"); hero = hero.crop(hero.getchannel("A").getbbox())
def puthero(im, h, cx, bottom): p = hero.resize((int(hero.width * h / hero.height), h), Image.LANCZOS); im.paste(p, (int(cx - p.width / 2), int(bottom - h)), p)
for crore in (0, 1):                                 # the film's poster, before and after the collection claim
    W, H = 1200, 1680; im = sunburst(W, H, 600, 640); puthero(im, 1330, 600, 1500); sh = vgrad(W, 620, [(0, (0, 0, 0)), (1, (0, 0, 0))]); m = vgrad(W, 620, [(0, (0, 0, 0)), (.5, (225, 225, 225)), (1, (255, 255, 255))]).convert("L"); im.paste(sh, (0, H - 620), m)
    if crore: text(im, "₹100 CR", 600, 1330, 330, (255, 206, 60), w=1120); text(im, "COLLECTION", 600, 1545, 150, (255, 255, 255), w=1000)
    else: text(im, "FIRST DAY", 600, 1350, 210, (255, 206, 60), w=1000); text(im, "NOW SHOWING", 600, 1540, 120, (255, 255, 255), w=1000)
    save(im, f"poster{crore}")
W, H = 2048, 880; im = sunburst(W, H, 1024, 420); puthero(im, 1180, 1024, 1180); save(im, "film")
W, H = 1600, 900; im = sunburst(W, H, 800, 430); puthero(im, 1200, 800, 1190); save(im, "tv_film")
# the ticket: Rs 100 printed on it, torn at 28 parts of 100 from the left
W, H = 2000, 800; im = Image.new("RGB", (W, H), (247, 226, 170)); d = ImageDraw.Draw(im); red = (168, 22, 26); d.rectangle([24, 24, W - 24, H - 24], outline=red, width=10); d.rectangle([44, 44, W - 44, H - 44], outline=red, width=3)
text(im, "CINEMA 70MM", 1250, 150, 130, red, w=1100); text(im, "₹100", 1250, 400, 300, (40, 26, 22)); text(im, "SCREEN 2   ROW H   SEAT 12", 1250, 630, 70, (40, 26, 22), 700)
b = Image.new("RGB", (560, 300), (247, 226, 170)); bd = ImageDraw.Draw(b); rnd = random.Random(3); x = 0
while x < 560: k = rnd.choice((5, 8, 14)); bd.rectangle([x, 0, x + k, 300], fill=(40, 26, 22)); x += k + rnd.choice((5, 9, 13))
b = b.rotate(90, expand=True); im.paste(b, (110, 120)); 
s = Image.new("RGB", (560, 90), (247, 226, 170)); text(s, "ADMIT ONE", 280, 45, 78, red); im.paste(s.rotate(90, expand=True), (435, 120)); save(im, "ticket")
im = Image.new("RGB", (900, 390), (150, 142, 170)); d = ImageDraw.Draw(im); d.rectangle([18, 18, 882, 372], outline=(96, 84, 128), width=8); d.ellipse([560, 80, 780, 310], fill=(120, 110, 150)); text(im, "₹100", 250, 195, 190, (66, 54, 104)); save(im, "note100")
# Bunny Vas, real photo
ph = Image.open(os.path.join(PH, "bunny_vas.jpg")).convert("RGB"); W, H = 1000, 1500; im = ImageOps.fit(ph, (W, H), Image.LANCZOS, centering=(.42, .3)); im.paste(Image.new("RGB", (W, 520), (0, 0, 0)), (0, H - 520), vgrad(W, 520, [(0, (0, 0, 0)), (.6, (225, 225, 225)), (1, (245, 245, 245))]).convert("L"))
text(im, "BUNNY VAS", 500, 1300, 160, (255, 214, 110), w=880); text(im, "TELUGU FILM PRODUCER", 500, 1415, 64, (240, 240, 240), 700, w=860); save(im, "bunny")
im = Image.new("RGBA", (1000, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([14, 14, 986, 406], 30, outline=(24, 40, 150, 255), width=24); d.text((500, 210), "TAX", font=font(300), fill=(24, 40, 150, 255), anchor="mm"); im.save(os.path.join(UI, "r23_stamp.png"))
for k, c in enumerate(("HYDERABAD", "VIZAG", "WARANGAL", "KURNOOL", "GUNTUR")):
    im = Image.new("RGB", (1000, 400), (240, 236, 224)); text(im, c, 500, 165, 170, (30, 28, 30), w=900); ImageDraw.Draw(im).rectangle([60, 275, 940, 283], fill=(180, 30, 30)); text(im, "FILM · 2 REELS", 500, 338, 66, (120, 30, 30), 700); save(im, f"case{k}")
for n, t, bg, fg in (("s_cinema", "CINEMA 70MM", (150, 14, 20), (255, 226, 130)), ("s_book", "BOOKING OFFICE", (24, 40, 92), (255, 255, 255)), ("s_full", "HOUSE FULL", (186, 18, 24), (255, 255, 255)), ("s_spent", "SPENT", (16, 14, 24), (255, 214, 120)), ("s_back", "CAME BACK", (16, 14, 24), (255, 214, 120))): im = Image.new("RGB", (1600, 320), bg); text(im, t, 800, 160, 250, fg, w=1480); save(im, n)
def logo(n, box):
    im = Image.open(os.path.join(PH, n + ".png")).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox()); return ImageOps.contain(im, box, Image.LANCZOS)
for n, bg in (("netflix", (12, 12, 14)), ("prime", (244, 246, 248)), ("maa", (246, 246, 248)), ("gemini", (246, 246, 248))):
    if not os.path.exists(os.path.join(PH, n + ".png")): print("missing logo", n); continue
    for tag, W, H in (("sign", 1200, 520), ("tv", 1600, 900)): im = Image.new("RGB", (W, H), bg); lg = logo(n, (int(W * .74), int(H * .66))); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg); save(im, f"{tag}_{n}")
def chat(sent):
    W, H = 720, 1560; im = Image.new("RGB", (W, H), (12, 20, 26)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 180], fill=(24, 38, 46)); d.ellipse([36, 70, 126, 160], fill=(150, 90, 40)); d.text((156, 116), "Cinema Gang", font=font(52, 700), fill=(240, 240, 240), anchor="lm")
    d.rounded_rectangle([40, 250, 560, 350], 28, fill=(32, 48, 56)); d.text((74, 300), "100 cr = hit!!", font=font(48, 500), fill=(230, 230, 230), anchor="lm")
    if sent:
        d.rounded_rectangle([170, 420, 680, 1100], 30, fill=(0, 92, 75)); im.paste(ImageOps.fit(Image.open(os.path.join(UI, "r23_ticket.png")).crop((560, 0, 2000, 800)), (470, 580)), (190, 440)); d.ellipse([360, 665, 490, 795], fill=(20, 20, 20)); d.polygon([(405, 695), (405, 765), (465, 730)], fill=(255, 255, 255)); d.text((655, 1062), "9:30 PM", font=font(30, 500), fill=(190, 220, 210), anchor="rm")
    d.rounded_rectangle([30, 1420, 590, 1510], 45, fill=(32, 48, 56)); d.ellipse([615, 1418, 707, 1510], fill=(0, 168, 132)); d.polygon([(645, 1440), (645, 1488), (690, 1464)], fill=(255, 255, 255)); return im
save(chat(False), "chat0"); save(chat(True), "chat1"); print("ui ok")
