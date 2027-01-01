"""Driver-app earning screens for the Rapido reel (commission story told on the phone, not with flying notes)."""
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SF = __import__("bwy_paths").UI
W, H = 1080, 2340
def f(sz, wt=700):
    ft = ImageFont.truetype(SF, sz)
    try: __import__("bwy_paths").vary(ft, [100, 28, 400, wt])
    except Exception: pass
    return ft

def screen(brand, cut):
    dark = brand == "uber"
    bg = (0, 0, 0) if dark else (18, 18, 20)
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    d.text((60, 40), "9:41", font=f(44), fill=(235, 235, 235))
    if brand == "uber":
        lg = Image.open(f"{R}/logos/uber.png").convert("RGBA"); lg.thumbnail((360, 130))
        wht = Image.new("RGBA", lg.size, (255, 255, 255, 255)); wht.putalpha(lg.split()[3]); im.paste(wht, (W // 2 - lg.width // 2, 230), wht)
    else:
        lg = Image.open(f"{R}/logos/rapido.png").convert("RGBA"); lg.thumbnail((440, 200)); im.paste(lg, (W // 2 - lg.width // 2, 200), lg)
    d.text((W // 2, 560), "Trip completed", font=f(64, 600), fill=(200, 200, 200), anchor="mm")
    d.text((W // 2, 800), "₹150", font=f(230, 800), fill="white", anchor="mm")
    d.text((W // 2, 990), "Ride fare", font=f(52, 500), fill=(150, 150, 150), anchor="mm")
    y = 1220
    d.line([(90, y), (W - 90, y)], fill=(60, 60, 60), width=4)
    if cut is not None:
        red, green = (240, 70, 60), (60, 205, 110)
        c = red if cut else green
        d.text((90, y + 120), "Commission", font=f(66, 600), fill=(220, 220, 220), anchor="lm")
        d.text((W - 90, y + 120), ("−₹%d" % cut) if cut else "₹0", font=f(80, 800), fill=c, anchor="rm")
        d.line([(90, y + 240), (W - 90, y + 240)], fill=(60, 60, 60), width=4)
        d.text((90, y + 370), "You earn", font=f(66, 600), fill=(220, 220, 220), anchor="lm")
        d.text((W - 90, y + 370), "₹%d" % (150 - cut), font=f(110, 800), fill=green if not cut else "white", anchor="rm")
    im.save(f"{R}/ui/earn_{brand}_{'x' if cut is None else cut}.png")

screen("uber", None); screen("uber", 30); screen("rapido", 0)
print("ok")
