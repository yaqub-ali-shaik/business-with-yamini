"""PhonePe reel: QR card, phone screens, goods atlas, tower sign. Run with normal python."""
import os, random
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
F = __import__("bwy_paths").BOLD; FU = __import__("bwy_paths").UI; FR = __import__("bwy_paths").REGULAR
PURPLE = (95, 37, 159)
logo = Image.open(f"{R}/logos/phonepe.png").convert("RGBA")
print("logo px sample", logo.getpixel((60, 190)), logo.getbbox())

def white(img):
    """swap the logo colours: purple parts -> white, white parts -> purple (for use on a purple background)"""
    px = img.load(); out = img.copy(); po = out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            l = (r + g + b) / 3
            t = min(1.0, max(0.0, (l - 90) / 130))   # 0 = purple, 1 = white
            po[x, y] = (int(255 + (PURPLE[0] - 255) * t), int(255 + (PURPLE[1] - 255) * t), int(255 + (PURPLE[2] - 255) * t), a)
    return out

def qr(n=29, seed=5, px=12):
    rnd = random.Random(seed); im = Image.new("RGB", (n * px, n * px), "white"); d = ImageDraw.Draw(im)
    def finder(x, y):
        d.rectangle([x * px, y * px, (x + 7) * px - 1, (y + 7) * px - 1], fill="black")
        d.rectangle([(x + 1) * px, (y + 1) * px, (x + 6) * px - 1, (y + 6) * px - 1], fill="white")
        d.rectangle([(x + 2) * px, (y + 2) * px, (x + 5) * px - 1, (y + 5) * px - 1], fill="black")
    for i in range(n):
        for j in range(n):
            inf = (i < 8 and j < 8) or (i >= n - 8 and j < 8) or (i < 8 and j >= n - 8)
            if not inf and rnd.random() < 0.5:
                d.rectangle([i * px, j * px, (i + 1) * px - 1, (j + 1) * px - 1], fill="black")
    finder(0, 0); finder(n - 7, 0); finder(0, n - 7)
    return im

