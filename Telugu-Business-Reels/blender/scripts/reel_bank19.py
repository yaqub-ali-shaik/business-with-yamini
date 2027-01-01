"""Reel 19 "Forgotten bank money" (53.04 s, audio/bankmoney/r19.wav). Rapido/IPL/loan 3D look: home + tin trunk, cash vault, bank branch, street.
Gold numbers: numbers3d.py r19. RBI photo: photo_shots.py r19. No captions, music or SFX.
Usage: blender -b --python reel_bank19.py -- [mid | mid:0/2 | all | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street, home, auction
import bank_set as BS
import props_bank19 as P19
from people import make_person, add_ik, empty, curl_fingers
from props import img_mat, quad, UI
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; DUR = 53.04; N = int(round(DUR * FPS))
t_build = time.time(); S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=200, energy=5.0)


def V(*a):
    return Vector(a)


# ---------------- sets ----------------
street.OPEN = True
street.build_street(-60, 80, seed=11, special={(-1, 1.0): ("APEX  BANK   •   ATM", (0.03, 0.22, 0.55), (1, 1, 1))})
for o_ in [o for o in bpy.data.objects if o.name.startswith("signph")]: bpy.data.objects.remove(o_, do_unlink=True)      # random phone numbers on shop signs could be real people
BX = [o.location.x for o in bpy.data.objects if o.type == "FONT" and "BANK" in o.data.body][0]
YF = street.ROAD_W + street.PATH_W
quad("bankfront", 4.0, 2.9, img_mat("emi3_bank", os.path.join(UI, "emi3_bank.png"), rough=0.08, emit=0.55), None, (BX, -YF + 0.03, 1.61), (math.pi / 2, 0, math.pi))
lamp = auction.light("bankglow", "AREA", (BX, -YF + 1.5, 3.9), 130, size=2.6, col=(1.0, 0.86, 0.66)); S.aim(lamp, (BX, -YF + 0.6, 1.5))
BK = BS.bank((1000.0, 0.0)); BO = BK["O"]; TOP = BS.TOP
for o in list(bpy.data.objects):                       # two customers: slide the one chair to the son, add one for the mother
    if o.name.startswith("cus.chair") and o.type == "EMPTY":
        o.location.x = 0.42
BS.chair("mum.chair", (-0.30, -0.86, 0), math.pi, (0.02, 0.09, 0.34), BK["root"])
HM = home.living_room(origin=(2000.0, 0.0), tv_images=("tv_off", "tv_match")); HR = HM["root"]; HO = V(2000, 0, 0)
for o in HR.children:                                  # coffee table closer to the sofa; cup out of the way
    if o.name.startswith(("coffee_top", "leg")):
        o.location.y -= 0.20
    elif o.name.startswith("cup"):
        o.location = (0.44, 0.10, 0.465)
tl = auction.light("trunklight", "AREA", (0.35, -0.75, 1.75), 26, size=0.6, col=(1.0, 0.90, 0.76), parent=HR); tl.rotation_euler = V(-0.35, 0.65, -1.2).to_track_quat("-Z", "Y").to_euler()
warm = auction.light("homewarm", "AREA", (0.9, 1.4, 2.6), 95, size=1.2, col=(1.0, 0.82, 0.62), parent=HR); warm.rotation_euler = (V(-0.9, -2.4, -1.4)).to_track_quat("-Z", "Y").to_euler()
auction.desk((3000.0, 0.0)); CO = V(3000.0, 0, 0.775)
VT = P19.vault((5000.0, 0.0)); VO = VT["O"]

# ---------------- props ----------------
TT = V(0.0, -0.09, 0.42)                                # trunk on the coffee table (home coordinates)
TR, LID, CLOTH = P19.trunk("trunk", HR, TT)
PB_MAIN = P19.passbook("pb.main", "cover_a", TR, (-0.13, -0.01, CLOTH), 0.10)
PB_B = P19.passbook("pb.b", "cover_b", TR, (0.10, 0.05, 0.083), -0.35); PB_C = P19.passbook("pb.c", "cover_c", TR, (0.19, -0.07, 0.083), 0.22)
SNAP = quad("snap", 0.09, 0.112, img_mat("m_father", P19.ui("father"), rough=0.35), TR, (0.055, -0.09, 0.0835), (0, 0, -0.18))
PHOTO = P19.photo_frame("dadphoto", HR, (-0.24, -2.475, 1.78)); YEARS = list(range(2016, 2037)); CAL = P19.year_calendar(HR, (0.26, -2.48, 1.76), YEARS)
CAL0 = {y: o.location.copy() for y, o in CAL.items()}
OPENB = BS.sheet("b19open", P19.ui("open"), w=0.21, h=0.15, thick=0.004); OPENB.location = CO + V(0, 0, 0.002)
CARD = BS.sheet("b19pan", P19.ui("pan"), w=0.0856, h=0.054, thick=0.001)
DCASH = [auction.brick(f"dc{i}", (0, 0, 0)) for i in range(3)]
for b in DCASH:
    quad(b.name + ".n", 0.158, 0.068, img_mat("m_note", P19.ui("note"), rough=0.8), b, (0, 0, 0.0174), (0, 0, 0))
PAPER = BS.sheet("claim", os.path.join(UI, "ins_policy.png")); PAPER.location = (0, 0, -20)      # not shown
PBK = P19.passbook("pb.desk", "cover_a", None, (0, 0, -20))

# ---------------- people ----------------
SON = {"name": "son", "age": 0.5, "height": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short02_black/short02_black.mhclo",
       "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 3000}}
MOM = {"name": "mom", "gender": 0.0, "age": 0.88, "weight": 0.66, "skin": "indian_female_mid/indian_female_mid.mhmat", "hair": "long01_black/long01_black.mhclo",
       "clothes": ["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"]}
OFF_ = {"name": "officer", "age": 0.66, "weight": 0.55, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
        "clothes": ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]}
AGENT = {"name": "agent", "age": 0.7, "weight": 0.72, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2}, "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short04_black/short04_black.mhclo",
         "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes01/shoes01.mhclo"], "face": {"head-fat-incr": 0.35}, "moustache": {"count": 6500}}
GUARD = {"name": "guard", "age": 0.7, "weight": 0.55, "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short02_black/short02_black.mhclo", "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes01/shoes01.mhclo"], "moustache": {"count": 4000}}


def maroon(rig):
    """plain maroon top: hides the logo of the free T-shirt model"""
    for ob in [c for c in bpy.data.objects if c.parent == rig and "casualsuit01" in c.name.lower()]:
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "NORMAL_MAP":
                    nd.inputs["Strength"].default_value = 0.0
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower():
                    nd.image = bpy.data.images.load(os.path.join(UI, "bill16_mom.png"), check_existing=True)


def grey_hair(rig, k=0.24):
    """streak of grey for the mother: mixes the hair colour toward grey"""
    for ob in [c for c in bpy.data.objects if c.parent == rig and "long01" in c.name.lower()]:
        for m in ob.data.materials:
            nt = m.node_tree
            for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                i = b.inputs["Base Color"]; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs["Factor"].default_value = k; x.inputs["B"].default_value = (0.23, 0.22, 0.21, 1)
                if i.links:
                    src = i.links[0].from_socket; nt.links.new(src, x.inputs["A"])
                else:
                    x.inputs["A"].default_value = i.default_value
                nt.links.new(x.outputs["Result"], i); b.inputs["Roughness"].default_value = 0.6


def standing(spec):
    _, rig = make_person(spec); root = bpy.data.objects.new(spec["name"] + ".root", None); sc.collection.objects.link(root)
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0); T = {}
    for s, g in (("L", 1), ("R", -1)):
        T[s] = empty(f"{rig.name}.h.{s}", (g * 0.24, 0.0, 0.80), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, empty(f"{rig.name}.e.{s}", (g * 0.36, 0.45, 0.95), parent=root), math.radians(-90)); curl_fingers(rig, s, 0.45, 0.3)
    return rig, root, T


def seated(spec, at, facing):
    _, rig = make_person(spec); T = home.seat(rig, at, facing=facing, seat_z=0.45)
    for o in T["root"].children:
        if "footIK" in o.name:
            o.location.y = -0.60
        elif ".knee." in o.name:
            o.location.y = -1.0
    return rig, T


SEAT_S = HO + V(0.02, -1.15, 0); SEAT_M = HO + V(-0.62, -0.98, 0.025)
SO, TS = seated(SON, SEAT_S, math.pi); MO, TM = seated(MOM, SEAT_M, math.pi); maroon(MO); grey_hair(MO)
OS, TO = seated(OFF_, (BO.x, BO.y + 0.80), 0.0)
SW, SWR, SWT = standing(dict(SON, name="sonw")); MW, MWR, MWT = standing(dict(MOM, name="momw")); maroon(MW); grey_hair(MW)
AG, AGR, AGT = standing(AGENT); GD, GDR, GDT = standing(GUARD); GDR.location = VO + V(0.15, 9.5, 0); GDR.rotation_euler = (0, 0, 0.1)
for s_ in "LR":
    curl_fingers(OS, s_, 0.2, 0.2)
curl_fingers(SO, "L", 0.25, 0.2); curl_fingers(AG, "R", 0.08, 0.05)
for rig in (SO, MO, OS, SW, MW, AG):
    rig.pose.bones["head"].rotation_mode = "XYZ"
AG.pose.bones["wrist.R"].rotation_mode = "XYZ"; AG.pose.bones["wrist.R"].rotation_euler = (0, math.radians(float(os.environ.get("PALM", "110"))), 0)
for j_ in (1, 2, 3):                                     # thumb rests on the phone's edge, not across the screen
    SO.pose.bones[f"finger1-{j_}.R"].rotation_euler = (0, 0, math.radians(45))
LAP = {s: tuple(TS[s].location) for s in "LR"}; UP = (-0.05, -0.34, 0.96); EYE = (0, -0.02, 1.22)
PH, SCR = home.hold_phone(SO, TS["R"], UP, EYE, TS["root"], P19.ui("site"), name="sonphone", emit=1.3)
PH.matrix_world = Matrix.Translation((PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized() * 0.019) @ PH.matrix_world      # clear of the thumb
SCRN = {"site": SCR}
for n in ("s0", "s1", "s2", "s3", "s4", "s5", "s6", "c0", "c1", "c2"):
    SCRN[n] = quad("scr." + n, 0.069, 0.15, img_mat("scr_" + n, P19.ui(n), rough=0.08, emit=1.3), PH, (0, 0, 0.0047), (0, 0, 0))
for o in SCRN.values():                                 # screens glow by themselves; no grey reflections
    b = o.data.materials[0].node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links):
        o.data.materials[0].node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0.0
bpy.context.view_layer.update()
PM = PH.matrix_world.copy(); PC = PM.translation.copy(); PN = (PM.to_3x3() @ V(0, 0, 1)).normalized(); PU = (PM.to_3x3() @ V(0, 1, 0)).normalized()
TS["R"].location = LAP["R"]


# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u if isinstance(a, (int, float)) else tuple(lerp(x, y, u) for x, y in zip(a, b))


def loc_in(root, rz, p):
    return Matrix.Rotation(-rz, 3, "Z") @ (Vector(p) - Vector(root))


SHOTS = [("open", 0.0), ("who", 2.62), ("years", 4.00), ("leaves", 6.58), ("rbi", 7.34), ("fund", 8.48), ("hall", 9.52), ("unseen", 13.44), ("good", 17.0), ("door", 18.56),
         ("photo", 20.18), ("family", 22.18), ("nolast", 23.86), ("pick", 25.58), ("site", 27.28), ("free", 29.86), ("name", 31.32), ("card", 33.92), ("search", 35.70),
         ("branch", 37.78), ("desk", 38.78), ("agent", 39.84), ("fee", 41.42), ("refuse", 43.86), ("books", 44.86), ("chat", 47.60), ("end", 49.90)]
SHOTS = [(n, round(s * FPS) / FPS) for n, s in SHOTS]; CUTS = [s for _, s in SHOTS] + [DUR]; AT = dict(SHOTS)
AWAY = V(500, 500, 0); HID = V(0, 0, -20)
WZ = TOP + 0.055; FC = V(BX - 0.5, -YF + 2.0, 0.16)
HOMES = ("open", "who", "years", "unseen", "photo", "nolast", "pick", "site", "free", "name", "search", "books", "chat", "end")


def state(T):
    i = max(k for k, (_, s) in enumerate(SHOTS) if T >= s - 1e-6); n, a = SHOTS[i]; b = CUTS[i + 1]; t = T - a; u = t / (b - a); e = 0.75 * u + 0.25 * u * u * (3 - 2 * u)
    st = dict(n=n, fst=4.0, world=0.12, sun=(48, 200, 5.0, (1.0, 0.96, 0.9)), lid=-1.85, scr=None, pg=(None, 0.0, 1.0), son=(SEAT_S, math.pi), mom=(SEAT_M, math.pi), sL=None, sR=None, mL=None, mR=None,
              sw=(AWAY, 0.0), mw=(AWAY, 0.0), ag=(AWAY, 0.0), swR=None, agR=None, hs=4.0, hm=4.0, ho=6.0, hsw=0.0, hag=0.0, hsz=0.0, door=-1.95, wheel=0.0, drop=9.0, tv="tv_off", trunk=TT, trz=0.0,
              oL=BO + V(0.24, 0.28, WZ), oR=BO + V(-0.24, 0.30, WZ), pbk=(HID, 0.0), pbmain=0.0, dc=[HID] * 3, card=HID, openb=CO + V(0, 0, 0.002))
    H = lambda x, y, z: tuple(HO + V(x, y, z))
    if n == "open":            # he lifts the lid of the old trunk: his father's passbook
        w = ss(0.0, 1.15, t); st["lid"] = lerp(-0.10, -1.85, w)
        k = min(w, 0.20) / 0.20; edge = HO + TT + V(0.12, 0.19, 0.20) + Matrix.Rotation(lerp(-0.10, -0.45, k), 3, "X") @ V(0, -0.40, 0.02)
        st["sR"] = lerp(tuple(edge + V(0, -0.07, 0.045)), H(0.24, -0.62, 0.62), ss(0.45, 1.0, t)); st["son"] = (SEAT_S + V(0, 0.12, 0), math.pi); st["hs"] = 20
        k2 = ss(0.7, 2.5, t); st["cam"] = (lerp(H(0.50, -0.86, 1.42), H(0.02, -0.52, 1.10), k2), lerp(H(0.0, -0.10, 0.60), H(-0.08, -0.09, 0.54), k2), 34)
    elif n == "who":           # he looks at it; his father's photo is behind him
        st["cam"] = (lerp(H(-0.42, 0.62, 1.36), H(-0.38, 0.46, 1.36), e), H(-0.09, -1.3, 1.34), 40); st["fst"] = 5.6; st["hs"] = lerp(18.0, 3.0, ss(0.2, 0.9, t)); st["mom"] = (AWAY, 0)
    elif n == "years":         # ten years come off the wall
        st["pg"] = (2016, 0.10, 0.195); d = 0.5 + 0.5 * math.cos(t * 5.2); st["son"] = st["mom"] = (AWAY, 0)
        st["cam"] = (lerp(H(0.03, -0.30, 1.70), H(0.03, -0.52, 1.72), e), H(0.02, -2.5, 1.86), 38); st["fst"] = 8.0; st["world"] = 0.08 + 0.20 * d
    elif n == "leaves":        # the money slides off the passbook
        v = ss(0.10, 1.0, t); st["dc"] = [CO + V(-0.052 + 0.45 * v * (1 + 0.1 * k), -0.005 + 0.004 * k, 0.0045 + 0.034 * (k + 0.5)) for k in range(3)]
        st["cam"] = (lerp(CO + V(-0.02, -0.33, 0.33), CO + V(0.02, -0.32, 0.32), e), CO + V(0.01, 0.0, 0.02), 40); st["fst"] = 5.6; st["world"] = 0.08
    elif n == "rbi":
        st["cam"] = (tuple(CO + V(0.05, -0.4, 0.4)), tuple(CO), 40)
    elif n == "fund":          # it lands in the fund's strong room
        st["drop"] = t; st["cam"] = (lerp(VO + V(0.25, 0.75, 2.12), VO + V(0.32, 0.95, 2.05), e), VO + V(1.35, 2.7, 1.42), 32); st["world"] = 0.05
    elif n == "hall":          # ... and there are rows and rows of it
        st["cam"] = (lerp(VO + V(0.05, 6.2, 1.75), VO + V(-0.10, 0.65, 2.95), ss(-0.6, 3.9, t)), lerp(VO + V(0.05, 14.0, 1.6), VO + V(0.0, 13.0, 1.1), e), 24); st["fst"] = 11; st["world"] = 0.05
    elif n == "unseen":        # the family watches TV; the trunk sits shut, forgotten, right beside them
        st["trunk"] = V(1.12, 0.62, 0.012); st["trz"] = math.radians(160); st["lid"] = 0.0; st["tv"] = "tv_match"
        st["cam"] = (lerp(H(1.85, 2.35, 1.02), H(1.70, 2.20, 0.96), e), H(0.52, 0.0, 0.62), 27); st["fst"] = 8.0; st["hs"] = st["hm"] = 2.0
    elif n == "good":          # morning: mother and son reach the bank
        st["world"] = 1.0; st["sw"] = (V(BX + 0.32, -YF + 2.9, 0.16), 0.08); st["mw"] = (V(BX - 0.40, -YF + 2.8, 0.16), -0.08); st["sun"] = (48, 20, 4.6, (1.0, 0.96, 0.9))
        st["cam"] = (lerp((BX - 0.50, -YF + 0.55, 1.62), (BX - 0.30, -YF + 0.80, 1.62), e), (BX - 0.03, -YF + 2.9, 1.52), 30); st["fst"] = 4.0
    elif n == "door":          # the strong-room door shuts: the money is safe
        v = ss(0.0, 0.95, t); st["door"] = lerp(-1.35, 0.0, v); st["wheel"] = 2.4 * ss(0.8, 1.6, t); st["world"] = 0.10
        st["cam"] = (lerp(VO + V(-0.9, -6.6, 1.75), VO + V(-0.7, -5.9, 1.72), e), VO + V(0.05, 0, 1.72), 30); st["fst"] = 8.0
    elif n == "photo":         # the father's garlanded photo
        st["cam"] = (lerp(H(0.10, -1.25, 1.74), H(-0.02, -1.42, 1.76), e), H(-0.24, -2.48, 1.775), 44); st["fst"] = 5.6; st["son"] = st["mom"] = (AWAY, 0)
    elif n == "family":        # his family sits at the bank with his passbook
        st["son"] = (BO + V(0.42, -0.74, 0), math.pi); st["mom"] = (BO + V(-0.30, -0.80, 0), math.pi)
        p = lerp(BO + V(0.34, -0.10, TOP), BO + V(0.16, 0.13, TOP), ss(0.25, 1.05, t)); st["pbk"] = (V(*p), 0.15); st["sR"] = V(*p) + V(0.03, -0.165, 0.055) if t < 1.15 else lerp(tuple(V(*p) + V(0.03, -0.165, 0.055)), tuple(BO + V(0.55, -0.30, WZ)), ss(1.15, 1.6, t))
        st["sL"] = BO + V(0.22, -0.34, WZ); st["cam"] = (lerp(BO + V(2.25, -1.85, 1.72), BO + V(2.02, -1.68, 1.66), e), BO + V(0.02, -0.08, 1.0), 28); st["world"] = 0.30
    elif n == "nolast":        # the years keep going; nothing expires
        st["pg"] = (2026, 0.05, 0.150); st["son"] = st["mom"] = (AWAY, 0)
        st["cam"] = (lerp(H(0.52, -0.95, 1.62), H(0.44, -1.12, 1.66), e), H(0.20, -2.48, 1.76), 42); st["fst"] = 5.6
    elif n == "pick":          # how to check: he takes out his phone
        st["scr"] = "site"; st["sR"] = tuple(TS["root_m"] @ V(*lerp(LAP["R"], UP, ss(0.15, 1.05, t)))); st["hs"] = lerp(4.0, 14.0, ss(0.5, 1.1, t))
        st["cam"] = (lerp(H(0.62, 0.55, 1.22), H(0.52, 0.42, 1.20), e), H(-0.10, -1.15, 1.02), 34); st["fst"] = 4.0; st["hm"] = 6.0
    elif n in ("site", "name", "search", "chat", "free"):
        st["sR"] = tuple(TS["root_m"] @ V(*UP)); st["hs"] = 14.0
        if n == "site":        # the real website
            st["scr"] = "site"; st["cam"] = (tuple(PC + PN * lerp(0.32, 0.295, e) + PU * 0.035), tuple(PC + PU * 0.012), 58); st["fst"] = 11
        elif n == "free":      # mother and son look at it together
            st["scr"] = "s0"; st["mom"] = (SEAT_M + V(0.12, 0.02, 0), math.pi - 0.35); st["hm"] = 12.0; st["cam"] = (lerp(H(-0.18, 0.85, 1.36), H(-0.20, 0.72, 1.34), e), H(-0.28, -1.15, 1.22), 34); st["fst"] = 4.0
        elif n == "name":      # father's name, then the bank
            st["scr"] = "s0" if T < 31.75 else "s1" if T < 32.10 else "s2" if T < 33.05 else "s3"
            st["cam"] = (tuple(PC + PN * lerp(0.30, 0.28, e) + PU * 0.02 + V(-0.05, 0, 0)), tuple(PC + PU * 0.012), 58); st["fst"] = 11
        elif n == "search":    # search ... account found
            st["scr"] = "s4" if T < 36.05 else "s5" if T < 36.40 else "s6" if T >= 36.62 else "s4"
            st["cam"] = (tuple(PC + PN * lerp(0.36, 0.29, e) + PU * 0.03 + V(0.03, 0, 0)), tuple(PC + PU * lerp(0.0, 0.028, e)), 58); st["fst"] = 11
        else:                  # the family group
            st["scr"] = "c0" if T < 48.45 else "c1" if T < 49.20 else "c2"
            st["cam"] = (tuple(PC + PN * lerp(0.34, 0.31, e) + PU * 0.03 + V(-0.02, 0, 0)), tuple(PC + PU * 0.004), 58); st["fst"] = 11
    elif n == "card":          # his PAN card / date of birth beside the passbook
        st["pbk"] = (CO + V(-0.075, 0.03, 0), 0.12); st["openb"] = HID; st["card"] = CO + V(*lerp((0.30, -0.01, 0.0012), (0.040, -0.012, 0.0012), ss(0.0, 0.40, t)))
        st["cam"] = (lerp(CO + V(0.005, -0.21, 0.27), CO + V(0.018, -0.17, 0.22), e), CO + V(0.008, 0.004, 0), 38); st["fst"] = 8.0; st["world"] = 0.10
    elif n == "branch":        # that bank's branch
        st["world"] = 1.0; st["cam"] = (lerp((BX - 2.6, -0.8, 1.5), (BX - 2.1, -1.3, 1.55), e), (BX - 0.1, -YF, 2.1), 26); st["fst"] = 5.6
        st["sw"] = (V(BX + 0.30, -YF + 1.25, 0.16), 0.05); st["mw"] = (V(BX - 0.42, -YF + 1.35, 0.16), -0.05)
    elif n == "desk":          # the officer hands the money over
        st["son"] = (BO + V(0.42, -0.74, 0), math.pi); st["mom"] = (BO + V(-0.30, -0.80, 0), math.pi); st["world"] = 0.30
        p = V(*lerp(BO + V(0.20, 0.17, TOP), BO + V(0.24, -0.06, TOP), ss(0.05, 0.75, t))); st["dc"] = [p + V(0.002 * (k % 2), 0, 0.034 * (k + 0.5)) for k in range(3)]
        st["oL"] = p + V(0.02, 0.15, 0.135); st["sR"] = BO + V(0.52, -0.33, WZ); st["sL"] = BO + V(0.20, -0.36, WZ)
        st["cam"] = (lerp(BO + V(1.60, -0.95, 1.55), BO + V(1.48, -0.90, 1.50), e), BO + V(0.14, 0.12, 0.92), 32)
    elif n in ("agent", "fee", "refuse"):      # a stranger outside the bank offers to "get the money"
        st["world"] = 1.15; st["sun"] = (26, 196, 4.6, (1.0, 0.90, 0.76))
        A = FC + V(0.50, 0.05, 0); B = FC + V(-0.42, 0, 0); st["ag"] = (A, math.radians(-90 - 14)); st["sw"] = (B, math.radians(90 + 14))
        palm = FC + V(0.10, 0.16, 1.10)
        if n == "agent":
            st["cam"] = (lerp(FC + V(0.55, 4.3, 1.45), FC + V(0.30, 3.6, 1.42), e), FC + V(0.03, 0, 1.12), 32)
        elif n == "fee":       # he holds out his hand for a fee
            st["agR"] = lerp(tuple(A + V(0.0, 0.24, 0.80)), tuple(palm), ss(0.95, 1.65, t)); st["cam"] = (lerp(FC + V(-0.98, 0.98, 1.62), FC + V(-0.86, 0.88, 1.58), e), FC + V(0.42, 0.02, 1.30), 40); st["fst"] = 4.0
        else:                  # the son turns away
            r = ss(0.05, 0.75, t); st["agR"] = tuple(palm); st["sw"] = (B, math.radians(104 + 95 * r)); st["cam"] = (lerp(FC + V(-0.10, 2.35, 1.50), FC + V(-0.20, 2.2, 1.50), e), FC + V(-0.10, 0, 1.36), 36); st["fst"] = 4.0
    elif n == "books":         # today: look through the old passbooks
        st["son"] = (SEAT_S + V(-0.20, 0.40, 0), math.pi); m = ss(0.55, 1.55, t); st["pbmain"] = m; st["hs"] = 22
        q = HO + TT + V(-0.13 - 0.02 * m, -0.01 - 0.02 * m, CLOTH + 0.006 + 0.075 * m); st["sR"] = tuple(q + V(0.030, -0.095, 0.046)) if t > 0.45 else lerp(H(0.10, -0.55, 0.78), tuple(q + V(0.030, -0.095, 0.046)), ss(0.0, 0.45, t))
        st["cam"] = (lerp(H(-0.42, -0.52, 1.18), H(-0.32, -0.46, 1.08), e), H(-0.03, -0.09, 0.53), 36); st["fst"] = 5.6
    else:                      # home: mother, son, his trunk and his photo
        st["cam"] = (lerp(H(-0.18, 1.05, 1.42), H(-0.05, 1.95, 1.52), e), lerp(H(-0.24, -1.2, 1.22), H(-0.18, -1.2, 1.20), e), 30); st["fst"] = 8.0; st["scr"] = "c2"; st["sR"] = tuple(TS["root_m"] @ V(*UP)); st["hs"] = lerp(12.0, 2.0, ss(1.2, 2.2, t))
        st["mom"] = (SEAT_M, math.pi - 0.18); st["hm"] = 6.0; st["lid"] = 0.0; st["pbk"] = (HO + TT + V(0.02, 0.02, 0.2535), math.pi + 0.12)
    return st


# ---------------- bake ----------------
TS["root_m"] = TS["root"].matrix_world.copy()
cam = S.camera(lens=30, dof=2.8); BGN = sc.world.node_tree.nodes["Background"].inputs[1]


def key(o, *paths, f):
    for p in paths:
        o.keyframe_insert(p, frame=f)


_h = {}


def hide(o, v, f):
    if _h.get(o.name) != v:
        o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v


PHALL = [o for o in PH.children_recursive if o not in SCRN.values()]
DEFH = {"L": (0.215, 0.0, 0.79), "R": (-0.215, 0.0, 0.79)}
t0 = time.time(); PBM0 = PB_MAIN.location.copy()
for f in range(1, N + 1):
    T = (f - 1) / FPS; st = state(T); n = st["n"]
    cl, lk, lens = st["cam"]; cl = Vector(cl); lk = Vector(lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (lk - cl).length; cam.data.dof.aperture_fstop = st["fst"]
    key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    el, az, en, co = st["sun"]; SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); SUN.data.energy = en; SUN.data.color = co
    key(SUN, "rotation_euler", f=f); key(SUN.data, "energy", "color", f=f); BGN.default_value = st["world"]; BGN.keyframe_insert("default_value", frame=f)
    LID.rotation_euler = (st["lid"], 0, 0); key(LID, "rotation_euler", f=f); TR.location = st["trunk"]; TR.rotation_euler = (0, 0, st["trz"]); key(TR, "location", "rotation_euler", f=f)
    m = st["pbmain"]; PB_MAIN.location = PBM0 + V(-0.02 * m, -0.02 * m, 0.075 * m); PB_MAIN.rotation_euler = (0.45 * m, 0, 0.10); key(PB_MAIN, "location", "rotation_euler", f=f)
    for y, o in CAL.items():                    # a page drops when its year is over
        y0, t1, dt_ = st["pg"]; d = max(0.0, (T - AT[n]) - (t1 + (y - y0) * dt_)) if y0 and y0 <= y < y0 + 10 else (9.0 if y < (y0 or 2026) else 0.0)
        d = min(d, 0.9)
        o.location = CAL0[y] + V(0.03 * math.sin(y * 2.1) * d * 6, -0.05 * min(1, d * 12) - 0.35 * d, -4.6 * d * d) if d > 0 else CAL0[y]
        o.rotation_euler = (math.pi / 2 - 1.1 * min(d, 0.8), 0.7 * math.sin(y * 1.7) * min(d, 0.9), 0); key(o, "location", "rotation_euler", f=f); hide(o, d >= 0.9, f)
    for k, b in enumerate(DCASH):
        b.location = st["dc"][k]; key(b, "location", f=f)
    PBK.location, PBK.rotation_euler = st["pbk"][0], (0, 0, st["pbk"][1]); CARD.location = st["card"]; OPENB.location = st["openb"]; CARD.rotation_euler = (0, 0, -0.06)
    for o in (PBK, CARD, OPENB):
        key(o, "location", "rotation_euler", f=f)
    VT["hinge"].rotation_euler = (0, 0, st["door"]); VT["wheel"].rotation_euler = (0, st["wheel"], 0); key(VT["hinge"], "rotation_euler", f=f); key(VT["wheel"], "rotation_euler", f=f)
    for k, (o, slot) in enumerate(VT["drop"]):
        v = min(1.0, max(0.0, (st["drop"] - 0.02 - k * 0.11) / 0.26)); o.location = slot + V(0, 0, 1.5 * (1 - v * v)); key(o, "location", f=f)
    for k, q in HM["tv_screens"].items():
        hide(q, k != st["tv"], f)
    HM["tv_light"].data.energy = 45.0 if st["tv"] == "tv_match" else 0.0; key(HM["tv_light"].data, "energy", f=f)
    for k, q in SCRN.items():
        hide(q, k != st["scr"], f)
    for o in PHALL:
        hide(o, st["scr"] is None, f)
    for (root, (l, rz)) in ((TS["root"], st["son"]), (TM["root"], st["mom"]), (SWR, st["sw"]), (MWR, st["mw"]), (AGR, st["ag"])):
        root.location = l; root.rotation_euler = (0, 0, rz); key(root, "location", "rotation_euler", f=f)
    for s in "LR":
        g = 1 if s == "L" else -1
        TS[s].location = loc_in(*st["son"], st["s" + s]) if st["s" + s] is not None else LAP[s]
        TM[s].location = (g * 0.12, -0.28, 0.61) if n not in ("family", "desk") else (g * 0.13, -0.44, TOP + 0.055)
        TO[s].location = loc_in((BO.x, BO.y + 0.80, 0), 0.0, st["o" + s])
        SWT[s].location = DEFH[s]; MWT[s].location = DEFH[s]
        AGT[s].location = loc_in(*st["ag"], st["agR"]) if (s == "R" and st["agR"] is not None) else DEFH[s]
        for t_ in (TS[s], TM[s], TO[s], SWT[s], MWT[s], AGT[s]):
            key(t_, "location", f=f)
    for rig, a_ in ((SO, st["hs"]), (MO, st["hm"]), (OS, st["ho"]), (SW, st["hsw"]), (AG, st["hag"])):
        rig.pose.bones["head"].rotation_euler = (math.radians(a_), 0, 0); rig.pose.bones["head"].keyframe_insert("rotation_euler", frame=f)


def _top(o):
    while o.parent:
        o = o.parent
    return o


HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE"]
for f in sorted({int(round(c * FPS)) + 1 for c in CUTS[:-1]}):
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40; o.keyframe_insert("hide_render", frame=f)
        for m in subs:
            m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
# only the set the camera is in is drawn: much faster
ZONES = {"street": 0, "bank": 1000, "home": 2000, "table": 3000, "vault": 5000}
ZOF = dict(good="street", branch="street", agent="street", fee="street", refuse="street", family="bank", desk="bank", leaves="table", card="table", rbi="table", fund="vault", hall="vault", door="vault")
sc.frame_set(1); MOV = set(DCASH) | {c for b in DCASH for c in b.children} | {o for r in (PBK, CARD, OPENB, PAPER) for o in [r] + list(r.children_recursive)} | {SUN, cam}
PEOPLE = {o for o, _, _ in HEAVY}
for o in bpy.data.objects:
    if o.type in ("EMPTY", "ARMATURE") or o in MOV or o in PEOPLE or o.name in _h:
        continue
    z = min(ZONES, key=lambda k: abs(ZONES[k] - o.matrix_world.translation.x))
    for n_, c_ in SHOTS:
        hide(o, ZOF.get(n_, "home") != z, int(round(c_ * FPS)) + 1)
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
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False); S.haze(color=(0.80, 0.81, 0.80), amount=0.30)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "bank19"); os.makedirs(OUT, exist_ok=True)
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
which = args[0] if args else "mid"
R0, R1 = int(round(AT["rbi"] * FPS)) + 1, int(round(AT["fund"] * FPS))       # covered by the RBI photo
if which.startswith("all"):
    frames = [f for f in range(1, N + 1) if not R0 <= f <= R1]
elif which.startswith("mid"):
    frames = [int((a + (b - a) * 0.6) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:]) if n != "rbi"]
else:
    frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
if ":" in which and "/" in which:
    k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[k::m] if which.startswith("mid") else frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p):
        continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
