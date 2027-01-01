"""Parts for the Cado ad: people, car, tow truck, flowers, tools, water, phone. Used by reel_cado.py only."""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, home, people, cricket, auction as AU, quality as Q
from auto import mat_simple, cylinder, rounded_box, smooth_tube, wheel
from props import img_mat, quad, UI, phone as _phone
from props_zm import lathe
from mathutils import Vector, Matrix
V = lambda *a: Vector(a); FACE = (math.pi / 2, 0, 0); R = lambda n: os.path.join(UI, "cado_" + n + ".png"); D2R = math.radians
def link(o): bpy.context.scene.collection.objects.link(o); return o
def ss(a, b, t): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u if isinstance(a, (int, float)) else tuple(x + (y - x) * u for x, y in zip(a, b))
def empty(n, loc=(0, 0, 0), parent=None, rz=0.0): e = link(bpy.data.objects.new(n, None)); e.location = loc; e.parent = parent; e.rotation_euler = (0, 0, rz); return e
def pa(o, p): o.parent = p; return o
def area(loc, look, energy, size=1.2, col=(1, .95, .88)): return AU.light("k", "AREA", loc, energy, size=size, col=col, look=V(*look))
WHITE = mat_simple("c_white", (.82, .82, .80), rough=.5); BLK = mat_simple("c_blk", (.03, .03, .035), rough=.4); STEEL = mat_simple("c_steel", (.62, .63, .65), rough=.3, metal=.85); BLUE = mat_simple("c_brand", S.srgb((.10, .10, .105)), rough=.32, coat=.4)
TEAK = mat_simple("c_teak", (.26, .13, .06), rough=.45, coat=.3); GOLD = mat_simple("c_gold", (.72, .48, .14), rough=.25, metal=.9); RED = mat_simple("c_red", (.62, .04, .04), rough=.4, coat=.3); GREEN = mat_simple("c_leaf", (.05, .20, .05), rough=.6)
WARM = mat_simple("c_bulb", (1, .8, .5), emit=(1, .66, .30), emit_strength=9)
def paint(name, rgb, rough=.85): return mat_simple(name, S.srgb(rgb), rough=rough, bump=.06, bump_scale=120)

# ---------------- people ----------------
SK = ("indian_male_young/indian_male_young.mhmat", "indian_male_mid/indian_male_mid.mhmat", "indian_male_clean/indian_male_clean.mhmat"); HR = ("short02_black/short02_black.mhclo", "short01_black/short01_black.mhclo", "short04_black/short04_black.mhclo")
CAS = lambda k, sh=6: [f"male_casualsuit0{k}/male_casualsuit0{k}.mhclo", f"shoes0{sh}/shoes0{sh}.mhclo"]
SMILE = {"mouth-corner-puller": .62, "mouth-parling": .12, "eye-left-slit": .2, "eye-right-slit": .2}; CALM = {"mouth-corner-puller": .28}; SAD = {"mouth-corner-puller": -.55, "eyebrows-left-inner-up": .7, "eyebrows-right-inner-up": .7}; IN_ = {"asian": .22, "caucasian": .60, "african": .18}
FEM = dict(gender=0.0, age=.50, weight=.42, skin="indian_female_young/indian_female_young.mhmat", hair="long01_black/long01_black.mhclo", clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])
def retex(rig, key, png):
    for o in [c for c in bpy.data.objects if c.parent == rig and key in c.name.lower()]:
        for m in o.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower(): nd.image = bpy.data.images.load(png, check_existing=True)
def spec(name, sp): return {"name": name, "eyebrows": "eyebrow009/eyebrow009.mhclo", "weight": .48, "race": IN_, "face": SMILE, **sp}
def dress(rig, wear):
    if wear == "cado": cricket.apply_kit(rig, "cado"); retex(rig, "female_casualsuit", R("ftee01"))
    elif wear in ("bride", "maroon"): retex(rig, "elegantsuit", R(wear))
    elif wear == "coral": retex(rig, "female_casualsuit", R("fcoral"))
