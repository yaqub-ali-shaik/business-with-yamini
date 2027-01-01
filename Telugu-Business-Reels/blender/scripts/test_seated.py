import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import build_auto
from people import make_person, seat_driver

S.reset()
S.world("urban_street_03_2k.hdr", 1.0)
S.sun(elev=55, azim=-30, energy=4.5)
S.plane("ground", (30, 30), S.pbr("worn_asphalt", scale=1.2))
a = build_auto("auto")
DRIVER = {
    "name": "driver", "age": 0.7, "weight": 0.6, "muscle": 0.55,
    "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
    "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short02_black/short02_black.mhclo",
    "eyebrows": "eyebrow009/eyebrow009.mhclo",
    "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
    "face": {"head-square": 0.35, "head-fat-incr": 0.25, "nose-scale-horiz-incr": 0.35, "nose-flaring-incr": 0.35,
             "nose-volume-incr": 0.25, "nose-point-width-incr": 0.3, "chin-width-incr": 0.25, "mouth-scale-horiz-incr": 0.15,
             "eyebrows-trans-down": 0.2, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2},
    "moustache": {"count": 7000},
}
body, rig = make_person(DRIVER)
seat_driver(rig, "auto")
S.render_settings(1080, 1080, samples=24)
cam = S.camera(lens=40)
OUT = os.path.join(S.ROOT, "qc")
for k, (loc, look, lens) in {"s_front34": ((3.0, -2.4, 1.4), (0.5, 0, 1.0), 40), "s_side": ((0.4, -4.2, 1.1), (0.3, 0, 0.95), 45),
                              "s_close": ((1.9, -1.0, 1.45), (0.5, 0, 1.25), 50)}.items():
    cam.location = loc; S.aim(cam, look); cam.data.lens = lens
    S.still(os.path.join(OUT, f"{k}.png"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "seated.blend"))
