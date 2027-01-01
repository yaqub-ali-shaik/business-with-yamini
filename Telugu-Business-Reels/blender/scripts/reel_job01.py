"""Careers with Ali, reel 1 "Amazon software engineer, freshers" (34.1 s). Same method as reel_fraud18.py.
Voice: Telugu-Careers-Channel/reels/01-amazon-sde/audio/r01.wav. Photos: photo_shots.py c01. Numbers: numbers3d.py c01. Captions: captions_job01.py
Blender -b --python reel_job01.py -- [mid | mid:0/2 | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, auction
import office_set as OS_
import bank_set as BS
from people import make_person, curl_fingers
from props import img_mat, quad, UI, phone
from auto import mat_simple, rounded_box, cylinder, tube
from mathutils import Vector, Matrix
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; DUR = 34.1; N = int(round(DUR * FPS)); t_build = time.time()
S.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("qwantani_mid_morning_puresky_2k.hdr", 1.0); SUN = S.sun(elev=42, azim=-35, energy=4.0)
U = lambda n: os.path.join(UI, "c01_" + n + ".png"); V = lambda *a: Vector(a); TOP = BS.TOP; pi = math.pi
# ---------------- sets ----------------
AO, NO, LO, SO, CP, CV, LB = V(1000, 0, 0), V(1500, 0, 0), V(2000, 0, 0), V(2500, 0, 0), V(3500, 0, 0), V(4500, 0, 0), V(5000, 0, 0)
A_ = OS_.office(AO[:2], (0.035, 0.045, 0.06), (0.10, 0.13, 0.17), png=U("code"), name="amz"); OS_.amazon_logo(1.75, (0, 3.52, 2.02), (pi / 2, 0, 0), parent=A_, emit=0.75)
OS_.office(NO[:2], (0.07, 0.20, 0.19), (0.05, 0.22, 0.20), sign="NOVA  TECH", png=U("code"), extra=False, name="nova", mons=False, wood=(0.55, 0.36, 0.25))
LAB = OS_.office(LO[:2], (0.70, 0.72, 0.70), (0.30, 0.42, 0.50), png=U("page"), chair=(0.03, 0.12, 0.30), name="lab", window=False)
quad("wb", 2.6, 1.2, mat_simple("wboard", (0.86, 0.88, 0.88), rough=0.2), LAB, (0, 3.53, 1.75), (pi / 2, 0, 0)); S.box("wbf", (2.7, 0.03, 1.3), mat_simple("mull", (0.06, 0.065, 0.07)), (LO.x, 3.55, 1.75))
OS_.study(SO[:2]); OS_.campus(CP[:2]); _, BOX = OS_.conveyor(CV[:2]); auction.desk((3000.0, 0.0)); CO = V(3000.0, 0, 0.775)
# lobby: marble floor, dark wall with the real mark, gates
LR = OS_.root_("lobby", LB)
def LBX(n, s, m, l): b = S.box(n, s, m, l); b.parent = LR; return b
LBX("lf", (12, 12, 0.05), mat_simple("lb_fl", (0.50, 0.49, 0.46), rough=0.18), (0, 0, -0.025)); LBX("lw", (12, 0.2, 4), S.pbr("fine_grained_wood", scale=0.35, tint=(0.40, 0.27, 0.18)), (0, 3.6, 2)); LBX("lc", (12, 12, 0.05), mat_simple("lb_c", (0.75, 0.75, 0.74), rough=0.9), (0, 0, 3.8))
for sx in (-1, 1): LBX("ls", (0.1, 12, 4), mat_simple("lb_s", (0.55, 0.56, 0.57), rough=0.7), (sx * 4, 0, 2)); OS_.plant(LR, (sx * 2.3, 3.0), 1.2)
OS_.amazon_logo(2.2, (0, 3.46, 2.50), (pi / 2, 0, 0), parent=LR, emit=0.9, depth=0.05); gm = mat_simple("gate_st", (0.45, 0.46, 0.48), rough=0.25, metal=0.9); gg = mat_simple("gate_gl", (0.02, 0.45, 0.12), rough=0.2, emit=(0.02, 0.8, 0.2), emit_strength=1.5)
for x in (-1.55, -0.78, 0.78, 1.55): rounded_box("gt", (0.16, 1.1, 0.95), 0.03, [gm], LR, loc=(x, 1.4, 0.475)); LBX("gl", (0.08, 0.3, 0.004), gg, (x, 1.0, 0.953))
auction.light("lb1", "AREA", (LB.x, -1.0, 3.6), 260, size=3.0, col=(1.0, 0.96, 0.9), look=(LB.x, 0.6, 1.0)); auction.light("lb2", "AREA", (LB.x, 2.0, 3.7), 160, size=3.0, col=(1.0, 0.95, 0.88)); auction.light("lb3", "AREA", (LB.x - 2.2, -1.6, 2.2), 70, size=1.0, col=(1.0, 0.92, 0.82), look=(LB.x, 0, 1.3))
# ---------------- props ----------------
HIDE = V(0, 0, -20); Z0 = TOP + 0.0012; WZ = TOP + 0.055
LAP, LID, LQ = OS_.laptop("lap", U("page")); LAP2, LID2, LQ2 = OS_.laptop("lap2", U("code"))
CUR = quad("cursor", 0.012, 0.016, mat_simple("cur_w", (1, 1, 1), emit=(1, 1, 1), emit_strength=1.4), None, (0, 0, 0), (0, 0, 0)); me = CUR.data; me.clear_geometry()
_p = [(0, 0), (0, -0.0150), (0.0036, -0.0118), (0.0062, -0.0170), (0.0084, -0.0160), (0.0060, -0.0109), (0.0106, -0.0106)]; me.from_pydata([(-x, y, 0) if False else (x, y, 0) for x, y in _p], [], [tuple(range(7))]); CUR.parent = LID
RING = tube("clickring", [(0.0215 * math.cos(a) * 1.0, 0.0085 * math.sin(a), 0) for a in [2 * pi * k / 40 for k in range(41)]], 0.0007, [mat_simple("ringw", (1, 1, 1), emit=(1, 1, 1), emit_strength=1.6)], LID)
def pg(u, v): return V(-(u - 0.5) * 0.322 * -1 * -1, 0.0036, 0.112 + (0.5 - v) * 0.201)      # page point -> lid space (screen faces +Y, so x is mirrored)
RESM = BS.sheet("resume", U("resume")); PLAN = BS.sheet("plan", U("plan")); PEN = BS.pen("pen")
def px(x, y): return V((x / 1240 - 0.5) * 0.21, (0.5 - y / 1754) * 0.297, 0.0012)
circ = [px(410 + 370 * math.cos(a), 575 + 135 * math.sin(a)) for a in [-2.6 - 2 * pi * 1.04 * k / 36 for k in range(37)]]; CIRC = BS.ink("circ", circ, r=0.0011); CIRC.parent = RESM
grn = mat_simple("ink_green", (0.01, 0.30, 0.06), rough=0.6); TK = []; TKP = []
for i in range(4):
    y = 440 + i * 330; a, b, c = px(115, y + 5), px(158, y + 55), px(268, y - 85); p = [a.lerp(b, k / 6) for k in range(6)] + [b.lerp(c, k / 12) for k in range(13)]; k = BS.ink(f"tk{i}", p, r=0.0016); k.data.materials.clear(); k.data.materials.append(grn); k.parent = PLAN; TK.append(k); TKP.append(p)
BADGE = OS_.root_("badge", HIDE); rounded_box("bd", (0.064, 0.096, 0.003), 0.0015, [mat_simple("bd_w", (0.9, 0.9, 0.9), rough=0.3)], BADGE); quad("bdf", 0.060, 0.090, img_mat("badge", U("badge"), rough=0.25), BADGE, (0, 0, 0.0018), (0, 0, 0))
LAN = tube("lany", [(0, 0.048, 0.002), (-0.03, 0.10, 0.002), (-0.055, 0.16, 0.002), (-0.03, 0.20, 0.002), (0.02, 0.205, 0.003), (0.055, 0.17, 0.002), (0.035, 0.10, 0.002), (0.002, 0.048, 0.002)], 0.004, [mat_simple("lany", (0.9, 0.28, 0.0), rough=0.7)], BADGE); LAN.scale = (1, 1, 0.35)
CUP = OS_.root_("tea", HIDE); cylinder("tc", 0.036, 0.085, [mat_simple("tcup", (0.80, 0.30, 0.16), rough=0.3, coat=0.5)], CUP, loc=(0, 0, 0.0425), r2=0.042); cylinder("tl", 0.037, 0.002, [mat_simple("tea", (0.30, 0.12, 0.04), rough=0.15)], CUP, loc=(0, 0, 0.0845)); tube("th", [(0.038, 0, 0.066), (0.066, 0, 0.064), (0.066, 0, 0.028), (0.038, 0, 0.020)], 0.005, [mat_simple("tcup", (0.80, 0.30, 0.16))], CUP)
CAPS = [OS_.cap(f"cap{i}") for i in range(9)]
SH_ = 0.022; STK = []
for i in range(54):                               # 54 bundles x Rs 50,000 = Rs 27 lakhs
    b = auction.brick(f"stk{i}", (0, 0, 0)); b.scale = (1, 1, SH_ / auction.BRICK[2]); STK.append(b)
def slot(i): k, lv = divmod(i, 6); r, c = divmod(k, 3); return CO + V((c - 1) * 0.172, 0.16 - r * 0.082, SH_ * (lv + 0.5))
# ---------------- people ----------------
KAV = dict(name="kav", gender=0.0, age=0.44, weight=0.42, skin="indian_female_young/indian_female_young.mhmat", hair="braid01_black/braid01_black.mhclo", clothes=["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"])
KAC = dict(KAV, name="kac", hair="braid01_black/braid01_black.mhclo", clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"])
ARJ = dict(name="arj", age=0.46, weight=0.48, skin="indian_male_young/indian_male_young.mhmat", hair="short04_black/short04_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes06/shoes06.mhclo"])
RAV = dict(name="rav", age=0.47, weight=0.55, skin="indian_male_young/indian_male_young.mhmat", hair="short02_black/short02_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], face={"head-fat-incr": 0.4, "nose-volume-incr": 0.3})
HR = dict(name="hr", age=0.62, weight=0.55, skin="indian_male_mid/indian_male_mid.mhmat", hair="short01_black/short01_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], face={"head-fat-incr": 0.3})
AWAY = V(500.0, 500.0, 0.0); P = {}
for sp in (KAV, KAC, ARJ, RAV, HR): sp["face"] = {**sp.get("face", {}), "mouth-angles-up": float(os.environ.get("SMILE", "0.3"))}
for k, sp in dict(ks=KAV, cs=dict(KAC, name="kcs"), a=ARJ, r=RAV, h=HR).items():
    _, rg = make_person(sp); T_ = home.seat(rg, AWAY[:2], facing=0.0); P[k] = dict(rig=rg, root=T_["root"], L=T_["L"], R=T_["R"], rest={s: T_[s].location.copy() for s in "LR"})
for k, sp in dict(kw=dict(KAV, name="kaw"), cw=dict(KAC, name="kcw"), aw=dict(ARJ, name="arw"), rw=dict(RAV, name="raw")).items():
    rg, rt, T_ = auction.stand_person(sp); P[k] = dict(rig=rg, root=rt, L=T_["L"], R=T_["R"], rest={s: T_[s].location.copy() for s in "LR"}, pole={s: T_["pole" + s] for s in "LR"}); [curl_fingers(rg, s, 0.35, 0.3) for s in "LR"]
for q in P.values(): q["rig"].pose.bones["head"].rotation_mode = "XYZ"
for k in ("ks", "cs", "r", "h"): [curl_fingers(P[k]["rig"], s, 0.25, 0.25) for s in "LR"]
for rg in (P["cs"]["rig"], P["cw"]["rig"]):     # plain top
    for ob in [c for c in bpy.data.objects if c.parent == rg and "casualsuit01" in c.name.lower()]:
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "NORMAL_MAP": nd.inputs["Strength"].default_value = 0.0
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower(): nd.image = bpy.data.images.load(os.path.join(UI, "fr_mom.png"), check_existing=True)
# lanyard badge on Kavya in the lobby: hangs on the chest
CH = P["kw"]["rig"]; BADGE2 = OS_.root_("badge2", (0, 0, 0)); rounded_box("bd2", (0.064, 0.096, 0.003), 0.0015, [mat_simple("bd_w", (0.9, 0.9, 0.9))], BADGE2); quad("bdf2", 0.060, 0.090, img_mat("badge", U("badge"), rough=0.25), BADGE2, (0, 0, 0.0018), (0, 0, 0)); BADGE2.parent = P["kw"]["root"]; BADGE2.rotation_euler = (math.radians(82), 0, 0)
# phones
UPS = V(-0.06, -0.36, 1.00); PHA, SCR0 = home.hold_phone(P["a"]["rig"], P["a"]["R"], UPS, (0, -0.02, 1.22), P["a"]["root"], U("cm0"), name="aphone", emit=1.0); SCRS = {"cm0": SCR0}; _m = PHA.matrix_world.copy(); PHA.matrix_world = Matrix.Translation(_m.to_3x3() @ V(-0.004, 0.020, 0.012)) @ _m; bpy.context.view_layer.update()
for n in ("cm1", "cm2", "cm3", "dm0", "dm1", "dm2", "fo0", "fo1"): SCRS[n] = quad("ap." + n, 0.069, 0.15, img_mat("screen_" + n, U(n), rough=0.08, emit=1.0), PHA, (0, 0, 0.0048), (0, 0, 0))
P["a"]["root"].location = SO + V(0, 0.80, 0); bpy.context.view_layer.update(); PAM = PHA.matrix_world.copy(); P["a"]["root"].location = AWAY
UPW = V(-0.05, -0.33, 1.16); PHW, _ = home.hold_phone(P["aw"]["rig"], P["aw"]["R"], UPW, (0.0, -0.02, 1.50), P["aw"]["root"], U("page"), name="wphone", emit=1.0)

def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else V(*[x + (y - x) * u for x, y in zip(a, b)])
def loc_in(r, rz, p): return Matrix.Rotation(-rz, 3, "Z") @ (Vector(p) - Vector(r))
def polyat(p, u): f = min(1.0, max(0.0, u)) * (len(p) - 1); i = min(int(f), len(p) - 2); return p[i].lerp(p[i + 1], f - i)
# every cut sits just before the first word of its line
SHOTS = [("photo", 0.0), ("code", 1.10), ("pay", 2.70), ("grad", 4.60), ("p_hyd", 7.17), ("p_blr", 7.97), ("p_chn", 8.70), ("p_sph", 9.97), ("belt", 11.70), ("join", 13.13), ("lobby", 14.97), ("recruit", 16.53), ("resume", 17.93), ("puzzled", 19.27),
         ("tea", 20.57), ("comment", 21.57), ("link", 23.10), ("plan", 24.27), ("dm", 25.73), ("lab", 26.90), ("apply", 28.63), ("group", 30.03), ("office", 31.97), ("follow", 33.27)]
SHOTS = [(n, round(s * FPS) / FPS) for n, s in SHOTS]; CUTS = [s for _, s in SHOTS] + [DUR]; AT = dict(SHOTS); PHOTO = ("photo", "p_hyd", "p_blr", "p_chn", "p_sph")
PENV = V(0.34, 0.55, 0.76).normalized(); PENROT = PENV.to_track_quat("Z", "Y").to_euler(); FLIP = Matrix.Rotation(pi, 3, "Z")
def typ(o, T, k=0.0): return o + V(0.05, 0.25 + 0.006 * math.sin(T * 13 + k), WZ - 0.015 + 0.010 * abs(math.sin(T * 10 + k))), o + V(-0.16, 0.25 + 0.006 * math.sin(T * 12 + k), WZ - 0.015 + 0.010 * abs(math.sin(T * 11 + 1 + k)))
LEAN = V(0, -0.17, 0)
def sit(o): return o + V(0, 0.80, 0)


def state(T):
    i = max(k for k, (_, s) in enumerate(SHOTS) if T >= s - 1e-6); n, a = SHOTS[i]; b = CUTS[i + 1]; t = T - a; u = t / (b - a); e = 0.75 * u + 0.25 * u * u * (3 - 2 * u)
    st = dict(fst=4.0, world=0.22, p={}, stk=[HIDE] * 54, lap=HIDE, laprz=0.0, lap2=HIDE, lap2rz=0.0, cur=None, click=0.0, resume=HIDE, resrz=0.0, circ=0.0, plan=HIDE, ticks=[0] * 4, pen=None, badge=HIDE, cup=HIDE, caps=[(HIDE, (0, 0, 0))] * 9, boxx=0.0, scr=None, wph=False, bdg2=False); p = st["p"]
    if n in PHOTO: st["cam"] = (AO + V(0.3, -1.3, 1.4), AO + V(0, 0.8, 1.2), 40)
    elif n == "code":                      # she writes code, the real logo behind her
        L, R = typ(AO, T); p["ks"] = (sit(AO) + LEAN, 0.0, L, R, (5 + 2 * math.sin(T * 3), 9)); st["cam"] = (lerp(AO + V(0.42, -1.65, 1.30), AO + V(0.32, -1.45, 1.29), e), AO + V(0.02, 0.8, 1.32), 37)
    elif n == "pay":                       # 54 bundles land, tier by tier
        st["world"] = 0.08; st["fst"] = 5.6
        for k in range(54): w = min(1.0, max(0.0, (t + 0.16 - (k % 6) * 0.13 - (k // 6) * 0.018) / 0.20)); st["stk"][k] = slot(k) + V(0, 0, 0.55 * (1 - w * w)) if w > 0 else HIDE
        st["cam"] = (lerp(CO + V(0.42, -1.00, 0.52), CO + V(0.26, -0.92, 0.46), e), CO + V(0, 0.05, 0.125), 40)
    elif n == "grad":                      # caps go up on "2026"
        st["world"] = 1.35; st["fst"] = 5.6; t0 = 5.72 - a; up = ss(t0 - 0.32, t0, t); hold = ss(t0 - 0.62, t0 - 0.30, t)
        for j, (k, x, y) in enumerate((("aw", 0.0, 0.0), ("cw", -0.62, 0.22), ("rw", 0.62, 0.26))):
            r0 = CP + V(x, y, 0); q = lerp(lerp(V(-0.13, -0.30, 1.12), V(-0.12, -0.30, 0.98), hold), V(-0.17, -0.12, 1.86), up); pr = V(-q.x, q.y, q.z); p[k] = (r0, 0.0, r0 + pr, r0 + q, (lerp(0, -20, up), 0)); hc = r0 + V(0, q.y - 0.05, q.z + 0.05); w = t - t0 - 0.02 * j
            st["caps"][j] = (hc, (0.5 * (1 - up), 0, 0)) if w < 0 else (r0 + V(0.10 * w * (j - 1), -0.17 - 0.05 * w, 1.91 + 2.5 * w - 1.9 * w * w), (w * (2.2 + j), w * (1.4 - j), w * 1.5))
        for j in range(3, 9):              # the rest of the class, below frame
            w = t - t0 - 0.05 * (j - 3); x = (-0.95, 0.90, -0.35, 0.42, -1.25, 1.3)[j - 3]
            if w > 0: st["caps"][j] = (CP + V(x + 0.08 * w, 0.5 + 0.25 * (j % 3), 1.35 + 3.1 * w - 1.9 * w * w), (w * (1.5 + 0.4 * j), w * (3.0 - 0.5 * j), w * 2))
        st["cam"] = (lerp(CP + V(0.35, -3.25, 0.95), CP + V(0.20, -3.05, 0.95), e), CP + V(0.0, 0.1, 1.72), 32)
    elif n == "belt": st["boxx"] = t * 0.55; st["fst"] = 3.2; st["cam"] = (lerp(CV + V(1.25, -1.60, 1.30), CV + V(0.95, -1.55, 1.27), e), CV + V(-0.12, 0.3, 1.13), 38)
    elif n == "join":                      # HR hands over the badge and a new laptop
        w = ss(0.10, 0.85, t); q = lerp(AO + V(0.02, 0.22, TOP), AO + V(0.02, -0.10, TOP), w); p["h"] = (sit(AO) - V(0, 0.12, 0), 0.0, AO + V(0.30, 0.26, WZ), q + V(-0.17, 0.16, 0.05), (10, 0)); st["lap2"] = q + V(0, 0.10, 0); st["lap2rz"] = pi; st["badge"] = q + V(0.25, 0.02, 0.003)
        g = ss(0.95, 1.45, t); p["ks"] = (AO + V(0, -0.80, 0), pi, AO + V(-0.24, -0.36, WZ), lerp(AO + V(0.30, -0.40, WZ), q + V(0.27, -0.10, 0.055), g), (12, 0)); st["cam"] = (lerp(AO + V(1.75, -2.05, 1.62), AO + V(1.60, -1.85, 1.58), e), AO + V(0.0, 0.05, 1.18), 39)
    elif n == "lobby": st["bdg2"] = True; r0 = LB + V(0, 0.2, 0); p["kw"] = (r0, 0.0, None, None, (-3, lerp(-8, 3, ss(0.1, 0.9, t)))); st["cam"] = (lerp(LB + V(0.30, -2.60, 1.30), LB + V(0.18, -2.30, 1.32), e), LB + V(0, 0.6, 1.62), 36)
    elif n in ("recruit", "resume"):
        q = NO + V(0.02, 0.12, Z0); st["resume"] = q; st["resrz"] = pi; p["h"] = (sit(NO) - V(0, 0.10, 0), 0.0, q + V(0.15, 0.06, 0.045), q + V(-0.17, 0.10, 0.05), (16, 0))
        if n == "recruit": st["resume"] = NO + V(0.0, 0.16, Z0); p["h"] = (*p["h"][:4], (15 + 7 * math.sin(t * 6.5) * ss(0.35, 0.6, t), 0)); st["cam"] = (lerp(NO + V(-0.62, -1.42, 1.42), NO + V(-0.48, -1.26, 1.38), e), NO + V(0.03, 0.55, 1.16), 36)
        else:
            w = ss(0.15, 0.95, t); st["circ"] = w; tip = q + FLIP @ polyat(circ, w); st["pen"] = tip + V(0, 0, 0.0) + V(-0.09, 0.09, 0.03) * ss(1.0, 1.28, t); p["h"] = (*p["h"][:3], st["pen"] + PENV * 0.075 + V(-0.075, 0.085, 0.015), (18, 0)); st["cam"] = (lerp(q + V(0.05, 0.22, 0.47), q + V(0.03, 0.17, 0.41), e), q + V(0.012, -0.045, 0), 36); st["fst"] = 7
    elif n == "puzzled":
        st["lap"] = SO + V(0, 0.02, TOP); p["a"] = (sit(SO), 0.0, SO + V(0.20, 0.28, WZ), sit(SO) + V(-0.075, -0.165, 1.075), (7, 9 * math.sin(t * 5.2) * ss(0.1, 0.4, t))); st["cam"] = (lerp(SO + V(0.36, -1.28, 1.32), SO + V(0.28, -1.12, 1.30), e), SO + V(0, 0.8, 1.12), 38)
    elif n == "tea":                       # his sister puts a cup of tea on the desk
        st["lap"] = SO + V(0, 0.02, TOP); w = ss(0.0, 0.42, t); c = lerp(SO + V(0.56, 0.20, TOP + 0.20), SO + V(0.36, 0.14, TOP), w); st["cup"] = c; g = ss(0.50, 0.85, t); hnd = c + V(0.105, 0.05, 0.075) + V(0.12, 0.06, 0.12) * g; r0 = SO + V(0.92, 0.52, 0)
        p["cw"] = (r0, -0.95, None, hnd, (12, 14)); p["a"] = (sit(SO), 0.0, SO + V(0.16, 0.32, WZ), SO + V(-0.16, 0.30, WZ), (lerp(8, -10, ss(0.2, 0.7, t)), lerp(0, 34, ss(0.15, 0.6, t)))); st["cam"] = (lerp(SO + V(-0.34, -2.0, 1.45), SO + V(-0.28, -1.82, 1.43), e), SO + V(0.40, 0.6, 1.15), 38)
    elif n in ("comment", "dm", "follow"):
        p["a"] = (sit(SO), 0.0, SO + V(0.18, 0.30, WZ), "up", (14, 0)); st["lap"] = SO + V(0, 0.02, TOP)
        st["scr"] = f"cm{sum(T >= x for x in (21.66, 21.80, 21.94))}" if n == "comment" else f"dm{sum(T >= x for x in (25.80, 26.10))}" if n == "dm" else f"fo{int(T >= 33.62)}"
        c = PAM.translation; nz = (PAM.to_3x3() @ V(0, 0, 1)).normalized(); up = (PAM.to_3x3() @ V(0, 1, 0)).normalized(); sd = (PAM.to_3x3() @ V(1, 0, 0)).normalized(); s_ = {"comment": 0.05, "dm": -0.06, "follow": 0.02}[n]
        st["cam"] = (c + nz * lerp(0.335, 0.305, e) + sd * s_ + up * (0.02 if n != "follow" else -0.03), c + up * 0.002, 43); st["fst"] = 5.6
    elif n in ("link", "apply"):           # the real amazon.jobs page
        st["lap"] = SO + V(0, 0.02, TOP); c = SO + V(0, -0.02, TOP + 0.122); p["a"] = (sit(SO) + V(0, 0.35, 0), 0.0, SO + V(0.14, 0.42, WZ), SO + V(-0.01, 0.235, TOP + 0.045), (10, 0)); B_ = (0.833, 0.234)
        if n == "link": st["cam"] = (lerp(c + V(0.12, 0.62, 0.20), c + V(0.07, 0.47, 0.13), e), c + V(0.0, 0, 0.002), 33); st["cur"] = pg(0.60, 0.62)
        else: w = ss(0.05, 0.62, t); st["cur"] = pg(lerp(0.52, B_[0], w), lerp(0.62, B_[1] + 0.01, w)); st["click"] = ss(0.64, 0.74, t); d = pg(*B_); st["cam"] = (lerp(c + V(0.0, 0.38, 0.09), c + V(-0.045, 0.285, 0.07), e), c + V(lerp(-0.02, -0.055, e), 0, lerp(0.02, 0.035, e)), 34)
        st["fst"] = 7
    elif n == "plan":
        q = SO + V(0.02, 0.10, Z0); st["plan"] = q; st["planrz"] = pi; k_ = (0.12, 0.40, 0.68, 0.96); tk = [ss(x, x + 0.20, t) for x in k_]; st["ticks"] = tk; j = sum(t >= x + 0.20 for x in k_); j = min(j, 3); mv = ss(k_[j] - 0.08, k_[j], t) if j else 1; pt = polyat(TKP[j], tk[j]) if tk[j] > 0 or not j else polyat(TKP[j - 1], 1).lerp(polyat(TKP[j], 0), mv) + V(0, 0, 0.012 * math.sin(pi * mv))
        st["pen"] = q + FLIP @ pt + V(-0.07, 0.05, 0.03) * ss(1.20, 1.44, t); p["a"] = (sit(SO), 0.0, SO + V(0.22, 0.30, WZ), st["pen"] + PENV * 0.075 + V(-0.075, 0.085, 0.015), (16, 0)); st["cam"] = (lerp(q + V(0.03, 0.27, 0.57), q + V(0.0, 0.24, 0.53), e), q + V(0.006, 0.005, 0), 44); st["fst"] = 7
    elif n in ("lab", "office"):           # first applying, later working there together
        O = LO if n == "lab" else AO; w_ = ("a", "cs", "r") if n == "lab" else ("ks", "a", "r")
        for k, dx, dy, j in zip(w_, (0, -0.92, 0.92), (0, 1.75, 1.75), (0, 1.3, 2.6)): o = O + V(dx, dy, 0); L, R = typ(o, T, j); p[k] = (sit(o) + LEAN, 0.0, L, R, (6 + 2 * math.sin(T * 2.6 + j), 7))
        if n == "lab": st["cam"] = (lerp(O + V(0.45, -2.15, 1.95), O + V(0.28, -2.0, 1.92), e), O + V(0.0, 1.35, 1.08), 31)
        else: p["ks"] = (*p["ks"][:4], (lerp(6, -2, ss(0.2, 0.7, t)), lerp(8, 0, ss(0.2, 0.7, t)))); st["cam"] = (lerp(O + V(-0.40, -2.05, 1.60), O + V(-0.20, -2.25, 1.62), e), O + V(0.0, 1.2, 1.36), 31)
        st["fst"] = 5.6
    elif n == "group":                     # three friends look at one phone
        st["world"] = 1.35; st["wph"] = True; r0 = CP + V(0, -3, 0); p["aw"] = (r0, 0.0, None, "upw", (15, 0)); p["cw"] = (r0 + V(-0.43, 0.06, 0), 0.55, None, None, (16, 14)); lf = ss(0.55, 1.1, t); p["rw"] = (r0 + V(0.46, 0.08, 0), -0.55, None, None, (lerp(17, 8, lf), -14)); st["cam"] = (lerp(r0 + V(0.42, -2.05, 1.52), r0 + V(0.28, -1.78, 1.50), e), r0 + V(0, 0, 1.36), 31); st["fst"] = 2.8
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=2.8); sc.camera = cam; bg = sc.world.node_tree.nodes["Background"]; PEN.rotation_euler = PENROT; last = {}; CF = {int(round(c * FPS)) + 1 for c in CUTS[1:-1]}
def key(o, attr, val, f):
    k = (o.as_pointer(), attr); v = tuple(val) if hasattr(val, "__len__") else val
    if k in last and last[k][0] == v and f not in CF: return
    if k in last and last[k][1] < f - 1 and attr != "hide_render": o.keyframe_insert(attr, frame=f - 1)
    setattr(o, attr, val); o.keyframe_insert(attr, frame=f); last[k] = (v, f)
FIN = [(pb, tuple(pb.rotation_euler)) for s in "R" for r_ in ("a", "h") for pb in P[r_]["rig"].pose.bones if pb.name.startswith("finger") and pb.name.endswith("." + s)]
for r_ in ("a", "h"): curl_fingers(P[r_]["rig"], "R", 0.55, 0.8)
FING = [(pb, a, tuple(pb.rotation_euler)) for pb, a in FIN]; CUR.rotation_euler = RING.rotation_euler = (pi / 2, 0, pi)
P0 = {(k, s): P[k]["pole"][s].location.copy() for k in P if "pole" in P[k] for s in "LR"}
BXS = [-7.0 + i * 0.72 for i in range(16)]
for f in range(1, N + 1):
    T = (f - 1) / FPS; st = state(T); n = [m for m, s in SHOTS if T >= s - 1e-6][-1]; cl, lk, lens = st["cam"]; cl, lk = Vector(cl), Vector(lk)
    cam.location = cl; S.aim(cam, lk); key(cam, "location", cl, f); key(cam, "rotation_euler", cam.rotation_euler.copy(), f); key(cam.data, "lens", lens, f); key(cam.data.dof, "focus_distance", (lk - cl).length if n not in ("link",) else (lk - cl).length, f); key(cam.data.dof, "aperture_fstop", st["fst"], f)
    bg.inputs[1].default_value = st["world"]; bg.inputs[1].keyframe_insert("default_value", frame=f); key(SUN.data, "energy", 4.0 if st["world"] > 0.9 else 0.0, f)
    for k, b in enumerate(STK): key(b, "location", st["stk"][k], f)
    for o, k in ((LAP, "lap"), (LAP2, "lap2"), (RESM, "resume"), (PLAN, "plan"), (BADGE, "badge"), (CUP, "cup")): key(o, "location", st[k], f)
    key(LAP2, "rotation_euler", (0, 0, st["lap2rz"]), f); key(RESM, "rotation_euler", (0, 0, st["resrz"]), f); key(PLAN, "rotation_euler", (0, 0, st.get("planrz", 0)), f); key(PEN, "location", st["pen"] or HIDE, f)
    key(CIRC.data, "bevel_factor_end", st["circ"], f); key(CIRC, "hide_render", st["circ"] <= 0, f)
    for k in range(4): key(TK[k].data, "bevel_factor_end", st["ticks"][k], f); key(TK[k], "hide_render", st["ticks"][k] <= 0, f)
    key(CUR, "location", st["cur"] or HIDE, f); key(CUR, "hide_render", st["cur"] is None, f); key(RING, "location", pg(0.833, 0.234), f); key(RING, "hide_render", st["click"] <= 0, f)
    for k, c in enumerate(CAPS): key(c, "location", st["caps"][k][0], f); key(c, "rotation_euler", st["caps"][k][1], f)
    if n == "belt" or f == 1 or f in CF:
        for x0, b in zip(BXS, BOX): key(b, "location", (x0 + 1.2 + st["boxx"], 0, OS_.BELT_Z), f)
    for m, q in SCRS.items(): key(q, "hide_render", m != st["scr"], f)
    for o in PHA.children:
        if ".body" in o.name: key(o, "hide_render", st["scr"] is None, f)
    for o in PHW.children: key(o, "hide_render", not st["wph"], f)
    for o in BADGE2.children: key(o, "hide_render", not st["bdg2"], f)
    for k, q in P.items():
        at, rz, L, R, hd = st["p"].get(k, (AWAY, 0.0, None, None, (0, 0))); key(q["root"], "location", at, f); key(q["root"], "rotation_euler", (0, 0, rz), f); key(q["rig"].pose.bones["head"], "rotation_euler", (math.radians(hd[0]), math.radians(hd[1]), 0), f)
        for s, h in (("L", L), ("R", R)): key(q[s], "location", q["rest"][s] if h is None else UPS if isinstance(h, str) and h == "up" else UPW if isinstance(h, str) else loc_in(at, rz, h), f)
    for pb, a_, g_ in FING:
        w_ = g_ if n in ("resume", "plan") else a_
        if pb.name == "finger1-1.R" and n in ("comment", "dm", "follow") and pb.id_data == P["a"]["rig"]: w_ = (math.radians(60), 0, 0)      # thumb behind the phone, screen stays clear
        key(pb, "rotation_euler", w_, f)
def _top(o):
    while o.parent: o = o.parent
    return o
HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE"]
BADGE2.location = V(*[float(v) for v in os.environ.get("BDG", "0,-0.155,1.16").split(",")])
SETS = [o for o in bpy.data.objects if o.parent is None and o.type == "EMPTY" and o.name in ("amz", "nova", "lab", "study", "campus", "conv", "lobby")]; SETC = [(o, [c for c in o.children_recursive if c.type in ("MESH", "FONT", "CURVE", "LIGHT")]) for o in SETS]
for f in sorted({1} | CF):
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40; o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
    for o, cs in SETC:
        h = (o.location - cp).length > 100
        for c in cs:
            if c.name.startswith("bx") and False: continue
            c.hide_render = h; c.keyframe_insert("hide_render", frame=f)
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
S.render_settings(1080, 1920, samples=int(args[1]) if len(args) > 1 else 12, fast=True, motion_blur=False); S.haze(color=(0.80, 0.84, 0.90), amount=0.22)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "job01"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100")); which = args[0] if args else "mid"
ISP = lambda T: [m for m, s in SHOTS if T >= s - 1e-6][-1] in PHOTO
if which.startswith("all"): frames = [f for f in range(1, N + 1) if not ISP((f - 1) / FPS)]
elif which.startswith("mid"): frames = [int((a + (b - a) * 0.62) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:]) if n not in PHOTO]
else: frames = [int(round(float(v) * FPS)) + 1 for v in which[2:].split(",")]
if ":" in which and which[0] != "t": k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p
    if os.environ.get("THT"):                 # try thumb poses
        for q_, v in enumerate(os.environ["THT"].split(";")):
            bn, x, y, z = v.split(","); rg_ = P["a"]["rig"]; pb = rg_.pose.bones[bn + ".R"]
            pb.rotation_euler = [math.radians(float(c)) for c in (x, y, z)]; pb.keyframe_insert("rotation_euler", frame=f); sc.frame_set(f)
            bpy.context.view_layer.update(); sc.render.filepath = p.replace(".png", f"_{q_}.png"); bpy.ops.render.render(write_still=True)
        continue
    bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