def qr_card():
    W, H = 900, 1240
    im = Image.new("RGB", (W, H), PURPLE); d = ImageDraw.Draw(im)
    lg = white(logo); lg.thumbnail((560, 170)); im.paste(lg, ((W - lg.width) // 2, 60), lg)
    d.rounded_rectangle([70, 270, W - 70, 1090], 40, fill="white")
    d.text((W // 2, 320), "Scan & Pay with any UPI app", font=ImageFont.truetype(F, 38), fill=PURPLE, anchor="mm")
    q = qr().resize((620, 620), Image.NEAREST); im.paste(q, ((W - 620) // 2, 370))
    d.text((W // 2, 1040), "SRI LAKSHMI KIRANA", font=ImageFont.truetype(F, 40), fill=(40, 40, 40), anchor="mm")
    d.text((W // 2, 1160), "Accepted here", font=ImageFont.truetype(FR, 44), fill="white", anchor="mm")
    im.save(f"{R}/ui/pp_qrcard.png")

def phone_base(header=True):
    W, H = 1080, 2340
    im = Image.new("RGB", (W, H), (246, 245, 250)); d = ImageDraw.Draw(im)
    d.text((60, 30), "10:24", font=ImageFont.truetype(F, 44), fill=(20, 20, 20))
    return im, d, W, H

def check(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.36), (cx + r * 0.5, cy - r * 0.34)], fill="white", width=int(r * 0.18), joint="curve")

def pay_screen():
    im, d, W, H = phone_base()
    d.rectangle([0, 100, W, 360], fill=PURPLE)
    lg = white(logo); lg.thumbnail((380, 120)); im.paste(lg, (60, 180), lg)
    d.ellipse([W // 2 - 110, 520, W // 2 + 110, 740], fill=(255, 225, 200))
    d.text((W // 2, 630), "SL", font=ImageFont.truetype(F, 90), fill=PURPLE, anchor="mm")
    d.text((W // 2, 820), "Sri Lakshmi Kirana", font=ImageFont.truetype(F, 60), fill=(25, 25, 25), anchor="mm")
    d.text((W // 2, 1080), "₹ 40", font=ImageFont.truetype(FU, 200), fill=(25, 25, 25), anchor="mm")
    d.rounded_rectangle([90, 1980, W - 90, 2150], 30, fill=PURPLE)
    d.text((W // 2, 2065), "PAY", font=ImageFont.truetype(F, 70), fill="white", anchor="mm")
    im.save(f"{R}/ui/pp_pay.png")

def done_screen():
    im, d, W, H = phone_base()
    d.rectangle([0, 0, W, 1250], fill=(46, 160, 90))
    check(d, W // 2, 520, 190, (255, 255, 255))
    d.ellipse([W // 2 - 190, 330, W // 2 + 190, 710], fill="white")
    check(d, W // 2, 520, 150, (46, 160, 90))
    d.text((W // 2, 870), "Payment Successful", font=ImageFont.truetype(F, 70), fill="white", anchor="mm")
    d.text((W // 2, 1050), "₹ 40", font=ImageFont.truetype(FU, 150), fill="white", anchor="mm")
    d.text((W // 2, 1400), "Paid to Sri Lakshmi Kirana", font=ImageFont.truetype(FR, 54), fill=(40, 40, 40), anchor="mm")
    im.save(f"{R}/ui/pp_done.png")

def biz_screen(kind):
    im, d, W, H = phone_base()
    d.rectangle([0, 100, W, 330], fill=PURPLE)
    lg = white(logo); lg.thumbnail((360, 110)); im.paste(lg, (60, 165), lg)
    d.text((W - 60, 215), "Business", font=ImageFont.truetype(F, 50), fill="white", anchor="rm")
    if kind in ("rent", "rent_paid"):
        # speaker drawing
        d.rounded_rectangle([390, 520, 690, 840], 40, fill="white", outline=PURPLE, width=12)
        d.rounded_rectangle([430, 470, 650, 760], 20, fill=PURPLE)
        d.rectangle([475, 520, 605, 690], fill="white")
        d.text((W // 2, 960), "SmartSpeaker rental", font=ImageFont.truetype(F, 66), fill=(25, 25, 25), anchor="mm")
        d.text((W // 2, 1090), "₹ 125 / month", font=ImageFont.truetype(FU, 84), fill=PURPLE, anchor="mm")
        if kind == "rent":
            d.rounded_rectangle([90, 1980, W - 90, 2150], 30, fill=PURPLE)
            d.text((W // 2, 2065), "PAY NOW", font=ImageFont.truetype(F, 70), fill="white", anchor="mm")
        else:
            check(d, W // 2, 1500, 170, (46, 160, 90))
            d.text((W // 2, 1760), "Paid", font=ImageFont.truetype(F, 80), fill=(46, 160, 90), anchor="mm")
    else:
        d.text((W // 2, 560), "Business Loan", font=ImageFont.truetype(F, 84), fill=(25, 25, 25), anchor="mm")
        d.text((W // 2, 680), "Pre-approved for you", font=ImageFont.truetype(FR, 58), fill=(90, 90, 90), anchor="mm")
        d.rounded_rectangle([90, 820, W - 90, 1350], 40, fill=(240, 234, 252), outline=PURPLE, width=6)
        # simple bank icon
        cx, cy = W // 2, 1080
        d.polygon([(cx - 200, cy - 80), (cx, cy - 200), (cx + 200, cy - 80)], fill=PURPLE)
        for k in range(4):
            d.rectangle([cx - 170 + k * 100, cy - 60, cx - 130 + k * 100, cy + 140], fill=PURPLE)
        d.rectangle([cx - 210, cy + 150, cx + 210, cy + 190], fill=PURPLE)
        d.text((W // 2, 1500), "Based on your shop's daily sales", font=ImageFont.truetype(FR, 50), fill=(70, 70, 70), anchor="mm")
        d.rounded_rectangle([90, 1980, W - 90, 2150], 30, fill=PURPLE)
        d.text((W // 2, 2065), "CHECK OFFER", font=ImageFont.truetype(F, 70), fill="white", anchor="mm")
    im.save(f"{R}/ui/pp_{kind}.png")

def tower_sign():
    W, H = 1600, 480
    im = Image.new("RGBA", (W, H), PURPLE + (255,))
    lg = white(logo); lg.thumbnail((1400, 400)); im.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
    im.save(f"{R}/ui/pp_tower_sign.png")

NAMES = ["SUPER", "GOLD", "FRESH", "KING", "ROYAL", "TASTY", "CRISP", "PURE", "STAR", "MAGIC", "SUNNY", "TOP", "HAPPY", "CLASSIC", "MASALA", "SPICY"]
def goods_atlas(seed=11):
    """8x8 cells of invented packaging (no real brands)."""
    rnd = random.Random(seed); C = 256; im = Image.new("RGB", (C * 8, C * 8)); d = ImageDraw.Draw(im)
    pal = [(200, 30, 30), (240, 190, 20), (30, 90, 180), (20, 140, 60), (240, 120, 20), (120, 30, 140), (250, 250, 245), (30, 30, 30),
           (230, 80, 120), (0, 150, 160), (150, 90, 40), (250, 220, 120)]
    for i in range(8):
        for j in range(8):
            x0, y0 = i * C, j * C; bg = rnd.choice(pal); fg = rnd.choice([p for p in pal if p != bg])
            d.rectangle([x0, y0, x0 + C, y0 + C], fill=bg)
            k = rnd.random()
            if k < 0.35:
                d.rectangle([x0, y0 + C * 0.55, x0 + C, y0 + C * 0.8], fill=fg)
            elif k < 0.65:
                d.ellipse([x0 + C * 0.2, y0 + C * 0.3, x0 + C * 0.8, y0 + C * 0.9], fill=fg)
            else:
                d.polygon([(x0, y0 + C), (x0 + C, y0 + C * 0.4), (x0 + C, y0 + C)], fill=fg)
            d.text((x0 + C / 2, y0 + C * 0.2), rnd.choice(NAMES), font=ImageFont.truetype(F, 44), fill=(255, 255, 255) if sum(bg) < 400 else (20, 20, 20), anchor="mm")
    im.save(f"{R}/ui/goods_atlas.png")

qr_card(); pay_screen(); done_screen(); biz_screen("rent"); biz_screen("rent_paid"); biz_screen("loan"); tower_sign(); goods_atlas()
print("ok")
