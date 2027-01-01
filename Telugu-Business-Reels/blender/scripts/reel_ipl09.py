"""Reel 09: Rain = 125 crores loss. RCB vs KKR washout in Bengaluru, the same family at home.
Blender -b --python reel_ipl09.py -- keys|all|t:1.0,2.0  [samples]
"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, cricket, home
from people import make_person
from auto import mat_simple, cylinder, rounded_box

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
t_build = time.time()
FPS = 30
DUR = 48.6
N = int(round(DUR * FPS))
UI = os.path.join(S.ROOT, "assets", "ui")
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N

# ---------------- wet stadium ----------------
P = cricket.stadium("rcb", wet=True)
A, B = cricket.A, cricket.B
COV = cricket.covers()
CROWD = bpy.data.objects["crowd"]
top_s, top_z = P["top"]
BS, BS_SCR = cricket.big_screen(os.path.join(UI, "big_abandoned.png"), (0, -B * 1.19, top_z + 10.0), math.pi)
# rain that follows the camera, plus a small curtain of rain outside the living-room window
RAIN = cricket.rain("rain", (0, 0, 0), size=(30, 30, 18), count=14000, drop=0.6)
# lightning: a huge soft light above the ground, flashed by key
LT = bpy.data.lights.new("lightning", "AREA"); LT.size = 200; LT.energy = 0; LT.color = (0.75, 0.82, 1.0)
LTO = bpy.data.objects.new("lightning", LT); sc.collection.objects.link(LTO); LTO.location = (40, -60, 160); S.aim(LTO, (0, 0, 0))

# broadcast camera under a rain cover, behind the bowler's end
bc = bpy.data.objects.new("bcam", None); sc.collection.objects.link(bc); bc.location = (8.0, 66.0, 3.2); bc.rotation_euler = (0, 0, math.radians(185))
dark = mat_simple("bc_body", (0.05, 0.05, 0.055), rough=0.4, metal=0.4)
grey = mat_simple("bc_grey", (0.35, 0.36, 0.38), rough=0.4, metal=0.6)
rounded_box("bc_box", (0.32, 0.55, 0.34), 0.03, [dark], bc, loc=(0, 0.05, 1.45))
cylinder("bc_lens", 0.11, 0.62, [grey], bc, loc=(0, -0.48, 1.47), rot=(math.pi / 2, 0, 0))
for k in range(3):
    a = k * 2 * math.pi / 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.4, location=(0.32 * math.cos(a), 0.32 * math.sin(a), 0.62))
    leg = bpy.context.object; leg.rotation_euler = (0.22 * math.sin(a), -0.22 * math.cos(a), 0); leg.data.materials.append(grey); leg.parent = bc
cylinder("bc_head", 0.09, 0.14, [grey], bc, loc=(0, 0, 1.25))
wrap = mat_simple("rain_cover", (0.55, 0.6, 0.66), rough=0.08, coat=1.0)
rounded_box("bc_cover", (0.44, 1.28, 0.46), 0.14, [wrap], bc, loc=(0, -0.2, 1.47))
bpy.context.view_layer.update(); BCB = bpy.data.objects["bc_box"].matrix_world.translation.copy()
S.box("bc_platform", (3.0, 3.0, 3.2), S.pbr("dirty_concrete", scale=0.3, tint=(0.3, 0.3, 0.32)), (8.0, 66.0, 1.6))

# fans in the lower stand (RCB kits), one checks the refund on his phone
rowgeo = P["rowgeo"]
FANS = []
for i, (k, ang, skin) in enumerate(((2, -1.95, "indian_male_young/indian_male_young.mhmat"), (2, -1.93, "indian_male_mid/indian_male_mid.mhmat"),
                                     (3, -1.97, "indian_male_young/indian_male_young.mhmat"))):
    s_, z_ = rowgeo(k)
    x, y = A * (s_ + 0.006) * math.cos(ang), B * (s_ + 0.006) * math.sin(ang)
    r, ob, T_ = cricket.player("rcb", f"fan{i}", skin=skin, age=0.4 + 0.1 * i)
    ob.location = (x, y, z_)
    dx, dy = -x / A ** 2, -y / B ** 2
    ob.rotation_euler = (0, 0, math.atan2(dx, -dy))
    FANS.append((r, ob, T_))
bpy.context.view_layer.update()
F0r, F0, F0T = FANS[0]
PHF, PHF_SCR = home.hold_phone(F0r, F0T["R"], (-0.06, -0.30, 1.22), (0, -0.03, 1.62), F0, os.path.join(UI, "phone_refund.png"), name="fanphone")
F0T["L"].location = (0.21, 0.02, 0.80)
bpy.context.view_layer.update()
_m = PHF_SCR.matrix_world
PHC = _m.translation.copy(); PHN = (_m.to_3x3() @ Vector((0, 0, 1))).normalized(); PHU = (_m.to_3x3() @ Vector((0, 1, 0))).normalized()

# scooter outside the stadium under a street light
SCO = cricket.scooter("scooter"); SCO.location = (122.0, -6.0, 0.0); SCO.rotation_euler = (0, 0, math.radians(-60))
pole = mat_simple("pole", (0.2, 0.2, 0.22), rough=0.5, metal=0.6)
cylinder("lamp_post", 0.07, 7.0, [pole], None, loc=(124.2, -4.6, 3.5))
lampm = mat_simple("street_lamp", (1, 0.85, 0.6), emit=(1.0, 0.78, 0.5), emit_strength=8.0)
rounded_box("lamp_head", (0.6, 0.3, 0.14), 0.05, [lampm], None, loc=(123.7, -4.9, 7.0))
SL = bpy.data.lights.new("street_light", "SPOT"); SL.energy = 6000; SL.color = (1.0, 0.75, 0.45); SL.spot_size = math.radians(80); SL.shadow_soft_size = 0.3
SLO = bpy.data.objects.new("street_light", SL); sc.collection.objects.link(SLO); SLO.location = (123.7, -4.9, 6.9); SLO.rotation_euler = (0, 0, 0)
pud = mat_simple("puddle", (0.02, 0.02, 0.025), rough=0.03, coat=1.0)
S.box("street", (30, 30, 0.04), mat_simple("wet_road", (0.04, 0.04, 0.045), rough=0.18, coat=0.5), (122, -4, 0.0))

# rain: no shadows and fast (dithered) see-through, otherwise every drop slows the render a lot
for _r in (RAIN,):
    _r.visible_shadow = False
    for _m in _r.data.materials:
        _m.surface_render_method = "DITHERED"
# ---------------- the family at home ----------------
HX, HY = 2000.0, 0.0
R = home.living_room((HX, HY), tv_images=("tv_rain",))
TVS = R["tv_screens"]; TVL = R["tv_light"]; TVL.data.color = (0.62, 0.72, 0.85); TVL.data.energy = 45
WRAIN = cricket.rain("wrain", (HX + 3.55, HY, 0.0), size=(1.3, 3.6, 3.2), count=2200, drop=0.5, w=0.006, mat="wrain_mat", glow=1.2)
WRAIN.visible_shadow = False
for _m in WRAIN.data.materials:
    _m.surface_render_method = "DITHERED"
DAD = {"name": "dad", "age": 0.72, "weight": 0.62, "muscle": 0.5, "skin": "indian_male_mid/indian_male_mid.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
       "clothes": ["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"]}
SON = {"name": "son", "age": 0.32, "weight": 0.45, "muscle": 0.5, "skin": "indian_male_young/indian_male_young.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
       "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"]}
_, DADR = make_person(DAD); TD = home.seat(DADR, R["seats"][0][:2])
_, SONR = make_person(SON); cricket.apply_kit(SONR, "srh"); TS = home.seat(SONR, R["seats"][2][:2])
# son: elbows on knees, chin in hands (tense, waiting)
TS["L"].location = (0.05, -0.30, 0.98); TS["R"].location = (-0.05, -0.30, 0.98)
for b in ("spine03", "spine02"):
    pb = SONR.pose.bones[b]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(12), 0, 0)


# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def H(x, y, z):
    return (HX + x, HY + y, z)


CUTS = [0, 4.11, 8.27, 12.45, 16.18, 19.37, 23.4, 26.6, 29.75, 32.74, 35.92, 39.86, 44.17, DUR]
ROW_A = -1.95


def stand_pt(k, ang, dz=0.0, out=0.0):
    s_, z_ = rowgeo(k)
    return (A * (s_ + out) * math.cos(ang), B * (s_ + out) * math.sin(ang), z_ + dz)


def state(T):
    st = {"cam": None, "fstop": 8.0, "crowd": True, "flash": 0.0, "rain_on": True}
    if T < 4.11:                                   # S1: covered square in heavy rain, low from the outfield
        u = T / 4.11
        st["cam"] = ((7.5 - 1.0 * u, -24 + 2.5 * u, 3.6), (0, -2, 0.2), 30)
    elif T < 8.27:                                 # S2: the big screen: match abandoned
        u = (T - 4.11) / 4.16
        st["cam"] = ((3, -32 - 3 * u, 6.0), (0, -B * 1.19, top_z + 9.0), 42)
    elif T < 12.45:                                # S3: the broadcast camera wrapped up, no light
        u = (T - 8.27) / 4.18
        st["cam"] = (tuple(BCB + Vector((1.15 + 0.15 * u, 1.55, 0.3))), tuple(BCB + Vector((-0.6, -1.2, -0.25))), 30); st["fstop"] = 2.2
    elif T < 16.18:                                # S4: home: the TV shows only covers, no ads
        u = (T - 12.45) / 3.73
        st["cam"] = (H(0.0, -2.42 + 0.3 * u, 1.48), H(0.0, 2.4, 1.12), 19); st["fstop"] = 4.0; st["rain_on"] = False
    elif T < 19.37:                                # S5: fans in the stand, wet, waiting
        u = (T - 16.18) / 3.19
        c = stand_pt(2, ROW_A + 0.045, 1.5, -0.012); lk = stand_pt(2, -1.94, 1.45)
        st["cam"] = ((c[0], c[1] + 0.2 * u, c[2]), lk, 35); st["fstop"] = 2.8; st["crowd"] = False
    elif T < 23.4:                                 # S6: the wet ground from high in the stand
        u = (T - 19.37) / 4.03
        a = math.radians(-60 - 5 * u)
        st["cam"] = ((A * 1.35 * math.cos(a), B * 1.35 * math.sin(a), 24), (0, 0, 0), 24)
    elif T < 26.6:                                 # S7: the refund on his phone
        u = (T - 23.4) / 3.2
        c = PHC + PHN * (0.2 - 0.03 * u) + PHU * (-0.01)
        st["cam"] = (tuple(c), tuple(PHC), 38); st["fstop"] = 2.8; st["crowd"] = False
    elif T < 29.75:                                # S8: looking up at the roof lights, lightning
        u = (T - 26.6) / 3.15
        c = stand_pt(30, 1.45, 2.0, -0.01)
        st["cam"] = (c, (0, -B * 0.9, top_z * 0.55), 22 + 2 * u)
        st["flash"] = max(0.0, 1 - abs(T - 27.75) / 0.12) + 0.6 * max(0.0, 1 - abs(T - 28.05) / 0.08)
    elif T < 32.74:                                # S9: a scooter parked in the rain
        u = (T - 29.75) / 2.99
        st["cam"] = ((119.8 + 0.3 * u, -8.6, 0.7), (122.0, -6.0, 0.6), 35); st["fstop"] = 2.8
    elif T < 35.92:                                # S10: the whole ground in the rain from above
        a = math.radians(-35 + 8 * (T - 32.74) / 3.18)
        st["cam"] = ((140 * math.cos(a), 140 * math.sin(a), 110), (0, 0, 0), 27)
    elif T < 39.86:                                # S11: the stands are empty now
        st["crowd"] = False
        u = (T - 35.92) / 3.94
        c = stand_pt(8, -2.6 + 0.04 * u, 1.2, 0.0); lk = stand_pt(14, -1.9, 1.0)
        st["cam"] = (c, lk, 24); st["fstop"] = 4.0
    elif T < 44.17:                                # S12: the family, worried, lit by the TV
        u = (T - 39.86) / 4.31
        st["cam"] = (H(0.05, 1.7 - 0.35 * u, 1.12), H(0.0, -1.2, 1.08), 32); st["fstop"] = 2.8; st["rain_on"] = False
    else:                                          # S13: the room, rain at the window
        u = (T - 44.17) / (DUR - 44.17)
        st["cam"] = (H(-2.2, 1.8 - 0.2 * u, 1.55), H(1.2, -0.7, 1.15), 22); st["fstop"] = 5.6; st["rain_on"] = False
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30); cam.data.dof.use_dof = True; sc.camera = cam
WBG = sc.world.node_tree.nodes["Background"]
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    cl, lk, lens = st["cam"]
    cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(lk) - Vector(cl)).length
    cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    # rain follows the camera (centred a little ahead of it)
    fwd = (Vector(lk) - Vector(cl)); fwd.z = 0
    fwd = fwd.normalized() if fwd.length > 1e-3 else Vector((0, 1, 0))
    cc = Vector(cl) + fwd * 10
    RAIN["c"] = (cc.x, cc.y, max(0.0, cl[2] - 9))
    cricket.rain_at(RAIN, T, speed=11.0)
    if not st["rain_on"]:
        RAIN.location.z = -500
    RAIN.keyframe_insert("location", frame=f)
    cricket.rain_at(WRAIN, T, speed=8.0); WRAIN.keyframe_insert("location", frame=f)
    CROWD.hide_render = not st["crowd"]; CROWD.keyframe_insert("hide_render", frame=f)
    LT.energy = 4.0e6 * st["flash"]; LT.keyframe_insert("energy", frame=f)
    WBG.inputs[1].default_value = 1.0 + 6.0 * st["flash"]; WBG.inputs[1].keyframe_insert("default_value", frame=f)


def _top(o):
    while o.parent:
        o = o.parent
    return o


HEAVY = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE":
        subs = [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []
        HEAVY.append((o, _top(o), subs))
for f in range(1, N + 1):
    sc.frame_set(f)
    cpos = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cpos).length
        far = dd > 90
        o.hide_render = far; o.keyframe_insert("hide_render", frame=f)
        for m in subs:
            m.show_render = (dd < 14) and not far
            m.keyframe_insert("show_render", frame=f)

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}
owners = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + [sc.world.node_tree]
for owner in owners:
    ad = getattr(owner, "animation_data", None)
    if not ad or not ad.action:
        continue
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            fr = int(round(kp.co[0]))
            kp.interpolation = "CONSTANT" if fr in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "ipl09")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_ipl09.blend"))
which = args[0] if args else "keys"
if which == "all":
    frames = list(range(1, N + 1))
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        frames += [int(a * FPS) + 2, int((a + b) / 2 * FPS) + 1, int(b * FPS) - 1]
elif which.startswith("t:"):
    frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
else:
    frames = [int(v) for v in which.split(",")]
t0 = time.time()
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not (which == "all" and os.path.exists(sc.render.filepath)):
        bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
