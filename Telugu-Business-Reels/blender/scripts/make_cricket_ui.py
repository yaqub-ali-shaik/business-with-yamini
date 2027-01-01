"""Textures for the cricket kit (run with normal Python). Usage: make_cricket_ui.py <home_team>"""
import os, sys
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
TEAM_COL = {"srh": (0.97, 0.42, 0.06), "kkr": (0.30, 0.13, 0.55), "rcb": (0.80, 0.07, 0.09), "csk": (0.98, 0.80, 0.08), "mi": (0.05, 0.32, 0.70)}

def led_strip(home):
    W, H = 4096, 160
    c = tuple(int(255 * v) for v in TEAM_COL.get(home, (0.1, 0.1, 0.4)))
    im = Image.new("RGB", (W, H), (10, 10, 30)); d = ImageDraw.Draw(im)
    names = ["logo-tata", "logo-ipl", f"logo-{home}", "logo-jiohotstar", "logo-bcci", f"logo-{home}"]
    seg = W // len(names)
    for i, n in enumerate(names):
        bg = c if n.endswith(home) else ((8, 12, 40) if i % 2 else (235, 235, 240))
        d.rectangle([i * seg, 0, (i + 1) * seg - 6, H], fill=bg)
        p = os.path.join(LOGOS, n + ".png")
        if os.path.exists(p):
            lg = Image.open(p).convert("RGBA"); lg.thumbnail((seg - 120, H - 30))
            im.paste(lg, (i * seg + (seg - lg.width) // 2, (H - lg.height) // 2), lg)
    im.save(os.path.join(R, f"led_{home}.png"))

if __name__ == "__main__":
    led_strip(sys.argv[1] if len(sys.argv) > 1 else "srh")
    print("ok")
