"""Reel 22 "Bigg Boss: host vs winner money" (52.32 s, audio/biggboss/r22.wav). Rapido/IPL 3D look, 23 shots cut on the words.
ONE money block = 80 bundles of Rs 500 = Rs 40 lakh, true count, in every shot. Host = 100 of the same block.
Numbers: numbers_bigg22.py. Screens: make_ui_bigg22.py, make_lang_bigg22.py. No captions, music or SFX.
Blender -b --python reel_bigg22.py -- [mid | mid:0/2 | all:0/2 | t:1.0,3.5 | carad] [samples]"""
import bpy, bmesh, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, auction as AU
import people
from auto import mat_simple, cylinder, rounded_box, mat_image
from props import img_mat, quad, UI
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30; N = 1570; DUR = N / FPS
SHOTS = [("hook", 0.0), ("nag", 2.75), ("winner", 4.30), ("house", 6.25), ("forty", 7.87), ("crores", 9.27), ("report", 12.47), ("weekend", 15.33), ("epi", 17.0), ("scale", 20.75),
         ("where", 25.27), ("langs", 28.47), ("wall", 31.07), ("car", 33.37), ("main", 35.97), ("gift", 39.27), ("ad", 40.60), ("tvnag", 41.93), ("watch", 42.82), ("flats", 43.82), ("sofa", 45.87), ("phone", 48.12), ("cta", 49.25)]
SHOTS = [(n, round(a * FPS) / FPS) for n, a in SHOTS]; AT = dict(SHOTS); CUTS = [a for _, a in SHOTS] + [DUR]
t_build = time.time(); S.reset(); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
U = lambda n: os.path.join(UI, n + ".png"); R = lambda n: U("r22_" + n)


def V(*a): return Vector(a)
def link(o): sc.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))
def empty(n, loc, parent=None): e = link(bpy.data.objects.new(n, None)); e.location = loc; e.parent = parent; return e


def make_person(spec):                         # MPFB clears unused materials: protect ours first
    for m in bpy.data.materials: m.use_fake_user = True
    return people.make_person(spec)


_sp = AU.stand_person
def stand_person(spec):
    for m in bpy.data.materials: m.use_fake_user = True
    return _sp(spec)


GROUP = []
def snap(): return set(bpy.data.objects)
def group(before, shots): g = [o for o in bpy.data.objects if o not in before]; GROUP.append((g, set(shots))); return g


def screen(name, path, e=1.0):                 # a lit LED picture: no lamp glare on it
    m = img_mat(name, path, rough=1.0, emit=e); b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; return m


FACE = (math.pi / 2, 0, 0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.030, .024, .055, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6

# ---------------- the money block: 5 x 4 x 4 bundles ----------------
bw, bd, bh = AU.BRICK; PX, PY, PZ = bw + .004, bd + .004, bh + .0006; BLK = (5 * PX, 4 * PY, 4 * PZ)
band = mat_simple("paper_band", (0.55, 0.40, 0.22), rough=0.8); note = img_mat("m_note", U("b19_note"), rough=0.8)
def block_mesh():
    rnd = random.Random(4); vs, fs, mi, uv = [], [], [], []
    def bx(cx, cy, cz, sx, sy, sz, m, top=None, rz=0.0):
        b = len(vs); c, s = math.cos(rz), math.sin(rz)
        for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)): x, y = dx * sx / 2, dy * sy / 2; vs.append((cx + x * c - y * s, cy + x * s + y * c, cz + dz * sz / 2))
        for k, q in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))): fs.append(tuple(b + i for i in q)); mi.append(top if (k == 1 and top is not None) else m); uv.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
    for k in range(4):
        for j in range(4):
            for i in range(5):
                c = ((i - 2) * PX + rnd.uniform(-.002, .002), (j - 1.5) * PY, PZ * (k + .5)); a = rnd.uniform(-.012, .012)
                bx(*c, bw, bd, bh, 0, 2, a); bx(*c, .03, bd + .002, bh + .001, 1, None, a)
    me = bpy.data.meshes.new("moneyblock"); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in (AU.cash_mat(), band, note)]; me.polygons.foreach_set("material_index", mi)
    ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for q in uv for x in q]); me.update(); return me
BM = block_mesh()
def block(name, loc, s=1.0, parent=None, rz=0.0): o = link(bpy.data.objects.new(name, BM)); o.location = loc; o.scale = (s,) * 3; o.rotation_euler = (0, 0, rz); o.parent = parent; return o
def tower(name, o, s, cols, rows, lays, parent=None):
    L = []
    for k in range(lays):
        for r in range(rows):
            for c in range(cols): L.append((block(f"{name}{len(L)}", V(*o) + V((c - (cols - 1) / 2) * (BLK[0] + .012) * s, ((rows - 1) / 2 - r) * (BLK[1] + .012) * s, k * BLK[2] * s), s, parent, .01 * math.sin(len(L) * 2.1)), k * BLK[2] * s + o[2]))
    return L


# ---------------- studio stage (x = 0) ----------------
blk = mat_simple("pl_blk", (.03, .03, .05), rough=.25, coat=.6); wallm = mat_simple("st_wall", (.016, .012, .035), rough=.8); fl = mat_simple("st_floor", (.022, .018, .04), rough=.42, coat=0.0); gold = mat_simple("st_gold", (1, .70, .28), rough=.25, metal=.9)
def strip(n, c, e): return mat_simple(n, c, emit=c, emit_strength=e)
MG, BL, GD = strip("s_mag", (1, .10, .55), 3.2), strip("s_blu", (.15, .35, 1), 3.2), strip("s_gold", (1, .62, .18), 3.5)
S.box("st_f", (30, 26, .1), fl, (0, 0, -.05)); S.box("st_b", (30, .2, 13), wallm, (0, 7.2, 6)); LZ = 4.5
for sx in (-1, 1): S.box("st_side", (.2, 26, 13), wallm, (sx * 11, 0, 6))
S.box("led_fr", (13.0, .3, 5.65), blk, (0, 6.6, LZ)); LED = {n: quad("led." + n, 12.6, 5.25, screen("led_" + n, R("led_" + n), 1.25), None, (0, 6.42, LZ), FACE) for n in ("logo", "win", "maruti", "main0", "main1")}
LED["nag"] = quad("led.nag", 5.25, 5.25, screen("led_nag", R("nag_sq"), 1.35), None, (0, 6.42, LZ), FACE)
for k in range(5):                              # stepped light arches around the screen
    y = 6.3 - k * 1.5
    for sx in (-1, 1): S.box("arch", (.09, .09, 8.4), (MG, BL)[k % 2], (sx * (5.6 + k * .22), y, 4.2))
