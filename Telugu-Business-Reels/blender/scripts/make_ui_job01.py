"""Careers reel 1 (Amazon SDE): screens, papers, box art. python make_ui_job01.py <job_screenshot.png> <logo.png>
The job page is a real screenshot of amazon.jobs (26 Dec 2026). People and the resume are invented."""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont
UIDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui"); OUT = os.environ.get("UIOUT", UIDIR)
INK = (30, 32, 40); GREY = (120, 122, 130); ORG = (255, 153, 0); BLUE = (0, 110, 230)


def f(s, w="Bold"):
    ft = ImageFont.truetype(__import__("bwy_paths").UI, s); __import__("bwy_paths").vary(ft, w); return ft
def save(im, n): im.save(os.path.join(OUT, "c01_" + n + ".png"))
def micro(d, x0, x1, y, n, step=44, seed=1, col=(186, 188, 196), h=11):
    r = random.Random(seed)
    for i in range(n):
        x = x0; end = x1 if i < n - 1 else x0 + (x1 - x0) * 0.6
        while x < end - 30:
            w = r.randint(30, 120); d.rounded_rectangle([x, y + i * step, min(x + w, end), y + i * step + h], h // 2, fill=col); x += w + 14


# real job page, top part (16:10)
im = Image.open(sys.argv[1]).convert("RGB"); im = im.crop((0, 0, im.width, int(im.width * 0.625))); im = im.resize((2560, 1600), Image.LANCZOS); save(im, "page")
# logo: dark letters, orange smile (the smile and arrow are the lowest part of the mark)
lg = Image.open(sys.argv[2]).convert("RGBA"); print("logo", lg.size, lg.getbbox())
a = lg.getchannel("A")
# cardboard box side with the smile only
sm = a.crop((0, int(lg.height * 0.60), lg.width, lg.height)); bb = sm.getbbox(); print("smile", bb)
for n, k in (("box", 0), ("box2", 1)):
    b = Image.new("RGB", (1200, 700), (176, 128, 80)); d = ImageDraw.Draw(b); r = random.Random(k)
    for y in range(0, 700, 7): d.line([0, y, 1200, y], fill=(172 + r.randint(-3, 3), 124 + r.randint(-3, 3), 77))
    d.rectangle([0, 0, 1200, 74], fill=(30, 74, 104)) if k == 0 else None
    s = a.resize((900, int(900 * a.height / a.width))); ink = Image.new("RGB", s.size, (28, 24, 22)); b.paste(ink, (150, 230), s); save(b, n)
# code editor
W, H = 1600, 1000
im = Image.new("RGB", (W, H), (24, 26, 34)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 56], fill=(38, 41, 52)); d.rectangle([0, 56, 230, H], fill=(31, 33, 43)); r = random.Random(4)
micro(d, 30, 200, 100, 14, 52, 3, (92, 98, 118), 12)
pal = [(120, 180, 255), (240, 170, 90), (140, 210, 140), (205, 208, 220), (200, 140, 230)]; ind = 0
for i in range(21):
    y = 92 + i * 43; d.text((262, y), str(i + 1), font=f(22, "Medium"), fill=(88, 92, 108)); ind = max(0, min(4, ind + r.choice((-1, 0, 0, 1)))); x = 320 + ind * 48
    for _ in range(r.randint(2, 6)):
        w = r.randint(50, 190); d.rounded_rectangle([x, y + 4, x + w, y + 22], 8, fill=r.choice(pal)); x += w + 18
save(im, "code")
# resume
im = Image.new("RGB", (1240, 1754), (250, 250, 248)); d = ImageDraw.Draw(im)
d.text((110, 170), "KAVYA R", font=f(110), fill=INK, anchor="lm"); d.text((112, 265), "Software Engineer", font=f(54, "Medium"), fill=GREY, anchor="lm"); d.rectangle([110, 330, 1130, 335], fill=INK)
d.text((110, 420), "EXPERIENCE", font=f(50), fill=(20, 70, 150), anchor="lm")
d.text((110, 560), "Amazon", font=f(150), fill=INK, anchor="lm"); d.text((112, 680), "Software Engineer", font=f(58, "Medium"), fill=INK, anchor="lm"); micro(d, 112, 1120, 760, 4, 46, 2)
d.text((110, 1040), "EDUCATION", font=f(50), fill=(20, 70, 150), anchor="lm"); d.text((112, 1130), "B.Tech, Computer Science", font=f(54), fill=INK, anchor="lm"); d.text((112, 1200), "2026", font=f(50, "Medium"), fill=GREY, anchor="lm")
d.text((110, 1340), "PROJECTS", font=f(50), fill=(20, 70, 150), anchor="lm"); micro(d, 112, 1120, 1410, 6, 46, 5); save(im, "resume")
# preparation plan (same four steps as the DM; no skill names: page rule 6b)
im = Image.new("RGB", (1240, 1754), (253, 252, 247)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1240, 250], fill=(16, 60, 120)); d.text((620, 128), "PREPARATION PLAN", font=f(100), fill="white", anchor="mm")
for i, (t, s) in enumerate((("One language", "Pick the one you like"), ("2 problems daily", "Start with easy ones"), ("1 project", "Top of your resume"), ("Mock interview", "With a friend"))):
    y = 440 + i * 330; d.rounded_rectangle([90, y - 75, 240, y + 75], 22, outline=(60, 64, 74), width=9); d.text((300, y - 34), t, font=f(92), fill=INK, anchor="lm"); d.text((302, y + 54), s, font=f(52, "Medium"), fill=GREY, anchor="lm")
