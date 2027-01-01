"""Reel 18 "OTP fraud, money back" (47.4 s, audio/fraud/r18.wav). Same method as reel_ins17.py: full 3D, one lens per shot, hard cuts.
Gold numbers: numbers3d.py r18. RBI photo: photo_shots.py r18.
Blender -b --python reel_fraud18.py -- [mid | mid:0/2 | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
import street, home, auction
import bank_set as BS
from people import make_person, add_ik, empty, curl_fingers
from props import img_mat, quad, UI, phone
from auto import mat_simple, rounded_box, cylinder
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; DUR = 47.4; N = int(round(DUR * FPS)); t_build = time.time()
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=200, energy=5.0)
U = lambda n: os.path.join(UI, n + ".png")
V = lambda *a: Vector(a)

# ---------------- sets ----------------
street.OPEN = True
street.build_street(-40, 50, seed=11, special={(-1, 1.0): ("APEX  BANK   •   ATM", (0.03, 0.22, 0.55), (1, 1, 1))})
BX = [o.location.x for o in bpy.data.objects if o.type == "FONT" and "BANK" in o.data.body][0]
YF = street.ROAD_W + street.PATH_W
quad("bankfront", 4.0, 2.9, img_mat("emi3_bank", U("emi3_bank"), rough=0.08, emit=0.55), None, (BX, -YF + 0.03, 1.61), (math.pi / 2, 0, math.pi))
lamp = auction.light("bankglow", "AREA", (BX, -YF + 1.5, 3.9), 130, size=2.6, col=(1.0, 0.86, 0.66)); S.aim(lamp, (BX, -YF + 0.6, 1.5))
BK = BS.bank((1000.0, 0.0)); BO = BK["O"]; TOP = BS.TOP
MON = [o for o in bpy.data.objects if o.name.startswith("mon.scr")][0]; MON.data.materials[0] = img_mat("fr_mon0", U("fr_mon0"), rough=0.2, emit=0.9)
MONB = quad("mon.block", 0.495, 0.309, img_mat("fr_mon1", U("fr_mon1"), rough=0.2, emit=0.9), MON.parent, (0, 0.0172, 0.30), (math.pi / 2, 0, math.pi))
HM = home.living_room(origin=(2000.0, 0.0), tv_images=("tv_off",)); HM["tv_light"].data.energy = 14
HS = V(*HM["seats"][1]) + V(0, 0.21, 0)        # forward on the sofa: the knees clear the cushion
auction.light("warm", "AREA", (2000.6, 1.5, 2.6), 95, size=1.0, col=(1.0, 0.80, 0.58), look=(2000.0, -1.1, 0.9))
auction.desk((3000.0, 0.0)); CO = V(3000.0, 0, 0.775)


fr = mat_simple("frame", (0.04, 0.03, 0.03), rough=0.4)      # pictures behind the sofa
for k, (x, z, w, h, c) in enumerate(((-0.62, 1.78, 0.50, 0.66, (0.10, 0.22, 0.34)), (0.05, 1.86, 0.62, 0.48, (0.50, 0.33, 0.12)), (0.70, 1.76, 0.42, 0.58, (0.30, 0.10, 0.09)))):
    S.box(f"pf{k}", (w, 0.03, h), fr, (2000 + x, -2.48, z)); S.box(f"pm{k}", (w - 0.05, 0.02, h - 0.05), mat_simple("mount", (0.80, 0.77, 0.70), rough=0.8), (2000 + x, -2.468, z)); S.box(f"pa{k}", (w - 0.17, 0.02, h - 0.17), mat_simple(f"part{k}", c, rough=0.7), (2000 + x, -2.462, z))


def helpline(o):
    """1930 cyber helpline room: the operator sits at o + (0, .8), faces -Y."""
    r = bpy.data.objects.new("helpline", None); sc.collection.objects.link(r); r.location = o
    def B(n, s, m, l):
        b = S.box(n, s, m, l); b.parent = r; return b
    wall = mat_simple("hl_wall", (0.05, 0.12, 0.22), rough=0.8); wh = mat_simple("hl_white", (0.8, 0.82, 0.85), rough=0.4); blk = mat_simple("mon_black", (0.015, 0.015, 0.018), rough=0.35)
    B("hf", (9, 8, 0.05), S.pbr("square_tiles_03", scale=0.8, tint=(0.6, 0.66, 0.75), rough_mult=0.6), (0, 0, -0.025)); B("hb", (9, 0.1, 3), wall, (0, 3.2, 1.5)); B("hc", (9, 8, 0.05), wh, (0, 0, 3.02))
    for sx in (-1, 1): B("hs", (0.1, 8, 3), wall, (sx * 4.5, 0, 1.5))
    tx = mat_simple("hl_txt", (1, 1, 1), emit=(1, 1, 1), emit_strength=1.2)
    street.text_obj("hl1930", "1930", 0.85, tx, (0, 3.13, 2.18), (math.pi / 2, 0, 0), parent=r, extrude=0.02)
    street.text_obj("hlsub", "CYBER CRIME HELPLINE", 0.17, tx, (0, 3.13, 1.62), (math.pi / 2, 0, 0), parent=r, extrude=0.01)
    wood = S.pbr("fine_grained_wood", scale=0.7, tint=(0.8, 0.72, 0.62)); tube = mat_simple("bank_tube", (1, 1, 1), emit=(1.0, 0.98, 0.94), emit_strength=5.0)
    for k, (x, y) in enumerate(((0, 0), (-2.0, 2.0), (2.0, 2.0))):
        rounded_box("hd", (1.5, 0.75, 0.04), 0.008, [wood], r, loc=(x, y, TOP - 0.02)); B("hp", (1.4, 0.03, 0.62), wh, (x, y - 0.3, 0.42))
        mx = x - 0.45; rounded_box("hm", (0.50, 0.03, 0.31), 0.01, [blk], r, loc=(mx, y - 0.02, TOP + 0.29), rot=(0, 0, 0.35)); cylinder("hn", 0.018, 0.15, [blk], r, loc=(mx, y, TOP + 0.08)); rounded_box("hfo", (0.2, 0.15, 0.012), 0.004, [blk], r, loc=(mx, y, TOP + 0.006))
        rounded_box("hk", (0.38, 0.13, 0.016), 0.005, [blk], r, loc=(x - 0.1, y + 0.2, TOP + 0.008))
        BS.chair(f"hl{k}.ch", (x, y + 0.86, 0), 0, (0.03, 0.03, 0.035), r)
    for x in (-1.6, 1.6):
        for y in (-0.8, 1.8): B("ht", (1.2, 0.3, 0.02), tube, (x, y, 2.98))
    auction.light("hl_a", "AREA", (0.9, -1.6, 2.6), 130, size=1.6, col=(1.0, 0.96, 0.9), look=(0, 0.8, 1.0), parent=r); auction.light("hl_b", "AREA", (0, 1.9, 2.9), 90, size=2.0, col=(0.85, 0.92, 1.0), parent=r)
HO = V(4000.0, 0, 0); helpline(HO)

# ---------------- props ----------------
CLAIM = BS.sheet("claim", U("fr_claim")); CLAIM50 = BS.sheet("claim50", U("fr_claim50")); C1 = BS.sheet("c1", U("fr_c1")); C2 = BS.sheet("c2", U("fr_c2")); PEN = BS.pen("pen")
def px(x, y): return V((x / 1240 - 0.5) * 0.21, (0.5 - y / 1754) * 0.297, 0.0012)
grn = mat_simple("ink_green", (0.01, 0.30, 0.06), rough=0.6)
tick = [px(760, 1250), px(860, 1370), px(1120, 1010)]
tick = [tick[0].lerp(tick[1], i / 6) for i in range(6)] + [tick[1].lerp(tick[2], i / 12) for i in range(13)]
TK = []
for c in (C1, C2):
    k = BS.ink("tick", tick, r=0.0028); k.data.materials.clear(); k.data.materials.append(grn); k.parent = c; TK.append(k)
redm = mat_simple("stamp_red", (0.55, 0.01, 0.01), rough=0.7)
MARK = bpy.data.objects.new("mark", None); sc.collection.objects.link(MARK); MARK.parent = CLAIM; MARK.location = px(620, 1160); MARK.rotation_euler = (0, 0, 0.16)
street.text_obj("mk1", "ONLY ONCE", 0.027, redm, (0, 0, 0.0004), (0, 0, 0), parent=MARK, extrude=0.0002)
for s_, l_ in (((0.168, 0.003, 0.0004), (0, 0.025, 0.0003)), ((0.168, 0.003, 0.0004), (0, -0.025, 0.0003)), ((0.003, 0.05, 0.0004), (-0.084, 0, 0.0003)), ((0.003, 0.05, 0.0004), (0.084, 0, 0.0003))):
    b = S.box("mkb", s_, redm, l_); b.parent = MARK
STAMP = bpy.data.objects.new("stamp", None); sc.collection.objects.link(STAMP); STAMP.rotation_euler = (0, 0, 0.16)
wd = mat_simple("stamp_wood", (0.22, 0.09, 0.03), rough=0.3, coat=0.6)
rounded_box("st.base", (0.176, 0.058, 0.022), 0.004, [wd], STAMP, loc=(0, 0, 0.013)); cylinder("st.neck", 0.011, 0.05, [wd], STAMP, loc=(0, 0, 0.048)); cylinder("st.knob", 0.019, 0.035, [wd], STAMP, loc=(0, 0, 0.088))
SW, SD, SH_ = 0.16, 0.07, 0.022
STK = []; redb = mat_simple("band_red", (0.55, 0.03, 0.03), rough=0.7)
for i in range(58):
    b = auction.brick(f"stk{i}", (0, 0, 0)); b.scale = (1, 1, SH_ / auction.BRICK[2]); STK.append(b)
    if i >= 50:
        for c in b.children: c.data.materials[0] = redb
def slot(i, lv=0):
    r, c = divmod(i, 2); return CO + V((c - 0.5) * 0.185, 0.20 - r * 0.090, SH_ * (lv + 0.5))
OUTL = bpy.data.objects.new("outl", None); sc.collection.objects.link(OUTL); chalk = mat_simple("chalk", (0.75, 0.72, 0.62), rough=0.9)
for i in range(10):
    p = slot(i); z = CO.z + 0.0006
    for dx, dy, a, b in ((0, SD / 2, SW, 0.002), (0, -SD / 2, SW, 0.002), (SW / 2, 0, 0.002, SD), (-SW / 2, 0, 0.002, SD)):
        o = S.box("ol", (a, b, 0.001), chalk, (p.x + dx, p.y + dy, z)); o.parent = OUTL
# calendar strokes: 4..8 January 2027
CAL = BK["cal"]; DAYS = []
def cpx(x, y): return CAL + V((x / 1000 - 0.5) * 0.42, 0.0, (0.5 - y / 1200) * 0.504)
for c in range(1, 6):
    x = 100 + c * 133; pr = []
    for sg in (1, -1): pr.append(BS.ink(f"day{c}{sg}", [cpx(x - 48 * sg, 522).lerp(cpx(x + 48 * sg, 618), k / 8) + V(0, 0.0045, 0) for k in range(9)], r=0.0022, col=(0.6, 0.01, 0.01)))
    DAYS.append(pr)
# table: her phone, the thief's phone, the barrier
PM, _ = phone("tphone", U("fr_send"), emit=0.7); PM.scale = (2.2,) * 3
PT, _ = phone("tthief", U("fr_thief"), emit=0.9); PT.scale = (2.2,) * 3; PT.rotation_euler = (math.radians(78), 0, 0)
GATE = bpy.data.objects.new("gate", None); sc.collection.objects.link(GATE)
gm = mat_simple("gate_metal", (0.10, 0.10, 0.11), rough=0.4, metal=0.6); rd = mat_simple("gate_red", (0.70, 0.02, 0.02), rough=0.35); wt = mat_simple("gate_white", (0.9, 0.9, 0.9), rough=0.35)
rounded_box("g.post", (0.06, 0.06, 0.13), 0.008, [gm], GATE, loc=(-0.21, 0, 0.065)); rounded_box("g.rest", (0.03, 0.04, 0.045), 0.006, [gm], GATE, loc=(0.21, 0, 0.0225))
ARM = bpy.data.objects.new("arm", None); sc.collection.objects.link(ARM); ARM.parent = GATE; ARM.location = (-0.21, -0.038, 0.058)
for k in range(8): rounded_box("g.arm", (0.057, 0.014, 0.026), 0.003, [rd if k % 2 == 0 else wt], ARM, loc=(0.0285 + k * 0.057, 0, 0))
GY = 0.10

# ---------------- people ----------------
MOMC = os.environ.get("MOMC", "female_casualsuit01")
MOM = dict(name="mom", gender=0.0, age=0.84, weight=0.64, skin="indian_female_mid/indian_female_mid.mhmat", hair="braid01_black/braid01_black.mhclo", clothes=[f"{MOMC}/{MOMC}.mhclo", "shoes04/shoes04.mhclo"])
OFF_ = {"name": "officer", "age": 0.72, "weight": 0.62, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2}, "skin": "indian_male_mid/indian_male_mid.mhmat",
        "hair": "short01_black/short01_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"],
        "face": {"head-fat-incr": 0.3, "nose-volume-incr": 0.25}, "moustache": {"count": 7000}}
OPER = dict(name="oper", gender=0.0, age=0.5, weight=0.5, skin="indian_female_mid/indian_female_mid.mhmat", hair="ponytail01_black/ponytail01_black.mhclo", clothes=["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"])
DAD = dict(name="dad", age=0.76, weight=0.62, skin="indian_male_mid/indian_male_mid.mhmat", hair="short02_black/short02_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], moustache={"count": 7000})
SON = dict(name="son", age=0.48, weight=0.5, skin="indian_male_young/indian_male_young.mhmat", hair="short04_black/short04_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes06/shoes06.mhclo"])
AWAY = V(500.0, 500.0, 0.0); HOME_M = V(HS.x, HS.y, 0)
_, MS = make_person(MOM); TM = home.seat(MS, HOME_M[:2], facing=math.pi)
_, OS = make_person(OFF_); TO = home.seat(OS, (BO.x, BO.y + 0.80), facing=0.0)
_, HP = make_person(OPER); TH = home.seat(HP, (HO.x, HO.y + 0.80), facing=0.0)
_, DS = make_person(DAD); TD = home.seat(DS, (HS.x - 0.62, HS.y), facing=math.pi)
_, SS_ = make_person(SON); TS = home.seat(SS_, (HS.x, HS.y), facing=math.pi)
_, MW = make_person(dict(MOM, name="momw")); MWR = bpy.data.objects.new("momw.root", None); sc.collection.objects.link(MWR); MW.parent = MWR; MW.location = (0, 0, 0); MW.rotation_euler = (0, 0, 0)
for s, g in (("L", 1), ("R", -1)):
    add_ik(MW, f"lowerarm02.{s}", empty(f"momw.h.{s}", (g * 0.22, 0.0, 0.78), parent=MWR), 4, empty(f"momw.e.{s}", (g * 0.36, 0.45, 0.95), parent=MWR), math.radians(-90)); curl_fingers(MW, s, 0.45, 0.3)
for rg in (MS, MW):                           # plain top: the old logo is painted and stitched into the texture
    for ob in [c for c in bpy.data.objects if c.parent == rg and "casualsuit01" in c.name.lower()]:
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "NORMAL_MAP": nd.inputs["Strength"].default_value = 0.0
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower(): nd.image = bpy.data.images.load(U("fr_mom"), check_existing=True)
for r_ in (OS, HP): [curl_fingers(r_, s_, 0.2, 0.2) for s_ in "LR"]
RIGS = {"m": MS, "o": OS, "h": HP, "d": DS, "s": SS_}
for r_ in RIGS.values(): r_.pose.bones["head"].rotation_mode = "XYZ"

# her phone, twice: in front of her eyes, and at her ear
UP = V(-0.04, -0.34, 0.97); EAR = V(*[float(v) for v in os.environ.get("EAR", "-0.165,-0.085,1.055").split(",")])
POLE = [o for o in bpy.data.objects if o.name.endswith("elb.R") and o.parent == TM["root"]][0]; POLE0 = POLE.location.copy(); POLE1 = V(-0.42, -0.45, 0.35)
PHA, SCR = home.hold_phone(MS, TM["R"], UP, (0, -0.02, 1.22), TM["root"], U("fr_debit"), name="mphone", emit=1.0)
bpy.context.view_layer.update(); PAM = PHA.matrix_world.copy(); SCRS = {"fr_debit": SCR}
for n in range(5): SCRS[f"fr_dial{n}"] = quad(f"mphone.d{n}", 0.069, 0.15, img_mat(f"screen_fr_dial{n}", U(f"fr_dial{n}"), rough=0.08, emit=1.0), PHA, (0, 0, 0.0048), (0, 0, 0))
TM["R"].location = EAR; POLE.location = POLE1; bpy.context.view_layer.update()
PHB, _ = phone("ephone", U("fr_dial4"), emit=0.6); PHB.parent = MS; PHB.parent_type = "BONE"; PHB.parent_bone = "wrist.R"; bpy.context.view_layer.update()
hb = MS.matrix_world @ MS.pose.bones["head"].matrix
print("HEAD local", TM["root"].matrix_world.inverted() @ hb.translation, "WRIST", TM["root"].matrix_world.inverted() @ (MS.matrix_world @ MS.pose.bones["wrist.R"].matrix).translation)
EP = V(*[float(v) for v in os.environ.get("EP", "-0.103,-0.045,1.150").split(",")])
PHB.matrix_world = TM["root"].matrix_world @ (Matrix.Translation(EP) @ home.basis(V(1, 0.10, 0.12), V(0, 0.45, 0.9)).to_4x4())
PHS, _ = home.hold_phone(SS_, TS["R"], UP + V(0.02, 0, 0.0), (0, -0.02, 1.22), TS["root"], U("fr_save"), name="sphone", emit=1.0)
# operator's headset, fixed to the head bone
hh = HP.matrix_world @ HP.pose.bones["head"].matrix; HL = bpy.data.objects.new("headset", None); sc.collection.objects.link(HL)
HL.parent = HP; HL.parent_type = "BONE"; HL.parent_bone = "head"; bpy.context.view_layer.update()
hz = float(os.environ.get("HZ", "1.245")); HL.matrix_world = Matrix.Translation(HO + V(0, 0.80 + float(os.environ.get("HYY", "-0.005")), hz)); hk = mat_simple("hs_blk", (0.02, 0.02, 0.022), rough=0.35)
from auto import tube as _tube
RX, RZ = 0.088, 0.125
_tube("hs.band", [(RX * math.cos(a), 0, RZ * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]], 0.006, [hk], HL)
for sx in (-1, 1): cylinder("hs.cup", 0.030, 0.022, [hk], HL, loc=(sx * (RX - 0.004), 0, 0), rot=(0, math.pi / 2, 0))
_tube("hs.mic", [(-RX, 0, -0.01), (-RX, -0.05, -0.045), (-0.06, -0.10, -0.070), (-0.028, -0.118, -0.075)], 0.003, [hk], HL); rounded_box("hs.tip", (0.022, 0.012, 0.012), 0.005, [hk], HL, loc=(-0.024, -0.118, -0.075))


# ---------------- helpers ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else V(*[x + (y - x) * u for x, y in zip(a, b)])
def loc_in(r, rz, p): return Matrix.Rotation(-rz, 3, "Z") @ (Vector(p) - Vector(r))
def polyat(p, u):
    f = min(1.0, max(0.0, u)) * (len(p) - 1); i = min(int(f), len(p) - 2); return p[i].lerp(p[i + 1], f - i)


SHOTS = [("hook", 0.0), ("debit", 1.62), ("cal", 3.30), ("part", 4.95), ("rbi", 6.45), ("lose", 8.20), ("back", 9.62), ("max", 12.42), ("stamp", 14.12), ("fifty", 15.80), ("refuse", 17.95),
         ("cond", 19.62), ("five", 21.42), ("dial", 23.42), ("ext", 25.12), ("two", 26.30), ("miss", 27.95), ("alert", 29.95), ("call", 31.75), ("oper", 33.05), ("block", 34.10),
         ("flow", 36.75), ("gate", 38.50), ("share", 41.30), ("end", 44.20)]
SHOTS = [(n, round(s * FPS) / FPS) for n, s in SHOTS]; CUTS = [s for _, s in SHOTS] + [DUR]; AT = dict(SHOTS)
HIDE = V(0, 0, -20); WZ = TOP + 0.055; SEAT_M = V(BO.x, BO.y - 0.80, 0); SEAT_O = V(BO.x, BO.y + 0.80, 0); LEAN = V(0, 0.11, 0)
PENV = V(0.34, -0.55, 0.76).normalized(); PENROT = PENV.to_track_quat("Z", "Y").to_euler()
FACE_M = BO + V(0, -0.78, 1.20); Z0 = TOP + 0.0012
TG = 39.66                                     # "aape": the barrier lands
def flow_y(i, T, t0=AT["flow"] - 1.6, v=0.40, gap=0.36): return -0.40 + v * (T - t0 - i * gap)
_q = [i for i in range(40) if flow_y(i, TG) < GY - 0.075]


def pile(p, n, cols=2, per=5):
    """n stacks piled around p; returns world positions"""
    return [p + V((k // per % cols - (cols - 1) / 2) * 0.165 + 0.002 * ((k * 7) % 3 - 1), (k // per // cols) * 0.074, SH_ * (k % per + 0.5)) for k in range(n)]


def state(T):
    i = max(k for k, (_, s) in enumerate(SHOTS) if T >= s - 1e-6); n, a = SHOTS[i]; b = CUTS[i + 1]; t = T - a; u = t / (b - a)
    e = 0.75 * u + 0.25 * u * u * (3 - 2 * u)
    st = dict(fst=4.0, world=0.30, sun=(48, 200, 5.0, (1.0, 0.96, 0.9)), stk=[HIDE] * 58, half=-1, outl=False, claim=HIDE, claim50=HIDE, c1=HIDE, c2=HIDE, tick=(0, 0), mark=False, stamp=HIDE, pen=None,
              m=(SEAT_M, math.pi), mw=AWAY, d=AWAY, s=AWAY, os=SEAT_O, scr=None, ear=False, dec=max(0.0, T - 3.52), days=0.0, block=T >= 35.70, table=False, arm=1.0, phs=False,
              mL=BO + V(-0.24, -0.30, WZ), mR=BO + V(0.24, -0.32, WZ), oL=BO + V(0.24, 0.28, WZ), oR=BO + V(-0.24, 0.30, WZ), hm=(6, 0), ho=(6, 0), hh=(3, 0), hd=(6, 0), hs=(16, 0), hL=HO + V(0.16, 0.24, WZ), hR=HO + V(-0.14, 0.26, WZ))
    if n in ("hook", "debit", "dial", "alert", "call", "share", "end"):
        st["world"] = 0.20; st["m"] = (HOME_M, math.pi); st["mL"] = st["mR"] = None
    if n in ("hook", "call"):
        st["ear"] = True; st["mR"] = "ear"
        st["hm"] = (2 + 3 * math.sin(T * 4.2), 3 * math.sin(T * 2.3)) if n == "hook" else (3, 0)
        if n == "hook": st["cam"] = (lerp(HOME_M + V(0.35, 1.62, 1.16), HOME_M + V(0.27, 1.38, 1.16), e), HOME_M + V(0.0, 0.05, 1.17), 38); st["fst"] = 2.8
        else: st["cam"] = (lerp(HOME_M + V(1.20, 0.95, 1.20), HOME_M + V(1.08, 0.86, 1.20), e), HOME_M + V(0.0, 0.06, 1.18), 42); st["fst"] = 2.8
    elif n in ("debit", "dial"):
        st["mR"] = "up"; st["hm"] = (16, 0); st["scr"] = "fr_debit" if n == "debit" else f"fr_dial{sum(T >= x for x in (23.62, 23.94, 24.26, 24.52))}"
        c = PAM.translation; nz = (PAM.to_3x3() @ V(0, 0, 1)).normalized(); up = (PAM.to_3x3() @ V(0, 1, 0)).normalized(); sd = (PAM.to_3x3() @ V(1, 0, 0)).normalized()
        st["cam"] = (c + nz * lerp(0.325, 0.295, e) + sd * (0.05 if n == "debit" else -0.05) + up * 0.02, c + up * 0.004, 43); st["fst"] = 5.6
    elif n == "cal":                       # the December page comes off
        st["cam"] = (lerp(CAL + V(0.28, -1.35, 0.02), CAL + V(0.20, -1.12, 0.02), e), CAL, 40)
    elif n == "part":                      # he gives most of it back, two stacks stay with him
        p = lerp(BO + V(-0.08, 0.17, TOP), BO + V(-0.08, -0.04, TOP), ss(0.15, 0.95, t)); st["os"] = SEAT_O - LEAN; q = BO + V(0.30, 0.17, TOP)
        st["stk"] = pile(p, 8, 2, 4) + pile(q, 2, 1, 2) + [HIDE] * 48
        st["oR"] = p + V(-0.02, 0.14, 0.135); st["oL"] = q + V(0.0, 0.07, 0.095); st["mL"] = BO + V(-0.26, -0.40, WZ); st["mR"] = BO + V(0.26, -0.40, WZ)
        st["cam"] = (lerp(BO + V(2.25, -1.55, 1.66), BO + V(2.02, -1.38, 1.60), e), BO + V(0.0, -0.02, 0.97), 31)
    elif n == "rbi": st["cam"] = (BO + V(0.28, -1.35, 1.6), BO + V(0, 1, 1.6), 40)
    elif n in ("lose", "back"):
        st["world"] = 0.08; st["outl"] = True; st["fst"] = 5.6
        if n == "lose":                    # ten stacks, gone one after another
            for k in range(10):
                w = max(0.0, t - 0.52 - k * 0.045); st["stk"][k] = slot(k) + V(7.0 * w * w, 0, 0) if w < 0.55 else HIDE
            st["cam"] = (lerp(CO + V(0.10, -0.94, 0.80), CO + V(0.06, -0.86, 0.77), e), CO + V(0, 0.09, 0.05), 36)
        else:                              # eight and a half come back, the rest of the marks stay empty
            for k in range(9):
                w = ss(0.12 + k * 0.17, 0.50 + k * 0.17, t); st["stk"][k] = lerp(slot(k) + V(-0.75, 0, 0), slot(k), w) if w > 0 else HIDE
            st["half"] = 8; st["stk"][8] = st["stk"][8] - V(0, 0, SH_ / 4) if st["stk"][8] is not HIDE else HIDE
            st["cam"] = (lerp(CO + V(-0.34, -0.92, 0.72), CO + V(-0.12, -0.90, 0.72), e), CO + V(0, 0.07, 0.05), 36)
    elif n == "max":                       # head-on: he pushes a big pile to us
        p = lerp(BO + V(0.0, 0.14, TOP), BO + V(0.0, -0.05, TOP), ss(0.15, 1.05, t)); st["stk"] = pile(p, 25, 2, 7) + [HIDE] * 33
        st["os"] = SEAT_O - LEAN; st["oL"] = p + V(0.19, 0.17, 0.07); st["oR"] = p + V(-0.19, 0.17, 0.07); st["m"] = (AWAY, math.pi)
        st["cam"] = (lerp(BO + V(0.05, -1.02, 1.40), BO + V(0.04, -0.92, 1.37), e), BO + V(0.0, 0.35, 1.02), 26)
    elif n == "stamp":
        P = BO + V(0.02, 0.17, Z0); st["claim"] = P; mk = P + px(620, 1160)
        h = 0.13 * (1 - ss(0.68, 0.96, t)) + 0.15 * ss(1.18, 1.50, t); q = mk + V(0.10 * ss(1.18, 1.5, t), 0.05 * ss(1.18, 1.5, t), h + 0.0015); st["stamp"] = q; st["mark"] = t >= 0.97
        st["os"] = SEAT_O - LEAN; st["oR"] = q + V(*[float(v) for v in os.environ.get("SH", "-0.066,0.056,0.117").split(",")]); st["oL"] = BO + V(0.26, 0.26, WZ); st["m"] = (AWAY, math.pi)
        st["cam"] = (lerp(BO + V(0.20, -0.36, 1.27), BO + V(0.17, -0.30, 1.23), e), BO + V(0.02, 0.16, TOP + 0.03), 38); st["fst"] = 5.6
    elif n == "fifty":                     # fifty stacks, and then even more
        st["world"] = 0.08; st["fst"] = 5.6; st["stk"] = [slot(k // 5, k % 5) for k in range(50)] + [HIDE] * 8
        for k in range(8):
            w = min(1.0, max(0.0, (t - 0.80 - k * 0.09) / 0.22)); st["stk"][50 + k] = slot(k + 1, 5) + V(0, 0, 0.5 * (1 - w * w)) if w > 0 else HIDE
        st["cam"] = (lerp(CO + V(0.55, -0.92, 0.52), CO + V(0.36, -1.02, 0.55), e), CO + V(0, 0.04, 0.09), 36)
    elif n == "refuse":                    # the claim comes straight back
        p = lerp(BO + V(0.12, 0.20, Z0), BO + V(0.10, 0.05, Z0), ss(0.15, 0.85, t)); st["claim50"] = p; st["os"] = SEAT_O - LEAN; st["oL"] = p + V(0.10, 0.12, 0.045); st["m"] = (AWAY, math.pi)
        st["ho"] = (6, 13 * math.sin((t - 0.35) * 7.5) * ss(0.3, 0.6, t)); st["cam"] = (lerp(BO + V(-0.24, -0.92, 1.38), BO + V(-0.20, -0.82, 1.35), e), BO + V(0.03, 0.40, 0.99), 27)
    elif n == "cond":
        st["hm"] = (lerp(12, 2, ss(0.2, 0.9, t)), 0); st["cam"] = (lerp(FACE_M + V(0.50, 1.20, 0.04), FACE_M + V(0.42, 1.04, 0.03), e), FACE_M + V(0, 0, -0.06), 46); st["fst"] = 2.4
    elif n == "five":
        st["days"] = (T - 22.28) / 0.19; c = cpx(500, 540); st["cam"] = (lerp(c + V(-0.22, -0.98, 0.05), c + V(-0.14, -0.84, 0.03), e), c + V(0, 0, 0.085), 38)
    elif n == "ext":
        st["world"] = 1.0; st["mw"] = V(BX + 0.45, -YF + 2.25, 0.16); st["cam"] = (lerp((BX + 1.8, -1.1, 1.72), (BX + 1.6, -1.6, 1.70), e), V(BX + 0.1, -YF, 1.9), 26); st["fst"] = 5.6
    elif n in ("two", "miss"):
        P1, P2 = BO + V(-0.125, -0.13, Z0), BO + V(0.115, -0.13, Z0)
        st["os"] = SEAT_O - LEAN; st["c1"], st["c2"] = P1, P2
        if n == "two":
            w1, w2 = ss(0.12, 0.52, t), ss(0.88, 1.28, t); st["tick"] = (w1, w2); mv = ss(0.54, 0.86, t)
            tip = (P1 + polyat(tick, w1)).lerp(P2 + polyat(tick, 0), mv) if w2 <= 0 else P2 + polyat(tick, w2); tip = tip + V(0, 0, 0.03 * math.sin(math.pi * mv)) + V(0.10, -0.10, 0.04) * ss(1.32, 1.62, t)
            st["pen"] = tip; st["mR"] = tip + PENV * 0.075 + V(0.075, -0.085, 0.015); st["mL"] = BO + V(-0.30, -0.42, WZ); st["m"] = (SEAT_M + LEAN, math.pi); st["hm"] = (14, 0)
            st["cam"] = (lerp(BO + V(-0.03, -0.62, 1.56), BO + V(-0.02, -0.56, 1.52), e), BO + V(0.0, -0.11, TOP), 36); st["fst"] = 5.6
        else:                              # one paper is missing: the money goes back
            st["tick"] = (1, 1); w = max(0.0, t - 0.50); st["c1"] = P1 + V(-3.6 * w * w, 0, 0.0) if w < 0.6 else HIDE
            p = lerp(BO + V(0.0, 0.14, TOP), BO + V(0.02, 0.36, TOP), ss(0.98, 1.55, t)); st["stk"] = pile(p, 8, 2, 4) + [HIDE] * 50; st["oL"] = p + V(0.15, 0.10, 0.09); st["oR"] = p + V(-0.15, 0.10, 0.09); st["m"] = (AWAY, math.pi)
            st["cam"] = (lerp(BO + V(0.30, -1.00, 1.42), BO + V(0.24, -0.92, 1.38), e), BO + V(0.0, 0.14, 0.86), 31)
    elif n == "alert":                     # she has just seen the message
        st["mR"] = "up"; st["scr"] = "fr_debit"; st["hm"] = (lerp(18, 4, ss(0.7, 1.3, t)), 0); st["cam"] = (lerp(HOME_M + V(-1.05, 1.55, 1.28), HOME_M + V(-0.92, 1.36, 1.26), e), HOME_M + V(0, 0.12, 1.04), 36); st["fst"] = 3.2
    elif n == "oper":
        st["hh"] = (3 + 3 * math.sin(T * 6), 4 * math.sin(T * 3)); st["hR"] = HO + V(-0.10, 0.25 + 0.008 * math.sin(T * 14), WZ + 0.010 * abs(math.sin(T * 10))); st["hL"] = HO + V(0.10, 0.25 + 0.008 * math.sin(T * 12), WZ + 0.010 * abs(math.sin(T * 11 + 1)))
        st["cam"] = (lerp(HO + V(0.42, -1.45, 1.38), HO + V(0.36, -1.25, 1.36), e), HO + V(0.02, 0.8, 1.27), 32)
    elif n == "block":
        st["m"] = (AWAY, math.pi); st["oR"] = BO + V(-0.34, 0.40 + 0.008 * math.sin(t * 13), WZ + 0.012 * abs(math.sin(t * 9))); st["oL"] = BO + V(-0.12, 0.44, WZ + 0.012 * abs(math.sin(t * 10 + 1)))
        st["cam"] = (lerp(BO + V(-0.16, 1.55, 1.50), BO + V(-0.26, 1.32, 1.44), e), BO + V(-0.50, 0.0, 1.10), 38)
    elif n in ("flow", "gate"):            # the money is on its way; the barrier stops it in the middle
        st["world"] = 0.08; st["table"] = True; st["fst"] = 6.3
        for k in range(24):
            y = flow_y(k, T)
            if T > TG and k in _q: y = min(y, GY - 0.075 - 0.078 * (k - _q[0]))
            if -0.40 <= y < 0.60: st["stk"][k] = CO + V(0, y, SH_ / 2)
        if n == "flow": st["cam"] = (lerp(CO + V(0.26, -1.22, 0.52), CO + V(0.20, -1.06, 0.47), e), CO + V(0, -0.02, 0.08), 32)
        else:
            w = min(1.0, max(0.0, (T - TG + 0.26) / 0.26)); st["arm"] = 1 - w * w + (0.05 * math.sin((T - TG) * 26) * math.exp(-(T - TG) * 8) if T > TG else 0); st["arm"] = max(0.0, st["arm"])
            st["cam"] = (lerp(CO + V(-0.28, -1.06, 0.80), CO + V(-0.18, -0.94, 0.72), e), CO + V(0, 0.08, 0.05), 32)
    else:                                  # the son shows his parents
        st["d"] = HOME_M + V(-0.55, 0, 0); st["s"] = HOME_M; st["m"] = (HOME_M + V(0.55, 0, 0), math.pi); st["phs"] = True; _y = float(os.environ.get("YW", "38")); st["hd"] = (12, -_y); st["hm"] = (12, _y)
        if n == "share": st["cam"] = (lerp(HOME_M + V(0.30, 2.35, 1.42), HOME_M + V(0.20, 2.12, 1.40), e), HOME_M + V(0, 0, 0.98), 27)
        else: st["cam"] = (lerp(HOME_M + V(-0.25, 2.25, 1.30), HOME_M + V(-0.05, 2.80, 1.38), e), HOME_M + V(0, 0, 1.00), 28); st["fst"] = 5.6
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8); sc.camera = cam; bg = sc.world.node_tree.nodes["Background"]; PEN.rotation_euler = PENROT; DEC = BK["dec"]; D0 = DEC.location.copy()
last = {}
CF = {int(round(c * FPS)) + 1 for c in CUTS[1:-1]}          # first frame of each shot
def key(o, attr, val, f):
    k = (o.as_pointer(), attr); v = tuple(val) if hasattr(val, "__len__") else val
    if k in last and last[k][0] == v and f not in CF: return
    if k in last and last[k][1] < f - 1 and f not in CF and attr != "hide_render": o.keyframe_insert(attr, frame=f - 1)
    if k in last and f in CF and last[k][1] < f - 1 and attr != "hide_render": o.keyframe_insert(attr, frame=f - 1)
    setattr(o, attr, val); o.keyframe_insert(attr, frame=f); last[k] = (v, f)
REST = {n: {s: T_[s].location.copy() for s in "LR"} for n, T_ in (("d", TD), ("s", TS))}; MREST = {"L": V(0.14, -0.26, 0.61), "R": V(-0.14, -0.26, 0.61)}
FIN = [(pb, tuple(pb.rotation_euler)) for pb in OS.pose.bones if pb.name.startswith("finger") and pb.name.endswith(".R")]; curl_fingers(OS, "R", 0.62, 0.9)
FING = [(pb, a, tuple(pb.rotation_euler)) for pb, a in FIN]
for f in range(1, N + 1):
    T = (f - 1) / FPS; st = state(T); cl, lk, lens = st["cam"]; cl, lk = Vector(cl), Vector(lk)
    cam.location = cl; S.aim(cam, lk); key(cam, "location", cl, f); key(cam, "rotation_euler", cam.rotation_euler.copy(), f); key(cam.data, "lens", lens, f)
    key(cam.data.dof, "focus_distance", (lk - cl).length, f); key(cam.data.dof, "aperture_fstop", st["fst"], f)
    bg.inputs[1].default_value = st["world"]; bg.inputs[1].keyframe_insert("default_value", frame=f)
    for o, k in ((CLAIM, "claim"), (CLAIM50, "claim50"), (C1, "c1"), (C2, "c2"), (STAMP, "stamp")): key(o, "location", st[k], f)
    key(PEN, "location", st["pen"] or HIDE, f); key(OUTL, "location", V(0, 0, 0) if st["outl"] else HIDE, f)
    key(PM, "location", CO + V(0, -0.60, 0.011) if st["table"] else HIDE, f); key(PT, "location", CO + V(0, 0.74, 0.18) if st["table"] else HIDE, f); key(GATE, "location", CO + V(0, GY, 0) if st["table"] else HIDE, f)
    key(ARM, "rotation_euler", (0, -math.radians(82) * st["arm"], 0), f)
    for k in (0, 1): key(TK[k].data, "bevel_factor_end", st["tick"][k], f); key(TK[k], "hide_render", st["tick"][k] <= 0, f)
    for o in MARK.children: key(o, "hide_render", not st["mark"], f)
    for k, pr in enumerate(DAYS):
        w = min(1.0, max(0.0, st["days"] - k))
        for j, o in enumerate(pr): x = min(1.0, max(0.0, w * 2 - j)); key(o.data, "bevel_factor_end", x, f); key(o, "hide_render", x <= 0, f)
    dt = min(st["dec"], 3.0); key(DEC, "location", D0 + V(0.10 * dt, -0.03 - 0.25 * dt, -2.6 * dt * dt) if dt > 0 else D0, f); key(DEC, "rotation_euler", (math.pi / 2 - 0.9 * min(dt, 0.8), 0.5 * dt, 0), f)
    for k, b in enumerate(STK): key(b, "location", st["stk"][k], f); key(b, "scale", (1, 1, SH_ / auction.BRICK[2] * (0.5 if k == st["half"] else 1)), f)
    key(MONB, "hide_render", not st["block"], f)
    for n, q in SCRS.items(): key(q, "hide_render", n != st["scr"], f)
    for o in PHA.children:
        if o.name.startswith("mphone.body"): key(o, "hide_render", st["scr"] is None, f)
    for o in PHB.children: key(o, "hide_render", not st["ear"], f)
    for o in PHS.children: key(o, "hide_render", not st["phs"], f)
    ml, mz = st["m"]; key(TM["root"], "location", ml, f); key(TM["root"], "rotation_euler", (0, 0, mz), f); key(TO["root"], "location", st["os"], f); key(TD["root"], "location", st["d"], f); key(TS["root"], "location", st["s"], f)
    key(MWR, "location", st["mw"], f); key(POLE, "location", POLE1 if st["ear"] else POLE0, f)
    for s in "LR":
        v = st["m" + s]; key(TM[s], "location", MREST[s] if v is None else EAR if isinstance(v, str) and v == "ear" else UP if isinstance(v, str) else loc_in(ml, mz, v) if ml is not AWAY else MREST[s], f)
        key(TO[s], "location", loc_in(st["os"], 0.0, st["o" + s]), f); key(TH[s], "location", loc_in(HO + V(0, 0.80, 0), 0.0, st["h" + s]), f)
    for pb, a_, g_ in FING: key(pb, "rotation_euler", g_ if AT["stamp"] <= T < AT["fifty"] else a_, f)
    for k, r_ in RIGS.items(): key(r_.pose.bones["head"], "rotation_euler", tuple(math.radians(v) for v in (*st["h" + k], 0)), f)


def _top(o):
    while o.parent: o = o.parent
    return o
HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE"]
for f in sorted({1} | CF):
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40; o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
LASTF = {f - 1 for f in CF}
for ow in list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None] + [sc.world.node_tree]:
    ad = getattr(ow, "animation_data", None)
    if ad and ad.action:
        for la in ad.action.layers:
            for sp in la.strips:
                for cb in sp.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in LASTF or "render" in fc.data_path else "LINEAR"
print("BUILD", round(time.time() - t_build, 1), "s", len(HEAVY))
S.render_settings(1080, 1920, samples=int(args[1]) if len(args) > 1 else 12, fast=True, motion_blur=False); S.haze(color=(0.80, 0.81, 0.80), amount=0.30)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "fraud18"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
which = args[0] if args else "mid"; R0, R1 = int(AT["rbi"] * FPS) + 3, int(AT["lose"] * FPS) - 2      # covered by the RBI photo
if which.startswith("all"): frames = [f for f in range(1, N + 1) if not R0 <= f <= R1]
elif which.startswith("mid"): frames = [int((a + (b - a) * 0.62) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:]) if n != "rbi"]
else: frames = [int(round(float(v) * FPS)) + 1 for v in which[2:].split(",")]
if ":" in which and which[0] != "t":
    k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