S.box("st_step", (15, 2.6, .24), blk, (0, 5.2, .12)); S.box("st_lip", (15, .05, .05), GD, (0, 3.88, .21)); [cylinder("ring", r, .006, [m], None, loc=(0, -.4, .003 + .002 * i), segs=96) for i, (r, m) in enumerate(((3.05, GD), (2.98, fl)))]
AU.light("st_key", "AREA", (-3.2, -6.5, 6.5), 900, size=3, col=(1, .93, .84), look=(0, 0, 1.0)); AU.light("st_rim", "AREA", (3.5, 4.6, 6.8), 900, size=2.5, col=(.75, .5, 1), look=(0, 0, .8)); AU.light("st_wash", "AREA", (0, 5.6, 5.0), 260, size=8, col=(.8, .35, 1), look=(0, -2, 0))

SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo"); EB = "eyebrow009/eyebrow009.mhclo"
SUIT = ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]; CAS = lambda k, sh=6: [f"male_casualsuit0{k}/male_casualsuit0{k}.mhclo", f"shoes0{sh}/shoes0{sh}.mhclo"]
HO = stand_person({"name": "host", "age": .66, "weight": .55, "skin": SK[1], "hair": HR[0], "eyebrows": EB, "clothes": SUIT}); WI = stand_person({"name": "win", "age": .45, "weight": .5, "skin": SK[0], "hair": HR[1], "eyebrows": EB, "clothes": CAS(4, 2)})
b0 = snap(); S.box("hp", (1.5, .95, .55), blk, (0, 1.0, .275)); S.box("hpl", (1.54, .99, .03), GD, (0, 1.0, .54)); HB = tower("hk", (0, 1.0, .555), 1.9, 1, 1, 3); AU.light("hk_s", "SPOT", (0, -3.4, 6.5), 1500, size=.3, col=(1, .9, .7), look=(0, 1.0, .7), spot=24); [AU.light("hk_p", "SPOT", (sx * 2.6, -4.6, 4.2), 520, size=.4, col=(1, .93, .86), look=(sx * .95, -1.2, 1.2), spot=26) for sx in (-1, 1)]; group(b0, ["hook", "main"])
b0 = snap(); S.box("np_f", (2.7, .16, 4.0), blk, (0, .12, 2.1)); quad("np", 2.6, 3.9, screen("np", R("nag"), 1.15), None, (0, .03, 2.1), FACE); [S.box("np_l", (.05, .05, 4.1), GD, (sx * 1.40, 0, 2.1)) for sx in (-1, 1)]; NB = []
for sx in (-1, 1): NB += tower(f"nb{sx}_", (sx * .78, -1.1, 0), 1.9, 1, 1, 3)
AU.light("np_s", "SPOT", (0, -5, 6), 1300, size=.3, col=(1, .9, .72), look=(0, -1.1, .4), spot=30); group(b0, ["nag"])
b0 = snap(); TR = AU.trophy("bbtrophy", (0, 0, 0)); TR.scale = (.8,) * 3; TR.parent = WI[1]; _b = bpy.data.materials["trophy_gold"].node_tree.nodes["Principled BSDF"]; _b.inputs["Emission Color"].default_value = (1, .62, .18, 1); _b.inputs["Emission Strength"].default_value = .45; AU.light("tr_l", "SPOT", (-1.6, -4.0, 3.2), 500, size=.3, col=(1, .9, .7), look=(0, .4, 2.1), spot=26); group(b0, ["winner"])
def confetti(name, c, size, count, big, seed, mats):
    rnd = random.Random(seed); Vv, F, M = [], [], []
    for k in range(count):
        p = V(rnd.uniform(-.5, .5) * size[0], rnd.uniform(-.5, .5) * size[1], rnd.uniform(0, size[2])); a = V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)).normalized(); b = a.orthogonal().normalized()
        for z in (0, size[2]): i = len(Vv); q = p + V(0, 0, z); Vv += [q - a * big - b * big * .45, q + a * big - b * big * .45, q + a * big + b * big * .45, q - a * big + b * big * .45]; F.append((i, i + 1, i + 2, i + 3)); M.append(k % len(mats))
    me = bpy.data.meshes.new(name); me.from_pydata(Vv, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", M); ul = me.uv_layers.new(); ul.data.foreach_set("uv", [x for _ in F for x in (0, 0, 1, 0, 1, 1, 0, 1)]); o = link(bpy.data.objects.new(name, me)); o["h"] = size[2]; o["c"] = c; o.location = c; return o
b0 = snap(); CF = confetti("conf", (0, 1, 0), (8, 8, 8), 420, .035, 2, [mat_simple(f"cf{i}", c, rough=.4, emit=c, emit_strength=.5) for i, c in enumerate(((1, .7, .2), (.9, .1, .4), (.95, .95, .95)))]); group(b0, ["winner"])
b0 = snap(); S.box("fp", (1.6, 1.0, .9), blk, (0, -.4, .45)); S.box("fpl", (1.64, 1.04, .03), GD, (0, -.4, .89)); FB = tower("fb", (0, -.4, .905), 1.9, 1, 1, 1); AU.light("fb_s", "SPOT", (-.8, -3.2, 5), 1100, size=.3, col=(1, .9, .7), look=(0, -.4, 1), spot=22); group(b0, ["forty"])
b0 = snap(); CS = 1.9; C1 = tower("c1", (-1.32, -2.3, 0), CS, 1, 1, 1); TW = tower("tw", (.35, .6, 0), CS, 2, 5, 10); AU.light("tw_k", "AREA", (-3, -5, 5), 800, size=2, col=(1, .93, .8), look=(.3, 0, 1.3)); group(b0, ["crores"])
b0 = snap(); EP = tower("ep", (.55, -1.0, 0), CS, 1, 1, 3); AU.light("ep_s", "SPOT", (1.5, -4.5, 5), 1300, size=.3, col=(1, .9, .7), look=(.55, -1, .5), spot=26); group(b0, ["epi"])

# the gift car: red satin over a car shape, gold ribbon. The real model was not reported, so it stays covered.
b0 = snap(); CA = empty("car", (0, 0, .02)); CA.rotation_euler = (0, 0, math.radians(56))
def prof(x):
    P_ = ((-2.1, .70), (-1.75, .92), (-.95, 1.04), (-.25, 1.52), (.35, 1.60), (1.05, 1.54), (1.70, 1.12), (2.1, .88))
    for (a, za), (b, zb) in zip(P_, P_[1:]):
        if x <= b: return lerp(za, zb, ss(a, b, x))
    return P_[-1][1]
def ztop(x, y): p = prof(x); b = min(p, .98); m = sum(.10 * math.exp(-((x + .55) / .13) ** 2 - ((abs(y) - .93) / .10) ** 2) for _ in (0,)); return b + (p - b) * (1 - ss(.50, .88, abs(y))) - .10 * ss(.72, 1.0, abs(y)) + m
def outl(u): c, s = math.cos(u), math.sin(u); k = (abs(c) ** 4.5 + abs(s) ** 4.5) ** (-1 / 4.5); return 2.08 * c * k, .93 * s * k
nu, nr, nk = 256, 34, 14; vs = [(0, 0, ztop(0, 0))]; fs = []
for r in range(1, nr + 1):
    q = r / nr
    for i in range(nu): x, y = outl(2 * math.pi * i / nu); vs.append((x * q, y * q, ztop(x * q, y * q)))
for k in range(1, nk + 1):
    q = k / nk
    for i in range(nu):
        u = 2 * math.pi * i / nu; x, y = outl(u); z0 = ztop(x, y); fold = (.045 * math.sin(i * .59 + 1.3 * math.sin(i * .11)) + .02 * math.sin(i * 1.31)) * q ** 1.3 + .05 * math.sin(math.pi * min(1, q * 2.2) / 2) + .10 * q * q; l = math.hypot(x, y); vs.append((x + x / l * fold, y + y / l * fold, z0 * (1 - q) + .004))
for i in range(nu): fs.append((0, 1 + i, 1 + (i + 1) % nu))
for r in range(nr + nk - 1):
    a, b = 1 + r * nu, 1 + (r + 1) * nu
    for i in range(nu): j = (i + 1) % nu; fs.append((a + i, b + i, b + j, a + j))
me = bpy.data.meshes.new("cover"); me.from_pydata(vs, [], fs); satin = mat_simple("satin", (.50, .008, .022), rough=.30, coat=.25); me.materials.append(satin); co = link(bpy.data.objects.new("cover", me)); co.parent = CA; [setattr(p, "use_smooth", True) for p in me.polygons]
rib = mat_simple("ribbon", (1, .66, .20), rough=.28, metal=.55)
def ribbon(pts, side):                          # a flat band laid on the cloth
    vv, ff = [], []
    for i, p in enumerate(pts): vv += [p - side * .075, p + side * .075]
    for i in range(len(pts) - 1): ff.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    m_ = bpy.data.meshes.new("rib"); m_.from_pydata(vv, [], ff); m_.materials.append(rib); o = link(bpy.data.objects.new("rib", m_)); o.parent = CA; so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .012; so.offset = 0; [setattr(p, "use_smooth", True) for p in m_.polygons]
Yc = [-.93 + 1.86 * i / 60 for i in range(61)]; ribbon([V(.2, -1.12, .05), V(.2, -1.03, .5)] + [V(.2, y * 1.03, ztop(.2, y) + .025) for y in Yc] + [V(.2, 1.03, .5), V(.2, 1.12, .05)], V(1, 0, 0))
Xc = [-2.06 + 4.12 * i / 80 for i in range(81)]; ribbon([V(-2.26, 0, .05), V(-2.17, 0, .4)] + [V(x * 1.01, 0, ztop(x, 0) + .03) for x in Xc] + [V(2.17, 0, .4), V(2.26, 0, .05)], V(0, 1, 0))
BW = empty("bow", (.2, 0, ztop(.2, 0) + .05), CA); BW.rotation_euler = (0, 0, math.radians(-56))
def loop(a, L_, h, tilt):
    vv, ff = [], []
    for i in range(41): u = 2 * math.pi * i / 40; x = L_ * .5 * (1 - math.cos(u)); z = h * math.sin(u) * (.35 + .65 * x / L_); wd = .05 + .07 * x / L_; vv += [(x, -wd, z + x * tilt), (x, wd, z + x * tilt)]
    for i in range(40): ff.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    m_ = bpy.data.meshes.new("loop"); m_.from_pydata(vv, [], ff); m_.materials.append(rib); o = link(bpy.data.objects.new("loop", m_)); o.parent = BW; o.rotation_euler = (0, 0, a); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .008; [setattr(p, "use_smooth", True) for p in m_.polygons]
for k in range(6): loop(k * math.pi / 3 + .1, .46, .13, .25)
for k in range(5): loop(k * math.pi * 2 / 5 + .5, .30, .12, .85)
rounded_box("knot", (.13, .13, .11), .045, [rib], BW, loc=(0, 0, .07))
e = empty("cplate", (-.15, -2.75, 0)); S.box("cp_b", (1.5, .10, .40), blk, (0, .06, .28)).parent = e; quad("cp_q", 1.42, .316, img_mat("cplate", R("plate"), rough=.4, emit=.35), e, (0, .006, .28), FACE)
AU.light("car_k", "AREA", (-3.5, -5, 4.5), 700, size=2.5, col=(1, .94, .86), look=(0, 0, .8)); AU.light("car_r", "AREA", (3.6, 1.5, 4), 500, size=1.5, col=(1, .75, .5), look=(0, 0, 1)); group(b0, ["car", "gift"])
MP = [bpy.data.objects.new(f"aud{i}", None) for i in range(0)]

# ---------------- Bigg Boss house (300) ----------------
HS = V(300, 0, 0); teal = mat_simple("h_teal", (.02, .20, .24), rough=.6); plum = mat_simple("h_plum", (.22, .03, .14), rough=.7); wood = S.pbr("fine_grained_wood", scale=.6, tint=(.8, .6, .42)); S.box("h_f", (8, 8, .05), wood, HS + V(0, 0, -.025)); S.box("h_b", (8, .1, 4), teal, HS + V(0, 2.4, 2)); [S.box("h_s", (.1, 8, 4), plum, HS + V(sx * 3.2, 0, 2)) for sx in (-1, 1)]; S.box("h_c", (8, 8, .1), mat_simple("h_ceil", (.10, .05, .12), rough=.9), HS + V(0, 0, 4.0))
im = bpy.data.images.load(R("tv_logo"), check_existing=True); S.box("h_lf", (2.42, .06, 1.40), gold, HS + V(0, 2.33, 2.35)); quad("h_logo", 2.32, 1.30, screen("h_logo", R("tv_logo"), 1.2), None, HS + V(0, 2.29, 2.35), FACE)
for x in (-2.0, 2.0): S.box("h_n", (.05, .05, 3.6), MG, HS + V(x, 2.3, 1.9))
S.box("h_n2", (4.0, .05, .05), BL, HS + V(0, 2.3, 3.55)); fab = mat_simple("h_sofa", (.80, .52, .06), rough=.9, bump=.3, bump_scale=400); rounded_box("h_sb", (2.7, .95, .34), .07, [fab], None, loc=tuple(HS + V(0, 1.1, .17))); rounded_box("h_sk", (2.7, .24, .6), .09, [fab], None, loc=tuple(HS + V(0, 1.52, .70)))
for k in (-.86, 0, .86): rounded_box("h_cu", (.84, .8, .13), .05, [fab], None, loc=tuple(HS + V(k, 1.05, .39)))
cylinder("h_rug", 1.5, .012, [mat_simple("h_rug", (.55, .06, .20), rough=1, bump=.5, bump_scale=600)], None, loc=tuple(HS + V(0, -.5, .006)), segs=64); cylinder("h_tab", .45, .05, [gold], None, loc=tuple(HS + V(0, -.35, .40)), segs=48); cylinder("h_tl", .06, .38, [gold], None, loc=tuple(HS + V(0, -.35, .19)))
CM = empty("cctv", HS + V(1.15, -.1, 2.75)); cylinder("cc_p", .025, 1.3, [blk], CM, loc=(0, 0, .65)); CH = empty("cc_h", (0, 0, 0), CM); wh = mat_simple("cc_w", (.8, .8, .82), rough=.35); rounded_box("cc_b", (.15, .36, .15), .03, [wh], CH); cylinder("cc_l", .055, .05, [blk], CH, loc=(0, -.19, 0), rot=(math.pi / 2, 0, 0)); cylinder("cc_g", .034, .055, [mat_simple("cc_gl", (.02, .03, .08), rough=.05, coat=1)], CH, loc=(0, -.193, 0), rot=(math.pi / 2, 0, 0)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.012, location=(.055, -.185, .055)); q = bpy.context.object; q.parent = CH; q.data.materials.append(strip("cc_r", (1, .02, .02), 12))
HM_ = []
for k, (dx, sp) in enumerate(((-.86, dict(age=.42, skin=SK[2], hair=HR[2], clothes=CAS(3))), (0, dict(gender=0.0, age=.42, skin="indian_female_young/indian_female_young.mhmat", hair="braid01_black/braid01_black.mhclo", clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])), (.86, dict(age=.5, skin=SK[0], hair=HR[0], clothes=CAS(5, 2))))):
    _, r = make_person({"name": f"hm{k}", "weight": .5, "eyebrows": EB, **sp}); HM_.append((r, home.seat(r, (HS.x + dx, 1.0), facing=0.0, seat_z=.46)))
