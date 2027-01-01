import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import build_auto

S.reset()
S.world("urban_street_03_2k.hdr", 1.0)
S.sun(elev=55, azim=-30, energy=4.5)
S.plane("ground", (30, 30), S.pbr("worn_asphalt", scale=1.2))
a = build_auto("auto")
S.render_settings(1080, 1080, samples=24)
views = {
    "a_front34": ((3.6, -3.0, 1.35), (0.0, 0, 0.8), 40),
    "b_side": ((0.0, -5.2, 1.0), (-0.15, 0, 0.85), 40),
    "c_rear34": ((-3.6, -2.6, 1.6), (-0.4, 0, 0.8), 40),
    "d_front": ((5.0, 0.0, 1.1), (0, 0, 0.85), 40),
}
OUT = os.path.join(S.ROOT, "qc")
cam = S.camera(lens=40)
for k, (loc, look, lens) in views.items():
    cam.location = loc; S.aim(cam, look); cam.data.lens = lens
    t = time.time(); S.still(os.path.join(OUT, f"auto_{k}.png")); print("VIEW", k, round(time.time() - t, 1))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "auto.blend"))