def keep():
    for m in bpy.data.materials: m.use_fake_user = True
def stand(name, at, rz=0.0, wear="cado", **sp):
    """Standing person at (x, y[, z]); rz 0 looks toward -Y. Returns dict rig/root/L/R."""
    keep(); rig, root, T = AU.stand_person(spec(name, sp)); dress(rig, wear); root.location = (at[0], at[1], at[2] if len(at) > 2 else 0); root.rotation_euler = (0, 0, rz); bpy.context.view_layer.update(); return dict(rig=rig, root=root, L=T["L"], R=T["R"], pL=T["poleL"], pR=T["poleR"], eL=(.21, .02, .8), eR=(-.21, .02, .8))
def sit(name, at, rz=math.pi, seat_z=.45, wear="cado", **sp):
    keep(); _, rig = people.make_person(spec(name, sp)); dress(rig, wear); T = home.seat(rig, at, facing=rz, seat_z=seat_z); bpy.context.view_layer.update(); return dict(rig=rig, root=T["root"], L=T["L"], R=T["R"])
MAN = [dict(age=.42, skin=SK[0], hair=HR[1], clothes=CAS(6)), dict(age=.62, weight=.55, skin=SK[1], hair=HR[2], clothes=CAS(6), moustache={"count": 5000}), dict(age=.48, skin=SK[2], hair=HR[0], clothes=CAS(6))]
def hand(P, s, w): P[s].location = P["root"].matrix_world.inverted() @ V(*w)          # world point -> hand target
def turn(P, x=0, z=0, y=0):                                                            # head: x = nod down, z = turn
    for b, k in (("neck02", .4), ("head", .6)): p = P["rig"].pose.bones[b]; p.rotation_mode = "XYZ"; p.rotation_euler = (D2R(x * k), D2R(z * k), D2R(y * k))
def lean(P, a):
    for b in ("spine03", "spine02"): p = P["rig"].pose.bones[b]; p.rotation_mode = "XYZ"; p.rotation_euler = (D2R(a / 2), 0, 0)
def hold(P, s, o, loc=(0, .09, 0), rot=(0, 0, 0)):                                      # object rides on the wrist bone; loc along the hand
    b = P["rig"].pose.bones["wrist." + s]; bpy.context.view_layer.update(); m = P["rig"].matrix_world @ b.matrix; o.parent = P["rig"]; o.parent_type = "BONE"; o.parent_bone = "wrist." + s; bpy.context.view_layer.update()
    from mathutils import Euler
    o.matrix_world = m @ Matrix.Translation(V(*loc)) @ Euler(rot).to_matrix().to_4x4(); return o
def on_head(P, o): bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = P["rig"]; o.parent_type = "BONE"; o.parent_bone = "head"; bpy.context.view_layer.update(); o.matrix_world = m
def headpos(P): b = P["rig"].pose.bones["head"]; bpy.context.view_layer.update(); return P["rig"].matrix_world @ ((b.head + b.tail) / 2)
def hardhat(P, col=(.86, .62, .05)):
    c = headpos(P); e = empty("hh", c + V(0, 0, .018), None, P["root"].rotation_euler.z); m = mat_simple(f"hat{col}", col, rough=.25, coat=.6)
    lathe("hat", [(.150, .0), (.152, .012), (.138, .016), (.134, .05), (.118, .095), (.08, .128), (.03, .142), (.0, .144)], [m], e, (0, .01, .0)); rounded_box("brim", (.20, .09, .012), .005, [m], e, loc=(0, -.155, .004)); on_head(P, e)

# ---------------- many small things in one mesh ----------------
def balls(name, pts, mat, parent=None, sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); bv = [v.co.copy() for v in bm.verts]; bf = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); vs, fs = [], []
    for p, r in pts: b = len(vs); vs += [tuple(V(*p) + c * r) for c in bv]; fs += [[b + i for i in f] for f in bf]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.update(); o = link(bpy.data.objects.new(name, me)); o.parent = parent; o.visible_shadow = mat is not WARM; return o
