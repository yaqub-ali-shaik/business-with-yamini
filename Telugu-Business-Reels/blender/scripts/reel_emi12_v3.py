"""EMI reel v3 (43.92 s, audio/emi/r12.wav): a street mobile shop, a customer, the keeper, the bank across the road.
Real scene every line; the math is laid on top in Remotion (build/src/emi/EmiV3.tsx) only on the math lines.
Usage: blender -b --python reel_emi12_v3.py -- [keys | all | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street
from people import make_person, add_ik, empty, curl_fingers
from props_emi import mobile_shop, counter_props
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
DUR = 43.92
N = int(round(DUR * FPS))

S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=200, energy=5.0)
street.SHOPS[0] = ("SAI MOBILES", (0.80, 0.04, 0.06), (1, 1, 1))
street.COUNTERS = None
street.build_street(-120, 120, seed=11, hero_x=0.0, special={(-1, 1.0): ("APEX  BANK   •   ATM", (0.03, 0.22, 0.55), (1, 1, 1))})
H = street.HERO
P = mobile_shop(H)
PR = counter_props(P)
yf = H["yf"]; FZ = P["FZ"]; TOP = P["counter_top"]; ccx = P["ccx"]; X = H["x"]
in_ = P["in"]
_bk = [o for o in bpy.data.objects if o.type == "FONT" and "BANK" in o.data.body][0]
BANK = (_bk.location.x, _bk.location.y, 3.2)
print("BANK AT", BANK, "SHOP X", H["x"])
from props import img_mat, quad, UI
quad("bankfront", 4.0, 2.9, img_mat("emi3_bank", os.path.join(UI, "emi3_bank.png"), rough=0.08, emit=0.55), None,
     (BANK[0], BANK[1] + 0.03, KERB := 0.16 + 1.45), (math.pi / 2, 0, math.pi))


def rooted(spec, curlR=0.55):
    _, rig = make_person(spec)
    root = bpy.data.objects.new(spec["name"] + ".root", None); sc.collection.objects.link(root)
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    T = {}
    for s, sg in (("L", 1), ("R", -1)):
        T[s] = empty(f"{spec['name']}.handIK.{s}", (sg * 0.21, 0.02, 0.80), parent=root)
        pole = empty(f"{spec['name']}.elb.{s}", (sg * 0.32, 0.4, 0.95), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, pole, math.radians(-90))
        curl_fingers(rig, s, 0.55, 0.4 if s == "L" else 0.05)
    return rig, root, T


CUST = {"name": "cust", "age": 0.5, "height": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
        "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"],
        "moustache": {"count": 3500}}
KEEP = {"name": "keeper", "age": 0.75, "weight": 0.66, "muscle": 0.5, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
        "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short01_black/short01_black.mhclo",
        "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes01/shoes01.mhclo"],
        "face": {"head-fat-incr": 0.3, "nose-volume-incr": 0.25, "chin-width-incr": 0.2}, "moustache": {"count": 7000}}
WOMAN = {"name": "woman", "gender": 0.0, "age": 0.62, "weight": 0.6, "skin": "indian_female_mid/indian_female_mid.mhmat",
         "hair": "long01_black/long01_black.mhclo", "clothes": ["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"]}
PASS = [{"name": "p1", "age": 0.85, "weight": 0.7, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo",
         "clothes": ["male_worksuit01/male_worksuit01.mhclo", "shoes01/shoes01.mhclo"], "subdiv": 0},
        {"name": "p2", "gender": 0.0, "age": 0.45, "skin": "indian_female_young/indian_female_young.mhmat", "hair": "braid01_black/braid01_black.mhclo",
         "clothes": ["female_casualsuit02/female_casualsuit02.mhclo", "shoes02/shoes02.mhclo"], "subdiv": 0}]
CR, CROOT, CT = rooted(CUST)
KR, KROOT, KT = rooted(KEEP)
WR, WROOT, WT = rooted(WOMAN)
PEOPLE = [rooted(s) for s in PASS]

CUST_AT = (ccx - 0.22, yf - 0.14, 0.16)
WOMAN_AT = (ccx + 0.42, yf - 0.14, 0.16)
KEEP_AT = (ccx + 0.05, in_(1.0), FZ)
OFF = (300.0, 40.0, 0.0)
# hands resting on the counter (root-local, person faces local -Y)
C_HANDS = {"L": (0.2, -0.34, TOP - 0.16 + 0.03), "R": (-0.2, -0.34, TOP - 0.16 + 0.03)}
K_HANDS = {"L": (0.24, -0.42, TOP - FZ + 0.03), "R": (-0.24, -0.42, TOP - FZ + 0.03)}
PASS_SPOTS = [((X - 5.5, yf - 1.3, 0.16), math.radians(250)), ((X + 6.0, -yf + 1.2, 0.16), math.radians(-20))]


def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def keys(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            return lerp(v0, v1, ss(t0, t1, t))
    return ks[-1][1]


def rotz(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return Vector((v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]))


CUTS = [0, 3.10, 5.40, 8.80, 11.60, 13.70, 18.60, 21.06, 22.80, 26.84, 28.50, 33.76, 40.0, DUR]
PH_POS = PR["pos"]; PH_POS.rotation_euler = (0, 0, math.radians(15))
POS = Vector(PH_POS.location)
BILL = Vector(PR["bill"].location)
BOX = Vector(PR["box"].location)
POSTER = Vector((X - (H["w"] - 0.7) / 2 + 0.07, in_(1.5), FZ + 1.55))
CUST_HEAD = Vector((CUST_AT[0], CUST_AT[1], 1.70))
KEEP_HEAD = Vector((KEEP_AT[0], KEEP_AT[1], FZ + 1.62))
DAY = (48, 200, 5.0, (1.0, 0.96, 0.9))
CARD_OUT = (0.0, -0.093 - 0.043 - 0.07, 0.03)
CARD_IN = (0.0, -0.093 - 0.043 + 0.035, 0.03)


def state(T):
    st = {"cust": (CUST_AT, math.pi), "woman": (OFF, 0.0), "sun": DAY, "world": 1.0, "cam": None, "fstop": 4.0, "focus": None,
          "cash": False, "card": None, "sign": 1.0}
    if T < 3.10:  # S1 the NO COST EMI poster on the shop pillar, pull back to the shop and the customer
        t = T
        st["cam"] = keys(t, [(0.0, (tuple(POSTER + Vector((0.75, -0.25, 0.0))), tuple(POSTER), 40)),
                             (0.6, (tuple(POSTER + Vector((0.85, -0.35, 0.0))), tuple(POSTER), 40)),
                             (3.1, ((X + 1.9, yf - 3.7, 1.62), (X - 0.2, yf + 0.7, 1.3), 26))])
        st["fstop"] = keys(t, [(0.0, 2.0), (3.1, 5.6)])
    elif T < 5.40:  # S2 who pays? behind the keeper: customer in front, the bank across the road behind (rack focus)
        t = T - 3.10
        # mid-road: the customer and the seller, then a whip pan to the bank across the road
        cam0 = (CUST_AT[0] + 0.4, 0.3, 1.6)
        shop = (CUST_AT[0], yf + 0.6, 1.4)
        st["cam"] = keys(t, [(0.0, (cam0, shop, 30)), (1.15, ((cam0[0] + 0.1, cam0[1] - 0.2, 1.6), shop, 30)),
                             (1.6, ((cam0[0] + 0.12, cam0[1] - 0.25, 1.6), BANK, 30)), (2.3, ((cam0[0] + 0.15, cam0[1] - 0.45, 1.6), BANK, 30))])
        st["fstop"] = 5.6
    elif T < 8.80:  # S3 (RBI photo is laid over this in Remotion) - hold the street
        t = T - 5.40
        st["cam"] = ((X + 3.0, 0.5, 1.7), (BANK[0], BANK[1], 3.0), 30)
    elif T < 11.60:  # S4 over the customer's shoulder: the box, the keeper, the card machine
        t = T - 8.80
        c0 = Vector(CUST_AT) + Vector((0.55, -0.45, 1.95 - 0.16))
        st["cam"] = keys(t, [(0.0, (tuple(c0), (BOX.x - 0.05, BOX.y + 0.25, TOP + 0.35), 32)),
                             (2.8, (tuple(c0 + Vector((-0.08, 0.16, -0.04))), (BOX.x - 0.05, BOX.y + 0.25, TOP + 0.35), 32))])
        st["fstop"] = 2.8
    elif T < 13.70:  # S5 the bank across the road (bank adds interest)
        t = T - 11.60
        st["cam"] = keys(t, [(0.0, ((X + 0.6, yf - 0.9, 1.45), BANK, 34)), (2.1, ((X + 0.6, yf - 1.6, 1.5), BANK, 42))])
        st["fstop"] = 5.6
    elif T < 18.60:  # S6 the keeper: the seller gives the same amount back as discount (slow arc)
        t = T - 13.70
        st["cam"] = keys(t, [(0.0, ((KEEP_AT[0] + 0.7, yf - 0.6, 1.6), (KEEP_AT[0], KEEP_AT[1], FZ + 1.55), 36)),
                             (4.9, ((KEEP_AT[0] + 0.25, yf - 0.55, 1.58), (KEEP_AT[0], KEEP_AT[1], FZ + 1.55), 36))])
        st["focus"] = (KEEP_HEAD - Vector((KEEP_AT[0], yf - 0.5, 1.52))).length
        st["fstop"] = 2.2
    elif T < 21.06:  # S7 same price - high wide over the street
        t = T - 18.60
        st["cam"] = keys(t, [(0.0, ((X - 4.0, -3.5, 5.2), (X, yf + 0.6, 1.4), 24)), (2.46, ((X - 2.8, -3.8, 4.6), (X, yf + 0.6, 1.4), 24))])
        st["fstop"] = 8
    elif T < 22.80:  # S8 "but..." - close on the customer's face, from inside the shop
        t = T - 21.06
        c0 = CUST_HEAD + Vector((0.35, 1.05, -0.05))
        st["cam"] = keys(t, [(0.0, (tuple(c0), tuple(CUST_HEAD), 58)), (1.74, (tuple(c0 + Vector((-0.05, -0.12, 0))), tuple(CUST_HEAD), 58))])
        st["fstop"] = 1.8
    elif T < 26.84:  # S9 the printed bill - glide down to the lines
        t = T - 22.80
        st["cam"] = keys(t, [(0.0, (tuple(BILL + Vector((0.10, -0.16, 0.30))), tuple(BILL + Vector((0.0, 0.04, 0))), 50)),
                             (4.04, (tuple(BILL + Vector((0.07, -0.12, 0.26))), tuple(BILL + Vector((0.0, -0.02, 0))), 50))])
        st["fstop"] = 5.0
    elif T < 28.50:  # S10 card goes into the machine (macro)
        t = T - 26.84
        st["card"] = keys(t, [(0.0, CARD_OUT), (0.35, CARD_OUT), (0.85, CARD_IN)])
        p = POS + rotz((0.09, -0.27, 0.08), PH_POS.rotation_euler.z)
        st["cam"] = keys(t, [(0.0, (tuple(p), tuple(POS + Vector((0, -0.05, 0.02))), 45)),
                             (1.66, (tuple(p + Vector((-0.03, 0.04, -0.01))), tuple(POS + Vector((0, -0.05, 0.02))), 45))])
        st["fstop"] = 2.4
    elif T < 33.76:  # S11 the woman pays in full in cash; truck over to our customer on EMI
        t = T - 28.50
        st["woman"] = (WOMAN_AT, math.pi); st["cash"] = True; st["card"] = CARD_IN
        a = ((WOMAN_AT[0] + 0.3, in_(1.75), 1.9), (WOMAN_AT[0], yf - 0.3, 1.35), 32)
        b = ((CUST_AT[0] - 0.35, in_(1.75), 1.9), (CUST_AT[0], yf - 0.3, 1.35), 32)
        st["cam"] = keys(t, [(0.0, a), (2.7, a), (3.4, b), (5.26, ((b[0][0] - 0.05, b[0][1] - 0.1, b[0][2]), b[1], 32))])
        st["fstop"] = 3.2
    elif T < 40.0:  # S12 top-down on the counter: bill, card machine, box
        t = T - 33.76
        mid = Vector(((BILL.x + POS.x + BOX.x) / 3, (BILL.y + POS.y + BOX.y) / 3, TOP))
        st["card"] = CARD_IN
        st["cam"] = keys(t, [(0.0, (tuple(mid + Vector((0.0, -0.02, 0.95))), tuple(mid), 30)),
                             (6.24, (tuple(mid + Vector((0.02, -0.03, 0.78))), tuple(mid), 30))])
        st["fstop"] = 5.6
    else:  # S13 dusk, the shop glows - calm pull back across the road
        t = T - 40.0
        st["sun"] = (4, 250, 1.6, (1.0, 0.55, 0.3)); st["world"] = 0.28; st["sign"] = 3.0
        st["cust"] = (OFF, 0.0)
        st["cam"] = keys(t, [(0.0, ((X + 1.6, yf - 3.4, 1.55), (X - 0.2, yf + 0.8, 1.35), 26)), (3.92, ((X + 3.6, -3.2, 2.4), (X - 0.3, yf + 0.8, 1.5), 26))])
        st["fstop"] = 5.6
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8)
world_bg = sc.world.node_tree.nodes["Background"]
CARD = PR["card"]; CASH = PR["cash"]
CASH_KIDS = list(CASH.children)
lam = [bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for n in ("mtube",)]
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    for root, (loc, rz) in ((CROOT, st["cust"]), (WROOT, st["woman"]), (KROOT, (KEEP_AT, 0.0))):
        root.location = loc; root.rotation_euler = (0, 0, rz)
        root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
    for s in ("L", "R"):
        CT[s].location = C_HANDS[s]; WT[s].location = C_HANDS[s]; KT[s].location = K_HANDS[s]
        for tt in (CT[s], WT[s], KT[s]):
            tt.keyframe_insert("location", frame=f)
    for (rig, root, T_), (loc, rz) in zip(PEOPLE, PASS_SPOTS):
        root.location = loc; root.rotation_euler = (0, 0, rz); root.keyframe_insert("location", frame=f)
    if st["card"] is None:
        CARD.location = (0, -2.0, -5.0)
    else:
        CARD.location = st["card"]
    if T < 3.10 and False:
        pass
    CARD.keyframe_insert("location", frame=f)
    for k in CASH_KIDS:
        k.hide_render = not st["cash"]; k.keyframe_insert("hide_render", frame=f)
    elev, azim, en, colr = st["sun"]
    SUN.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); SUN.data.energy = en; SUN.data.color = colr
    SUN.keyframe_insert("rotation_euler", frame=f); SUN.data.keyframe_insert("energy", frame=f); SUN.data.keyframe_insert("color", frame=f)
    world_bg.inputs[1].default_value = st["world"]; world_bg.inputs[1].keyframe_insert("default_value", frame=f)
    (cpos, lk, lens) = st["cam"]
    cam.location = Vector(cpos)
    S.aim(cam, lk)
    cam.data.lens = lens
    cam.data.dof.focus_distance = st["focus"] or (Vector(lk) - cam.location).length
    cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def all_fcurves():
    owners = list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None] + list(bpy.data.materials) + [sc.world]
    for owner in owners:
        nt = getattr(owner, "node_tree", None)
        for ad in (getattr(owner, "animation_data", None), getattr(nt, "animation_data", None) if nt else None):
            if not ad or not ad.action:
                continue
            try:
                yield from ad.action.fcurves
            except AttributeError:
                for layer in ad.action.layers:
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            yield from cb.fcurves


cut_frames = {int(round(c * FPS)) + 1 for c in CUTS[1:-1]}
for fc in all_fcurves():
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(round(kp.co[0])) + 1 in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s")

samples = int(args[1]) if len(args) > 1 else 16
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
S.haze(color=(0.80, 0.81, 0.80), amount=0.30)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "emi3")
os.makedirs(OUT, exist_ok=True)
which = args[0] if args else "keys"
SKIP = (int(5.40 * FPS) + 3, int(8.80 * FPS) - 2)   # RBI photo covers these frames
if which == "all":
    frames = [f for f in range(1, N + 1) if not (SKIP[0] <= f <= SKIP[1])]
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        frames += [int(a * FPS) + 2, int((a + b) / 2 * FPS) + 1, int(b * FPS) - 1]
elif which == "cover":   # cover stills: fixed hero cameras, no animation
    COVER = {
        "bill": (35.0, BILL + Vector((0.16, -0.26, 0.13)), BILL + Vector((0.0, 0.02, 0.0)), 55, 2.0),
        "pos": (28.3, POS + rotz((0.13, -0.30, 0.17), PH_POS.rotation_euler.z), POS + Vector((0, -0.05, 0.02)), 42, 2.0),
        "face": (21.5, CUST_HEAD + Vector((0.45, 1.35, -0.25)), CUST_HEAD + Vector((0.0, 0.0, -0.18)), 45, 2.2),
        "poster": (0.3, POSTER + Vector((0.95, -0.55, -0.15)), POSTER + Vector((0.0, 0.0, -0.1)), 35, 2.8),
    }
    sc.render.resolution_percentage = 100
    for name, (tt, cpos, lk, lens, fs) in COVER.items():
        sc.frame_set(int(tt * FPS) + 1)
        cam.animation_data_clear(); cam.data.animation_data_clear(); cam.data.dof.animation_data_clear() if hasattr(cam.data.dof, "animation_data_clear") else None
        cam.location = Vector(cpos); S.aim(cam, tuple(lk)); cam.data.lens = lens
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(lk) - cam.location).length; cam.data.dof.aperture_fstop = fs
        sc.render.filepath = os.path.join(OUT, f"cover_{name}.png")
        bpy.ops.render.render(write_still=True)
    frames = []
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
