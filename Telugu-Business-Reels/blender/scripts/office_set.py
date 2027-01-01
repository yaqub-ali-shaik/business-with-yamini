"""Sets for the careers reels. office(): 3-desk tech office (main desk at origin, person sits at +Y .80 facing -Y).
study(): student's desk at home. campus(): college lawn + building. conveyor(): warehouse belt with boxes. amazon_logo(): the real mark in 3D."""
import bpy, math, os, random
from mathutils import Vector
import scene as S, street
import bank_set as BS
from auto import mat_simple, rounded_box, cylinder, tube
from props import img_mat, quad, UI
from auction import light
TOP = BS.TOP
LOGO = os.path.join(S.ROOT, "assets", "photos", "careers", "logo_a.svg")


def link(o): bpy.context.scene.collection.objects.link(o); return o
def root_(n, loc): r = link(bpy.data.objects.new(n, None)); r.location = loc; return r


def amazon_logo(width, loc, rot, parent=None, letters=(0.95, 0.95, 0.95), emit=0.6, depth=0.03):
    """Real Amazon mark, extruded. width in metres; loc = centre."""
    import addon_utils
    addon_utils.enable("io_curve_svg"); before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=LOGO)
    obs = [o for o in bpy.data.objects if o not in before]
    r = link(bpy.data.objects.new("azlogo", None)); r.parent = parent; r.location = loc; r.rotation_euler = rot
    pts = [Vector(p.co[:3]) if hasattr(p, "co") else None for o in obs for sp in o.data.splines for p in (sp.bezier_points if sp.type == "BEZIER" else sp.points)]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts); y0, y1 = min(p.y for p in pts), max(p.y for p in pts); k = width / (x1 - x0)
    wh = mat_simple("az_let%.1f" % letters[0], letters, rough=0.35, emit=letters if emit else None, emit_strength=emit); og = mat_simple("az_smile", (1.0, 0.32, 0.0), rough=0.35, emit=(1.0, 0.32, 0.0), emit_strength=emit)
    for o in obs:
        for c in list(o.users_collection): c.objects.unlink(o)
        link(o); o.data.dimensions = "2D"; o.data.fill_mode = "BOTH"; o.data.extrude = depth / 2 / k; o.data.materials.clear()
        ym = max((p.co.y for sp in o.data.splines for p in (sp.bezier_points if sp.type == "BEZIER" else sp.points)))
        o.data.materials.append(og if (o.name.startswith("path8") or o.name.startswith("path10")) else wh)
        o.parent = r; o.scale = (k, k, k); o.location = (-(x0 + x1) / 2 * k, -(y0 + y1) / 2 * k, 0)
    return r


def monitor(parent, loc, rz, png, name="omon", emit=0.9):
    r = link(bpy.data.objects.new(name, None)); r.parent = parent; r.location = loc; r.rotation_euler = (0, 0, rz)
    blk = mat_simple("mon_black", (0.015, 0.015, 0.018), rough=0.35)
    rounded_box(name + ".b", (0.60, 0.025, 0.38), 0.008, [blk], r, loc=(0, 0, 0.33)); cylinder(name + ".n", 0.018, 0.16, [blk], r, loc=(0, -0.012, 0.08)); rounded_box(name + ".f", (0.22, 0.16, 0.012), 0.004, [blk], r, loc=(0, 0, 0.006))
    quad(name + ".s", 0.575, 0.359, img_mat("scr_" + os.path.basename(png), png, rough=0.2, emit=emit), r, (0, 0.0135, 0.33), (math.pi / 2, 0, math.pi)); return r