def swag(a, b, sagz, n, r, rnd): return [((lerp(a[0], b[0], k / n) + rnd.gauss(0, r * .25), lerp(a[1], b[1], k / n) + rnd.gauss(0, r * .25), lerp(a[2], b[2], k / n) - sagz * 4 * (k / n) * (1 - k / n)), r * rnd.uniform(.85, 1.15)) for k in range(n + 1)]
MARI = mat_simple("mari_o", (.95, .30, .01), rough=.8, bump=.8, bump_scale=60); MARY = mat_simple("mari_y", (.98, .62, .03), rough=.8, bump=.8, bump_scale=60); ROSE = mat_simple("rose", (.70, .02, .05), rough=.7, bump=.5, bump_scale=60); JAS = mat_simple("jasmin", (.92, .90, .82), rough=.7)
def mandap(o=(0, 0, 0), bare=False):
    e = empty("mandap", o); rnd = random.Random(4); S.box("md_st", (4.2, 3.2, .22), RED, (0, 0, .11)).parent = e; S.box("md_s2", (4.24, 3.24, .05), GOLD, (0, 0, .2)).parent = e; O, Y, J_ = [], [], []
    for x in (-1.7, 1.7):
        for y in (-1.2, 1.2):
            lathe("md_p", [(.11, 0), (.12, .08), (.07, .14), (.065, 2.3), (.10, 2.36), (.11, 2.46), (0, 2.46)], [GOLD], e, (x, y, .22))
            for k in range(46): a = k * .55; (O if k % 2 else Y).append(((x + .095 * math.cos(a), y + .095 * math.sin(a), .5 + k * .045), .042))
    if bare: O, Y = [], []
    for s, zz in ((1, 2.62), (-1, 2.62)): S.box("md_b", (3.7, .12, .12), GOLD, (0, s * 1.2, zz)).parent = e; S.box("md_b", (.12, 2.5, .12), GOLD, (s * 1.7, 0, zz)).parent = e
    for k in range(0 if bare else 5): O += swag((-1.7 + k * .68, -1.27, 2.62), (-1.02 + k * .68, -1.27, 2.62), .24, 18, .036, rnd); Y += swag((-1.7 + k * .68, -1.29, 2.66), (-1.02 + k * .68, -1.29, 2.66), .13, 18, .032, rnd)
    for k in range(0 if bare else 6): x = -1.7 + k * .68; J_ += [((x, -1.28, 2.55 - j * .055), .026) for j in range(9)]; O.append(((x, -1.28, 2.03), .05))
    B = [((rnd.uniform(-1.6, 1.6), 1.16 + rnd.uniform(-.03, .05), rnd.uniform(.3, 2.55)), rnd.uniform(.038, .062)) for _ in range(3000)]; bare or [balls(n, b, m, e) for n, b, m in (("f_o", O, MARI), ("f_y", Y, MARY), ("f_j", J_, JAS), ("fw1", B[:1300], ROSE), ("fw2", B[1300:2200], MARY), ("fw3", B[2200:], JAS))]
    S.box("md_bk", (3.4, .05, 2.4), paint("cloth", (.80, .74, .62)) if bare else RED, (0, 1.22, 1.42)).parent = e; r = lathe("md_roof", [(2.45, 0), (1.9, .18), (1.2, .5), (.5, .95), (.12, 1.2), (.0, 1.35)], [RED], e, (0, 0, 2.66), 4); r.rotation_euler = (0, 0, math.pi / 4); r.scale = (1.0, .78, .75); lathe("md_k", [(0, 0), (.10, .05), (.12, .13), (.05, .2), (.03, .28), (0, .34)], [GOLD], e, (0, 0, 3.6)); return e