AU.light("h_k", "AREA", HS + V(-1.8, -2.5, 3.6), 260, size=2, col=(1, .9, .78), look=HS + V(0, 1, .8)); AU.light("h_k2", "AREA", HS + V(2, -1, 3.4), 110, size=1.5, col=(1, .5, .75), look=HS + V(0, 1, 1))

# ---------------- week panels (600) ----------------
WK = V(600, 0, 0); S.box("wk_f", (30, 14, .1), fl, WK + V(0, 0, -.05)); S.box("wk_b", (30, .2, 9), wallm, WK + V(0, 3, 4)); DAY = {}
for i in range(7):
    x = (i - 5.5) * 1.42; S.box("dp", (1.30, .14, 2.80), blk, WK + V(x, .09, 1.62)); S.box("dpb", (1.0, .6, .2), blk, WK + V(x, .09, .1)); q = quad(f"day{i}", 1.22, 2.64, screen(f"day{i}", R(f"day{i}"), .9 if i < 5 else 1.25), None, WK + V(x, .01, 1.62), FACE)
    if i > 4: L_ = AU.light(f"day_l{i}", "AREA", WK + V(x, -1.0, 2.2), 60, size=1, col=(1, .7, .35), look=WK + V(x, -1.6, 0)); G_ = [S.box("dl", (.04, .05, 2.8), GD, WK + V(x + s * .67, 0, 1.62)) for s in (-1, 1)]; DAY[i] = [q, L_] + G_
