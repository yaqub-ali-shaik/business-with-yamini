"""In-world screens, jerseys and books for reel 21 (Dhoni salary). Normal Python.
Player photos: official IPL headshots (documents.iplt20.com, 2025 and 2026). Logos: brand folder."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
H0 = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(H0, "..", "assets", "ui"); PH = os.path.join(H0, "..", "assets", "photos", "dhoni21")
src = open(os.path.join(H0, "make_jerseys.py")).read().split("for t in TEAMS:")[0].replace("__file__", repr(os.path.join(H0, "make_jerseys.py")))
J = {}; exec(src, J); LOGOS = J["LOGOS"]
NAVY0, NAVY1, YEL = (6, 10, 34), (26, 62, 150), (255, 205, 20)


def font(s, wt=900):
    f = ImageFont.truetype(__import__("bwy_paths").UI, s)
    try: __import__("bwy_paths").vary(f, [100, 28, 400, wt])
    except Exception: pass
    return f


def logo(n, box, white=False):
    im = ImageOps.contain(Image.open(os.path.join(LOGOS, f"logo-{n}.png")).convert("RGBA"), box, Image.LANCZOS)
    return Image.merge("RGBA", (*Image.new("RGB", im.size, (245, 248, 255)).split(), im.getchannel("A"))) if white else im


def glow(W, H, c0=NAVY0, c1=NAVY1, cx=0.5):
    im = Image.new("RGB", (W, H), c0); g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse([W * (cx - .42), -H * .1, W * (cx + .42), H * 1.1], fill=255)
    im.paste(Image.new("RGB", (W, H), c1), (0, 0), g.filter(ImageFilter.GaussianBlur(W // 8))); return im


def put(im, lg, cx, cy): im.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)
def text(im, s, cx, cy, size, col, wt=900): ImageDraw.Draw(im).text((cx, cy), s, font=font(size, wt), fill=col, anchor="mm")
def save(im, n): im.save(os.path.join(UI, "r21_" + n + ".png"))
def ph(n, size): im = Image.open(os.path.join(PH, n + ".png")).convert("RGBA"); return im.resize((size, size), Image.LANCZOS)


for who, f in (("jadeja", "jadeja_csk_2025"), ("dhoni", "dhoni_csk_2025")):        # tall LED panels behind the money
    W, H = 1000, 1500; im = glow(W, H); lg = logo("csk", (560, 560)); lg.putalpha(lg.getchannel("A").point(lambda v: v // 4)); put(im, lg, W / 2, 330)
    p = ph(f, 1420); im.paste(p, ((W - 1420) // 2, H - 1420), p); save(im, who)
W, H = 1800, 1500; im = glow(W, H); p = ph("dhoni_csk_2026", 1460); im.paste(p, (170, 40), p); save(im, "big")   # stadium screen
W, H = 1600, 900; im = glow(W, H, cx=.35); p = ph("dhoni_csk_2026", 960); im.paste(p, (40, 0), p); put(im, logo("csk", (520, 520)), 1190, 450); save(im, "tv")
W, H = 2400, 1000; im = glow(W, H); put(im, logo("ipl", (620, 560), True), W / 2, 420); text(im, "PLAYER RETENTION 2025", W / 2, 840, 100, (190, 208, 255), 700); save(im, "hall")
im = Image.new("RGB", (1500, 1000), YEL); put(im, logo("csk", (820, 820)), 750, 500); save(im, "flag")
W, H = 1000, 1400; im = glow(W, H, (8, 14, 50), (20, 44, 130)); d = ImageDraw.Draw(im); d.rectangle([50, 50, W - 50, H - 50], outline=(222, 180, 90), width=8)
put(im, logo("ipl", (560, 480), True), W / 2, 470); text(im, "PLAYER", W / 2, 900, 150, (240, 205, 120)); text(im, "RULES", W / 2, 1070, 190, (240, 205, 120)); save(im, "cover")
cols = [(96, 30, 28), (30, 52, 86), (40, 74, 52), (112, 78, 34), (70, 44, 80), (58, 58, 64)]
for i, y in enumerate(range(2008, 2025)):
    W, H = 220, 1200; im = Image.new("RGB", (W, H), (150, 108, 48) if y == 2008 else cols[i % 6]); d = ImageDraw.Draw(im)
    for b in (90, 1090): d.rectangle([0, b, W, b + 16], fill=(214, 176, 96))
    t = Image.new("RGBA", (800, W), (0, 0, 0, 0)); ImageDraw.Draw(t).text((400, W / 2), f"RULES {y}", font=font(118, 800), fill=(240, 218, 160), anchor="mm"); t = t.rotate(-90, expand=True); im.paste(t, (0, 200), t); save(im, f"spine{y}")
for i, c in enumerate(cols):
    im = Image.new("RGB", (220, 1200), c); d = ImageDraw.Draw(im)
    for b in (90, 250, 1090): d.rectangle([0, b, 220, b + 14], fill=(190, 154, 84))
    save(im, f"plain{i}")
# jerseys with a 7 on the back
J["TEAMS"]["ind"] = ((0.04, 0.22, 0.66), (0.04, 0.16, 0.50)); J["make"]("ind")
for t, c in (("csk", (20, 40, 110)), ("ind", (255, 150, 40))):
    im = Image.open(os.path.join(J["OUT"], f"jersey_{t}.png")).convert("RGB"); W, H = im.size
    text(im, "7", W * .53, H * .235, int(W * .15), c); im.save(os.path.join(J["OUT"], f"jersey_{t}7.png"))
print("ui ok", W, H)