def lights_net(x0, x1, y, z, n, sag=.35, rows=3, dy=1.4): balls("fairy", [p for r in range(rows) for p in swag((x0, y + r * dy, z), (x1, y + r * dy, z), sag + .1 * r, n, .022, random.Random(r))], WARM)
def diya(p): lathe("diya", [(0, 0), (.05, .004), (.085, .035), (.078, .036), (.04, .02), (0, .018)], [mat_simple("clay", (.42, .13, .05), rough=.7)], None, p, 32); balls("fl", [((p[0], p[1] - .05, p[2] + .06 + k * .012), .016 - k * .003) for k in range(4)], mat_simple("flame", (1, .6, .2), emit=(1, .5, .12), emit_strength=22))
def bride(name, at, rz):
    P = stand(name, at, rz, "bride", **{**FEM, "hair": "braid01_black/braid01_black.mhclo", "clothes": ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes02/shoes02.mhclo"]}); r = P["root"]; silk = mat_simple("silk", (.50, .02, .04), rough=.38, bump=.12, bump_scale=300)
    sk = lathe("saree", [(.25, .02), (.245, .3), (.235, .6), (.215, .82), (.175, 1.0), (.165, 1.06)], [silk], r, (0, .01, 0), 64); sk.scale = (1, .82, 1); b = lathe("sborder", [(.256, .02), (.254, .13), (.25, .14)], [GOLD], r, (0, .01, 0), 64); b.scale = (1, .82, 1)
    for v in sk.data.vertices: a = math.atan2(v.co.y, v.co.x); k = 1 + .035 * math.sin(a * 17) * max(0, 1 - v.co.z / 1.1); v.co.x *= k; v.co.y *= k
    pts = [(-.16, -.14, 1.02), (-.08, -.175, 1.12), (.03, -.18, 1.24), (.11, -.125, 1.36), (.135, -.02, 1.435), (.13, .10, 1.36), (.12, .17, 1.15), (.12, .20, .85)]; vs = [(p[0] + s * .07 * (.8 if 0 < i < 7 else 1.1), p[1], p[2] + s * -.035) for i, p in enumerate(pts) for s in (-1, 1)]; me = bpy.data.meshes.new("pallu"); me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]); me.materials.append(GOLD); o = pa(link(bpy.data.objects.new("pallu", me)), r); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; o.modifiers.new("t", "SOLIDIFY").thickness = .006
    garland(P); return P
def garland(P): rnd = random.Random(2); balls("gar", [((.135 * math.cos(a) * (1 if math.sin(a) > 0 else 1.0), -.02 - .155 * ss(.1, .9, .5 - .5 * math.sin(a)), 1.26 + .22 * math.sin(a)), .030) for a in [k * 2 * math.pi / 44 for k in range(44)]], MARI, P["root"]); return P