def laptop(name, png, parent=None, emit=1.0):
    """Screen faces +Y. Returns root, screen quad."""
    r = link(bpy.data.objects.new(name, None)); r.parent = parent; al = mat_simple("lap_alu", (0.55, 0.56, 0.58), rough=0.3, metal=0.8); blk = mat_simple("mon_black", (0.015, 0.015, 0.018), rough=0.35)
    rounded_box(name + ".base", (0.34, 0.235, 0.014), 0.006, [al], r, loc=(0, 0.118, 0.007)); rounded_box(name + ".pad", (0.12, 0.07, 0.001), 0.0004, [mat_simple("lap_pad", (0.42, 0.43, 0.45), rough=0.35, metal=0.5)], r, loc=(0, 0.19, 0.0146))
    BT = S.Batch(name + ".keys"); km = mat_simple("kbd_key", (0.03, 0.03, 0.035), rough=0.6)
    for y in range(5):
        for x in range(14): BT.add((0.019, 0.017, 0.002), km, (-0.143 + x * 0.022, 0.045 + y * 0.022, 0.0148))
    BT.build(r)
    lid = link(bpy.data.objects.new(name + ".lid", None)); lid.parent = r; lid.location = (0, 0.002, 0.014); lid.rotation_euler = (math.radians(18), 0, 0)
    rounded_box(name + ".l", (0.34, 0.008, 0.222), 0.004, [al], lid, loc=(0, -0.004, 0.111)); rounded_box(name + ".bz", (0.332, 0.002, 0.214), 0.0008, [blk], lid, loc=(0, 0.0005, 0.111))
    q = quad(name + ".s", 0.322, 0.201, img_mat("scr_" + os.path.basename(png), png, rough=0.15, emit=emit), lid, (0, 0.0022, 0.112), (math.pi / 2, 0, math.pi)); return r, lid, q


def plant(p, loc, s=1.0):
    leaf = mat_simple("bleaf", (0.05, 0.20, 0.05), rough=0.55); cylinder("opot", 0.17 * s, 0.4 * s, [mat_simple("opotm", (0.75, 0.75, 0.73), rough=0.5)], p, loc=(loc[0], loc[1], 0.2 * s), r2=0.21 * s)
    for k in range(16):
        a = k * 2.4; r = (0.08 + 0.09 * (k % 3)) * s; rounded_box("bleaf", (0.09 * s, 0.012, 0.6 * s), 0.005, [leaf], p, loc=(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), (0.66 + 0.06 * (k % 4)) * s), rot=(-0.4 * math.sin(a), 0.4 * math.cos(a), a))


