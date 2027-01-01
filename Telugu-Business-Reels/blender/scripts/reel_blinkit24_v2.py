"""VERSION 2 (PRO look, 2026-12-29): moods per part, ray tracing, better people. Reel 24 "Blinkit: Rs 5 an order" (54.72 s, audio/blinkit/r24.wav). Rapido/IPL 3D look, 23 shots cut on the words.
One idea: an average order of Rs 520 = 104 coins of Rs 5 (true count on screen); costs take them, one coin is left.
The split of the 104 coins between items / delivery / store is ILLUSTRATIVE (Blinkit does not publish it). 184 and 156 bundles = true counts, 1 bundle = 1 crore.
Numbers: numbers_blinkit24.py. Art: make_ui_blinkit24.py. No captions, music or SFX.
Blender -b --python reel_blinkit24.py -- [mid | mid:0/2 | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, street, cricket, people, auction as AU, quality as Q
from auto import mat_simple, cylinder, rounded_box, smooth_tube
from props import img_mat, quad, UI
from props_pp import UVBatch
from props_zm import lathe
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; N = 1642; DUR = N / FPS
SHOTS = [("ride", 0.0), ("door", 2.70), ("coin", 4.65), ("order", 6.20), ("costs", 8.70), ("left", 11.15), ("cal", 12.90), ("profit", 15.15), ("loss", 19.0), ("shutter", 22.45), ("pack", 23.55),
         ("river", 25.0), ("small", 28.0), ("mount", 29.30), ("scroll", 32.10), ("type", 34.70), ("ads", 36.60), ("shelf", 38.60), ("tap", 41.0), ("down", 44.45), ("compare", 46.25), ("family", 47.95), ("share", 50.15), ("save", 51.55)]
SHOTS = [(n, round(a * FPS) / FPS) for n, a in SHOTS]; CUTS = [a for _, a in SHOTS] + [DUR]; ALL = {n for n, _ in SHOTS}
t_build = time.time(); S.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
R = lambda n: os.path.join(UI, "r24_" + n + ".png"); V = lambda *a: Vector(a); FACE = (math.pi / 2, 0, 0)


def link(o): sc.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))
def empty(n, loc, parent=None): e = link(bpy.data.objects.new(n, None)); e.location = loc; e.parent = parent; return e


ONLY = {}                                        # object -> the shots it is allowed in (others: every shot of its zone)
def snap(): return set(bpy.data.objects)
def group(before, *shots):
    for o in bpy.data.objects:
        if o not in before: ONLY[o] = set(shots)


def screen(name, path, e=1.0):                   # a lit picture: no lamp glare on it
    m = img_mat(name, path, rough=1.0, emit=e); b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; return m


# ---------------- shared props ----------------
YEL = S.srgb((248 / 255, 203 / 255, 70 / 255)); yel = mat_simple("bk_yel", YEL, rough=.5, bump=.1, bump_scale=60); blk = mat_simple("bk_blk", (.03, .03, .035), rough=.4)
kraft = mat_simple("kraft", S.srgb((196 / 255, 150 / 255, 98 / 255)), rough=.85, bump=.15, bump_scale=40); steel = mat_simple("bk_steel", (.62, .63, .65), rough=.35, metal=.8); white = mat_simple("bk_white", (.82, .82, .80), rough=.6)
paperm = img_mat("bk_paper", R("paper"), rough=.85); bagm = img_mat("bk_bag", R("bag"), rough=.5); signm = img_mat("bk_sign", R("sign"), rough=.7, emit=.12); goodsm = img_mat("goods_atlas", os.path.join(UI, "goods_atlas.png"), rough=.4)


def paper_bag(name, loc, s=1.0, parent=None, rz=0.0):
    r = empty(name, loc, parent); r.scale = (s,) * 3; r.rotation_euler = (0, 0, rz); w, d, h = .26, .15, .32
    for sz, l in (((w, .004, h), (0, -d / 2, h / 2)), ((w, .004, h), (0, d / 2, h / 2)), ((.004, d, h), (-w / 2, 0, h / 2)), ((.004, d, h), (w / 2, 0, h / 2)), ((w, d, .004), (0, 0, .002))): S.box(name + ".w", sz, kraft, l).parent = r
    quad(name + ".l", w - .002, h - .002, paperm, r, (0, -d / 2 - .003, h / 2), FACE); quad(name + ".l2", w - .002, h - .002, paperm, r, (0, d / 2 + .003, h / 2), (math.pi / 2, 0, math.pi))
    for y in (-d / 2 + .006, d / 2 - .006): smooth_tube(name + ".h", [(-.055, y, h - .03), (-.05, y, h + .05), (0, y, h + .075), (.05, y, h + .05), (.055, y, h - .03)], .004, [kraft], r)
    return r


def backpack(name, loc, parent=None, s=1.0, rz=0.0):      # square insulated delivery bag, logo on back and sides (back = +Y)
    r = empty(name, loc, parent); r.scale = (s,) * 3; r.rotation_euler = (0, 0, rz); rounded_box(name + ".b", (.44, .34, .46), .03, [yel], r); rounded_box(name + ".lid", (.45, .35, .05), .02, [blk], r, loc=(0, 0, .215))
    quad(name + ".q", .40, .38, bagm, r, (0, .1715, -.02), (math.pi / 2, 0, math.pi)); [quad(name + ".s", .30, .30, bagm, r, (sx * .2215, 0, -.02), (math.pi / 2, 0, sx * math.pi / 2)) for sx in (-1, 1)]; return r


def pillow(key):                                 # a chips packet, 0.21 x 0.30, standing, front = -Y
    nx, ny = 14, 18; vs, fs, uv, mi = [], [], [], []; w, h = .21, .30
    for sd in (-1, 1):
        b = len(vs)
        for j in range(ny + 1):
            for i in range(nx + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1; t = .036 * (1 - abs(u) ** 3) * (1 - abs(v) ** 5) + .0012 + .002 * math.sin(9 * u + 5 * v) * (1 - v * v); vs.append((u * w / 2 * (1 - .04 * (1 - v * v)), sd * t, (v + 1) / 2 * h))
        for j in range(ny):
            for i in range(nx):
                q = (b + j * (nx + 1) + i, b + j * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i); c = ((i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny)); fs.append(q if sd < 0 else q[::-1]); uv += list(c if sd < 0 else c[::-1])
    me = bpy.data.meshes.new("pk_" + key); me.from_pydata(vs, [], fs); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.materials.append(img_mat("pk_" + key, R("pk_" + key), rough=.28)); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.update(); return me
PKM = {k: pillow(k) for k in ("kruncho", "tikha", "alooji", "crispa", "namkin", "desi")}
def packet(k, loc, s=1.0, rz=0.0, parent=None): o = link(bpy.data.objects.new("pk." + k, PKM[k])); o.location = loc; o.scale = (s,) * 3; o.rotation_euler = (0, 0, rz); o.parent = parent; return o


CR, CT = .019, .003                              # Rs 5 coin, drawn 1.6x life size
coinf = img_mat("coin_face", R("coin"), rough=.32); _b = coinf.node_tree.nodes["Principled BSDF"]; _b.inputs["Metallic"].default_value = .55; coine = mat_simple("coin_edge", (.52, .36, .12), rough=.3, metal=.7)
_t = next(n for n in coinf.node_tree.nodes if n.type == "TEX_IMAGE"); _bp = coinf.node_tree.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = .35; _bp.inputs["Distance"].default_value = .001; coinf.node_tree.links.new(_t.outputs["Color"], _bp.inputs["Height"]); coinf.node_tree.links.new(_bp.outputs[0], _b.inputs["Normal"])
def coin_geo(vs, fs, uv, mi, M, r, t, seg):      # disc around local Z
    b = len(vs)
    for z in (-t / 2, t / 2): vs += [tuple(M @ V(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
    c = [(.5 + .49 * math.cos(2 * math.pi * k / seg), .5 + .49 * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    fs.append(tuple(b + seg + k for k in range(seg))); uv += c; mi.append(0); fs.append(tuple(b + k for k in reversed(range(seg)))); uv += [(1 - x, y) for x, y in reversed(c)]; mi.append(0)
    for k in range(seg): j = (k + 1) % seg; fs.append((b + k, b + j, b + seg + j, b + seg + k)); uv += [(0, 0)] * 4; mi.append(1)
def coins_mesh(name, Ms, r=CR, t=CT, seg=40):
    vs, fs, uv, mi = [], [], [], []; [coin_geo(vs, fs, uv, mi, M, r, t, seg) for M in Ms]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(coinf); me.materials.append(coine); me.polygons.foreach_set("material_index", mi); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.update(); return me
COIN = coins_mesh("coin", [Matrix.Identity(4)], seg=64)
def coin(name, loc, rot=(0, 0, 0), s=1.0): o = link(bpy.data.objects.new(name, COIN)); o.location = loc; o.rotation_euler = rot; o.scale = (s,) * 3; return o


note = img_mat("m_note", os.path.join(UI, "b19_note.png"), rough=.8); band = mat_simple("paper_band", (.55, .40, .22), rough=.8)
def bundle_mesh():
    vs, fs, mi, uv = [], [], [], []; w, d, h = AU.BRICK
    for (sx, sy, sz, m, top) in ((w, d, h, 0, 2), (.03, d + .002, h + .002, 1, 1)):
        b = len(vs); vs += [(a * sx / 2, c * sy / 2, h / 2 + e * sz / 2) for a, c, e in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for k, q in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))): fs.append(tuple(b + i for i in q)); mi.append(top if k == 1 else m); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new("bundle"); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in (AU.cash_mat(), band, note)]; me.polygons.foreach_set("material_index", mi); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.update(); return me
BUN = bundle_mesh(); BS = 1.9; BX, BY, BZ = [v * BS for v in (AU.BRICK[0] + .004, AU.BRICK[1] + .004, AU.BRICK[2] + .0012)]
def bundles(name, o, count, cols, rows):
    L = []; rnd = random.Random(count)
    for i in range(count): k, r, c = i // (cols * rows), i // cols % rows, i % cols; p = V(*o) + V((c - (cols - 1) / 2) * BX, (r - (rows - 1) / 2) * BY, k * BZ); q = link(bpy.data.objects.new(f"{name}{i}", BUN)); q.location = p; q.scale = (BS,) * 3; q.rotation_euler = (0, 0, rnd.uniform(-.015, .015)); L.append((q, p.copy()))
    return L


def goods_row(G, rnd, x0, x1, y, z, hmax, along="x", face=1):
    t = x0
    while t < x1 - .1:
        gw = rnd.choice((.09, .12, .15, .2)); gh = rnd.uniform(.55, .95) * hmax; cell = rnd.randrange(64)
        for k in range(rnd.choice((1, 2, 2, 3))):
            if t + gw > x1: break
            G.add((gw, .16, gh), (t + gw / 2, y, z + gh / 2) if along == "x" else (y, t + gw / 2, z + gh / 2), cell, rz=0 if along == "x" else face * math.pi / 2); t += gw + .006
        t += .02


# ---------------- people ----------------
SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo"); EB = "eyebrow009/eyebrow009.mhclo"
CAS = lambda k, sh=6: [f"male_casualsuit0{k}/male_casualsuit0{k}.mhclo", f"shoes0{sh}/shoes0{sh}.mhclo"]; FEM = dict(gender=0.0, age=.52, weight=.55, skin="indian_female_young/indian_female_young.mhmat", hair="braid01_black/braid01_black.mhclo", clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])
WHO = {}
SMILE = {"mouth-corner-puller": .62, "mouth-parling": .12, "eye-left-slit": .2, "eye-right-slit": .2}; CALM = {"mouth-corner-puller": .28, "eyebrows-left-inner-up": .25, "eyebrows-right-inner-up": .25}; IN_ = {"asian": .22, "caucasian": .60, "african": .18}
FEM.update(age=.50, weight=.42, race=IN_, hair="long01_black/long01_black.mhclo")
def keep():
    for m in bpy.data.materials: m.use_fake_user = True
def stander(name, shots, **sp): keep(); rig, root, T = AU.stand_person({"name": name, "eyebrows": EB, "weight": .5, "race": IN_, "face": SMILE, **sp}); WHO[rig] = set(shots); return rig, root, T
def sitter(name, shots, at, facing, seat_z=.45, **sp): keep(); _, rig = people.make_person({"name": name, "eyebrows": EB, "weight": .5, "race": IN_, "face": SMILE, **sp}); WHO[rig] = set(shots); return rig, home.seat(rig, at, facing=facing, seat_z=seat_z)
def headgear(rig, o):                            # rides with the head bone
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = rig; o.parent_type = "BONE"; o.parent_bone = "head"; bpy.context.view_layer.update(); o.matrix_world = mw
def hands(P, l, r, f):                           # world points -> hand targets
    iv = P[1].matrix_world.inverted()
    for s, p in (("L", l), ("R", r)): P[2][s].location = iv @ V(*p); P[2][s].keyframe_insert("location", frame=f)
def place(P, loc, rz): P[1].location = loc; P[1].rotation_euler = (0, 0, rz); bpy.context.view_layer.update()

# ---------------- street (0): the rider, and the river of orders ----------------
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0); SUN = S.sun(elev=48, azim=215, energy=5.0); BG = sc.world.node_tree.nodes["Background"]
street.OPEN = True; street.build_street(-75, 95, seed=13)
for o in [o for o in bpy.data.objects if o.name.startswith("signph")]: bpy.data.objects.remove(o)
b0 = snap(); SCO = cricket.scooter("ride"); RS = sitter("rider", {"ride"}, (0, 0), 0.0, seat_z=.78, age=.42, skin=SK[0], hair=HR[1], clothes=CAS(6), subdiv=1); cricket.apply_kit(RS[0], "blinkit24"); rt = RS[1]["root"]; rt.parent = SCO; rt.location = (0, .20, 0)
for s, sg in (("L", 1), ("R", -1)):
    RS[1][s].location = (sg * .34, -.60, 1.235); bpy.data.objects[f"rider.elb.{s}"].location = (sg * .60, .10, .85); bpy.data.objects[f"rider.footIK.{s}"].location = (sg * .13, -.32, .42); bpy.data.objects[f"rider.knee.{s}"].location = (sg * .24, -.9, 1.0); people.curl_fingers(RS[0], s, 1.0)
for b in ("spine03", "spine02"): RS[0].pose.bones[b].rotation_mode = "XYZ"; RS[0].pose.bones[b].rotation_euler = (math.radians(5), 0, 0)
bpy.context.view_layer.update(); hd = RS[0].matrix_world @ RS[0].pose.bones["head"].matrix; hc = (RS[0].matrix_world @ RS[0].pose.bones["head"].tail + hd.translation) / 2
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24, location=hc + V(0, .01, .055)); HE = bpy.context.object; HE.scale = (.128, .155, .142); HE.data.materials.append(mat_simple("helmet", (.03, .03, .035), rough=.18, coat=.8)); bpy.ops.object.shade_smooth()
import bmesh
bm = bmesh.new(); bm.from_mesh(HE.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.62 or (v.co.y < -.45 and v.co.z < .12)], context="VERTS"); bm.to_mesh(HE.data); bm.free(); HE.modifiers.new("s", "SOLIDIFY").thickness = .06; headgear(RS[0], HE)
BP = backpack("bp", (0, .36, 1.20), rt); group(b0, "ride"); ONLY = {o: s for o, s in ONLY.items() if not (o.parent is RS[0] and o is not HE)}
b0 = snap()
def river():                                     # thousands of order bags, one mesh
    rnd = random.Random(7); vs, fs, uv, mi = [], [], [], []
    for i in range(210):
        for j in range(15):
            x, y = -62 + i * .62 + rnd.uniform(-.06, .06), (j - 7) * .60 + rnd.uniform(-.05, .05); s = 1.35; a = -math.pi / 2 + rnd.uniform(-.35, .35); c, n = math.cos(a), math.sin(a); w, d, h = .26 * s, .15 * s, .32 * s; b = len(vs); m = 0 if rnd.random() < .62 else 1
            for dx, dy, dz in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)): px, py = dx * w / 2, dy * d / 2; vs.append((x + px * c - py * n, y + px * n + py * c, dz * h))
            for q, t in (((0, 1, 5, 4), m), ((2, 3, 7, 6), m), ((1, 2, 6, 5), 2 + m), ((3, 0, 4, 7), 2 + m), ((4, 5, 6, 7), 2 + m)): fs.append(tuple(b + k for k in q)); mi.append(t); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new("river"); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in (paperm, bagm, kraft, yel)]; me.polygons.foreach_set("material_index", mi); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.update(); return link(bpy.data.objects.new("river", me))
RIV = river(); group(b0, "river")

# ---------------- the doorstep (400) ----------------
D = lambda x, y, z=0.0: V(400 + x, y, z); cream = mat_simple("d_cream", (.60, .52, .40), rough=.9); mint = mat_simple("d_mint", (.36, .50, .46), rough=.9); teak = mat_simple("d_teak", (.26, .13, .06), rough=.45, coat=.3)
S.box("d_f", (7, 8, .05), S.pbr("square_tiles_03", scale=.6), D(0, 0, -.025)); S.box("d_c", (7, 8, .05), white, D(0, 0, 2.75))
for y, l in ((2.0, 3.0), (-2.15, 3.3)): S.box("d_w", (.12, l, 2.75), mint, D(.42, y, 1.375))
S.box("d_wt", (.12, 1.0, .6), mint, D(.42, 0, 2.45)); S.box("d_end", (7, .1, 2.75), mint, D(0, 3.4, 1.375)); [S.box("d_j", (.16, .07, 2.15), teak, D(.42, y, 1.075)) for y in (-.5, .5)]; S.box("d_jt", (.16, 1.07, .07), teak, D(.42, 0, 2.15)); S.box("d_leaf", (.9, .05, 2.1), teak, D(.95, .52, 1.05)); S.box("d_in", (.1, 6, 2.75), cream, D(3.2, 0, 1.375)); S.box("d_mat", (.6, .9, .015), mat_simple("d_mat", (.35, .10, .07), rough=1, bump=.6, bump_scale=400), D(-.35, 0, .008))
cylinder("d_num", .09, .01, [steel], None, loc=tuple(D(.355, -.85, 1.6)), rot=(0, math.pi / 2, 0)); AU.light("d_k", "AREA", D(-1.6, -1.8, 2.6), 120, size=1.4, col=(1, .95, .88), look=D(0, 0, 1.1)); AU.light("d_i", "AREA", D(1.6, -.6, 2.5), 90, size=1.0, col=(1, .78, .5), look=D(.5, 0, 1.1)); AU.light("d_r", "AREA", D(-1.2, 2.4, 2.4), 60, size=1.0, col=(.8, .9, 1), look=D(-.4, 0, 1.2))
RD = stander("rd", {"door", "profit"}, age=.42, skin=SK[0], hair=HR[1], clothes=CAS(6)); cricket.apply_kit(RD[0], "blinkit24"); W1 = stander("w1", {"door"}, **FEM); DB = paper_bag("dbag", D(0, 0, 1.0), 1.0)

# ---------------- kitchen table (600) ----------------
TZ = .90; B = lambda x, y, z=0.0: V(600 + x, y, TZ + z); S.box("t_top", (2.6, 2.4, .05), S.pbr("fine_grained_wood", scale=1.1, tint=(1.0, .76, .54)), B(0, -.45, -.025)); S.box("t_f", (8, 8, .05), white, V(600, 0, -.025)); S.box("t_w", (8, .1, 3.2), S.pbr("square_tiles_03", scale=.9, paint=S.srgb((.62, .78, .76)), paint_mix=.85), V(600, 2.0, 1.6))
S.box("t_cab", (8, .5, .85), mat_simple("t_cab", (.30, .16, .09), rough=.5, coat=.2), V(600, 1.75, .425)); S.box("t_ct", (8, .56, .04), mat_simple("t_ct", (.10, .10, .11), rough=.25, coat=.5), V(600, 1.73, .87)); [cylinder("t_jar", .06, .2, [mat_simple(f"t_jar{k}", c, rough=.4)], None, loc=(600 - .7 + k * .2, 1.75, .99)) for k, c in enumerate(((.7, .2, .06), (.8, .55, .1), (.25, .4, .1), (.6, .5, .4)))]
S.box("t_shelf", (2.2, .28, .03), teak, V(600.5, 1.83, 1.75)); [rounded_box("t_box", (.14, .1, .2), .01, [mat_simple(f"t_box{k}", c, rough=.5)], None, loc=(600 - .3 + k * .24, 1.8, 1.87)) for k, c in enumerate(((.8, .7, .5), (.2, .4, .6), (.7, .2, .15), (.85, .8, .7), (.3, .5, .3)))]
AU.light("t_k", "AREA", B(-.9, -.9, 1.5), 46, size=.9, col=(1, .95, .87), look=B(0, 0, 0)); AU.light("t_r", "AREA", B(1.0, .9, 1.2), 30, size=.7, col=(1, .86, .66), look=B(0, 0, 0)); AU.light("t_bg", "AREA", B(0, .6, 1.8), 45, size=2, col=(1, .96, .9), look=B(0, 2.4, .3))
b0 = snap(); paper_bag("tb1", B(.0, .16), .9); C1 = coin("c_hero", B(0, 0, CR * 1.5), FACE, 1.5); group(b0, "coin")
b0 = snap(); paper_bag("tb2", B(.02, .30), 1.0); packet("tikha", B(-.24, .12), .82, .12); packet("crispa", B(.25, .15), .8, -.15); rounded_box("milk", (.075, .075, .19), .008, [white], None, loc=tuple(B(-.12, .10, .095))); S.box("milk_l", (.077, .077, .06), mat_simple("milk_b", (.05, .22, .62), rough=.5), B(-.12, .10, .09)); PUR = mat_simple("onion", (.24, .045, .065), rough=.38, coat=.15, bump=.12, bump_scale=30); mat_simple("bread", (.62, .34, .12), rough=.8)
ONP = [(.034 * max(0, math.sin(math.pi * min(1, u / .80))) ** .62 if u < .72 else .0045 + .0195 * (1 - (u - .72) / .28) ** 3, .074 * u) for u in [k / 40 for k in range(41)]]
def onion(x, y, k=1.0): o = lathe("onion", [(0.0, 0)] + ONP[1:] + [(0.0, .0745)], [PUR], None, tuple(B(x, y)), segs=48); o.scale = (k,) * 3; o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
def bottle(x, y): lathe("oil", [(0.0, 0), (.030, 0), (.033, .006), (.033, .120), (.026, .150), (.013, .172), (.013, .190), (.0, .190)], [mat_simple("oil", (.85, .50, .05), rough=.12, coat=.6)], None, tuple(B(x, y)), segs=48); cylinder("oilcap", .0155, .022, [mat_simple("oilcap", (.75, .08, .04), rough=.4)], None, loc=tuple(B(x, y, .197)), segs=32); cylinder("oillab", .0336, .062, [white], None, loc=tuple(B(x, y, .066)), segs=48)
[onion(*p) for p in ((.075, .035), (.135, .055, .9), (.105, -.005, .85))]; bottle(.17, .10)
for k, (x, y) in enumerate(((-.03, .07), (.0, .115), (-.045, .125))): bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, segments=32, ring_count=16, location=B(x, y, .032)); q = bpy.context.object; q.data.materials.append(mat_simple("tomato", (.62, .035, .02), rough=.25, coat=.4)); bpy.ops.object.shade_smooth()
group(b0, "order")
b0 = snap(); SX = [-.075, -.025, .025, .075]; STK = []
for s in range(4):
    for k in range(26): STK.append((coin(f"st{s}_{k}", B(SX[s], -.12, CT * (k + .5)), (0, 0, k * .7 + (s - 3) * (k > 0))), s, k))
group(b0, "order", "costs", "left")
b0 = snap(); packet("tikha", B(-.33, .13), .70, .15); packet("crispa", B(-.185, .15), .70, -.1); [onion(*p) for p in ((-.29, .02), (-.235, .035, .9))]; backpack("bp2", B(.0, .16, .11), None, .48, math.pi); BPM = empty("mini", B(.27, .16))
for sz, l, m in (((.24, .16, .01), (0, 0, .005), steel), ((.24, .008, .20), (0, .08, .10), white), ((.008, .16, .20), (-.12, 0, .10), white), ((.008, .16, .20), (.12, 0, .10), white), ((.26, .18, .01), (0, 0, .205), blk), ((.26, .012, .075), (0, -.088, .245), yel)): S.box("mini.b", sz, m, l).parent = BPM
quad("mini.s", .255, .074, signm, BPM, (0, -.0955, .245), FACE); G = UVBatch("mini.g", goodsm); rnd = random.Random(3)
for z in (.012, .075, .138):
    S.box("mini.sh", (.23, .06, .004), steel, (0, .045, z)).parent = BPM
    for k in range(9): G.add((.021, .03, rnd.uniform(.03, .05)), (-.1 + k * .025, .04, z + .027), rnd.randrange(64))
G.build(BPM); group(b0, "costs", "left")
b0 = snap(); PCMP = [packet("kruncho", B(-.155, .08), 1.0, .06), packet("alooji", B(.155, .08), 1.0, -.06)]
for sx, t in ((-1, "tag50"), (1, "tag30")): e = empty(t, B(sx * .155, -.055)); e.rotation_euler = (math.radians(-18), 0, 0); S.box("tg", (.125, .004, .068), blk, (0, .003, .035)).parent = e; quad("tgq", .12, .064, img_mat(t, R(t), rough=.6, emit=.15), e, (0, 0, .035), FACE)
CMP = [(coin(f"cp{s}{k}", B(sx, -.14, CT * (k + .5)), (0, 0, k)), k) for s, (sx, n) in enumerate(((-.155, 10), (.155, 6))) for k in range(n)]; group(b0, "compare")
b0 = snap(); clay = mat_simple("clay", (.42, .13, .05), rough=.75, bump=.15, bump_scale=70); lathe("gullak", [(0.0, 0), (.055, 0)] + [(.126 * math.cos(a) ** .9, .098 + .102 * math.sin(a)) for a in [math.radians(-64 + k * 4) for k in range(36)]] + [(.026, .203), (.020, .210), (.018, .225), (.020, .235), (.015, .241), (.0, .242)], [clay], None, tuple(B(0, .02)), segs=72)
S.box("slot", (.052, .008, .02), blk, B(0, -.055, .182), rot=(math.radians(40), 0, 0)); [cylinder("gband", r, .004, [mat_simple("gband", YEL, rough=.6)], None, loc=tuple(B(0, .02, z)), segs=72) for r, z in ((.1255, .085), (.1235, .115))]; SAVE = [coin(f"sv{k}", B(0, 0, 1)) for k in range(4)]; [coin(f"svf{k}", B(x, y, CT * .5 + z * CT), (0, 0, k)) for k, (x, y, z) in enumerate(((-.17, -.06, 0), (-.165, -.055, 1), (.16, -.08, 0), (.10, -.13, 0), (.165, -.075, 1)))]; paper_bag("tb3", B(.26, .30), 1.0); group(b0, "save")

# ---------------- Blinkit store (1000) ----------------
A = lambda x, y, z=0.0: V(1000 + x, y, z); S.box("a_f", (8, 26, .05), S.pbr("square_tiles_03", scale=.5, paint=S.srgb((.80, .80, .80)), paint_mix=.8), A(0, 1, -.025)); S.box("a_c", (8, 14, .05), white, A(0, 3.8, 3.2)); [S.box("a_w", (.1, 14, 3.2), white, A(sx * 2.4, 3.8, 1.6)) for sx in (-1, 1)]; S.box("a_e", (5, .1, 3.2), yel, A(0, 10, 1.6)); quad("a_el", 2.4, .70, signm, None, A(0, 9.93, 2.2), FACE)
G = UVBatch("a_goods", goodsm); rnd = random.Random(11); SB = S.Batch("a_shelves"); tube_ = mat_simple("a_tube", (1, 1, 1), emit=(1, .98, .94), emit_strength=7)
for sx in (-1, 1):
    for k in range(6): z = .14 + k * .43; SB.add((.40, 11.6, .025), steel, A(sx * 1.35, 3.9, z)); goods_row(G, rnd, -1.8, 9.6, 1000 + sx * 1.24, z + .013, .34, "y", sx * -1)
    for y in range(-2, 11, 2): SB.add((.42, .05, 2.6), steel, A(sx * 1.36, y + .05, 1.3))
for y in (-1, 2, 5, 8): SB.add((1.5, .08, .04), tube_, A(0, y, 3.1)); AU.light("a_l", "AREA", A(0, y, 3.0), 55, size=1.3, col=(1, .97, .92))
SB.build(); G.build(); S.box("a_ct", (1.9, .55, .05), white, A(0, 4.2, .875)); S.box("a_cb", (1.8, .5, .85), yel, A(0, 4.2, .425)); PB = [paper_bag(f"pb{k}", A(x, 4.2, .90), 1.0) for k, x in enumerate((-.62, 0, .62))]
PK_ = stander("picker", {"cal", "pack", "shutter", "profit"}, age=.48, skin=SK[2], hair=HR[2], clothes=CAS(6)); cricket.apply_kit(PK_[0], "blinkit24"); b0 = snap(); PPK = packet("namkin", A(0, 4.2, 1.4), .78); group(b0, "pack"); b0 = snap(); SMC = coin("smallcoin", A(0, 4.02, .90 + CR * 1.0), (math.radians(72), 0, 0), 1.0); group(b0, "small"); AU.light("a_ck", "AREA", A(-.8, 2.6, 2.4), 45, size=.9, look=A(0, 4.4, 1.1))
b0 = snap(); CST = empty("calstand", A(.02, -.75, 1.22)); S.box("cs", (.50, .02, .64), blk, (0, .02, .32)).parent = CST; cylinder("csp", .02, 1.25, [steel], CST, loc=(0, .03, -.61)); cylinder("csb", .2, .02, [steel], CST, loc=(0, .03, -1.21)); CALP = {}
for i, m in enumerate((9, 8, 7)): e = CALP[m] = empty(f"cal{m}", (0, .002 - i * .004, .61), CST); quad(f"calq{m}", .46, .562, img_mat(f"cal{m}", R(f"cal{m}"), rough=.8), e, (0, 0, -.281), FACE); S.box("calb", (.46, .001, .562), white, (0, .0015, -.281)).parent = e
[cylinder("ring", .011, .004, [steel], CST, loc=(x, -.008, .61), rot=(0, math.pi / 2, 0)) for x in (-.15, -.05, .05, .15)]; AU.light("cal_k", "AREA", A(-.7, -1.9, 2.3), 16, size=.6, look=A(0, -.75, 1.5)); group(b0, "cal")
b0 = snap(); [S.box("fc", (2.4, .25, 6.4), S.pbr("white_plaster_rough_02", scale=.8, paint=S.srgb((.80, .78, .74)), paint_mix=.7), A(sx * 2.5, -3.3, 3.2)) for sx in (-1, 1)]; S.box("fct", (2.7, .25, 3.8), S.pbr("white_plaster_rough_02", scale=.8, paint=S.srgb((.80, .78, .74)), paint_mix=.7), A(0, -3.3, 4.5)); S.box("fs", (4.0, .16, 1.17), yel, A(0, -3.5, 3.28)); quad("fsq", 3.98, 1.16, img_mat("bk_sign2", R("sign"), rough=.6, emit=.2), None, A(0, -3.585, 3.28), FACE)
SHU = empty("shut", A(0, -3.36, 0)); SHB = S.Batch("shutter"); shm = mat_simple("shut_m", (.42, .44, .47), rough=.4, metal=.6)
for k in range(32): SHB.add((2.6, .03 if k % 2 else .015, .082), shm, (0, 0, .041 + k * .082))
SHB.build(SHU); AU.light("fc_k", "AREA", A(-2.6, -8, 5), 500, size=2.5, col=(1, .95, .88), look=A(0, -3.3, 1.8)); group(b0, "shutter")

# ---------------- profit bay (1500), last year's trapdoor (1800), coin mountain (2100) ----------------
def bay(x0, wall, floor, logo=True, e=1.0):
    S.box("b_f", (14, 14, .05), floor, V(x0, -2, -.025)) if x0 != 1800 else None; S.box("b_w", (14, .1, 6), wall, V(x0, 2.6, 3))
    if logo: quad(f"b_l{x0}", 3.5, 1.02, screen(f"b_l{x0}", R("sign"), e) if x0 == 1800 else signm, None, V(x0, 2.53, 2.62), FACE)
    G = UVBatch("b_g", goodsm); B_ = S.Batch("b_s"); rnd = random.Random(x0)
    for sx in (-1, 1):
        for k in range(5): z = .14 + k * .46; B_.add((1.7, .45, .03), steel, (x0 + sx * 2.75, 2.2, z)); goods_row(G, rnd, x0 + sx * 2.75 - .82, x0 + sx * 2.75 + .82, 2.08, z + .015, .36)
        for dx in (-.86, .86): B_.add((.05, .45, 2.4), steel, (x0 + sx * 2.75 + dx, 2.2, 1.2))
    B_.build(); G.build()
tile = S.pbr("square_tiles_03", scale=.5, paint=S.srgb((.80, .80, .80)), paint_mix=.8); bay(1500, mat_simple("b_deep", (.10, .30, .12), rough=.8), tile); PR = bundles("pr", (1500, 0, 0), 184, 4, 3); AU.light("b_k", "AREA", V(1497.4, -4.2, 4.2), 250, size=2, col=(1, .95, .86), look=V(1500, 0, .8)); AU.light("b_r", "AREA", V(1502.6, -1.4, 3.6), 110, size=1.5, col=(1, .88, .66), look=V(1500, 0, .8)); AU.light("b_t", "AREA", V(1500, .8, 4.2), 40, size=2.5, look=V(1500, 2.6, 1.6))
nightw = mat_simple("n_wall", (.05, .045, .06), rough=.8); nf = mat_simple("n_floor", (.10, .09, .10), rough=.45); bay(1800, nightw, nf, e=.28); HX, HY = 1.7, 1.0
for sz, l in (((6, 14, .05), (-3 - HX / 2, -2)), ((6, 14, .05), (3 + HX / 2, -2)), ((HX, 6, .05), (0, 3 + HY / 2)), ((HX, 8, .05), (0, -4 - HY / 2))): S.box("n_f", sz, nf, V(1800 + l[0], l[1], -.025))
redw = mat_simple("n_red", (.10, .006, .006), rough=.7); [S.box("n_h", sz, redw, V(1800 + l[0], l[1], -2)) for sz, l in (((.05, HY, 4), (-HX / 2, 0)), ((.05, HY, 4), (HX / 2, 0)), ((HX, .05, 4), (0, HY / 2)), ((HX, .05, 4), (0, -HY / 2)))]; S.box("n_hb", (HX, HY, .05), mat_simple("n_glow", (1, .05, .03), emit=(1, .06, .03), emit_strength=3), V(1800, 0, -4)); AU.light("n_hl", "POINT", V(1800, 0, -1.2), 60, col=(1, .10, .06))
DOOR = []
for sx in (-1, 1): e = empty(f"trap{sx}", V(1800 + sx * HX / 2, 0, 0)); S.box("trap", (HX / 2 - .005, HY - .01, .04), steel, (-sx * HX / 4, 0, -.02)).parent = e; [S.box("hz", (.05, HY - .02, .002), mat_simple("hz", (.75, .06, .03), rough=.6), (-sx * (.06 + .0 * k), 0, .001)).__setattr__("parent", e) for k in range(1)]; DOOR.append((e, sx))
LS = bundles("ls", (1800, 0, 0), 156, 4, 3); AU.light("n_k", "AREA", V(1797.6, -4, 4), 230, size=1.6, col=(.80, .86, 1), look=V(1800, 0, .5)); AU.light("n_r", "AREA", V(1802.4, 1.2, 3), 140, size=1, col=(1, .25, .15), look=V(1800, 0, .5)); AU.light("n_w", "AREA", V(1800, .5, 4.2), 60, size=2.5, col=(.8, .85, 1), look=V(1800, 2.6, 1.4))
bay(2100, S.pbr("painted_plaster_wall", scale=.5, paint=S.srgb((.42, .62, .60)), paint_mix=.8), tile); rnd = random.Random(5); Ms = []; MR, MH = 1.75, 1.95
for k in range(3600): a = rnd.uniform(0, 2 * math.pi); q = math.sqrt(rnd.random()); z = MH * (1 - q) ** 1.15; Ms.append(Matrix.Translation((MR * q * math.cos(a), MR * q * math.sin(a), z + .02 + rnd.uniform(-.02, .03))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rnd.gauss(.75, .35), 4, "Y") @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z"))
MT = link(bpy.data.objects.new("mount", coins_mesh("mount", Ms, .068, .011, 20))); core = lathe("m_core", [(MR * (1 - i / 14), MH * (i / 14) ** 1.15) for i in range(14)], [coine], None, (0, 0, 0)); core.parent = MT; MT.location = (2100, 0, -2.2)
Ms = []
for k in range(150):
    p = V(rnd.gauss(0, .26), rnd.gauss(0, .26), rnd.uniform(0, 5)); r_ = Matrix.Rotation(rnd.uniform(0, 6.28), 4, V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)).normalized()); Ms += [Matrix.Translation(p) @ r_, Matrix.Translation(p + V(0, 0, 5)) @ r_]
RN = link(bpy.data.objects.new("rain", coins_mesh("rain", Ms, .068, .011, 20))); RN.location = (2100, 0, 0); AU.light("m_k", "AREA", V(2097.2, -4.4, 4.2), 400, size=2, col=(1, .94, .82), look=V(2100, 0, .9)); AU.light("m_r", "AREA", V(2102.8, -1, 3.6), 220, size=1.4, col=(1, .84, .58), look=V(2100, 0, 1)); AU.light("m_t", "AREA", V(2100, .8, 4.4), 45, size=2.5, look=V(2100, 2.6, 1.6))

# ---------------- home (3000) ----------------
HM = home.living_room((3000.0, 0.0), tv_images=("r22_tv_logo",)); [bpy.data.objects.remove(q) for q in HM["tv_screens"].values()]; HM["tv_light"].data.energy = 0; [setattr(o.location, "x", o.location.x + 3000) for o in bpy.data.objects if o.type == "LIGHT" and o.name in ("lamp", "room_fill") and o.location.x < 100]; H = lambda x, y, z: V(3000 + x, y, z); AU.light("hw", "AREA", H(.9, 1.4, 2.6), 110, size=1.2, col=(1, .86, .70), look=H(0, -1, .8)); AU.light("hw2", "AREA", H(-1.6, .6, 2.4), 60, size=1, col=(1, .92, .82), look=H(0, -1, 1)); FAM = []
for k, (sx, sh, sp) in enumerate(((0, {"scroll", "type", "ads", "tap", "down", "family", "share"}, FEM), (.70, {"family"}, dict(age=.72, weight=.6, skin=SK[1], hair=HR[2], clothes=CAS(3), moustache={"count": 5000})), (-.68, {"family"}, dict(age=.40, skin=SK[2], hair=HR[0], clothes=CAS(5, 2))))):
    P_ = sitter(f"fam{k}", sh, (3000 + sx, -.86), math.pi, seat_z=.49, **sp); FAM.append(P_)
    for s, sg in (("L", 1), ("R", -1)): bpy.data.objects[f"fam{k}.footIK.{s}"].location.y = -.52
UP = (-.06, -.36, .98); PH, PS0 = home.hold_phone(FAM[0][0], FAM[0][1]["R"], UP, (0, -.02, 1.22), FAM[0][1]["root"], R("res"), name="ph24", emit=1.0); bpy.data.objects.remove(PS0)
_n = (PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); _m = PH.matrix_world.copy(); _m.translation += _n * .024 + V(0, 0, .03); PH.matrix_world = _m; SCN = {}
for n in [f"type{k}" for k in range(6)] + ["res", "hi", "pick", "chat0", "chat1"] + [f"scr{k:02d}" for k in range(25)]: SCN[n] = quad("ph24." + n, .069, .15, screen("ps_" + n, R(n), 1.0), PH, (0, 0, .0047), (0, 0, 0))
[setattr(FAM[0][0].pose.bones[f"finger2-{k}.L"], "rotation_euler", (math.radians(6), 0, 0)) for k in (1, 2, 3)]; [setattr(FAM[0][0].pose.bones[f"finger{j}-{k}.L"], "rotation_euler", (math.radians(62), 0, 0)) for j in (3, 4, 5) for k in (1, 2, 3)]; bpy.context.view_layer.update(); PC = PH.matrix_world.translation.copy(); PN = (PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); PU = (PH.matrix_world.to_3x3() @ V(0, 1, 0)).normalized(); PX = PU.cross(PN)
if args[0] == "home":  # shots 'scroll' and 'family' only: phone sits down in the hand, head looks at it
    dn, ou, hd = (.05, 0, 20); people.curl_fingers(FAM[0][0], 'R', .62, .5); _m = PH.matrix_world.copy(); _m.translation += PU * -dn + PN * ou; PH.matrix_world = _m
    for b_, k_ in (("neck02", .4), ("head", .6)):
        pb_ = FAM[0][0].pose.bones[b_]; pb_.rotation_mode = "XYZ"; pb_.rotation_euler = (math.radians(hd * k_), 0, 0)
    bpy.context.view_layer.update()
for k_, sg_ in ((1, 1), (2, -1)):               # father and brother look at her phone
    for b_, a_ in (("neck02", 14), ("head", 26)): pb_ = FAM[k_][0].pose.bones[b_]; pb_.rotation_mode = "XYZ"; pb_.rotation_euler = (math.radians(a_ * .45), math.radians(sg_ * a_), 0)
bpy.context.view_layer.update()
for ob in bpy.data.objects:
    if ob.type == "MESH" and "female_casualsuit" in ob.name.lower():
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower(): nd.image = bpy.data.images.load(os.path.join(UI, "r22_fem2.png"), check_existing=True)

for k, (x, w_, h_, c) in enumerate(((-.80, .55, .75, (.70, .34, .12)), (0.05, .70, .50, (.10, .30, .34)), (.85, .50, .70, (.62, .50, .20)))): S.box("fr", (w_, .03, h_), blk, H(x, -2.48, 1.75)); S.box("fa", (w_ - .07, .01, h_ - .07), white, H(x, -2.462, 1.75)); S.box("fb", (w_ - .22, .01, h_ - .22), mat_simple(f"fb{k}", c, rough=.7), H(x, -2.455, 1.75))

# ---------------- the paid shelf (4000) ----------------
L_ = lambda x, y, z=0.0: V(4000 + x, y, z); S.box("s_f", (12, 12, .05), tile, L_(0, 0, -.025)); S.box("s_w", (12, .1, 5), S.pbr("painted_plaster_wall", scale=.5, paint=S.srgb((.52, .66, .78)), paint_mix=.8), L_(0, 1.2, 2.5)); S.box("s_b", (1.75, .05, 2.25), white, L_(0, .32, 1.12)); [S.box("s_s", (.05, .42, 2.25), blk, L_(sx * .88, .12, 1.12)) for sx in (-1, 1)]; ROW = (.22, .82, 1.42)
for i, z in enumerate(ROW): S.box("s_r", (1.72, .42, .03), steel, L_(0, .12, z - .015)); S.box("s_e", (1.72, .015, .06), yel if i == 2 else blk, L_(0, -.095, z - .03))
S.box("s_t", (1.8, .46, .06), blk, L_(0, .10, 2.22)); S.box("s_tl", (1.6, .05, .02), tube_, L_(0, -.05, 2.18)); K_ = ("tikha", "namkin", "desi", "crispa", "alooji")
for i, z in enumerate(ROW):
    for c in range(5):
        for dp in (0, 1):
            if not (dp == 0 and c == 2 and i in (0, 2)) and not (i == 2 and c == 2): packet(K_[(c * 2 + i * 3) % 5], L_((c - 2) * .325, .02 + dp * .13, z), 1.35, .04 * (c - 2))
quad("s_ad", .15, .08, img_mat("tagad", R("tagad"), rough=.6, emit=.4), None, L_(0, -.105, ROW[2] - .03), FACE); KR = packet("kruncho", L_(0, -.02, ROW[0]), 1.35); S.box("s_tb", (.55, .5, .85), teak, L_(1.05, -.75, .425)); PAY = link(bpy.data.objects.new("pay", BUN)); PAY.scale = (1.25,) * 3
BR = stander("brand", {"shelf"}, age=.62, weight=.55, skin=SK[1], hair=HR[0], clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], moustache={"count": 5000}); AU.light("s_k", "AREA", L_(-1.8, -3.2, 3.2), 190, size=1.4, col=(1, .96, .9), look=L_(0, 0, 1)); AU.light("s_l", "SPOT", L_(0, -1.6, 3.0), 220, size=.2, col=(1, .92, .72), look=L_(0, 0, 1.55), spot=20); AU.light("s_r2", "AREA", L_(2.4, -1.2, 2.6), 90, size=1, col=(1, .9, .75), look=L_(.7, -.6, 1.2))


# ---------------- timeline ----------------
def shot(T): k = max(i for i, (_, a) in enumerate(SHOTS) if T >= a - 1e-4); return SHOTS[k][0], T - CUTS[k], (T - CUTS[k]) / (CUTS[k + 1] - CUTS[k])
def ph(d0, d1, e, up=0.0, lens=58, side=0.0): return (PC + PN * lerp(d0, d1, e) + PU * (up + .02) + PX * side, PC + PU * up, lens)
RX = lambda T: -14 + 7.5 * T


def state(T):
    n, t, e = shot(T); st = 5.6; sky = .22
    if n == "ride": x = RX(T); c = (lerp((x - 3.5, .15, 1.75), (x - 2.3, -.5, 1.55), ss(0, 1, e)), lerp((x + .3, 2.0, 1.05), (x + .1, 2.0, 1.1), e), 30); sky = 1.0
    elif n == "door": c = (lerp(D(-1.35, -2.75, 1.52), D(-1.0, -2.25, 1.45), e), D(.02, 0, 1.17), 35)
    elif n == "coin": c = (lerp(B(.06, -.62, .17), B(.02, -.52, .13), e), B(0, 0, .075), 50); st = 4
    elif n == "order": c = (lerp(B(.12, -1.16, .36), B(.0, -1.00, .33), e), B(0, .06, .175), 42); st = 4.5
    elif n == "costs": c = (lerp(B(-.14, -1.12, .42), B(.10, -1.06, .40), ss(.0, .95, e)), lerp(B(-.10, .02, .15), B(.04, .02, .15), ss(.0, .95, e)), 33); st = 5.6
    elif n == "left": c = (lerp(B(.075, -.46, .27), B(.075, -.38, .21), e), B(.075, -.115, .012), 50); st = 5.6
    elif n == "cal": c = (lerp(A(-.10, -2.35, 1.60), A(-.02, -2.12, 1.56), e), A(.03, -.75, 1.56), 42); st = 4
    elif n == "profit": c = (lerp(V(1498.6, -5.7, 2.2), V(1499.3, -5.2, 2.05), e), V(1500, 0, 1.22), 30); st = 8
    elif n == "loss": c = (lerp(V(1799.4, -4.7, 2.7), V(1799.9, -4.2, 3.0), e), V(1800, .1, .62), 31); st = 8
    elif n == "shutter": c = (lerp(A(.4, -8.9, 1.55), A(.2, -8.2, 1.55), e), A(0, -3.3, 1.95), 29); st = 8; sky = .6
    elif n == "pack": c = (lerp(A(.45, 2.15, 1.72), A(.25, 2.45, 1.62), e), A(0, 4.4, 1.22), 32)
    elif n == "river": u = ss(0, .85, e); c = (lerp((-16, .3, 1.15), (-19, .6, 9.5), u), lerp((2, 0, .8), (12, 0, -.5), u), 27); st = 16; sky = 1.0
    elif n == "small": c = (lerp(A(.05, 3.42, 1.03), A(.02, 3.52, .99), e), A(0, 4.05, .965), 50); st = 4
    elif n == "mount": u = ss(.1, .75, e); c = (lerp(V(2100.3, -3.6, .9), V(2100, -6.3, 1.5), u), lerp(V(2100, 0, .75), V(2100, 0, 1.45), u), 30); st = 11
    elif n == "scroll": c = (lerp(H(.62, .55, 1.32), H(.42, .30, 1.26), e), H(.0, -.95, .98), 38)
    elif n == "type": c = ph(.37, .34, e); st = 11
    elif n == "ads": c = ph(.33, .27, e, .012); st = 11
    elif n == "shelf": c = (lerp(L_(-.10, -4.5, 1.50), L_(.15, -4.0, 1.45), e), L_(.34, 0, 1.16), 31); st = 8
    elif n == "tap": c = ph(.36, .33, e, .0, 50, -.02); st = 11
    elif n == "down": c = ph(.33, .30, e); st = 11
    elif n == "compare": c = (lerp(B(-.06, -1.05, .36), B(.05, -.95, .32), e), B(0, 0, .15), 36); st = 5.6
    elif n == "family": c = (lerp(H(-.45, 1.95, 1.42), H(-.20, 1.70, 1.36), e), H(.01, -1.0, .92), 27); st = 8
    elif n == "share": c = ph(.35, .31, e); st = 11
    else: c = (lerp(B(-.10, -.80, .42), B(.04, -.98, .36), ss(0, 1, e)), lerp(B(0, 0, .15), B(.03, .04, .14), e), 42); st = 8
    return n, t, e, c, st, sky


cam = S.camera(lens=30, dof=5.6); t0 = time.time(); _h = {}; DYN = set()
def key(o, *paths, f):
    for p in paths: o.keyframe_insert(p, frame=f)
def dh(o, v, f):
    DYN.add(o)
    if _h.get(o.name) != v or f == 1: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v
def dhs(o, v, f, first):                         # like dh, but always re-keyed at a cut
    if first: _h.pop(o.name, None)
    dh(o, v, f)
SEQ = {}
def drop(T, a, h, d): u = min(1.0, max(0.0, (T - a) / d)); return h * (1 - u * u)


rndl = random.Random(9); FALL = [(rndl.uniform(0, .10), rndl.uniform(-1.2, 1.2), rndl.uniform(-.12, .12), rndl.uniform(-.10, .10)) for _ in LS]
place(RD, D(-.56, 0), math.pi / 2); place(W1, D(.60, 0), -math.pi / 2); place(PK_, A(0, 4.86), 0); place(BR, L_(1.12, -.10), math.radians(-12))
for f in range(1, N + 1):
    T = (f - 1) / FPS; n, t, e, (cl, lk, lens), st, sky = state(T); first = f == 1 or shot(T - 1 / FPS)[0] != n
    cl = V(*cl); lk = V(*lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens; cam.data.dof.focus_distance = (lk - cl).length; cam.data.dof.aperture_fstop = st; key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    if first or f == int(round(CUTS[[a for a, _ in SHOTS].index(n) + 1] * FPS)): BG.inputs[1].default_value = sky; BG.inputs[1].keyframe_insert("default_value", frame=f)
    if n == "ride": SCO.location = (RX(T), 2.0, 0); SCO.rotation_euler = (.0, 0, math.pi / 2 + .012 * math.sin(T * 3)); key(SCO, "location", "rotation_euler", f=f)
    if n in ("ride", "river", "shutter") and first: SUN.rotation_euler = (math.radians(42), 0, math.radians(-38 if n == "ride" else 215)); key(SUN, "rotation_euler", f=f)
    if n == "river": RIV.location = (3.2 * t, 0, 0); key(RIV, "location", f=f)
    if n == "door":
        if first: place(RD, D(-.56, 0), math.pi / 2); key(RD[1], "location", "rotation_euler", f=f)
        u = ss(.10, .95, t); x = lerp(-.10, .02, u); DB.location = D(x, 0, 1.0 + .015 * math.sin(math.pi * u)); key(DB, "location", f=f); w_ = ss(.05, .55, t)
        hands(RD, D(x - .16, .05, 1.09), D(x - .16, -.05, 1.09), f); hands(W1, lerp(D(.42, -.18, .98), D(x + .16, -.05, 1.09), w_), lerp(D(.42, .18, .98), D(x + .16, .05, 1.09), w_), f)
    if n == "coin": q = max(0, T - 5.08); z = drop(T, 4.80, .55, .28); C1.location = B(0, 0, CR * 1.5 + z); C1.rotation_euler = (math.pi / 2, 0, 14 * math.exp(-3.4 * q) - 14 * math.exp(-3.4 * 1.1) + .12); key(C1, "location", "rotation_euler", f=f)
    if n in ("order", "costs", "left"):
        for o, s, k in STK:
            z0 = CT * (k + .5); p = B(SX[s], -.12, z0)
            if n == "order": a = 6.92 + s * .20 + k * .010; dhs(o, T < a, f, first); p.z += drop(T, a, .25, .13)
            else:
                dhs(o, False, f, first)
                if s < 3: a = 8.78 + s * .13; g = B(-.315 + s * .05, -.045, z0)
                elif k >= 13: a = 9.50; g = B(0, -.01, CT * (k - 13 + .5))
                elif k >= 1: a = 10.36; g = B(.27, .01, CT * (k - 1 + .5))
                else: a = 99; g = p
                u = ss(a + k * .003, a + .42 + k * .003, T); p = p.lerp(g, u) + V(0, 0, .055 * math.sin(math.pi * u))
            o.location = p; key(o, "location", f=f)
    if n == "cal":
        for m, a in ((7, 13.50), (8, 13.98), (9, 99)): u = ss(a, a + .34, T); CALP[m].rotation_euler = (math.radians(-172) * u, 0, 0); key(CALP[m], "rotation_euler", f=f)
    if n in ("cal", "shutter", "pack") and first: place(PK_, A(0, 4.86), 0); key(PK_[1], "location", "rotation_euler", f=f)
    if n in ("cal", "shutter", "pack"):
        a = .5 - .5 * math.cos(2 * math.pi * (t + (.0 if n == "pack" else .4)) / 1.7); p = lerp(A(-.12, 4.40, 1.50), A(-.04, 4.27, 1.27), a); hands(PK_, A(.15, 4.33, 1.12), (p[0] - .05, p[1] + .05, p[2] + .06), f)
        PPK.location = V(*p) + V(.02, -.03, -.20); PPK.rotation_euler = (0, 0, .15); key(PPK, "location", "rotation_euler", f=f)
    if n == "shutter": SHU.location.z = 2.45 * ss(22.52, 23.35, T); key(SHU, "location", f=f)
    if n == "profit":
        if first: place(RD, (1498.72, -.10, 0), .28); place(PK_, (1501.28, -.10, 0), -.28); [key(P_[1], "location", "rotation_euler", f=f) for P_ in (RD, PK_)]
        for P_ in (RD, PK_): c0 = P_[1].matrix_world; u = ss(17.55, 17.95, T) * (1 if P_ is RD else 1); w_ = .04 * math.sin(T * 9) * u; hands(P_, c0 @ V(.24, -.02 - .26 * u, .82 + (.95 + w_) * u), c0 @ V(-.24, -.02 - .26 * u, .82 + (.95 - w_) * u), f)
        for i, (o, p) in enumerate(PR): a = 15.62 + i * .0092; dhs(o, T < a, f, first); o.location = p + V(0, 0, drop(T, a, .9, .16)); key(o, "location", f=f)
    if n == "loss":
        for o_, sx in DOOR: o_.rotation_euler = (0, sx * math.radians(88) * min(1, max(0, (T - 21.30) / .16)) ** 2 * -1, 0); key(o_, "rotation_euler", f=f)
        for i, (o, p) in enumerate(LS): d_, r_, vx, vy = FALL[i]; q = max(0, T - 21.34 - (p.z / .85) * .10 - d_ * .6); o.location = p + V(vx * q, vy * q, -4.9 * q * q); o.rotation_euler = (r_ * q * 2, -r_ * q * 1.4, 0); dhs(o, o.location.z < -3.9, f, first); key(o, "location", "rotation_euler", f=f)
    if n == "mount": MT.location.z = lerp(-2.05, 0, ss(29.35, 31.55, T)); RN.location.z = MT.location.z + 1.2 - (T * 4.6) % 5; key(MT, "location", f=f); key(RN, "location", f=f)
    if n in ("scroll", "type", "ads", "tap", "down", "family", "share"):
        s = "res"
        if n == "scroll": s = f"scr{int(24 * (.5 - .5 * math.cos(2 * math.pi * t / 2.6))):02d}"
        elif n == "type": s = f"type{sum(T >= a for a in (35.02, 35.17, 35.32, 35.47, 35.62))}" if T < 36.10 else "res"
        elif n == "ads": s = "hi" if T >= 36.98 else "res"
        elif n == "down": s = f"scr{int(round(24 * min(1, max(0, (T - 44.90) / .85)))):02d}"
        elif n == "share": s = "chat1" if t > .35 else "chat0"
        for k, q in SCN.items(): dhs(q, k != s, f, first)
        T_ = FAM[0][1]; T_["R"].location = UP; lh = V(.14, -.30, .62)
        if n == "tap":                           # finger goes for the first ADD, stops, moves away
            iv = T_["root"].matrix_world.inverted(); near = iv @ (PC + PX * -.124 + PU * -.097 + PN * .05); far = iv @ (PC + PX * -.22 + PU * -.24 + PN * .06); u = ss(41.75, 42.55, T) - ss(43.55, 44.05, T); lh = far.lerp(near, u)
        elif n == "scroll": lh = V(.10, -.30, .80)
        T_["L"].location = lh; [key(T_[s_], "location", f=f) for s_ in "LR"]
        if n == "family": w_ = .5 + .5 * math.sin(T * 3); FAM[1][1]["L"].location = (.14, -.30, .62); FAM[1][1]["R"].location = lerp((-.14, -.32, .66), (-.16, -.40, .90), w_); FAM[2][1]["R"].location = (-.14, -.30, .62); FAM[2][1]["L"].location = lerp((.14, -.32, .66), (.24, -.44, 1.0), ss(48.5, 49.1, T)); [key(P_[1][s_], "location", f=f) for P_ in FAM[1:] for s_ in "LR"]
    if n == "shelf":
        u = ss(38.72, 39.12, T); g = ss(39.18, 39.45, T); p = lerp(L_(.80, -.52, 1.12), L_(1.00, -.72, .86), u); PAY.location = p; PAY.rotation_euler = (0, 0, .25); key(PAY, "location", "rotation_euler", f=f); q = lerp((p[0] + .03, p[1] + .05, p[2] + .085), tuple(L_(1.12, -.45, 1.08)), g); hands(BR, L_(1.40, -.14, .84), q, f)
        a = ss(39.45, 39.65, T); b = ss(39.60, 40.12, T); c_ = ss(40.08, 40.28, T); KR.location = L_(0, -.02 - .20 * a + .20 * c_, ROW[0] + (ROW[2] - ROW[0]) * b + .03 * math.sin(math.pi * b)); key(KR, "location", f=f)
    if n == "compare":
        for i, o in enumerate(PCMP): o.location = B((-.155, .155)[i], .08, drop(T, (46.25, 46.42)[i], .22, .2)); key(o, "location", f=f)
        for o, k in CMP: a = 46.75 + k * .045; dhs(o, T < a, f, first); o.location.z = TZ + CT * (k + .5) + drop(T, a, .15, .12); key(o, "location", f=f)
    if n == "save":
        for k, o in enumerate(SAVE):             # coins drop edge-on through the slot
            a = 51.75 + k * .72; u = (T - a) / .42; dhs(o, not 0 <= u < 1, f, first); sl = B(0, -.055, .182); o.location = sl + V(0, -.004, .30 * (1 - u * u) - .012) + V(0, -.05 * (1 - u), 0); o.rotation_euler = (math.radians(90), 0, .10 * math.sin(k)); key(o, "location", "rotation_euler", f=f)

# ---------------- who is drawn in which shot ----------------
starts = [(n, int(round(c * FPS)) + 1) for n, c in SHOTS]; sc.frame_set(1)
ZX = dict(street=0, door=400, table=600, store=1000, bay=1500, pit=1800, mount=2100, home=3000, shelf=4000); ZOF = dict(ride="street", river="street", door="door", coin="table", order="table", costs="table", left="table", compare="table", save="table", cal="store", shutter="store", pack="store", small="store", profit="bay", loss="pit", mount="mount", scroll="home", type="home", ads="home", tap="home", down="home", family="home", share="home", shelf="shelf")
def owner(o):
    while o: 
        if o in WHO: return o
        o = o.parent
for o in bpy.data.objects:
    if o.type in ("EMPTY", "ARMATURE") or o is cam: continue
    w = owner(o); cx = (o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)).x if o.type == "MESH" else o.matrix_world.translation.x; z = None if o is SUN else min(ZX, key=lambda k: abs(ZX[k] - cx)); subs = [m for m in o.modifiers if m.type == "SUBSURF"] if w and o.type == "MESH" else []
    for n, f in starts:
        on = (n in ("ride", "river", "shutter")) if o is SUN else (n in WHO[w]) if w and o not in ONLY else (n in ONLY[o]) if o in ONLY else ZOF[n] == z
        if o in DYN:
            if not on: o.hide_render = True; o.keyframe_insert("hide_render", frame=f)
        else: o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = n in WHO[w] and n not in ("ride",); m.keyframe_insert("show_render", frame=f)
cutf = {f - 1 for _, f in starts[1:]}; ROOTS = {P_[1] for P_ in (RD, PK_, W1, BR)}
for ow in list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None] + [sc.world.node_tree]:
    ad = getattr(ow, "animation_data", None)
    if ad and ad.action:
        for la in ad.action.layers:
            for sp in la.strips:
                for cb in sp.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if ow in ROOTS or ow is SUN or int(round(kp.co[0])) in cutf or "render" in fc.data_path else "LINEAR"
print("baked in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

# ---------------- moods: one process per part of the story ----------------
for b_, a_ in (("neck02", 10), ("head", 18)): pb_ = PK_[0].pose.bones[b_]; pb_.rotation_mode = "XYZ"; pb_.rotation_euler = (math.radians(a_ if args[0] == "store" else 0), 0, 0)   # worker looks at the bag
GROUPS = dict(night=["ride"], door=["door"], morning=["river", "shutter"], table=["coin", "order", "costs", "left", "compare", "save"], store=["cal", "pack", "small"], bay=["profit", "loss", "mount"], home=["scroll", "family"], phone=["type", "ads", "tap", "down", "share"], shelf=["shelf"])
G_ = args[0]; mode = args[1] if len(args) > 1 else "still"; samples = int(args[2]) if len(args) > 2 else 24
S.render_settings(1080, 1920, samples=samples, motion_blur=False); S.haze(color=(.80, .81, .80), amount=.30); Q.engine("eevee", samples); sc.render.motion_blur_position = "START"; Q.skin(); L = bpy.data.objects
def lt(n, k=1.0, col=None, size=None):
    for o in [o for o in L if o.type == "LIGHT" and o.name.split(".")[0] == n]:
        o.data.energy *= k
        if col: o.data.color = col
        if size: o.data.size = size
WARM, COOL = (1, .80, .56), (.60, .76, 1); Q.polish("pbr_square_tiles_03", .45)
if G_ == "night": Q.wet_night_street(focus=-4); Q.rain(-20, 45, -5, 7, 1, 90); Q.headlight(next(o for o in L if o.type == "MESH" and any(m and m.name == "scooter_lamp" for m in o.data.materials)))
elif G_ == "door": lt("d_k", .42, (.55, .70, 1)); lt("d_i", 3.4, (1, .70, .40)); lt("d_r", .9, (.45, .62, 1)); Q.comp(bloom=(1.0, .3, .5)); Q.sky(.05)
elif G_ == "morning": Q.golden_morning({1: (.78, .50, -.36), 0: (.62, .70, -.50)}, starts, "river"); lt("fc_k", .28, (.75, .85, 1))
elif G_ == "table": lt("t_k", .62, (.86, .92, 1)); lt("t_bg", 1.15, (1, .90, .74)); lt("t_r", 1.5, WARM); Q.window_sun(B(-1.5, -1.25, 1.25), B(.02, .05, .06), 850); Q.sky(.22); Q.comp(bloom=(1.0, .22, .5))
elif G_ == "store": lt("a_l", .75, (.90, .96, 1)); lt("a_ck", 1.9, WARM, .6); lt("cal_k", 1.6, WARM); Q.sky(.10); Q.comp(bloom=(1.0, .28, .5))
elif G_ == "bay": [setattr(o.data, "specular_factor", 0) for o in L if o.type == "LIGHT" and o.name.split(".")[0] in ("n_k", "n_r", "n_w")]; lt("b_k", 1.35, WARM, 1.0); lt("b_r", .8, COOL); lt("b_t", 1.6, (1, .80, .45)); lt("m_k", 1.25, WARM, 1.0); lt("m_r", .8, (1, .75, .4)); lt("m_t", 1.6, (1, .80, .45)); lt("n_k", .8, (.55, .68, 1), .9); bpy.data.materials["n_floor"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .22; Q.sky(.08); Q.comp(bloom=(1.0, .3, .5))
elif G_ in ("home", "phone"):
    if G_ == "home": hp = PH.matrix_world.translation; face = V(3000, -.95, 1.30); Q.area("phone_glow", hp + (face - hp).normalized() * .03, .14, .16, (.84, .91, 1), face)
    lt("hw", 1.05, (1, .76, .52), .6); lt("hw2", 1.5, (.72, .82, 1)); lt("lamp", 1.3, (1, .62, .30)); lt("room_fill", .35, (.55, .68, 1)); Q.sky(.05); Q.comp(bloom=(1.0, .25, .5))
elif G_ == "shelf": lt("s_k", .75, COOL); lt("s_l", 2.0, WARM); lt("s_r2", 1.6, WARM); Q.sky(.08); Q.comp(bloom=(1.0, .3, .5))
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "blinkit24_v2"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100")); t0 = time.time(); k_ = 0
EN = dict(zip([n for n, _ in SHOTS], [f for _, f in starts[1:]] + [N + 1])); ST = dict(starts)
for n in GROUPS[G_]:
    fr = list(range(ST[n], EN[n])); fr = fr if mode == "all" else [fr[int(len(fr) * float(u))] for u in os.environ.get("AT", ".75").split(",")]
    if os.environ.get("ONLY") and n not in os.environ["ONLY"].split(","): continue
    if os.environ.get("PART"): a_, b_ = map(int, os.environ["PART"].split("/")); fr = fr[a_::b_]
    for f in fr:
        p = os.path.join(OUT, f"f{f:04d}.png")
        if mode == "all" and os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True); k_ += 1
print("RENDERED", G_, k_, "frames,", round((time.time() - t0) / max(1, k_), 2), "s each")
