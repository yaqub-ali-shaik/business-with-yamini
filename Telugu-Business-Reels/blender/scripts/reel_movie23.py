"""Reel 23 "Movie ticket: who gets your Rs 100" (48.32 s, audio/movie/r23.wav). Rapido/IPL 3D look, 23 shots cut on the words.
One idea all through: a ticket torn at exactly 28 parts of 100; then 100 bundles (1 bundle = Rs 1 crore, true count) split 28 / 72; then the poster tears at the same place.
Numbers: numbers_movie23.py. Pictures: make_ui_movie23.py. No captions, music or SFX.
Blender -b --python reel_movie23.py -- [hero | mid | mid:0/2 | all:0/2 | t:1.0,3.5] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, auction as AU
import people
from auto import mat_simple, cylinder, rounded_box, mat_image
from props import img_mat, quad, UI
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
which = args[0] if args else "mid"
FPS = 30; N = 1450; DUR = N / FPS
SHOTS = [("hook", 0.0), ("prod", 2.70), ("tear", 4.20), ("bunny", 5.84), ("rest", 8.42), ("hall", 9.84), ("tax", 10.80), ("dist", 11.74), ("beam", 13.42), ("release", 14.94), ("poster", 16.48), ("public", 19.34),
         ("split", 22.10), ("film", 26.62), ("glow", 29.56), ("loss", 31.44), ("ott", 34.20), ("rights", 35.50), ("walk", 37.62), ("rip", 39.98), ("fight", 41.36), ("phone", 43.98), ("cta", 45.44)]
SHOTS = [(n, round(a * FPS) / FPS) for n, a in SHOTS]; CUTS = [a for _, a in SHOTS] + [DUR]
t_build = time.time(); S.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
R = lambda n: os.path.join(UI, "r23_" + n + ".png")


def V(*a): return Vector(a)
def link(o): sc.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))
def empty(n, loc, parent=None): e = link(bpy.data.objects.new(n, None)); e.location = loc; e.parent = parent; return e
def protect():                                  # MPFB clears unused materials: protect ours first
    for m in bpy.data.materials: m.use_fake_user = True
def stand_person(spec): protect(); return AU.stand_person(spec)


def screen(name, path, e=1.0):                 # a lit picture: no lamp glare on it
    m = img_mat(name, path, rough=1.0, emit=e); b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; return m


FACE = (math.pi / 2, 0, 0)
SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo"); EB = "eyebrow009/eyebrow009.mhclo"
FY, FM = "indian_female_young/indian_female_young.mhmat", "indian_female_mid/indian_female_mid.mhmat"
CAS = lambda k, sh=6: [f"male_casualsuit0{k}/male_casualsuit0{k}.mhclo", f"shoes0{sh}/shoes0{sh}.mhclo"]
FEM = ["female_casualsuit01/female_casualsuit01.mhclo", "shoes02/shoes02.mhclo"]
SUIT = ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]
HEROSPEC = {"name": "hero", "age": .5, "weight": .5, "muscle": .75, "skin": SK[0], "hair": HR[2], "eyebrows": EB, "moustache": {"style": "full"}, "clothes": CAS(3)}

if which == "hero":                             # the invented film's hero, cut out, for the poster and the cinema screen
    rig, root, P_ = stand_person(HEROSPEC); P_["L"].location = (.24, -.10, 1.02); P_["R"].location = (-.26, -.06, 1.02)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .02, .02, 1)
    AU.light("k", "AREA", (-1.6, -2.2, 2.6), 130, size=.8, col=(1, .82, .6), look=(0, 0, 1.4))
    for sx in (-1, 1): AU.light("r", "AREA", (sx * 1.5, 1.4, 2.2), 260, size=.6, col=(1, .5, .18), look=(0, 0, 1.4))
    S.camera(lens=60, loc=(0, -3.6, 1.05), look=(0, 0, 1.28)); S.render_settings(1100, 1500, samples=32, fast=True); sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = R("hero"); bpy.ops.render.render(write_still=True); print("HERO ok"); sys.exit()

# ---------------- world: daylight on the street shots, near dark inside (strength keyed per shot) ----------------
W_ = S.world("qwantani_mid_morning_puresky_2k.hdr", strength=1.0, rot=2.2); BG = W_.node_tree.nodes["Background"]; SUN = S.sun(elev=46, azim=-32, energy=3.6)

# ---------------- money: 1 bundle = Rs 1 crore ----------------
bw, bd, bh = AU.BRICK; band = mat_simple("paper_band", (0.55, 0.40, 0.22), rough=0.8); note = img_mat("m_note", os.path.join(UI, "b19_note.png"), rough=0.8)
def bundle_mesh():
    vs, fs, mi, uv = [], [], [], []
    for (sx, sy, sz, m, top) in ((bw, bd, bh, 0, 2), (.03, bd + .002, bh + .001, 1, None)):
        b = len(vs); vs += [(dx * sx / 2, dy * sy / 2, dz * sz / 2 + bh / 2) for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for k, q in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))): fs.append(tuple(b + i for i in q)); mi.append(top if (k == 1 and top) else m); uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new("bundle"); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in (AU.cash_mat(), band, note)]; me.polygons.foreach_set("material_index", mi); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.update(); return me
BM = bundle_mesh()
def stack(o, cols, rows, lays, s=1.0, rz=0.0):   # -> [(object, resting z)] bottom layer first
    L = []; rnd = random.Random(cols * 100 + lays); o = V(*o)
    for k in range(lays):
        for r in range(rows):
            for c in range(cols):
                b = link(bpy.data.objects.new("bn", BM)); b.scale = (s,) * 3; p = V((c - (cols - 1) / 2) * (bw + .006) * s, ((rows - 1) / 2 - r) * (bd + .006) * s, k * (bh + .0008) * s); b.location = o + p; b.rotation_euler = (0, 0, rz + rnd.uniform(-.014, .014)); L.append((b, b.location.z))
    return L


# ---------------- a sheet torn at 28 parts of 100 ----------------
def torn(name, w, h, mat, back, frac=.28, seed=5, teeth=26, amp=.012):
    rnd = random.Random(seed); edge = [((frac - .5) * w + (rnd.uniform(-amp, amp) * w if 0 < i < teeth else 0), (-.5 + i / teeth) * h) for i in range(teeth + 1)]; out = []
    for tag, pts in (("a", [(-w / 2, -h / 2)] + edge + [(-w / 2, h / 2)]), ("b", [(w / 2, h / 2)] + edge[::-1] + [(w / 2, -h / 2)])):
        ox = -w / 2 + frac * w / 2 if tag == "a" else w / 2 - (1 - frac) * w / 2; me = bpy.data.meshes.new(name + tag); me.from_pydata([(x - ox, y, 0) for x, y in pts], [], [tuple(range(len(pts)))]); ul = me.uv_layers.new()
        for li, lp in enumerate(me.loops): x, y = pts[lp.vertex_index]; ul.data[li].uv = (x / w + .5, y / h + .5)
        me.materials.append(mat); me.materials.append(back); ob = link(bpy.data.objects.new(name + tag, me)); so = ob.modifiers.new("s", "SOLIDIFY"); so.thickness = .0012 * max(1, w); so.offset = -1; so.material_offset = 1; so.material_offset_rim = 1; out.append((ob, ox))
    return out


# ---------------- crowd: real 3D people, frozen in two poses and reused ----------------
CROWD = {}
def freeze(name, rig, root):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); col = bpy.data.collections.new(name); inv = root.matrix_world.inverted()
    for o in rig.children_recursive:
        if o.type != "MESH" or o.hide_render: continue
        ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); q = bpy.data.objects.new(name + "." + o.name, me); q.matrix_world = inv @ ev.matrix_world; col.objects.link(q)
    CROWD[name] = col
for k, sp in enumerate((dict(age=.42, skin=SK[0], hair=HR[0], clothes=CAS(3)), dict(age=.40, gender=0.0, skin=FY, hair="braid01_black/braid01_black.mhclo", clothes=FEM), dict(age=.55, skin=SK[1], hair=HR[1], clothes=CAS(4, 2)), dict(age=.40, skin=SK[2], hair=HR[2], clothes=CAS(5, 2)), dict(age=.62, gender=0.0, weight=.6, skin=FM, hair="long01_black/long01_black.mhclo", clothes=FEM))):
    rig, root, P_ = stand_person({"name": f"v{k}", "weight": .5, "eyebrows": EB, **sp}); freeze(f"s{k}", rig, root)
    P_["L"].location = (.26, -.10, 1.98); P_["R"].location = (-.24, -.14, 1.90 if k % 2 else 2.0); P_["poleL"].location = (.55, .1, 1.5); P_["poleR"].location = (-.55, .1, 1.5); freeze(f"u{k}", rig, root)
    P_["L"].location = (.20, -.34, 1.12); P_["R"].location = (-.16, -.44, 1.14); P_["poleL"].location = (.4, .35, .95); P_["poleR"].location = (-.4, .35, .95); freeze(f"g{k}", rig, root)
    for o in [o for o in rig.children_recursive] + [rig] + list(root.children_recursive) + [root]:
        try: bpy.data.objects.remove(o)
        except ReferenceError: pass
def person(kind, loc, rz=0.0): e = empty("p_" + kind, loc); e.instance_type = "COLLECTION"; e.instance_collection = CROWD[kind]; e.rotation_euler = (0, 0, rz); return e
PI = math.pi

# ---------------- the theatre (0) ----------------
cream = S.pbr("white_plaster_rough_02", scale=.5, paint=S.srgb((.96, .88, .70)), paint_mix=.75); redp = S.pbr("painted_plaster_wall", scale=.5, paint=S.srgb((.70, .12, .12)), paint_mix=.8); tile = S.pbr("square_tiles_03", scale=.8); dark = mat_simple("in_dark", (.03, .022, .02), rough=.8); blk = mat_simple("pl_blk", (.03, .03, .05), rough=.25, coat=.6); gold = mat_simple("st_gold", (1, .70, .28), rough=.25, metal=.9); woodm = mat_simple("w_dark", (.20, .09, .04), rough=.4, coat=.4); steel = mat_simple("w_steel", (.55, .56, .58), rough=.3, metal=.9)
S.box("x_pave", (40, 9, .16), tile, (0, -4.5, -.08)); S.box("x_road", (80, 12, .1), S.pbr("worn_asphalt", scale=1.0), (0, -15, -.16)); kb = S.Batch("kerb")
for i in range(-20, 20): kb.add((.98, .25, .2), mat_simple(f"kerb{i % 2}", ((.03,) * 3, (.85, .85, .8))[i % 2], rough=.8), (i + .5, -9.1, -.08))
kb.build(); fb = S.Batch("facade")                 # booking window at x -3 (z 1.0-2.0), doors x -.4..4.4
for sz, m, l in (((2.0, .4, 12), cream, (-4.8, .2, 6)), ((1.5, .4, .98), redp, (-3.05, .2, .49)), ((1.5, .4, 9.95), cream, (-3.05, .2, 7.02)), ((1.9, .4, 12), cream, (-1.35, .2, 6)), ((4.8, .4, 8.9), cream, (2.0, .2, 7.55)), ((2.4, .4, 12), cream, (5.6, .2, 6)), ((13.2, .5, .35), redp, (.4, .1, 12.1)), ((13.2, .46, .22), redp, (.4, .12, 3.55)), ((1.9, .44, .98), redp, (-1.35, .2, .49)), ((2.0, .44, .98), redp, (-4.8, .2, .49)), ((2.4, .44, .98), redp, (5.6, .2, .49)), ((1.5, 2.6, .05), dark, (-3.05, 1.7, 2.6)), ((1.5, .05, 2.6), mat_simple("bk_in", (.25, .42, .46), rough=.8), (-3.05, 2.4, 1.3)), ((4.8, .1, 3.1), dark, (2.0, 2.6, 1.55)), ((4.8, 2.4, .05), dark, (2.0, 1.4, 3.08)), ((5.6, 1.9, .16), redp, (2.0, -.85, 3.30))): fb.add(sz, m, l)
for sx in (-1, 1): fb.add((.05, 2.2, 2.6), dark, (-3.05 + sx * .77, 1.5, 1.3))
fb.add((1.9, .55, .06), woodm, (-3.05, -.08, 1.0))
for k in range(9): fb.add((.016, .016, .62), steel, (-3.05 - .68 + k * .17, .1, 1.72))
for k in range(2): fb.add((1.5, .02, .02), steel, (-3.05, .1, 1.42 + k * .3))
for k in range(4):
    for sx in (-1, 1): fb.add((.05, .06, 2.6), gold, (.2 + k * 1.2 + sx * .55, .42, 1.3))
    fb.add((1.06, .03, 2.6), mat_simple("door_gl", (.10, .05, .04), rough=.1, coat=1), (.2 + k * 1.2, .44, 1.3))
for x, h, m in ((-13, 9, S.pbr("yellow_plaster", scale=.5)), (13.5, 10.5, S.pbr("painted_plaster_wall", scale=.5, paint=S.srgb((.62, .80, .90))))): fb.add((12, 6, h), m, (x, 4, h / 2)); [fb.add((1.3, .1, 1.2), dark, (x + (c - 1.5) * 2.6, .98, 2 + r_ * 2.9)) for r_ in range(3) for c in range(4)]
fb.build(); S.box("s_c", (5.7, .1, 1.0), blk, (2.0, -1.86, 3.62)); quad("s_cq", 5.5, .9, screen("s_c", R("s_cinema"), .9), None, (2.0, -1.92, 3.62), FACE); quad("s_bq", 1.75, .35, img_mat("s_b", R("s_book"), rough=.5, emit=.25), None, (-3.05, -.02, 2.36), FACE)
bulb = mat_simple("bulb", (1, .8, .4), emit=(1, .74, .34), emit_strength=6); bb = S.Batch("bulbs")
for k in range(30): [bb.add((.07, .07, .07), bulb, (2.0 - 2.8 + k * 5.6 / 29, -1.93, z)) for z in (3.10, 4.14)]
bb.build(); HP = V(.2, -.22, 8.3); S.box("hd_b", (4.7, .16, 6.5), blk, HP + V(0, .1, 0)); quad("hd_0", 4.5, 6.3, img_mat("post0", R("poster0"), rough=.55, emit=.12), None, HP, FACE)
HPq = quad("hd_1", 4.5, 6.3, img_mat("post1", R("poster1"), rough=.55, emit=.12), None, HP + V(0, -.05, 0), FACE); HPn = quad("hd_n", 4.5, 6.3, screen("post1n", R("poster1"), 1.05), None, HP + V(0, -.06, 0), FACE); ROLL = cylinder("roll", .13, 4.6, [mat_simple("roll", (.9, .88, .82), rough=.7)], None, loc=HP + V(0, -.14, 3.15), rot=(0, PI / 2, 0))
for x in (-1.4, 5.55): S.box("pf", (1.15, .08, 1.6), blk, (x, -.05, 2.05)); quad("pfq", 1.05, 1.47, img_mat("post0", R("poster0")), None, (x, -.10, 2.05), FACE)
BUY = person("g0", (-3.02, -.86, 0), PI); CLK = person("g2", (-3.05, .98, .02), 0); AU.light("bk_l", "AREA", (-3.05, .9, 2.5), 45, size=.8, col=(1, .95, .85), look=(-3.05, 1.0, 1.2))
TK = quad("tk_s", .26, .104, img_mat("ticket", R("ticket"), rough=.6), None, (-3.0, -.1, 1.035), (0, 0, 0)); N1 = quad("nt_s", .24, .104, img_mat("n100", R("note100"), rough=.7), None, (-3.1, -.3, 1.036), (0, 0, 0))
QUEUE = [person(f"s{k}", (-3.02 + dx, -1.9 - i * .85, 0), PI + dx) for i, (k, dx) in enumerate(((1, .06), (3, -.08), (4, .05), (2, -.05)))]
rnd = random.Random(9); FANS = [(person(f"u{(i * 3 + r_) % 5}", (-2.0 + i * .92 + .35 * (r_ % 2) + rnd.uniform(-.1, .1), -3.6 - r_ * 1.05, 0), PI + rnd.uniform(-.25, .25)), rnd.random() * 6) for r_ in range(3) for i in range(6)]
def confetti(name, c, size, count, big, seed, mats):
    rnd = random.Random(seed); Vv, F, M = [], [], []
    for k in range(count):
        p = V(rnd.uniform(-.5, .5) * size[0], rnd.uniform(-.5, .5) * size[1], rnd.uniform(0, size[2])); a = V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)).normalized(); b = a.orthogonal().normalized()
        for z in (0, size[2]): i = len(Vv); q = p + V(0, 0, z); Vv += [q - a * big - b * big * .5, q + a * big - b * big * .5, q + a * big + b * big * .5, q - a * big + b * big * .5]; F.append((i, i + 1, i + 2, i + 3)); M.append(k % len(mats))
    me = bpy.data.meshes.new(name); me.from_pydata(Vv, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", M); o = link(bpy.data.objects.new(name, me)); o.location = c; return o
CF = confetti("conf", (.5, -3.2, 0), (8, 5, 9), 460, .045, 2, [mat_simple(f"cf{i}", c, rough=.5, emit=c, emit_strength=.25) for i, c in enumerate(((1, .7, .1), (.9, .06, .2), (.95, .95, .95), (.1, .5, .9)))])
S.box("pub_p", (1.75, 1.05, .5), redp, (-.95, -3.4, .25)); S.box("pub_t", (1.82, 1.12, .05), gold, (-.95, -3.4, .52)); PUB = stack((-.95, -3.4, .548), 4, 5, 5, 2.2)
GLOW = [AU.light("gl_k", "SPOT", (.2 + sx * 3, -6.5, 1.0), 5200, size=.4, col=(1, .82, .55), look=HP, spot=48) for sx in (-1, 1)] + [AU.light("gl_f", "AREA", (1, -8, 5), 300, size=5, col=(.4, .5, 1), look=(1, 0, 2))]

# ---------------- ticket on the desk (1000) ----------------
AU.desk((1000.0, 0.0)); DO = V(1000, 0, .7765); paper = mat_simple("tk_back", (.86, .80, .66), rough=.95); TW, TH = .52, .208; (TA, TAo), (TB, TBo) = torn("tick", TW, TH, img_mat("ticket", R("ticket"), rough=.6), paper)
INK = quad("ink", .17, .0714, mat_image("ink23", R("stamp"), rough=.8, alpha=True), None, DO, (0, 0, .14)); STP = DO + V(.155, -.050, .0032); ST = empty("stamp", STP); ST.rotation_euler = (0, 0, .14); rounded_box("st_b", (.18, .082, .03), .006, [woodm], ST, loc=(0, 0, .018)); cylinder("st_n", .015, .07, [woodm], ST, loc=(0, 0, .065)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.028, segments=32, ring_count=16, location=(0, 0, .11)); q = bpy.context.object; q.parent = ST; q.data.materials.append(woodm); bpy.ops.object.shade_smooth()

# ---------------- film set (2000) ----------------
FS = V(2000, 0, 0); S.box("fs_f", (26, 26, .1), S.pbr("dirty_concrete", scale=.4), FS + V(0, 0, -.05)); S.box("fs_bk", (26, .2, 11), mat_simple("fs_wall", (.035, .035, .045), rough=.9), FS + V(0, 7.5, 5.5)); [S.box("fs_sd", (.2, 26, 11), mat_simple("fs_wall", (.035, .035, .045), rough=.9), FS + V(sx * 9, 0, 5.5)) for sx in (-1, 1)]
S.box("fs_set", (6.6, .2, 4.2), S.pbr("yellow_plaster", scale=.5), FS + V(0, 4.4, 2.1)); S.box("fs_dr", (1.3, .1, 2.4), mat_simple("fs_door", (.04, .20, .34), rough=.5, coat=.3), FS + V(.3, 4.28, 1.2)); [S.box("fs_w", (.9, .1, 1.1), mat_simple("fs_door", (.04, .20, .34), rough=.5), FS + V(x, 4.28, 1.75)) for x in (-1.7, 2.1)]; [cylinder("fs_mg", .055, .05, [mat_simple("marig", (1, .42, .02), rough=.9)], None, loc=FS + V(-.55 + i * .1, 4.2, 2.62 - .16 * math.sin(i * PI / 6) ** 2), segs=10) for i in range(18)]
HEROI = None; hrig, hroot, HP_ = stand_person(HEROSPEC); HP_["L"].location = (.25, -.10, 1.02); HP_["R"].location = (-.30, -.42, 1.42); HP_["poleR"].location = (-.6, .2, 1.1); freeze("heroP", hrig, hroot)
for o in list(hrig.children_recursive) + [hrig] + list(hroot.children_recursive) + [hroot]:
    try: bpy.data.objects.remove(o)
    except ReferenceError: pass
person("heroP", FS + V(-.35, 2.9, 0), .1); person("g3", FS + V(1.55, .95, 0), PI - .75)
def cine(loc, rz):                               # film camera on a tripod
    r = empty("cine", loc); r.rotation_euler = (0, 0, rz); rounded_box("cb", (.20, .42, .24), .02, [blk], r, loc=(0, 0, 1.42)); cylinder("cl", .075, .24, [blk], r, loc=(0, .32, 1.42), rot=(PI / 2, 0, 0)); cylinder("cg", .062, .02, [mat_simple("lens", (.03, .05, .12), rough=.05, coat=1)], r, loc=(0, .44, 1.42), rot=(PI / 2, 0, 0)); rounded_box("mb", (.26, .10, .20), .01, [blk], r, loc=(0, .42, 1.56)); [cylinder("rl", .11, .05, [blk], r, loc=(0, y, 1.68), rot=(0, PI / 2, 0)) for y in (-.12, .11)]; rounded_box("mon", (.22, .03, .14), .008, [blk], r, loc=(-.2, -.1, 1.55)); quad("monq", .20, .12, screen("monq", R("tv_film"), 1.0), r, (-.2, -.117, 1.55), FACE)
    for a in range(3): th = a * 2 * PI / 3 + .5; p0, p1 = V(0, 0, 1.3), V(.55 * math.cos(th), .55 * math.sin(th), 0); d = p1 - p0; c_ = cylinder("lg", .018, d.length, [steel], r, loc=(p0 + p1) / 2, segs=12); c_.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return r
cine(FS + V(.95, .55, 0), .42)
def softbox(loc, look, e=500):
    p = V(*loc); d = (V(*look) - p); r = empty("sbx", p); r.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); rounded_box("sb", (1.1, 1.1, .3), .05, [blk], r, loc=(0, 0, .17)); quad("sbq", 1.0, 1.0, mat_simple("sb_e", (1, .95, .85), emit=(1, .93, .8), emit_strength=7), r, (0, 0, -.004), (PI, 0, 0)); cylinder("sbs", .025, p.z, [steel], None, loc=(p.x, p.y, p.z / 2)); AU.light("sbl", "AREA", p + d.normalized() * .1, e, size=1, col=(1, .93, .82), look=look)
softbox(FS + V(-2.35, .9, 3.0), FS + V(-.3, 3, 1.2)); softbox(FS + V(2.6, 2.2, 3.4), FS + V(-.3, 3, 1.2), 350)
AU.light("fs_k", "AREA", FS + V(-2.2, -4.2, 3.4), 330, size=1.6, col=(1, .94, .86), look=FS + V(0, -.6, 1.3)); AU.light("fs_r", "AREA", FS + V(2.6, 1.4, 3.2), 160, size=1, col=(.6, .75, 1), look=FS + V(0, -1, 1.4))
PRr, PR, PRT = stand_person({"name": "producer", "age": .64, "weight": .62, "skin": SK[1], "hair": HR[1], "eyebrows": EB, "moustache": {"style": "full"}, "clothes": SUIT})
S.box("fs_t", (1.5, .72, .06), woodm, FS + V(-.55, -.9, .72)); [S.box("fs_tl", (.05, .05, .7), steel, FS + V(-.55 + a * .68, -.9 + b * .3, .35)) for a in (-1, 1) for b in (-1, 1)]; COST = stack(FS + V(-.55, -.9, .752), 5, 2, 5, 1.6)

# ---------------- lobby light box with the producer's photo (3000) ----------------
LB = V(3000, 0, 0); velvet = mat_simple("velvet", (.22, .012, .025), rough=.95, bump=.2, bump_scale=300); S.box("lb_f", (16, 16, .1), tile, LB + V(0, 0, -.05)); S.box("lb_w", (16, .2, 6), velvet, LB + V(0, .3, 3)); [S.box("lb_c", (.12, .14, 6), gold, LB + V(sx * 1.75, .16, 3)) for sx in (-1, 1)]; S.box("lb_sk", (16, .12, .4), woodm, LB + V(0, .16, .2)); S.box("lb_b", (2.34, .16, 3.4), gold, LB + V(0, .10, 2.05)); quad("lb_q", 2.1, 3.15, screen("lb_q", R("bunny"), 1.0), None, LB + V(0, .0, 2.05), FACE); bb = S.Batch("lb_bulb")
for k in range(15): [bb.add((.05, .05, .05), bulb, LB + V(sx * 1.11, -.0, .44 + k * 3.22 / 14)) for sx in (-1, 1)]
for k in range(11): [bb.add((.05, .05, .05), bulb, LB + V(-1.11 + k * .222, -.0, z)) for z in (.40, 3.70)]
bb.build(); AU.light("lb_k", "AREA", LB + V(-2, -4, 4), 240, size=2, col=(1, .9, .75), look=LB + V(0, 0, 1.6)); AU.light("lb_g", "AREA", LB + V(0, -.4, 2.0), 60, size=2, col=(1, .8, .55), look=LB + V(0, -3, .4))

# ---------------- auditorium (4000) ----------------
AD = V(4000, 0, 0); S.box("ad_f", (16, 24, .1), mat_simple("ad_carp", (.10, .015, .02), rough=1), AD + V(0, 0, -.05)); S.box("ad_b", (16, .2, 9), dark, AD + V(0, 10, 4.5)); [S.box("ad_s", (.2, 24, 9), velvet, AD + V(sx * 7, 0, 4.5)) for sx in (-1, 1)]; S.box("ad_c", (16, 24, .1), dark, AD + V(0, 0, 8)); quad("ad_q", 11.0, 4.73, screen("ad_q", R("film"), 1.35), None, AD + V(0, 9.6, 3.9), FACE); sr = mat_simple("seat_red", (.36, .015, .025), rough=.7); sb = S.Batch("seats")
for r_ in range(6):
    for c in range(12): x = (c - 5.5) * .62; y = r_ * 1.15; sb.add((.54, .12, .62), sr, AD + V(x, y, .72)); sb.add((.54, .5, .14), sr, AD + V(x, y + .3, .42)); sb.add((.06, .5, .3), blk, AD + V(x + .31, y + .3, .55))
sb.build(); rnd = random.Random(12); [person(f"s{rnd.randrange(5)}", AD + V((c - 5.5) * .62, r_ * 1.15 + .26, -.42), PI + rnd.uniform(-.12, .12)) for r_ in range(6) for c in range(12) if rnd.random() < .72 and abs((c - 5.5) * .62) < 2.6]
AU.light("ad_l", "AREA", AD + V(0, 9.2, 3.9), 900, size=8, col=(1, .62, .3), look=AD + V(0, 0, .8)); AU.light("ad_k", "AREA", AD + V(0, -3, 6), 90, size=4, col=(.6, .65, 1), look=AD + V(0, 3, .8))

# ---------------- distribution: film cases going to the towns (6000) ----------------
DS = V(6000, 0, 0); S.box("ds_f", (16, 16, .1), S.pbr("dirty_concrete", scale=.5), DS + V(0, 0, -.05)); S.box("ds_w", (16, .2, 6), S.pbr("rough_plaster_brick", scale=.5), DS + V(0, 3, 3)); S.box("ds_sh", (3.6, .1, 3.1), S.pbr("painted_metal_shutter", scale=.8), DS + V(.2, 2.86, 1.55)); CASE = []
for k, (x, z, y) in enumerate(((-.62, 0, .4), (.62, 0, .35), (-.55, .62, .42), (.66, .62, .4), (.02, 1.24, .42))):
    e = empty(f"case{k}", DS + V(x, y, z)); rounded_box("cs", (1.16, .72, .58), .03, [mat_simple(f"csm{k % 3}", ((.03, .03, .035), (.24, .03, .03), (.03, .08, .20))[k % 3], rough=.45, coat=.3)], e, loc=(0, 0, .30)); [S.box("cse", (.05, .74, .60), steel, (sx * .57, 0, .30)).__setattr__("parent", e) for sx in (-1, 1)]; quad("csq", .92, .368, img_mat(f"case{k}", R(f"case{k}"), rough=.7), e, (0, -.3625, .31), FACE); CASE.append((e, 11.72 + .22 * k, z))
for sx, z in ((-.62, 0), (.55, 0)):
    r = empty("rl", DS + V(sx, -.95 - .25 * (sx > 0), .05)); r.rotation_euler = (PI / 2, 0, 0); [cylinder("rf", .36, .012, [steel], r, loc=(0, y, 0), rot=(PI / 2, 0, 0), segs=48) for y in (-.03, .03)]; cylinder("rm", .30, .05, [mat_simple("celluloid", (.02, .012, .01), rough=.15, coat=1)], r, rot=(PI / 2, 0, 0), segs=48); cylinder("rh", .06, .08, [gold], r, rot=(PI / 2, 0, 0))
person("g2", DS + V(-1.45, .55, 0), .9); AU.light("ds_k", "AREA", DS + V(-2.4, -4, 4), 520, size=2, col=(1, .93, .82), look=DS + V(0, 0, 1)); AU.light("ds_r", "AREA", DS + V(3, 1.5, 3.8), 260, size=1.4, col=(.7, .82, 1), look=DS + V(0, 0, 1))

# ---------------- projector (7000) ----------------
PJ = V(7000, 0, 0); S.box("pj_f", (12, 14, .1), dark, PJ + V(0, 0, -.05)); S.box("pj_w", (12, .2, 6), mat_simple("pj_wall", (.05, .035, .04), rough=.9), PJ + V(0, 3.4, 3)); pjm = mat_simple("pj_m", (.10, .13, .12), rough=.35, metal=.4, coat=.4); rounded_box("pj_b", (.62, 1.1, .62), .05, [pjm], None, loc=PJ + V(0, .5, 1.4)); rounded_box("pj_s", (.44, .7, 1.05), .04, [blk], None, loc=PJ + V(0, .5, .55)); cylinder("pj_l", .13, .42, [blk], None, loc=PJ + V(0, -.2, 1.42), rot=(PI / 2, 0, 0), segs=48); cylinder("pj_r", .145, .05, [gold], None, loc=PJ + V(0, -.36, 1.42), rot=(PI / 2, 0, 0), segs=48)
LNS = mat_simple("pj_e", (1, .9, .7), emit=(1, .86, .62), emit_strength=1.0); cylinder("pj_g", .112, .02, [LNS], None, loc=PJ + V(0, -.41, 1.42), rot=(PI / 2, 0, 0), segs=48); RE = []
for y, z in ((.12, 2.12), (.92, 2.12)):
    r = empty("pjr", PJ + V(.12, y, z)); RE.append(r); [cylinder("rf", .37, .010, [steel], r, loc=(x, 0, 0), rot=(0, PI / 2, 0), segs=48) for x in (-.035, .035)]; cylinder("rm", .27, .06, [mat_simple("celluloid", (.02, .012, .01), rough=.15, coat=1)], r, rot=(0, PI / 2, 0), segs=48); [cylinder("rs", .05, .012, [gold], r, loc=(.042, .19 * math.cos(a), .19 * math.sin(a)), rot=(0, PI / 2, 0)) for a in (0, 2.09, 4.19)]
def beam_mat(n, a):
    m = bpy.data.materials.new(n); m.use_nodes = True; T_ = m.node_tree; T_.nodes.clear(); o = T_.nodes.new("ShaderNodeOutputMaterial"); ad = T_.nodes.new("ShaderNodeAddShader"); tr = T_.nodes.new("ShaderNodeBsdfTransparent"); em = T_.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, .84, .58, 1); em.inputs[1].default_value = a; T_.links.new(tr.outputs[0], ad.inputs[0]); T_.links.new(em.outputs[0], ad.inputs[1]); T_.links.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m, em
BMM, BEM = beam_mat("beam", .05); BC = [cylinder("bcone", .10, 5.0, [BMM], None, loc=PJ + V(0, -2.92, 1.42), rot=(PI / 2, 0, 0), segs=64, r2=r2) for r2 in (.75, .95, 1.15)]
AU.light("pj_k", "AREA", PJ + V(-2.2, -1.8, 3.2), 110, size=1, col=(1, .75, .5), look=PJ + V(0, .3, 1.5)); AU.light("pj_r2", "AREA", PJ + V(2.0, 2.4, 2.8), 150, size=1, col=(.45, .6, 1), look=PJ + V(0, .3, 1.7)); PJL = AU.light("pj_x", "SPOT", PJ + V(0, -.5, 1.42), 0, size=.1, col=(1, .85, .6), look=PJ + V(0, -5, 1.42), spot=30).data

# ---------------- 100 bundles on a long table (8000) ----------------
TB_ = V(8000, 0, 0); S.box("tb_t", (1.9, 3.6, .06), S.pbr("fine_grained_wood", scale=.7, tint=(.34, .20, .13)), TB_ + V(0, .2, .75)); S.box("tb_f", (14, 14, .1), dark, TB_ + V(0, 0, -.05)); S.box("tb_w", (14, .2, 7), mat_simple("tb_wall", (.045, .03, .06), rough=.9), TB_ + V(0, 4.2, 3.5)); GRID = []; GS = 1.42; RY = (bd + .010) * GS; CX = (bw + .012) * GS
for r_ in range(25):                             # rows of 4: the nearest 7 rows are the producer's 28
    for c in range(4): b = link(bpy.data.objects.new("gb", BM)); b.scale = (GS,) * 3; b.location = TB_ + V((c - 1.5) * CX, -1.05 + r_ * RY, .781); GRID.append((b, r_, b.location.copy()))
AU.light("tb_k", "AREA", TB_ + V(-1.4, -2.4, 3.4), 330, size=1.6, col=(1, .9, .74), look=TB_ + V(0, .1, .8)); AU.light("tb_b", "AREA", TB_ + V(1.2, 2.8, 2.6), 170, size=1.2, col=(.7, .75, 1), look=TB_ + V(0, .4, .8)); PSP = AU.light("tb_p", "SPOT", TB_ + V(0, -1.4, 3.0), 0, size=.2, col=(1, .86, .5), look=TB_ + V(0, -1.02, .8), spot=26).data

# ---------------- spent 50, came back 28 (9000) ----------------
LS = V(9000, 0, 0); stg = mat_simple("ls_fl", (.10, .055, .035), rough=.62); S.box("ls_f", (18, 14, .1), stg, LS + V(0, 0, -.05)); S.box("ls_w", (18, .2, 9), velvet, LS + V(0, 3.2, 4.5)); [cylinder("ls_c", .22, 9, [velvet], None, loc=LS + V(-6 + k * .42, 3.0, 4.5), segs=20) for k in range(29)]; LSC = 2.0
T50 = stack(LS + V(-.98, 0, .0), 2, 1, 25, LSC); T28 = stack(LS + V(.0, 0, .0), 2, 1, 14, LSC); TOP = stack(LS + V(.0, 0, 14 * (bh + .0008) * LSC), 2, 1, 11, LSC)
for x, n in ((-.98, "s_spent"), (0, "s_back")): S.box("lsb", (.80, .05, .20), blk, LS + V(x, -.42, .11)); quad("lsq", .76, .152, screen(n, R(n), .9), None, LS + V(x, -.447, .11), FACE)
SG = []
for k, (n, a) in enumerate((("netflix", 35.56), ("prime", 35.78), ("maa", 36.02), ("gemini", 36.26))):
    p = LS + V(-.72 + 1.44 * (k % 2), 1.6, 3.78 - .78 * (k // 2)); g = [S.box("sgb", (1.38, .12, .64), blk, p + V(0, .08, 0)), quad("sg" + n, 1.30, .563, screen("sg" + n, R("sign_" + n), 1.0), None, p, FACE)]; SG.append((g, a))
AU.light("ls_k", "AREA", LS + V(-2.4, -4.4, 4.2), 420, size=1.8, col=(1, .92, .8), look=LS + V(0, 0, 1)); AU.light("ls_r", "AREA", LS + V(2.6, 2.0, 4.4), 260, size=1.2, col=(1, .55, .45), look=LS + V(0, 0, 1)); LSS = AU.light("ls_s", "SPOT", LS + V(0, -3.0, 5.4), 700, size=.3, col=(1, .86, .6), look=LS + V(0, 0, .6), spot=30)

# ---------------- wall with the poster (10000) ----------------
PW = V(10000, 0, 0); S.box("pw_w", (14, .3, 5.0), S.pbr("worn_plaster_wall", scale=.6, paint=S.srgb((.60, .80, .74)), paint_mix=.7), PW + V(0, .15, 2.5)); S.box("pw_cap", (14, .5, .14), cream, PW + V(0, .12, 5.05)); S.box("pw_g", (30, 7, .16), tile, PW + V(0, -3.5, -.08)); S.box("pw_r", (40, 12, .1), S.pbr("worn_asphalt", scale=1.0), PW + V(0, -13, -.15)); pm1 = img_mat("post1", R("poster1"), rough=.55, emit=.12); PWW, PHH = 2.4, 3.36; PZ_ = 2.30
(PA, PAo), (PB, PBo) = torn("wp", PWW, PHH, pm1, mat_simple("po_back", (.88, .86, .80), rough=.95), seed=8, teeth=34, amp=.016)
for x in (-2.75, 2.75): quad("pw_o", 1.7, 2.38, img_mat("post0", R("poster0")), None, PW + V(x, -.012, 2.1), FACE)
PA.location = PW + V(PAo, -.02, PZ_); PA.rotation_euler = FACE; WK = [person("s0", PW + V(-1.06, -1.9, 0), PI - .22), person("s3", PW + V(1.08, -1.8, 0), PI + .24)]

# ---------------- home: two friends (11000) ----------------
HX = 11000.0; TVN = ("r23_tv_film", "r23_tv_netflix", "r23_tv_maa"); HM = home.living_room((HX, 0.0), tv_images=TVN); HM["tv_light"].data.energy = 60; HM["tv_light"].data.color = (1, .72, .5); H = lambda x, y, z: (HX + x, y, z); AU.light("homewarm", "AREA", H(.9, 1.4, 2.6), 110, size=1.2, col=(1, .84, .66), look=H(0, -1, .8)); SIT = []
for k, (x, tw, sp) in enumerate(((.52, .32, dict(age=.40, skin=SK[2], hair=HR[0], clothes=CAS(4, 2))), (-.52, -.32, dict(age=.44, skin=SK[0], hair=HR[1], clothes=CAS(3))))):
    protect(); _, r = people.make_person({"name": f"fr{k}", "weight": .52, "eyebrows": EB, **sp}); SIT.append((r, home.seat(r, (HX + x, -.90), facing=PI + tw, seat_z=.50)))
    for o in bpy.data.objects:
        if o.name.startswith(f"fr{k}.footIK") or o.name.startswith(f"{r.name}.footIK"): o.location.y = -.46
UP = (-.06, -.36, .98); PHN, PS0 = home.hold_phone(SIT[0][0], SIT[0][1]["R"], UP, (0, -.02, 1.22), SIT[0][1]["root"], R("chat0"), name="fphone", emit=1.0); _n = (PHN.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); _m = PHN.matrix_world.copy(); _m.translation += _n * .024 + V(0, 0, .03); PHN.matrix_world = _m; PS0.location.z = .0062; PS1 = quad("fphone.s1", .069, .15, img_mat("screen_c1", R("chat1"), rough=.08, emit=1.0), PHN, (0, 0, .0062), (0, 0, 0)); bpy.context.view_layer.update()
PC = PHN.matrix_world.translation.copy(); PN = (PHN.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); PU = (PHN.matrix_world.to_3x3() @ V(0, 1, 0)).normalized(); PHO = [PHN.children[i] for i in range(len(PHN.children)) if PHN.children[i] not in (PS0, PS1)]

# ---------------- behind the cinema screen (12000) ----------------
CT = V(12000, 0, 0); S.box("ct_f", (18, 18, .1), stg, CT + V(0, 0, -.05)); [S.box("ct_w", s_, velvet, CT + V(*l_)) for s_, l_ in (((18, .1, 7), (0, 6.5, 3.5)), ((18, .1, 7), (0, -6.5, 3.5)), ((.1, 18, 7), (6.5, 0, 3.5)), ((.1, 18, 7), (-6.5, 0, 3.5)))]
S.box("ct_s", (3.7, .07, 1.72), blk, CT + V(0, 0, 1.72)); quad("ct_q", 3.6, 1.55, screen("ct_q", R("film"), 1.25), None, CT + V(0, -.04, 1.72), FACE); [S.box("ct_l", (.07, .6, .07), steel, CT + V(x, 0, .035)) for x in (-1.4, 1.4)]; [S.box("ct_l2", (.07, .07, .9), steel, CT + V(x, 0, .45)) for x in (-1.4, 1.4)]
S.box("ct_sk", (3.7, .05, .9), velvet, CT + V(0, .02, .45)); S.box("ct_bk", (3.72, .02, 2.6), mat_simple("ct_back", (.06, .055, .06), rough=1), CT + V(0, .06, 1.30)); stack(CT + V(.36, 1.15, 0), 2, 1, 14, 1.7); stack(CT + V(-.42, 1.15, 0), 2, 1, 36, 1.7)
AU.light("ct_k", "AREA", CT + V(1.4, 3.6, 3.4), 260, size=1.2, col=(1, .86, .58), look=CT + V(0, 1.0, .6)); AU.light("ct_g", "AREA", CT + V(0, -.5, 1.7), 22, size=2.4, col=(1, .6, .3), look=CT + V(0, -4, .8)); AU.light("ct_r", "AREA", CT + V(-3, 1.6, 3), 110, size=1, col=(.6, .7, 1), look=CT + V(0, .9, .8))


# ---------------- timeline ----------------
def shot(T): k = max(i for i, (_, a) in enumerate(SHOTS) if T >= a - 1e-4); return SHOTS[k][0], T - CUTS[k], (T - CUTS[k]) / (CUTS[k + 1] - CUTS[k])


DAY = {"hook", "release", "poster", "public", "walk", "rip"}
def state(T):
    n, t, e = shot(T); f = 8; foc = None
    if n == "hook": c = (lerp((-1.55, -3.0, 1.95), (-1.85, -2.45, 1.85), e), (-2.95, -.1, 1.50), 30)
    elif n == "prod": c = (lerp(FS + V(.35, -3.9, 1.55), FS + V(.22, -3.4, 1.55), e), FS + V(.05, -1.2, 1.42), 34); f = 4
    elif n == "tear": c = (lerp(DO + V(.02, -.74, .84), DO + V(-.10, -.60, .72), e), lerp(DO + V(0, .03, 0), DO + V(-.10, .03, 0), ss(.1, .8, e)), 33)
    elif n == "bunny": c = (lerp(LB + V(-.75, -5.9, 1.75), LB + V(-.1, -4.7, 1.95), e), LB + V(0, 0, 2.05), 30)
    elif n == "rest": c = (lerp(DO + V(.12, -.66, .66), DO + V(.09, -.56, .58), e), DO + V(.055, .05, .0), 36)
    elif n == "hall": c = (lerp(AD + V(.4, -3.0, 2.3), AD + V(.2, -2.4, 2.2), e), AD + V(0, 6, 2.55), 30); f = 11
    elif n == "tax": c = (lerp(DO + V(.36, -.58, .54), DO + V(.30, -.50, .47), e), DO + V(.15, .0, .02), 34)
    elif n == "dist": c = (lerp(DS + V(.7, -5.3, 1.7), DS + V(.2, -4.6, 1.6), e), DS + V(0, .2, 1.05), 30)
    elif n == "beam": c = (lerp(PJ + V(1.75, -2.7, 1.95), PJ + V(1.35, -2.35, 1.75), e), PJ + V(0, .05, 1.50), 32); f = 5.6
    elif n == "release": c = (lerp((1.8, -10.6, 1.9), (1.1, -10.0, 2.4), e), (.3, 0, 5.5), 26); f = 16
    elif n == "poster": c = (lerp((-1.2, -10.4, 1.9), (.2, -8.6, 3.0), ss(0, 1, e)), lerp((.2, 0, 7.5), (.2, 0, 7.8), e), 29); f = 16
    elif n == "public": c = (lerp((.55, -7.6, 1.85), (.05, -7.0, 1.75), e), (-1.45, -2.4, 1.32), 32); f = 11
    elif n == "split": u = ss(1.2, 2.7, t); c = (lerp(TB_ + V(.30, -2.35, 2.75), TB_ + V(.0, -2.75, 2.45), u), lerp(TB_ + V(0, .25, .80), TB_ + V(0, -.30, .85), u), 30)
    elif n == "film": c = (lerp(FS + V(-1.5, -5.4, 3.1), FS + V(-.6, -4.8, 2.2), ss(0, 1, e)), FS + V(.05, 1.2, 1.35), 30); f = 9
    elif n == "glow": c = (lerp((2.4, -8.6, 1.6), (1.7, -9.0, 1.9), e), (.3, 0, 6.9), 27); f = 16
    elif n == "loss": c = (lerp(LS + V(.1, -5.4, 1.5), LS + V(.0, -4.7, 1.45), ss(0, 1, e)), LS + V(-.10, 0, 1.22), 31)
    elif n == "ott": c = (lerp(H(.50, -1.5, 1.55), H(.30, -.9, 1.45), e), H(.0, 2.3, 1.22), 42); foc = V(*H(0, 2.3, 1.3))
    elif n == "rights": c = (lerp(LS + V(-.2, -6.6, 1.9), LS + V(.1, -6.0, 2.0), e), LS + V(0, .3, 2.0), 30)
    elif n == "walk": c = (lerp(PW + V(.35, -5.8, 2.0), PW + V(.1, -5.2, 2.0), e), PW + V(0, 0, 2.10), 30); f = 11
    elif n == "rip": c = (lerp(PW + V(.3, -4.9, 1.9), PW + V(-.1, -4.4, 2.0), e), PW + V(0, 0, 2.22), 30); f = 11
    elif n == "fight": c = (lerp(H(.5, 1.75, 1.42), H(.15, 1.45, 1.34), e), H(0, -1.05, .98), 32)
    elif n == "phone": c = (tuple(PC + PN * lerp(.36, .31, e) + PU * .02), tuple(PC), 58); f = 11
    else:
        a = math.radians(lerp(-82, 98, ss(.0, .85, e))); r = lerp(4.6, 5.0, ss(0, 1, e)); u = ss(.2, .7, e); c = (CT + V(r * math.cos(a), .3 + r * math.sin(a), lerp(1.6, 2.0, u)), lerp(CT + V(0, 0, 1.65), CT + V(.24, 1.0, 1.22), u), 30)
    return n, c, f, foc


cam = S.camera(lens=30, dof=5.6); t0 = time.time(); _h = {}; DYN = set()
def key(o, *paths, f):
    for p in paths: o.keyframe_insert(p, frame=f)
def hide(o, v, f):
    if _h.get(o.name) != v: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v
def dh(o, v, f): DYN.add(o); hide(o, v, f)
def fall(L, T, on, a0, st, h, f, d=.18, per=1):
    for i, (b, z) in enumerate(L):
        a = a0 + (i // per) * st; dh(b, not (on and T >= a), f)
        if on: u = min(1.0, max(0.0, (T - a) / d)); b.location.z = z + h * (1 - u * u); key(b, "location", f=f)
def hands(l, r, f, P_): P_["L"].location = l; P_["R"].location = r; key(P_["L"], "location", f=f); key(P_["R"], "location", f=f)


for f in range(1, N + 1):
    T = (f - 1) / FPS; n, (cl, lk, lens), fst, foc = state(T); first = f == 1 or shot(T - 1 / FPS)[0] != n; cl, lk = V(*cl), V(*lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens; cam.data.dof.focus_distance = ((foc or lk) - cl).length; cam.data.dof.aperture_fstop = fst
    if n == "prod": cam.data.dof.focus_distance = (FS + V(0, -1.2, 1.5) - cl).length
    key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    if first:
        for o in DYN: _h.pop(o.name, None)       # say again at every cut what is visible
        BG.inputs[1].default_value = 1.0 if n in DAY else (.10 if n == "glow" else .035); BG.inputs[1].keyframe_insert("default_value", frame=f); SUN.data.energy = 3.6 if n in DAY else 0; key(SUN.data, "energy", f=f)
    # hook: the note goes in, the ticket comes out
    u, v = ss(.25, .85, T), ss(.95, 1.55, T); N1.location = (-3.10, lerp(-.30, .30, u), 1.036); TK.location = (-3.02, lerp(.34, -.20, v), 1.037); TK.rotation_euler = (0, 0, lerp(.5, .08, v)); key(N1, "location", f=f); key(TK, "location", "rotation_euler", f=f)
    if n == "prod":
        if first: PR.location = FS + V(.0, -1.2, 0); PR.rotation_euler = (0, 0, .06); key(PR, "location", "rotation_euler", f=f)
        u = ss(2.75, 3.25, T); hands(lerp((.21, .02, .80), (.40, -.30, 1.12), u), lerp((-.21, .02, .80), (-.40, -.30, 1.12), u), f, PRT)
    if n == "film" and first: PR.location = FS + V(.75, -.55, 0); PR.rotation_euler = (0, 0, PI - .35); key(PR, "location", "rotation_euler", f=f); hands((.24, .10, .98), (-.24, .10, .98), f, PRT)
    if n in ("loss", "rights"):
        if first: PR.location = LS + V(.98, .25, 0); PR.rotation_euler = (0, 0, -.42); key(PR, "location", "rotation_euler", f=f)
        if n == "loss": u = ss(32.7, 33.2, T); hands(lerp((.21, .02, .80), (.12, -.17, 1.60), u), (-.21, .02, .80), f, PRT)
        else: u = ss(36.4, 36.85, T); hands(lerp((.21, .02, .80), (.32, -.34, 1.22), u), lerp((-.21, .02, .80), (-.32, -.34, 1.22), u), f, PRT)
    if n == "cta" and first: PR.location = CT + V(1.08, 1.0, 0); PR.rotation_euler = (0, 0, PI + .35); key(PR, "location", "rotation_euler", f=f); hands((.21, .02, .80), (-.21, .02, .80), f, PRT)
    # ticket: tear at 28, then the rest
    g = .12 * ss(4.30, 4.62, T) if T < 8.42 else .12
    TA.location = DO + V(TAo - g * .55, -.035 * g / .12, .0018); TA.rotation_euler = (0, 0, .20 * g / .12); TB.location = DO + V(TBo + g * .28, .02 * g / .12, .0014)
    if T >= 8.42: TA.location = DO + V(-.9, 0, .0018); TB.location = DO + V(TBo - .02, .02, .0014)
    key(TA, "location", "rotation_euler", f=f); key(TB, "location", f=f)
    dh(INK, not (11.12 <= T < 11.8), f); INK.location = STP + V(0, 0, .0006); key(INK, "location", f=f); u = ss(10.80, 11.10, T) ** 2 if T < 11.12 else 1 - ss(11.16, 11.5, T); ST.location = STP + V(.16 * (1 - u), .05 * (1 - u), .34 * (1 - u) + .001); key(ST, "location", f=f); [dh(o, not (10.8 <= T < 11.74), f) for o in ST.children]
    for e_, a, z in CASE: u = min(1, max(0, (T - a) / .2)); e_.location.z = z + 1.6 * (1 - u * u); key(e_, "location", f=f); [dh(o, T < a, f) for o in e_.children]
    if n == "beam": u = ss(13.55, 14.2, T); LNS.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .2 + 22 * u; LNS.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f); BEM.inputs[1].default_value = .035 * u; BEM.inputs[1].keyframe_insert("default_value", frame=f); PJL.energy = 500 * u; key(PJL, "energy", f=f)
    for r in RE: r.rotation_euler = (T * 2.4, 0, 0); key(r, "rotation_euler", f=f)
    # theatre
    for b, ph in FANS: b.location.z = .13 * abs(math.sin(T * 5.2 + ph)); key(b, "location", f=f)
    CF.location.z = -((T * 1.5) % 9); key(CF, "location", f=f); u = ss(16.52, 17.10, T); HPq.scale = (1, max(.001, u), 1); HPq.location = HP + V(0, -.05, 3.15 * (1 - u)); ROLL.location = HP + V(0, -.14, 3.15 - 6.3 * u); key(HPq, "scale", "location", f=f); key(ROLL, "location", f=f); dh(HPq, not 16.5 <= T < 29, f); dh(ROLL, not 16.5 <= T < 17.12, f); dh(HPn, n != "glow", f)
    fall(PUB, T, n == "public", 19.62, .012, 1.1, f, .16)
    # 100 bundles: 28 slide to the front, the rest go back
    if n == "split":
        u, v = ss(23.44, 24.3, T), ss(23.7, 24.7, T)
        for b, r_, p in GRID: b.location = p + (V(0, -.12 * u, 0) if r_ < 7 else V(0, .62 * v, 0)); key(b, "location", f=f)
        PSP.energy = 420 * ss(24.7, 25.2, T); key(PSP, "energy", f=f)
    fall(TOP, T, n == "rights", 36.02, .035, 1.3, f, .16)
    for g_, a in SG: [dh(o, not (n == "rights" and T >= a), f) for o in g_]
    # poster: 72 parts of 100 come off the wall
    u = max(0, T - 40.12); d = min(3.2, 2.6 * u * u); PB.location = PW + V(PBo + .22 * min(1, u), -.03 - .55 * min(1, u * 1.2), PZ_ - d); PB.rotation_euler = (PI / 2 + min(1.3, 1.1 * u), .32 * min(1, u), 0); key(PB, "location", "rotation_euler", f=f)
    tv = "r23_tv_netflix" if n == "ott" and T >= 34.80 and T < 35.20 else "r23_tv_maa" if n == "ott" and T >= 35.20 else "r23_tv_film"
    for k, q in HM["tv_screens"].items(): dh(q, k != tv, f)
    if n in ("ott", "fight", "phone"):
        a, b = .5 + .5 * math.sin(T * 7.0), .5 + .5 * math.sin(T * 5.6 + 1.9); rest = ((.14, -.30, .62), (-.14, -.30, .62))
        if n == "fight": hands((.22, -.42, lerp(.88, 1.16, a)), (-.20, -.40, lerp(.86, 1.02, b)), f, SIT[0][1]); hands((.20, -.38, lerp(.86, 1.0, a)), (-.24, -.46, lerp(.92, 1.24, b)), f, SIT[1][1])
        elif n == "phone": hands(rest[0], UP, f, SIT[0][1]); hands(*rest, f, SIT[1][1])
        else: hands(*rest, f, SIT[0][1]); hands(*rest, f, SIT[1][1])
    dh(PS0, n != "phone" or T >= 44.40, f); dh(PS1, n != "phone" or T < 44.40, f); [dh(o, n != "phone", f) for o in PHO]


starts = [(n, int(round(c * FPS)) + 1) for n, c in SHOTS]
def _top(o):
    while o.parent: o = o.parent
    return o
ZX = {"ext": 0, "desk": 1000, "set": 2000, "lobby": 3000, "aud": 4000, "dock": 6000, "proj": 7000, "table": 8000, "loss": 9000, "wall": 10000, "home": 11000, "cta": 12000}
ZOF = dict(hook="ext", release="ext", poster="ext", public="ext", glow="ext", tear="desk", rest="desk", tax="desk", prod="set", film="set", bunny="lobby", hall="aud", dist="dock", beam="proj", split="table", loss="loss", rights="loss", walk="wall", rip="wall", ott="home", fight="home", phone="home", cta="cta")
ONLY = {}                                        # things that belong to some shots of a set only
for o in [BUY, TK, N1]: ONLY[o] = {"hook"}
ONLY[CLK] = {"hook", "public"}
for o in QUEUE: ONLY[o] = {"public"}
for o, _ in FANS: ONLY[o] = {"release", "poster", "glow"}
ONLY[CF] = {"release", "glow"}
for o in GLOW: ONLY[o] = {"glow"}
for o in bpy.data.objects:
    if o.name.startswith("pub_"): ONLY[o] = {"public"}
    if o.name.startswith("fs_t") or o in {b for b, _ in COST}: ONLY[o] = {"film"}
ONLY[TA] = {"tear"}
for o in WK: ONLY[o] = {"walk"}
PRS = {"prod", "film", "loss", "rights", "cta"}
FROZEN = {o for c in CROWD.values() for o in c.objects}
sc.frame_set(1); bpy.context.view_layer.update()   # positions must be fresh before sorting things into sets
for o in bpy.data.objects:
    if o in FROZEN or o is cam or o is SUN or o.type == "ARMATURE" or (o.type == "EMPTY" and o.instance_type != "COLLECTION"): continue
    top = _top(o); isp = top is PR; z = None if isp else min(ZX, key=lambda k: abs(ZX[k] - (sum((o.matrix_world @ V(*q)).x for q in o.bound_box) / 8 if o.type == "MESH" else o.matrix_world.translation.x)))
    for n, f in starts:
        on = n in PRS if isp else (n in ONLY[o] if o in ONLY else ZOF[n] == z)
        if o in DYN:
            if not on: o.hide_render = True; o.keyframe_insert("hide_render", frame=f)
        else: hide(o, not on, f)
cutf = {f - 1 for _, f in starts[1:]}


def fcurves():
    own = list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None and o.data is not BM] + [m.node_tree for m in (LNS, BMM)] + [W_.node_tree]
    for ow in own:
        ad = getattr(ow, "animation_data", None)
        if ad and ad.action:
            for la in ad.action.layers:
                for sp in la.strips:
                    for cb in sp.channelbags: yield from cb.fcurves


for fc in fcurves():
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cutf or "render" in fc.data_path else "LINEAR"
for ow in (W_.node_tree, SUN.data, PR):
    for la in ow.animation_data.action.layers:
        for sp in la.strips:
            for cb in sp.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
print("baked in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12; S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "movie23"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
if which.startswith("all"): frames = list(range(1, N + 1))
elif which.startswith("mid"): frames = [int((a + (b - a) * .72) * FPS) + 1 for (n, a), b in zip(SHOTS, CUTS[1:])]
else: frames = [int(round(float(v) * FPS)) + 1 for v in which[2:].split(",")]
if "/" in which: k, m = map(int, which.split(":")[1].split("/")); L = len(frames); frames = frames[k::m] if which.startswith("mid") else frames[L * k // m:L * (k + 1) // m]
t0 = time.time()
for f in frames:
    p = os.path.join(OUT, f"f{f:04d}.png")
    if which.startswith("all") and os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