AU.light("wk_k", "AREA", WK + V(-2, -5, 5), 750, size=3, col=(.8, .85, 1), look=WK + V(-1, 0, 1))

# ---------------- balance scale (1000) ----------------
SC = V(1000, 0, 0); S.box("sc_f", (24, 16, .1), fl, SC + V(0, 0, -.05)); S.box("sc_b", (24, .2, 10), wallm, SC + V(0, 4.0, 5)); S.box("sc_lf", (4.3, .1, 2.5), blk, SC + V(0, 3.86, 4.25)); quad("sc_logo", 4.1, 2.306, screen("sc_logo", R("tv_logo"), .75), None, SC + V(0, 3.79, 4.25), FACE); [S.box("sc_n", (.07, .07, 7), (MG, BL)[k > 0], SC + V(k * 2.5, 3.8, 3.5)) for k in (-1, 1)]
cylinder("sc_base", .55, .12, [gold], None, loc=tuple(SC + V(0, .35, .06)), segs=64); cylinder("sc_post", .06, 2.6, [gold], None, loc=tuple(SC + V(0, .35, 1.4)), segs=32, r2=.045); BEAM = empty("beam", SC + V(0, .35, 2.62)); rounded_box("sc_beam", (2.5, .07, .11), .03, [gold], BEAM); cylinder("sc_hub", .13, .14, [gold], BEAM, rot=(math.pi / 2, 0, 0), segs=40); PAN = {}
for s in (-1, 1):
    e = PAN[s] = empty(f"pan{s}", (0, 0, 0)); cylinder("pn", .62, .035, [gold], e, loc=(0, 0, -1.55), segs=64, r2=.66)
    for a in range(3): th = a * 2 * math.pi / 3 + math.pi / 2; p0, p1 = V(0, 0, 0), V(.60 * math.cos(th), .60 * math.sin(th), -1.53); d = p1 - p0; c_ = cylinder("ch", .008, d.length, [gold], e, loc=tuple((p0 + p1) / 2), segs=10); c_.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
SB = {-1: tower("sl", (0, 0, -1.53), 1.12, 1, 1, 1, PAN[-1]), 1: tower("sr", (0, 0, -1.53), 1.12, 1, 1, 3, PAN[1])}
for s, n in ((-1, "pl_season"), (1, "pl_ep")): e = empty("pl", SC + V(s * .80, -.75, 0)); S.box("plb", (1.10, .06, .46), blk, (0, .04, .24)).parent = e; quad("plq", 1.05, .42, screen(n, R(n), .9), e, (0, 0, .24), FACE)
AU.light("sc_k", "AREA", SC + V(-2.4, -4.5, 4.6), 480, size=2, col=(1, .93, .82), look=SC + V(0, 0, 1.4)); AU.light("sc_r", "AREA", SC + V(2.5, 2.6, 4.5), 340, size=1.5, col=(.8, .5, 1), look=SC + V(0, 0, 1.4))