# ---------------- car, truck ----------------
ST = [(-1.90, .40, .74, .80, .64, .52), (-1.84, .28, .93, 1.00, .77, .60), (-1.66, .24, .96, 1.33, .82, .57), (-1.40, .22, .96, 1.47, .84, .59), (-.60, .20, .94, 1.52, .85, .61), (.05, .20, .92, 1.49, .85, .61), (.42, .20, .91, 1.36, .85, .60), (.98, .20, .90, .97, .84, .66), (1.45, .22, .84, .90, .81, .62), (1.78, .28, .70, .77, .74, .56), (1.90, .38, .56, .62, .64, .50)]
def car(name="car", col=(.80, .81, .83), dirt=0.0):
    """Hatchback, 3.8 m, nose toward +X. Returns root and the dirt node: inputs Dirt 0..1 and Wipe x (clean where local x < Wipe)."""
    e = empty(name); m = bpy.data.materials.new(name + "_p"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .04
    tc = N.new("ShaderNodeTexCoord"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 9; ns.inputs["Roughness"].default_value = .72; L.new(tc.outputs["Object"], ns.inputs["Vector"]); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    def math_(op, a, c): n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = op != "SUBTRACT"; [L.new(v, n.inputs[i]) if hasattr(v, "node") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((a, c))]; return n
    low = N.new("ShaderNodeMapRange"); low.inputs[1].default_value = 1.25; low.inputs[2].default_value = .3; low.inputs[3].default_value = .36; low.inputs[4].default_value = 1.0; L.new(sx.outputs["Z"], low.inputs[0]); th = N.new("ShaderNodeMapRange"); th.inputs[1].default_value = .40; th.inputs[2].default_value = .58; L.new(ns.outputs[0], th.inputs[0]); d1 = math_("ADD", math_("MULTIPLY", low.outputs[0], th.outputs[0]).outputs[0], .18)
    wipe = math_("SUBTRACT", sx.outputs["X"], -9.0); wm = math_("MULTIPLY", wipe.outputs[0], 7.0); amt = math_("MULTIPLY", d1.outputs[0], dirt); fac = math_("MULTIPLY", amt.outputs[0], wm.outputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["A"].default_value = (*col, 1); mx.inputs["B"].default_value = (.20, .115, .055, 1); L.new(fac.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs["Result"], b.inputs["Base Color"]); rg = N.new("ShaderNodeMapRange"); rg.inputs[3].default_value = .22; rg.inputs[4].default_value = .95; L.new(fac.outputs[0], rg.inputs[0]); L.new(rg.outputs[0], b.inputs["Roughness"]); ct = N.new("ShaderNodeMapRange"); ct.inputs[3].default_value = 1; ct.inputs[4].default_value = 0; L.new(fac.outputs[0], ct.inputs[0]); L.new(ct.outputs[0], b.inputs["Coat Weight"])
    glass = mat_simple("car_glass", (.012, .016, .02), rough=.04, coat=1); vs, fs, mi = [], [], []; n = 14
    for x, zl, zb, zt, wb, wt in ST:
        h = [(0, zl), (.8 * wb, zl), (wb * .985, zl + .10), (wb * 1.0, (zl + zb) / 2 + .03), (wb * .965, zb), (wt, zt - .035), (wt * .62, zt), (0, zt + .015)]; vs += [(x, y, z) for y, z in h] + [(x, -y, z) for y, z in h[-2:0:-1]]
    for i in range(len(ST) - 1):
        for j in range(n):
            a = i * n + j; c = i * n + (j + 1) % n; fs.append((a, c, c + n, a + n)); k = j if j < 7 else 13 - j; x = (ST[i][0] + ST[i + 1][0]) / 2; mi.append(1 if (k == 4 and -1.6 < x < .7) or (k in (5, 6) and (.05 < x < .98 or -1.80 < x < -1.5)) else 0)
    fs += [tuple(range(n)), tuple(reversed(range((len(ST) - 1) * n, len(ST) * n)))]; mi += [0, 0]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.materials.append(glass); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); cl = bm.edges.layers.float.new("crease_edge")
    for ed in bm.edges:
        ms = {f.material_index for f in ed.link_faces}
        if len(ms) == 2: ed[cl] = .75
    bm.to_mesh(me); bm.free(); o = pa(link(bpy.data.objects.new(name + ".body", me)), e); sb = o.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 3
    for x in (-1.17, 1.20):
        c = cylinder("arch", .355, 2.4, [BLK], e, loc=(x, 0, .30), rot=(math.pi / 2, 0, 0), segs=48); c.hide_render = True; c.name = "cutter"; bo = o.modifiers.new("b", "BOOLEAN"); bo.object = c; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"; cylinder("liner", .35, 1.30, [BLK], e, loc=(x, 0, .30), rot=(math.pi / 2, 0, 0), segs=32)
        for y in (-.735, .735): wheel(name + ".w", e, (x, y, .30), r=.30, width=.19)
    lampm = mat_simple("car_lamp", (.9, .92, .95), rough=.05, coat=1, emit=(1, .97, .9), emit_strength=.6); tail = mat_simple("car_tail", (.5, .01, .01), rough=.1, coat=1, emit=(1, .03, .02), emit_strength=.5); trim = mat_simple("car_trim", (.02, .02, .022), rough=.5)
    for s in (-1, 1):
        for nm, loc, sc, mm in (("hl", (1.70, s * .60, .70), (.17, .13, .065), lampm), ("tl", (-1.79, s * .66, .92), (.07, .11, .14), tail), ("fog", (1.80, s * .55, .42), (.06, .07, .04), lampm)): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=loc); q = bpy.context.object; q.scale = sc; q.data.materials.append(mm); q.parent = e; bpy.ops.object.shade_smooth()
        rounded_box("mir", (.10, .17, .11), .03, [m], e, loc=(.52, s * .93, .98)); S.box("pil", (.055, .012, .50), trim, (-.52, s * .735, 1.20), rot=(s * .44, 0, 0)).parent = e
        for x in (-.95, .02): rounded_box("hnd", (.17, .03, .028), .01, [trim], e, loc=(x, s * .845, .80))
        for x in (-.50, .50): S.box("seam", (.008, .01, .50), trim, (x, s * .845, .60)).parent = e
        S.box("sill", (1.75, .03, .09), trim, (0, s * .80, .25)).parent = e
    rounded_box("grl", (.05, .74, .13), .02, [trim], e, loc=(1.865, 0, .44)); rounded_box("plate", (.02, .42, .10), .005, [WHITE], e, loc=(1.905, 0, .56)); rounded_box("plate2", (.02, .42, .10), .005, [WHITE], e, loc=(-1.905, 0, .62)); return e, (amt.inputs[1], wipe.inputs[1]), o
def surf(o, n, seed=1, zmin=.45):                 # random points on the finished surface
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); ev = o.evaluated_get(dg); me = ev.to_mesh(); r = random.Random(seed); P = [p for p in me.polygons if p.center.z > zmin]; w = [p.area for p in P]; out = [(p.center.copy(), p.normal.copy()) for p in r.choices(P, w, k=n)]; ev.to_mesh_clear(); return out
def truck():
    e = empty("truck"); y = mat_simple("trk", (.90, .42, .03), rough=.25, coat=.8); gl = mat_simple("car_glass", (.012, .016, .02), rough=.04, coat=1); rounded_box("cab", (1.55, 1.95, 1.35), .16, [y], e, loc=(2.3, 0, 1.18)); rounded_box("cab2", (1.30, 1.80, .75), .18, [y], e, loc=(2.18, 0, 2.02)); rounded_box("ws", (.10, 1.55, .58), .05, [gl], e, loc=(2.80, 0, 1.98), rot=(0, D2R(-9), 0)); [rounded_box("sw", (.78, .06, .50), .05, [gl], e, loc=(2.25, s * .885, 1.98)) for s in (-1, 1)]
    rounded_box("bmp", (.16, 2.0, .28), .05, [BLK], e, loc=(3.10, 0, .55)); [rounded_box("hl", (.05, .30, .16), .03, [mat_simple("car_lamp", (.9, .92, .95))], e, loc=(3.08, s * .74, .92)) for s in (-1, 1)]; S.box("ch", (5.6, .8, .18), BLK, (-.4, 0, .62)).parent = e; S.box("bed", (4.5, 2.1, .10), mat_simple("bed", (.35, .37, .40), rough=.45, metal=.7), (-.95, 0, .86)).parent = e; [S.box("rail", (4.5, .06, .16), y, (-.95, s * 1.05, .92)).__setattr__("parent", e) for s in (-1, 1)]
    for x, yy in ((2.35, .86), (2.35, -.86), (-1.6, .82), (-1.6, -.82), (-2.35, .82), (-2.35, -.82)): wheel("tw", e, (x, yy, .40), r=.40, width=.26)
    S.box("bar", (.22, 1.1, .10), BLK, (2.2, 0, 2.44)).parent = e; [cylinder("bc", .075, .12, [mat_simple("beacon", (1, .5, .05), emit=(1, .42, .02), emit_strength=9)], e, loc=(2.2, s * .38, 2.52)) for s in (-1, 1)]; S.box("sg", (1.5, .012, .48), BLUE, (2.3, -.982, 1.20)).parent = e; quad("tl", 1.36, .476, img_mat("sgn", R("sign"), rough=.4), e, (2.3, -.992, 1.20), FACE); return e