def office(origin, wall, accent, sign=None, png=None, chair=(0.03, 0.03, 0.035), wood=(0.8, 0.72, 0.62), extra=True, name="off", window=True, mons=True):
    r = root_(name, (*origin, 0)); M = lambda n, c, **k: mat_simple(name + n, c, **k)
    def B(n, s, m, l): b = S.box(n, s, m, l); b.parent = r; return b
    wm, am, wh = M("w", wall, rough=0.8), M("a", accent, rough=0.6), M("wh", (0.82, 0.83, 0.85), rough=0.5)
    B("f", (10, 9, 0.05), S.pbr("square_tiles_03", scale=0.8, tint=(0.62, 0.64, 0.68), rough_mult=0.7), (0, -0.4, -0.025)); B("c", (10, 9, 0.05), wh, (0, -0.4, 3.02)); B("bk", (10, 0.1, 3), wm, (0, 3.6, 1.5)); B("fr", (10, 0.1, 3), wm, (0, -4.9, 1.5)); B("l", (0.1, 9, 3), am, (-5, -0.4, 1.5))
    if window:                                    # daylight glass wall on +X with a skyline photo outside
        sky = img_mat("skyline", os.path.join(S.ROOT, "assets", "photos", "careers", "hyd_aerial.jpg"), rough=0.9, emit=1.1); quad("sky", 13, 8.6, sky, r, (7.5, -0.4, 2.0), (math.pi / 2, 0, -math.pi / 2)); fr = M("mull", (0.06, 0.065, 0.07), rough=0.4)
        for y in range(-4, 5): B("mu", (0.06, 0.05, 3), fr, (5, y - 0.4, 1.5))
        B("mu", (0.06, 9, 0.06), fr, (5, -0.4, 0.05)); B("mu", (0.06, 9, 0.06), fr, (5, -0.4, 2.2))
        light(name + "win", "AREA", (4.7, -0.4, 1.7), 230, size=2.6, col=(0.86, 0.93, 1.0), look=(0, 0.4, 1.0), parent=None).location = (origin[0] + 4.7, origin[1] - 0.4, 1.7); S.aim(bpy.data.objects[name + "win"], (origin[0], origin[1] + 0.4, 1.0))
    else: B("rr", (0.1, 9, 3), am, (5, -0.4, 1.5))
    tb = mat_simple("bank_tube", (1, 1, 1), emit=(1.0, 0.98, 0.94), emit_strength=5.0)
    for x in (-2.6, 0, 2.6):
        for y in (-2.6, 0.2, 2.4): B("t", (1.3, 0.16, 0.02), tb, (x, y, 2.985))
    wd = S.pbr("fine_grained_wood", scale=0.7, tint=wood)
    for k, (x, y) in enumerate(((0, 0), (-0.92, 1.75), (0.92, 1.75)) if extra else ((0, 0),)):
        rounded_box("d", (1.6, 0.78, 0.04), 0.008, [wd], r, loc=(x, y, TOP - 0.02)); B("dp", (1.5, 0.03, 0.40), wh, (x, y - 0.28, 0.50))
        for sx in (-1, 1): B("dl", (0.04, 0.70, TOP - 0.04), wh, (x + sx * 0.76, y, (TOP - 0.04) / 2))
        BS.chair(f"{name[:3]}{k}.ch", (x, y + 0.88, 0), 0, chair, r)
        if mons and png:
            monitor(r, (x - 0.46, y + 0.0, TOP), 0.42, png, name=f"{name}m{k}"); rounded_box("kb", (0.38, 0.13, 0.016), 0.005, [mat_simple("mon_black", (0.015, 0.015, 0.018), rough=0.35)], r, loc=(x - 0.06, y + 0.20, TOP + 0.008))
            cylinder("mug", 0.04, 0.09, [M("mug", accent, rough=0.3)], r, loc=(x + 0.55, y + 0.05, TOP + 0.045))
    plant(r, (3.6, 3.0)); plant(r, (-4.2, 3.0))
    light(name + "a", "AREA", (0.0, -1.2, 2.9), 120, size=2.4, col=(1.0, 0.97, 0.92), parent=r); light(name + "b", "AREA", (0, 2.0, 2.9), 120, size=2.6, col=(1.0, 0.97, 0.92), parent=r)
    k = light(name + "k", "AREA", (-1.6, -1.9, 2.1), 60, size=1.2, col=(1.0, 0.93, 0.84), parent=r); S.aim(k, (0, 0.8, 1.1))
    if sign: street.text_obj(name + "sg", sign, 0.24, mat_simple("sg_w", (1, 1, 1), emit=(1, 1, 1), emit_strength=0.7), (0.42, 3.53, 2.0), (math.pi / 2, 0, 0), parent=r, extrude=0.012)
    return r


