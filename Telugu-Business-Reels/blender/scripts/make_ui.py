"""Phone screens and stickers (PIL). Run with normal python."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
F = __import__("bwy_paths").BOLD; FR = __import__("bwy_paths").REGULAR
FRB = __import__("bwy_paths").ROUNDED
rapido = Image.open(f"{R}/logos/rapido.png").convert("RGBA")
W, H = 1080, 2340

def mapbg(seed=3):
    rnd = random.Random(seed)
    im = Image.new("RGB", (W, H), (233, 236, 230)); d = ImageDraw.Draw(im)
    for _ in range(40):  # blocks
        x, y = rnd.randint(-100, W), rnd.randint(-100, H)
        d.rectangle([x, y, x + rnd.randint(120, 320), y + rnd.randint(120, 320)], fill=rnd.choice([(222, 226, 218), (214, 230, 210), (226, 222, 214)]))
    for k in range(9):  # roads
        y = 140 + k * 250 + rnd.randint(-40, 40); d.line([(0, y), (W, y + rnd.randint(-120, 120))], fill=(255, 255, 255), width=rnd.choice([18, 26, 40]))
        x = 80 + k * 130 + rnd.randint(-30, 30); d.line([(x, 0), (x + rnd.randint(-200, 200), H)], fill=(255, 255, 255), width=rnd.choice([16, 22]))
    d.line([(150, 1450), (380, 1250), (520, 1010), (760, 820), (880, 560)], fill=(20, 20, 20), width=16, joint="curve")
    for (x, y), c in (((150, 1450), (30, 160, 70)), ((880, 560), (220, 40, 40))):
        d.ellipse([x - 28, y - 28, x + 28, y + 28], fill=c); d.ellipse([x - 11, y - 11, x + 11, y + 11], fill="white")
    return im

def booking():
    im = mapbg(); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 1560, W, H + 60], 60, fill="white")
    d.rounded_rectangle([470, 1590, 610, 1604], 7, fill=(210, 210, 210))
    lg = rapido.copy(); lg.thumbnail((330, 150)); im.paste(lg, (60, 1640), lg)
    f1 = ImageFont.truetype(F, 58); f2 = ImageFont.truetype(FR, 40)
    d.rounded_rectangle([50, 1830, W - 50, 2010], 30, fill=(255, 248, 214), outline=(250, 200, 0), width=5)
    # little auto icon
    d.rounded_rectangle([90, 1870, 220, 1970], 22, fill=(250, 200, 0)); d.rectangle([90, 1870, 220, 1895], fill=(30, 30, 30))
    d.ellipse([105, 1950, 135, 1980], fill=(30, 30, 30)); d.ellipse([180, 1950, 210, 1980], fill=(30, 30, 30))
    d.text((260, 1872), "Auto", font=f1, fill=(20, 20, 20)); d.text((260, 1942), "2 min away", font=f2, fill=(110, 110, 110))
    d.rounded_rectangle([50, 2070, W - 50, 2220], 75, fill=(250, 200, 0))
    d.text((W // 2, 2145), "Book Auto", font=f1, fill=(20, 20, 20), anchor="mm")
    # status bar
    d.text((60, 30), "9:41", font=ImageFont.truetype(F, 44), fill=(20, 20, 20))
    im.save(f"{R}/ui/phone_booking.png")

def captain(ok=False):
    im = Image.new("RGB", (W, H), (18, 18, 20)); d = ImageDraw.Draw(im)
    lg = rapido.copy(); lg.thumbnail((520, 240))
    bg = Image.new("RGBA", lg.size, (255, 255, 255, 0))
    im.paste(lg, ((W - lg.width) // 2, 260), lg)
    c = (40, 200, 90) if ok else (90, 90, 95)
    d.ellipse([W // 2 - 300, 900 - 300, W // 2 + 300, 900 + 300], outline=c, width=26)
    if ok:
        d.line([(W // 2 - 140, 910), (W // 2 - 30, 1020), (W // 2 + 170, 790)], fill=c, width=40, joint="curve")
        glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow); g.ellipse([W // 2 - 360, 540, W // 2 + 360, 1260], fill=(20, 90, 40))
        im = Image.blend(im, Image.composite(glow, im, Image.new("L", (W, H), 0)), 0)  # keep simple
        d = ImageDraw.Draw(im); d.ellipse([W // 2 - 300, 600, W // 2 + 300, 1200], outline=c, width=26)
        d.line([(W // 2 - 140, 910), (W // 2 - 30, 1020), (W // 2 + 170, 790)], fill=c, width=40, joint="curve")
    else:
        d.ellipse([W // 2 - 60, 840, W // 2 + 60, 960], fill=c)
    d.rounded_rectangle([90, 1900, W - 90, 2080], 90, fill=c)
    im.save(f"{R}/ui/captain_{'on' if ok else 'off'}.png")

def sticker(kind):
    if kind == "rapido":
        im = Image.new("RGBA", (1000, 420), (250, 205, 0, 255)); d = ImageDraw.Draw(im)
        lg = rapido.copy(); lg.thumbnail((900, 360)); im.paste(lg, ((1000 - lg.width) // 2, (420 - lg.height) // 2), lg)
    elif kind == "uber":
        im = Image.new("RGBA", (1000, 420), (12, 12, 12, 255))
        lg = Image.open(f"{R}/logos/uber.png").convert("RGBA"); lg.thumbnail((760, 300))
        a = lg.split()[3]; white = Image.new("RGBA", lg.size, (255, 255, 255, 255)); white.putalpha(a)
        im.paste(white, ((1000 - lg.width) // 2, (420 - lg.height) // 2), white)
    else:
        im = Image.new("RGBA", (1000, 420), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
        d.text((500, 205), "ola", font=ImageFont.truetype(FRB, 300), fill=(10, 10, 10), anchor="mm")
        d.rectangle([0, 380, 1000, 420], fill=(130, 190, 40))
    im.save(f"{R}/ui/sticker_{kind}.png")

booking(); captain(False); captain(True)
for k in ("rapido", "uber", "ola"):
    sticker(k)
print(sorted(os.listdir(f"{R}/ui")))