# ---------------- water, spray, tools, phone ----------------
WATER = mat_simple("wtr", (.80, .90, .96), rough=.05, coat=1, emit=(.7, .85, 1), emit_strength=.25, alpha=.55)
def jet(name, n, length, spread, mat, seed=1, r=.006):  # drops along +X, two copies long so it can loop
    rd = random.Random(seed); P = []
    for _ in range(n): u = rd.random(); s = spread * u; P.append(((u * length, rd.gauss(0, s * .4) , rd.gauss(0, s * .4)), r * (1 + 1.6 * u) * rd.uniform(.6, 1.3)))
    return balls(name, P, mat)
def toolbox(loc, parent=None): e = empty("tb", loc, parent); rounded_box("tb", (.42, .20, .19), .02, [BLUE], e, loc=(0, 0, .095)); rounded_box("tl", (.43, .21, .05), .015, [BLK], e, loc=(0, 0, .20)); smooth_tube("th", [(-.12, 0, .22), (-.11, 0, .29), (.11, 0, .29), (.12, 0, .22)], .012, [BLK], e); quad("tq", .30, .105, img_mat("sgn", R("sign"), rough=.4), e, (0, -.102, .10), FACE); return e
def openhand(P, s): people.curl_fingers(P["rig"], s, .10, .1)
def matte(): [setattr(l, "specular_factor", .0) for l in bpy.data.lights if l.type == "AREA"]
def scooter_fix(s):
    p, k, c = (bpy.data.materials[n] for n in ("scooter_paint", "scooter_black", "scooter_chrome"))
    rounded_box("lg", (.46, .11, .66), .05, [p], s, loc=(0, -.37, .62), rot=(D2R(-12), 0, 0)); rounded_box("fl", (.36, .62, .12), .04, [k], s, loc=(0, -.08, .30)); rounded_box("hc", (.34, .20, .15), .06, [p], s, loc=(0, -.50, 1.13)); rounded_box("fd", (.14, .44, .13), .06, [p], s, loc=(0, -.63, .42)); cylinder("st", .045, .40, [k], s, loc=(0, -.49, .95), rot=(D2R(-12), 0, 0))
    for x in (-.08, .08): smooth_tube("fk", [(x, -.52, .72), (x, -.58, .45), (x, -.62, .20)], .018, [c], s)
    for x in (-.30, .30): smooth_tube("mr", [(x * .8, -.48, 1.18), (x, -.47, 1.30), (x * 1.1, -.46, 1.36)], .007, [k], s); rounded_box("mm", (.11, .02, .08), .015, [k], s, loc=(x * 1.12, -.46, 1.40))
def spanner(): e = empty("sp"); rounded_box("s", (.022, .20, .008), .003, [STEEL], e, loc=(0, .02, 0)); [cylinder("sr", .024, .010, [STEEL], e, loc=(0, y, 0), segs=6) for y in (-.085, .13)]; return e
def driver(): e = empty("sd"); cylinder("g", .014, .09, [RED], e, rot=(math.pi / 2, 0, 0)); cylinder("s", .004, .13, [STEEL], e, loc=(0, .11, 0), rot=(math.pi / 2, 0, 0)); return e
def lit(name, png, e=1.3):
    m = img_mat(name, png, rough=1.0, emit=e); b = m.node_tree.nodes["Principled BSDF"]; [m.node_tree.links.remove(l) for l in list(b.inputs["Base Color"].links)]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; return m
def text(t, size, mat, loc, rot=FACE, ext=.03, parent=None): 
    c = bpy.data.curves.new("tx", "FONT"); c.body = t; c.size = size; c.extrude = ext; c.bevel_depth = ext * .15; c.align_x = "CENTER"; c.font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "NumHeavy.ttf"), check_existing=True); c.materials.append(mat); o = link(bpy.data.objects.new("tx", c)); o.location = loc; o.rotation_euler = rot; o.parent = parent; return o
