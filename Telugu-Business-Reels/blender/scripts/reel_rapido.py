"""Rapido reel v3 (new Yamini voice, 42.24 s, audio/v3/rapido.wav). One Blender scene, 12 shots cut on her words.
Usage: blender -b --python reel_rapido.py -- [keys | all | t:1.0,3.5 | f:1,30] [samples]
Frames go to out/rapido/fNNNN.png. Times below are seconds in rapido.wav (see audio/rapido_words.json)."""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import build_auto, mat_simple
from street import build_street
from people import make_person, seat_driver, stand, add_ik, empty, curl_fingers
from props import stickers, phone, notes, signal_pole, quad, img_mat, UI
from mathutils import Vector, Matrix, Euler

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
DUR = 42.24
N = int(round(DUR * FPS))
t_build = time.time()

S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=52, azim=60, energy=5.0)
build_street(-130, 130, seed=4)

# ---------------- zebra crossing + signal (shot 11/12) ----------------
paint = mat_simple("zebra_paint", (0.8, 0.8, 0.76), rough=0.6, bump=0.2)
BT = S.Batch("zebra")
for k in range(9):
    BT.add((2.6, 0.5, 0.005), paint, (46.6, -4.0 + k * 1.0, 0.003))
BT.add((0.3, 4.4, 0.005), paint, (44.7, 2.3, 0.003))
BT.build()
SIG, SIG_L = signal_pole("signal", (44.9, 5.0, 0.16), facing=0.0)
for m in (SIG_L[0], SIG_L[2]):
    pass

# ---------------- autos + drivers ----------------
AUTOS = ["rA", "uA", "oA", "xA", "xB"]
for a in AUTOS:
    build_auto(a, plate={"rA": "TS 09 UB 4127", "uA": "TS 10 EA 2291", "oA": "TS 08 UC 7735",
                         "xA": "TS 11 UA 5508", "xB": "TS 07 UD 1846"}[a])
    stickers(a, "rapido")
stickers("uA", "uber"); stickers("oA", "ola")
STK = {a: {k: [o for o in bpy.data.objects if o.name.startswith(f"{a}.stk_") and o.data.materials[0].name == f"sticker_{k}"]
           for k in ("rapido", "uber", "ola")} for a in AUTOS}
# roof stickers (read from above)
for a in AUTOS:
    for k in ("rapido", "uber", "ola"):
        if STK[a][k]:
            q = quad(f"{a}.stk_roof_{k}", 0.62, 0.27, img_mat(f"sticker_{k}", os.path.join(UI, f"sticker_{k}.png"), rough=0.35),
                     bpy.data.objects[a], (-0.25, 0, 1.765), (0, 0, -math.pi / 2))
            STK[a][k].append(q)
# the two rapido sticker sets on uA/oA got the same material name test; keep only real rapido ones in 'rapido'

D_FACE = {"head-square": 0.35, "head-fat-incr": 0.25, "nose-scale-horiz-incr": 0.35, "nose-flaring-incr": 0.35,
          "nose-volume-incr": 0.25, "nose-point-width-incr": 0.3, "chin-width-incr": 0.25, "mouth-scale-horiz-incr": 0.15,
          "eyebrows-trans-down": 0.2, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2}
DRIVERS = {
    "rA": {"name": "d1", "age": 0.7, "weight": 0.6, "muscle": 0.55, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
           "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short02_black/short02_black.mhclo",
           "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
           "face": D_FACE, "moustache": {"count": 7000}},
    "uA": {"name": "d2", "age": 0.55, "weight": 0.5, "race": {"asian": 0.4, "caucasian": 0.4, "african": 0.2},
           "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
           "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
           "moustache": {"count": 4500}},
    "oA": {"name": "d3", "age": 0.8, "weight": 0.68, "skin": "indian_male_mid/indian_male_mid.mhmat",
           "hair": "short01_black/short01_black.mhclo", "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes01/shoes01.mhclo"],
           "moustache": {"count": 6000}},
    "xA": {"name": "d4", "age": 0.6, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short02_black/short02_black.mhclo",
           "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"], "subdiv": 0},
    "xB": {"name": "d5", "age": 0.65, "weight": 0.62, "skin": "indian_male_young/indian_male_young.mhmat",
           "hair": "short04_black/short04_black.mhclo", "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
           "subdiv": 0},
}
HANDS = {}
RIGS = {}
for a, spec in DRIVERS.items():
    b, r = make_person(spec)
    HANDS[a] = seat_driver(r, a)
    RIGS[a] = r