def study(origin):
    """Evening study corner. The student sits at +Y .80, faces -Y."""
    r = root_("study", (*origin, 0))
    def B(n, s, m, l): b = S.box(n, s, m, l); b.parent = r; return b
    w = mat_simple("st_wall", (0.42, 0.50, 0.52), rough=0.9); wd = S.pbr("fine_grained_wood", scale=0.6, tint=(0.85, 0.62, 0.42)); dk = mat_simple("st_dark", (0.10, 0.07, 0.05), rough=0.5)
    B("f", (6, 6, 0.05), S.pbr("fine_grained_wood", scale=0.6, tint=(0.6, 0.45, 0.34)), (0, 0, -0.025)); B("c", (6, 6, 0.05), mat_simple("ceiling", (0.7, 0.68, 0.64), rough=0.9), (0, 0, 2.92)); B("bk", (6, 0.1, 3), w, (0, 2.35, 1.5)); B("fr", (6, 0.1, 3), w, (0, -3, 1.5)); B("l", (0.1, 6, 3), w, (-2.4, 0, 1.5)); B("rr", (0.1, 6, 3), w, (2.4, 0, 1.5))
    rounded_box("sd", (1.5, 0.78, 0.04), 0.008, [wd], r, loc=(0, 0, TOP - 0.02))
    for x in (-0.70, 0.70):
        for y in (-0.34, 0.34): B("sl", (0.05, 0.05, TOP - 0.04), dk, (x, y, (TOP - 0.04) / 2))
    BS.chair("stu.ch", (0, 0.88, 0), 0, (0.14, 0.10, 0.07), r)
    # bookshelf + bed-side poster frame + curtain window behind him
    rn = random.Random(3); B("shb", (1.15, 0.24, 0.03), dk, (-1.0, 2.18, 1.50)); B("shb", (1.15, 0.24, 0.03), dk, (-1.0, 2.18, 1.92)); cols = ((0.5, 0.08, 0.06), (0.06, 0.16, 0.36), (0.72, 0.58, 0.30), (0.10, 0.28, 0.18), (0.75, 0.73, 0.68), (0.32, 0.12, 0.28))
    for z in (1.515, 1.935):
        x = -1.54
        while x < -0.52: h = rn.uniform(0.20, 0.30); t = rn.uniform(0.025, 0.05); B("bk", (t - 0.002, 0.17, h), mat_simple("book%d" % (k := rn.randrange(6)), cols[k], rough=0.7), (x + t / 2, 2.17, z + h / 2)); x += t
    nt = mat_simple("st_night", (0.02, 0.03, 0.07), emit=(0.015, 0.028, 0.075), emit_strength=0.8); wh = mat_simple("st_wh", (0.8, 0.8, 0.78), rough=0.5); B("win", (1.0, 0.03, 1.1), nt, (1.05, 2.29, 1.70))
    for a, b, c, d in ((1.10, 0.06, 1.05, 2.27), (1.10, 0.06, 1.05, 1.13)): B("wf", (a, 0.06, b), wh, (c, 2.27, d))
    for x in (0.52, 1.05, 1.58): B("wf", (0.05, 0.06, 1.14), wh, (x, 2.27, 1.70))
    # desk things: book stack, lamp, pens
    for k, (c, sz) in enumerate(((1, (0.24, 0.17, 0.035)), (0, (0.22, 0.16, 0.03)), (3, (0.20, 0.15, 0.028)))): b = rounded_box("bs", sz, 0.004, [mat_simple("book%d" % c, cols[c], rough=0.7)], r, loc=(0.58, -0.22, TOP + 0.018 + k * 0.033), rot=(0, 0, 0.1 * k))
    lm = mat_simple("lampm", (0.70, 0.35, 0.05), rough=0.35); cylinder("lb", 0.07, 0.02, [lm], r, loc=(-0.60, -0.18, TOP + 0.01)); tube("la", [(-0.60, -0.18, TOP + 0.02), (-0.60, -0.20, TOP + 0.28), (-0.50, -0.10, TOP + 0.44)], 0.008, [lm], r); cylinder("lh", 0.075, 0.09, [lm], r, loc=(-0.47, -0.07, TOP + 0.42), rot=(0.5, -0.5, 0), r2=0.03)
    light("st_lamp", "POINT", (-0.44, -0.05, TOP + 0.34), 11, size=0.1, col=(1.0, 0.78, 0.5), parent=r).data.shadow_soft_size = 0.05
    light("st_a", "AREA", (0.2, -0.8, 2.7), 70, size=2.0, col=(1.0, 0.88, 0.72), parent=r); light("st_b", "AREA", (-1.0, 1.6, 2.7), 45, size=1.6, col=(1.0, 0.86, 0.68), parent=r); k = light("st_k", "AREA", (-1.4, -1.0, 1.9), 40, size=1.0, col=(0.80, 0.90, 1.0), parent=r); S.aim(k, (0, 0.8, 1.1))
    return r


