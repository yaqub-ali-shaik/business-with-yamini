"""In-world screens for reel 20 (RCB sale). Normal Python. Real logos (brand folder + assets/photos/rcb20), real Mallya photo (Wikimedia, credited in LOG.md)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
H0 = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(H0, "..", "assets", "ui"); PH = os.path.join(H0, "..", "assets", "photos")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
RED0, RED1 = (24, 3, 5), (165, 18, 26)


def font(s, wt=900):
    f = ImageFont.truetype(__import__("bwy_paths").UI, s)
    try: __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception: pass
    return f


def logo(p, box):
    p = p if os.path.exists(p) else os.path.join(LOGOS, f"logo-{p}.png")
    im = Image.open(p).convert("RGBA"); im = ImageOps.contain(im, box, Image.LANCZOS); return im


def glow(W, H, c0, c1, cx=0.5):
    im = Image.new("RGB", (W, H), c0); g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse([W * (cx - 0.38), -H * 0.2, W * (cx + 0.38), H * 1.2], fill=255)
    im.paste(Image.new("RGB", (W, H), c1), (0, 0), g.filter(ImageFilter.GaussianBlur(W // 8))); return im


def put(im, lg, cx, cy): im.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)
def text(im, s, cx, cy, size, col, wt=900): ImageDraw.Draw(im).text((cx, cy), s, font=font(size, wt), fill=col, anchor="mm")
def save(im, n): im.save(os.path.join(UI, n + ".png"))


W, H = 1800, 1500
im = glow(W, H, RED0, RED1); put(im, logo("rcb", (1150, 1250)), W / 2, H / 2); save(im, "r20_big")
im = glow(W, H, RED0, RED1); put(im, logo("rcb", (760, 760)), W / 2, 470); text(im, "SOLD", W / 2, 1160, 520, (255, 214, 120)); save(im, "r20_big_sold")
im = glow(W, H, RED0, RED1); put(im, logo("rcb", (800, 800)), W / 2, 480); text(im, "CHAMPIONS", W / 2, 1040, 250, (255, 214, 120)); text(im, "2025  •  2026", W / 2, 1270, 190, (255, 255, 255)); save(im, "r20_big_champs")
W, H = 2400, 1000                       # hall LED wall
im = glow(W, H, RED0, RED1); put(im, logo("rcb", (820, 860)), W / 2, H / 2); save(im, "r20_hall")
im = glow(W, H, (8, 10, 26), (70, 14, 30), 0.7)
p = Image.open(os.path.join(PH, "rcb20", "photo-mallya.jpg")).convert("RGB"); w, h = p.size
p = p.crop((int(w * 0.14), int(h * 0.02), int(w * 0.97), int(h * 0.97))); p = p.resize((int(p.width * H / p.height), H), Image.LANCZOS)
m = Image.new("L", p.size, 255); d = ImageDraw.Draw(m)
for i in range(170):
    d.line([(p.width - 1 - i, 0), (p.width - 1 - i, H)], fill=int(255 * i / 170)); d.line([(i, 0), (i, H)], fill=int(255 * i / 170))
im.paste(p, (430, 0), m); put(im, logo("rcb", (500, 560)), 1690, H / 2); save(im, "r20_hall_mallya")
W, H = 1200, 1500                       # podcast wall screen
p = Image.open(os.path.join(PH, "rcb20", "photo-mallya.jpg")).convert("RGB"); save(ImageOps.fit(p, (W, H), Image.LANCZOS, centering=(0.52, 0.3)), "r20_mallya_tall")
B = lambda n: os.path.join(PH, "rcb20", n)
W, H = 1600, 900                        # rooftop signs
im = Image.new("RGB", (W, H), (255, 255, 255)); put(im, logo(B("logo-adityabirla.png"), (1400, 830)), W / 2, H / 2); save(im, "r20_sign_birla")
im = Image.new("RGB", (W, H), (250, 250, 248)); put(im, logo(B("logo-timesgroup.png"), (1200, 780)), W / 2, H / 2); save(im, "r20_sign_times")
im = Image.new("RGB", (W, H), (0, 0, 0)); put(im, logo(B("logo-blackstone.png"), (1500, 700)), W / 2, H / 2 - 60); save(im, "r20_sign_blackstone")
im = Image.new("RGB", (W, H), (18, 44, 92)); text(im, "BOLT", W / 2, 340, 330, (255, 255, 255), 800); text(im, "VENTURES", W / 2, 620, 210, (255, 255, 255), 500); save(im, "r20_sign_bolt")
W, H = 1600, 900                        # gate sign, flag, paddle, tv
im = glow(W, H, (8, 16, 60), (24, 52, 150)); lg = logo("ipl", (1200, 760)); lg = Image.merge("RGBA", (*Image.new("RGB", lg.size, (245, 248, 255)).split(), lg.getchannel("A"))); put(im, lg, W / 2, H / 2); save(im, "r20_gate_ipl")
im = Image.new("RGB", (1500, 1000), (196, 20, 28)); put(im, logo("rcb", (820, 820)), 750, 500); save(im, "r20_flag")
im = Image.new("RGB", (600, 600), (255, 255, 255)); put(im, logo("rcb", (500, 500)), 300, 300); save(im, "r20_paddle")
im = glow(1600, 900, RED0, RED1); k = Image.open(os.path.join(PH, "kohli_rcb.png")).convert("RGBA").crop((150, 0, 900, 760)); k = k.resize((int(750 * 900 / 760), 900), Image.LANCZOS)
im.paste(k, (0, 0), k); put(im, logo("rcb", (360, 360)), 1190, 230); text(im, "CHAMPIONS", 1180, 520, 112, (255, 214, 120)); text(im, "2025 • 2026", 1190, 670, 110, (255, 255, 255)); save(im, "r20_tv")
for sent in (0, 1):                     # phone: a chat with this reel shared in it
    W, H = 828, 1800; im = Image.new("RGB", (W, H), (236, 229, 221)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 210], fill=(18, 92, 82)); put(im, logo("rcb", (110, 110)), 110, 140); d.text((190, 105), "RCB Fans", font=font(58, 700), fill="white")
    d.rounded_rectangle([60, 270, 540, 370], 28, fill="white"); d.text((92, 292), "Ee sala cup namde!", font=font(44, 500), fill=(20, 20, 20))
    if sent:
        d.rounded_rectangle([190, 430, 780, 1290], 34, fill=(217, 253, 211))
        t = Image.open(os.path.join(UI, "r20_big_sold.png")); bg = glow(550, 740, RED0, RED1); t = ImageOps.contain(t, (550, 740)); bg.paste(t, (0, 140)); im.paste(bg, (210, 450)); d.ellipse([420, 755, 550, 885], fill=(255, 255, 255)); d.polygon([(468, 785), (468, 855), (526, 820)], fill=(20, 20, 20))
        d.text((212, 1212), "RCB sold!", font=font(46, 500), fill=(20, 20, 20)); d.line([(700, 1244), (716, 1260), (742, 1226)], fill=(60, 160, 230), width=7, joint="curve")
    d.rounded_rectangle([30, 1660, 690, 1760], 50, fill="white"); d.text((70, 1684), "Message", font=font(44, 400), fill=(140, 140, 140)); d.ellipse([712, 1655, 812, 1755], fill=(18, 140, 100)); d.polygon([(744, 1680), (744, 1730), (790, 1705)], fill="white")
    save(im, f"r20_chat{sent}")
sh = Image.new("RGB", (1800, 1130), (90, 90, 90)); x = y = 0
for n in ("big", "big_sold", "big_champs", "hall", "hall_mallya", "mallya_tall", "sign_birla", "sign_times", "sign_blackstone", "sign_bolt", "gate_ipl", "flag", "paddle", "tv", "chat0", "chat1"):
    a = Image.open(os.path.join(UI, f"r20_{n}.png")).convert("RGB"); a = ImageOps.contain(a, (440, 270))
    if x + a.width > 1800: x, y = 0, y + 280
    sh.paste(a, (x, y)); x += a.width + 8
sh.save(os.path.join(H0, "..", "qc", "r20_ui.jpg")); print("ok")