GRIP = {s: tuple(bpy.data.objects[f"rA.grip.{s}"].location) for s in ("L", "R")}

# ---------------- rider (young woman) with a phone ----------------
rider_spec = {"name": "rider", "gender": 0.0, "age": 0.45, "skin": "indian_female_young/indian_female_young.mhmat",
              "hair": "braid01_black/braid01_black.mhclo", "eyebrows": "eyebrow011/eyebrow011.mhclo",
              "clothes": ["female_casualsuit02/female_casualsuit02.mhclo", "shoes02/shoes02.mhclo"]}
_, RIDER = make_person(rider_spec)
WROOT = bpy.data.objects.new("rider.root", None); sc.collection.objects.link(WROOT)
RIDER.parent = WROOT; RIDER.location = (0, 0, 0); RIDER.rotation_euler = (0, 0, 0)
W_REST = {"L": (0.21, 0.02, 0.80), "R": (-0.21, 0.02, 0.80)}
W_PHONE = (-0.07, -0.27, 1.07)
WT = {}
for s, sg in (("L", 1), ("R", -1)):
    WT[s] = empty(f"rider.handIK.{s}", W_REST[s], parent=WROOT)
    pole = empty(f"rider.elb.{s}", (sg * 0.32, 0.4, 0.95), parent=WROOT)
    add_ik(RIDER, f"lowerarm02.{s}", WT[s], 4, pole, math.radians(-90))
    curl_fingers(RIDER, s, 0.55 if s == "L" else 0.12, 0.4 if s == "L" else 0.05)
WT["R"].location = W_PHONE
bpy.context.view_layer.update()

