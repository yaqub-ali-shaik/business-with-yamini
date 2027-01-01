"""Printed bills for reel 16 (rates: TGERC 2026-27 domestic, 1 kW). Writes assets/ui/bill16_*.png"""
import os
from PIL import Image, ImageDraw, ImageFont
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui"); F = os.path.join(UI, "..", "fonts")
fh = lambda s: ImageFont.truetype(os.path.join(F, "NumHeavy.ttf"), s)
fm = lambda s: ImageFont.truetype(os.path.join(F, "NumMedium.ttf"), s)
R = "₹"
def bill(name, units, rows, total, col):
    im = Image.new("RGB", (900, 1300), (250, 249, 244)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 150), fill=(28, 74, 140)); d.text((50, 42), "ELECTRICITY BILL", font=fh(62), fill="white")
    d.text((50, 190), "Domestic   1 month", font=fm(38), fill=(90, 95, 105))
    d.text((50, 270), "UNITS", font=fm(44), fill=(60, 64, 72)); d.text((850, 235), str(units), font=fh(130), fill=(20, 22, 28), anchor="ra")
    y = 430; d.line((50, y - 20, 850, y - 20), fill=(170, 172, 178), width=4)
    for a, b in rows:
        d.text((50, y), a, font=fm(42), fill=(60, 64, 72)); d.text((850, y), b, font=fm(42), fill=(30, 32, 38), anchor="ra"); y += 82
    d.line((50, 960, 850, 960), fill=(170, 172, 178), width=4)
    d.text((50, 1030), "TOTAL", font=fh(56), fill=(20, 22, 28)); d.text((850, 990), total, font=fh(150), fill=col, anchor="ra")
    im.save(os.path.join(UI, f"bill16_{name}.png"))
bill("200", 200, [("100 x 3.40", "340"), ("100 x 4.80", "480"), ("Fixed + duty", "22"), ("Customer charge", "90")], R + "932", (20, 120, 60))
bill("201", 201, [("200 x 5.10", "1,020"), ("1 x 7.70", "7.70"), ("Fixed + duty", "22"), ("Customer charge", "100")], R + "1,150", (200, 30, 25))
bill("zero", 200, [("Gruha Jyothi", "")], R + "0", (20, 120, 60))