def campus(origin):
    r = root_("campus", (*origin, 0))
    def B(n, s, m, l): b = S.box(n, s, m, l); b.parent = r; return b
    br = S.pbr("rough_plaster_brick", scale=2.0, tint=(1.0, 0.72, 0.58)); wh = mat_simple("cp_wh", (0.82, 0.80, 0.74), rough=0.7); gl = mat_simple("cp_gl", (0.03, 0.06, 0.09), rough=0.08, metal=0.5)
    B("lawn", (90, 60, 0.04), mat_simple("cp_grass", (0.06, 0.15, 0.03), rough=1.0, bump=0.8, bump_scale=300), (0, 5, -0.03)); B("path", (6, 40, 0.02), S.pbr("concrete_pavement", scale=1.5), (0, 0, 0.0))
    BT = S.Batch("cpb"); BT.add((44, 9, 13), br, (0, 24, 6.5)); BT.add((45, 9.6, 0.5), wh, (0, 24, 13.2)); BT.add((10, 3, 0.5), wh, (0, 18.6, 4.4)); BT.add((10.4, 3.4, 1.3), wh, (0, 18.6, 5.2))
    for x in (-4.4, -1.6, 1.6, 4.4): BT.add((0.55, 0.55, 4.2), wh, (x, 17.5, 2.1))
    for k in range(4): BT.add((11 - k * 0.2, 0.5, 0.16), wh, (0, 16.2 + k * 0.5, 0.08 + k * 0.16))
    for fl in range(4):
        for x in range(-20, 21, 3):
            if fl > 1 or abs(x) > 5: BT.add((1.7, 0.1, 1.8), gl, (x, 19.47, 1.9 + fl * 3.1)); BT.add((2.0, 0.25, 0.14), wh, (x, 19.42, 0.9 + fl * 3.1))
    BT.build(r); street.text_obj("clg", "ENGINEERING COLLEGE", 0.85, mat_simple("cp_t", (0.05, 0.08, 0.2), rough=0.5), (0, 16.85, 5.2), (math.pi / 2, 0, 0), parent=r, width=9.4, extrude=0.03)
    tr = mat_simple("trunk", (0.12, 0.08, 0.05), rough=0.9); lf = mat_simple("cp_leaf", (0.045, 0.14, 0.03), rough=0.8, bump=1.0, bump_scale=12); rn = random.Random(5)
    for x, y in ((-8, 12), (8.5, 13), (-14, 9), (14, 8), (-5.5, 8), (6.0, 7.5)):
        cylinder("tr", 0.16, 3.0, [tr], r, loc=(x, y, 1.5), r2=0.10)
        for _ in range(22):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=rn.uniform(0.6, 1.0)); o = bpy.context.object; o.data.materials.append(lf); o.parent = r; o.location = (x + rn.gauss(0, 0.8), y + rn.gauss(0, 0.8), 3.8 + rn.gauss(0, 0.6)); o.rotation_euler = (rn.random() * 3, rn.random() * 3, 0)
            [setattr(v, "co", v.co * rn.uniform(0.86, 1.14)) for v in o.data.vertices]; o.scale = (0.75, 0.75, 0.65)
    return r


def cap(name):
    """graduation cap; origin at the board centre"""
    r = link(bpy.data.objects.new(name, None)); k = mat_simple("cap_blk", (0.012, 0.012, 0.018), rough=0.7); g = mat_simple("cap_gold", (0.85, 0.50, 0.06), rough=0.5)
    rounded_box(name + ".b", (0.25, 0.25, 0.009), 0.002, [k], r); cylinder(name + ".s", 0.088, 0.065, [k], r, loc=(0, 0, -0.035), r2=0.080); cylinder(name + ".k", 0.012, 0.008, [g], r, loc=(0, 0, 0.007)); tube(name + ".t", [(0, 0, 0.009), (0.09, -0.06, 0.009), (0.128, -0.09, 0.0), (0.130, -0.092, -0.06)], 0.0025, [g], r); cylinder(name + ".e", 0.007, 0.05, [g], r, loc=(0.130, -0.092, -0.08)); return r


