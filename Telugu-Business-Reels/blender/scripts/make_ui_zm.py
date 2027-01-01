"""Reel 13 (Zomato app price): phone screens, the restaurant menu board and the Jefferies report page. Run with normal python.
Real logos: Zomato and Jefferies (Wikimedia Commons, public domain). Restaurant name is invented.
Prices: menu ₹200 / app ₹220 are the script's example. Cart fees are EXAMPLE values (total ₹256 = about 28% over menu,
in line with the Jefferies finding that fees take delivery orders to roughly 27-28% above menu price).
"""
import os
from PIL import Image, ImageDraw, ImageFont

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
OUT = os.path.join(A, "ui")
FU = __import__("bwy_paths").UI
RED = (226, 55, 68); INK = (28, 28, 30); GREY = (105, 106, 112); LINE = (232, 232, 236); GREEN = (36, 150, 63)
BG = (247, 247, 249)
W, H = 1080, 2340
SHOP = "Al-Hamd Biryani Centre"
ZLOGO = Image.open(os.path.join(A, "logos", "zomato.png")).convert("RGBA")
JLOGO = Image.open(os.path.join(A, "logos", "jefferies.png")).convert("RGBA")


def f(s, w="Bold"):
    ft = ImageFont.truetype(FU, s)
    try:
        __import__("bwy_paths").vary(ft, w)
    except Exception:
        pass
    return ft


def tint(logo, col):
    a = logo.getchannel("A"); im = Image.new("RGBA", logo.size, col + (255,)); im.putalpha(a); return im


def paste_logo(im, logo, x, y, h, col=None):
    lg = tint(logo, col) if col else logo
    lg = lg.resize((int(lg.width * h / lg.height), h), Image.LANCZOS)
    im.paste(lg, (x, y), lg)
    return lg.width


def status(d, dark=False):
    d.text((70, 48), "1:24", font=f(44), fill="white" if dark else INK)


def food_photo(d, x0, y0, x1, y1):
    """a simple top-down biryani plate (drawn), no real photo"""
    d.rounded_rectangle([x0, y0, x1, y1], 34, fill=(70, 40, 22))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; r = min(x1 - x0, y1 - y0) // 2 - 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(205, 200, 190))
    r2 = r - 26
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(236, 196, 120))
    import random
    rnd = random.Random(4)
    for _ in range(260):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(0, r2 - 12)
        import math
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
        c = rnd.choice([(250, 240, 215), (240, 170, 60), (225, 120, 30), (250, 230, 190), (200, 90, 25)])
        d.ellipse([px - 7, py - 3, px + 7, py + 3], fill=c)
    for k in range(4):
        import math
        a = k * 1.6 + 0.4
        px, py = cx + 0.45 * r2 * math.cos(a), cy + 0.45 * r2 * math.sin(a)
        d.ellipse([px - 46, py - 34, px + 46, py + 34], fill=(150, 62, 24))
    d.ellipse([cx + 40, cy - 90, cx + 110, cy - 30], fill=(245, 245, 240))  # egg
    d.ellipse([cx + 60, cy - 74, cx + 92, cy - 44], fill=(250, 200, 40))


# ---------------- customer: Zomato app ----------------
def app_item():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 330], fill="white"); status(d)
    paste_logo(im, ZLOGO, 70, 140, 74)
    d.line([0, 330, W, 330], fill=LINE, width=3)
    d.text((70, 420), SHOP, font=f(64), fill=INK)
    d.text((70, 510), "Biryani · Tolichowki · 2.1 km", font=f(40, "Regular"), fill=GREY)
    d.rounded_rectangle([W - 250, 410, W - 70, 490], 18, fill=GREEN)
    d.text((W - 160, 450), "4.1 ★", font=f(42), fill="white", anchor="mm")
    d.line([70, 600, W - 70, 600], fill=LINE, width=3)
    d.text((70, 660), "Recommended", font=f(50), fill=INK)
    # hero item
    y = 760
    d.rounded_rectangle([50, y, W - 50, y + 640], 36, fill="white")
    food_photo(d, W - 470, y + 40, W - 90, y + 420)
    d.text((100, y + 70), "Chicken Dum", font=f(58), fill=INK)
    d.text((100, y + 140), "Biryani", font=f(58), fill=INK)
    d.text((100, y + 260), "₹220", font=f(96), fill=INK)
    d.text((100, y + 380), "Serves 1 · Bestseller", font=f(38, "Regular"), fill=GREY)
    d.rounded_rectangle([W - 400, y + 450, W - 160, y + 560], 24, fill=(255, 242, 244), outline=RED, width=4)
    d.text((W - 280, y + 505), "ADD", font=f(52), fill=RED, anchor="mm")
    # second item (dimmer)
    y = 1460
    d.rounded_rectangle([50, y, W - 50, y + 400], 36, fill="white")
    d.text((100, y + 70), "Mutton Dum Biryani", font=f(52), fill=INK)
    d.text((100, y + 160), "₹330", font=f(64), fill=INK)
    d.text((100, y + 260), "Serves 1", font=f(38, "Regular"), fill=GREY)
    im.save(f"{OUT}/zm_app_item.png")


