"""EMI reel v3 shop textures: phone-box atlas, phone-screen atlas, shop poster, printed invoice, POS screen. Plain python."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
F = __import__("bwy_paths").BOLD; FR = __import__("bwy_paths").REGULAR; FU = __import__("bwy_paths").UI
FM = __import__("bwy_paths").MONO
rnd = random.Random(7)
BRANDS = ["NOVA", "ZEPH", "ORBI", "KITE", "VOLT", "AERO"]
WALL = [((30, 60, 200), (220, 40, 160)), ((10, 150, 140), (20, 40, 120)), ((250, 140, 30), (200, 30, 60)), ((60, 20, 120), (20, 180, 220)),
        ((20, 20, 30), (90, 90, 120)), ((230, 200, 60), (40, 160, 90)), ((200, 60, 40), (40, 20, 80)), ((120, 220, 250), (40, 80, 200))]


def grad(w, h, a, b):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)))
    return im


def wallpaper(w, h, k):
    a, b = WALL[k % len(WALL)]
    im = grad(w, h, a, b); d = ImageDraw.Draw(im)
    for i in range(3):
        r = rnd.randint(w // 3, w); cx = rnd.randint(0, w); cy = rnd.randint(0, h)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=max(2, w // 60))
    return im.filter(ImageFilter.GaussianBlur(w / 120))


def box_atlas():
    C = 256; im = Image.new("RGB", (C * 8, C * 8));
    for j in range(8):
        for i in range(8):
            k = j * 8 + i
            dark = k % 3 != 0
            cell = Image.new("RGB", (C, C), (18, 18, 22) if dark else (238, 238, 236)); d = ImageDraw.Draw(cell)
            fg = (235, 235, 235) if dark else (30, 30, 30)
            # phone pictured on the box front
            pw, ph = 92, 180; px, py = 40, 40
            d.rounded_rectangle([px - 4, py - 4, px + pw + 4, py + ph + 4], 16, fill=(5, 5, 5))
            cell.paste(wallpaper(pw, ph, k), (px, py))
            d.text((150, 70), BRANDS[k % len(BRANDS)], font=ImageFont.truetype(F, 30), fill=fg)
            d.text((150, 108), rnd.choice(["5G", "Pro", "Lite", "Max", "Neo"]), font=ImageFont.truetype(FR, 24), fill=fg)
            d.text((150, 190), rnd.choice(["128GB", "256GB", "64GB"]), font=ImageFont.truetype(FR, 18), fill=fg)
            im.paste(cell, (i * C, j * C))
    im.save(f"{R}/emi3_boxes.png")


def screen_atlas():
    C = 256; im = Image.new("RGB", (C * 8, C * 8))
    for j in range(8):
        for i in range(8):
            im.paste(wallpaper(C, C, j * 8 + i + 3), (i * C, j * C))
    im.save(f"{R}/emi3_screens.png")


def poster():
    W, H = 900, 1300
    im = Image.new("RGB", (W, H), (200, 16, 30)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 330], fill=(255, 214, 0))
    d.text((W // 2, 120), "NO COST", font=ImageFont.truetype(F, 150), fill=(200, 16, 30), anchor="mm")
    d.text((W // 2, 260), "EMI", font=ImageFont.truetype(F, 150), fill=(20, 20, 20), anchor="mm")
    ph = wallpaper(300, 600, 0)
    d.rounded_rectangle([W // 2 - 165, 395, W // 2 + 165, 1035], 40, fill=(8, 8, 8)); im.paste(ph, (W // 2 - 150, 415))
    d.text((W // 2, 1110), "NOVA X 5G", font=ImageFont.truetype(F, 72), fill="white", anchor="mm")
    d.text((W // 2, 1205), "₹30,000", font=ImageFont.truetype(FU, 80), fill=(255, 214, 0), anchor="mm")
    d.text((W - 30, H - 22), "*T&C apply", font=ImageFont.truetype(FR, 26), fill="white", anchor="rm")
    im.save(f"{R}/emi3_poster.png")


def invoice():
    """thermal-printed bill, 8 cm x 20 cm"""
    W, H = 640, 1600
    im = Image.new("RGB", (W, H), (246, 244, 238)); d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(F, 46); f = ImageFont.truetype(FR, 30); fr = ImageFont.truetype(FU, 30); fbr = ImageFont.truetype(FU, 40)
    ink = (35, 35, 40)
    y = 50
    d.text((W // 2, y), "SAI MOBILES", font=fb, fill=ink, anchor="mt"); y += 70
    d.text((W // 2, y), "Ameerpet, Hyderabad", font=f, fill=ink, anchor="mt"); y += 44
    d.text((W // 2, y), "TAX INVOICE", font=ImageFont.truetype(F, 32), fill=ink, anchor="mt"); y += 70
    def dash():
        nonlocal y
        for x in range(30, W - 30, 18):
            d.line([(x, y), (x + 9, y)], fill=ink, width=2)
        y += 30
    def row(a, b, bold=False):
        nonlocal y
        d.text((40, y), a, font=ImageFont.truetype(F if bold else FR, 32), fill=ink)
        d.text((W - 40, y), b, font=fbr if bold else fr, fill=ink, anchor="ra"); y += 56
    dash()
    row("Nova X 5G 128GB", "₹30,000")
    row("No Cost EMI  6 months", "")
    dash()
    row("Interest (bank)", "₹1,500")
    row("Discount", "−₹1,500")
    row("GST on interest 18%", "₹270")
    row("Processing fee", "₹199")
    dash()
    row("TOTAL", "₹30,469", bold=True)
    y += 20; dash()
    row("Card  XXXX 1947", "")
    row("EMI / month", "₹5,000")
    y += 30
    d.text((W // 2, y), "Thank you! Visit again", font=f, fill=ink, anchor="mt"); y += 60
    for k in range(40):  # barcode
        x = 120 + k * 10
        d.rectangle([x, y, x + rnd.choice([2, 3, 5]), y + 90], fill=ink)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(f"{R}/emi3_invoice.png")


def pos_screen():
    W, H = 480, 360
    im = Image.new("RGB", (W, H), (230, 240, 250)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill=(20, 60, 140))
    d.text((20, 35), "SALE  •  EMI 6M", font=ImageFont.truetype(F, 30), fill="white", anchor="lm")
    d.text((W // 2, 150), "₹30,000", font=ImageFont.truetype(FU, 76), fill=(20, 20, 30), anchor="mm")
    d.text((W // 2, 260), "Insert card", font=ImageFont.truetype(F, 34), fill=(20, 60, 140), anchor="mm")
    im.save(f"{R}/emi3_pos.png")


box_atlas(); screen_atlas(); poster(); invoice(); pos_screen()
print("UI OK")


def bank_front():
    """glass bank frontage with lit interior and an ATM, 4 m x 2.9 m"""
    W, H = 1600, 1160
    im = grad(W, H, (205, 222, 236), (150, 172, 196)); d = ImageDraw.Draw(im)
    # interior: back wall, teller counter, lights
    d.rectangle([0, 0, W, 140], fill=(235, 240, 245))
    for x in range(120, W, 260):
        d.rectangle([x, 60, x + 150, 78], fill=(255, 255, 250))
    d.rectangle([80, 330, 1100, 420], fill=(20, 60, 140))
    d.text((590, 375), "APEX BANK", font=ImageFont.truetype(F, 64), fill="white", anchor="mm")
    d.rectangle([60, 640, 1120, 820], fill=(232, 228, 220)); d.rectangle([60, 640, 1120, 660], fill=(20, 60, 140))
    for k in range(4):
        d.rectangle([110 + k * 250, 560, 270 + k * 250, 640], fill=(40, 40, 50))
    # glass frames + reflections
    for x in (0, 400, 800, 1200, W - 12):
        d.rectangle([x, 0, x + 14, H], fill=(70, 75, 82))
    d.rectangle([0, 0, W, 16], fill=(70, 75, 82)); d.rectangle([0, H - 40, W, H], fill=(70, 75, 82))
    ref = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(ref)
    for k in range(6):
        x = 100 + k * 290; rd.polygon([(x, 0), (x + 110, 0), (x - 260, H), (x - 370, H)], fill=60)
    im = Image.composite(Image.new("RGB", (W, H), (255, 255, 255)), im, ref)
    d = ImageDraw.Draw(im)
    # ATM on the right bay
    d.rectangle([1260, 180, 1560, 1120], fill=(30, 70, 150))
    d.text((1410, 250), "ATM", font=ImageFont.truetype(F, 90), fill="white", anchor="mm")
    d.rectangle([1300, 360, 1520, 1100], fill=(225, 228, 232))
    d.rectangle([1330, 410, 1490, 540], fill=(30, 90, 170)); d.text((1410, 475), "Welcome", font=ImageFont.truetype(F, 28), fill="white", anchor="mm")
    for r in range(4):
        for c in range(3):
            d.rectangle([1350 + c * 45, 590 + r * 40, 1385 + c * 45, 620 + r * 40], fill=(90, 95, 105))
    d.text((W // 2 - 200, H - 120), "24 x 7", font=ImageFont.truetype(F, 50), fill=(20, 60, 140), anchor="mm")
    im.save(f"{R}/emi3_bank.png")


bank_front()
