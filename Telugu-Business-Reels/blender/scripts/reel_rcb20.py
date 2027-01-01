"""Reel 20 "RCB sold for 16,660 crores" (51.2 s, audio/famous/r20.wav). IPL/Rapido 3D look, 22 shots cut on the words.
Gold numbers: numbers3d.py r20. In-world screens: make_ui_rcb20.py. No captions, music or SFX.
Usage: Blender -b --python reel_rcb20.py -- [mid | mid:0/2 | all | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, bmesh, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, cricket, home, auction as AU
import props_bank19 as P19
from people import make_person
from auto import mat_simple, cylinder, rounded_box, mat_image
from props import img_mat, quad, glass_tower, UI
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; DUR = 51.3; N = int(round(DUR * FPS))
SHOTS = [("hook", 0.0), ("price", 1.55), ("top", 4.90), ("mallya", 6.88), ("solo", 10.30), ("ball", 13.06), ("whisky", 15.04), ("mic", 17.30), ("birla", 18.36),
         ("four", 20.85), ("queue", 23.04), ("boards", 25.06), ("fill", 27.76), ("vaultw", 29.74), ("why", 32.64), ("ten", 34.08), ("gate", 36.98), ("today", 40.66),
         ("fans", 42.90), ("sofa", 44.38), ("phone", 46.50), ("cta", 48.08)]
SHOTS = [(n, round(a * FPS) / FPS) for n, a in SHOTS]          # cuts sit exactly on frames
AT = dict(SHOTS); CUTS = [a for _, a in SHOTS] + [DUR]
t_build = time.time(); S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
U = lambda n: os.path.join(UI, n + ".png")


def V(*a): return Vector(a)
def link(o): sc.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))


GROUP = []                                   # (objects, shots where they show)
def snap(): return set(bpy.data.objects)
def group(before, shots): g = [o for o in bpy.data.objects if o not in before]; GROUP.append((g, set(shots))); return g


# ---------------- stadium ----------------
P = cricket.stadium("rcb"); A, B = cricket.A, cricket.B; top_s, top_z = P["top"]; rowgeo = P["rowgeo"]
EMITS = [(bpy.data.materials[n].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], v) for n, v in (("led", 2.2), ("roof_lamp", 6.0), ("facade_light", 4.0), ("city_win", 1.2)) if n in bpy.data.materials]
FLOODS = [bpy.data.objects[f"flood{k}"].data for k in range(6)]
LEDMAP = [n for n in bpy.data.materials["led"].node_tree.nodes if n.type == "MAPPING"][0]
SUN = S.sun(elev=46, azim=28, energy=0.0)
w = sc.world; wn, wl = w.node_tree.nodes, w.node_tree.links
env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(S.HDRI, "kloofendal_48d_partly_cloudy_puresky_2k.hdr"), check_existing=True)
bg2 = wn.new("ShaderNodeBackground"); wl.new(env.outputs[0], bg2.inputs[0]); mixs = wn.new("ShaderNodeMixShader"); out = [n for n in wn if n.type == "OUTPUT_WORLD"][0]
wl.new(wn["Background"].outputs[0], mixs.inputs[1]); wl.new(bg2.outputs[0], mixs.inputs[2]); wl.new(mixs.outputs[0], out.inputs["Surface"]); DAYMIX = mixs.inputs[0]
SCRP = (0, -B * 1.19, top_z + 11.0)
_, B0 = cricket.big_screen(U("r20_big"), SCRP, math.pi, w=18.0, h=15.0)
BIG = {"r20_big": B0}
for n in ("r20_big_sold", "r20_big_champs"):
    BIG[n] = quad(n, 18.0, 15.0, cricket.img_emit_mat(n, U(n), strength=3.0), B0.parent, (0, 0, 0), (math.pi / 2, 0, 0))


def stand_pt(k, ang, dz=0.0, out=0.0):
    s_, z_ = rowgeo(k); return V(A * (s_ + out) * math.cos(ang), B * (s_ + out) * math.sin(ang), z_ + dz)


def confetti(name, c, size, count, big, seed):
    rnd = random.Random(seed); cols = [mat_simple(f"cf{i}", x, rough=0.4, emit=x, emit_strength=0.5) for i, x in enumerate(((0.85, 0.05, 0.07), (1.0, 0.70, 0.18), (0.95, 0.95, 0.95)))]
    Vv, F, M = [], [], []
    for k in range(count):
        p = V(*(rnd.uniform(-s / 2, s / 2) for s in size[:2]), rnd.uniform(0, size[2])); a = V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)).normalized(); b = a.orthogonal().normalized()
        for z in (0, size[2]):
            i = len(Vv); q = p + V(0, 0, z); Vv += [q - a * big - b * big * .5, q + a * big - b * big * .5, q + a * big + b * big * .5, q - a * big + b * big * .5]; F.append((i, i + 1, i + 2, i + 3)); M.append(k % 3)
    o = cricket._mesh(name, Vv, F, cols, M); o["sz"] = size[2]; o["c"] = c; o.location = c; return o


b0 = snap(); [AU.light(f"hook_l{k}", "AREA", (k * 26, SCRP[1] + 34, 26), 15000, size=10, col=(1, .72, .66), look=(k * 20, SCRP[1] + 4, 11)) for k in (-1, 1)]; CF1 = confetti("confA", (0, -52, 6), (34, 22, 34), 900, 0.17, 1); group(b0, ["hook"])
b0 = snap(); CF2 = confetti("confB", (0, -6, 0), (9, 12, 9), 700, 0.028, 2)
S.box("plinth", (0.62, 0.62, 0.9), mat_simple("plinth", (0.03, 0.03, 0.035), rough=0.25, coat=0.6), (0, -2, 0.45)); AU.trophy("trophy", (0, -2, 0.9))
AU.light("tro_f", "AREA", (-.9, 1.4, 1.5), 90, size=1.6, col=(1, .9, .75), look=(0, -2, 1.3)); AU.light("tro_key", "AREA", (1.6, 0.8, 2.8), 420, size=1.6, col=(1, .92, .8), look=(0, -2, 1.3)); AU.light("tro_rim", "AREA", (-1.6, -3.6, 2.2), 160, size=1.0, col=(1, .35, .3), look=(0, -2, 1.3)); group(b0, ["cta"])

# ten team crests on stands, on the outfield
b0 = snap(); steel = mat_simple("st_w", (0.82, 0.83, 0.86), rough=0.35, metal=0.2, coat=0.4); steel.use_fake_user = True; pil = mat_simple("pil", (0.045, 0.075, 0.15), rough=0.35, coat=0.5); ROWS = [("csk", "mi"), ("kkr", "srh", "dc"), ("pbks", "rr"), ("gt", "rcb", "lsg")]; RISE = []
for r_, row in enumerate(ROWS):
    h = 0.5 + 1.55 * r_
    for c_, tm in enumerate(row):
        x = (c_ - (len(row) - 1) / 2) * 2.05; y = 20 + r_ * 1.5; e = link(bpy.data.objects.new("crest." + tm, None)); e.location = (x, y, 0)
        S.box("cp." + tm, (1.25, 0.9, 8.0), pil, (0, 0, h - 4.0)).parent = e
        im = bpy.data.images.load(os.path.join(cricket.LOGOS, f"logo-{tm}.png"), check_existing=True); asp = im.size[0] / im.size[1]; hh = 1.50 if asp < 1.2 else 1.78 / asp
        m = mat_image("crest_" + tm, os.path.join(cricket.LOGOS, f"logo-{tm}.png"), rough=0.45, alpha=True)
        quad("cl." + tm, hh * asp, hh, m, e, (0, -0.05, h + hh / 2 + 0.03), (math.pi / 2, 0, 0))
        if tm == "rcb": RISE = e
AU.light("crest_l", "AREA", (0, 9, 9), 2600, size=5, look=(0, 23, 4)); group(b0, ["top", "ten"])
# ball in front of the stumps
b0 = snap(); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.036, segments=48, ring_count=24); BALL = bpy.context.object; BALL.name = "ball"; bpy.ops.object.shade_smooth()
BALL.data.materials.append(mat_simple("ball_red", (0.42, 0.012, 0.015), rough=0.28, coat=0.7))
for dx in (-0.004, 0, 0.004):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0361, minor_radius=0.0008, rotation=(0, math.pi / 2, 0), location=(dx, 0, 0)); q = bpy.context.object; q.data.materials.append(mat_simple("seam", (0.9, 0.86, 0.75), rough=0.7)); q.parent = BALL
group(b0, ["ball"])
# fans in the stand (real people; the simple crowd is cleared around them)
ANG = -1.95; FANS = []; c0 = stand_pt(3, ANG); CR = bpy.data.objects["crowd"]; bm = bmesh.new(); bm.from_mesh(CR.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - c0).length < 4.6], context="VERTS"); bm.to_mesh(CR.data); bm.free()
SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo")
for i, (k, da) in enumerate(((2, -.012), (2, .0), (2, .013), (3, -.007), (3, .007), (3, .020), (4, .001))):
    r, ob, T_ = cricket.player("rcb", f"fan{i}", skin=SK[i % 3], hair=HR[(i + i // 3) % 3], age=0.40 + 0.07 * (i % 4)); ob.scale = (0.94 + 0.03 * ((i * 3) % 5),) * 3; p = stand_pt(k, ANG + da, 0, 0.006)
    ob.location = p; ob.rotation_euler = (0, 0, math.atan2(-p.x / A ** 2, p.y / B ** 2)); FANS.append((r, ob, T_))
fr, fo, ft = FANS[4]; ft["R"].location = (-0.18, -0.12, 1.62); bpy.context.view_layer.update(); b0 = snap()
FLAG = link(bpy.data.objects.new("flag", None)); cylinder("flag_pole", 0.012, 1.7, [mat_simple("pole_blk", (0.05,) * 3, rough=0.4)], FLAG, loc=(0, 0, 0.6))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=24, size=1.0); cloth = bpy.context.object; cloth.scale = (1.2, 0.8, 1); cloth.rotation_euler = (math.pi / 2, 0, 0); cloth.location = (0.62, 0, 1.05); cloth.parent = FLAG
cloth.data.materials.append(img_mat("flag_img", U("r20_flag"), rough=0.8, emit=0.15))
for poly in cloth.data.polygons: poly.use_smooth = True
wv = cloth.modifiers.new("wave", "WAVE"); wv.use_normal = True; wv.use_y = False; wv.height = 0.06; wv.width = 0.35; wv.narrowness = 1.2; wv.speed = 0.04; wv.start_position_x = -0.6; wv.time_offset = -400
pm = fr.matrix_world @ fr.pose.bones["wrist.R"].matrix; FLAG.parent = fr; FLAG.parent_type = "BONE"; FLAG.parent_bone = "wrist.R"; bpy.context.view_layer.update()
FLAG.matrix_world = Matrix.Translation(pm.translation) @ fo.matrix_world.to_3x3().to_4x4(); group(b0, ["fans"])
AU.light("fan_l", "AREA", tuple(stand_pt(0, ANG, 5.0, -0.06)), 900, size=4, col=(1, .95, .9), look=tuple(stand_pt(3, ANG, 1.2)))
# queue at the stadium gate
WY = -B * (top_s + 0.02); b0 = snap(); red = mat_simple("gate_red", (0.75, 0.02, 0.03), rough=0.35, coat=0.5); gold = mat_simple("gate_gold", (1, .7, .25), emit=(1, .62, .2), emit_strength=3.0)
S.box("gl", (0.7, 0.7, 4.6), red, (-2.3, WY - .3, 2.3)); S.box("gr", (0.7, 0.7, 4.6), red, (2.3, WY - .3, 2.3)); S.box("gt", (5.3, 0.7, 0.7), red, (0, WY - .3, 4.9)); S.box("gt2", (5.3, 0.06, 0.07), gold, (0, WY - .68, 4.52))
S.box("gd", (3.9, 0.2, 4.6), mat_simple("gate_in", (0.10, 0.06, 0.05), rough=0.9), (0, WY + .05, 2.3)); quad("gate_view", 3.9, 4.5, img_mat("g_in", U("r20_inside"), rough=.9, emit=1.5), None, (0, WY - .07, 2.27), (math.pi / 2, 0, 0)); quad("gflag", 3.0, 2.0, img_mat("flag_img", U("r20_flag")), None, (0, WY - .68, 6.4), (math.pi / 2, 0, 0))
S.box("groad", (40, 30, 0.04), S.pbr("concrete_pavement", scale=0.5, tint=(.6, .6, .65)), (0, WY - 14, 0.0))
for sx in (-1, 1):
    for z in (0.55, 1.0): S.box("rail", (0.04, 9.0, 0.04), steel, (sx * 0.95, WY - 5.6, z))
    for k in range(7): S.box("railp", (0.04, 0.04, 1.0), steel, (sx * 0.95, WY - 1.2 - k * 1.47, 0.5))
AU.light("gate_light", "AREA", (0, WY - 6, 7.5), 2100, size=6, col=(1, .86, .72), look=(0, WY - 5, 0)); AU.light("gate_rim", "AREA", (0, WY - .6, 4.4), 700, size=3, col=(1, .6, .35), look=(0, WY - 6, 1)); group(b0, ["queue"]); Q = []
for i in range(5):
    r, ob, T_ = cricket.player("rcb", f"q{i}", skin=SK[(i + 1) % 3], hair=HR[i % 3], age=0.36 + 0.08 * (i % 3)); ob.location = (-0.30 + 0.50 * (i % 2), WY - 1.7 - i * 0.90, 0.02); Q.append((r, ob, T_))

# ---------------- auction hall (moved to x = 1000) ----------------
b0 = snap(); HP = AU.hall(); hall_obs = [o for o in bpy.data.objects if o not in b0]
for o in hall_obs:
    if o.parent is None: o.location.x += 1000
for o in HP["screens"].values(): bpy.data.objects.remove(o, do_unlink=True)
HALLS = {n: quad("led." + n, 12.6, 5.25, img_mat(n, U(n), rough=0.3, emit=1.7), None, (1000, 12.6, 4.1), (math.pi / 2, 0, 0)) for n in ("r20_hall", "r20_hall_mallya")}
HP["led_light"].data.color = (1.0, 0.38, 0.32); HP["led_light"].data.energy = 1700; HX, HY = 1000.0, HP["tables"]["rcb"][1]
SUIT = ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]; SUITS = []
for k, (dx, age, sk, hr) in enumerate(((-0.8, 0.72, SK[1], HR[0]), (0.0, 0.5, SK[0], HR[1]))):
    _, r = make_person({"name": f"su{k}", "age": age, "weight": 0.55, "skin": sk, "hair": hr, "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": SUIT})
    T = home.seat(r, (HX + dx, HY - 0.75), facing=math.pi, seat_z=0.49); T["L"].location = (0.16, -0.42, 0.78); T["R"].location = (-0.16, -0.42, 0.78); SUITS.append((r, T))
PR, PT = SUITS[1]; P_UP = (-0.22, -0.30, 1.62); P_DN = (-0.16, -0.44, 0.80); PT["R"].location = P_UP; bpy.context.view_layer.update(); PAD = AU.paddle("paddle", U("r20_paddle"))
pm = PR.matrix_world @ PR.pose.bones["wrist.R"].matrix; PAD.parent = PR; PAD.parent_type = "BONE"; PAD.parent_bone = "wrist.R"; bpy.context.view_layer.update(); PAD.matrix_world = Matrix.Translation(pm.translation + V(0, 0, .02)) @ Matrix.Rotation(math.pi, 4, "Z")
GROUP.append(([PAD] + list(PAD.children_recursive), {"mallya"}))

# ---------------- home (x = 2000) ----------------
HM = home.living_room((2000.0, 0.0), tv_images=("r20_tv",)); HM["tv_light"].data.energy = 45; HM["tv_light"].data.color = (1, .5, .45); H = lambda x, y, z: (2000 + x, y, z)
AU.light("homewarm", "AREA", H(0.9, 1.4, 2.6), 90, size=1.2, col=(1, .84, .66), look=H(0, -1, .8)); SIT = []
for k, (sx, age, sk, hr) in enumerate(((1, 0.46, SK[0], HR[0]), (-1, 0.6, SK[1], HR[2]))):
    _, r = make_person({"name": f"hf{k}", "age": age, "weight": 0.55, "muscle": 0.55, "skin": sk, "hair": hr, "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"]})
    cricket.apply_kit(r, "rcb"); SIT.append((r, home.seat(r, (2000 + sx * 0.42, -0.90), facing=math.pi)))
UP = (-0.06, -0.34, 0.98); PH, PSC = home.hold_phone(SIT[0][0], SIT[0][1]["R"], UP, (0, -0.02, 1.22), SIT[0][1]["root"], U("r20_chat0"), name="fphone", emit=1.0)
PSC2 = quad("fphone.s1", 0.069, 0.15, img_mat("screen_chat1", U("r20_chat1"), rough=0.08, emit=1.0), PH, (0, 0, 0.0047), (0, 0, 0)); bpy.context.view_layer.update()
PC = PH.matrix_world.translation.copy(); PN = (PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); PU = (PH.matrix_world.to_3x3() @ V(0, 1, 0)).normalized()

# ---------------- money desk (3000), bar (3500), podcast (4000) ----------------
AU.desk((3000.0, 0.0)); CO = V(3000, 0, 0.775); note = img_mat("m_note", U("b19_note"), rough=0.8)
for i, (x, y, z) in enumerate([(a, b, 0) for a in (-1, 0, 1) for b in (-1, 0, 1)] + [(a, b, 1) for a in (-.5, .5) for b in (-.5, .5)] + [(0, 0, 2)]):
    b = AU.brick(f"dk{i}", CO + V(x * 0.172, y * 0.082 + 0.04, 0.017 + z * 0.0345)); b.rotation_euler = (0, 0, 0.05 * math.sin(i * 2.3)); quad(b.name + ".n", 0.158, 0.068, note, b, (0, 0, 0.0174), (0, 0, 0))
for k in range(4): quad(f"tick{k}", 0.15, 0.07, img_mat("flag_img", U("r20_flag")), None, CO + V(-0.16 + 0.10 * k, -0.20 - 0.015 * (k % 2), 0.002 + k * .0006), (0, 0, 0.35 - 0.22 * k))
DK = [bpy.data.objects[n].data for n in ("desk_key", "desk_rim")]; DK0 = [d.energy for d in DK]
BA = V(3500, 0, 1.0); wood = S.pbr("fine_grained_wood", scale=0.7, tint=(0.42, 0.24, 0.14)); S.box("bar_top", (4, 0.8, 0.06), wood, BA + V(0, 0.1, -0.03)); S.box("bar_front", (4, 0.7, 0.94), wood, BA + V(0, 0.1, -0.53))
S.box("bar_wall", (6, 0.1, 4), S.pbr("rough_plaster_brick", scale=0.5, tint=(0.34, 0.20, 0.16)), BA + V(0, 1.6, 1.0)); amber = mat_simple("whisky", (0.13, 0.028, 0.004), rough=0.05, coat=1.0, emit=(0.5, 0.12, 0.01), emit_strength=0.05); cap = mat_simple("cap", (0.75, 0.55, 0.22), rough=0.25, metal=1.0); label = mat_simple("wlabel", (0.62, 0.53, 0.38), rough=0.7); lred = mat_simple("wlabel2", (0.45, 0.02, 0.03), rough=0.6)


def bottle(loc, s=1.0, mats=None):
    e = link(bpy.data.objects.new("bottle", None)); e.location = loc; e.scale = (s,) * 3; g = mats or amber
    cylinder("bt.b", 0.041, 0.175, [g], e, loc=(0, 0, 0.0875), segs=48); cylinder("bt.s", 0.041, 0.05, [g], e, loc=(0, 0, 0.20), segs=48, r2=0.015); cylinder("bt.n", 0.015, 0.06, [g], e, loc=(0, 0, 0.255), segs=32); cylinder("bt.c", 0.018, 0.04, [cap], e, loc=(0, 0, 0.29), segs=32)
    cylinder("bt.l", 0.0416, 0.085, [label], e, loc=(0, 0, 0.09), segs=48); cylinder("bt.l2", 0.0419, 0.022, [lred], e, loc=(0, 0, 0.09), segs=48); return e


bottle(BA + V(-0.05, 0, 0), 1.15); shelf = [mat_simple(f"sb{i}", c, rough=0.1, coat=1.0) for i, c in enumerate(((0.015, 0.06, 0.02), (0.10, 0.03, 0.006), (0.03, 0.03, 0.04), (0.12, 0.07, 0.015)))]
S.box("shelf", (4, 0.3, 0.04), wood, BA + V(0, 1.40, 0.10))
for k in range(-9, 10): bottle(BA + V(k * 0.17, 1.38, 0.12), 0.95 + 0.12 * ((k * 7) % 3), shelf[(k * 5) % 4])
gm = mat_simple("tumbler", (0.8, 0.88, 0.95), rough=0.03, coat=1.0, alpha=0.22); gm.surface_render_method = "DITHERED"; cylinder("tum", 0.038, 0.09, [gm], None, loc=tuple(BA + V(0.11, -0.05, 0.045)), segs=48, r2=0.042); cylinder("tum.w", 0.034, 0.04, [amber], None, loc=tuple(BA + V(0.11, -0.05, 0.024)), segs=48)
ice = mat_simple("ice", (0.9, 0.95, 1.0), rough=0.08, coat=1.0, alpha=0.55); ice.surface_render_method = "DITHERED"
for k in range(2): rounded_box(f"ice{k}", (0.026,) * 3, 0.005, [ice], None, loc=tuple(BA + V(0.10 + 0.02 * k, -0.055 + .015 * k, 0.046 + 0.008 * k)), rot=(0.3 * k, 0.4, 0.6 * k))
RS = quad("bar_rcb", 1.0, 1.0, mat_image("bar_rcb", os.path.join(cricket.LOGOS, "logo-rcb.png"), rough=0.4, alpha=True), None, BA + V(0.02, 1.52, 0.98), (math.pi / 2, 0, 0))
AU.light("bar_key", "AREA", BA + V(-0.7, -0.8, 1.1), 16, size=0.5, col=(1, .86, .68), look=BA + V(0, 0, .12)); AU.light("bar_rim", "AREA", BA + V(0.6, 0.7, 0.7), 18, size=0.4, col=(1, .7, .4), look=BA + V(0, 0, .15)); AU.light("bar_shelf", "AREA", BA + V(0, 0.9, 0.9), 14, size=1.5, col=(1, .65, .35), look=BA + V(0, 1.5, .2))
RL = AU.light("bar_logo", "AREA", BA + V(0, 0.75, 1.35), 40, size=0.8, col=(1, .9, .75), look=BA + V(0, 1.52, 0.98)).data
MO = V(4000, 0, 0); quad("pod_scr", 1.9, 2.375, img_mat("r20_mallya_tall", U("r20_mallya_tall"), rough=0.4, emit=0.9), None, MO + V(0, 1.3, 1.45), (math.pi / 2, 0, 0)); S.box("pod_wall", (6, .1, 5), mat_simple("pod_wall", (0.03, 0.035, 0.05), rough=0.9), MO + V(0, 1.4, 1.5)); blk = mat_simple("mic_blk", (0.02, 0.02, 0.022), rough=0.4, metal=0.3); foam = mat_simple("mic_foam", (0.035, 0.035, 0.04), rough=1.0, bump=0.8, bump_scale=500)
MC = MO + V(-0.13, 0, 1.18); cylinder("mic.b", 0.027, 0.13, [blk], None, loc=tuple(MC + V(-0.075, 0, -0.03)), rot=(0, math.radians(68), 0)); rounded_box("mic.f", (0.085, 0.066, 0.066), 0.03, [foam], None, loc=tuple(MC + V(0.015, 0, 0.005)), rot=(0, math.radians(-22), 0)); cylinder("mic.r", 0.029, 0.012, [cap], None, loc=tuple(MC + V(-0.036, 0, -0.014)), rot=(0, math.radians(68), 0)); cylinder("mic.a", 0.010, 0.7, [blk], None, loc=tuple(MC + V(-0.17, 0, -0.40)), rot=(0, math.radians(12), 0))
AU.light("pod_k", "AREA", MO + V(0.5, -0.7, 1.9), 14, size=0.5, look=MC); AU.light("pod_r", "AREA", MO + V(-0.7, 0.6, 1.7), 16, size=0.4, col=(.5, .7, 1), look=MC)

# ---------------- vault (5000): one pallet = 450 cr, 37 pallets = 16,660 cr ----------------
VT = P19.vault((5000.0, 0.0)); VO = V(5000, 0, 0); pal = [o for o in bpy.data.objects if o.name.startswith("pallet")]; pal.sort(key=lambda o: (o.location.z > 0.1, -o.location.y, abs(o.location.x), o.location.x))
use = [o for o in pal if o.location.z < 0.1 and o.location.y < 2.6 + 1.75 * 5.5]; print("pallets in play", len(use)); SOLO = link(bpy.data.objects.new("solo", pal[0].data)); SOLO.location = (5000, 7.6, 0); PAL0 = {o: o.location.copy() for o in use}
GROUP.append(([o for o in pal if o not in use] + [o for o, _ in VT["drop"]], set())); GROUP.append(([SOLO], {"solo"})); T0, T1 = 27.86, 31.55
# ---------------- four towers (6000) ----------------
TW = V(6000, 0, 0); S.box("tg", (500, 500, .04), S.pbr("asphalt_02", scale=.3), TW); SG = {}; bez = mat_simple("sg_frame", (0.10, 0.10, 0.11), rough=.4, metal=.5); blank = mat_simple("sg_blank", (0.32, 0.33, 0.35), rough=.6)
for n, x, y, h in (("birla", -12.5, 0, 68), ("times", 12.5, -3, 56), ("blackstone", -12.5, -20, 40), ("bolt", 12.5, -24, 27)):
    glass_tower("tw_" + n, (TW.x + x, y), size=(21, 14, h)); f = y - 7.0 - 0.35; S.box("sf", (18.6, .6, 10.8), bez, (TW.x + x, f + .31, h - 6)); S.box("sb", (17.8, .05, 10.0), blank, (TW.x + x, f, h - 6))
    SG[n] = quad("sg_" + n, 17.8, 10.0, img_mat("sg_" + n, U("r20_sign_" + n), rough=.4, emit=.25), None, (TW.x + x, f - .04, h - 6), (math.pi / 2, 0, 0))
for k, (x, y, h) in enumerate(((-45, 40, 60), (40, 50, 74), (0, 70, 52), (-70, 70, 88), (75, 80, 95), (0, 110, 100))): glass_tower(f"tb{k}", (TW.x + x, y), size=(24, 20, h))
# ---------------- the closed IPL gate (7000) ----------------
G = V(7000, 0, 0); conc = mat_simple("g_wall", (.60, .57, .52), rough=.85, bump=.15, bump_scale=40); S.box("gw_l", (14, 1, 13), conc, G + V(-9.2, .5, 6.5)); S.box("gw_r", (14, 1, 13), conc, G + V(9.2, .5, 6.5)); S.box("gw_t", (4.4, 1, 8.6), conc, G + V(0, .5, 8.7))
quad("g_in", 4.6, 4.6, img_mat("g_in", U("r20_inside"), rough=.9, emit=1.5), None, G + V(0, 6.0, 2.2), (math.pi / 2, 0, 0)); tun = mat_simple("g_tun", (.10, .10, .12), rough=.8); [S.box("g_tw", (.1, 6, 4.7), tun, G + V(k * 2.25, 3.9, 2.3)) for k in (-1, 1)]; S.box("g_tc", (4.6, 6, .1), tun, G + V(0, 3.9, 4.45)); S.box("g_floor", (4.4, 8, .05), mat_simple("g_fl", (.2, .2, .2), rough=.6), G + V(0, 3.4, .01)); S.box("g_ground", (90, 60, .04), S.pbr("concrete_pavement", scale=.45), G + V(0, -26, -.02))
for z in (4.55, 12.2): S.box("g_band", (32, .12, .35), mat_simple("g_blue", (.02, .07, .34), rough=.3, coat=.6), G + V(0, -.06, z))
quad("g_ipl", 6.4, 3.6, img_mat("g_ipl", U("r20_gate_ipl"), rough=.4, emit=.35), None, G + V(0, -.12, 7.3), (math.pi / 2, 0, 0)); DOOR = {}
for s in (-1, 1):
    e = link(bpy.data.objects.new(f"door{s}", None)); e.location = G + V(s * 3.4, -.16, 0); DOOR[s] = e; dm = mat_simple("door_m", (.03, .10, .40), rough=.35, metal=.3, coat=.5); S.box("dl", (2.24, .12, 4.4), dm, (0, 0, 2.2)).parent = e
    for z in (.35, 1.5, 2.65, 3.8): S.box("dr", (2.0, .06, .16), steel, (0, -.08, z)).parent = e
    S.box("dh", (.06, .12, .7), steel, (-s * .92, -.12, 1.5)).parent = e
MR, MROOT, MT = AU.stand_person({"name": "richman", "age": 0.62, "weight": 0.55, "skin": SK[1], "hair": HR[0], "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": SUIT}); MROOT.location = G + V(-.62, -4.6, 0); MROOT.rotation_euler = (0, 0, math.pi - .12)
GP = link(bpy.data.objects.new("gpal", pal[0].data)); GP.location = G + V(.75, -4.3, 0); GP.rotation_euler = (0, 0, .12)


# ---------------- timeline ----------------
def shot(T):
    k = max(i for i, (_, a) in enumerate(SHOTS) if T >= a - 1e-4); return SHOTS[k][0], T - CUTS[k], (T - CUTS[k]) / (CUTS[k + 1] - CUTS[k])


def state(T):
    n, t, e = shot(T); s = {"n": n, "day": 0.0, "fst": 5.6, "big": "r20_big", "rise": 0.0, "led": 0.0, "hall": "r20_hall", "desk": 1.0, "rl": 1.0}
    if n == "hook": s["big"] = "r20_big" if T < 0.86 else "r20_big_sold"; s["cam"] = ((-1.5, lerp(-24, -30, e), 5.0), (0, SCRP[1], SCRP[2] - 2.5), 47)
    elif n == "price": a = math.radians(-64 + 15 * e); r = lerp(158, 146, e); s["day"] = .38; s["big"] = "r20_big_sold"; s["cam"] = ((r * math.cos(a), r * math.sin(a), 112), (0, 0, 12), 29); s["fst"] = 16
    elif n == "top": rr = ss(.30, 1.30, t); s["rise"] = 2.9 * rr; s["cam"] = (lerp((-1.6, 11.5, 2.2), (-1.0, 12.4, 3.2), e), (0, 24.5, 5.0 + 2.75 * rr), 37)
    elif n == "mallya": s["hall"] = "r20_hall_mallya"; s["cam"] = (lerp((HX - .42, HY - 2.9, 1.78), (HX - .42, HY - 2.45, 1.74), e), (HX - .10, 12.6, 3.45), 27)
    elif n == "solo": s["cam"] = (lerp((5000.9, 1.2, 1.55), (5000.5, 3.0, 1.45), e), (5000, 7.8, 1.05), 26)
    elif n == "ball": s["day"] = 1.0; s["cam"] = (lerp((.30, -7.95, .17), (.24, -8.10, .16), e), (0.0, -10.06, .33), 32); s["fst"] = 5.6
    elif n == "whisky": s["rl"] = ss(1.05, 1.25, t); s["cam"] = (lerp(BA + V(.10, -1.02, .30), BA + V(.03, -.92, .28), e), BA + V(.02, 0, .27), 36); s["fst"] = 4.0
    elif n == "mic": s["cam"] = (lerp(MO + V(.10, -.95, 1.32), MO + V(.05, -.88, 1.32), e), MO + V(-.02, 1.3, 1.36), 29); s["fst"] = 5.6
    elif n == "birla": s["day"] = 1.0; s["cam"] = ((TW.x - 15 + 1.5 * e, -58, lerp(36, 50, ss(0, 1, e))), (TW.x - 12.5, -7, 61), 42); s["fst"] = 16
    elif n == "four": u = ss(.0, 1.0, t); s["day"] = 1.0; s["cam"] = (lerp((TW.x - 9, -66, 52), (TW.x, -112 - 2 * e, 46), u), lerp((TW.x - 9, -7, 57), (TW.x, -12, 42), u), 40); s["fst"] = 16
    elif n == "queue": s["cam"] = (lerp((1.0, WY - 9.6, 1.95), (.75, WY - 8.6, 1.95), e), (0, WY - 1.0, 2.45), 27)
    elif n == "boards": a = -.62 + .10 * e; s["led"] = .10 * e; s["cam"] = ((A * .99 * math.cos(a), B * .99 * math.sin(a), 1.3), (A * 1.12 * math.cos(a + .26), B * 1.12 * math.sin(a + .26), 5.6), 28)
    elif n == "fill": s["cam"] = (lerp((5000.6, 4.0, 2.1), (5000.1, 5.0, 2.0), e), (4998.0, 10.8, 1.15), 27)
    elif n == "vaultw": s["cam"] = (lerp((5000, .45, 3.35), (5000, .95, 3.25), e), (5000, 8.6, .75), 20)
    elif n == "why": s["cam"] = (lerp((HX - .4, HY - 3.0, 1.75), (HX - .4, HY - 2.75, 1.72), e), (HX - .1, 12.6, 3.4), 28)
    elif n == "ten": s["day"] = 1.0; s["cam"] = (lerp((1.0, 9.6, 5.0), (-.3, 10.4, 4.8), e), (0, 22.5, 3.45), 31); s["fst"] = 11
    elif n == "gate": s["day"] = 1.0; s["cam"] = (lerp(G + V(1.3, -11.2, 1.75), G + V(.9, -9.6, 1.72), e), G + V(0, 0, 3.55), 26); s["fst"] = 8
    elif n == "today": s["desk"] = 1 - .93 * ss(1.75, 2.15, t); s["cam"] = (lerp(CO + V(.34, -.66, .46), CO + V(.24, -.58, .40), e), CO + V(-.01, 0, .02), 38)
    elif n == "fans": s["cam"] = (tuple(stand_pt(1, ANG + .010, lerp(2.5, 2.3, e), -.036)), tuple(stand_pt(3, ANG + .004, 1.22)), 30); s["fst"] = .7
    elif n == "sofa": s["cam"] = (lerp(H(.45, 1.85, 1.30), H(.24, 1.60, 1.25), e), H(-.06, -1.0, .96), 30); s["fst"] = 5.6
    elif n == "phone": s["cam"] = (tuple(PC + PN * lerp(.36, .31, e) + PU * .02), tuple(PC), 58); s["fst"] = 11
    else: s["big"] = "r20_big_champs"; s["cam"] = (lerp((.65, .55, 1.02), (.12, .05, 1.02), e), (0, -2.0, 1.66), 27); s["fst"] = 11
    return s


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=5.6); t0 = time.time(); _h = {}


def key(o, *paths, f):
    for p in paths: o.keyframe_insert(p, frame=f)


def hide(o, v, f):
    if _h.get(o.name) != v: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v


for f in range(1, N + 1):
    T = (f - 1) / FPS; s = state(T); n = s["n"]; cl, lk, lens = s["cam"]; cl = V(*cl); lk = V(*lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    foc = V(.03, -9.3, .05) if n == "ball" else BA if n == "whisky" else MC if n == "mic" else lk; cam.data.dof.focus_distance = (foc - cl).length; cam.data.dof.aperture_fstop = s["fst"]
    key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    d = s["day"]; DAYMIX.default_value = d; key(DAYMIX, "default_value", f=f); SUN.data.energy = 4.0 * d; key(SUN.data, "energy", f=f)
    for L in FLOODS: L.energy = cricket.FLOOD * (1 - d) if d < .99 else 0.0; key(L, "energy", f=f)
    for inp, nv in EMITS: inp.default_value = nv * (1 - .75 * d); key(inp, "default_value", f=f)
    LEDMAP.inputs["Location"].default_value[0] = -s["led"]; LEDMAP.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    for k, q in BIG.items(): hide(q, k != s["big"], f)
    for k, q in HALLS.items(): hide(q, k != s["hall"], f)
    for o, sp in ((CF1, 2.6), (CF2, .75)): cricket.rain_at(o, T, sp); key(o, "location", f=f)
    hide(CF1, not (n == "hook" and T >= .86), f)
    RISE.location.z = s["rise"]; key(RISE, "location", f=f)
    r = ss(14.42, 15.1, T) if n == "ball" else 0.0; BALL.location = (.03 + .75 * r, -9.3 + .05 * r, .0515); BALL.rotation_euler = (.3, .75 * r / .036, .35); key(BALL, "location", "rotation_euler", f=f)
    wave = lambda i, w_=7.0: .5 + .5 * math.sin(T * w_ + i * 1.9)
    for i, (rg, ob, T_) in enumerate(FANS):
        up = .55 + .45 * wave(i)
        for sd, g in (("L", 1), ("R", -1)):
            if i == 4 and sd == "R": T_[sd].location = (-.18, -.12, 1.62 + .10 * math.sin(T * 4.2))
            elif i in (0, 5): T_[sd].location = (g * lerp(.05, .20, wave(i, 15)), -.36, 1.34)                      # clapping
            elif i in (2, 3) and sd == ("L" if i == 2 else "R"): T_[sd].location = (g * .22, -.05, .98)        # one fist up
            else: T_[sd].location = lerp((g * .27, -.22, 1.50), (g * .24, -.05, 1.97), up)
            key(T_[sd], "location", f=f)
    for i, (rg, ob, T_) in enumerate(Q): ob.rotation_euler = (0, 0, math.pi + (.13 if i % 2 else -.1) + .05 * math.sin(T * 1.7 + i)); key(ob, "rotation_euler", f=f)
    PT["R"].location = lerp(P_DN, P_UP, ss(8.95, 9.55, T)) if n == "mallya" else P_DN; key(PT["R"], "location", f=f)
    for i, (rg, T_) in enumerate(SIT):
        for sd, g in (("L", 1), ("R", -1)):
            if n == "phone" and i == 0: T_[sd].location = UP if sd == "R" else (.14, -.30, .62)
            elif i == 0 and sd == "R": T_[sd].location = (-.14, -.34, .72)
            else: T_[sd].location = lerp((g * .30, -.24, 1.40), (g * .27, -.12, 1.54), wave(i * 2 + 1, 6.0))
            key(T_[sd], "location", f=f)
    hide(PSC, T >= 47.22, f); hide(PSC2, T < 47.22, f)
    for x, e0 in zip(DK, DK0): x.energy = e0 * s["desk"]; key(x, "energy", f=f)
    RL.energy = 40 * s["rl"]; key(RL, "energy", f=f)
    for i, o in enumerate(use):
        a = T0 + (T1 - T0) * i / len(use); u = min(1.0, max(0.0, (T - a) / .20)); p = PAL0[o]; o.location = p + V(0, 0, 1.1 * (1 - u * u)); key(o, "location", f=f); hide(o, not (n in ("fill", "vaultw") and T >= a), f)
    for k, a in (("birla", 0), ("times", 20.95), ("blackstone", 21.30), ("bolt", 21.62)): hide(SG[k], T < a, f)
    c = ss(39.55, 40.12, T)
    for sd, dr in DOOR.items(): dr.location.x = G.x + sd * lerp(3.4, 1.12, c); key(dr, "location", f=f)
    for sd, g in (("L", 1), ("R", -1)): MT[sd].location = lerp((g * .21, .02, .80), (g * .30, -.30, 1.12), ss(40.1, 40.5, T)); key(MT[sd], "location", f=f)


def _top(o):
    while o.parent: o = o.parent
    return o


HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE" and o.parent_type != "BONE"]
starts = [(n, int(round(c * FPS)) + 1) for n, c in SHOTS]
for n, f in starts:
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40; o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
# only the set the camera is in is drawn
ZX = {"stad": 0, "hall": 1000, "home": 2000, "desk": 3000, "bar": 3500, "pod": 4000, "vault": 5000, "tow": 6000, "gate": 7000}
ZOF = dict(mallya="hall", why="hall", solo="vault", fill="vault", vaultw="vault", whisky="bar", mic="pod", birla="tow", four="tow", gate="gate", today="desk", sofa="home", phone="home"); GR = {o: g for obs, g in GROUP for o in obs}; HV = {o for o, _, _ in HEAVY}; sc.frame_set(1)
for o in bpy.data.objects:
    if o.type in ("EMPTY", "ARMATURE") or o in HV or o in (SUN, cam) or (o.name in _h and o not in GR): continue
    if o in (CF1,): continue
    z = min(ZX, key=lambda k: abs(ZX[k] - o.matrix_world.translation.x))
    for n, f in starts: hide(o, (n not in GR[o]) if o in GR else ZOF.get(n, "stad") != z, f)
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

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "rcb20"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100")); which = args[0] if args else "mid"
if which.startswith("all"): frames = list(range(1, N + 1))
elif which.startswith("mid"): frames = [int((a + (b - a) * .62) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:])]
else: frames = [int(round(float(v) * FPS)) + 1 for v in which[2:].split(",")]
if "/" in which: k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[k::m] if which.startswith("mid") else frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
