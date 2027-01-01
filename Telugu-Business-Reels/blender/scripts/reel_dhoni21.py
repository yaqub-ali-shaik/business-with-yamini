"""Reel 21 "Dhoni: 15 -> 4 crores" (39.04 s, audio/dhoni/r21.wav). IPL/Rapido 3D look, 16 shots cut on the words.
One money bundle = 1 crore in every shot. Numbers: numbers_dhoni21.py. Screens: make_ui_dhoni21.py. No captions, music or SFX.
Blender -b --python reel_dhoni21.py -- [mid | mid:0/2 | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, bmesh, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, cricket, home, auction as AU
from people import make_person
from auto import mat_simple, cylinder, rounded_box
from props import img_mat, quad, UI
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; N = 1173; DUR = N / FPS
SHOTS = [("jad", 0.0), ("dho", 2.93), ("both", 4.40), ("rule", 5.70), ("hall", 7.15), ("shelf", 9.75), ("five", 12.0), ("row", 15.2),
         ("cheap", 17.15), ("cups", 19.65), ("fall", 22.15), ("big", 24.65), ("total", 26.10), ("retire", 30.15), ("mentor", 32.02), ("sofa", 33.9), ("cta", 36.6)]
SHOTS = [(n, round(a * FPS) / FPS) for n, a in SHOTS]; AT = dict(SHOTS); CUTS = [a for _, a in SHOTS] + [DUR]
t_build = time.time(); S.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
U = lambda n: os.path.join(UI, n + ".png"); R = lambda n: U("r21_" + n)


def V(*a): return Vector(a)
def link(o): sc.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))


GROUP = []
def snap(): return set(bpy.data.objects)
def group(before, shots): g = [o for o in bpy.data.objects if o not in before]; GROUP.append((g, set(shots))); return g


def screen(name, path, e):                      # a lit LED picture: no lamp glare on the photo
    m = img_mat(name, path, rough=1.0, emit=e); b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; return m


note = None
def money(name, loc, s=1.0, rz=0.0):
    global note
    note = note or img_mat("m_note", U("b19_note"), rough=0.8)
    b = AU.brick(name, loc); b.scale = (s,) * 3; b.rotation_euler = (0, 0, rz); quad(name + ".n", 0.158, 0.068, note, b, (0, 0, 0.0174), (0, 0, 0)); return b


# ---------------- stadium in CSK yellow ----------------
P = cricket.stadium("csk"); A, B = cricket.A, cricket.B; top_s, top_z = P["top"]; rowgeo = P["rowgeo"]
EMITS = [(bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], v) for n, v in (("led", 2.2), ("roof_lamp", 6.0), ("facade_light", 4.0), ("city_win", 1.2)) if n in bpy.data.materials]
FLOODS = [bpy.data.objects[f"flood{k}"].data for k in range(6)]
SUN = S.sun(elev=46, azim=28, energy=0.0); SUN0 = SUN.rotation_euler.copy()
w = sc.world; wn, wl = w.node_tree.nodes, w.node_tree.links
env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(S.HDRI, "kloofendal_48d_partly_cloudy_puresky_2k.hdr"), check_existing=True)
bg2 = wn.new("ShaderNodeBackground"); wl.new(env.outputs[0], bg2.inputs[0]); mixs = wn.new("ShaderNodeMixShader"); out = [n for n in wn if n.type == "OUTPUT_WORLD"][0]
wl.new(wn["Background"].outputs[0], mixs.inputs[1]); wl.new(bg2.outputs[0], mixs.inputs[2]); wl.new(mixs.outputs[0], out.inputs["Surface"]); DAYMIX = mixs.inputs[0]
SCRP = V(0, -B * 1.19, top_z + 11.0); cricket.big_screen(R("big"), tuple(SCRP), math.pi, w=18.0, h=15.0)
steel = mat_simple("st_w", (0.82, 0.83, 0.86), rough=0.35, metal=0.2, coat=0.4); blk = mat_simple("pl_blk", (0.03, 0.035, 0.06), rough=0.25, coat=0.6)

# hook set on the outfield: two tall LED panels, money in front (18 bundles vs 4)
SET = V(0, 26, 0); BS = 2.0; bh = AU.BRICK[2] * BS; b0 = snap(); JB, DB = [], []
for who, sx, n_, L in (("jadeja", -1.12, 18, JB), ("dhoni", 1.12, 4, DB)):
    S.box("lp_f", (2.08, 0.16, 3.08), blk, SET + V(sx, .1, 2.0)); quad("lp_" + who, 2.0, 3.0, screen("lp_" + who, R(who), 1.0), None, SET + V(sx, 0, 2.0), (math.pi / 2, 0, 0))
    S.box("lp_p", (.62, .5, .42), blk, SET + V(sx, -1.0, .21))
    for i in range(n_): L.append((money(f"{who}{i}", SET + V(sx, -1.0, .42 + bh * (i + .5)), BS, .05 * math.sin(i * 2.1)), .42 + bh * (i + .5)))
AU.light("set_key", "AREA", SET + V(-1.5, -4.5, 3.6), 260, size=2, col=(1, .93, .82), look=SET + V(0, -1, .9)); AU.light("set_rim", "AREA", SET + V(2.4, -.5, 2.6), 90, size=1, col=(1, .85, .5), look=SET + V(0, -1, .8)); group(b0, ["jad", "dho", "both"])

# 200 bundles in front of the big screen
b0 = snap(); TO = V(0, -14, 0); TS = 5.0; TB = []
S.box("tot_base", (5.0, 2.2, .3), blk, TO + V(0, 0, .15))
for lay in range(10):
    for r_ in range(4):
        for c_ in range(5):
            z = .3 + AU.BRICK[2] * TS * (lay + .5); TB.append((money(f"tb{len(TB)}", TO + V((c_ - 2) * .165 * TS, (r_ - 1.5) * .073 * TS, z), TS, .012 * math.sin(len(TB) * 1.7)), z))
AU.light("tot_key", "AREA", TO + V(-5, 8, 6), 2600, size=4, col=(1, .93, .82), look=TO + V(0, 0, 1)); group(b0, ["total"])

# two World Cups on plinths
b0 = snap(); CU = V(0, -4, 0); CUP = []; gold = mat_simple("eng", (1.0, .74, .30), rough=.3, metal=.8, emit=(1, .7, .25), emit_strength=.5); fnt = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "NumHeavy.ttf"))
for k, yr in enumerate(("2007", "2011")):
    x = .52 - 1.04 * k; S.box("cu_p", (.62, .62, .9), blk, CU + V(x, 0, .45)); CUP.append(AU.trophy(f"cup{k}", CU + V(x, 0, .9)))
    cu = bpy.data.curves.new("yr", "FONT"); cu.body = yr; cu.font = fnt; cu.size = .2; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .008; o = link(bpy.data.objects.new("yr", cu)); o.data.materials.append(gold); o.location = CU + V(x, .318, .62); o.rotation_euler = (math.pi / 2, 0, math.pi)
AU.light("cu_key", "AREA", CU + V(1.6, 2.6, 2.9), 420, size=1.6, col=(1, .92, .8), look=CU + V(0, 0, 1.3)); AU.light("cu_f", "AREA", CU + V(-1.4, 3, 1.5), 90, size=1.6, look=CU + V(0, 0, 1.2)); group(b0, ["cups"])

# retire: bat against the stumps, gloves and ball put down
b0 = snap(); RT = V(0, -10.06, 0); wood = mat_simple("bat_wood", (0.78, 0.66, 0.46), rough=0.5, coat=0.2); grip = mat_simple("bat_grip", (0.03, 0.03, 0.12), rough=0.8)
BT = link(bpy.data.objects.new("rbat", None)); rounded_box("rb.b", (.108, .045, .56), .014, [wood], BT, loc=(0, 0, .28)); cylinder("rb.h", .017, .30, [grip], BT, loc=(0, 0, .70), segs=20)
BT.location = RT + V(.05, .27, .02); BT.rotation_euler = (math.radians(17), math.radians(-5), 0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.036, segments=40, ring_count=20, location=RT + V(-.20, .42, .052)); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(mat_simple("ball_w", (.85, .84, .8), rough=.35, coat=.5))
SPOT = AU.light("rt_spot", "SPOT", RT + V(1.4, 3.0, 5.0), 2600, size=.3, col=(1, .9, .72), look=RT + V(0, .1, .3), spot=22); group(b0, ["retire"])

# fans in the stand
def stand_pt(k, ang, dz=0.0, out=0.0):
    s_, z_ = rowgeo(k); return V(A * (s_ + out) * math.cos(ang), B * (s_ + out) * math.sin(ang), z_ + dz)


SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo")
ANG = -1.95; FANS = []; c0 = stand_pt(3, ANG); CR = bpy.data.objects["crowd"]; bm = bmesh.new(); bm.from_mesh(CR.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - c0).length < 4.6], context="VERTS"); bm.to_mesh(CR.data); bm.free()
for i, (k, da) in enumerate(((2, -.012), (2, .0), (2, .013), (3, -.007), (3, .007), (3, .020), (4, .001))):
    r, ob, T_ = cricket.player("csk", f"fan{i}", skin=SK[i % 3], hair=HR[(i + i // 3) % 3], age=0.40 + 0.07 * (i % 4)); ob.scale = (0.94 + 0.03 * ((i * 3) % 5),) * 3; p = stand_pt(k, ANG + da, 0, 0.006)
    ob.location = p; ob.rotation_euler = (0, 0, math.atan2(-p.x / A ** 2, p.y / B ** 2)); FANS.append((r, ob, T_))
fr, fo, ft = FANS[4]; ft["R"].location = (-0.18, -0.12, 1.62); bpy.context.view_layer.update(); b0 = snap()
FLAG = link(bpy.data.objects.new("flag", None)); cylinder("flag_pole", 0.012, 1.7, [mat_simple("pole_blk", (0.05,) * 3, rough=0.4)], FLAG, loc=(0, 0, 0.6))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=24, size=1.0); cloth = bpy.context.object; cloth.scale = (1.2, 0.8, 1); cloth.rotation_euler = (math.pi / 2, 0, 0); cloth.location = (0.62, 0, 1.05); cloth.parent = FLAG
cloth.data.materials.append(img_mat("flag_img", R("flag"), rough=0.8, emit=0.15))
for poly in cloth.data.polygons: poly.use_smooth = True
wv = cloth.modifiers.new("wave", "WAVE"); wv.use_normal = True; wv.use_y = False; wv.height = 0.06; wv.width = 0.35; wv.narrowness = 1.2; wv.speed = 0.04; wv.start_position_x = -0.6; wv.time_offset = -400
pm = fr.matrix_world @ fr.pose.bones["wrist.R"].matrix; FLAG.parent = fr; FLAG.parent_type = "BONE"; FLAG.parent_bone = "wrist.R"; bpy.context.view_layer.update()
FLAG.matrix_world = Matrix.Translation(pm.translation) @ fo.matrix_world.to_3x3().to_4x4(); group(b0, ["cta"])
AU.light("fan_l", "AREA", tuple(stand_pt(0, ANG, 5.0, -0.06)), 900, size=4, col=(1, .95, .9), look=tuple(stand_pt(3, ANG, 1.2)))

# players on the field: the No. 7 in India blue, the No. 7 in CSK yellow, four newcomers
IND = cricket.player("ind7", "ind7", skin=SK[1], hair=HR[0], age=.6); IND[1].location = (0, -4, .02); IND[1].rotation_euler = (0, 0, 0)
SEV = cricket.player("csk7", "sev", skin=SK[1], hair=HR[0], age=.62); NEW = [cricket.player("csk", f"new{i}", skin=SK[i % 3], hair=HR[(i + 1) % 3], age=.34 + .02 * i) for i in range(4)]
FY = 8.0; ROWX = [-1.56, -.78, .78, 1.56]
b0 = snap(); AU.light("row_l", "AREA", (-2.5, FY + 4.5, 4), 420, size=2.5, col=(1, .95, .88), look=(0, FY, 1.2)); AU.light("row_b", "AREA", (2.5, FY - 4.5, 4), 420, size=2.5, col=(1, .95, .88), look=(0, FY, 1.2)); group(b0, ["row", "mentor"])

# ---------------- auction hall (x = 1000): CSK table ----------------
b0 = snap(); HP = AU.hall()
for o in [o for o in bpy.data.objects if o not in b0]:
    if o.parent is None: o.location.x += 1000
for o in HP["screens"].values(): bpy.data.objects.remove(o, do_unlink=True)
quad("led.r21", 12.6, 5.25, img_mat("r21_hall", R("hall"), rough=.3, emit=1.7), None, (1000, 12.6, 4.1), (math.pi / 2, 0, 0))
HX, HY = 1000 + HP["tables"]["csk"][0], HP["tables"]["csk"][1]; SUIT = ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]; SUITS = []
for k, (dx, age, sk, hr) in enumerate(((-0.8, 0.72, SK[1], HR[0]), (0.0, 0.5, SK[0], HR[1]), (.8, .6, SK[2], HR[2]))):
    _, r = make_person({"name": f"su{k}", "age": age, "weight": 0.55, "skin": sk, "hair": hr, "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": SUIT})
    T = home.seat(r, (HX + dx, HY - 0.75), facing=math.pi, seat_z=0.49); T["L"].location = (0.16, -0.42, 0.80); T["R"].location = (-0.16, -0.42, 0.80); SUITS.append((r, T))
CH = [money(f"ch{i}", V(HX + (i % 2 - .5) * .27, HY + .20, .76 + .0255 + .051 * (i // 2)), 1.5, .04 - .07 * (i % 2)) for i in range(4)]
AU.light("ch_key", "AREA", (HX - .9, HY + 1.7, 2.5), 75, size=1, col=(1, .92, .8), look=(HX, HY - .4, 1.0)); GROUP.append((sum(([c] + list(c.children_recursive) for c in CH), []), {"cheap"}))

# ---------------- home (2000) ----------------
HM = home.living_room((2000.0, 0.0), tv_images=("r21_tv",)); HM["tv_light"].data.energy = 45; HM["tv_light"].data.color = (.6, .7, 1); H = lambda x, y, z: (2000 + x, y, z)
AU.light("homewarm", "AREA", H(0.9, 1.4, 2.6), 90, size=1.2, col=(1, .84, .66), look=H(0, -1, .8)); SIT = []
for k, (sx, age, sk, hr) in enumerate(((-1, 0.46, SK[0], HR[0]), (1, 0.6, SK[1], HR[2]))):
    _, r = make_person({"name": f"hf{k}", "age": age, "weight": 0.55, "muscle": 0.55, "skin": sk, "hair": hr, "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"]})
    cricket.apply_kit(r, "csk"); SIT.append((r, home.seat(r, (2000 + sx * 0.34, -1.02), facing=math.pi)))
    for sd in "LR": bpy.data.objects[f"{r.name}.footIK.{sd}"].location.y = -.60          # feet on the rug, in front of the sofa
    hb = r.pose.bones["head"]; hb.rotation_mode = "XYZ"; hb.rotation_euler = (math.radians(14), math.radians(sx * 26), 0)
UP = (-0.16, -0.36, 1.00); PHN, _ = home.hold_phone(SIT[0][0], SIT[0][1]["R"], UP, (-.12, -0.02, 1.24), SIT[0][1]["root"], R("dhoni"), name="fphone", emit=1.0)

# ---------------- 12 -> 4 desk (3000), rule book (3400), old rule shelf (4000) ----------------
AU.desk((3000.0, 0.0)); CO = V(3000, 0, .775); FB = []; b0 = snap(); quad("fall_scr", 2.4, 3.0 * .8, screen("fall_scr", R("big"), .8), None, CO + V(0, 1.6, .75), (math.pi / 2, 0, 0)); fh = AU.BRICK[2] * 1.5
for i in range(12): FB.append(money(f"fb{i}", CO + V(-.22, 0, fh * (i + .5)), 1.5, .04 * math.sin(i * 1.9)))
CRT = CO + V(.42, .05, 0); AU.crate("csk_crate", CRT, U("placard_csk"))
AU.desk((3400.0, 0.0), size=(1.8, 1.1)); BK = link(bpy.data.objects.new("book", None)); BK.location = (3400, 0, .775); paper = mat_simple("pages", (.80, .74, .60), rough=.9, bump=.4, bump_scale=300); lea = mat_simple("lea", (.02, .04, .16), rough=.45, coat=.3)
rounded_box("bk.p", (.29, .41, .065), .004, [paper], BK, loc=(.004, 0, .042)); [rounded_box("bk.c", (.31, .435, .008), .003, [lea], BK, loc=(0, 0, z)) for z in (.005, .079)]; rounded_box("bk.s", (.010, .435, .08), .004, [lea], BK, loc=(-.152, 0, .042)); quad("bk.t", .30, .42, img_mat("bk_t", R("cover"), rough=.4, emit=.12), BK, (0, 0, .0836), (0, 0, 0))
AU.light("bk_l", "SPOT", (3400.7, -.5, 2.3), 70, size=.2, col=(1, .84, .6), look=(3400, 0, .8), spot=30)
SH = V(4000, 0, 0); wd = S.pbr("fine_grained_wood", scale=.7, tint=(.42, .26, .16)); S.box("sh_b", (3.2, .05, 3.4), wd, SH + V(0, .33, 1.7)); SPN = {}
for z in (.55, 1.05, 1.55, 2.05): S.box("sh_s", (3.2, .36, .035), wd, SH + V(0, .15, z))
yrs = list(range(2008, 2025))
for r_, z in enumerate((.568, 1.068, 1.568)):
    for i in range(17):
        y = yrs[(i + 5 * r_) % 17] if r_ != 1 else yrs[(i - 8) % 17]; e = link(bpy.data.objects.new(f"vol{r_}_{i}", None)); e.location = SH + V((i - 8) * .083, .13, z); hh = .39 + .02 * math.sin(i * 2.3 + r_)
        rounded_box("vb", (.074, .24, hh), .006, [mat_simple("vol_b", (.10, .07, .06), rough=.7)], e, loc=(0, 0, hh / 2)); quad("vs", .072, hh - .01, img_mat(f"sp{y}", R(f"spine{y}"), rough=.6, emit=.05) if r_ == 1 else img_mat(f"spp{y % 6}", R(f"plain{y % 6}"), rough=.6), e, (0, -.1207, hh / 2), (math.pi / 2, 0, 0))
        if r_ == 1 and y == 2008: OLD = e
AU.light("sh_k", "AREA", SH + V(-1.0, -1.6, 2.4), 30, size=.8, col=(1, .82, .58), look=SH + V(0, 0, 1.25)); AU.light("sh_r", "SPOT", SH + V(.6, -1.8, 2.2), 60, size=.1, col=(1, .9, .7), look=SH + V(0, -.05, 1.28), spot=14)


# ---------------- timeline ----------------
def shot(T):
    k = max(i for i, (_, a) in enumerate(SHOTS) if T >= a - 1e-4); return SHOTS[k][0], T - CUTS[k], (T - CUTS[k]) / (CUTS[k + 1] - CUTS[k])


def state(T):
    n, t, e = shot(T); s = {"n": n, "day": 0.0, "fst": 5.6, "dim": 1.0}
    if n == "jad": s["cam"] = (lerp(SET + V(-1.0, -5.0, 1.75), SET + V(-1.05, -4.5, 1.72), e), SET + V(-1.10, 0, 2.02), 30)
    elif n == "dho": s["cam"] = (lerp(SET + V(1.05, -4.6, 1.72), SET + V(1.08, -4.3, 1.72), e), SET + V(1.10, 0, 2.02), 30)
    elif n == "both": s["cam"] = (lerp(SET + V(0, -7.3, 1.9), SET + V(0, -7.0, 1.9), e), SET + V(0, 0, 2.2), 31); s["fst"] = 11
    elif n == "rule": s["cam"] = (lerp((3400.12, -.62, 1.62), (3400.06, -.48, 1.50), e), (3400, .01, .84), 36)
    elif n == "hall": s["cam"] = (lerp((HX + .3, HY - 3.0, 1.80), (HX + .9, HY - 2.6, 1.80), e), (1000 - 1.4, 12.6, 3.3), 25)
    elif n == "shelf": s["cam"] = (lerp(SH + V(.34, -1.50, 1.42), SH + V(.24, -1.22, 1.38), e), SH + V(.02, -.1, 1.27), 34); s["fst"] = 4
    elif n == "five": s["day"] = 1.0; s["cam"] = (lerp((.7, -.6, 1.55), (.35, -1.5, 1.60), e), (0, -10, 2.3), 30); s["fst"] = 8
    elif n == "row": s["cam"] = (lerp((-1.7, FY + 3.2, 1.65), (.1, FY + 3.5, 1.65), ss(0, 1, e)), lerp((-1.2, FY, 1.25), (0, FY, 1.35), ss(0, 1, e)), 32)
    elif n == "cheap": s["cam"] = (lerp((HX + .35, HY + 2.35, 1.42), (HX + .2, HY + 1.95, 1.36), e), (HX, HY - .35, 1.08), 32)
    elif n == "cups": s["cam"] = (lerp(CU + V(.35, 3.3, 1.12), CU + V(0, 2.9, 1.15), e), CU + V(0, 0, 1.45), 32); s["fst"] = 11
    elif n == "fall": s["cam"] = (lerp(CO + V(.18, -1.75, .62), CO + V(.12, -1.55, .58), e), CO + V(.09, 0, .36), 34)
    elif n == "big": s["cam"] = ((-3 + 2 * e, -22 - 3 * e, 3.0), (0, SCRP.y, SCRP.z - 3.2), 62); s["fst"] = 16
    elif n == "total": s["cam"] = (lerp(TO + V(3.2, 6.8, 1.7), TO + V(1.0, 9.6, 1.9), ss(0, 1, e)), lerp(TO + V(0, 0, 1.9), TO + V(0, 0, 3.5), ss(0, 1, e)), 30); s["fst"] = 11
    elif n == "retire": s["dim"] = 1 - .85 * ss(.5, 1.25, t); s["cam"] = (lerp(RT + V(.22, 2.9, .50), RT + V(.12, 2.5, .48), e), RT + V(0, 0, .98), 30)
    elif n == "mentor": s["cam"] = (lerp((1.05, FY + 3.3, 1.78), (.85, FY + 3.0, 1.76), e), (0, FY - .6, 1.42), 32)
    elif n == "sofa": s["cam"] = (lerp(H(.55, 1.45, 1.42), H(.30, 1.15, 1.36), e), H(.02, -1.0, .84), 36)
    else: s["cam"] = (tuple(stand_pt(1, ANG + .010, lerp(2.5, 2.25, e), -.036)), tuple(stand_pt(3, ANG + .004, 1.22)), 30); s["fst"] = 4
    return s


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=5.6); t0 = time.time(); _h = {}
def key(o, *paths, f):
    for p in paths: o.keyframe_insert(p, frame=f)
def hide(o, v, f):
    if _h.get(o.name) != v: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v
def hide_all(o, v, f):
    for x in [o] + list(o.children_recursive): hide(x, v, f)
def drop(T, a, z, h=1.0, d=.2): u = min(1.0, max(0.0, (T - a) / d)); return z + h * (1 - u * u)


CUPV = [19.75, 20.05]; FL0 = 23.0
for f in range(1, N + 1):
    T = (f - 1) / FPS; s = state(T); n = s["n"]; first = f == 1 or shot(T - 1 / FPS)[0] != n; cl, lk, lens = s["cam"]; cl = V(*cl); lk = V(*lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    foc = {"jad": SET + V(-1.1, -.5, 1.5), "dho": SET + V(1.1, -.5, 1.5), "five": V(0, -4, 1.4), "hall": V(HX, HY - .8, 1.2)}.get(n, lk)
    cam.data.dof.focus_distance = (foc - cl).length; cam.data.dof.aperture_fstop = s["fst"]; key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    d = s["day"]; DAYMIX.default_value = d; key(DAYMIX, "default_value", f=f); SUN.data.energy = 4.0 * d; key(SUN.data, "energy", f=f)
    SUN.rotation_euler = (SUN0.x, SUN0.y, SUN0.z + (2.4 * shot(T)[2] if n == "five" else 0)); key(SUN, "rotation_euler", f=f)
    for L in FLOODS: L.energy = cricket.FLOOD * (1 - d) * s["dim"]; key(L, "energy", f=f)
    for inp, nv in EMITS: inp.default_value = nv * (1 - .75 * d) * s["dim"]; key(inp, "default_value", f=f)
    if n in ("jad", "dho", "both"):
        for L_, a, st in ((JB, .35, .085), (DB, 3.05, .13)):
            for i, (b, z) in enumerate(L_): b.location.z = drop(T, a + i * st, z, .5, .16); key(b, "location", f=f); hide_all(b, T < a + i * st, f)
    if n == "total":
        for i, (b, z) in enumerate(TB): a = 26.15 + 2.75 * (i / 200) ** .8; b.location.z = drop(T, a, z, .9, .15); key(b, "location", f=f); hide_all(b, T < a, f)
    if n == "cups":
        for c, a in zip(CUP, CUPV): c.location.z = drop(T, a, .9, .5, .22); key(c, "location", f=f); hide_all(c, T < a, f)
    if n == "cheap":
        for i, c in enumerate(CH): a = 17.75 + i * .18; c.location.z = drop(T, a, .7855 + .051 * (i // 2), .5, .16); key(c, "location", f=f); hide_all(c, T < a, f)
    if n == "fall":
        for j, i in enumerate(range(11, 3, -1)):                    # the top eight slide off into the CSK purse
            a0 = CO + V(-.22, 0, fh * (i + .5)); lay, m_ = divmod(j, 2); b_ = CRT + V((m_ - .5) * .27, (.055 if lay % 2 else -.055) * 1.0, .022 + fh * (lay // 2 + .5)); u = ss(FL0 + j * .11, FL0 + .42 + j * .11, T)
            FB[i].location = a0.lerp(b_, u) + V(0, 0, .22 * math.sin(math.pi * u)); key(FB[i], "location", f=f)
    if n == "shelf": OLD.location = SH + V(0, .13 - .27 * ss(.35, 1.25, T - AT["shelf"]), 1.068); key(OLD, "location", f=f)
    wave = lambda i, w_=7.0: .5 + .5 * math.sin(T * w_ + i * 1.9)
    if n == "cta":
        for i, (rg, ob, T_) in enumerate(FANS):
            for sd, g in (("L", 1), ("R", -1)):
                if i == 4 and sd == "R": T_[sd].location = (-.18, -.12, 1.62 + .10 * math.sin(T * 4.2))
                elif i in (0, 5): T_[sd].location = (g * lerp(.05, .20, wave(i, 15)), -.36, 1.34)
                elif i in (2, 3) and sd == ("L" if i == 2 else "R"): T_[sd].location = (g * .22, -.05, .98)
                else: T_[sd].location = lerp((g * .27, -.22, 1.50), (g * .24, -.05, 1.97), .55 + .45 * wave(i))
                key(T_[sd], "location", f=f)
    if first:                                                         # places on the field per shot
        men = n == "mentor"; SEV[1].location = (0, FY + (.55 if men else 0), .02); SEV[1].rotation_euler = (0, 0, 0); key(SEV[1], "location", "rotation_euler", f=f)
        for i, (rg, ob, T_) in enumerate(NEW): ob.location = ((-.95, -.32, .38, 1.02)[i], FY - 1.15 - .12 * (i % 2), .02) if men else (ROWX[i], FY, .02); ob.rotation_euler = (0, 0, (math.pi if men else 0.0) + (-.22, -.06, .06, .22)[i] * (1 if men else .4)); key(ob, "location", "rotation_euler", f=f)
    if n == "mentor":
        SEV[2]["R"].location = lerp((-.30, -.34, 1.18), (-.42, -.42, 1.38), wave(0, 4.0)); SEV[2]["L"].location = (.22, -.16, .98)
        for sd in "LR": key(SEV[2][sd], "location", f=f)
    elif first:
        for sd, g in (("L", 1), ("R", -1)): SEV[2][sd].location = (g * .21, .02, .80); key(SEV[2][sd], "location", f=f)
    if n == "sofa":
        for i, (rg, T_) in enumerate(SIT):
            for sd, g in (("L", 1), ("R", -1)):
                if i == 0: T_[sd].location = UP if sd == "R" else (.14, -.30, .62)
                else: T_[sd].location = (g * .14, -.30, .62) if sd == "R" else lerp((.26, -.40, .90), (.32, -.42, .98), wave(1, 5))
                key(T_[sd], "location", f=f)


def _top(o):
    while o.parent: o = o.parent
    return o


starts = [(n, int(round(c * FPS)) + 1) for n, c in SHOTS]
HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE" and o.parent_type != "BONE"]
WHO = {FANS[i][1]: {"cta"} for i in range(7)}; WHO[IND[1]] = {"five"}; WHO[SEV[1]] = {"row", "mentor"}; WHO.update({p[1]: {"row", "mentor"} for p in NEW})
for n, f in starts:
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40 or (top in WHO and n not in WHO[top]); o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
ZX = {"stad": 0, "hall": 1000, "home": 2000, "desk": 3000, "book": 3400, "shelf": 4000}; ZOF = dict(hall="hall", cheap="hall", sofa="home", fall="desk", rule="book", shelf="shelf"); GR = {o: g for obs, g in GROUP for o in obs}; HV = {o for o, _, _ in HEAVY}; sc.frame_set(1)
MOV = {x for L_ in (JB, DB, TB) for b, _ in L_ for x in [b] + list(b.children_recursive)} | {x for c in CUP + CH for x in [c] + list(c.children_recursive)}
for o in bpy.data.objects:
    if o.type in ("EMPTY", "ARMATURE") or o in HV or o in (SUN, cam): continue
    z = min(ZX, key=lambda k: abs(ZX[k] - o.matrix_world.translation.x))
    for n, f in starts:
        on = n in GR[o] if o in GR else ZOF.get(n, "stad") == z
        if o.name == "crowd" and n == "five": on = False
        if o in MOV:
            if not on: o.hide_render = True; o.keyframe_insert("hide_render", frame=f)
        else: hide(o, not on, f)
cutf = {f - 1 for _, f in starts[1:]}


def fcurves():
    for ow in list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None] + [sc.world.node_tree] + [m.node_tree for m in bpy.data.materials if m.node_tree]:
        ad = getattr(ow, "animation_data", None)
        if ad and ad.action:
            for la in ad.action.layers:
                for sp in la.strips:
                    for cb in sp.channelbags: yield from cb.fcurves


for fc in fcurves():
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cutf or "render" in fc.data_path else "LINEAR"
print("baked in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12; S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "dhoni21"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100")); which = args[0] if args else "mid"
if which.startswith("all"): frames = list(range(1, N + 1))
elif which.startswith("mid"): frames = [int((a + (b - a) * .70) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:])]
else: frames = [int(round(float(v) * FPS)) + 1 for v in which[2:].split(",")]
if "/" in which: k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[k::m] if which.startswith("mid") else frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
