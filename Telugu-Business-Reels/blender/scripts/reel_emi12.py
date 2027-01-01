"""Reel 12: No cost EMI. A young man on his sofa at night buys a phone on a shopping app; the screens carry the money story.
Blender -b --python reel_emi12.py -- keys|all|t:1.0,2.0  [samples]
Frames 5.40-8.80 s are the real RBI photo (photo_shots.py r12) and are not rendered here in 'all' mode.
"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home
from people import make_person
from props import img_mat, quad

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
DUR = 43.92
N = int(round(DUR * FPS))
UI = os.path.join(S.ROOT, "assets", "ui")
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("dikhololo_night_2k.hdr", 0.12)

# ---------------- room + man ----------------
HX, HY = 0.0, 0.0
R = home.living_room((HX, HY), tv_images=("tv_off",))
TVL = R["tv_light"]; TVL.data.energy = 4.0; TVL.data.color = (0.6, 0.7, 0.9)
MAN = {"name": "man", "age": 0.36, "weight": 0.48, "muscle": 0.5, "skin": "indian_male_young/indian_male_young.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
       "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"]}
_, RIG = make_person(MAN)
T = home.seat(RIG, R["seats"][1][:2])
ROOT = T["root"]
LAP_R = tuple(T["R"].location)
RAISED = (-0.04, -0.30, 1.00)
EYE = (0, -0.02, 1.22)
SE = 1.25
PH, SCR = home.hold_phone(RIG, T["R"], RAISED, EYE, ROOT, os.path.join(UI, "emi_product_dk.png"), name="phone", emit=SE)

SCREENS = ["emi_product", "emi_options", "emi_options_sel", "emi_plan_interest", "emi_plan_discount", "emi_plan_total",
           "emi_plan_gst", "emi_offers_a", "emi_offers_b", "emi_bill_0", "emi_bill_1", "emi_bill_2", "emi_bill_3"]
def scr_mat(n):
    """a real screen: only light, no diffuse; a faint glossy glass on top"""
    m = bpy.data.materials.new("scr_" + n); m.use_nodes = True
    Nn = m.node_tree.nodes; Ln = m.node_tree.links
    bs = Nn["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0, 0, 0, 1); bs.inputs["Roughness"].default_value = 0.5
    for k in ("Specular IOR Level", "Specular"):
        if k in bs.inputs:
            bs.inputs[k].default_value = 0.0
    t = Nn.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(UI, n + ".png"), check_existing=True); t.extension = "CLIP"
    t.interpolation = "Cubic"
    Ln.new(t.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = SE
    return m


SQ = {"emi_product": SCR}
SCR.data.materials[0] = scr_mat("emi_product")
for n in SCREENS[1:]:
    q = SCR.copy(); q.data = SCR.data.copy(); sc.collection.objects.link(q)
    q.data.materials[0] = scr_mat(n)
    SQ[n] = q

PHL = bpy.data.lights.new("phone_glow", "AREA"); PHL.size = 0.12; PHL.energy = 1.2; PHL.color = (0.75, 0.82, 1.0)
PHLO = bpy.data.objects.new("phone_glow", PHL); sc.collection.objects.link(PHLO); PHLO.parent = PH; PHLO.location = (0, 0, 0.03)

KEY = bpy.data.lights.new("key", "AREA"); KEY.size = 1.2; KEY.energy = 45; KEY.color = (1.0, 0.86, 0.7)
KO = bpy.data.objects.new("key", KEY); sc.collection.objects.link(KO); KO.location = (-1.0, 0.1, 1.9); S.aim(KO, (0, -1.15, 1.15))
RIM = bpy.data.lights.new("rim", "AREA"); RIM.size = 0.8; RIM.energy = 25; RIM.color = (0.7, 0.8, 1.0)
RO = bpy.data.objects.new("rim", RIM); sc.collection.objects.link(RO); RO.location = (1.2, -2.0, 1.8); S.aim(RO, (0, -1.15, 1.2))

# credit card on the coffee table
CARD = quad("card", 0.0856, 0.054, img_mat("cardface", os.path.join(UI, "emi_cardface.png"), rough=0.25), R["root"],
            (-0.18, 0.08, 0.4215), (0, 0, math.radians(18)))

bpy.context.view_layer.update()
SC_C = SCR.matrix_world.translation.copy()
SC_N = (SCR.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
SC_UP = (SCR.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
SC_X = SC_UP.cross(SC_N).normalized()
HEAD = (RIG.matrix_world @ RIG.pose.bones["head"].head).copy() + Vector((0, 0, 0.06))
EYES = HEAD + (ROOT.matrix_world.to_3x3() @ Vector((0, -0.09, 0.05)))


def L(x, y, z):          # seat-root local -> world
    return tuple(ROOT.matrix_world @ Vector((x, y, z)))


def H(x, y, z):          # room local -> world
    return (HX + x, HY + y, z)


def screen_cam(dist, up=0.03, side=0.0, yaw=0.0, pitch=0.0):
    """camera square-on to the phone screen (rolled with the phone), looking at its upper part"""
    tgt = SC_C + SC_UP * up + SC_X * side
    n = (Matrix.Rotation(math.radians(yaw), 3, SC_UP) @ Matrix.Rotation(math.radians(pitch), 3, SC_X)) @ SC_N
    loc = tgt + n * dist
    z = n.normalized(); x = SC_UP.cross(z).normalized(); y = z.cross(x)
    rot = Matrix((x, y, z)).transposed().to_euler()
    return tuple(loc), rot, tuple(tgt)


def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


CUTS = [0, 3.10, 5.40, 8.80, 11.60, 13.70, 16.10, 18.60, 21.0, 22.80, 26.80, 28.50, 31.44, 33.76, 40.0, DUR]
PHOTO = (5.40, 8.80)


def state(t):
    st = {"scr": "emi_product", "hand": RAISED, "fstop": 2.8}
    if t < 3.10:                                       # over the shoulder: product page
        u = t / 3.10
        st["cam"] = (lerp(L(0.24, 0.20, 1.44), L(0.20, 0.14, 1.40), u), tuple(SC_C), 42)
    elif t < 5.40:                                     # his face in the phone light
        u = (t - 3.10) / 2.3
        st["cam"] = (lerp(L(0.34, -0.82, 1.20), L(0.30, -0.74, 1.20), u), tuple(HEAD), 55)
    elif t < 8.80:                                     # RBI photo replaces these frames; keep a quiet room shot
        st["cam"] = (H(0.9, 1.6, 1.5), H(0, -1.1, 0.9), 28)
    elif t < 11.60:                                    # payment options; taps No Cost EMI
        st["scr"] = "emi_options" if t < 10.44 else "emi_options_sel"
        u = (t - 8.80) / 2.8
        st["scam"] = screen_cam(0.19 - 0.02 * u, up=0.035, yaw=-6)
        st["lens"] = 40
    elif t < 13.70:                                    # bank interest appears (higher angle)
        st["scr"] = "emi_plan_interest"
        u = (t - 11.60) / 2.1
        st["scam"] = screen_cam(0.19 - 0.02 * u, up=0.045, pitch=-14, yaw=5)
        st["lens"] = 40
    elif t < 16.10:                                    # side view of the man; screen = discount
        st["scr"] = "emi_plan_discount"
        u = (t - 13.70) / 2.4
        st["cam"] = (lerp(H(-1.15, -0.45, 1.12), H(-1.05, -0.50, 1.12), u), tuple(HEAD - Vector((0, 0, 0.12))), 42)
    elif t < 18.60:                                    # discount line, close
        st["scr"] = "emi_plan_discount"
        u = (t - 16.10) / 2.5
        st["scam"] = screen_cam(0.19 - 0.02 * u, up=0.050, side=0.0, yaw=8)
        st["lens"] = 40
    elif t < 21.0:                                     # total = same price
        st["scr"] = "emi_plan_total"
        u = (t - 18.60) / 2.4
        st["scam"] = screen_cam(0.19 - 0.02 * u, up=0.035, yaw=-4, pitch=4)
        st["lens"] = 40
    elif t < 22.80:                                    # "but one small point": his face, close
        st["scr"] = "emi_plan_total"
        u = (t - 21.0) / 1.8
        st["cam"] = (lerp(L(-0.18, -0.60, 1.21), L(-0.16, -0.56, 1.21), u), tuple(HEAD), 75); st["fstop"] = 4.0; st["focus"] = tuple(EYES)
    elif t < 26.80:                                    # GST on interest
        st["scr"] = "emi_plan_gst"
        u = (t - 22.80) / 4.0
        st["scam"] = screen_cam(0.21 - 0.02 * u, up=0.052, yaw=6, pitch=-4)
        st["lens"] = 40
    elif t < 28.50:                                    # the credit card on the table
        u = (t - 26.80) / 1.7
        st["cam"] = (lerp(H(-0.36, -0.16, 0.56), H(-0.33, -0.12, 0.54), u), H(-0.18, 0.08, 0.425), 50); st["fstop"] = 2.8
    elif t < 31.44:                                    # offers, over the shoulder: full payment gets a discount
        st["scr"] = "emi_offers_a"
        u = (t - 28.50) / 2.94
        st["cam"] = (lerp(L(-0.20, 0.16, 1.46), L(-0.16, 0.10, 1.42), u), tuple(SC_C + SC_UP * 0.02), 48); st["fstop"] = 2.4
    elif t < 33.76:                                    # EMI: offer not applicable (POV)
        st["scr"] = "emi_offers_b"
        u = (t - 31.44) / 2.32
        st["scam"] = screen_cam(0.18 - 0.02 * u, up=0.03, yaw=4, pitch=3)
        st["lens"] = 40
    elif t < 40.0:                                     # the bill, three lines light up
        st["scr"] = "emi_bill_0" if t < 36.38 else ("emi_bill_1" if t < 36.98 else ("emi_bill_2" if t < 37.78 else "emi_bill_3"))
        u = (t - 33.76) / 6.24
        st["scam"] = screen_cam(0.19 - 0.02 * u, up=0.040, yaw=-3)
        st["lens"] = 40
    else:                                              # wide: he lowers the phone and looks up
        st["scr"] = "emi_bill_3"
        st["hand"] = lerp(RAISED, LAP_R, ss(41.0, 42.2, t))
        u = (t - 40.0) / (DUR - 40.0)
        st["cam"] = (lerp(H(0.75, 1.55, 1.45), H(0.85, 1.95, 1.55), u), H(0, -1.1, 0.85), 26); st["fstop"] = 5.6
    return st


cam = S.camera(lens=50); cam.data.dof.use_dof = True; sc.camera = cam
t0 = time.time()
for f in range(1, N + 1):
    t = (f - 1) / FPS
    st = state(t)
    for n, q in SQ.items():
        q.hide_render = (n != st["scr"]); q.keyframe_insert("hide_render", frame=f)
    T["R"].location = st["hand"]; T["R"].keyframe_insert("location", frame=f)
    if "scam" in st:
        loc, rot, tgt = st["scam"]
        cam.location = loc; cam.rotation_euler = rot; cam.data.lens = st["lens"]
        cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = 5.6
    else:
        cl, lk, lens = st["cam"]
        cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
        cam.data.dof.focus_distance = (Vector(st.get("focus", lk)) - Vector(cl)).length; cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)

cut_frames = {int(round(c * FPS)) + 1 for c in CUTS[1:-1]}
for ob in list(bpy.data.objects) + list(bpy.data.cameras):
    ad = getattr(ob, "animation_data", None)
    if not ad or not ad.action:
        continue
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "emi12")
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(S.ROOT, "qc"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_emi12.blend"))
which = args[0] if args else "keys"
skip = set(range(int(round(PHOTO[0] * FPS)) + 1, int(round(PHOTO[1] * FPS)) + 1))
if which == "all":
    frames = [f for f in range(1, N + 1) if f not in skip]
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        if a == PHOTO[0]:
            continue
        frames += [int(a * FPS) + 3, int((a + b) / 2 * FPS) + 1, int(b * FPS) - 1]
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