# ---------------- home (2000) ----------------
TVN = ("r22_tv_logo", "r22_tv_nag", "r22_tv_car") if os.path.exists(R("tv_car")) else ("r22_tv_logo", "r22_tv_nag"); HM = home.living_room((2000.0, 0.0), tv_images=TVN); HM["tv_light"].data.energy = 55; HM["tv_light"].data.color = (.8, .55, 1); H = lambda x, y, z: (2000 + x, y, z)
AU.light("homewarm", "AREA", H(.9, 1.4, 2.6), 90, size=1.2, col=(1, .84, .66), look=H(0, -1, .8)); SIT = []
for k, (sx, sp) in enumerate(((.66, dict(age=.40, skin=SK[2], hair=HR[0], clothes=CAS(6))), (0, dict(gender=0.0, age=.66, weight=.6, skin="indian_female_mid/indian_female_mid.mhmat", hair="long01_black/long01_black.mhclo", clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes04/shoes04.mhclo"])), (-.66, dict(age=.74, weight=.6, skin=SK[1], hair=HR[2], clothes=CAS(3))))):
    _, r = make_person({"name": f"fam{k}", "weight": .52, "eyebrows": EB, **sp}); SIT.append((r, home.seat(r, (2000 + sx, -1.10), facing=math.pi)))
import cricket; cricket.apply_kit(SIT[0][0], "plain22"); UP = (-.06, -.36, .98); PH, PSC = home.hold_phone(SIT[0][0], SIT[0][1]["R"], UP, (0, -.02, 1.22), SIT[0][1]["root"], R("chat0"), name="fphone", emit=1.0); _n = (PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); _m = PH.matrix_world.copy(); _m.translation += _n * .024 + V(0, 0, .03); PH.matrix_world = _m; PSC2 = quad("fphone.s1", .069, .15, img_mat("screen_chat1", R("chat1"), rough=.08, emit=1.0), PH, (0, 0, .0047), (0, 0, 0)); bpy.context.view_layer.update()
PC = PH.matrix_world.translation.copy(); PN = (PH.matrix_world.to_3x3() @ V(0, 0, 1)).normalized(); PU = (PH.matrix_world.to_3x3() @ V(0, 1, 0)).normalized(); GROUP.append(([PH] + list(PH.children_recursive), {"phone"}))

for ob in bpy.data.objects:
    if ob.type == "MESH" and "female_casualsuit" in ob.name.lower():
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower(): k_ = "2" if ob.parent is HM_[1][0] else "1"; nd.image = bpy.data.images.load(U("r22_fem" + k_), check_existing=True); print("shirt", ob.name)
# ---------------- newspaper desk (3000) ----------------
AU.desk((3000.0, 0.0)); DO = V(3000, 0, .775); pg = mat_simple("newsp", (.70, .67, .60), rough=.95)
for k, (x, y, rz) in enumerate(((.10, .10, -.30), (-.08, .06, .22), (0, 0, .02))): e = empty(f"np{k}", DO + V(x, y, .002 + k * .011)); e.rotation_euler = (0, 0, rz); S.box("npb", (.36, .48, .010), pg, (0, 0, .005)).parent = e; quad("npq", .36, .48, img_mat("npaper", R("paper"), rough=.95), e, (0, 0, .0104), (0, 0, 0))
STZ = .775 + .002 + .022 + .0112; STP = V(3000.0, -.075, STZ); INK = quad("ink", .30, .108, mat_image("ink", R("stamp"), rough=.8, alpha=True), None, STP, (0, 0, .16)); ST = empty("stamp", STP); ST.rotation_euler = (0, 0, .16); sw = mat_simple("st_wood", (.30, .13, .05), rough=.35, coat=.6); rounded_box("st_b", (.31, .118, .032), .006, [sw], ST, loc=(0, 0, .018)); rounded_box("st_r", (.30, .11, .006), .001, [mat_simple("st_rub", (.35, .02, .02), rough=.8)], ST, loc=(0, 0, .001)); cylinder("st_n", .018, .07, [sw], ST, loc=(0, 0, .065)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, segments=32, ring_count=16, location=(0, 0, .115)); q = bpy.context.object; q.parent = ST; q.data.materials.append(sw); bpy.ops.object.shade_smooth()

# ---------------- six language screens (4000) and the sponsor wall (4500) ----------------
LA = V(4000, 0, 0); S.box("la_f", (20, 14, .1), fl, LA + V(0, 0, -.05)); S.box("la_b", (20, .2, 10), wallm, LA + V(0, 2.5, 5)); LQ = []
for sx in (-1, 1): S.box("la_p", (.09, .09, 4.4), blk, LA + V(sx * .95, .25, 2.2))
for i in range(6):
    c, r = i % 2, i // 2; p = LA + V((c - .5) * 1.92, 0, 3.55 - r * 1.16); S.box("la_t", (1.84, .10, 1.07), blk, p + V(0, .06, 0)); q = quad(f"lq{i}", 1.78, 1.0, screen(f"lq{i}", R(f"lang{i}"), 1.2), None, p, FACE); LQ.append((q, 29.70 + .15 * i))
AU.light("la_k", "AREA", LA + V(-2, -4, 5), 170, size=2.5, look=LA + V(0, 0, 2)); AU.light("la_g", "AREA", LA + V(0, -.6, 2.3), 90, size=2.5, col=(.8, .6, 1), look=LA + V(0, -3, 0))
SW = V(4500, 0, 0); S.box("sw_f", (24, 16, .1), fl, SW + V(0, 0, -.05)); S.box("sw_bk", (24, .2, 10), wallm, SW + V(0, 2, 5)); S.box("sw_fr", (7.7, .16, 5.2), blk, SW + V(0, .1, 2.65)); quad("sw_q", 7.5, 5.0, img_mat("sw_q", R("wall"), rough=.55, emit=.12), None, SW + V(0, 0, 2.65), FACE); S.box("sw_c", (3.2, 9, .02), mat_simple("carpet_r", (.42, .01, .02), rough=1, bump=.4, bump_scale=500), SW + V(0, -4.5, .01))
rope = mat_simple("rope", (.45, .01, .03), rough=.7)
for sx in (-1, 1):
    for k in range(4):
        y = -1.4 - k * 1.5; cylinder("rp", .025, .95, [gold], None, loc=tuple(SW + V(sx * 1.62, y, .475))); cylinder("rpb", .15, .03, [gold], None, loc=tuple(SW + V(sx * 1.62, y, .015)), segs=40)
        if k < 3:
            cu = bpy.data.curves.new("rope", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .022; sp = cu.splines.new("POLY"); sp.points.add(12); [setattr(sp.points[j], "co", (sx * 1.62, y - 1.5 * j / 12, .86 - .22 * (1 - (j / 6 - 1) ** 2), 1)) for j in range(13)]; o = link(bpy.data.objects.new("rope", cu)); o.location = SW; cu.materials.append(rope)
AU.light("sw_k", "AREA", SW + V(-2.5, -5, 5), 620, size=2.5, col=(1, .96, .9), look=SW + V(0, 0, 2.4)); FLSH = AU.light("sw_fl", "AREA", SW + V(1.8, -5.5, 2.6), 0, size=.8, look=SW + V(0, 0, 2.4)).data

# ---------------- flats watching the show (6000) ----------------
FT = V(6000, 0, 0); S.box("ft_g", (200, 200, .1), S.pbr("asphalt_02", scale=.3), FT + V(0, 0, -.05)); fw = S.pbr("painted_plaster_wall", scale=.25, tint=(.36, .34, .46)); S.box("ft_w", (13.2, 8, 25.6), fw, FT + V(0, 4.2, 12.8)); dkw = mat_simple("ft_dk", (.015, .017, .03), rough=.2, coat=.6); slab = mat_simple("ft_slab", (.42, .40, .46), rough=.8); WQ = []; rnd = random.Random(6)
for r in range(8):
    S.box("ft_s", (13.6, .5, .18), slab, FT + V(0, .1, 1.0 + r * 3.0))
    for c in range(4):
        p = FT + V((c - 1.5) * 3.2, .18, 2.75 + r * 3.0); S.box("ft_wf", (2.36, .06, 1.72), slab, p + V(0, -.02, 0)); quad("ft_wd", 2.2, 1.56, dkw, None, p + V(0, -.07, 0), FACE); q = quad(f"wq{r}{c}", 2.2, 1.24, screen(*(("wq_l", R("tv_logo"), 1.3) if (r + c) % 2 else ("wq_n", R("tv_nag"), 1.3))), None, p + V(0, -.09, 0), FACE); WQ.append((q, 43.86 + .75 * rnd.random()))
SGN = []
for k, (n, a) in enumerate((("maruti", 44.88), ("phonepe", 45.02), ("asian", 45.16))): p = FT + V(0, .4, 27.6 + k * 3.35); S.box("sg_b", (8.7, .3, 3.1), blk, p + V(0, .2, 0)); SGN.append((quad("sg" + n, 8.4, 2.94, screen("sg" + n, R("sign_" + n), 1.1), None, p, FACE), a))
for sx in (-3, 3): S.box("sg_p", (.25, .25, 12), blk, FT + V(sx, .9, 30))
AU.light("ft_k", "AREA", FT + V(-14, -26, 30), 9000, size=12, col=(.55, .62, 1), look=FT + V(0, 0, 14))
for k, (x, h) in enumerate(((-17, 20), (17, 23), (-30, 28), (31, 17))): S.box("ft_o", (13, 9, h), fw, FT + V(x, 9, h / 2)); [quad("ft_ow", 1.6, 1.1, strip("ow", (1, .7, .4), .7), None, FT + V(x + (c - 1.5) * 2.8, 4.45, 2.6 + r * 3), FACE) for r in range(int(h // 3) - 1) for c in range(4) if rnd.random() < .5]

# ---------------- behind the TV (7000) ----------------
BT = V(7000, 0, 0); S.box("bt_f", (14, 14, .06), wood, BT + V(0, 0, -.03)); [S.box("bt_w", s_, mat_simple("bt_wall", (.10, .08, .14), rough=.9), BT + V(*l_)) for s_, l_ in (((14, .1, 5), (0, 5, 2.5)), ((14, .1, 5), (0, -5, 2.5)), ((.1, 14, 5), (5, 0, 2.5)), ((.1, 14, 5), (-5, 0, 2.5)))]
uw = mat_simple("unit_wood", (.22, .14, .09), rough=.45, coat=.3); rounded_box("bt_u", (2.0, .42, .45), .02, [uw], None, loc=tuple(BT + V(0, 0, .225))); bez = mat_simple("tv_bezel", (.012, .012, .014), rough=.35, metal=.3); rounded_box("bt_tv", (1.62, .05, .94), .015, [bez], None, loc=tuple(BT + V(0, 0, 1.06))); rounded_box("bt_tb", (.9, .05, .5), .02, [bez], None, loc=tuple(BT + V(0, .045, .98))); [S.box("bt_l", (.05, .24, .16), bez, BT + V(x, 0, .52)) for x in (-.5, .5)]
quad("bt_q", 1.56, .8775, screen("bt_q", R("tv_logo"), 1.2), None, BT + V(0, -.027, 1.06), FACE); BS = []
for k, (x, y, n) in enumerate(((-.40, .62, 5), (.40, .62, 7), (0, 1.05, 9), (-.78, 1.05, 3), (.78, 1.05, 4))): BS += tower(f"bs{k}_", (BT.x + x, y, 0), 1.05, 1, 1, n)
AU.light("bt_k", "AREA", BT + V(1.6, 2.6, 2.6), 170, size=1.0, col=(1, .84, .55), look=BT + V(0, .8, .5)); AU.light("bt_g", "AREA", BT + V(0, -.5, 1.1), 30, size=1.2, col=(.8, .4, 1), look=BT + V(0, -3, .8)); AU.light("bt_r", "AREA", BT + V(-2.4, 1.2, 2.2), 70, size=.8, col=(1, .6, .8), look=BT + V(0, .5, .8))

# ---------------- where the money comes from (8000): cash falls out of the brand signs ----------------
WH = V(8000, 0, 0); S.box("wh_f", (24, 16, .1), fl, WH + V(0, 0, -.05)); S.box("wh_b", (24, .2, 24), wallm, WH + V(0, 4, 11)); PILE = tower("wp", (WH.x, .5, 0), CS, 2, 3, 6); BR = []
for k, (n, a) in enumerate((("maruti", 27.30), ("phonepe", 27.42), ("amazon", 27.54), ("asian", 27.66), ("hero", 27.78))): p = WH + V(0, .6, 6.3 + k * 1.5); S.box("br_b", (3.86, .2, 1.40), blk, p + V(0, .13, 0)); BR.append((quad("br" + n, 3.74, 1.309, screen("br" + n, R("sign_" + n), 1.1), None, p, FACE), a))
RN = confetti("rain", (WH.x, 1.9, 0), (3.2, 1.2, 5.6), 110, .15, 5, [note]); AU.light("wh_k", "AREA", WH + V(-3, -5, 5), 620, size=2.5, col=(1, .92, .78), look=WH + V(0, .3, 1.6)); AU.light("wh_t", "SPOT", WH + V(0, -1.5, 11), 3200, size=.6, col=(1, .85, .6), look=WH + V(0, .4, 0), spot=30)


# ---------------- timeline ----------------
def shot(T):
    k = max(i for i, (_, a) in enumerate(SHOTS) if T >= a - 1e-4); return SHOTS[k][0], T - CUTS[k], (T - CUTS[k]) / (CUTS[k + 1] - CUTS[k])


LEDS = dict(hook="logo", nag="logo", winner="win", forty="win", crores="nag", epi="nag", car="maruti", gift="maruti", main="main0")
def state(T):
    n, t, e = shot(T); s = {"n": n, "fst": 5.6, "led": LEDS.get(n), "foc": None}
    if n == "hook": s["cam"] = (lerp((0, -7.6, 1.55), (0, -6.6, 1.50), e), (0, 2, 2.35), 28); s["fst"] = 11
    elif n == "nag": s["cam"] = (lerp((.5, -6.4, 1.5), (.35, -5.7, 1.5), e), (0, 0, 1.95), 29); s["fst"] = 8
    elif n == "winner": s["cam"] = (lerp((-.75, -5.2, 1.15), (-.45, -4.6, 1.1), e), (0, 2, 2.75), 27); s["fst"] = 8
    elif n == "house": s["cam"] = (lerp(HS + V(-.9, -4.6, 2.3), HS + V(-.4, -4.2, 2.2), e), HS + V(.05, 1.4, 1.62), 30); s["fst"] = 8
    elif n == "forty": s["cam"] = (lerp((.25, -5.4, 1.75), (.1, -4.7, 1.65), e), (0, -.2, 1.75), 29)
    elif n == "crores": u = ss(.9, 2.2, t); s["cam"] = (V(*lerp((-1.0, -7.6, 1.35), (-.3, -8.4, 1.75), u)) + V(.55 * e, .30 * e, 0), lerp((-.7, 1, 2.25), (0, 1, 2.45), u), 29); s["fst"] = 11
    elif n == "report": s["cam"] = (lerp(DO + V(.16, -.62, .74), DO + V(.08, -.50, .64), e), DO + V(0, -.01, .02), 34)
    elif n == "weekend": u = ss(.0, .95, t); s["cam"] = (V(*lerp(WK + V(-4.6, -4.6, 1.7), WK + V(.18, -5.1, 1.7), u)) + V(0, .42 * e, 0), lerp(WK + V(-3.6, 0, 1.75), WK + V(.0, 0, 1.75), u), 30)
    elif n == "epi": s["cam"] = (lerp((.25, -6.6, 1.5), (.05, -5.9, 1.45), e), (0, 1, 2.3), 29); s["fst"] = 11
    elif n == "scale": s["cam"] = (lerp(SC + V(-.5, -6.2, 1.9), SC + V(.3, -5.5, 1.8), e), SC + V(0, .2, 1.95), 29); s["fst"] = 8
    elif n == "where": u = ss(.9, 2.35, t); s["cam"] = (lerp(WH + V(.4, -7.2, 1.7), WH + V(0, -9.6, 4.2), u), lerp(WH + V(0, .4, 1.9), WH + V(0, .4, 7.6), u), 29); s["fst"] = 11
    elif n == "langs": s["cam"] = (lerp(LA + V(-.5, -6.5, 2.1), LA + V(.1, -6.0, 2.3), e), LA + V(0, 0, 2.55), 29); s["fst"] = 8
    elif n == "wall": s["cam"] = (lerp(SW + V(.2, -5.4, 1.9), SW + V(0, -7.6, 1.8), ss(0, 1, e)), lerp(SW + V(.25, 0, 2.5), SW + V(0, 0, 2.6), e), 29); s["fst"] = 11
    elif n == "car": s["cam"] = (lerp((1.5, -8.4, 1.9), (.4, -7.9, 1.7), e), (0, .4, 1.95), 29); s["fst"] = 11
    elif n == "main": s["cam"] = (lerp((.8, -7.6, 1.75), (.2, -6.2, 1.9), e), (0, 6.4, 4.15), 29); s["fst"] = 11; s["led"] = "main1" if T >= 37.76 else "main0"
    elif n == "gift": s["cam"] = (lerp((-1.1, -2.7, 2.75), (-.8, -2.3, 2.55), e), (.1, .1, 1.62), 34); s["fst"] = 4
    elif n == "ad": s["cam"] = (lerp(H(.42, -2.2, 1.66), H(.36, -1.95, 1.62), e), H(.02, 2.3, 1.27), 56); s["foc"] = V(*H(0, 2.3, 1.3))
    elif n == "_": pass
    elif n == "tvnag": s["foc"] = V(*H(0, 2.3, 1.3)); s["cam"] = (lerp(H(.36, -2.3, 1.42), H(.33, -2.1, 1.40), e), H(.12, 2.35, 1.18), 38)
    elif n == "watch": s["cam"] = (lerp(H(.55, 2.05, 1.30), H(.35, 1.85, 1.26), e), H(0, -1.05, .97), 32)
    elif n == "flats": u = ss(.55, 1.45, t); s["cam"] = (V(*lerp(FT + V(-5, -33, 7), FT + V(-1, -36, 15), u)) + V(2.2 * e, 2.2 * e, 0), lerp(FT + V(0, 0, 11.5), FT + V(0, 0, 20.5), u), 29); s["fst"] = 16
    elif n == "sofa": s["cam"] = (lerp(H(-.75, .75, 1.28), H(-.45, .60, 1.24), e), H(.10, -1.05, 1.03), 32)
    elif n == "phone": s["cam"] = (tuple(PC + PN * lerp(.36, .31, e) + PU * .02), tuple(PC), 58); s["fst"] = 11
    else:
        a = math.radians(lerp(-112, 62, ss(.0, .78, e))); r = lerp(3.0, 3.35, ss(0, 1, e)); s["cam"] = (BT + V(r * math.cos(a), .35 + r * math.sin(a), lerp(1.35, 1.85, ss(.2, .8, e))), lerp(BT + V(0, 0, 1.0), BT + V(0, .55, .85), ss(.2, .8, e)), 30); s["fst"] = 8
    return s


# ---------------- bake ----------------
cam = S.camera(lens=30, dof=5.6); t0 = time.time(); _h = {}; DYN = set()
def key(o, *paths, f):
    for p in paths: o.keyframe_insert(p, frame=f)
def hide(o, v, f):
    if _h.get(o.name) != v: o.hide_render = v; o.keyframe_insert("hide_render", frame=f); _h[o.name] = v
def dh(o, v, f): DYN.add(o); hide(o, v, f)
def drop(T, a, z, h=1.0, d=.2): u = min(1.0, max(0.0, (T - a) / d)); return z + h * (1 - u * u)
def fall(L, T, on, a0, st, h, f, d=.18):
    for i, (b, z) in enumerate(L):
        a = a0 + i * st; dh(b, not (on and T >= a), f)
        if on: b.location.z = drop(T, a, z, h, d); key(b, "location", f=f)


def pose(P_, l, r, f):
    for sd, p in (("L", l), ("R", r)): P_["L" if sd == "L" else "R"].location = p; key(P_[sd], "location", f=f)


for f in range(1, N + 1):
    T = (f - 1) / FPS; s = state(T); n = s["n"]; first = f == 1 or shot(T - 1 / FPS)[0] != n; cl, lk, lens = s["cam"]; cl = V(*cl); lk = V(*lk); cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    foc = s["foc"] or lk; cam.data.dof.focus_distance = (foc - cl).length; cam.data.dof.aperture_fstop = s["fst"]; key(cam, "location", "rotation_euler", f=f); key(cam.data, "lens", f=f); key(cam.data.dof, "focus_distance", "aperture_fstop", f=f)
    for k, q in LED.items(): dh(q, k != s["led"], f)
    wave = lambda i, w_=6.0: .5 + .5 * math.sin(T * w_ + i * 1.9)
    if n in ("hook", "main") and first:
        for P_, x, rz in ((WI, -.92, -.18), (HO, .92, .18)): P_[1].location = (x, -1.2, 0); P_[1].rotation_euler = (0, 0, math.pi + rz); key(P_[1], "location", "rotation_euler", f=f); pose(P_[2], (.21, .02, .80), (-.21, .02, .80), f)
    if n == "epi" and first: HO[1].location = (-.72, -1.35, 0); HO[1].rotation_euler = (0, 0, math.pi - .30); key(HO[1], "location", "rotation_euler", f=f); pose(HO[2], (.21, .02, .80), (-.21, .02, .80), f)
    if n == "winner":
        if first: WI[1].location = (0, .4, 0); WI[1].rotation_euler = (0, 0, math.pi); key(WI[1], "location", "rotation_euler", f=f)
        z = lerp(1.62, 1.98, ss(4.40, 5.0, T)) + .02 * math.sin(T * 5); TR.location = (0, -.16, z + .02); key(TR, "location", f=f); pose(WI[2], (.17, -.14, z), (-.17, -.14, z), f)
    if n == "house":
        CH.rotation_euler = (math.radians(24), 0, math.radians(lerp(165, 205, shot(T)[2]))); key(CH, "rotation_euler", f=f)
        for i, (r, P_) in enumerate(HM_): a = wave(i, 3.6); pose(P_, (.15, -.30, .60 + (.28 * a if i == 0 else 0)), (-.15, -.30, .60 + (.32 * a if i == 2 else .10 * a)), f)
    fall(NB, T, n == "nag", 2.95, .09, 1.6, f); fall(FB, T, n == "forty", 7.92, .1, 1.2, f, .24); fall(TW, T, n == "crores", 11.02, .0118, .8, f, .13); fall(EP, T, n == "epi", 19.24, .14, 1.8, f, .22)
    dh(INK, T < 14.42, f); u = ss(14.02, 14.36, T) ** 2 if T < 14.42 else 1 - ss(14.44, 14.80, T); ST.location = STP + V(.30 * (1 - u), -.10 * (1 - u), .42 * (1 - u) + .0005); key(ST, "location", f=f)
    for i, L_ in DAY.items(): [dh(o, T < (15.96 if i == 5 else 16.12), f) for o in L_]
    if n == "scale":
        a = 9 * (1 - ss(22.9, 23.2, T)) + 0; q = max(0, T - 23.80); a = math.radians(9 - 20 * (1 - math.exp(-5.0 * q) * math.cos(6.0 * q)) if q > 0 else 9.0)
        BEAM.rotation_euler = (0, -a, 0); key(BEAM, "rotation_euler", f=f)
        for sd, e_ in PAN.items(): e_.location = BEAM.location + V(sd * 1.17 * math.cos(a), 0, sd * 1.17 * math.sin(a) - .05); key(e_, "location", f=f)
    fall(SB[1], T, n == "scale", 23.70, .13, .55, f, .13)
    for q, a in LQ + SGN + BR: dh(q, T < a, f)
    for q, a in WQ: dh(q, T < a, f)
    CF.location.z = -((T * 1.1) % 8); RN.location.z = -((T * 3.4) % 5.6); key(CF, "location", f=f); key(RN, "location", f=f)
    FLSH.energy = 1500 * sum(math.exp(-((T - a) / .035) ** 2) for a in (31.5, 31.93, 32.3, 32.75)); key(FLSH, "energy", f=f)
    tv = {"ad": "r22_tv_car", "tvnag": "r22_tv_nag", "watch": "r22_tv_nag"}.get(n, "r22_tv_logo"); tv = tv if tv in HM["tv_screens"] else "r22_tv_logo"
    for k, q in HM["tv_screens"].items(): dh(q, k != tv, f)
    if n in ("ad", "tvnag", "watch", "sofa", "phone"):
        for i, (r, P_) in enumerate(SIT):
            a = wave(i, 5.0); rest = ((.14, -.30, .62), (-.14, -.30, .62))
            if n == "phone" and i == 0: pose(P_, (.14, -.30, .62), UP, f)
            elif n == "sofa" and i == 1: pose(P_, (.05 + .07 * a, -.29, 1.00), (-.05 - .07 * a, -.29, 1.00), f)     # mother claps
            elif n == "sofa" and i == 0: pose(P_, rest[0], lerp((-.22, -.40, 1.10), (-.24, -.24, 1.46), a), f)
            elif n == "watch" and i == 2: pose(P_, rest[0], (-.12, -.46, .98 + .03 * a), f)
            else: pose(P_, *rest, f)
    dh(PSC, n != "phone" or T >= 48.42, f); dh(PSC2, n != "phone" or T < 48.42, f)


def _top(o):
    while o.parent: o = o.parent
    return o


starts = [(n, int(round(c * FPS)) + 1) for n, c in SHOTS]
HEAVY = [(o, _top(o), [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []) for o in bpy.data.objects if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE" and o.parent_type != "BONE"]
WHO = {HO[1]: {"hook", "main", "epi"}, WI[1]: {"hook", "main", "winner"}}
for n, f in starts:
    sc.frame_set(f); cp = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cp).length; o.hide_render = dd > 40 or (top in WHO and n not in WHO[top]); o.keyframe_insert("hide_render", frame=f)
        for m in subs: m.show_render = dd < 8; m.keyframe_insert("show_render", frame=f)
ZX = {"stage": 0, "house": 300, "week": 600, "scale": 1000, "home": 2000, "desk": 3000, "langs": 4000, "wall": 4500, "flats": 6000, "cta": 7000, "where": 8000}; ZOF = dict(house="house", weekend="week", scale="scale", ad="home", tvnag="home", watch="home", sofa="home", phone="home", report="desk", langs="langs", wall="wall", flats="flats", cta="cta", where="where"); GR = {o: g for obs, g in GROUP for o in obs}; HV = {o for o, _, _ in HEAVY}; sc.frame_set(1)
for o in bpy.data.objects:
    if o.type in ("EMPTY", "ARMATURE") or o in HV or o is cam: continue
    z = min(ZX, key=lambda k: abs(ZX[k] - o.matrix_world.translation.x))
    for n, f in starts:
        on = n in GR[o] if o in GR else ZOF.get(n, "stage") == z
        if o in DYN:
            if not on: o.hide_render = True; o.keyframe_insert("hide_render", frame=f)
        else: hide(o, not on, f)
cutf = {f - 1 for _, f in starts[1:]}


def fcurves():
    for ow in list(bpy.data.objects) + [o.data for o in bpy.data.objects if o.data is not None and o.data is not BM]:
        ad = getattr(ow, "animation_data", None)
        if ad and ad.action:
            for la in ad.action.layers:
                for sp in la.strips:
                    for cb in sp.channelbags: yield from cb.fcurves


for fc in fcurves():
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cutf or "render" in fc.data_path else "LINEAR"
print("baked in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12; which = args[0] if args else "mid"; S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
if which == "carad":                             # the picture on the family's TV: this same car, as an ad
    S.render_settings(1600, 900, samples=24, fast=True, motion_blur=False); sc.frame_set(int(34.6 * FPS)); c2 = S.camera("c2", lens=34, loc=(1.0, -7.6, 1.5), look=(0, .5, 2.05)); sc.camera = c2; sc.render.filepath = os.path.join(os.environ["OUTDIR"], "carad.png"); bpy.ops.render.render(write_still=True); sys.exit()
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "bigg22"); os.makedirs(OUT, exist_ok=True); sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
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
