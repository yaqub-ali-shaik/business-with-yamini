"""PhonePe reel v3 (new Yamini voice, 47.52 s, audio/v3/phonepe.wav). One Blender scene, 14 shots cut on her words (audio/phonepe_words.json).
Usage: blender -b --python reel_phonepe.py -- [keys | all | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street
from auto import mat_simple
from people import make_person, add_ik, empty, curl_fingers
from props import phone, quad, img_mat, UI
from props_pp import speaker, kirana, tower
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
DUR = 47.52
N = int(round(DUR * FPS))
t_build = time.time()

S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=50, azim=200, energy=5.0)
street.COUNTERS = []
street.build_street(-120, 120, seed=9, hero_x=0.0, special={(-1, 1.0): ("BANK  &  ATM", (0.03, 0.22, 0.55), (1, 1, 1))})
H = street.HERO
P = kirana(H)
TWR, TSIGN = tower()
SPK = Vector(P["speaker"])
HS, HLED = speaker("speaker", tuple(SPK), 0.0)
LEDS = [HLED]
SPKS = []
for i, (loc, rz) in enumerate(street.COUNTERS):
    s_, l_ = speaker(f"spk{i}", loc, rz)
    LEDS.append(l_); SPKS.append(s_)
yf = H["yf"]; FZ = P["FZ"]; TOP = P["counter_top"]
X = SPK.x
print("HERO", H, "speaker", SPK, "counters", len(street.COUNTERS))


# ---------------- people with a root (so they can be moved as one) ----------------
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


def phone_holder(rig, root, T, name, screens):
    """phone in the right hand; returns (phone_root, {screen: quad}, PHC, PHN, PHU) at root origin/rot 0."""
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
    eye = rig.matrix_world @ Vector((0, 0.05, 1.52 if "keeper" not in name else 1.62))
    c = p + d * 0.075 + Vector((0, 0, 0.015)); c = c + (eye - c).normalized() * 0.055
    ph.parent = rig; ph.parent_type = "BONE"; ph.parent_bone = "wrist.R"
    bpy.context.view_layer.update()
    ph.matrix_world = Matrix.Translation(c) @ basis(eye - c, Vector((0, -1, 0.6)))
    bpy.context.view_layer.update()
    w = scr0.matrix_world
    return ph, quads, w.translation.copy(), (w.to_3x3() @ Vector((0, 0, 1))).normalized(), (w.to_3x3() @ Vector((0, 1, 0))).normalized()


CUST_SPEC = {"name": "cust", "gender": 0.0, "age": 0.45, "skin": "indian_female_young/indian_female_young.mhmat",
             "hair": "braid01_black/braid01_black.mhclo", "eyebrows": "eyebrow011/eyebrow011.mhclo",
             "clothes": ["female_casualsuit02/female_casualsuit02.mhclo", "shoes02/shoes02.mhclo"]}
KEEP_SPEC = {"name": "keeper", "age": 0.75, "weight": 0.66, "muscle": 0.5, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
             "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short01_black/short01_black.mhclo",
             "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit04/male_casualsuit04.mhclo", "shoes01/shoes01.mhclo"],
             "face": {"head-fat-incr": 0.3, "nose-scale-horiz-incr": 0.3, "nose-volume-incr": 0.25, "l-cheek-volume-incr": 0.25,
                      "r-cheek-volume-incr": 0.25, "chin-width-incr": 0.2}, "moustache": {"count": 7000}}
CR, CROOT, CT = rooted(CUST_SPEC, curlR=0.12)
C_PH, C_SCR, C_PHC, C_PHN, C_PHU = phone_holder(CR, CROOT, CT, "phoneC", ["pp_pay", "pp_done"])
KR, KROOT, KT = rooted(KEEP_SPEC, curlR=0.12)
K_PH, K_SCR, K_PHC, K_PHN, K_PHU = phone_holder(KR, KROOT, KT, "phoneK_keeper", ["pp_rent", "pp_rent_paid", "pp_loan"])
CROWD = []
for spec in (
    {"name": "c2", "age": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
     "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 4000}, "subdiv": 0},
    {"name": "c3", "age": 0.85, "weight": 0.7, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo",
     "clothes": ["male_worksuit01/male_worksuit01.mhclo", "shoes01/shoes01.mhclo"], "subdiv": 0},
    {"name": "c4", "gender": 0.0, "age": 0.62, "weight": 0.62, "skin": "indian_female_mid/indian_female_mid.mhmat",
     "hair": "long01_black/long01_black.mhclo", "clothes": ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"], "subdiv": 0},
    {"name": "c5", "age": 0.5, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short02_black/short02_black.mhclo",
     "clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], "subdiv": 0},
):
    CROWD.append(rooted(spec))

KEEP_AT = (P["keeper"][0], P["keeper"][1], FZ)
CUST_AT = (X - 0.05, yf - 0.48, 0.16)
K_HANDS = {"L": (0.24, -0.42, TOP - FZ + 0.03), "R": (-0.24, -0.42, TOP - FZ + 0.03)}


def rotz(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return Vector((v.x * c - v.y * s_, v.x * s_ + v.y * c, v.z))


def phone_cam(at, rz, PHC, PHN, PHU, dist, lens, side=0.0):
    base = Vector(at) + rotz(PHC, rz)
    n = rotz(PHN, rz); u = rotz(PHU, rz)
    c = base + n * dist + u * (-0.02) + rotz(Vector((side, 0, 0)), rz)
    return (tuple(c), tuple(base), lens)


# ---------------- timeline ----------------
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


_cand = [(loc, rz) for loc, rz in street.COUNTERS if abs(loc[0]) > 6 and abs(loc[0]) < 70]
PICKS = [_cand[i] for i in (2, len(_cand) // 2 + 1, 11, len(_cand) // 2 + 6)]
SUBCUTS = [20.72, 21.72, 22.72, 32.0]
CUTS = [0, 2.7, 5.34, 8.86, 10.94, 14.6, 16.7, 19.72, 23.68, 26.0, 29.66, 32.74, 34.36, 37.98, 42.28, DUR]
SP = (SPK.x, SPK.y, SPK.z)


def sp(dx, dy, dz):
    return (SP[0] + dx, SP[1] + dy, SP[2] + dz)


DAY = (50, 200, 5.0, (1.0, 0.96, 0.9))
CROWD_SPOTS = [((X + 6.5, yf - 1.2, 0.16), math.radians(150)), ((X - 7.0, yf - 1.6, 0.16), math.radians(200)),
               ((X + 3.2, -yf + 1.1, 0.16), math.radians(-20)), ((X - 3.5, -yf + 1.4, 0.16), math.radians(10))]


def state(T):
    st = {"cust": (CUST_AT, math.pi), "keeper": (KEEP_AT, 0.0), "crowd": [s for s in CROWD_SPOTS], "sun": DAY, "world": 1.0,
          "cam": None, "fstop": 2.8, "focus": None, "cscr": "pp_pay", "kscr": "pp_rent", "c_phone": True, "k_phone": False,
          "led": 0.0, "leds": 0.0, "buzz": 0.0, "sign": 3.0}
    if T < 2.7:  # S1 her phone, paying at the counter (fixed lens)
        t = T
        st["cam"] = keys(t, [(0.0, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.26, 36)),
                             (2.7, phone_cam(CUST_AT, math.pi, C_PHC, C_PHN, C_PHU, 0.24, 36))])
        st["cscr"] = "pp_done" if T >= 2.28 else "pp_pay"
        st["fstop"] = 2.0
        st["led"] = 6.0 if 2.3 <= T < 2.7 else 0.0
    elif T < 5.34:  # S2 free for you - cut to the whole shop, slow push
        t = T - 2.7
        st["cscr"] = "pp_done"
        st["cam"] = keys(t, [(0.0, ((X + 2.3, yf - 4.25, 1.66), (X - 0.5, yf + 0.7, 1.25), 24)),
                             (2.64, ((X + 1.95, yf - 3.75, 1.64), (X - 0.5, yf + 0.7, 1.25), 24))])
        st["fstop"] = 5.0
    elif T < 8.86:  # S3 revenue - rise over the rooftops to the tower
        t = T - 5.34
        st["cam"] = keys(t, [(0.0, ((X + 1.5, yf - 4.2, 1.8), (X, yf + 0.5, 1.6), 26)),
                             (3.52, ((X - 6.0, -6.0, 30.0), (80.0, 40.0, 78.0), 26))])
        st["fstop"] = 8
    elif T < 10.94:  # S4 where does the money come from? cut to the logo on the tower (no snap zoom)
        t = T - 8.86
        st["cam"] = keys(t, [(0.0, ((X - 6.0, -6.0, 30.0), (80.0, 39.6, 80.0), 95)), (2.08, ((X - 5.4, -5.5, 30.3), (80.0, 39.6, 80.0), 95))])
        st["fstop"] = 11
    elif T < 14.6:  # S5 the sound - macro on the speaker
        t = T - 10.94
        st["cam"] = keys(t, [(0.0, (sp(0.30, -0.30, 0.10), sp(0, 0, 0.07), 52)), (3.66, (sp(-0.16, -0.36, 0.12), sp(0, 0, 0.07), 52))])
        st["fstop"] = 2.0
        st["led"] = 6.0 if 1.7 <= t < 3.1 else 0.0
        st["buzz"] = 1.0 if 1.7 <= t < 2.7 else 0.0
    elif T < 16.7:  # S6 it's not free
        t = T - 14.6
        st["cam"] = keys(t, [(0.0, (sp(0.05, -0.55, 0.03), sp(0, 0, 0.07), 42)), (2.1, (sp(0.04, -0.38, 0.035), sp(0, 0, 0.07), 42))])
        st["fstop"] = 2.0
    elif T < 19.72:  # S7 the owner pays rent every month
        t = T - 16.7
        st["k_phone"] = True
        st["kscr"] = "pp_rent_paid" if T >= 19.04 else "pp_rent"
        st["cam"] = keys(t, [(0.0, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.29, 35)), (3.02, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.26, 35))])
        st["fstop"] = 2.0
    elif T < 23.68:  # S8 20 lakh speakers in 6 months - every counter (4 held shots)
        t = T - 19.72
        k = min(3, int(t / 1.0)); tt = t - k
        loc, rz = PICKS[k]
        L = Vector(loc)
        def off(v):
            return tuple(L + rotz(Vector(v), rz))
        st["cam"] = ((off((0.22 - 0.04 * tt, -0.62 + 0.08 * tt, 0.14))), off((0, 0, 0.06)), 34)
        st["fstop"] = 4
        st["leds"] = 1.0
    elif T < 26.0:  # S9 but the real game is something else
        t = T - 23.68
        st["cam"] = keys(t, [(0.0, (sp(-0.02, -0.66, 0.05), sp(0, 0, 0.07), 60)), (2.32, (sp(-0.02, -0.48, 0.06), sp(0, 0, 0.07), 60))])
        st["fstop"] = 2.2
        st["led"] = 3.0 * (0.5 + 0.5 * math.sin(t * 6))
    elif T < 29.66:  # S10 time-lapse: every sale of the day, PhonePe sees it
        t = T - 26.0
        u = t / 3.66
        st["sun"] = (15 + 55 * math.sin(math.pi * u), 120 + 160 * u, 3 + 2.4 * math.sin(math.pi * u),
                     lerp((1.0, 0.75, 0.5), (1.0, 0.97, 0.92), math.sin(math.pi * u) ** 0.5))
        st["world"] = 0.5 + 0.5 * math.sin(math.pi * u)
        k = int(t / 0.42)
        who = k % 5
        spots = list(CROWD_SPOTS)
        if who == 0:
            st["cust"] = (CUST_AT, math.pi)
        else:
            st["cust"] = ((300, 30, 0), 0)
            spots[who - 1] = ((CUST_AT[0] + 0.1 * (k % 3 - 1), CUST_AT[1], CUST_AT[2]), math.pi)
        st["crowd"] = spots
        st["led"] = 6.0 if (t % 0.42) > 0.18 else 0.0
        st["cam"] = ((H["x"] + 1.4, yf + 2.6, 2.7), (X - 0.3, yf - 0.6, 0.9), 18)
        st["fstop"] = 8
    elif T < 32.0:  # S11a that data... (the shop from across the road, held)
        t = T - 29.66
        st["cam"] = keys(t, [(0.0, ((X + 2.0, 1.3, 1.6), (X - 0.2, yf + 0.4, 1.2), 30)), (2.34, ((X + 2.0, 1.0, 1.6), (X - 0.2, yf + 0.4, 1.2), 30))])
        st["fstop"] = 5.6
    elif T < 32.74:  # S11a' ...the banks see it - hard cut to the bank across the road
        t = T - 32.0
        st["cam"] = keys(t, [(0.0, ((X + 2.2, 0.6, 1.6), (1.0, -yf, 3.4), 30)), (0.74, ((X + 2.25, 0.45, 1.6), (1.0, -yf, 3.4), 30))])
        st["fstop"] = 5.6
    elif T < 34.36:  # S11b loan offer on the owner's phone
        t = T - 32.74
        st["k_phone"] = True; st["kscr"] = "pp_loan"
        st["cam"] = keys(t, [(0.0, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.27, 36)), (1.62, phone_cam(KEEP_AT, 0.0, K_PHC, K_PHN, K_PHU, 0.245, 36))])
        st["fstop"] = 2.0
    elif T < 37.98:  # S12 commission to PhonePe - the tower, late afternoon
        t = T - 34.36
        st["sun"] = (16, 250, 3.6, (1.0, 0.76, 0.52)); st["world"] = 0.6
        st["cam"] = keys(t, [(0.0, ((X + 12.0, -2.5, 1.6), (80.0, 52.0, 55.0), 36)), (3.62, ((X + 12.5, -2.5, 4.0), (80.0, 52.0, 62.0), 36))])
        st["fstop"] = 11; st["sign"] = 5.0
    elif T < 42.28:  # S13 free for you, sold to the shop owner (rack focus)
        t = T - 37.98
        st["cscr"] = "pp_done"
        cam = (CUST_AT[0] + 0.55, CUST_AT[1] - 0.55, 1.42)
        st["cam"] = keys(t, [(0.0, (cam, (X - 0.35, KEEP_AT[1], 1.45), 31)), (4.3, ((cam[0] + 0.05, cam[1] + 0.08, 1.43), (X - 0.35, KEEP_AT[1], 1.45), 31))])
        ph = Vector(CUST_AT) + rotz(C_PHC, math.pi)
        dph = (ph - Vector(cam)).length; dk = (Vector((X - 0.35, KEEP_AT[1], 1.55)) - Vector(cam)).length
        st["focus"] = dph + (dk - dph) * ss(1.9, 2.5, t)
        st["fstop"] = 1.6
    else:  # S14 dusk, the shop glows - PhonePe or GPay?
        t = T - 42.28
        st["sun"] = (4, 250, 1.6, (1.0, 0.55, 0.3)); st["world"] = 0.28
        st["cust"] = ((300, 30, 0), 0)
        st["cam"] = keys(t, [(0.0, ((X + 1.8, yf - 3.2, 1.55), (X - 0.2, yf + 0.8, 1.3), 26)), (5.24, ((X + 4.5, -2.5, 2.6), (X - 0.3, yf + 0.8, 1.5), 26))])
        st["fstop"] = 5.6; st["sign"] = 6.0; st["led"] = 4.0 if (t % 1.3) < 0.5 else 0.0
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8)
rnd = random.Random(3)
world_bg = sc.world.node_tree.nodes["Background"]
LED_IN = [m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for m in LEDS]
SIGN_IN = TSIGN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
led_phase = [rnd.uniform(0, 3) for _ in LEDS]
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    (cl, cr) = st["cust"]
    CROOT.location = cl; CROOT.rotation_euler = (0, 0, cr)
    CROOT.keyframe_insert("location", frame=f); CROOT.keyframe_insert("rotation_euler", frame=f)
    CT["R"].location = PHONE_UP if st["c_phone"] else REST["R"]; CT["R"].keyframe_insert("location", frame=f)
    kl, kr = st["keeper"]
    KROOT.location = kl; KROOT.rotation_euler = (0, 0, kr)
    KROOT.keyframe_insert("location", frame=f); KROOT.keyframe_insert("rotation_euler", frame=f)
    KT["R"].location = PHONE_UP if st["k_phone"] else K_HANDS["R"]; KT["L"].location = K_HANDS["L"]
    KT["R"].keyframe_insert("location", frame=f); KT["L"].keyframe_insert("location", frame=f)
    for (rig, root, T_), (loc, rz) in zip(CROWD, st["crowd"]):
        root.location = loc; root.rotation_euler = (0, 0, rz)
        T_["R"].location = PHONE_UP if loc[1] == CUST_AT[1] else REST["R"]
        root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f); T_["R"].keyframe_insert("location", frame=f)
    for n, q in C_SCR.items():
        q.hide_render = (n != st["cscr"]); q.keyframe_insert("hide_render", frame=f)
    for n, q in K_SCR.items():
        q.hide_render = (n != st["kscr"]); q.keyframe_insert("hide_render", frame=f)
    for i, inp in enumerate(LED_IN):
        if i == 0:
            inp.default_value = st["led"]
        else:
            inp.default_value = 6.0 if st["leds"] and ((T * 1.7 + led_phase[i]) % 1.0) < 0.35 else 0.0
        inp.keyframe_insert("default_value", frame=f)
    HS.location = (SP[0] + (0.0006 * math.sin(T * 260) if st["buzz"] else 0), SP[1], SP[2] + (0.0004 * math.sin(T * 310) if st["buzz"] else 0))
    HS.keyframe_insert("location", frame=f)
    SIGN_IN.default_value = st["sign"]; SIGN_IN.keyframe_insert("default_value", frame=f)
    elev, azim, en, colr = st["sun"]
    SUN.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); SUN.data.energy = en; SUN.data.color = colr
    SUN.keyframe_insert("rotation_euler", frame=f); SUN.data.keyframe_insert("energy", frame=f); SUN.data.keyframe_insert("color", frame=f)
    world_bg.inputs[1].default_value = st["world"]; world_bg.inputs[1].keyframe_insert("default_value", frame=f)
    (cpos, lk, lens) = st["cam"]
    shake = Vector((0, 0, 0))  # no per-frame jitter (caused visible shaking)
    cam.location = Vector(cpos) + shake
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

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1] + SUBCUTS}
for fc in all_fcurves():
    for kp in fc.keyframe_points:
        fr = int(round(kp.co[0])) - 1
        kp.interpolation = "CONSTANT" if (fr + 1) in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)  # no ray tracing: 6x less shimmer
try:
    sc.render.motion_blur_position = "START"; sc.render.motion_blur_shutter = 0.5
except Exception as e:
    print("mb", e)
S.haze(color=(0.80, 0.81, 0.80), amount=0.33)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "phonepe")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_phonepe.blend"))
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
