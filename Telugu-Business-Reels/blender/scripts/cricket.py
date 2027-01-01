"""Cricket kit for the IPL reels: floodlit stadium with crowd, pitch, stumps, LED boards, roof, light towers.

stadium(home="srh", night=True, crowd=0.9, seed=1) -> dict of useful points
Pitch runs along Y, centre at the origin. Ground is an ellipse (a=66 m in X, b=70 m in Y).
"""
import bpy, bmesh, math, os, random
import numpy as np
import scene as S
from auto import mat_simple

UI = os.path.join(S.ROOT, "assets", "ui")
LOGOS = __import__("bwy_paths").proj("Business with Yamini/Business with Yamini - YouTube/01-ipl-how-teams-earn/brand")
A, B = 66.0, 70.0                       # boundary ellipse
TEAM_COL = {"srh": (0.97, 0.42, 0.06), "kkr": (0.30, 0.13, 0.55), "rcb": (0.80, 0.07, 0.09), "csk": (0.98, 0.80, 0.08),
            "mi": (0.05, 0.32, 0.70)}


def _mesh(name, verts, faces, mats, mi=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    for m in mats:
        me.materials.append(m)
    if mi is not None:
        me.polygons.foreach_set("material_index", mi)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _ell(s, n):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([A * s * np.cos(t), B * s * np.sin(t)], 1)


def grass_mat(name="grass", dark=1.0, rough=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = math.pi / 6.0
    L.new(sep.outputs["Y"], mul.inputs[0])
    sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(mul.outputs[0], sn.inputs[0])
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.0; L.new(sn.outputs[0], gt.inputs[0])
    noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.9; L.new(tc.outputs["Object"], noi.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.035 * dark, 0.11 * dark, 0.025 * dark, 1); ramp.color_ramp.elements[1].color = (0.075 * dark, 0.20 * dark, 0.045 * dark, 1)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(gt.outputs[0], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.05 * dark, 0.145 * dark, 0.03 * dark, 1); mix.inputs["B"].default_value = (0.075 * dark, 0.20 * dark, 0.045 * dark, 1)
    mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.inputs["Factor"].default_value = 0.35
    L.new(mix.outputs["Result"], mix2.inputs["A"]); L.new(noi.outputs["Color"], ramp.inputs[0]); L.new(ramp.outputs[0], mix2.inputs["B"])
    L.new(mix2.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 900; L.new(tc.outputs["Object"], bn.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; L.new(bn.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def attr_mat(name, attr="col", rough=0.7, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    at = N.new("ShaderNodeAttribute"); at.attribute_name = attr; at.attribute_type = "GEOMETRY"
    L.new(at.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        L.new(at.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def img_emit_mat(name, path, strength=2.0, repeat=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
    if repeat:
        uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (repeat, 1, 1)
        L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0])
    L.new(t.outputs["Color"], b.inputs["Base Color"]); L.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength; b.inputs["Roughness"].default_value = 0.3
    return m


def led_strip(home):
    """LED board texture (drawn by make_cricket_ui.py with normal Python, since Blender has no PIL)."""
    out = os.path.join(UI, f"led_{home}.png")
    if not os.path.exists(out):
        import subprocess
        subprocess.run([__import__("bwy_paths").PY, os.path.join(os.path.dirname(__file__), "make_cricket_ui.py"), home], check=True)
    return out


FLOOD = 2.6e4


def night_sky(top=(0.010, 0.014, 0.030), horizon=(0.030, 0.032, 0.045), strength=1.0):
    """Plain night sky (no trees or hills): a soft gradient from the horizon up."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("night"); sc.world = w
    nt = w.node_tree; N = nt.nodes; L = nt.links
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (*horizon, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*top, 1)
    L.new(sep.outputs["Z"], ramp.inputs[0]); L.new(ramp.outputs[0], N["Background"].inputs[0])
    N["Background"].inputs[1].default_value = strength
    return w


def stadium(home="srh", night=True, crowd=0.9, seed=1, tiers=((0, 20), (23, 44)), wet=False):
    rnd = np.random.default_rng(seed)
    P = {}
    # ---- ground ----
    n = 256
    e = _ell(1.08, n)
    verts = [(0, 0, 0)] + [(x, y, 0) for x, y in e]
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    _mesh("ground", verts, faces, [grass_mat(rough=0.65 if wet else 0.85, dark=0.8 if wet else 1.0)])
    # pitch, creases, stumps
    mud = S.pbr("brown_mud_dry", scale=0.35, tint=(1.0, 0.9, 0.72), rough_mult=1.6, bump=0.5)
    S.box("pitch", (3.05, 22.4, 0.02), mud, (0, 0, 0.005))
    white = mat_simple("crease", (0.9, 0.9, 0.88), rough=0.6)
    for sgn in (1, -1):
        for yy, w in ((10.06, 2.64), (8.84, 3.66)):
            S.box("crease", (w, 0.05, 0.004), white, (0, sgn * yy, 0.017))
        for xx in (-1.32, 1.32):
            S.box("rcrease", (0.05, 2.44, 0.004), white, (xx, sgn * 9.4, 0.017))
    wood = mat_simple("stump", (0.86, 0.80, 0.66), rough=0.45, coat=0.3)
    for sgn in ((1, -1) if not wet else ()):
        for xx in (-0.114, 0, 0.114):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.71, location=(xx, sgn * 10.06, 0.355), vertices=12)
            bpy.context.object.data.materials.append(wood)
        for xx in (-0.057, 0.057):
            S.box("bail", (0.11, 0.02, 0.02), wood, (xx, sgn * 10.06, 0.715))
    P["stumps"] = [(0, 10.06, 0.0), (0, -10.06, 0.0)]
    # boundary rope
    rope = mat_simple("rope", (0.9, 0.9, 0.9), rough=0.5)
    e = _ell(0.98, 200)
    pts = [(x, y, 0.06) for x, y in e] + [(e[0][0], e[0][1], 0.06)]
    cu = bpy.data.curves.new("rope", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.07; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new("rope", cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(rope)
    # LED boards (vertical band at the base of the stands)
    led = img_emit_mat("led", led_strip(home), strength=2.2 if night else 1.0, repeat=6)
    nb = 256; e = _ell(1.075, nb)
    V = []; F = []; UVs = []
    for i in range(nb):
        x, y = e[i]; V += [(x, y, 0.0), (x, y, 0.9)]
    for i in range(nb):
        j = (i + 1) % nb
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    ob = _mesh("led_boards", V, F, [led])
    uvl = ob.data.uv_layers.new(name="UVMap")
    for poly in ob.data.polygons:
        i = poly.index; j = i + 1
        for li, vi in zip(poly.loop_indices, poly.vertices):
            u = (i if vi // 2 == i else j) / nb
            uvl.data[li].uv = (1.0 - u, 1.0 if vi % 2 else 0.0)
    # ---- stands: stepped bowl ----
    conc = S.pbr("dirty_concrete", scale=0.25, tint=(0.55, 0.56, 0.6))
    seat = mat_simple("seats", tuple(0.35 * c for c in TEAM_COL.get(home, (0.2, 0.2, 0.3))), rough=0.6)
    rows = []
    for r0, r1 in tiers:
        rows += list(range(r0, r1 + 1))
    ns = 240
    V = []; F = []; MI = []
    def rowgeo(k):
        s = 1.11 + k * 0.0115
        z = 1.1 + k * 0.45 + (2.6 if k >= tiers[1][0] else 0.0)
        return s, z
    for k in rows:
        s, z = rowgeo(k); s2 = s + 0.0115
        e1 = _ell(s, ns); e2 = _ell(s2, ns)
        base = len(V)
        for i in range(ns):
            V += [(e1[i][0], e1[i][1], z - 0.45), (e1[i][0], e1[i][1], z), (e2[i][0], e2[i][1], z)]
        for i in range(ns):
            j = (i + 1) % ns
            a, b_ = base + 3 * i, base + 3 * j
            F.append((a, b_, b_ + 1, a + 1)); MI.append(1)       # riser (seat colour)
            F.append((a + 1, b_ + 1, b_ + 2, a + 2)); MI.append(0)  # tread
    # concourse wall between tiers + back wall
    for kk, h in ((tiers[1][0], 2.6 + 0.45), ):
        s, z = rowgeo(kk); e1 = _ell(s, ns); base = len(V)
        for i in range(ns):
            V += [(e1[i][0], e1[i][1], z - h - 0.45), (e1[i][0], e1[i][1], z - 0.45)]
        for i in range(ns):
            j = (i + 1) % ns
            F.append((base + 2 * i, base + 2 * j, base + 2 * j + 1, base + 2 * i + 1)); MI.append(0)
    stands = _mesh("stands", V, F, [conc, seat], MI)
    top_s, top_z = rowgeo(rows[-1])
    P["top"] = (top_s, top_z)
    P["rowgeo"] = rowgeo
    # ---- crowd: one mesh, a body and a head per fan, colour per face ----
    home_c = np.array(TEAM_COL.get(home, (0.3, 0.3, 0.3)))
    pal = np.array([(0.85, 0.85, 0.85), (0.05, 0.05, 0.06), (0.10, 0.20, 0.55), (0.60, 0.05, 0.05), (0.15, 0.15, 0.17), (0.7, 0.6, 0.45)])
    skins = np.array([(0.42, 0.25, 0.16), (0.32, 0.19, 0.12), (0.52, 0.33, 0.22), (0.25, 0.15, 0.10)])
    cube = np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float)
    cf = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    allv = []; allf = []; cols = []; nv = 0
    for k in rows:
        s, z = rowgeo(k)
        circ = 2 * np.pi * math.sqrt((A * s) ** 2 / 2 + (B * s) ** 2 / 2)
        m = int(circ / 0.56)
        t = np.linspace(0, 2 * np.pi, m, endpoint=False) + rnd.uniform(0, 0.01)
        keep = rnd.random(m) < crowd
        # leave the sight-screen blocks (behind both ends) empty
        if k < tiers[1][0]:
            keep &= ~(np.abs(np.cos(t)) < 0.09)
        t = t[keep]
        if len(t) == 0:
            continue
        x = A * (s + 0.006) * np.cos(t); y = B * (s + 0.006) * np.sin(t)
        ang = np.arctan2(-y / B ** 2, -x / A ** 2)   # face the field
        cnt = len(t)
        c_body = np.where(rnd.random(cnt)[:, None] < 0.62, home_c * rnd.uniform(0.7, 1.1, (cnt, 1)), pal[rnd.integers(0, len(pal), cnt)])
        c_head = skins[rnd.integers(0, len(skins), cnt)]
        stand_up = rnd.random(cnt) < 0.25
        for part, (w, d_, h, zoff, col) in enumerate(((0.21, 0.14, 0.0, 0.0, c_body), (0.095, 0.10, 0.0, 0.0, c_head))):
            if part == 0:
                hh = np.where(stand_up, 0.95, 0.62); z0 = np.full(cnt, z)
            else:
                hh = np.full(cnt, 0.21); z0 = z + np.where(stand_up, 0.95, 0.62)
            sc_ = np.stack([np.full(cnt, w), np.full(cnt, d_), hh], 1)
            ca, sa = np.cos(ang), np.sin(ang)
            loc = cube[None, :, :] * np.stack([sc_[:, 0], sc_[:, 1], np.ones(cnt)], 1)[:, None, :]
            loc[:, :, 2] = cube[None, :, 2] * hh[:, None]
            rx = loc[:, :, 0] * (-sa[:, None]) + loc[:, :, 1] * ca[:, None]
            ry = loc[:, :, 0] * ca[:, None] + loc[:, :, 1] * sa[:, None]
            vv = np.stack([rx + x[:, None], ry + y[:, None], loc[:, :, 2] + z0[:, None]], 2).reshape(-1, 3)
            ff = (cf[None, :, :] + (np.arange(cnt) * 8)[:, None, None] + nv).reshape(-1, 4)
            allv.append(vv); allf.append(ff); cols.append(np.repeat(col, 6, axis=0)); nv += cnt * 8
    V = np.concatenate(allv); F = np.concatenate(allf); C = np.concatenate(cols)
    me = bpy.data.meshes.new("crowd")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
    me.update(); me.validate()
    ca = me.color_attributes.new("col", "FLOAT_COLOR", "FACE")
    ca.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    me.materials.append(attr_mat("crowd_mat"))
    ob = bpy.data.objects.new("crowd", me); bpy.context.scene.collection.objects.link(ob)
    P["crowd_count"] = int(len(V) / 16)
    # sight screens
    ss_m = mat_simple("sightscreen", (0.02, 0.02, 0.025), rough=0.7)
    for sgn in (1, -1):
        s, z = rowgeo(rows[0])
        S.box("sightscreen", (11, 0.4, 7), ss_m, (0, sgn * B * 1.1, 3.5))
    # ---- roof ring with LED light strip ----
    roof = mat_simple("roof", (0.06, 0.06, 0.07), rough=0.6, metal=0.3)
    lamp = mat_simple("roof_lamp", (1, 1, 1), emit=(1.0, 0.97, 0.9), emit_strength=6.0 if night else 1.0)
    e1 = _ell(top_s + 0.02, ns); e2 = _ell(top_s - 0.14, ns)
    V = []; F = []; MI = []
    for i in range(ns):
        V += [(e1[i][0], e1[i][1], top_z + 5.5), (e2[i][0], e2[i][1], top_z + 7.5), (e2[i][0] * 1.0, e2[i][1], top_z + 7.0)]
    for i in range(ns):
        j = (i + 1) % ns
        F.append((3 * i, 3 * j, 3 * j + 1, 3 * i + 1)); MI.append(0)
        F.append((3 * i + 1, 3 * j + 1, 3 * j + 2, 3 * i + 2)); MI.append(1)
    _mesh("roof", V, F, [roof, lamp], MI)
    # back wall to close the bowl
    e1 = _ell(top_s + 0.02, ns); V = []; F = []
    for i in range(ns):
        V += [(e1[i][0], e1[i][1], 0), (e1[i][0], e1[i][1], top_z + 5.5)]
    for i in range(ns):
        j = (i + 1) % ns
        F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    fac = S.pbr("dirty_concrete", scale=0.12, tint=(0.35, 0.36, 0.4))
    bw = _mesh("backwall", V, F, [fac])
    band = mat_simple("facade_light", (1, 0.9, 0.7), emit=(1.0, 0.85, 0.6), emit_strength=4.0 if night else 0.0)
    for zb in (6.0, 14.0, 22.0):
        e3 = _ell(top_s + 0.024, ns); V2 = []; F2 = []
        for i in range(ns):
            V2 += [(e3[i][0], e3[i][1], zb), (e3[i][0], e3[i][1], zb + 0.35)]
        for i in range(ns):
            j = (i + 1) % ns
            F2.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        _mesh("facade_band", V2, F2, [band])
    # ---- lights ----
    if night:
        for k in range(6):
            a = 2 * math.pi * (k + 0.5) / 6
            px, py, pz = A * 1.05 * math.cos(a), B * 1.05 * math.sin(a), top_z + 6.5
            L = bpy.data.lights.new(f"flood{k}", "AREA"); L.shape = "RECTANGLE"; L.size = 30; L.size_y = 3
            L.energy = FLOOD; L.color = (1.0, 0.97, 0.92)
            o = bpy.data.objects.new(f"flood{k}", L); bpy.context.scene.collection.objects.link(o)
            o.location = (px, py, pz); S.aim(o, (0, 0, 0))
        night_sky()
    else:
        S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
    city(seed=seed, night=night)
    P["home"] = home
    return P


def city(seed=1, night=True, n=420):
    """Low city blocks around the stadium so aerial shots don't end in a black void."""
    rnd = random.Random(seed)
    g = mat_simple("city_ground", (0.03, 0.03, 0.035) if night else (0.25, 0.24, 0.22), rough=0.9)
    S.plane("city_ground", (1600, 1600), g, (0, 0, -0.05))
    wall = mat_simple("city_wall", (0.05, 0.05, 0.06) if night else (0.55, 0.52, 0.48), rough=0.8)
    win = mat_simple("city_win", (1, 0.8, 0.55), emit=(1.0, 0.78, 0.5), emit_strength=1.2 if night else 0.0)
    bt = S.Batch("city")
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(2.3, 7.5)
        x, y = A * r * math.cos(a), B * r * math.sin(a)
        w, d, h = rnd.uniform(10, 26), rnd.uniform(10, 26), rnd.choice([6, 9, 12, 12, 15, 18, 24])
        bt.add((w, d, h), wall, (x, y, h / 2), rnd.uniform(0, 3.14))
        if night:
            for k in range(int(h / 3)):
                if rnd.random() < 0.45:
                    bt.add((w + 0.06, d * 0.25, 0.9), win, (x, y + rnd.uniform(-d / 3, d / 3), 1.5 + k * 3), 0)
    bt.build()


# ---------------------------------------------------------------- cricketers
JERSEY = os.path.join(UI, "jersey")


def player(team, name, skin="indian_male_young/indian_male_young.mhmat", hair="short02_black/short02_black.mhclo",
           age=0.5, subdiv=1, moustache=None):
    """A cricketer in team kit. Returns (rig, root, T) with hand IK targets T['L'], T['R'] (local to root)."""
    from people import make_person, add_ik, empty, curl_fingers
    spec = {"name": name, "age": age, "muscle": 0.62, "weight": 0.5, "skin": skin, "hair": hair,
            "eyebrows": "eyebrow009/eyebrow009.mhclo",
            "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"], "subdiv": subdiv}
    if moustache:
        spec["moustache"] = moustache
    body, rig = make_person(spec)
    # swap the tee + jeans texture for the team kit
    jp = os.path.join(JERSEY, f"jersey_{team}.png")
    for ob in [c for c in bpy.data.objects if c.parent == rig and "casualsuit06" in c.name.lower()]:
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower():
                    nd.image = bpy.data.images.load(jp, check_existing=True)
    root = bpy.data.objects.new(name + ".root", None); bpy.context.scene.collection.objects.link(root)
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    T = {}
    for s, sg in (("L", 1), ("R", -1)):
        T[s] = empty(f"{name}.handIK.{s}", (sg * 0.21, 0.02, 0.80), parent=root)
        T["pole" + s] = empty(f"{name}.elb.{s}", (sg * 0.35, 0.35, 0.95), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, T["pole" + s], math.radians(-90))
        curl_fingers(rig, s, 0.75, 0.5)
    return rig, root, T


def bat(name, rig, side="R"):
    """Cricket bat held in the given hand (parented to the wrist bone), blade pointing down."""
    from mathutils import Matrix, Vector
    wood = mat_simple("bat_wood", (0.78, 0.66, 0.46), rough=0.5, coat=0.2)
    grip = mat_simple("bat_grip", (0.05, 0.05, 0.05), rough=0.8)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.108, v.co.y * 0.05, v.co.z * 0.56 - 0.28 - 0.30))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    blade = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(blade); me.materials.append(wood)
    blade.modifiers.new("bev", "BEVEL").width = 0.012
    bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.30, location=(0, 0, -0.15), vertices=16)
    h = bpy.context.object; h.data.materials.append(grip); h.parent = blade
    blade.parent = rig; blade.parent_type = "BONE"; blade.parent_bone = f"wrist.{side}"
    bpy.context.view_layer.update()
    pb = rig.pose.bones[f"wrist.{side}"]; m = rig.matrix_world @ pb.matrix
    blade.matrix_world = Matrix.Translation(m.translation + (m.to_3x3() @ Vector((0, 0.09, 0)))) @ (m.to_3x3() @ Matrix.Rotation(math.radians(90), 3, "X")).to_4x4()
    return blade


def helmet(name, rig, team):
    """Batting helmet (team colour shell + steel grill) on the head bone."""
    from mathutils import Matrix, Vector
    shell = mat_simple("helmet_" + team, tuple(0.5 * c for c in TEAM_COL.get(team, (0.1, 0.1, 0.3))), rough=0.25, coat=0.8)
    steel = mat_simple("grill", (0.6, 0.6, 0.62), rough=0.3, metal=1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.125, segments=32, ring_count=16)
    hm = bpy.context.object; hm.name = name
    bm = bmesh.new(); bm.from_mesh(hm.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
    bm.to_mesh(hm.data); bm.free(); hm.data.materials.append(shell)
    hm.modifiers.new("sol", "SOLIDIFY").thickness = 0.01
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.004, location=(0, 0, -0.03 - k * 0.035), rotation=(0, 0, 0))
        g = bpy.context.object; g.data.materials.append(steel); g.parent = hm
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.0], context="VERTS"); bm.to_mesh(g.data); bm.free()
    hm.parent = rig; hm.parent_type = "BONE"; hm.parent_bone = "head"
    bpy.context.view_layer.update()
    pb = rig.pose.bones["head"]; m = rig.matrix_world @ pb.matrix
    top = rig.matrix_world @ pb.tail
    hm.matrix_world = Matrix.Translation(top + (rig.matrix_world.to_3x3() @ Vector((0, 0.012, -0.095)))) @ rig.matrix_world.to_3x3().to_4x4()
    return hm


def apply_kit(rig, team):
    """Swap the tee + jeans texture of a person wearing male_casualsuit06 for a team kit (fans at home, etc.)."""
    jp = os.path.join(JERSEY, f"jersey_{team}.png")
    for ob in [c for c in bpy.data.objects if c.parent == rig and "casualsuit06" in c.name.lower()]:
        for m in ob.data.materials:
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and "diffuse" in nd.image.name.lower():
                    nd.image = bpy.data.images.load(jp, check_existing=True)



# ---------------------------------------------------------------- rain-day props
def covers(name="covers"):
    """White plastic covers over the square, with a raised middle so water runs off."""
    plastic = mat_simple("cover_plastic", (0.82, 0.84, 0.86), rough=0.12, coat=0.8)
    bm = bmesh.new()
    nx, ny = 12, 40; Wd, L = 9.0, 30.0
    vs = [[bm.verts.new(((i / nx - 0.5) * Wd, (j / ny - 0.5) * L, 0.06 + 0.22 * math.cos((i / nx - 0.5) * math.pi) ** 2
                         + 0.015 * math.sin(i * 1.7 + j * 0.9))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(plastic)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def rain(name, center, size=(40, 40, 30), count=9000, seed=3, drop=0.55, w=0.0022, mat="rain_mat", glow=0.18):
    """One mesh of thin falling streaks in a box around 'center'. Animate with rain_at(ob, T)."""
    rnd = np.random.default_rng(seed)
    sx, sy, sz = size
    pts = rnd.uniform((-sx / 2, -sy / 2, 0), (sx / 2, sy / 2, sz), (count, 3))
    V = []; F = []
    for k, (x, y, z) in enumerate(pts):
        a = rnd.uniform(0, math.pi)
        dx, dy = w * math.cos(a), w * math.sin(a)
        b = len(V)
        V += [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx + 0.04 * drop, y + dy, z + drop), (x - dx + 0.04 * drop, y - dy, z + drop)]
        F.append((b, b + 1, b + 2, b + 3))
    # second copy stacked on top so the loop is seamless
    n = len(V)
    V += [(x, y, z + sz) for x, y, z in V]
    F += [(a + n, b + n, c + n, d + n) for a, b, c, d in F]
    m = bpy.data.materials.get(mat)
    if m is None:
        m = mat_simple(mat, (0.75, 0.8, 0.88), rough=0.15, emit=(0.6, 0.65, 0.75), emit_strength=glow, alpha=0.45)
    ob = _mesh(name, V, F, [m])
    ob["sz"] = sz; ob["c"] = center
    ob.location = center
    return ob


def rain_at(ob, T, speed=9.0):
    c = ob["c"]; sz = ob["sz"]
    ob.location = (c[0], c[1], c[2] - ((T * speed) % sz))


def big_screen(path, loc, rot_z, w=24.0, h=10.0):
    """Giant LED screen on a frame (used for in-world messages)."""
    root = bpy.data.objects.new("bigscreen", None); bpy.context.scene.collection.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, rot_z)
    frame = mat_simple("bs_frame", (0.03, 0.03, 0.035), rough=0.5, metal=0.4)
    S.box("bs_back", (w + 0.8, 0.6, h + 0.8), frame, (0, 0.35, 0)).parent = root
    from props import quad as _q
    scr = _q("bs_screen", w, h, img_emit_mat("bs_img", path, strength=3.0), root, (0, 0.0, 0), (math.pi / 2, 0, 0))
    for sx in (-w / 3, w / 3):
        S.box("bs_leg", (0.8, 0.8, loc[2]), frame, (sx, 0.4, -loc[2] / 2 - h / 2)).parent = root
    return root, scr


def scooter(name="scooter"):
    """A plain 110cc scooter (front faces -Y)."""
    from auto import wheel, rounded_box as rb, cylinder as cy
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    paint = mat_simple("scooter_paint", (0.55, 0.04, 0.05), rough=0.25, coat=0.9)
    black = mat_simple("scooter_black", (0.03, 0.03, 0.03), rough=0.5)
    chrome = mat_simple("scooter_chrome", (0.8, 0.8, 0.82), rough=0.15, metal=1.0)
    seat = mat_simple("scooter_seat", (0.05, 0.04, 0.035), rough=0.6, bump=0.2, bump_scale=300)
    rb(name + ".floor", (0.3, 0.55, 0.08), 0.03, [black], root, loc=(0, -0.05, 0.28))
    rb(name + ".rear", (0.34, 0.75, 0.38), 0.12, [paint], root, loc=(0, 0.45, 0.52))
    rb(name + ".seat", (0.3, 0.7, 0.1), 0.05, [seat], root, loc=(0, 0.42, 0.76))
    rb(name + ".apron", (0.36, 0.14, 0.62), 0.08, [paint], root, loc=(0, -0.42, 0.62), rot=(math.radians(-12), 0, 0))
    rb(name + ".nose", (0.24, 0.2, 0.16), 0.06, [paint], root, loc=(0, -0.55, 0.98))
    cy(name + ".stem", 0.025, 0.5, [chrome], root, loc=(0, -0.5, 0.95), rot=(math.radians(-15), 0, 0))
    cy(name + ".bar", 0.018, 0.68, [black], root, loc=(0, -0.48, 1.18), rot=(0, math.pi / 2, 0))
    for sx in (-0.36, 0.36):
        cy(name + ".grip", 0.022, 0.1, [black], root, loc=(sx, -0.48, 1.18), rot=(0, math.pi / 2, 0))
    lamp = mat_simple("scooter_lamp", (1, 1, 0.9), emit=(1, 0.95, 0.85), emit_strength=2.0)
    cy(name + ".lamp", 0.06, 0.03, [lamp], root, loc=(0, -0.66, 1.0), rot=(math.pi / 2, 0, 0))
    for y in (-0.62, 0.62):
        wobj = wheel(name + f".w{y}", root, (0, y, 0.2), r=0.2, width=0.09, steer=0.0)
        wobj.rotation_euler[2] = math.pi / 2
    return root