save(im, "plan")
# badge
im = Image.new("RGB", (640, 960), "white"); d = ImageDraw.Draw(im); s = a.resize((460, int(460 * a.height / a.width))); im.paste(Image.new("RGB", s.size, (20, 20, 24)), (90, 90), s)
d.ellipse([200, 320, 440, 560], fill=(214, 222, 232)); d.ellipse([268, 365, 372, 469], fill=(120, 132, 150)); d.pieslice([225, 465, 415, 655], 180, 360, fill=(120, 132, 150)); d.rectangle([200, 561, 440, 660], fill="white")
d.text((320, 690), "WELCOME", font=f(92), fill=INK, anchor="mm"); d.rectangle([0, 850, 640, 960], fill=ORG); save(im, "badge")
# sign of an invented company
W, H = 920, 2000
def scr(bg=(255, 255, 255)):
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); d.text((90, 60), "9:41", font=f(40), fill=INK if sum(bg) > 380 else "white", anchor="lm"); return im, d
def av(d, x, y, r, c): d.ellipse([x - r, y - r, x + r, y + r], fill=c)
# comment box, J O B typed on a keyboard
for n in range(4):
    im, d = scr(); d.text((W / 2, 170), "Comments", font=f(62), fill=INK, anchor="mm"); d.line([0, 240, W, 240], fill=(225, 226, 230), width=3)
    for k, c in enumerate(((240, 170, 120), (130, 180, 220), (160, 200, 150))):
        av(d, 100, 350 + k * 170, 52, c); micro(d, 190, 620 + 90 * (k % 2), 322 + k * 170, 2, 40, k + 3, (196, 198, 206), 16)
    d.rounded_rectangle([40, 850, W - 40, 1110], 70, outline=(60, 64, 74), width=6); 
    if n: d.text((110, 980), "JOB"[:n], font=f(190), fill=INK, anchor="lm")
    else: d.text((110, 980), "Add a comment", font=f(66, "Medium"), fill=(165, 168, 176), anchor="lm")
    if n == 3: av(d, W - 150, 980, 78, BLUE); d.polygon([(W - 185, 1005), (W - 150, 935), (W - 115, 1005), (W - 150, 988)], fill="white")
    d.rectangle([0, 1180, W, H], fill=(210, 213, 220))
    for r_, row in enumerate(("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")):
        w = 90; x0 = (W - len(row) * w) / 2
        for c_, ch in enumerate(row):
            x = x0 + c_ * w; y = 1230 + r_ * 185; hot = n and ch == "JOB"[n - 1]; d.rounded_rectangle([x + 7, y, x + w - 7, y + 150], 16, fill=(120, 170, 255) if hot else "white"); d.text((x + w / 2, y + 75), ch, font=f(56, "Medium"), fill=INK, anchor="mm")
    d.rounded_rectangle([200, 1790, 720, 1930], 18, fill="white"); save(im, f"cm{n}")
# the DM
for n in range(3):
    im, d = scr(); av(d, 120, 190, 62, (16, 60, 120)); d.text((120, 190), "A", font=f(70), fill="white", anchor="mm"); d.text((215, 190), "Careers with Ali", font=f(66), fill=INK, anchor="lm"); d.line([0, 290, W, 290], fill=(225, 226, 230), width=3)
    d.rounded_rectangle([560, 360, 870, 500], 60, fill=BLUE); d.text((715, 430), "JOB", font=f(80), fill="white", anchor="mm")
    if n > 0:
        d.rounded_rectangle([50, 560, 790, 1000], 56, fill=(238, 239, 243)); d.text((100, 650), "Apply link", font=f(82), fill=INK, anchor="lm"); d.text((100, 765), "amazon.jobs", font=f(74), fill=BLUE, anchor="lm"); d.line([100, 806, 540, 806], fill=BLUE, width=5); d.text((100, 890), "Official website", font=f(52, "Medium"), fill=GREY, anchor="lm")
    if n > 1:
        d.rounded_rectangle([50, 1050, 790, 1690], 56, fill=(238, 239, 243)); d.text((100, 1135), "Preparation plan", font=f(74), fill=INK, anchor="lm")
        for k, t in enumerate(("One language", "2 problems daily", "1 project", "Mock interview")): d.text((100, 1255 + k * 105), f"{k + 1}.  {t}", font=f(60, "Medium"), fill=INK, anchor="lm")
    d.rounded_rectangle([40, 1800, W - 40, 1930], 65, outline=(200, 202, 208), width=5); save(im, f"dm{n}")
# profile, Follow -> Following
for n in range(2):
    im, d = scr(); d.ellipse([310, 190, 610, 490], outline=ORG, width=12); av(d, 460, 340, 130, (16, 60, 120)); d.text((460, 340), "A", font=f(150), fill="white", anchor="mm")
    d.text((W / 2, 590), "Careers with Ali", font=f(92), fill=INK, anchor="mm"); d.text((W / 2, 690), "High paying jobs for freshers", font=f(50, "Medium"), fill=GREY, anchor="mm")
    d.rounded_rectangle([80, 780, W - 80, 960], 44, fill=(228, 230, 236) if n else BLUE); d.text((W / 2, 870), "Following" if n else "Follow", font=f(94), fill=INK if n else "white", anchor="mm")
    P = os.path.join(UIDIR, "..", "photos", "careers")
    for k, p in enumerate(("amazon_gachibowli", "hyd_aerial", "amazon_spheres2", "blr_tower", "chn_central2", "hyd_charminar")):
        t = Image.open(os.path.join(P, p + ".jpg")).convert("RGB"); w, h = 302, 470; s = max(w / t.width, h / t.height); t = t.resize((int(t.width * s) + 1, int(t.height * s) + 1)); x = (t.width - w) // 2; t = t.crop((x, 0, x + w, h)); im.paste(t, ((k % 3) * 309, 1040 + (k // 3) * 478))
    save(im, f"fo{n}")