def cart(k):
    """k lines shown: 1 item total, 2 + delivery, 3 + platform, 4 + GST, 5 + to pay"""
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 330], fill="white"); status(d)
    d.text((70, 200), "Bill details", font=f(70), fill=INK, anchor="lm")
    paste_logo(im, ZLOGO, W - 330, 175, 50)
    d.line([0, 330, W, 330], fill=LINE, width=3)
    d.rounded_rectangle([50, 400, W - 50, 700], 36, fill="white")
    d.text((100, 470), "Chicken Dum Biryani", font=f(54), fill=INK)
    d.text((100, 560), SHOP, font=f(40, "Regular"), fill=GREY)
    d.text((W - 100, 520), "₹220", font=f(58), fill=INK, anchor="ra")
    d.rounded_rectangle([50, 760, W - 50, 1900], 36, fill="white")
    rows = [("Item total", "₹220", INK), ("Delivery fee", "₹15", RED), ("Platform fee", "₹10", RED),
            ("GST & restaurant charges", "₹11", RED)]
    y = 860
    for i, (a, b, col) in enumerate(rows):
        if i < k:
            new = (i == k - 1) and i > 0 and k < 5
            if new:
                d.rounded_rectangle([80, y - 60, W - 80, y + 70], 22, fill=(255, 236, 238))
            d.text((110, y), a, font=f(54, "Bold" if new else "Medium"), fill=col if i else INK, anchor="lm")
            d.text((W - 110, y), b, font=f(58), fill=col if i else INK, anchor="rm")
        y += 200
    if k >= 5:
        d.line([110, y - 40, W - 110, y - 40], fill=LINE, width=4)
        d.text((110, y + 90), "To pay", font=f(66), fill=INK, anchor="lm")
        d.text((W - 110, y + 90), "₹256", font=f(80), fill=INK, anchor="rm")
    d.rounded_rectangle([50, 2040, W - 50, 2220], 36, fill=RED)
    d.text((W // 2, 2130), "Place order", font=f(62), fill="white", anchor="mm")
    im.save(f"{OUT}/zm_cart_{k}.png")


# ---------------- restaurant owner: partner app ----------------
def partner_head(d, im, title):
    d.rectangle([0, 0, W, 360], fill=(30, 30, 34)); status(d, dark=True)
    paste_logo(im, ZLOGO, 70, 140, 56, col=(255, 255, 255))
    d.text((70, 260), "Restaurant Partner", font=f(44, "Medium"), fill=(200, 200, 205))
    d.text((70, 450), title, font=f(68), fill=INK, anchor="lm")


def partner_menu():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    partner_head(d, im, "Menu · " + SHOP.split()[0])
    items = [("Chicken Dum Biryani", "₹220", True), ("Mutton Dum Biryani", "₹330", False), ("Chicken 65", "₹240", False),
             ("Double Ka Meetha", "₹90", False)]
    y = 560
    for name, p, hero in items:
        d.rounded_rectangle([50, y, W - 50, y + 300], 32, fill="white", outline=RED if hero else None, width=5 if hero else 0)
        d.text((100, y + 90), name, font=f(54 if hero else 50), fill=INK, anchor="lm")
        d.text((100, y + 200), p, font=f(70 if hero else 56), fill=INK, anchor="lm")
        d.rounded_rectangle([W - 330, y + 160, W - 100, y + 250], 20, outline=(60, 60, 66), width=4)
        d.text((W - 215, y + 205), "Edit price", font=f(38, "Medium"), fill=(60, 60, 66), anchor="mm")
        y += 340
    d.text((W // 2, 2000), "You set the price customers see on the app", font=f(40, "Medium"), fill=GREY, anchor="mm")
    im.save(f"{OUT}/zm_partner_menu.png")


def partner_payout(hl):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    partner_head(d, im, "Order #4821")
    d.rounded_rectangle([50, 560, W - 50, 860], 32, fill="white")
    d.text((100, 650), "1 × Chicken Dum Biryani", font=f(52), fill=INK, anchor="lm")
    d.text((100, 760), "Delivered", font=f(42, "Medium"), fill=GREEN, anchor="lm")
    d.text((W - 100, 650), "₹220", font=f(58), fill=INK, anchor="rm")
    d.rounded_rectangle([50, 920, W - 50, 1700], 32, fill="white")
    d.text((100, 1010), "Your payout", font=f(56), fill=INK, anchor="lm")
    d.text((100, 1160), "Order value", font=f(50, "Medium"), fill=INK, anchor="lm")
    d.text((W - 100, 1160), "₹220", font=f(54), fill=INK, anchor="rm")
    if hl:
        d.rounded_rectangle([80, 1250, W - 80, 1440], 24, fill=(255, 232, 235))
    d.text((110, 1310), "Commission to Zomato", font=f(50, "Bold" if hl else "Medium"), fill=RED, anchor="lm")
    d.text((110, 1385), "on every order", font=f(40, "Medium"), fill=RED, anchor="lm")
    d.text((W - 110, 1345), "deducted", font=f(50), fill=RED, anchor="rm")
    d.line([110, 1500, W - 110, 1500], fill=LINE, width=4)
    d.text((100, 1600), "You receive", font=f(54), fill=INK, anchor="lm")
    d.text((W - 100, 1600), "less than ₹220", font=f(50), fill=INK, anchor="rm")
    im.save(f"{OUT}/zm_payout_{int(hl)}.png")


def partner_edit(price, cursor):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    partner_head(d, im, "Edit price")
    d.rounded_rectangle([50, 560, W - 50, 1300], 32, fill="white")
    d.text((100, 660), "Chicken Dum Biryani", font=f(56), fill=INK, anchor="lm")
    d.text((100, 800), "Price on Zomato", font=f(44, "Medium"), fill=GREY, anchor="lm")
    d.rounded_rectangle([100, 870, W - 100, 1080], 26, fill=(250, 250, 252), outline=RED, width=6)
    d.text((150, 975), "₹" + price, font=f(110), fill=INK, anchor="lm")
    if cursor:
        x = 150 + d.textlength("₹" + price, font=f(110)) + 12
        d.rectangle([x, 920, x + 8, 1030], fill=RED)
    d.text((100, 1180), "Menu price in shop: ₹200", font=f(44, "Medium"), fill=GREY, anchor="lm")
    d.rounded_rectangle([50, 2040, W - 50, 2220], 36, fill=RED if price == "220" else (210, 210, 214))
    d.text((W // 2, 2130), "Save", font=f(62), fill="white", anchor="mm")
    im.save(f"{OUT}/zm_edit_{price}.png")


# ---------------- the shop's menu board (3:2, hung on the back wall) ----------------
def menu_board():
    Wb, Hb = 1800, 1200
    im = Image.new("RGB", (Wb, Hb), (22, 60, 38)); d = ImageDraw.Draw(im)
    d.rectangle([24, 24, Wb - 24, Hb - 24], outline=(235, 200, 80), width=10)
    d.text((Wb // 2, 120), "MENU", font=f(110), fill=(250, 214, 90), anchor="mm")
    items = [("CHICKEN DUM BIRYANI", "200", True), ("MUTTON DUM BIRYANI", "300", False), ("CHICKEN 65", "220", False),
             ("EGG BIRYANI", "150", False), ("DOUBLE KA MEETHA", "80", False)]
    y = 290
    for name, p, hero in items:
        if hero:
            d.rectangle([60, y - 75, Wb - 60, y + 75], fill=(250, 214, 90))
        col = (30, 30, 30) if hero else (245, 245, 235)
        d.text((100, y), name, font=f(84 if hero else 66), fill=col, anchor="lm")
        d.text((Wb - 100, y), "₹" + p, font=f(96 if hero else 70), fill=col, anchor="rm")
        y += 190 if hero else 165
    im.save(f"{OUT}/zm_menuboard.png")


# ---------------- the Jefferies report (A4 portrait) ----------------
def report():
    Wr, Hr = 1240, 1754
    im = Image.new("RGB", (Wr, Hr), (252, 252, 250)); d = ImageDraw.Draw(im)
    paste_logo(im, JLOGO, 90, 90, 92, col=(20, 40, 80))
    d.line([90, 240, Wr - 90, 240], fill=(20, 40, 80), width=5)
    d.text((90, 300), "INDIA INTERNET · EQUITY RESEARCH", font=f(34, "Medium"), fill=(90, 95, 110))
    d.text((90, 390), "Food delivery:", font=f(84), fill=INK)
    d.text((90, 490), "menu price vs app price", font=f(70, "Medium"), fill=INK)
    stats = [("80", "restaurants"), ("240", "orders"), ("8", "cities")]
    x = 90
    for n, lab in stats:
        d.text((x, 680), n, font=f(120), fill=(20, 40, 80))
        d.text((x, 830), lab, font=f(40, "Medium"), fill=GREY)
        x += 370
    d.line([90, 950, Wr - 90, 950], fill=LINE, width=3)
    import random
    rnd = random.Random(2)
    y = 1010
    while y < Hr - 140:
        wl = rnd.randint(700, Wr - 180)
        d.rounded_rectangle([90, y, 90 + wl, y + 18], 9, fill=(212, 214, 220))
        y += 46 if rnd.random() > 0.15 else 90
    im.save(f"{OUT}/zm_report.png")


app_item()
for k in range(1, 6):
    cart(k)
partner_menu(); partner_payout(False); partner_payout(True)
partner_edit("200", False); partner_edit("220", True)
menu_board(); report()
print("ok")