# crowd on the footpath near the pick-up spot
CROWD = [
    ({"name": "p2", "age": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
      "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 4000}, "subdiv": 0},
     (30.4, 5.5), math.radians(-12)),
    ({"name": "p3", "age": 0.8, "weight": 0.7, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo",
      "clothes": ["male_worksuit01/male_worksuit01.mhclo", "shoes01/shoes01.mhclo"], "subdiv": 0}, (34.6, 5.35), math.radians(15)),
    ({"name": "p4", "gender": 0.0, "age": 0.6, "weight": 0.62, "skin": "indian_female_mid/indian_female_mid.mhmat",
      "hair": "long01_black/long01_black.mhclo", "clothes": ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"],
      "subdiv": 0}, (38.8, 5.45), math.radians(-5)),
    ({"name": "p5", "age": 0.5, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short02_black/short02_black.mhclo",
      "clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], "subdiv": 0}, (-36.5, 5.6), math.radians(160)),
]
for spec, at, face in CROWD:
    try:
        b, r = make_person(spec)
        stand(r, at, face)
    except Exception as e:
        print("crowd skip", spec["name"], e)


# ---------------- phones, cash ----------------
def basis(normal, up):
    z = Vector(normal).normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()


def bone_attach(obj, rig, bone, world_matrix):
    obj.parent = rig; obj.parent_type = "BONE"; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = world_matrix


def wrist(rig, s):
    pb = rig.pose.bones[f"wrist.{s}"]
    m = rig.matrix_world @ pb.matrix
    return m.translation.copy(), (m.to_3x3() @ Vector((0, 1, 0))).normalized()


# rider's phone in her right hand, screen facing her eyes
PH_W, PH_W_SCR = phone("phoneW", os.path.join(UI, "phone_booking.png"))
WROOT.location = (0, 0, 0); bpy.context.view_layer.update()
p, d = wrist(RIDER, "R")
eye = RIDER.matrix_world @ Vector((0, 0.05, 1.52))
c = p + d * 0.075 + Vector((0, 0, 0.015))
c = c + (eye - c).normalized() * 0.055
bone_attach(PH_W, RIDER, "wrist.R", Matrix.Translation(c) @ basis(eye - c, Vector((0, -1, 0.6))))
bpy.context.view_layer.update()
_scr = PH_W_SCR.matrix_world
PHC = _scr.translation.copy() - WROOT.matrix_world.translation   # phone centre, relative to her feet root at (0,0,0.16)
PHN = (_scr.to_3x3() @ Vector((0, 0, 1))).normalized()
PHU = (_scr.to_3x3() @ Vector((0, 1, 0))).normalized()
print("PHONE", PHC, PHN)


def phone_cam(root_xy, dist, lens, side=0.0):
    base = Vector((root_xy[0], root_xy[1], 0.16)) + PHC
    c = base + PHN * dist + PHU * (-0.02) + Vector((side, 0, 0))
    return (tuple(c), tuple(base), lens)

# driver's phone on a handlebar mount (screens: off / on)
PH_D, PH_D_OFF = phone("phoneD", os.path.join(UI, "captain_off.png"), parent=bpy.data.objects["rA"])
PH_D.matrix_basis = Matrix.Translation((0.885, -0.11, 1.20)) @ basis((-0.94, 0, 0.34), (0.34, 0, 0.94))
PH_D_ON = quad("phoneD.screen_on", 0.069, 0.15, img_mat("screen_on", os.path.join(UI, "captain_on.png"), rough=0.08, emit=1.2),
               PH_D, (0, 0, 0.0048), (0, 0, 0))
PH_D_EARN = quad("phoneD.screen_earn", 0.069, 0.15, img_mat("screen_earn_r", os.path.join(UI, "earn_rapido_0.png"), rough=0.08, emit=1.2),
                 PH_D, (0, 0, 0.0052), (0, 0, 0))
# Uber driver's handlebar phone: trip fare, then the commission line
PH_U, _ = phone("phoneU", os.path.join(UI, "earn_uber_x.png"), parent=bpy.data.objects["uA"])
PH_U.matrix_basis = Matrix.Translation((0.885, -0.11, 1.20)) @ basis((-0.94, 0, 0.34), (0.34, 0, 0.94))
PH_U_CUT = quad("phoneU.screen_cut", 0.069, 0.15, img_mat("screen_cut_u", os.path.join(UI, "earn_uber_30.png"), rough=0.08, emit=1.2),
                PH_U, (0, 0, 0.0048), (0, 0, 0))
mount = mat_simple("mount", (0.02, 0.02, 0.02), rough=0.5)
from auto import cylinder
cylinder("phoneD.stem", 0.008, 0.09, [mount], bpy.data.objects["rA"], loc=(0.875, -0.11, 1.10), segs=10)
cylinder("phoneU.stem", 0.008, 0.09, [mount], bpy.data.objects["uA"], loc=(0.875, -0.11, 1.10), segs=10)


def cash_in_hand(name, rig, s, count):
    root, kids = notes(name, count)
    return root, kids


CASH_W = cash_in_hand("cashW", RIDER, "L", 6)
CASH_1 = cash_in_hand("cash1", RIGS["rA"], "L", 6)
CASH_2 = cash_in_hand("cash2", RIGS["uA"], "L", 6)
FLY = [notes(f"fly{i}", 1)[0] for i in range(2)]
FLY_N = [f.children[0] for f in FLY]

# ---------------- timeline helpers ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def keys(t, ks):
    """ks: [(time, value_tuple)], smoothstep between keys."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            return lerp(v0, v1, ss(t0, t1, t))
    return ks[-1][1]


def a2w(auto_xyh, local):
    x, y, h = auto_xyh
    c, s_ = math.cos(h), math.sin(h)
    return (x + local[0] * c - local[1] * s_, y + local[0] * s_ + local[1] * c, local[2])


PARK = {a: (300 + i * 6, 0, 0) for i, a in enumerate(AUTOS)}
CUTS = [0, 1.42, 2.44, 5.1, 7.2, 7.96, 8.96, 11.86, 13.96, 18.2, 20.82, 23.82, 27.12, 28.14, 29.54, 30.62, 33.32, 34.48, 35.92, DUR]


def state(T):
    st = {"autos": dict(PARK), "rider": (300, 30, 0), "ik": {}, "show": {}, "sun": (52, 60, 5.0, (1.0, 0.96, 0.9)),
          "world": 1.0, "fly": None, "signal": "red", "cam": None, "fstop": 2.8, "phoneD_on": False, "phoneD_earn": False, "phoneU_cut": False, "cash_at": None, "stk": {}}
    # defaults: hands on grips, rider hands rest + phone up, cash hidden
    for a in AUTOS:
        for s in ("L", "R"):
            st["ik"][f"{RIGS[a].name}.handIK.{s}"] = GRIP[s]
    st["ik"]["rider.handIK.L"] = W_REST["L"]; st["ik"]["rider.handIK.R"] = W_PHONE
    st["show"] = {"cashW": False, "cash1": False, "cash2": False, "fly": False}
    st["stk"] = {"uA": "uber", "oA": "ola"}

    if T < 1.42:  # S1a: she books on her phone (fixed lens, slow push)
        t = T
        st["rider"] = (20.55, 5.25, 0.0)
        st["cam"] = keys(t, [(0.0, phone_cam((20.55, 5.25), 0.26, 36)), (1.42, phone_cam((20.55, 5.25), 0.24, 36))])
        st["fstop"] = 2.0
    elif T < 2.44:  # S1b: cut wide - the auto pulls up next to her (locked camera)
        t = T - 1.42
        u = min(1.0, (t + 0.12) / 1.0)
        st["autos"]["rA"] = (21.2 - 9.0 * (1 - u) ** 2, 2.2 + 1.55 * ss(0.15, 0.95, t), 0.0)
        st["rider"] = (20.55, 5.25, 0.0)
        st["cam"] = ((25.4, 6.5, 1.5), (20.4, 4.0, 0.95), 24)
        st["fstop"] = 4.0
    elif T < 5.1:  # S2: she pays the driver - hands really meet, the whole amount goes to him
        t = T - 2.44
        A = (-40.0, 3.75, 0.0)
        st["autos"]["rA"] = A
        st["rider"] = (-39.75, 4.80, math.radians(8))
        st["ik"]["rider.handIK.R"] = W_REST["R"]
        MEET_R = (0.220, -0.374, 0.87)   # rider-local
        MEET_D = (0.52, 0.71, 1.03)      # auto-local, same world point
        st["ik"]["rider.handIK.L"] = keys(t, [(0.15, W_REST["L"]), (0.85, MEET_R), (1.45, MEET_R), (2.05, W_REST["L"])])
        st["ik"]["d1.handIK.L"] = keys(t, [(0.45, GRIP["L"]), (1.0, MEET_D), (1.45, MEET_D), (2.1, (0.60, 0.42, 1.06))])
        st["show"]["cashW"] = t < 1.2
        st["show"]["cash1"] = t >= 1.2
        if 0.85 <= t < 1.45:  # both hands on the notes: pin the cash at the meeting point
            m = a2w(A, (MEET_D[0], MEET_D[1] - 0.02, MEET_D[2] - 0.02))
            st["cash_at"] = (m, (math.radians(-40), 0, math.radians(95)))
        mid = a2w(A, (0.52, 0.65, 1.05))
        st["cam"] = keys(t, [(0.0, (a2w(A, (2.05, 2.05, 1.42)), mid, 40)), (2.66, (a2w(A, (1.75, 1.75, 1.36)), mid, 40))])
        st["fstop"] = 3.2
    elif T < 7.2:  # S3: "mari adi ela sampaadistundi?" crane up and away
        t = T - 5.1
        A = (-60 + 6.0 * t, 2.2, 0.0)
        st["autos"]["rA"] = A
        c = keys(t, [(0.0, ((-3.6, -1.4, 1.5), (0.6, 0, 1.0), 24)), (2.1, ((-8.0, -6.0, 24.0), (3.0, 0, 0.0), 24))])
        st["cam"] = (a2w(A, c[0]), a2w(A, c[1]), c[2])
        st["fstop"] = 5.6
    elif T < 7.96:  # S4a: "Ola" - an Ola auto drives away from us
        t = T - 7.2
        A = (86 + 6.5 * t, 2.2, 0.0)
        st["autos"]["oA"] = A
        st["cam"] = ((83.2 + 4.2 * t, 1.6, 0.9), (A[0] - 1.4, 2.2, 1.0), 30)
    elif T < 8.96:  # S4b: "Uber" - an Uber auto drives away from us
        t = T - 7.96
        A = (56 + 6.5 * t, 2.2, 0.0)
        st["autos"]["uA"] = A
        st["cam"] = ((53.2 + 4.2 * t, 1.6, 0.9), (A[0] - 1.4, 2.2, 1.0), 30)
    elif T < 11.86:  # S4c: trip over - the Uber app shows the fare, then the commission cut appears
        t = T - 8.96
        A = (70.0, 3.75, 0.0)
        st["autos"]["uA"] = A
        st["phoneU_cut"] = t >= 1.8
        ph = a2w(A, (0.885, -0.11, 1.20))
        st["cam"] = keys(t, [(0.0, (a2w(A, (0.22, -0.46, 1.56)), ph, 85)), (2.9, (a2w(A, (0.30, -0.41, 1.53)), ph, 85))])
        st["fstop"] = 2.2
    elif T < 13.96:  # S5: Rapido removed that cut - Rapido app, commission 0, driver keeps it all
        t = T - 11.86
        A = (-40.0, 3.75, 0.0)
        st["autos"]["rA"] = A
        st["phoneD_earn"] = True
        ph = a2w(A, (0.885, -0.11, 1.20))
        st["cam"] = keys(t, [(0.0, (a2w(A, (0.30, 0.30, 1.52)), ph, 80)), (2.1, (a2w(A, (0.38, 0.24, 1.49)), ph, 80))])
        st["fstop"] = 2.2
    elif T < 18.2:  # S6: early morning, he pays a small daily fee on the app
        t = T - 13.96
        A = (-80.0, 3.75, 0.0)
        st["autos"]["rA"] = A
        st["sun"] = (13, 105, 4.2, (1.0, 0.72, 0.46)); st["world"] = 0.55
        st["ik"]["d1.handIK.R"] = keys(t, [(2.64, GRIP["R"]), (3.29, (0.70, -0.20, 1.20)), (3.49, (0.72, -0.19, 1.19)),
                                           (4.14, GRIP["R"])])
        st["phoneD_on"] = t >= 3.46
        ph = a2w(A, (0.885, -0.11, 1.20))
        st["cam"] = keys(t, [(0.0, (a2w(A, (0.16, -0.50, 1.56)), ph, 62)), (4.24, (a2w(A, (0.28, -0.43, 1.52)), ph, 62))])
        st["fstop"] = 2.2
    elif T < 20.82:  # S7: and he is off for the whole day
        t = T - 18.2
        x = -80.0 + 0.5 * 3.2 * max(0.0, t - 0.15) ** 2
        A = (x, 3.75 - 1.55 * ss(0.3, 2.0, t), 0.0)
        st["autos"]["rA"] = A
        st["sun"] = (14, 105, 4.2, (1.0, 0.74, 0.5)); st["world"] = 0.6
        st["phoneD_on"] = True
        st["cam"] = ((-69.0, 0.1, 0.75), (A[0] + 0.3, A[1], 1.0), 28)
    elif T < 23.82:  # S8: time-lapse, ride after ride, the sun crosses the sky
        t = T - 20.82
        u = t / 3.0
        elev = 12 + 62 * math.sin(math.pi * u)
        azim = 80 + 200 * u
        col = lerp((1.0, 0.72, 0.48), (1.0, 0.97, 0.92), math.sin(math.pi * u) ** 0.5)
        st["sun"] = (elev, azim, 2.8 + 2.4 * math.sin(math.pi * u), col); st["world"] = 0.55 + 0.45 * math.sin(math.pi * u)
        k = int(t / 0.95); tt = t - k * 0.95
        st["autos"]["rA"] = (-25 + 85 * tt / 0.95, 2.2, 0.0)
        k2 = int((t + 0.45) / 1.1); tt2 = (t + 0.45) - k2 * 1.1
        st["autos"]["xA"] = (60 - 80 * tt2 / 1.1, -2.2, math.pi)
        st["phoneD_on"] = True
        st["cam"] = ((-15.0, -5.3, 9.0), (10.0, 1.6, 0.0), 22)
        st["fstop"] = 11
    elif T < 27.12:  # S9: all the drivers come to Rapido
        t = T - 23.82
        st["stk"] = {"uA": "rapido", "oA": "rapido"}
        order = ["rA", "xA", "uA", "xB", "oA"]
        for i, a in enumerate(order):
            lane = 1.3 if i % 2 == 0 else 3.2
            st["autos"][a] = (8 - 7.5 * i + 8.0 * t, lane, 0.0)
        lx = 8 + 8.0 * t - 14
        st["cam"] = ((15.0, -1.0, 0.5), (lx, 2.0, 0.95), 26)
        st["fstop"] = 4.0
        st["phoneD_on"] = True
    elif T < 28.14:  # S10a: she books...
        t = T - 27.12
        st["rider"] = (20.55, 5.25, 0.0)
        st["cam"] = keys(t, [(0.0, phone_cam((20.55, 5.25), 0.26, 36, 0.0)), (1.02, phone_cam((20.55, 5.25), 0.235, 36, 0.0))])
        st["fstop"] = 2.0
    elif T < 29.54:  # S10b: ...and an auto is there in seconds
        t = T - 28.14
        u = min(1.0, t / 1.15)
        st["rider"] = (20.55, 5.25, 0.0)
        st["stk"] = {"uA": "rapido", "oA": "rapido"}
        st["autos"]["xA"] = (21.2 - 16 * (1 - u) ** 2, 2.2 + 1.55 * ss(0.2, 1.15, t), 0.0)
        st["cam"] = keys(t, [(0.0, ((25.6, 6.4, 1.45), (20.6, 4.2, 0.95), 25)), (1.4, ((25.2, 6.5, 1.52), (20.3, 4.0, 0.95), 25))])
        st["fstop"] = 4.0
    elif T < 30.62:  # S10c: and customers come too
        t = T - 29.54
        st["stk"] = {"uA": "rapido", "oA": "rapido"}
        st["rider"] = (20.55, 5.25, 0.0)
        st["autos"]["xA"] = (21.2, 3.75, 0.0)
        st["autos"]["uA"] = (31.6, 3.75, 0.0)
        st["autos"]["oA"] = (35.8, 3.75, 0.0)
        st["autos"]["xB"] = (40.0 - 6 * (1 - ss(0, 0.9, t)), 3.75 - 1.4 * (1 - ss(0, 0.9, t)), 0.0)
        st["autos"]["rA"] = (14 + 9 * t, 1.4, 0.0)
        st["cam"] = keys(t, [(0.0, ((44.5, 0.4, 3.6), (28.0, 4.5, 0.6), 24)), (1.06, ((44.0, 0.2, 4.4), (27.0, 4.5, 0.6), 24))])
        st["fstop"] = 8
    elif T < 35.92:  # S11: it worked so well that Ola copied the same model - held shots, hard cuts, no whips
        t = T - 30.62
        st["autos"]["rA"] = (43.0, 3.55, 0.0)
        st["autos"]["uA"] = (43.0, 2.1, 0.0)
        st["autos"]["oA"] = (43.0, 0.65, 0.0)
        st["phoneD_on"] = True
        if t < 2.7:     # Rapido's rear sticker, slow push
            st["cam"] = keys(t, [(0.0, ((40.15, 3.55, 1.12), (41.7, 3.55, 1.06), 34)), (2.7, ((40.45, 3.55, 1.12), (41.7, 3.55, 1.06), 34))])
            st["fstop"] = 2.8
        elif t < 3.86:  # Ola's rear sticker
            tt = t - 2.7
            st["cam"] = keys(tt, [(0.0, ((40.2, 0.65, 1.12), (41.7, 0.65, 1.06), 34)), (1.16, ((40.38, 0.65, 1.12), (41.7, 0.65, 1.06), 34))])
            st["fstop"] = 2.8
        else:           # all three, side by side at the signal
            tt = t - 3.86
            st["cam"] = keys(tt, [(0.0, ((36.2, -1.7, 3.4), (43.6, 2.1, 1.0), 26)), (1.44, ((35.9, -1.8, 3.5), (43.6, 2.1, 1.0), 26))])
            st["fstop"] = 6
    else:  # S12: green light - Rapido, Uber or Ola? comment
        t = T - 35.92
        go = max(0.0, t - 0.35)
        st["signal"] = "green" if t >= 0.3 else "red"
        st["phoneD_on"] = True
        for a, y, acc in (("rA", 3.55, 3.1), ("uA", 2.1, 2.8), ("oA", 0.65, 2.95)):
            v = min(go * acc, 9.0)
            dist = 0.5 * acc * go * go if go * acc < 9 else 9.0 ** 2 / (2 * acc) + 9.0 * (go - 9.0 / acc)
            st["autos"][a] = (43.0 + dist, y, 0.0)
        mx = sum(st["autos"][a][0] for a in ("rA", "uA", "oA")) / 3
        z = 9.5 + 1.2 * t
        st["cam"] = ((mx - 6.5 - 0.3 * t, 2.1, z), (mx + 1.5, 2.1, 0.0), 26)
        st["fstop"] = 11
    return st


# ---------------- bake the timeline into keyframes ----------------
cam = S.camera(lens=30, dof=2.8)
rnd = random.Random(7)
WHEELS = {a: [o for o in bpy.data.objects if o.name.startswith(f"{a}.wheel_") and o.type == "EMPTY"] for a in AUTOS}
dist = {a: 0.0 for a in AUTOS}
prev = {a: None for a in AUTOS}
SIG_MATS = [o.data.materials[0] for o in SIG_L]
PH_D_OFF.data.materials[0]  # material swap via hide
IKO = {o.name: o for o in bpy.data.objects if ".handIK." in o.name}
world_bg = sc.world.node_tree.nodes["Background"]
cash_kids = {"cashW": CASH_W[1], "cash1": CASH_1[1], "cash2": CASH_2[1]}


def fly_pose(st, A_loc):
    """returns list of (loc, rot) for the 2 flying notes or None to hide."""
    mode, tt = st["fly"]
    res = []
    for i in range(2):
        base = Vector(A_loc) + Vector((0.0, 0.0, 0.035 + 0.002 * i))
        out = base + Vector((0.35 + 0.25 * i, 1.0 + 0.3 * i, 1.4 + 0.2 * i))
        if mode == "out":
            if tt < 0:
                res.append((base, (0, 0, math.radians(10 * i)))); continue
            u = min(1.0, (tt - 0.12 * i) / 0.75); u = max(0.0, u)
            e = u * u
            p = base.lerp(out, e)
            r = (e * 4.0 + i, e * 2.5, e * 3.0 + math.radians(10 * i))
            res.append((p, r))
        else:
            if tt < 0:
                res.append(None); continue
            u = min(1.0, max(0.0, (tt - 0.12 * i) / 0.7))
            e = 1 - (1 - u) ** 3
            p = out.lerp(base, e)
            r = ((1 - e) * 4.0 + 0.0, (1 - e) * 2.5, (1 - e) * 3.0 + math.radians(8 * i))
            res.append((p, r))
    return res


t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    # autos
    for a in AUTOS:
        x, y, h = st["autos"][a]
        ob = bpy.data.objects[a]
        moving = prev[a] is not None and (Vector((x, y)) - Vector(prev[a][:2])).length
        sp = moving if moving and moving < 4 else 0.0
        if moving and moving < 4:
            dist[a] += moving
        prev[a] = (x, y)
        bz = (0.004 * math.sin(T * 17 + hash(a) % 7) + 0.003 * math.sin(T * 29)) * min(1.0, sp * 8)
        ob.location = (x, y, bz)
        ob.rotation_euler = (0.006 * math.sin(T * 11) * min(1.0, sp * 8), 0.003 * math.sin(T * 13) * min(1.0, sp * 8), h)
        ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
        for w in WHEELS[a]:
            w.rotation_euler[1] = dist[a] / 0.215
            w.keyframe_insert("rotation_euler", index=1, frame=f)
        for k in ("rapido", "uber", "ola"):
            want = (st["stk"].get(a, "rapido") == k)
            for q in STK[a][k]:
                q.hide_render = not want; q.keyframe_insert("hide_render", frame=f)
    # rider
    rx, ry, rr = st["rider"]
    WROOT.location = (rx, ry, 0.16); WROOT.rotation_euler = (0, 0, rr)
    WROOT.keyframe_insert("location", frame=f); WROOT.keyframe_insert("rotation_euler", frame=f)
    for n, o in IKO.items():
        if n in st["ik"]:
            o.location = st["ik"][n]
            o.keyframe_insert("location", frame=f)
    for k, root in (("cashW", CASH_W[0]), ("cash1", CASH_1[0]), ("cash2", CASH_2[0])):
        if st["show"][k]:
            if k == "cashW":
                rx_, ry_, rr_ = st["rider"]; lt = Vector(st["ik"]["rider.handIK.L"])
                wpos = Vector((rx_, ry_, 0.16)) + Matrix.Rotation(rr_, 3, "Z") @ (lt + Vector((0.0, -0.06, -0.03)))
                root.location = wpos; root.rotation_euler = (math.radians(-25), 0, rr_ + math.pi / 2)
            else:
                A = st["autos"]["rA" if k == "cash1" else "uA"]
                lt = st["ik"][("d1" if k == "cash1" else "d2") + ".handIK.L"]
                root.location = a2w(A, (lt[0] + 0.05, lt[1] + 0.04, lt[2] - 0.065)); root.rotation_euler = (math.radians(55), 0, A[2] + math.radians(10))
        else:
            root.location = (300, 50, 0)
        if st["cash_at"] and st["show"][k]:
            root.location = st["cash_at"][0]; root.rotation_euler = st["cash_at"][1]
        root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
    for k, kids in cash_kids.items():
        for o in kids:
            o.hide_render = not st["show"][k]; o.keyframe_insert("hide_render", frame=f)
    # flying notes
    fl = None
    if st["fly"]:
        A = st["autos"]["uA" if st["fly"][0] == "out" else "rA"]
        hw = a2w(A, (0.56 + 0.05, 0.60 + 0.04, 1.04 - 0.065 + 0.006))
        fl = fly_pose(st, hw)
    for i, fo in enumerate(FLY):
        if fl and fl[i] is not None:
            fo.location = fl[i][0]; fo.rotation_euler = fl[i][1]; vis = True
        else:
            fo.location = (300, 40, 0); vis = False
        fo.keyframe_insert("location", frame=f); fo.keyframe_insert("rotation_euler", frame=f)
        FLY_N[i].hide_render = not vis; FLY_N[i].keyframe_insert("hide_render", frame=f)
    # phone screen on the handlebar
    PH_D_ON.hide_render = not st["phoneD_on"]; PH_D_ON.keyframe_insert("hide_render", frame=f)
    PH_D_EARN.hide_render = not st["phoneD_earn"]; PH_D_EARN.keyframe_insert("hide_render", frame=f)
    PH_U_CUT.hide_render = not st["phoneU_cut"]; PH_U_CUT.keyframe_insert("hide_render", frame=f)
    PH_D_OFF.hide_render = st["phoneD_on"]; PH_D_OFF.keyframe_insert("hide_render", frame=f)
    # signal
    for i, m in enumerate(SIG_MATS):
        on = (i == 0 and st["signal"] == "red") or (i == 2 and st["signal"] == "green")
        inp = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        inp.default_value = 9.0 if on else 0.0
        inp.keyframe_insert("default_value", frame=f)
        col = m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
        col.default_value = ((1, 0.05, 0.02, 1) if i == 0 else (0.05, 1, 0.25, 1)) if True else col.default_value
    # sun + sky
    elev, azim, en, colr = st["sun"]
    SUN.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); SUN.data.energy = en; SUN.data.color = colr
    SUN.keyframe_insert("rotation_euler", frame=f); SUN.data.keyframe_insert("energy", frame=f); SUN.data.keyframe_insert("color", frame=f)
    world_bg.inputs[1].default_value = st["world"]; world_bg.inputs[1].keyframe_insert("default_value", frame=f)
    # camera
    (cl, lk, lens) = st["cam"]
    shake = Vector((0, 0, 0))  # no per-frame jitter (caused visible shaking)
    cam.location = Vector(cl) + shake
    S.aim(cam, lk)
    cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(lk) - cam.location).length
    cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)

# ---- speed: smooth (subdivide) people only when near the camera; hide people that are far away ----
def _top(o):
    while o.parent:
        o = o.parent
    return o
HEAVY = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.parent and _top(o) is not o and o.parent.type == "ARMATURE" or (o.type == "CURVES" and o.parent):
        subs = [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []
        HEAVY.append((o, _top(o), subs))
print("HEAVY", len(HEAVY))
for f in range(1, N + 1):
    sc.frame_set(f)
    cpos = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        d = (top.matrix_world.translation - cpos).length
        far = d > 70
        o.hide_render = far; o.keyframe_insert("hide_render", frame=f)
        for m in subs:
            m.show_render = (d < 14) and not far
            m.keyframe_insert("show_render", frame=f)

# hard cuts: hold the last frame of each shot (no blur smear across a cut)
cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}  # first frame index (0-based) of each new shot
for ob in bpy.data.objects:
    ad = ob.animation_data
    for owner in ([ob] + ([ob.data] if ob.data and getattr(ob.data, "animation_data", None) else [])):
        ad = owner.animation_data
        if not ad or not ad.action:
            continue
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                fr = int(round(kp.co[0])) - 1
                kp.interpolation = "CONSTANT" if (fr + 1) in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=os.environ.get("RT","0")=="0", motion_blur=os.environ.get("MB","0")=="1")
try:
    sc.render.motion_blur_position = "START"
    sc.render.motion_blur_shutter = 0.5
except Exception as e:
    print("mb", e)
if os.environ.get("SHRES"):
    sc.eevee.shadow_resolution_scale = float(os.environ["SHRES"])
if os.environ.get("SIMP"):
    sc.render.use_simplify = True; sc.render.simplify_subdivision_render = int(os.environ["SIMP"])
if os.environ.get("COMP","1")!="0":
    S.haze(color=(0.80, 0.81, 0.80), amount=0.35, glare=os.environ.get("GLARE","1")=="1")
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "rapido")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_rapido.blend"))

which = args[0] if args else "keys"
if which == "all":
    frames = list(range(1, N + 1))
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        frames += [int(a * FPS) + 2, int((a + b) / 2 * FPS) + 1, int(b * FPS) - 1]
elif which.startswith("t:"):
    frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
elif which.startswith("f:"):
    a, b = which[2:].split(",")
    frames = list(range(int(a), int(b) + 1))
else:
    frames = [int(v) for v in which.split(",")]
t0 = time.time()
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not (which == "all" and os.path.exists(sc.render.filepath)):
        bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