BELT_Z = 0.80
def conveyor(origin):
    """Belt along X. boxes are returned; move them in x."""
    r = root_("conv", (*origin, 0)); rn = random.Random(2)
    def B(n, s, m, l): b = S.box(n, s, m, l); b.parent = r; return b
    B("f", (60, 40, 0.05), mat_simple("wh_fl", (0.30, 0.31, 0.33), rough=0.35), (0, 8, -0.025)); B("bk", (60, 0.2, 12), mat_simple("wh_wall", (0.30, 0.34, 0.40), rough=0.8), (0, 22, 6)); B("ce", (60, 40, 0.1), mat_simple("wh_ce", (0.12, 0.13, 0.15), rough=0.9), (0, 8, 9))
    st = mat_simple("cv_st", (0.09, 0.16, 0.30), rough=0.4, metal=0.4); blk = mat_simple("cv_b", (0.03, 0.03, 0.035), rough=0.7); B("belt", (30, 0.62, 0.05), blk, (0, 0, BELT_Z - 0.025))
    for y in (-0.36, 0.36): B("rail", (30, 0.07, 0.16), st, (0, y, BELT_Z - 0.02))
    for x in range(-14, 15, 2):
        for y in (-0.33, 0.33): B("leg", (0.07, 0.07, BELT_Z - 0.1), st, (x, y, (BELT_Z - 0.1) / 2))
    BT = S.Batch("racks"); up = mat_simple("rk_o", (0.75, 0.22, 0.02), rough=0.5); sh = mat_simple("rk_s", (0.35, 0.37, 0.40), rough=0.5); cd = [mat_simple(f"cdb{k}", c, rough=0.85) for k, c in enumerate(((0.42, 0.26, 0.13), (0.50, 0.32, 0.17), (0.36, 0.22, 0.11)))]
    for y in (4.0, 9.0, 14.0):
        for x in range(-14, 15, 2):
            BT.add((0.09, 0.09, 6), up, (x, y, 3)); BT.add((0.09, 0.09, 6), up, (x, y + 1.1, 3))
            for z in (0.3, 1.7, 3.1, 4.5):
                BT.add((2, 1.15, 0.07), sh, (x + 1, y + 0.55, z)); xx = x + 0.15
                while xx < x + 1.6: w = rn.uniform(0.3, 0.55); h = rn.uniform(0.3, 0.95); BT.add((w - 0.03, 0.8, h), rn.choice(cd), (xx + w / 2, y + 0.5, z + h / 2 + 0.035)); xx += w
    BT.build(r); tb = mat_simple("bank_tube", (1, 1, 1), emit=(1.0, 0.98, 0.94), emit_strength=5.0)
    for x in range(-12, 13, 4):
        for y in (1.5, 6.8, 12): B("t", (2.4, 0.2, 0.04), tb, (x, y, 7.2))
    light("cv_a", "AREA", (0.0, -1.6, 3.4), 230, size=2.6, col=(1.0, 0.95, 0.88), look=None, parent=r); light("cv_b", "AREA", (0, 3.0, 6.5), 500, size=5, col=(0.92, 0.96, 1.0), parent=r); light("cv_c", "AREA", (0, 8.0, 6.8), 600, size=7, col=(0.92, 0.96, 1.0), parent=r)
    cb = mat_simple("cbox", (0.43, 0.215, 0.080), rough=0.8); tp = mat_simple("ctape", (0.015, 0.07, 0.14), rough=0.35); bx = []
    for i in range(16):
        w, d, h = ((0.46, 0.36, 0.268), (0.36, 0.30, 0.21), (0.52, 0.38, 0.303))[i % 3]; o = link(bpy.data.objects.new(f"bx{i}", None)); o.parent = r
        S.box(f"bx{i}.b", (w, d, h), cb, (0, 0, h / 2), bevel=0.004).parent = o; quad(f"bx{i}.f", w * 0.985, h * 0.97, img_mat("azbox", os.path.join(UI, "c01_box2.png"), rough=0.8), o, (0, -d / 2 - 0.0012, h / 2), (math.pi / 2, 0, 0)); S.box(f"bx{i}.t", (w + 0.002, 0.06, 0.001), tp, (0, 0, h + 0.0008)).parent = o; S.box(f"bx{i}.t2", (0.001, 0.06, h * 0.35), tp, (w / 2 + 0.0008, 0, h * 0.825)).parent = o
        o.rotation_euler = (0, 0, rn.uniform(-0.10, 0.10)); bx.append(o)
    return r, bx
