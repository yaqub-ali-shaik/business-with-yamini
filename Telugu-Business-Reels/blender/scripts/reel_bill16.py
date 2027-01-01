"""Reel 16: current bill, one extra unit (52.4 s, audio/bill/r16.wav). Same method as reel_ipl08.py: full 3D, one lens per shot,
calm moves, hard cuts, no captions. Spoken numbers come from numbers3d.py (r16).
Blender -b --python reel_bill16.py -- photo | keys | all | t:1.0,2.0  [samples]
"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, street
import props_bill as PB
from people import make_person, add_ik, empty, curl_fingers
from props import phone, quad, img_mat, notes, note_mat
from auto import mat_simple, cylinder, rounded_box, build_auto

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
which = args[0] if args else "keys"
t_build = time.time(); FPS = 30; DUR = 52.4; N = int(round(DUR * FPS))
UI = os.path.join(S.ROOT, "assets", "ui"); CAMPNG = os.path.join(UI, "bill16_cam.png")
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
SUN = S.sun(elev=48, azim=200, energy=5.0)

# ---------------- sets ----------------
street.build_street(-120, 120, seed=11)
AUTO = build_auto("auto1"); AUTO.location = (-6, -2.0, 0)
AUTO2 = build_auto("auto2"); AUTO2.location = (30, 2.1, 0); AUTO2.rotation_euler = (0, 0, math.pi)
MW = Vector((1000.0, 0, 0)); MWR, METER = PB.meter_wall(tuple(MW))
CN = Vector((1100.0, 0, 1.5)); _, DRUMS, LAMPS = PB.counter(tuple(CN))
BD = Vector((1200.0, 0, 1.6)); _, FLAPS = PB.rate_board(tuple(BD))
GY = Vector((1300.0, 0, 0)); PB.geyser(tuple(GY))
HX, HY = 2000.0, 0.0
R = home.living_room((HX, HY)); TVS, TVL, HR = R["tv_screens"], R["tv_light"], R["root"]
ACD = PB.ac_unit(HR, (0.0, -2.49, 2.32)); FAN = PB.ceiling_fan(HR, (0, -0.35, 2.60))
WARM = PB._area(HR, (0.6, 1.5, 2.6), (0, -1.1, 0.9), 1.0, 95, (1.0, 0.80, 0.58))
for o in bpy.data.objects:                       # the coffee-table cup would sit under the bill
    if o.name.startswith("cup"):
        o.location = (-0.42, 0.28, 0.465)

# ---------------- people (same recipes as the earlier reels) ----------------
DADS = dict(age=0.72, weight=0.62, muscle=0.5, skin="indian_male_mid/indian_male_mid.mhmat", hair="short02_black/short02_black.mhclo",
            eyebrows="eyebrow009/eyebrow009.mhclo", clothes=[os.environ.get("DADC","male_casualsuit01/male_casualsuit01.mhclo"), "shoes03/shoes03.mhclo"], moustache={"count": 7000})
MOM = dict(name="mom", gender=0.0, age=0.62, weight=0.6, skin="indian_female_mid/indian_female_mid.mhmat", hair="long01_black/long01_black.mhclo",
           clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"])
SON = dict(name="son", age=0.32, weight=0.45, muscle=0.5, skin="indian_male_young/indian_male_young.mhmat", hair="short02_black/short02_black.mhclo",
           eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_casualsuit03/male_casualsuit03.mhclo", "shoes06/shoes06.mhclo"])
_, DADR = make_person(dict(DADS, name="dad")); TD = home.seat(DADR, R["seats"][0][:2])
_, MOMR = make_person(MOM)
for ob in [c for c in bpy.data.objects if c.parent == MOMR and "casualsuit01" in c.name.lower()]:      # plain maroon top
    for m in ob.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == "NORMAL_MAP": nd.inputs["Strength"].default_value = 0.0      # the old logo is stitched into it
            if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower():
                nd.image = bpy.data.images.load(os.path.join(UI, "bill16_mom.png"), check_existing=True)
if True: TM = home.seat(MOMR, R["seats"][2][:2])
_, SONR = make_person(SON); TS = home.seat(SONR, (HX + 0.0, HY - 1.15)) if False else (None)
LAP = tuple(TD["R"].location); LAPL = tuple(TD["L"].location); UP = (-0.04, -0.33, 0.97)
MLAP = {s: tuple(TM[s].location) for s in "LR"}
for o in list(bpy.data.objects):                 # the son is not used in this story
    if o.name.startswith("son") or (o.parent and o.parent == SONR):
        o.hide_render = True
SONR.location = (4000, 0, 0)

EYE = (0, -0.02, 1.22)
PH, PH_SCR = home.hold_phone(DADR, TD["R"], UP, EYE, TD["root"], os.path.join(UI, "phone_feed.png"), name="dadphone")
# the paper bill, held in the same hand
pb_ = DADR.pose.bones["wrist.R"]; m_ = DADR.matrix_world @ pb_.matrix
eye = TD["root"].matrix_world @ Vector(EYE); d_ = (m_.to_3x3() @ Vector((0, 1, 0))).normalized(); c_ = m_.translation + d_ * 0.12; c_ += (eye - c_).normalized() * 0.03
PAPER = bpy.data.objects.new("paper", None); sc.collection.objects.link(PAPER)
PAPER.parent = DADR; PAPER.parent_type = "BONE"; PAPER.parent_bone = "wrist.R"; bpy.context.view_layer.update()
PAPER.matrix_world = Matrix.Translation(c_ + Vector((0, 0, 0.05))) @ home.basis(eye - c_, Vector((0, 0, 1))).to_4x4()
quad("paper_f", 0.148, 0.214, img_mat("bill201m", os.path.join(UI, "bill16_201.png"), rough=0.8), PAPER, (0, 0, 0.0006), (0, 0, 0))
quad("paper_b", 0.148, 0.214, img_mat("bill_back", os.path.join(UI, "bill16_back.png"), rough=0.9), PAPER, (0, 0, -0.0006), (0, math.pi, 0))
TD["R"].location = LAP; bpy.context.view_layer.update()

# the father standing at the meter, taking the photo
_, D2 = make_person(dict(DADS, name="dad2")); D2ROOT = bpy.data.objects.new("dad2.root", None); sc.collection.objects.link(D2ROOT)
D2.parent = D2ROOT; D2.location = (0, 0, 0); D2.rotation_euler = (0, 0, 0)
T2 = {}
for s, sg in (("L", 1), ("R", -1)):
    T2[s] = empty(f"dad2.handIK.{s}", (sg * 0.21, 0.02, 0.80), parent=D2ROOT)
    pole = empty(f"dad2.elb.{s}", (sg * 0.34, 0.30, 0.95), parent=D2ROOT)
    add_ik(D2, f"lowerarm02.{s}", T2[s], 4, pole, math.radians(-90)); curl_fingers(D2, s, 0.5, 0.35)
for k_, v_ in ((1, os.environ.get("TH", "0")),):       # thumb rests on the phone's edge, not across the screen
    for j_ in (1, 2, 3): D2.pose.bones[f"finger1-{j_}.R"].rotation_euler = (math.radians(float(v_)), 0, math.radians(float(os.environ.get("TZ_", "45"))))
D2ROOT.location = MW + Vector((-0.10, -0.92, 0)); D2ROOT.rotation_euler = (0, 0, math.pi)
bpy.context.view_layer.update()
D2UP = (-0.10, -0.40, 1.34); D2LAP = (-0.21, 0.02, 0.80)
PH2, PH2S = home.hold_phone(D2, T2["R"], D2UP, (0.0, -0.05, 1.60), D2ROOT, CAMPNG if os.path.exists(CAMPNG) else os.path.join(UI, "phone_feed.png"), name="camphone", emit=1.0)
FLASH = quad("flash", 0.066, 0.088, mat_simple("flashw", (1, 1, 1), emit=(1, 1, 1), emit_strength=2.2), PH2, (0, 0.012, 0.0052), (0, 0, 0))

# ---------------- bills + cash on the coffee table ----------------
TZ = 0.4215
def bill_on(name, png, loc, rz):
    r = PB.root_at(name, loc); r.parent = HR; r.rotation_euler = (0, 0, rz)
    rounded_box(name + ".p", (0.200, 0.289, 0.0012), 0.0003, [mat_simple("paper_w", (0.86, 0.85, 0.80), rough=0.9)], r)
    quad(name + ".f", 0.200, 0.289, img_mat("im_" + name, os.path.join(UI, png), rough=0.85), r, (0, 0, 0.0009), (0, 0, 0))
    return r
B200 = bill_on("b200", "bill16_200.png", (0.0, 0.08, TZ), math.pi + 0.05); B201 = bill_on("b201", "bill16_201.png", (0.0, 0.08, TZ + 0.002), math.pi - 0.04)
BZERO = bill_on("bzero", "bill16_zero.png", (0.0, 0.08, TZ + 0.004), math.pi + 0.03)
CASH, NOTES = notes("cash", 11, HR, fan=26.0); CASH.location = (0.0, 0.325, TZ + 0.001); CASH.rotation_euler = (0, 0, 0.06)
NZ = [tuple(n.location) for n in NOTES]


# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u):
    return a + (b - a) * u if isinstance(a, (int, float)) else tuple(lerp(x, y, u) for x, y in zip(a, b))
def H(x, y, z): return (HX + x, HY + y, z)
def at(o, x, y, z): return tuple(o + Vector((x, y, z)))


LCDP = MW + Vector((-0.016, -0.133, 1.644))
CUTS = [0, 2.5, 6.1, 7.55, 11.8, 15.5, 19.5, 24.9, 28.6, 30.65, 34.2, 36.2, 38.4, 40.9, 43.0, 43.95, 46.0, 48.9, DUR]
DAY = (48, 20, 4.2, (1.0, 0.96, 0.9))


def state(T):
    st = dict(cam=None, fstop=5.6, reading=6225, tv="tv_match", dadR=LAP, hold=None, phone=0.0, sun=DAY, world=1.0, units=200.0, flap=0.0, plus=0.0,
              ac=18, bills="200", b201=1.0, notes=0.0, dad2=D2UP, flash=False, focus=None, warm=75.0, led=int(T * 3) % 2 == 0, momL=MLAP["L"], autox=-6 + 0 * T)
    if T < 2.5:                          # the meter: one more unit
        u = T / 2.5; st["reading"] = 6424 if T < 1.42 else 6425
        st["cam"] = (tuple(LCDP + Vector((0.10 - 0.05 * u, -0.50 + 0.10 * u, 0.02))), tuple(LCDP + Vector((0.004, 0, -0.045 + 0.01 * u))), 60); st["fstop"] = 5.6
    elif T < 6.1:                        # the father looks at the bill
        u = (T - 2.5) / 3.6; st["hold"] = "paper"; st["dadR"] = (-0.10, -0.36, 0.84)
        st["cam"] = (H(-0.10 - 0.08 * u, 0.72 - 0.16 * u, 1.18), H(-0.46, -1.2, 1.16), 46); st["fstop"] = 2.8
    elif T < 7.55:                       # Telangana street, wires
        u = (T - 6.1) / 1.45
        st["cam"] = ((-15 + 1.0 * u, -3.2, 6.4), (12, 1.6, 3.4), 30); st["fstop"] = 11; st["sun"] = (48, 200, 5.0, (1.0, 0.96, 0.9)); st["autox"] = -6 + 7 * (T - 6.1)
    elif T < 11.8:                       # the 200-unit bill
        u = (T - 7.55) / 4.25; st["notes"] = 6.0
        st["cam"] = (H(0.05, 0.82 - 0.04 * u, 1.13 - 0.05 * u), H(0.0, 0.20, 0.50), 48)
    elif T < 15.5:                       # the 201-unit bill slides over it, more cash goes
        u = (T - 11.8) / 3.7; st["bills"] = "201"; st["b201"] = ss(12.0, 12.6, T); st["notes"] = 6.0 + 5.0 * ss(14.0, 15.0, T)
        st["cam"] = (H(0.05, 0.78 - 0.04 * u, 1.08 - 0.04 * u), H(0.0, 0.20, 0.50), 48)
    elif T < 19.5:                       # the counter rolls past 200, the lamp changes
        u = (T - 15.5) / 4.0; st["world"] = 0.35
        st["units"] = 199.0 + ss(16.0, 16.55, T) + ss(17.3, 17.95, T)
        st["cam"] = (at(CN, 0.42 - 0.34 * u, -2.75 + 0.45 * u, 0.12), at(CN, 0, 0, -0.03), 50); st["fstop"] = 4.0
    elif T < 24.9:                       # the rate board: not one unit, every unit
        u = (T - 19.5) / 5.4; st["world"] = 0.4
        st["flap"] = ss(23.65, 24.05, T); st["plus"] = ss(23.80, 24.20, T)
        k = ss(21.7, 22.6, T)
        st["cam"] = (at(BD, lerp(0.10, 0.05, k), lerp(-3.95 + 0.72 * min(1.0, (T - 19.5) / 2.2), -4.25 + 0.25 * u, k), lerp(-0.42, 0.10, k)), at(BD, lerp(0.02, 0.0, k), 0, lerp(-0.40, 0.06, k)), 42); st["fstop"] = 5.6
    elif T < 28.6:                       # Gruha Jyothi home
        u = (T - 24.9) / 3.7
        st["cam"] = (H(0.12, 1.95 - 0.30 * u, 1.30), H(0.0, -1.2, 1.20), 40); st["fstop"] = 4.0
    elif T < 30.65:                      # the zero bill
        u = (T - 28.6) / 2.05; st["bills"] = "zero"
        st["cam"] = (H(0.10, 0.78 - 0.05 * u, 1.10), H(0.0, 0.14, 0.50), 48)
    elif T < 34.2:                       # the mother
        u = (T - 30.65) / 3.55
        st["cam"] = (H(0.10 + 0.05 * u, 0.55 - 0.18 * u, 1.16), H(0.46, -1.2, 1.20), 46); st["fstop"] = 2.5
    elif T < 36.2:                       # he walks up to the meter
        u = (T - 34.2) / 2.0; st["dad2"] = lerp(D2LAP, D2UP, ss(35.2, 36.1, T))
        st["cam"] = (at(MW, -1.75 + 0.2 * u, -3.1 + 0.25 * u, 1.60), at(MW, 0.05, -0.35, 1.32), 38); st["fstop"] = 5.6
    elif T < 38.4:                       # over his shoulder: the photo
        u = (T - 36.2) / 2.2; st["flash"] = 37.16 <= T < 37.30
        st["cam"] = (at(MW, 0.24 - 0.02 * u, -1.22 + 0.06 * u, 1.66), at(MW, 0.0, -0.45, 1.44), 38); st["fstop"] = 5.6
    elif T < 40.9:                       # twenty days pass on the meter
        v = (T - 38.4) / 2.5; k = ss(38.5, 40.7, T); st["reading"] = int(6225 + 130 * k); st["dad2"] = None
        a = 2 * math.pi * k; dayl = 0.5 + 0.5 * math.cos(a)
        st["sun"] = (30 + 22 * dayl, 70 - 100 * k, 0.4 + 4.4 * dayl, lerp((0.55, 0.65, 1.0), (1.0, 0.95, 0.88), dayl)); st["world"] = 0.18 + 0.82 * dayl
        st["cam"] = (at(MW, 0.45 - 0.2 * v, -1.45 + 0.25 * v, 1.62), at(MW, 0, 0, 1.55), 45)
    elif T < 43.0:                       # today's reading
        u = (T - 40.9) / 2.1; st["reading"] = 6355; st["dad2"] = None
        st["cam"] = (tuple(LCDP + Vector((-0.07 + 0.03 * u, -0.62 + 0.08 * u, 0.04))), tuple(LCDP + Vector((0.004, 0, 0.0))), 60)
    elif T < 43.95:                      # geyser
        u = (T - 43.0) / 0.95; st["world"] = 0.5
        st["cam"] = (at(GY, 0.75 - 0.08 * u, -2.55, 1.62), at(GY, 0, -0.15, 1.45), 36)
    elif T < 46.0:                       # AC, the number goes up, the load goes down
        u = (T - 43.95) / 2.05; st["ac"] = int(round(18 + 8 * ss(44.7, 45.6, T)))
        st["cam"] = (H(0.35 - 0.05 * u, -0.55 - 0.10 * u, 1.95), H(-0.10, -2.4, 2.28), 32); st["fstop"] = 4.0
    elif T < 48.9:                       # he sends it on his phone
        u = (T - 46.0) / 2.9; st["hold"] = "phone"; st["dadR"] = lerp(LAP, UP, ss(46.1, 46.9, T)); st["phone"] = ss(46.1, 46.9, T)
        st["cam"] = (H(-0.80 + 0.05 * u, 0.55 - 0.10 * u, 1.20), H(-0.44, -1.2, 1.12), 44); st["fstop"] = 2.8
    else:                                # the family at home, calm pull back
        u = (T - 48.9) / (DUR - 48.9); st["hold"] = "phone"; st["dadR"] = UP; st["phone"] = 1.0
        st["cam"] = (H(0.0, 1.35 + 0.55 * u, 1.35), H(0.0, -1.2, 1.25), 28); st["fstop"] = 5.6
    if H(0, 0, 0)[0] - 10 < st['cam'][0][0]: st['world'] = 0.22          # indoors: lamp light, not sky
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=5.6); BGN = sc.world.node_tree.nodes["Background"]
PHL = bpy.data.lights.new("phone_glow", "AREA"); PHL.size = 0.12; PHL.energy = 0; PHL.color = (0.7, 0.8, 1.0)
PHLO = bpy.data.objects.new("phone_glow", PHL); sc.collection.objects.link(PHLO); PHLO.parent = PH; PHLO.location = (0, 0, 0.02); PHLO.rotation_euler = (math.pi, 0, 0)
LED = METER["led"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
last = {}
def key(o, attr, val, f, idx=None):
    k = (o.as_pointer(), attr)
    if last.get(k) == val and f - 1 not in CF: return
    if attr != "hide_render" and k in last and f - 1 not in CF:       # hold until now, then move
        o.keyframe_insert(attr, frame=f - 1)
    setattr(o, attr, val); o.keyframe_insert(attr, frame=f); last[k] = val
def hide(root, v, f):
    for o in [root] + list(root.children_recursive): key(o, "hide_render", v, f)
CF = {int(round(c * FPS)) for c in CUTS[1:-1]}
rd = {}
for f in range(1, N + 1):
    T = (f - 1) / FPS; st = state(T)
    if rd.get("r") != st["reading"]: PB.set_reading(METER, st["reading"], f); rd["r"] = st["reading"]
    if rd.get("ac") != st["ac"]: PB.set_ac(ACD, st["ac"], f); rd["ac"] = st["ac"]
    LED.default_value = 7.0 if st["led"] else 0.15; LED.keyframe_insert("default_value", frame=f)
    for n, q in TVS.items(): key(q, "hide_render", n != st["tv"], f)
    key(TVL.data, "color", (0.55, 0.85, 0.55), f); key(TVL.data, "energy", 25.0, f)
    TD["R"].location = st["dadR"]; TD["R"].keyframe_insert("location", frame=f)
    hide(PH, st["hold"] != "phone", f); hide(PAPER, st["hold"] != "paper", f); key(PHL, "energy", 0.7 * st["phone"], f)
    D2ROOT.location = (MW + Vector((-0.10, -0.92, 0))) if st["dad2"] else Vector((4000, 50, 0)); D2ROOT.keyframe_insert("location", frame=f)
    T2["R"].location = st["dad2"] or D2UP; T2["R"].keyframe_insert("location", frame=f)
    key(FLASH, "hide_render", not st["flash"], f)
    s1 = st["bills"]; hide(B200, s1 == "zero", f); hide(B201, s1 != "201", f); hide(BZERO, s1 != "zero", f); hide(CASH, s1 == "zero", f)
    B201.location = lerp((-0.75, 0.05, TZ + 0.002), (0.0, 0.08, TZ + 0.002), st["b201"]); B201.keyframe_insert("location", frame=f)
    for i, n in enumerate(NOTES):
        k = min(1.0, max(0.0, st["notes"] - i)); x, y, z = NZ[i]          # each extra note slides in flat along the table
        n.location = (x + 0.75 * (1 - k), y, z); n.keyframe_insert("location", frame=f)
        if s1 != "zero": key(n, "hide_render", k <= 0.0, f)
    u_ = st["units"]; fr_ = u_ - math.floor(u_ + 1e-9); b = int(math.floor(u_ + 1e-9)); ones = b % 10
    tens = (b // 10) % 10 + (fr_ if ones == 9 else 0); hund = b // 100 + (fr_ if b % 100 == 99 else 0)
    for e, v in zip(DRUMS, (hund, tens, ones + fr_)): e.rotation_euler = (-math.radians(36 * v), 0, 0); e.keyframe_insert("rotation_euler", frame=f)
    red = min(1.0, max(0.0, (u_ - 200.0) * 1.4))
    for (m, L), v in zip(LAMPS, (1 - red, red)):
        q = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; q.default_value = 0.05 + 9 * v; q.keyframe_insert("default_value", frame=f)
        L.energy = 14 * v; L.keyframe_insert("energy", frame=f)
    for e, v in zip(FLAPS[:2], (st["flap"], st["plus"])): e.rotation_euler = (math.pi * v, 0, 0); e.keyframe_insert("rotation_euler", frame=f)
    FAN.rotation_euler = (0, 0, T * 7.0); FAN.keyframe_insert("rotation_euler", frame=f)
    AUTO.location = (st["autox"], -2.0, 0); AUTO.keyframe_insert("location", frame=f)
    el, az, en, co = st["sun"]; SUN.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); SUN.data.energy = en; SUN.data.color = co
    SUN.keyframe_insert("rotation_euler", frame=f); SUN.data.keyframe_insert("energy", frame=f); SUN.data.keyframe_insert("color", frame=f)
    BGN.inputs[1].default_value = st["world"]; BGN.inputs[1].keyframe_insert("default_value", frame=f)
    cl, lk, lens = st["cam"]; cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(lk) - Vector(cl)).length; cam.data.dof.aperture_fstop = st["fstop"]
    for p in ("location", "rotation_euler"): cam.keyframe_insert(p, frame=f)
    cam.data.keyframe_insert("lens", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def fcurves():
    ow = list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data] + [m.node_tree for m in bpy.data.materials if m.node_tree] + [sc.world.node_tree]
    for o in ow:
        ad = getattr(o, "animation_data", None)
        if not ad or not ad.action: continue
        try: yield from ad.action.fcurves
        except AttributeError:
            for l in ad.action.layers:
                for s in l.strips:
                    for cb in s.channelbags: yield from cb.fcurves
for fc in fcurves():
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in CF else "LINEAR"
print("BUILD", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False); S.haze(color=(0.80, 0.83, 0.86), start=30, depth=170, amount=0.35, glare=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "bill16"); os.makedirs(OUT, exist_ok=True)
if which == "photo":                     # what his phone sees
    sc.frame_set(int(34.5 * FPS)); cam.animation_data_clear(); cam.data.animation_data_clear(); D2ROOT.animation_data_clear(); D2ROOT.location = (4000, 0, 0)
    cam.location = at(MW, 0, -0.95, 1.56); S.aim(cam, at(MW, 0, 0, 1.55)); cam.data.lens = 50; cam.data.dof.use_dof = False
    sc.render.resolution_x, sc.render.resolution_y = 900, 1200; sc.render.filepath = os.path.join(OUT, "photo.png"); bpy.ops.render.render(write_still=True); sys.exit()
if which == "all": frames = list(range(1, N + 1))
elif which.startswith("r:"): frames = list(range(*[int(v) for v in which[2:].split("-")]))
elif which == "keys": frames = [int((a + b) / 2 * FPS) + 1 for a, b in zip(CUTS[:-1], CUTS[1:])]
else: frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
PCT = int(os.environ.get("PCT", "100")); sc.render.resolution_percentage = PCT
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which[:2] in ("al", "r:") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
