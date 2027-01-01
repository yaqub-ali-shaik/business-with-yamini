"""Reel 13: Zomato app price (54.64 s, audio/zomato/r13.wav, words in r13_words.json).
One Hyderabad street with a biryani shop. A woman outside the shop compares the menu board (₹200) with the Zomato app (₹220);
the owner's partner app shows why (commission, he sets the app price). Real photos cut in: Zomato HQ sign (8.75-11.70 s),
a Zomato delivery partner (43.25-48.05 s) -> photo_shots.py r13.
Usage: blender -b --python reel_zm13.py -- [keys | all | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street
from auto import mat_simple
from people import make_person, add_ik, empty, curl_fingers
from props import phone, quad, img_mat, UI
from props_zm import biryani_shop
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
DUR = 54.64
N = int(round(DUR * FPS))
PHOTOS = [(8.75, 11.70), (43.25, 48.05)]
t_build = time.time()

S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=215, energy=5.0)
street.COUNTERS = None
street.SHOPS = [
    ("AL-HAMD BIRYANI CENTRE", (0.04, 0.36, 0.16), (1, 0.88, 0.25)),
    ("ROYAL DUM BIRYANI", (0.70, 0.06, 0.05), (1, 0.95, 0.80)),
    ("BALAJI MOBILES", (0.02, 0.18, 0.55), (1, 1, 1)),
    ("NEW NAWAB RESTAURANT", (0.95, 0.65, 0.02), (0.45, 0.02, 0.02)),
    ("SRI KRISHNA TIFFINS", (0.05, 0.38, 0.12), (1, 0.95, 0.3)),
    ("VIJAYA MEDICAL & GENERAL", (0.9, 0.9, 0.88), (0.05, 0.35, 0.1)),
    ("HOTEL SPICE GARDEN", (0.08, 0.08, 0.1), (1, 0.85, 0.1)),
    ("AL-NOOR TEA & BAKERY", (0.55, 0.08, 0.35), (1, 1, 1)),
    ("DECCAN DHABA", (0.85, 0.35, 0.02), (1, 1, 0.95)),
    ("MADINA FAST FOOD", (0.02, 0.1, 0.35), (1, 0.8, 0.1)),
    ("ANNAPURNA MEALS", (0.1, 0.4, 0.15), (1, 1, 1)),
    ("SAI RAM HARDWARES", (0.0, 0.32, 0.45), (1, 0.95, 0.2)),
]
street.OPEN = True
street.build_street(-110, 110, seed=13, hero_x=0.0)
H = street.HERO
P = biryani_shop(H)
yf = H["yf"]; FZ = P["FZ"]; TOP = P["counter_top"]; X0 = H["x"]
MB = Vector(P["menu"])
from auto import build_auto
import cricket
for i, (loc, rz) in enumerate((((X0 + 9.0, -3.4, 0.0), math.pi), ((X0 - 8.0, 3.5, 0.0), 0.0), ((X0 + 26.0, 3.5, 0.0), 0.0),
                                ((X0 - 24.0, -3.5, 0.0), math.pi))):
    a = build_auto(f"auto{i}", plate=["TS 09 UB 4127", "TS 10 EA 2291", "TS 08 UC 7735", "TS 11 UA 5508"][i])
    a.location = loc; a.rotation_euler = (0, 0, rz)
for i, x in enumerate((X0 + 3.4, X0 - 4.4, X0 + 12.5, X0 + 14.0)):
    sco = cricket.scooter(f"scooter{i}"); sco.location = (x, 3.9, 0.0); sco.rotation_euler = (0, 0, math.radians(8 * (i % 2) - 4))
print("HERO", H, "menu", MB, "keeper", P["keeper"])


def basis(normal, up):
    z = Vector(normal).normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_4x4()


def rooted(spec, curlR=0.55):
    _, rig = make_person(spec)
    root = bpy.data.objects.new(spec["name"] + ".root", None); sc.collection.objects.link(root)
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    T = {}
    for s, sg in (("L", 1), ("R", -1)):
        T[s] = empty(f"{spec['name']}.handIK.{s}", (sg * 0.21, 0.02, 0.80), parent=root)
        pole = empty(f"{spec['name']}.elb.{s}", (sg * 0.32, 0.4, 0.95), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, pole, math.radians(-90))
        curl_fingers(rig, s, 0.55 if s == "L" else curlR, 0.4 if s == "L" else 0.05)
    return rig, root, T


REST = {"L": (0.21, 0.02, 0.80), "R": (-0.21, 0.02, 0.80)}
PHONE_UP = (-0.07, -0.27, 1.07)


def phone_holder(rig, root, T, name, screens, eye_z):
    T["R"].location = PHONE_UP
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    ph, scr0 = phone(name, os.path.join(UI, screens[0] + ".png"))
    quads = {screens[0]: scr0}
    for k, sname in enumerate(screens[1:]):
        quads[sname] = quad(f"{name}.{sname}", 0.069, 0.15, img_mat(f"scr_{sname}", os.path.join(UI, sname + ".png"), rough=0.08, emit=0.8),
                            ph, (0, 0, 0.0048 + 0.00005 * (k + 1)), (0, 0, 0))
    pb = rig.pose.bones["wrist.R"]; m = rig.matrix_world @ pb.matrix
    p = m.translation.copy(); d = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    eye = rig.matrix_world @ Vector((0, 0.05, eye_z))
    c = p + d * 0.075 + Vector((0, 0, 0.015)); c = c + (eye - c).normalized() * 0.055
    ph.parent = rig; ph.parent_type = "BONE"; ph.parent_bone = "wrist.R"
    bpy.context.view_layer.update()
    ph.matrix_world = Matrix.Translation(c) @ basis(eye - c, Vector((0, -1, 0.6)))
    bpy.context.view_layer.update()
    w = scr0.matrix_world
    return ph, quads, w.translation.copy(), (w.to_3x3() @ Vector((0, 0, 1))).normalized(), (w.to_3x3() @ Vector((0, 1, 0))).normalized()


CUST_SPEC = {"name": "cust", "gender": 0.0, "age": 0.42, "skin": "indian_female_young/indian_female_young.mhmat",
             "hair": "long01_black/long01_black.mhclo", "eyebrows": "eyebrow011/eyebrow011.mhclo",
             "clothes": ["female_casualsuit02/female_casualsuit02.mhclo", "shoes02/shoes02.mhclo"]}
KEEP_SPEC = {"name": "keeper", "age": 0.72, "weight": 0.62, "muscle": 0.5, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
             "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short02_black/short02_black.mhclo",
             "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes01/shoes01.mhclo"],
             "face": {"head-fat-incr": 0.2, "nose-volume-incr": 0.2, "chin-width-incr": 0.2}, "moustache": {"count": 7000}}
CR, CROOT, CT = rooted(CUST_SPEC, curlR=0.12)
C_PH, C_SCR, C_PHC, C_PHN, C_PHU = phone_holder(CR, CROOT, CT, "phoneC",
                                                ["zm_app_item", "zm_cart_1", "zm_cart_2", "zm_cart_3", "zm_cart_4", "zm_cart_5"], 1.50)
KR, KROOT, KT = rooted(KEEP_SPEC, curlR=0.12)
K_PH, K_SCR, K_PHC, K_PHN, K_PHU = phone_holder(KR, KROOT, KT, "phoneK_keeper",
                                                ["zm_partner_menu", "zm_payout_0", "zm_payout_1", "zm_edit_200", "zm_edit_220"], 1.62)
CROWD = []
for spec in (
    {"name": "c2", "age": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
     "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 4000}, "subdiv": 0},
    {"name": "c3", "age": 0.85, "weight": 0.7, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo",
     "clothes": ["male_worksuit01/male_worksuit01.mhclo", "shoes01/shoes01.mhclo"], "subdiv": 0},
    {"name": "c4", "gender": 0.0, "age": 0.62, "weight": 0.62, "skin": "indian_female_mid/indian_female_mid.mhmat",
     "hair": "braid01_black/braid01_black.mhclo", "clothes": ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"], "subdiv": 0},
    {"name": "c5", "age": 0.5, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short02_black/short02_black.mhclo",
     "clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], "subdiv": 0},
):
    CROWD.append(rooted(spec))

KEEP_AT = (P["keeper"][0], P["keeper"][1], FZ)
CUST_AT = (P["cx1"] - 0.55, yf - 0.62, 0.16)
K_HANDS = {"L": (0.24, -0.44, TOP - FZ + 0.03), "R": (-0.24, -0.44, TOP - FZ + 0.03)}
# two diners inside at the steel tables + two people on the footpath
CROWD_SPOTS = [((X0 + 1.35, P["in"](1.2) - 0.55, FZ), 0.0), ((X0 + 6.0, yf - 1.3, 0.16), math.radians(160)),
               ((X0 - 6.5, yf - 1.6, 0.16), math.radians(200)), ((X0 + 3.5, -yf + 1.2, 0.16), math.radians(-15))]


def rotz(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return Vector((v.x * c - v.y * s_, v.x * s_ + v.y * c, v.z))


def phone_cam(at, rz, PHC, PHN, PHU, dist, lens, side=0.0, up=-0.02):
    base = Vector(at) + rotz(PHC, rz)
    n = rotz(PHN, rz); u = rotz(PHU, rz)
    c = base + n * dist + u * up + rotz(Vector((side, 0, 0)), rz)
    return (tuple(c), tuple(base + u * (up + 0.01)), lens)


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


CUTS = [0, 1.15, 2.30, 3.55, 5.06, 8.75, 11.70, 14.62, 17.30, 20.25, 22.60, 24.45, 26.55, 27.90, 31.95, 34.0, 36.80, 43.25, 48.05, DUR]
DAY = (48, 215, 5.0, (1.0, 0.96, 0.9))
KX, KY = KEEP_AT[0], KEEP_AT[1]
KHEAD = (KX, KY - 0.04, FZ + 1.63)
CHEAD = (CUST_AT[0], CUST_AT[1] + 0.02, CUST_AT[2] + 1.50)


def state(T):
    st = {"cust": (CUST_AT, math.pi), "keeper": (KEEP_AT, 0.0), "crowd": list(CROWD_SPOTS), "sun": DAY, "world": 1.0,
          "cam": None, "fstop": 2.8, "focus": None, "cscr": "zm_app_item", "kscr": "zm_partner_menu", "c_phone": True, "k_phone": False}
    if T < 1.15:     # S1 same restaurant: the shop front, sign readable
        t = T
        st["c_phone"] = False
        st["cam"] = keys(t, [(0.0, ((X0 + 1.6, 1.2, 1.75), (X0 - 0.6, yf + 0.6, 2.4), 26)),
                             (1.15, ((X0 + 1.5, 1.6, 1.75), (X0 - 0.6, yf + 0.6, 2.4), 26))])
        st["fstop"] = 5.6
    elif T < 2.30:   # S1a same biryani: the open handi on the counter
        t = T - 1.15
        h = Vector(P["handi1"]); top = h + Vector((0, 0, 0.40))
        st["c_phone"] = False
        st["cam"] = keys(t, [(0.0, (tuple(top + Vector((0.45, -0.95, 0.42))), tuple(top - Vector((0, 0, 0.12))), 40)),
                             (1.15, (tuple(top + Vector((0.40, -0.85, 0.40))), tuple(top - Vector((0, 0, 0.12))), 40))])
        st["fstop"] = 2.8
    elif T < 3.55:   # S1b ...shop lo two hundred: the menu board
        t = T - 2.30
        st["c_phone"] = False
        st["cam"] = keys(t, [(0.0, ((MB.x - 0.25, yf - 0.9, 1.85), tuple(MB), 38)), (1.25, ((MB.x - 0.2, yf - 0.6, 1.88), tuple(MB), 38))])
        st["fstop"] = 4.0
    elif T < 5.06:   # S2 Zomato lo 220: her phone
        t = T - 3.55
        st["cam"] = keys(t, [(0.0, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.27, 36, up=-0.01)),
                             (1.51, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.25, 36, up=-0.01))])
        st["fstop"] = 2.2
    elif T < 8.75:   # S3 who takes the extra 20? over her shoulder to the counter and the board
        t = T - 5.06
        c0 = (CUST_AT[0] + 0.42, CUST_AT[1] - 0.78, 1.62)
        lk = (MB.x - 0.6, MB.y, 1.75)
        st["cam"] = keys(t, [(0.0, (c0, lk, 30)), (3.69, ((c0[0] - 0.05, c0[1] + 0.22, 1.63), lk, 30))])
        st["fstop"] = 4.0
    elif T < 11.70:  # S4 photo (Zomato HQ) - render a quiet street frame underneath
        st["cam"] = ((X0 + 2.9, -0.6, 1.6), (X0 - 0.4, yf + 1.2, 1.5), 24)
    elif T < 14.62:  # S5 kaadu. the restaurant sets the app price: owner's partner app
        t = T - 11.70
        st["k_phone"] = True; st["kscr"] = "zm_partner_menu"
        st["cam"] = keys(t, [(0.0, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.29, 35)), (2.92, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.26, 35))])
        st["fstop"] = 2.2
    elif T < 17.30:  # S6 every order through the app: the counter, handis, parcels
        t = T - 14.62
        lk = (KX + 0.35, P["in"](0.6), FZ + 1.05)
        st["cam"] = keys(t, [(0.0, ((KX + 1.55, yf - 1.35, 1.45), lk, 28)), (2.68, ((KX + 1.30, yf - 1.05, 1.42), lk, 28))])
        st["fstop"] = 3.5
    elif T < 20.25:  # S7 commission to Zomato: the payout screen
        t = T - 17.30
        st["k_phone"] = True; st["kscr"] = "zm_payout_1" if T >= 18.80 else "zm_payout_0"
        st["cam"] = keys(t, [(0.0, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.27, 36, side=0.02)),
                             (2.95, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.245, 36, side=0.02))])
        st["fstop"] = 2.2
    elif T < 22.60:  # S8 what does the restaurant do? his face, close
        t = T - 20.25
        st["k_phone"] = True; st["kscr"] = "zm_payout_1"
        c0 = (KX + 0.42, KY - 1.05, FZ + 1.58)
        st["cam"] = keys(t, [(0.0, (c0, KHEAD, 70)), (2.35, ((c0[0] - 0.03, c0[1] + 0.08, c0[2]), KHEAD, 70))])
        st["fstop"] = 2.8
    elif T < 24.45:  # S9 adds it to your bill: 200 -> 220
        t = T - 22.60
        st["k_phone"] = True; st["kscr"] = "zm_edit_220" if T >= 23.72 else "zm_edit_200"
        st["cam"] = keys(t, [(0.0, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.25, 36)), (1.85, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.23, 36))])
        st["fstop"] = 2.2
    elif T < 26.55:  # S10 Jefferies checked: the report on the counter
        t = T - 24.45
        R = Vector(P["report"])
        st["cam"] = keys(t, [(0.0, (tuple(R + Vector((0.10, -0.42, 0.40))), tuple(R + Vector((0.0, 0.02, 0))), 44)),
                             (2.10, (tuple(R + Vector((0.02, -0.36, 0.36))), tuple(R + Vector((0.0, 0.02, 0))), 44))])
        st["fstop"] = 4.0
    elif T < 27.90:  # S11 eighty restaurants: rise over the street
        t = T - 26.55
        st["cam"] = keys(t, [(0.0, ((X0 + 5.0, -1.0, 7.0), (X0 - 30.0, 2.0, 0.0), 26)), (1.35, ((X0 + 6.0, -1.6, 13.0), (X0 - 30.0, 2.0, 0.0), 26))])
        st["fstop"] = 11
    elif T < 31.95:  # S12 eight in ten: along the row of eateries
        t = T - 27.90
        st["cam"] = keys(t, [(0.0, ((X0 + 24.0, -4.2, 2.2), (X0 + 17.0, yf + 1.0, 2.9), 20)), (4.05, ((X0 + 12.0, -4.2, 2.2), (X0 + 5.0, yf + 1.0, 2.9), 20))])
        st["fstop"] = 8
    elif T < 34.0:   # S13a average 10% more: the board, the 200 row
        t = T - 31.95
        lk = (MB.x + 0.05, MB.y, MB.z + 0.30)
        st["cam"] = keys(t, [(0.0, ((MB.x + 0.30, yf - 0.2, 2.05), lk, 36)), (2.05, ((MB.x + 0.25, yf + 0.15, 2.08), lk, 36))])
        st["fstop"] = 4.0
    elif T < 36.80:  # S13b some 30% more: her phone, 220, seen from her right side
        t = T - 34.0
        st["cam"] = keys(t, [(0.0, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.30, 40, side=-0.10, up=0.0)),
                             (2.80, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.27, 40, side=-0.08, up=0.0))])
        st["fstop"] = 2.4
    elif T < 43.25:  # S14 the bill: delivery fee, platform fee, GST
        t = T - 36.80
        k = 1 if T < 39.30 else (2 if T < 40.02 else (3 if T < 41.28 else (4 if T < 41.84 else 5)))
        st["cscr"] = f"zm_cart_{k}"
        st["cam"] = keys(t, [(0.0, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.27, 36, up=-0.005)),
                             (6.45, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.24, 36, up=-0.005))])
        st["fstop"] = 2.2
    elif T < 48.05:  # S15 photo (delivery partner) - quiet frame underneath
        st["cam"] = ((X0 + 2.9, -0.6, 1.6), (X0 - 0.4, yf + 1.2, 1.5), 24)
    else:            # S16 CTA: late afternoon, the shop from across the road, slow pull back (loops to S1)
        t = T - 48.05
        st["sun"] = (18, 250, 3.8, (1.0, 0.80, 0.58)); st["world"] = 0.65
        st["c_phone"] = False
        st["cam"] = keys(t, [(0.0, ((X0 + 2.4, 0.4, 1.58), (X0 - 0.4, yf + 1.2, 1.5), 24)), (6.59, ((X0 + 3.4, -1.6, 1.62), (X0 - 0.4, yf + 1.2, 1.5), 24))])
        st["fstop"] = 5.6
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8)
world_bg = sc.world.node_tree.nodes["Background"]
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    (cl, cr) = st["cust"]
    CROOT.location = cl; CROOT.rotation_euler = (0, 0, cr)
    CROOT.keyframe_insert("location", frame=f); CROOT.keyframe_insert("rotation_euler", frame=f)
    CT["R"].location = PHONE_UP if st["c_phone"] else REST["R"]; CT["R"].keyframe_insert("location", frame=f)
    C_PH.hide_render = not st["c_phone"]; C_PH.keyframe_insert("hide_render", frame=f)
    kl, kr = st["keeper"]
    KROOT.location = kl; KROOT.rotation_euler = (0, 0, kr)
    KROOT.keyframe_insert("location", frame=f); KROOT.keyframe_insert("rotation_euler", frame=f)
    KT["R"].location = PHONE_UP if st["k_phone"] else K_HANDS["R"]; KT["L"].location = K_HANDS["L"]
    KT["R"].keyframe_insert("location", frame=f); KT["L"].keyframe_insert("location", frame=f)
    K_PH.hide_render = not st["k_phone"]; K_PH.keyframe_insert("hide_render", frame=f)
    for (rig, root, T_), (loc, rz) in zip(CROWD, st["crowd"]):
        root.location = loc; root.rotation_euler = (0, 0, rz)
        root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
    for n, q in C_SCR.items():
        q.hide_render = (n != st["cscr"]) or not st["c_phone"]; q.keyframe_insert("hide_render", frame=f)
    for n, q in K_SCR.items():
        q.hide_render = (n != st["kscr"]) or not st["k_phone"]; q.keyframe_insert("hide_render", frame=f)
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


def _top(o):
    while o.parent:
        o = o.parent
    return o


HEAVY = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.parent and _top(o) is not o and o.parent.type == "ARMATURE" or (o.type == "CURVES" and o.parent):
        HEAVY.append((o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []))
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

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}
for fc in all_fcurves():
    for kp in fc.keyframe_points:
        fr = int(round(kp.co[0])) - 1
        kp.interpolation = "CONSTANT" if (fr + 1) in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
S.haze(color=(0.80, 0.81, 0.80), amount=0.30)
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "zm13")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_zm13.blend"))
which = args[0] if args else "keys"
skip = set()
for a, b in PHOTOS:
    skip |= set(range(int(round(a * FPS)) + 1, int(round(b * FPS)) + 1))
if which == "all":
    frames = [f for f in range(1, N + 1) if f not in skip]
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        if (a, b) in PHOTOS:
            continue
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
