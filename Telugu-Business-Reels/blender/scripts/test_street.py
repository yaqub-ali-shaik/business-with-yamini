import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import build_auto
from street import build_street
S.reset()
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
S.sun(elev=48, azim=-25, energy=5.0)
t = time.time(); build_street(-130, 130); print("STREET", round(time.time() - t, 1), len(bpy.data.objects))
a = build_auto("auto"); a.location = (0, -2.0, 0)
S.render_settings(1080, 1920, samples=24)
S.haze()
cam = S.camera(lens=28)
OUT = os.path.join(S.ROOT, "qc")
for k, (loc, look, lens) in {"st_low": ((5.5, -3.6, 0.9), (0, -2, 1.1), 24), "st_high": ((-6, 2, 7), (2, -1, 2.5), 22),
                              "st_street": ((18, -1, 1.7), (-10, 0.5, 3), 26)}.items():
    cam.location = loc; S.aim(cam, look); cam.data.lens = lens
    t = time.time(); S.still(os.path.join(OUT, f"{k}.png")); print("VIEW", k, round(time.time() - t, 1))
