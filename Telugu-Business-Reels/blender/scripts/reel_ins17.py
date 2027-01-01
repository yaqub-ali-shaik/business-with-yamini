"""Reel 17 "Loan insurance" (57.3 s, audio/insurance/r17.wav): bank branch, street, home and cash table, in the Rapido/IPL/EMI 3D look.
Gold numbers come from numbers3d.py r17 (only on the money lines); the RBI photo from photo_shots.py r17.
Usage: blender -b --python reel_ins17.py -- [keys | mid | all | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street, home, auction
import bank_set as BS
from people import make_person, add_ik, empty, curl_fingers
from props import img_mat, quad, UI, phone
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; DUR = 57.3; N = int(round(DUR * FPS))
t_build = time.time()
S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=200, energy=5.0)

# ---------------- sets ----------------
street.OPEN = True
street.build_street(-60, 80, seed=11, special={
    (-1, 1.0): ("APEX  BANK   •   ATM", (0.03, 0.22, 0.55), (1, 1, 1)),
    (1, 8.0): ("NAVYA LIFE INSURANCE", (0.02, 0.33, 0.20), (1, 1, 1)),
    (1, 15.0): ("SRI SAI GENERAL INSURANCE", (0.75, 0.10, 0.05), (1, 1, 1)),
    (1, 22.0): ("ASHA HEALTH INSURANCE", (0.35, 0.05, 0.42), (1, 1, 1))})
sg = {o.data.body: o for o in bpy.data.objects if o.type == "FONT"}
BX = [o.location.x for b, o in sg.items() if "BANK" in b][0]
INSX = [[o.location.x for b, o in sg.items() if k in b][0] for k in ("NAVYA", "SRI SAI G", "ASHA")]
YF = street.ROAD_W + street.PATH_W
print("BANK X", BX, "INSURERS", INSX)
quad("bankfront", 4.0, 2.9, img_mat("emi3_bank", os.path.join(UI, "emi3_bank.png"), rough=0.08, emit=0.55), None, (BX, -YF + 0.03, 1.61), (math.pi / 2, 0, math.pi))
for x_, c_ in zip(INSX, ("g", "r", "p")):
    quad("insfront" + c_, 4.0, 2.9, img_mat("ins_front_" + c_, os.path.join(UI, f"ins_front_{c_}.png"), rough=0.1, emit=0.45), None, (x_, YF - 0.03, 1.61), (math.pi / 2, 0, 0))
lamp = auction.light("bankglow", "AREA", (BX, -YF + 1.5, 3.9), 130, size=2.6, col=(1.0, 0.86, 0.66)); S.aim(lamp, (BX, -YF + 0.6, 1.5))
lamp2 = auction.light("bankglow2", "AREA", (BX, -YF + 1.6, 2.6), 60, size=2.6, col=(1.0, 0.90, 0.74)); S.aim(lamp2, (BX, -YF, 3.7))
BK = BS.bank((1000.0, 0.0)); BO = BK["O"]; TOP = BS.TOP
HM = home.living_room(origin=(2000.0, 0.0), tv_images=("tv_off",))
HS = Vector(HM["seats"][1]) + Vector((0, 0.12, 0))
auction.desk((3000.0, 0.0)); CO = Vector((3000.0, 0, 0.775))

# ---------------- props ----------------
LOAN = BS.sheet("loan", os.path.join(UI, "ins_loan.png"))
under = S.box("loan.stack", (0.21, 0.297, 0.004), bpy.data.materials["paper_white"], (0.002, -0.001, -0.0025), (0, 0, 0.012)); under.parent = LOAN
POL = BS.sheet("policy", os.path.join(UI, "ins_policy.png"))
HLOAN = BS.sheet("hloan", os.path.join(UI, "ins_loan.png"))
PEN = BS.pen("pen")
PHN, _ = phone("phn", os.path.join(UI, "ins_monitor.png"), emit=0.0)


def px(x, y):
    """loan paper pixel -> paper local metres"""
    return Vector(((x / 1240 - 0.5) * 0.21, (0.5 - y / 1754) * 0.297, 0.0012))


INS_Y = 905
import random
_r = random.Random(3)
ring = []
for i in range(80):      # hand-drawn loop: slightly more than one turn, a little uneven
    a = math.radians(150 - i * 390 / 79); k = 1 + 0.035 * math.sin(i * 0.11 + 1) + 0.0006 * i
    ring.append(px(620 + 590 * k * math.cos(a), INS_Y - 78 * k * math.sin(a)))
strike = [px(70 + i * 1110 / 20, INS_Y + 6 - i * 0.7 + 3 * math.sin(i * 0.9)) for i in range(21)]
RING = BS.ink("ring", ring); STRIKE = BS.ink("strike", strike, r=0.0017)
for o in (RING, STRIKE):
    o.parent = LOAN
RING2 = None

# 15 + 6 stacks: each stack = 1,000 of the insurance money on the cash table
SW, SD, SH_ = 0.16, 0.07, 0.013
STK = []
red = auction.mat_simple("band_red", (0.55, 0.03, 0.03), rough=0.7)
for i in range(21):
    b = auction.brick(f"stk{i}", (0, 0, 0)); b.scale = (1, 1, SH_ / auction.BRICK[2])
    if i >= 15:
        for c in b.children:
            c.data.materials[0] = red
    STK.append(b)


def stk_slot(i):
    if i < 15:
        r, c = divmod(i, 3); return CO + Vector(((c - 1) * 0.175 - 0.02, 0.22 - r * 0.082, SH_ / 2))
    r, c = divmod(i - 15, 3); return CO + Vector(((c - 1) * 0.175 - 0.02, 0.22 - (5 + r) * 0.082 - 0.03, SH_ / 2))


# ---------------- people ----------------
CUST = {"name": "cust", "age": 0.5, "height": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
        "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 3500}}
OFF_ = {"name": "officer", "age": 0.72, "weight": 0.62, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2}, "skin": "indian_male_mid/indian_male_mid.mhmat",
        "hair": "short01_black/short01_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"],
        "face": {"head-fat-incr": 0.3, "nose-volume-incr": 0.25}, "moustache": {"count": 7000}}
FRIEND = {"name": "friend", "age": 0.52, "weight": 0.5, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short02_black/short02_black.mhclo",
          "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"]}
WAIT = [{"name": "w1", "gender": 0.0, "age": 0.62, "weight": 0.6, "skin": "indian_female_mid/indian_female_mid.mhmat", "hair": "long01_black/long01_black.mhclo",
         "clothes": ["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"]},
        {"name": "w2", "age": 0.8, "weight": 0.7, "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short01_black/short01_black.mhclo",
         "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes01/shoes01.mhclo"], "moustache": {"count": 5000}},
        {"name": "w3", "age": 0.48, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short02_black/short02_black.mhclo",
         "clothes": ["male_casualsuit05/male_casualsuit05.mhclo", "shoes05/shoes05.mhclo"]}]


def standing(spec):
    _, rig = make_person(spec)
    root = bpy.data.objects.new(spec["name"] + ".root", None); sc.collection.objects.link(root)
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    T = {}
    for s, g in (("L", 1), ("R", -1)):
        T[s] = empty(f"{rig.name}.h.{s}", (g * 0.24, 0.0, 0.80), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, empty(f"{rig.name}.e.{s}", (g * 0.36, 0.45, 0.95), parent=root), math.radians(-90))
        curl_fingers(rig, s, 0.45, 0.3)
    return rig, root, T


_, CS = make_person(CUST); TS = home.seat(CS, (BO.x, BO.y - 0.80), facing=math.pi, seat_z=0.45)
_, OS = make_person(OFF_); TO = home.seat(OS, (BO.x, BO.y + 0.80), facing=0.0, seat_z=0.45)
for o in TS["root"].children:        # feet further forward so the shins clear the sofa edge
    if "footIK" in o.name:
        o.location.y = -0.60
    elif ".knee." in o.name:
        o.location.y = -1.0
for s_ in ("L", "R"):
    curl_fingers(OS, s_, 0.2, 0.2)
curl_fingers(CS, "L", 0.2, 0.2)
for k, (sp, at) in enumerate(zip(WAIT, BK["seats"][1:])):
    _, r = make_person(sp); home.seat(r, at, facing=math.pi / 2, seat_z=0.45)
CW, CWR, CWT = standing(dict(CUST, name="custw"))
FR, FRR, FRT = standing(FRIEND)
for rig in (CS, OS, CW, FR):
    rig.pose.bones["head"].rotation_mode = "XYZ"
AWAY = (500.0, 500.0, 0.0)


# ---------------- helpers ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def V(*a):
    return Vector(a)


def loc_in(root_loc, rz, p):
    return Matrix.Rotation(-rz, 3, "Z") @ (Vector(p) - Vector(root_loc))


def polyat(pts, u):
    f = min(1.0, max(0.0, u)) * (len(pts) - 1); i = min(int(f), len(pts) - 2)
    return pts[i].lerp(pts[i + 1], f - i)


# name, start (s)
SHOTS = [("ext", 0.0), ("desk", 1.55), ("no", 4.10), ("wait", 5.05), ("tuck", 6.95), ("cash", 9.50), ("screen", 11.75), ("cash2", 14.30), ("extra", 17.0),
         ("face", 19.40), ("low", 21.35), ("cal", 22.80), ("rbi", 24.50), ("push", 26.20), ("back", 28.42), ("shops", 29.95), ("choose", 32.42),
         ("home", 34.80), ("line", 36.90), ("refund", 38.65), ("sign", 40.25), ("circle", 43.15), ("return", 46.60), ("strike", 48.15), ("friend", 50.70), ("dusk", 53.95)]
SHOTS = [(n, round(s * FPS) / FPS) for n, s in SHOTS]      # cuts sit exactly on frames
CUTS = [s for _, s in SHOTS] + [DUR]
AT = dict(SHOTS); AT_RBI = AT["rbi"] - 1e-6
HIDE = V(0, 0, -20)
P_LOAN = BO + V(0.03, -0.17, TOP + 0.0055)
P_POL_O = BO + V(0.33, 0.20, TOP + 0.001)        # policy on the officer's side
P_POL_C = BO + V(0.27, 0.0, TOP + 0.001)       # policy in front of the customer
SEAT_C = V(BO.x, BO.y - 0.80, 0); SEAT_O = V(BO.x, BO.y + 0.80, 0)
LEAN = V(0, 0.11, 0)                               # scoot forward to reach across the desk
FACE_C = BO + V(0, -0.78, 1.22); FACE_O = BO + V(0, 0.78, 1.22)
WZ = TOP + 0.055                                  # wrist height when a hand rests on the desk
PENV = V(0.34, -0.55, 0.76).normalized()          # pen leans back toward the customer's right hand
PENROT = PENV.to_track_quat("Z", "Y").to_euler()
CWAT = V(BX + 0.9, -YF + 1.75, 0.16)


def state(T):
    i = max(k for k, (_, s) in enumerate(SHOTS) if T >= s - 1e-6)
    n, a = SHOTS[i]; b = CUTS[i + 1]; t = T - a; u = t / (b - a)
    e = 0.75 * u + 0.25 * u * u * (3 - 2 * u)
    st = {"fst": 4.0, "world": 1.0, "sun": (48, 200, 5.0, (1.0, 0.96, 0.9)), "loan": P_LOAN, "pol": P_POL_O, "polrz": 0.0, "pen": None, "ring": 0.0, "strike": 0.0,
          "phone": False, "dec": 3.0 if T >= AT_RBI else 0.0, "stk": [HIDE] * 21, "cs": (SEAT_C, math.pi), "cw": (AWAY, 0.0), "fr": (AWAY, 0.0),
          "cL": BO + V(-0.24, -0.30, WZ), "cR": BO + V(0.24, -0.32, WZ), "oL": BO + V(0.24, 0.28, WZ), "oR": BO + V(-0.24, 0.30, WZ),
          "cwL": None, "cwR": None, "frL": None, "frR": None, "hc": 6.0, "ho": 6.0, "hw": 0.0, "hf": 0.0, "bulb": 1.0, "home": False, "os": SEAT_O}
    if n not in ("ext", "shops", "choose", "friend", "dusk"):
        st["world"] = 0.30
    if n == "ext":          # he walks up to the bank: we follow over his shoulder
        st["cw"] = (V(BX + 0.55, -YF + 2.3, 0.16), 0.12)
        st["cam"] = (lerp((BX + 1.7, -1.0, 1.75), (BX + 1.45, -1.9, 1.72), e), (BX + 0.1, -YF, 1.95), 26); st["fst"] = 5.6
    elif n == "desk":       # the officer slides a policy form across to him
        p = lerp(P_POL_O, P_POL_C, ss(0.55, 1.5, t)); st["pol"] = p
        st["oL"] = Vector(p) + V(0.0, 0.21, 0.050) if t < 1.7 else Vector(lerp(P_POL_C + V(0, 0.21, 0.050), st["oL"], ss(1.7, 2.3, t)))
        st["cam"] = (lerp(BO + V(2.35, -2.35, 1.72), BO + V(2.10, -2.10, 1.66), e), BO + V(0.0, 0.08, 0.98), 30); st["fst"] = 4.0
    elif n == "no":         # his hand pushes it back
        p = lerp(P_POL_C, P_POL_C + V(0.02, 0.12, 0), ss(0.12, 0.72, t)); st["pol"] = p; st["cs"] = (SEAT_C + LEAN, math.pi)
        st["cR"] = Vector(p) + V(0.0, -0.19, 0.050)
        st["cam"] = (BO + V(0.95, -0.72, 1.36), BO + V(0.20, 0.0, TOP + 0.03), 34); st["fst"] = 3.2
    elif n == "wait":       # other customers waiting their turn
        y = -3.7 + 0.72 * 2
        st["cam"] = (lerp(BO + V(-1.75, y - 1.9, 1.35), BO + V(-1.85, y - 1.3, 1.32), e), BO + V(-4.0, y + 0.1, 0.98), 28); st["fst"] = 3.2
    elif n == "tuck":       # the officer slips the policy under the loan papers
        L = BO + V(-0.03, 0.12, TOP + 0.0065); st["loan"] = L; st["os"] = SEAT_O
        w = ss(0.35, 1.75, t); p = Vector(lerp(BO + V(0.36, 0.14, TOP + 0.001), BO + V(0.0, 0.125, TOP + 0.001), w)); st["pol"] = p
        st["oL"] = p + V(0.125, 0.16, 0.055); st["oR"] = BO + V(-0.20, 0.27, WZ)
        st["cam"] = (lerp(BO + V(0.42, -0.70, 1.52), BO + V(0.34, -0.60, 1.45), e), BO + V(0.06, 0.12, TOP), 36); st["fst"] = 4.0; st["ho"] = 16
        st["cL"] = BO + V(-0.24, -0.48, WZ); st["cR"] = BO + V(0.24, -0.48, WZ)
    elif n in ("cash", "cash2", "extra", "low"):
        st["world"] = 0.08; st["stk"] = [stk_slot(k) for k in range(15)] + [HIDE] * 6
        if n == "cash":     # 15 stacks land
            for k in range(15):
                v = min(1.0, max(0.0, (t - k * 0.045) / 0.22)); st["stk"][k] = stk_slot(k) + V(0, 0, 0.55 * (1 - v * v)) if v > 0 else HIDE
            st["cam"] = (lerp(CO + V(0.10, -0.92, 0.80), CO + V(0.06, -0.82, 0.76), e), CO + V(-0.02, 0.10, 0.06), 36)
        elif n == "cash2":
            st["cam"] = (lerp(CO + V(-0.62, -0.80, 0.52), CO + V(-0.40, -0.86, 0.55), e), CO + V(-0.02, 0.06, 0.06), 36)
        else:
            for k in range(6):
                t0 = 0.30 + k * 0.26; v = ss(t0, t0 + 0.42, t) if n == "extra" else 1.0
                st["stk"][15 + k] = Vector(lerp(stk_slot(15 + k) + V(0.95, 0, 0), stk_slot(15 + k), v)) if v > 0 else HIDE
            if n == "extra":
                st["cam"] = (lerp(CO + V(0.12, -1.02, 0.86), CO + V(0.08, -1.12, 0.92), e), CO + V(-0.02, 0.0, 0.10), 34)
            else:
                st["cam"] = (lerp(CO + V(0.42, -0.98, 0.36), CO + V(0.28, -0.98, 0.34), e), CO + V(-0.02, -0.12, 0.06), 36)
        st["fst"] = 5.6
    elif n == "screen":     # over the officer's shoulder, typing the loan
        st["oR"] = BO + V(-0.34, 0.40 + 0.008 * math.sin(t * 13), WZ + 0.012 * abs(math.sin(t * 9))); st["oL"] = BO + V(-0.12, 0.44 + 0.008 * math.sin(t * 11), WZ + 0.012 * abs(math.sin(t * 10 + 1)))
        st["cam"] = (lerp(BO + V(-0.02, 1.62, 1.52), BO + V(-0.10, 1.48, 1.48), e), BO + V(-0.42, 0.0, 1.14), 36); st["fst"] = 4.0
    elif n == "face":
        st["cam"] = (lerp(FACE_C + V(0.42, 1.15, 0.03), FACE_C + V(0.36, 1.0, 0.03), e), FACE_C + V(0, 0, -0.05), 50); st["fst"] = 2.4; st["hc"] = lerp(14.0, 2.0, ss(0.5, 1.2, t))
    elif n == "cal":        # the December page comes off
        st["dec"] = max(0.0, t - 0.22); c = BK["cal"]
        st["cam"] = (lerp(c + V(0.28, -1.35, 0.02), c + V(0.22, -1.18, 0.02), e), c, 40); st["fst"] = 4.0
    elif n == "rbi":
        st["cam"] = (BO + V(0.28, -1.35, 1.6), BO + V(0, 1, 1.6), 40)
    elif n == "push":       # his point of view: the officer pushes the form at us, head-on
        p = Vector(lerp(BO + V(0.10, 0.16, TOP + 0.0085), BO + V(0.05, -0.02, TOP + 0.0085), ss(0.25, 1.2, t))); st["pol"] = p
        st["oL"] = p + V(0.02, 0.19, 0.050); st["os"] = SEAT_O - LEAN
        st["cL"] = BO + V(-0.30, -0.55, 0.62); st["cR"] = BO + V(0.30, -0.55, 0.62)
        st["cam"] = (lerp(BO + V(0.06, -0.86, 1.34), BO + V(0.05, -0.76, 1.32), e), BO + V(0.02, 0.45, 1.02), 26); st["fst"] = 4.0; st["cs"] = (AWAY, math.pi)
    elif n == "back":       # side on: he pushes it straight back
        p = Vector(lerp(BO + V(0.05, -0.02, TOP + 0.0085), BO + V(0.08, 0.11, TOP + 0.0085), ss(0.2, 0.95, t))); st["pol"] = p; st["cs"] = (SEAT_C + LEAN, math.pi)
        st["cR"] = p + V(0.02, -0.19, 0.050); st["oL"] = BO + V(0.30, 0.42, WZ)
        st["cam"] = (lerp(BO + V(2.95, -0.25, 1.36), BO + V(2.70, -0.20, 1.33), e), BO + V(0, 0.0, 0.98), 30); st["fst"] = 4.0
    elif n == "shops":      # insurance offices along the road
        x0, x1 = INSX[0] - 5.0, INSX[1] - 1.0
        x = lerp(x0, x1, e); st["cam"] = ((x, -1.6, 1.75), (x + 5.2, YF, 3.0), 26); st["fst"] = 8.0
    elif n == "choose":     # he stands in front of them, looking from one to the other
        cx = (INSX[0] + INSX[1]) / 2
        st["cw"] = (V(cx, 0.6, 0.0), math.pi + lerp(-0.35, 0.35, ss(0.5, 1.7, t)))
        st["cam"] = (lerp((cx + 0.4, -4.2, 1.6), (cx + 0.25, -3.5, 1.6), e), (cx + 0.1, YF, 2.5), 21); st["fst"] = 7.0
    elif n in ("home", "line"):
        st["world"] = 0.10; st["home"] = True; st["cs"] = (V(HS.x, HS.y, 0), math.pi); st["hc"] = 17.0
        c = HS + V(0, 0.40, 0.42)
        st["cL"] = c + V(-0.155, -0.15, -0.14); st["cR"] = c + V(0.155, -0.15, -0.14)
        if n == "home":
            st["cam"] = (lerp(HS + V(1.35, 1.9, 0.95), HS + V(1.15, 1.7, 0.92), e), HS + V(0.0, 0.1, 0.52), 32); st["fst"] = 3.2
        else:
            q = c + Matrix.Rotation(math.radians(48), 3, "X") @ (px(640, INS_Y) + V(0, 0, 0)); nrm = Matrix.Rotation(math.radians(48), 3, "X") @ V(0, 0, 1)
            st["cam"] = (tuple(q + nrm * lerp(0.50, 0.42, e) + V(0.03, 0, 0)), tuple(q), 46); st["fst"] = 5.6
    elif n == "refund":     # the money comes back across the desk
        p = Vector(lerp(BO + V(0.16, 0.18, TOP), BO + V(0.14, -0.04, TOP), ss(0.2, 1.05, t))); st["os"] = SEAT_O - LEAN
        st["stk"] = [p + V(0.003 * ((k * 7) % 3 - 1), (k // 5 - 1) * 0.073, SH_ * (k % 5 + 0.5)) for k in range(15)] + [HIDE] * 6
        st["oL"] = p + V(0.02, 0.17, 0.060); st["cR"] = BO + V(0.22, -0.42, WZ); st["pol"] = HIDE; st["loan"] = BO + V(-0.22, 0.02, TOP + 0.0055)
        st["cam"] = (lerp(BO + V(-0.50, -0.86, 1.40), BO + V(-0.42, -0.78, 1.34), e), BO + V(0.12, 0.08, TOP + 0.02), 36); st["fst"] = 4.0
    elif n in ("sign", "circle", "strike"):
        st["pol"] = HIDE; st["cL"] = P_LOAN + V(-0.20, -0.20, 0.050)
        if n == "sign":     # the pen stops just above the signature box
            tip = P_LOAN + px(760, 1520) + V(0, 0, lerp(0.026, 0.008, ss(0.2, 1.5, t))) + V(0.004 * math.sin(t * 2.1), 0, 0)
            look = P_LOAN + px(780, 1420); cam = (lerp(look + V(-0.20, -0.30, 0.24), look + V(-0.17, -0.27, 0.21), e), tuple(look), 42)
        elif n == "circle":
            w = ss(0.15, 1.55, t) if t < 1.6 else 1.0; st["ring"] = w
            lift = ss(1.6, 2.1, t); tip = P_LOAN + polyat(ring, w) + V(0.13 * lift, -0.13 * lift, 0.04 * lift)
            look = P_LOAN + px(620, 900); cam = (lerp(look + V(0.02, -0.20, 0.40), look + V(0.01, -0.15, 0.34), e), tuple(look), 40)
        else:
            w = ss(0.95, 1.65, t); st["ring"] = 1.0; st["strike"] = w
            lift = ss(1.75, 2.3, t); tip = P_LOAN + polyat(strike, w) + V(0, 0, 0.02 * (1 - ss(0.3, 0.9, t))) + V(0.13 * lift, -0.13 * lift, 0.04 * lift)
            look = P_LOAN + px(660, 930); cam = (lerp(look + V(-0.09, -0.20, 0.36), look + V(-0.07, -0.17, 0.32), e), tuple(look), 40)
        st["pen"] = tip; st["cR"] = tip + PENV * 0.075 + V(0.075, -0.085, 0.015); st["cam"] = cam; st["fst"] = 5.6; st["hc"] = 14
    elif n == "return":     # he hands the unsigned paper back
        p = Vector(lerp(P_LOAN, BO + V(0.06, 0.05, TOP + 0.0055), ss(0.3, 1.1, t))); st["loan"] = p; st["cs"] = (SEAT_C + LEAN, math.pi); st["pol"] = HIDE; st["ring"] = 1.0
        st["cR"] = p + V(0.05, -0.20, 0.050); st["oL"] = BO + V(0.26, 0.36, WZ)
        st["cam"] = (lerp(BO + V(-0.60, 1.45, 1.55), BO + V(-0.52, 1.35, 1.52), e), BO + V(0.05, -0.35, 1.0), 32); st["fst"] = 4.0
    elif n == "friend":     # outside the bank he shows his friend the video
        c = V(BX - 0.6, -YF + 2.0, 0.16)
        st["cw"] = (c + V(-0.42, 0, 0), math.radians(90 + 28)); st["fr"] = (c + V(0.42, 0.05, 0), math.radians(-90 - 28)); st["phone"] = True
        ph = c + V(0.0, 0.30, 1.16); st["ph"] = ph; st["cwL"] = None; st["cwR"] = None
        st["cwL"] = ph + V(-0.15, -0.05, -0.05); st["hw"] = 14; st["hf"] = 16
        st["cam"] = (lerp(c + V(0.7, 2.75, 1.42), c + V(0.4, 2.45, 1.40), e), c + V(0, 0, 1.22), 34); st["fst"] = 4.0
    else:                   # dusk, the bank glows, slow pull back
        st["sun"] = (4, 250, 1.6, (1.0, 0.55, 0.3)); st["world"] = 0.75
        st["cam"] = (lerp((BX + 1.0, -3.0, 1.6), (BX + 2.6, 0.9, 2.1), e), (BX - 0.1, -YF, 2.1), 26); st["fst"] = 5.6
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8); sc.camera = cam
bg = sc.world.node_tree.nodes["Background"]
PEN.rotation_euler = PENROT
HLOAN.location = HS + V(0, 0.40, 0.42); HLOAN.rotation_euler = (math.radians(48), 0, 0)
PHN.rotation_euler = (math.radians(62), 0, 0)
DEC = BK["dec"]; D0 = DEC.location.copy()


def key(o, *paths, f):
    for p in paths:
        o.keyframe_insert(p, frame=f)


t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS; st = state(T)
    cl, lk, lens = st["cam"]; cl = Vector(cl); lk = Vector(lk)
    cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (lk - cl).length; cam.data.dof.aperture_fstop = st["fst"]
    key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    el, az, en, co = st["sun"]
    SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); SUN.data.energy = en; SUN.data.color = co
    key(SUN, "rotation_euler", f=f); key(SUN.data, "energy", "color", f=f)
    bg.inputs[1].default_value = st["world"]; bg.inputs[1].keyframe_insert("default_value", frame=f)
    LOAN.location = st["loan"]; POL.location = st["pol"]; PEN.location = st["pen"] or HIDE; PHN.location = st.get("ph", HIDE)
    for o in (LOAN, POL, PEN, PHN):
        key(o, "location", f=f)
    RING.data.bevel_factor_end = st["ring"]; STRIKE.data.bevel_factor_end = st["strike"]
    RING.hide_render = st["ring"] <= 0; STRIKE.hide_render = st["strike"] <= 0
    for o in (RING, STRIKE):
        key(o.data, "bevel_factor_end", f=f); key(o, "hide_render", f=f)
    dt = st["dec"]
    DEC.location = D0 + V(0.10 * dt, -0.03 - 0.25 * dt, -2.6 * dt * dt) if dt > 0 else D0
    DEC.rotation_euler = (math.pi / 2 - 0.9 * min(dt, 0.8), 0.5 * dt, 0); key(DEC, "location", "rotation_euler", f=f)
    for k, b in enumerate(STK):
        b.location = st["stk"][k]; key(b, "location", f=f)
    (cr, crz), (wr, wrz), (fr, frz) = st["cs"], st["cw"], st["fr"]
    for root, l, rz in ((TS["root"], cr, crz), (CWR, wr, wrz), (FRR, fr, frz)):
        root.location = l; root.rotation_euler = (0, 0, rz); key(root, "location", "rotation_euler", f=f)
    away = cr is AWAY
    TO["root"].location = st["os"]; key(TO["root"], "location", f=f)
    for s in ("L", "R"):
        TS[s].location = loc_in(cr, crz, st["c" + s]) if not away else (0.2, -0.3, 0.6)
        TO[s].location = loc_in(st["os"], 0.0, st["o" + s])
        g = 1 if s == "L" else -1
        CWT[s].location = loc_in(wr, wrz, st["cw" + s]) if st["cw" + s] is not None else (g * 0.24, 0.0, 0.80)
        FRT[s].location = (g * 0.24, 0.0, 0.80)
        for t_ in (TS[s], TO[s], CWT[s], FRT[s]):
            key(t_, "location", f=f)
    for rig, a_ in ((CS, st["hc"]), (OS, st["ho"]), (CW, st["hw"]), (FR, st["hf"])):
        rig.pose.bones["head"].rotation_euler = (math.radians(a_), 0, 0); rig.pose.bones["head"].keyframe_insert("rotation_euler", frame=f)


def _top(o):
    while o.parent:
        o = o.parent
    return o


HEAVY = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE":
        HEAVY.append((o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []))
last = {}
for f in sorted({int(round(c * FPS)) + 1 for c in CUTS[:-1]}):   # one check per shot is enough: people do not travel inside a shot
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40; o.keyframe_insert("hide_render", frame=f)
        for m in subs:
            m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}


def fcurves():
    for ow in list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None] + [sc.world.node_tree]:
        ad = getattr(ow, "animation_data", None)
        if ad and ad.action:
            for la in ad.action.layers:
                for sp in la.strips:
                    for cb in sp.channelbags:
                        yield from cb.fcurves


for fc in fcurves():
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cut_frames or "render" in fc.data_path else "LINEAR"
print("baked in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
S.haze(color=(0.80, 0.81, 0.80), amount=0.30)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "ins17"); os.makedirs(OUT, exist_ok=True)
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
which = args[0] if args else "mid"
R0, R1 = int(AT["rbi"] * FPS) + 3, int(AT["push"] * FPS) - 2       # covered by the RBI photo
if which.startswith("all"):
    frames = [f for f in range(1, N + 1) if not R0 <= f <= R1]
    if ":" in which:
        k, m = map(int, which[4:].split("/")); L = len(frames); frames = frames[L * k // m:L * (k + 1) // m]
elif which.startswith("mid"):
    frames = [int((a + (b - a) * 0.6) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:]) if n != "rbi"]
    if ":" in which:
        k, m = map(int, which[4:].split("/")); frames = frames[k::m]
elif which == "keys":
    frames = [f for a, b in zip(CUTS[:-1], CUTS[1:]) for f in (int(round(a * FPS)) + 1, int((a + b) / 2 * FPS) + 1, int(round(b * FPS)))]
else:
    frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p):
        continue
    sc.frame_set(f); sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
