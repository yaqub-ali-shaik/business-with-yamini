"""CADOA ad artwork. Real logo and look from https://cadoa.in (checked 2026-12-29): white + black for customers, black + gold for providers.
The phone screens are simplified, larger-text versions of the site for a reel, not exact copies. Ravi Kumar and Kukatpally are sample entries."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); OUT = os.path.join(A, "ui"); FU = __import__("bwy_paths").UI
INK = (22, 22, 22); GREY = (110, 110, 122); LINE = (222, 222, 226); GOLD = (240, 200, 101); GRN = (22, 160, 84); PALE = (244, 244, 245); BK = (6, 6, 6); DL = (62, 58, 48)
def f(s, w="Bold"):
    ft = ImageFont.truetype(FU, s)
    try: __import__("bwy_paths").vary(ft, w)
    except Exception: pass
    return ft
def save(im, n): im.save(f"{OUT}/cado_{n}.png")
def logo(n, h, col):                             # small web logo, enlarged with clean edges
    a = Image.open(os.path.join(A, "logos", n)).convert("RGBA").getchannel("A"); a = a.resize((a.width * 8, a.height * 8), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, int((v - 128) * 5 + 128)))); a = a.crop(a.getbbox()); a = a.resize((int(a.width * h / a.height), h), Image.LANCZOS); o = Image.new("RGBA", a.size, (*col, 0)); o.putalpha(a); return o
full = lambda h, c=(255, 255, 255): logo("cadoa_full.png", h, c); mark = lambda h, c=(255, 255, 255): logo("cadoa_mark.png", h, c)
def put(im, l, c): im.paste(l, (int(c[0] - l.width / 2), int(c[1] - l.height / 2)), l)
im = Image.new("RGB", (1600, 560), INK); put(im, full(350), (800, 280)); save(im, "sign")
W, H = 1080, 2340
def base(title=None, dk=False):
    im = Image.new("RGB", (W, H), BK if dk else "white"); d = ImageDraw.Draw(im); c = "white" if dk else INK; d.text((70, 46), "9:30", font=f(44), fill=c); l = full(120, GOLD if dk else INK); im.paste(l, (60, 130), l); d.line([0, 300, W, 300], fill=DL if dk else LINE, width=4)
    if title: d.text((70, 385), title, font=f(78, "Heavy"), fill=c, anchor="lm")
    return im, d
def btn(d, y, t, col=INK, tc="white", h=170): d.rounded_rectangle([70, y, W - 70, y + h], 48, fill=col); d.text((W / 2, y + h / 2), t, font=f(68), fill=tc, anchor="mm")
def tick(d, x, y, r, col=GRN): d.ellipse([x - r, y - r, x + r, y + r], fill=col); d.line([(x - r * .45, y), (x - r * .1, y + r * .38), (x + r * .5, y - r * .36)], fill="white", width=max(4, int(r * .2)), joint="curve")
im = Image.new("RGB", (W, H), INK); put(im, mark(420), (W / 2, H / 2 - 180)); w = full(300); w = w.crop((int(w.width * .335), 0, w.width, w.height)); w = w.crop(w.getbbox()); w = w.resize((760, int(w.height * 760 / w.width)), Image.LANCZOS); put(im, w, (W / 2, H / 2 + 180)); save(im, "splash")
im, d = base(); d.text((70, 420), "Everything you need,", font=f(88, "Heavy"), fill=INK, anchor="lm"); d.text((70, 525), "at your doorstep.", font=f(88, "Heavy"), fill=INK, anchor="lm")
for k, (t, c) in enumerate((("Services", INK), ("Events", (166, 44, 78)), ("Construction", (188, 104, 24)), ("Auto", (20, 116, 108)))): y = 640 + k * 345; d.rounded_rectangle([60, y, W - 60, y + 305], 56, fill=c); d.text((130, y + 152), t, font=f(104, "Heavy"), fill="white", anchor="lm")
btn(d, 2070, "Book a Service"); save(im, "home")
for on in (0, 1):
    im, d = base("All Services")
    for k, t in enumerate(["AC repair", "Electrician", "Plumber", "Pest control", "Beautician", "Cleaning"]):
        y = 480 + k * 245; s = on and k == 0; d.rounded_rectangle([60, y, W - 60, y + 212], 44, fill=INK if s else "white", outline=INK if s else LINE, width=5); d.text((130, y + 106), t, font=f(78), fill="white" if s else INK, anchor="lm")
        if s: tick(d, W - 170, y + 106, 48)
        else: d.ellipse([W - 216, y + 60, W - 124, y + 152], outline=LINE, width=8)
    btn(d, 2060, "Continue", INK if on else (190, 190, 194)); save(im, f"sel{on}")
for s in range(3):
    im, d = base("Book  ·  AC repair")
    for k, (a, b) in enumerate((("We", "30"), ("Th", "31"), ("Fr", "1"), ("Sa", "2"))): x = 60 + k * 244; on = k == 1; d.rounded_rectangle([x, 490, x + 220, 750], 44, fill=INK if on else PALE); c = "white" if on else INK; d.text((x + 110, 565), a, font=f(50), fill=c, anchor="mm"); d.text((x + 110, 665), b, font=f(98, "Heavy"), fill=c, anchor="mm")
    for k, t in enumerate(("10:00", "12:00", "14:00", "16:00", "18:00", "20:00")): x = 60 + k % 2 * 490; y = 830 + k // 2 * 250; on = s and k == 1; d.rounded_rectangle([x, y, x + 465, y + 212], 44, fill=INK if on else "white", outline=INK if on else LINE, width=5); d.text((x + 232, y + 106), t, font=f(86, "Heavy"), fill="white" if on else INK, anchor="mm")
    if s == 2: tick(d, W / 2, 1800, 125)
    btn(d, 2060, "Booking confirmed" if s == 2 else "Book slot", GRN if s == 2 else INK); save(im, f"slot{s}")
def star(d, x, y, r, col): d.polygon([(x + r * (1 if k % 2 == 0 else .45) * math.sin(k * math.pi / 5), y - r * (1 if k % 2 == 0 else .45) * math.cos(k * math.pi / 5)) for k in range(10)], fill=col)
for s in range(6):
    im, d = base(); tick(d, W / 2, 640, 170); d.text((W / 2, 930), "AC repair done", font=f(90, "Heavy"), fill=INK, anchor="mm"); d.text((W / 2, 1050), "How was the work?", font=f(62, "Regular"), fill=GREY, anchor="mm")
    for k in range(5): star(d, 150 + k * 195, 1360, 100, (255, 184, 28) if k < s else (222, 222, 226))
    btn(d, 2060, "Submit rating", INK if s == 5 else (190, 190, 194)); save(im, f"rate{s}")
for s in range(2):
    im, d = base(); d.text((W / 2, 720), "Are you a", font=f(96, "Heavy"), fill=INK, anchor="mm"); d.text((W / 2, 840), "service provider?", font=f(96, "Heavy"), fill=INK, anchor="mm"); d.rounded_rectangle([50, 1120, W - 50, 1400], 80, fill=(90, 90, 90) if s else INK); d.text((W / 2, 1260), "Join as Provider", font=f(108, "Heavy"), fill="white", anchor="mm"); save(im, f"join{s}")
for s in range(6):                               # 0-3 fields filled, 4 = documents in, 5 = submitted
    im, d = base("Join CADOA", True)
    for k, (a, b) in enumerate([("Your details", "Ravi Kumar"), ("Services", "AC repair, Electrician"), ("Area", "Kukatpally")]):
        y = 460 + k * 325; d.text((70, y + 30), a, font=f(58), fill=(176, 172, 162), anchor="lm"); d.rounded_rectangle([60, y + 80, W - 60, y + 262], 30, fill=(14, 14, 14), outline=GOLD if s > k else DL, width=6)
        if s > k: d.text((110, y + 171), b, font=f(68), fill="white", anchor="lm"); tick(d, W - 135, y + 171, 38)
    y = 1450; d.text((70, y + 30), "Documents", font=f(58), fill=(176, 172, 162), anchor="lm"); d.rounded_rectangle([60, y + 80, W - 60, y + 430], 30, fill=(14, 14, 14), outline=GOLD if s > 3 else DL, width=6)
    if s > 3: tick(d, W / 2, y + 255, 95)
    else: d.line([W / 2, y + 185, W / 2, y + 325], fill=GOLD, width=16); d.line([W / 2 - 70, y + 255, W / 2 + 70, y + 255], fill=GOLD, width=16)
    btn(d, 2060, "Submitted" if s == 5 else "Submit", GRN if s == 5 else GOLD if s > 3 else (70, 66, 56), "white" if s == 5 else BK); save(im, f"form{s}")
for k, t in enumerate(("ID PROOF", "CERTIFICATE")):    # plain sample papers, no real format copied
    im = Image.new("RGB", (900, 1240), (250, 249, 244)); d = ImageDraw.Draw(im); d.rectangle([40, 40, 860, 1200], outline=(60, 90, 160) if k else (160, 120, 50), width=8); d.text((450, 170), t, font=f(92, "Heavy"), fill=INK, anchor="mm"); d.text((450, 270), "SAMPLE", font=f(60), fill=(196, 60, 50), anchor="mm")
    if not k: d.rectangle([110, 400, 390, 740], fill=(206, 212, 224)); d.ellipse([195, 450, 305, 570], fill=(150, 158, 176)); d.pieslice([150, 590, 350, 840], 180, 360, fill=(150, 158, 176))
    for r in range(6): d.rectangle([450 if not k and r < 4 else 110, 420 + r * 100, 790 - (r % 3) * 70, 440 + r * 100], fill=(178, 184, 196))
    save(im, f"doc{k}")
P = __import__("bwy_paths").mpfb("clothes/")
g = np.asarray(Image.open(P + "female_elegantsuit01/female_elegantsuit01_diffuse.png").convert("L").filter(ImageFilter.GaussianBlur(9))).astype(np.float32)[..., None] / 255
for n, c in (("bride", (.72, .05, .07)), ("maroon", (.48, .10, .20))): Image.fromarray((np.clip(np.array(c) * (.75 + g * .8), 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/cado_{n}.png")
u = np.asarray(Image.open(P + "female_casualsuit01/female_casualsuit01_diffuse.png").convert("RGB")); top = np.asarray(Image.open(f"{OUT}/r22_fem2.png").convert("RGB").resize((u.shape[1], u.shape[0]))).astype(np.float32) / 255
def tint(src, c): m = (src[..., 1] > src[..., 0] * 1.15) & (src[..., 1] > src[..., 2] * 1.02); l = src.max(axis=2, keepdims=True); return np.where(m[..., None], np.array(c) * l / max(.01, float(np.percentile(l[m], 80))), src)
ft = Image.fromarray((np.clip(tint(top, (.88, .88, .87)), 0, 1) * 255).astype(np.uint8)); w = ft.width; l = full(int(w * .042), INK).rotate(90, expand=True); [ft.paste(l, (int(w * x) - l.width // 2, int(ft.height * .215) - l.height // 2), l) for x in ()]; ft.save(f"{OUT}/cado_ftee01.png")
Image.fromarray((np.clip(tint(top, (.86, .42, .20)), 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/cado_fcoral.png")
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_jerseys.py"); J = {}; exec(open(p).read().split("for t in TEAMS:")[0].replace("__file__", repr(p)), J); J["TEAMS"]["cado"] = ((.88, .88, .87), (.10, .10, .11)); J["LOGOS"] = "/nonexistent"; J["make"]("cado"); jp = os.path.join(J["OUT"], "jersey_cado.png"); im = Image.open(jp).convert("RGB"); w, h = im.size
im.paste(im.getpixel((int(w * .43), int(h * .10))), (int(w * .445), int(h * .1385), int(w * .625), int(h * .20))); im.paste(im.getpixel((int(w * .20), int(h * .10))), (int(w * .235), int(h * .118), int(w * .268), int(h * .146))); put(im, full(int(w * .036), INK), (w * .172, h * .150)); put(im, full(int(w * .052), INK), (w * .535, h * .130)); im.save(jp)
S = Image.new("RGB", (9 * 220, 2 * 480), "grey")
for k, n in enumerate(("splash", "home", "sel1", "slot1", "slot2", "rate5", "join0", "form3", "form5", "doc0", "ftee01", "fcoral", "sign")): S.paste(Image.open(f"{OUT}/cado_{n}.png").convert("RGB").resize((214, 464)), (k % 9 * 220, k // 9 * 480))
S.paste(im.resize((400, 400)), (6 * 220, 520)); S.save(os.path.join(A, "..", "qc", "art_cado.jpg")); print("ok")
