"""Reel 12 (No cost EMI): phone screens of an invented shopping app + a credit card face. Run with normal python.
All prices are EXAMPLE numbers (phone 30,000; interest 1,500; GST 18% of it = 270; processing fee 199).
"""
import os
from PIL import Image, ImageDraw, ImageFont

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
OUT = os.path.join(R, "ui")
F = __import__("bwy_paths").BOLD; FR = __import__("bwy_paths").REGULAR; FU = __import__("bwy_paths").UI
BLUE = (28, 78, 190); INK = (10, 10, 14); GREY = (70, 72, 80); GREEN = (0, 120, 50); RED = (190, 20, 25); LINE = (226, 228, 234)
W, H = 1080, 2340


def f(p, s):
    return ImageFont.truetype(p, s)


def base(title):
    im = Image.new("RGB", (W, H), (244, 245, 248)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=BLUE)
    d.text((60, 40), "9:41", font=f(F, 44), fill="white")
    d.text((60, 200), title, font=f(F, 76), fill="white", anchor="lm")
    return im, d


def phone_art(d, cx, cy, s=1.0):
    """simple product render of an invented phone"""
    w, h = int(300 * s), int(620 * s)
    d.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], int(48 * s), fill=(30, 32, 40))
    d.rounded_rectangle([cx - w // 2 + 14, cy - h // 2 + 14, cx + w // 2 - 14, cy + h // 2 - 14], int(38 * s), fill=(70, 110, 200))
    d.ellipse([cx - 60 * s, cy - 120 * s, cx + 90 * s, cy + 30 * s], fill=(150, 190, 250))
    d.ellipse([cx - 20 * s, cy + 20 * s, cx + 120 * s, cy + 160 * s], fill=(110, 80, 200))


def card(d, y0, y1, outline=None, fill="white"):
    d.rounded_rectangle([50, y0, W - 50, y1], 34, fill=fill, outline=outline, width=6 if outline else 0)


def row(d, y, label, amount, col=INK, bold=False, hl=None):
    if hl:
        d.rounded_rectangle([66, y - 78, W - 66, y + 78], 24, fill=hl)
    d.text((100, y), label, font=f(F, 64), fill=col, anchor="lm")
    d.text((W - 100, y), amount, font=f(FU, 76), fill=col, anchor="rm")


def product():
    im, d = base("ShopNow")
    card(d, 360, 1250)
    phone_art(d, W // 2, 800)
    d.text((90, 1350), "Nova X 5G (128 GB)", font=f(F, 66), fill=INK)
    d.text((90, 1470), "₹30,000", font=f(FU, 110), fill=INK)
    d.rounded_rectangle([90, 1640, W - 90, 1760], 26, fill=(230, 244, 236))
    d.text((W // 2, 1700), "No Cost EMI from ₹5,000/month", font=f(FU, 52), fill=GREEN, anchor="mm")
    d.rounded_rectangle([90, 2050, W - 90, 2210], 32, fill=(250, 180, 30))
    d.text((W // 2, 2130), "BUY NOW", font=f(F, 70), fill=INK, anchor="mm")
    im.save(f"{OUT}/emi_product.png")


def options(sel):
    im, d = base("Payment")
    d.text((90, 400), "Choose how to pay", font=f(F, 58), fill=INK)
    items = [("Pay in full", "UPI / Card / Net banking"), ("No Cost EMI", "6 months × ₹5,000"), ("Standard EMI", "Bank interest applies")]
    for k, (a, b) in enumerate(items):
        y0 = 540 + k * 330; on = sel and k == 1
        card(d, y0, y0 + 270, outline=BLUE if on else None, fill=(236, 242, 255) if on else "white")
        d.ellipse([110, y0 + 95, 190, y0 + 175], outline=BLUE if on else GREY, width=8)
        if on:
            d.ellipse([128, y0 + 113, 172, y0 + 157], fill=BLUE)
        d.text((240, y0 + 100), a, font=f(F, 72), fill=INK, anchor="lm")
        d.text((240, y0 + 180), b, font=f(FU if "₹" in b else FR, 46), fill=GREY, anchor="lm")
    if sel:
        d.rounded_rectangle([90, 2050, W - 90, 2210], 32, fill=BLUE)
        d.text((W // 2, 2130), "CONTINUE", font=f(F, 70), fill="white", anchor="mm")
    im.save(f"{OUT}/emi_options{'_sel' if sel else ''}.png")


def plan(stage):
    """stage: interest -> discount -> total -> gst -> fee"""
    im, d = base("No Cost EMI · 6 months")
    card(d, 360, 2000)
    y = 480
    row(d, y, "Phone price", "₹30,000"); y += 210
    row(d, y, "Bank interest", "+ ₹1,500", col=RED, bold=True, hl=(253, 225, 225) if stage == "interest" else None); y += 210
    if stage in ("discount", "total", "gst", "fee"):
        row(d, y, "EMI discount", "– ₹1,500", col=GREEN, bold=True, hl=(215, 242, 225) if stage == "discount" else None)
    y += 170
    d.line([110, y - 40, W - 110, y - 40], fill=LINE, width=4)
    if stage in ("total", "gst", "fee"):
        row(d, y + 40, "Total", "₹30,000", bold=True, hl=(236, 242, 255) if stage == "total" else None)
    y += 230
    if stage in ("gst", "fee"):
        row(d, y, "GST 18%", "+ ₹270", col=RED, bold=True, hl=(253, 225, 225) if stage == "gst" else None)
    y += 210
    if stage == "fee":
        row(d, y, "Processing fee", "+ ₹199", col=RED, bold=True, hl=(253, 235, 235))
    im.save(f"{OUT}/emi_plan_{stage}.png")


def offers(stage):
    im, d = base("Offers")
    d.text((90, 400), "Bank offer on this phone", font=f(F, 58), fill=INK)
    card(d, 520, 900, fill=(228, 246, 236))
    d.text((110, 640), "Pay in full", font=f(F, 74), fill=INK, anchor="lm")
    d.text((110, 760), "₹1,500 discount", font=f(FU, 52), fill=GREEN, anchor="lm")
    d.ellipse([W - 230, 620, W - 110, 740], fill=GREEN)
    d.line([(W - 200, 682), (W - 178, 708), (W - 140, 652)], fill="white", width=14, joint="curve")
    if stage == "b":
        card(d, 980, 1360, fill=(253, 235, 235))
        d.text((110, 1100), "No Cost EMI", font=f(F, 74), fill=INK, anchor="lm")
        d.text((110, 1220), "Not applicable", font=f(F, 60), fill=RED, anchor="lm")
        d.ellipse([W - 230, 1080, W - 110, 1200], fill=RED)
        d.line([(W - 200, 1110), (W - 140, 1170)], fill="white", width=14); d.line([(W - 140, 1110), (W - 200, 1170)], fill="white", width=14)
    im.save(f"{OUT}/emi_offers_{stage}.png")


def bill(k):
    """final EMI summary; k = how many of interest / GST / fee are highlighted (0-3)"""
    im, d = base("Your EMI bill")
    card(d, 360, 2100)
    y = 480
    row(d, y, "Phone price", "₹30,000"); y += 200
    row(d, y, "Interest", "₹1,500", col=RED if k >= 1 else INK, bold=k >= 1, hl=(253, 225, 225) if k >= 1 else None); y += 200
    row(d, y, "Discount", "– ₹1,500", col=GREEN); y += 200
    row(d, y, "GST on interest", "₹270", col=RED if k >= 2 else INK, bold=k >= 2, hl=(253, 225, 225) if k >= 2 else None); y += 200
    row(d, y, "Processing fee", "₹199", col=RED if k >= 3 else INK, bold=k >= 3, hl=(253, 225, 225) if k >= 3 else None); y += 160
    d.line([110, y, W - 110, y], fill=LINE, width=4); y += 140
    row(d, y, "You pay", "₹30,469", bold=True)
    im.save(f"{OUT}/emi_bill_{k}.png")


def card_face():
    Wc, Hc = 1712, 1080
    im = Image.new("RGB", (Wc, Hc)); d = ImageDraw.Draw(im)
    for yy in range(Hc):
        t = yy / Hc
        d.line([(0, yy), (Wc, yy)], fill=(int(18 + 30 * t), int(30 + 20 * t), int(70 + 60 * t)))
    d.ellipse([900, -400, 2200, 900], fill=(40, 70, 150))
    d.text((110, 120), "APEX BANK", font=f(F, 96), fill="white")
    d.rounded_rectangle([130, 380, 360, 560], 26, fill=(212, 178, 96))
    for k in range(3):
        d.line([(130, 440 + k * 40), (360, 440 + k * 40)], fill=(170, 140, 70), width=6)
    d.text((130, 700), "4382  ••••  ••••  1947", font=f(FU, 92), fill=(235, 238, 245))
    d.text((130, 900), "CREDIT", font=f(F, 64), fill=(200, 210, 230))
    im.save(f"{OUT}/emi_cardface.png")


def tv_off():
    Image.new("RGB", (640, 360), (6, 6, 8)).save(f"{OUT}/tv_off.png")


product(); options(False); options(True)
for s in ("interest", "discount", "total", "gst", "fee"):
    plan(s)
offers("a"); offers("b")
for k in range(4):
    bill(k)
card_face(); tv_off()
print("ok")
