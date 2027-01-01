"""Bajaj RE style auto-rickshaw, built to real dimensions (2.63 m L, 1.30 m W, 1.71 m H, 2.0 m wheelbase).
Front points +X. Ground at z=0. build_auto(name, livery) -> root empty with child objects and marker empties:
  <name>.seat_driver, <name>.grip.L, <name>.grip.R, <name>.foot.L, <name>.foot.R, <name>.seat_rear
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "assets", "tex")

# ---------- materials ----------
_MATS = {}


def _img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def mat_paint(name, color, rough=0.32, coat=0.6, dirt=0.35):
    """Car paint with clearcoat, low-body dirt and wear."""
    key = ("paint", name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    # dirt mask: stronger near the bottom of the vehicle + noise
    grad = N.new("ShaderNodeMapRange")
    grad.inputs[1].default_value = 0.25; grad.inputs[2].default_value = 0.75
    grad.inputs[3].default_value = 1.0; grad.inputs[4].default_value = 0.0
    L.new(sep.outputs[2], grad.inputs[0])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 9; noise.inputs["Detail"].default_value = 8
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L.new(grad.outputs[0], mul.inputs[0]); L.new(noise.outputs[0], mul.inputs[1])
    mul2 = N.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = dirt * 1.6
    L.new(mul.outputs[0], mul2.inputs[0])
    clamp = N.new("ShaderNodeClamp"); L.new(mul2.outputs[0], clamp.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (0.20, 0.16, 0.11, 1)
    L.new(clamp.outputs[0], mix.inputs["Factor"])
    L.new(mix.outputs["Result"], b.inputs["Base Color"])
    rmix = N.new("ShaderNodeMapRange"); rmix.inputs[3].default_value = rough; rmix.inputs[4].default_value = 0.85
    L.new(clamp.outputs[0], rmix.inputs[0]); L.new(rmix.outputs[0], b.inputs["Roughness"])
    cmix = N.new("ShaderNodeMapRange"); cmix.inputs[3].default_value = coat; cmix.inputs[4].default_value = 0.0
    L.new(clamp.outputs[0], cmix.inputs[0]); L.new(cmix.outputs[0], b.inputs["Coat Weight"])
    # micro orange-peel / dents
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 40
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.03
    L.new(bn.outputs[0], bump.inputs["Height"]); L.new(bump.outputs[0], b.inputs["Normal"])
    _MATS[key] = m
    return m


def mat_simple(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_strength=0.0, alpha=1.0, transmission=0.0, bump=0.0, bump_scale=60):
    key = ("simple", name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = 1.5
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    if bump:
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump_scale; n.inputs["Detail"].default_value = 6
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        L.new(n.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    _MATS[key] = m
    return m


def mat_canvas(name="canvas_black"):
    key = ("canvas", name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Sheen Weight"].default_value = 0.12
    # woven texture: two wave textures crossed
    tc = N.new("ShaderNodeTexCoord")
    w1 = N.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 260; w1.wave_type = "BANDS"; w1.bands_direction = "X"
    w2 = N.new("ShaderNodeTexWave"); w2.inputs["Scale"].default_value = 260; w2.wave_type = "BANDS"; w2.bands_direction = "Y"
    L.new(tc.outputs["Object"], w1.inputs["Vector"]); L.new(tc.outputs["Object"], w2.inputs["Vector"])
    add = N.new("ShaderNodeMath"); L.new(w1.outputs["Fac"], add.inputs[0]); L.new(w2.outputs["Fac"], add.inputs[1])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3; no.inputs["Detail"].default_value = 4
    col = N.new("ShaderNodeMapRange"); col.inputs[3].default_value = 0.006; col.inputs[4].default_value = 0.016
    L.new(no.outputs[0], col.inputs[0]); L.new(col.outputs[0], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12
    L.new(add.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    _MATS[key] = m
    return m


def mat_rubber():
    return mat_simple("tyre_rubber", (0.018, 0.018, 0.018), rough=0.85, bump=0.25, bump_scale=180)


def mat_image(name, path, rough=0.5, alpha=False):
    key = ("img", name)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    t = N.new("ShaderNodeTexImage"); t.image = _img(path); t.extension = "CLIP"
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
    _MATS[key] = m
    return m


# ---------- mesh helpers ----------

def _obj(name, bm, mats, parent, smooth=True, subsurf=0, solidify=0.0, bevel=0.0, auto_smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    if solidify:
        s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = solidify; s.offset = -1
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL"); bv.width = bevel; bv.segments = 3; bv.limit_method = "ANGLE"
    if subsurf:
        sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = subsurf
    if smooth and auto_smooth and not subsurf:
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
    ob.parent = parent
    return ob


def rounded_box(name, size, radius, mats, parent, loc=(0, 0, 0), rot=(0, 0, 0), segs=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = _obj(name, bm, mats, parent, smooth=True, bevel=0)
    bv = ob.modifiers.new("round", "BEVEL"); bv.width = radius; bv.segments = segs
    ob.location = loc; ob.rotation_euler = rot
    return ob


def cylinder(name, r, depth, mats, parent, loc=(0, 0, 0), rot=(0, 0, 0), segs=32, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    ob = _obj(name, bm, mats, parent)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def tube(name, pts, r, mats, parent, segs=12):
    """Pipe along a polyline (curve object with bevel)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        cu.materials.append(m)
    ob.parent = parent
    return ob


def smooth_tube(name, pts, r, mats, parent):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.resolution_u = 16
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        cu.materials.append(m)
    ob.parent = parent
    return ob


def grid_surface(name, path, zb, zt, rows, mats, parent, solid=0.012, subsurf=2, closed=False, shape=None):
    """Quad grid along a 2D path (list of (x,y)); for each column u the bottom/top heights come from zb(u,x,y), zt(u,x,y).
    shape(u, v, x, y, z) may return an adjusted (x,y,z) for bulges."""
    bm = bmesh.new()
    cols = len(path)
    grid = []
    for i, (x, y) in enumerate(path):
        u = i / (cols - 1)
        b, t = zb(u, x, y), zt(u, x, y)
        col = []
        for j in range(rows):
            v = j / (rows - 1)
            z = b + (t - b) * v
            p = (x, y, z)
            if shape:
                p = shape(u, v, x, y, z)
            col.append(bm.verts.new(p))
        grid.append(col)
    n = cols if closed else cols - 1
    for i in range(n):
        a, c = grid[i], grid[(i + 1) % cols]
        for j in range(rows - 1):
            bm.faces.new((a[j], c[j], c[j + 1], a[j + 1]))
    bm.normal_update()
    ob = _obj(name, bm, mats, parent, smooth=True, subsurf=subsurf, solidify=solid)
    return ob


def u_path(xf, xb, w, r, n=48, rear=False):
    """U-shaped path in XY: open at x=xb, rounded closed end at x=xf. rear=True flips (closed end at back)."""
    pts = []
    s = -1 if rear else 1
    # straight side (y=-w) from xb to xf - s*r
    seg_side = max(4, n // 4)
    for i in range(seg_side):
        t = i / seg_side
        pts.append((xb + (xf - s * r - xb) * t, -w))
    arc = max(6, n // 6)
    for i in range(arc):
        a = -math.pi / 2 + (math.pi / 2) * i / arc
        pts.append((xf - s * r + s * r * math.cos(a), -w + r + r * math.sin(a)))
    mid = max(4, n // 4)
    for i in range(mid):
        t = i / mid
        pts.append((xf, -w + r + (2 * w - 2 * r) * t))
    for i in range(arc):
        a = (math.pi / 2) * i / arc
        pts.append((xf - s * r + s * r * math.cos(a), w - r + r * math.sin(a)))
    for i in range(seg_side + 1):
        t = i / seg_side
        pts.append((xf - s * r + (xb - (xf - s * r)) * t, w))
    return pts


# ---------- parts ----------

def wheel(name, parent, loc, r=0.215, width=0.115, rim_mat=None, steer=0.0):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.parent = parent; root.location = loc; root.rotation_euler = (0, 0, steer)
    # tyre by lathe of a rounded profile around Y axis
    prof = []
    rr = 0.11 * r
    for i in range(13):
        a = -math.pi / 2 + math.pi * i / 12
        prof.append((r - rr + rr * math.cos(a) * 1.0, width / 2 * math.sin(a)))
    prof = [(r * 0.62, -width * 0.42)] + prof + [(r * 0.62, width * 0.42)]
    bm = bmesh.new()
    ring_prev = None; seg = 48; rings = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        ring = [bm.verts.new((rad * math.cos(a), yy, rad * math.sin(a))) for rad, yy in prof]
        rings.append(ring)
    for k in range(seg):
        A, B = rings[k], rings[(k + 1) % seg]
        for j in range(len(prof) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    tyre = _obj(name + ".tyre", bm, [mat_rubber()], root, smooth=True)
    sd = tyre.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 1
    # rim: steel disc + hub
    rm = rim_mat or mat_simple("rim_steel", (0.55, 0.56, 0.58), rough=0.35, metal=0.9)
    cylinder(name + ".rim", r * 0.62, width * 0.8, [rm], root, rot=(math.pi / 2, 0, 0), segs=40)
    cylinder(name + ".hub", r * 0.22, width * 0.95, [mat_simple("hub_chrome", (0.8, 0.8, 0.82), rough=0.15, metal=1)], root,
             rot=(math.pi / 2, 0, 0), segs=24)
    for k in range(5):
        a = 2 * math.pi * k / 5
        cylinder(name + f".nut{k}", 0.009, width * 1.0, [mat_simple("nut", (0.3, 0.3, 0.3), rough=0.4, metal=1)], root,
                 loc=(0.07 * r / 0.215 * math.cos(a), 0, 0.07 * r / 0.215 * math.sin(a)), rot=(math.pi / 2, 0, 0), segs=6)
    return root


def build_auto(name="auto", livery=None, parent=None, plate="TS 09 UB 4127"):
    lv = {"body": (0.80, 0.42, 0.012), "roof": "black", "seat": (0.04, 0.16, 0.42), "trim": (0.015, 0.015, 0.015)}
    if livery:
        lv.update(livery)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    P = mat_paint(name + "_paint", lv["body"])
    BLK = mat_simple("plastic_black", (0.02, 0.02, 0.02), rough=0.55, bump=0.05, bump_scale=300)
    CHR = mat_simple("chrome", (0.85, 0.85, 0.87), rough=0.08, metal=1.0)
    SEAT = mat_simple(name + "_vinyl", lv["seat"], rough=0.38, coat=0.3, bump=0.08, bump_scale=120)
    GLASS = mat_simple("glass", (0.9, 0.95, 0.95), rough=0.02, transmission=1.0, alpha=0.25)
    CAN = mat_canvas()
    FLOOR = mat_simple("floor_rubber", (0.03, 0.03, 0.03), rough=0.9, bump=0.3, bump_scale=90)

    W = 0.63  # half width of body

    # ---- front cowl (U shaped shield, open at back) ----
    xf_bot, xf_top = 1.16, 1.06
    cowl_path = u_path(1.0, 0.56, 0.58, 0.24, n=64)

    def cowl_zb(u, x, y):
        # bottom edge: high at the front (clears the front wheel), lower along the sides
        front = max(0.0, min(1.0, (x - 0.78) / 0.22))
        return 0.36 + 0.14 * front

    def cowl_zt(u, x, y):
        return 1.03 + 0.02 * max(0, (x - 0.8) / 0.2)

    def cowl_shape(u, v, x, y, z):
        # rake: front face leans back toward the top; slight belly bulge at mid height
        rake = 0.10 * v
        bulge = 0.03 * math.sin(math.pi * v)
        fx = max(0.0, (x - 0.75) / 0.25)
        x2 = x + (0.16 - rake + bulge) * fx
        # width narrows slightly at the bottom
        y2 = y * (0.94 + 0.06 * v)
        return (x2, y2, z)

    cowl = grid_surface(name + ".cowl", cowl_path, cowl_zb, cowl_zt, 10, [P], root, solid=0.014, subsurf=2, shape=cowl_shape)
    # dashboard lid closing the top of the cowl (inside)
    rounded_box(name + ".dash", (0.42, 1.08, 0.04), 0.015, [BLK], root, loc=(0.86, 0, 1.03))
    # black centre channel on the front face (where the fork goes)
    rounded_box(name + ".channel", (0.06, 0.2, 0.6), 0.02, [BLK], root, loc=(1.15, 0, 0.66), rot=(0, math.radians(-8), 0))
    # front number plate (yellow commercial plate) + headlight
    plate_mat = make_plate_mat(name, plate)
    rounded_box(name + ".fplate", (0.01, 0.26, 0.09), 0.004, [plate_mat], root, loc=(1.10, 0, 0.94), rot=(0, math.radians(-8), 0))
    hl = cylinder(name + ".headlight_ring", 0.085, 0.07, [CHR], root, loc=(1.19, 0, 0.66), rot=(0, math.pi / 2, 0), segs=40)
    cylinder(name + ".headlight_glass", 0.07, 0.02, [mat_simple("headlamp", (1, 1, 0.95), rough=0.05, emit=(1, 0.97, 0.9), emit_strength=0.6)],
             root, loc=(1.225, 0, 0.66), rot=(0, math.pi / 2, 0), segs=40)
    for s in (-1, 1):
        rounded_box(name + f".indicator{s}", (0.05, 0.10, 0.045), 0.012,
                    [mat_simple("indicator", (1.0, 0.45, 0.02), rough=0.2, emit=(1, 0.4, 0), emit_strength=0.3)], root,
                    loc=(1.08, s * 0.40, 0.98))
    # chrome strip on the cowl sides
    for s in (-1, 1):
        smooth_tube(name + f".strip{s}", [(1.08, s * 0.56, 0.86), (0.85, s * 0.585, 0.86), (0.6, s * 0.585, 0.86)], 0.006, [CHR], root)

    # ---- front fork, mudguard, wheel ----
    tube(name + ".fork", [(1.02, 0, 0.98), (1.06, 0, 0.55), (1.08, 0, 0.23)], 0.025, [BLK], root)
    mg_path = [(1.08 + 0.26 * math.cos(a), 0) for a in []]
    bm = bmesh.new()
    seg = 18; rows = 5
    verts = []
    for i in range(seg + 1):
        a = math.radians(-20 + 160 * i / seg)
        col = []
        for j in range(rows):
            yy = -0.085 + 0.17 * j / (rows - 1)
            rr = 0.255 + 0.012 * math.sin(math.pi * j / (rows - 1))
            col.append(bm.verts.new((1.08 + rr * math.cos(a), yy, 0.215 + rr * math.sin(a))))
        verts.append(col)
    for i in range(seg):
        for j in range(rows - 1):
            bm.faces.new((verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]))
    _obj(name + ".mudguard", bm, [BLK], root, subsurf=1, solidify=0.008)
    wheel(name + ".wheel_f", root, (1.08, 0, 0.215))

    # ---- floor / step board ----
    rounded_box(name + ".floor", (1.95, 1.18, 0.05), 0.012, [FLOOR], root, loc=(-0.28, 0, 0.32))
    rounded_box(name + ".chassis", (2.2, 0.5, 0.12), 0.02, [BLK], root, loc=(-0.3, 0, 0.24))
    for s in (-1, 1):  # step sill
        rounded_box(name + f".sill{s}", (1.0, 0.06, 0.08), 0.015, [P], root, loc=(0.12, s * 0.6, 0.33))

    # ---- rear body tub (U open toward the front) ----
    rear_path = list(reversed(u_path(-1.33, -0.35, W, 0.30, n=72, rear=True)))
    RW_X = -0.92  # rear axle x

    def rear_zb(u, x, y):
        # wheel arches on the sides
        if abs(y) > W - 0.05:
            d = abs(x - RW_X)
            if d < 0.30:
                return 0.30 + 0.26 * math.sqrt(max(0, 1 - (d / 0.30) ** 2))
        return 0.30

    def rear_zt(u, x, y):
        # belt line: low near the passenger opening, rising to the rear
        t = max(0.0, min(1.0, (-0.35 - x) / 0.55))
        return 0.70 + 0.22 * (t * t * (3 - 2 * t))

    def rear_shape(u, v, x, y, z):
        # tumblehome: sides lean in near the top, flare at the arches
        k = 1.0 - 0.035 * v * v
        return (x, y * k, z)

    grid_surface(name + ".rearbody", rear_path, rear_zb, rear_zt, 9, [P], root, solid=0.014, subsurf=2, shape=rear_shape)
    # black skirt + chrome rear corner bars
    for s in (-1, 1):
        smooth_tube(name + f".rearbar{s}", [(-0.62, s * 0.66, 0.42), (-1.05, s * 0.69, 0.47), (-1.30, s * 0.62, 0.47), (-1.40, s * 0.45, 0.45)], 0.013, [CHR], root)
        rounded_box(name + f".taillight{s}", (0.03, 0.10, 0.13), 0.015,
                    [mat_simple("taillight", (0.7, 0.02, 0.02), rough=0.1, emit=(1, 0.05, 0.02), emit_strength=0.4)], root,
                    loc=(-1.34, s * 0.48, 0.66))
        wheel(name + f".wheel_r{s}", root, (RW_X, s * 0.575, 0.215))
    rounded_box(name + ".rplate", (0.01, 0.30, 0.10), 0.004, [plate_mat], root, loc=(-1.345, 0, 0.55), rot=(0, 0, math.pi))
    tube(name + ".exhaust", [(-0.7, -0.3, 0.2), (-1.25, -0.35, 0.18), (-1.42, -0.35, 0.18)], 0.022,
         [mat_simple("exhaust", (0.15, 0.12, 0.1), rough=0.6, metal=0.7, bump=0.3)], root)

    # ---- seats ----
    rounded_box(name + ".dseat", (0.36, 0.40, 0.10), 0.04, [SEAT], root, loc=(0.40, 0, 0.72))
    rounded_box(name + ".dseat_base", (0.30, 0.34, 0.36), 0.02, [P], root, loc=(0.40, 0, 0.52))
    # partition behind the driver (back rest)
    rounded_box(name + ".partition", (0.05, 1.12, 0.34), 0.02, [P], root, loc=(0.16, 0, 0.52))
    rounded_box(name + ".dback", (0.07, 0.42, 0.30), 0.04, [SEAT], root, loc=(0.19, 0, 0.92), rot=(0, math.radians(-8), 0))
    tube(name + ".dback_rail", [(0.16, -0.5, 0.70), (0.16, -0.5, 1.10), (0.16, 0.5, 1.10), (0.16, 0.5, 0.70)], 0.014, [CHR], root)
    # rear bench
    rounded_box(name + ".bench", (0.42, 1.10, 0.12), 0.05, [SEAT], root, loc=(-0.88, 0, 0.66))
    rounded_box(name + ".bench_base", (0.40, 1.10, 0.30), 0.02, [P], root, loc=(-0.88, 0, 0.46))
    rounded_box(name + ".bench_back", (0.10, 1.10, 0.42), 0.05, [SEAT], root, loc=(-1.12, 0, 0.96), rot=(0, math.radians(-10), 0))

    # ---- frame posts ----
    for s in (-1, 1):
        tube(name + f".postA{s}", [(1.02, s * 0.56, 1.03), (0.95, s * 0.59, 1.62)], 0.018, [P], root)
        tube(name + f".postB{s}", [(-0.35, s * 0.62, 0.66), (-0.38, s * 0.63, 1.63)], 0.016, [BLK], root)
        tube(name + f".grab{s}", [(0.12, s * 0.60, 0.72), (0.12, s * 0.62, 1.40)], 0.012, [CHR], root)

    # ---- windscreen ----
    bm = bmesh.new()
    corners = [(1.03, -0.54, 1.06), (1.03, 0.54, 1.06), (0.965, 0.56, 1.56), (0.965, -0.56, 1.56)]
    vs = [bm.verts.new(c) for c in corners]; bm.faces.new(vs)
    _obj(name + ".windscreen", bm, [GLASS], root, smooth=False)
    tube(name + ".ws_frame", [corners[0], corners[1], corners[2], corners[3], corners[0]], 0.016, [P], root)
    tube(name + ".wiper", [(1.04, 0.25, 1.08), (1.01, -0.05, 1.38)], 0.006, [BLK], root)
    for s in (-1, 1):  # mirrors on stalks
        tube(name + f".mstalk{s}", [(1.0, s * 0.56, 1.30), (1.04, s * 0.70, 1.40), (1.04, s * 0.72, 1.48)], 0.007, [CHR], root)
        rounded_box(name + f".mirror{s}", (0.03, 0.11, 0.08), 0.02, [BLK], root, loc=(1.04, s * 0.73, 1.52))

    # ---- handlebar ----
    tube(name + ".column", [(0.93, 0, 0.98), (0.86, 0, 1.08)], 0.02, [BLK], root)
    smooth_tube(name + ".handlebar", [(0.80, -0.33, 1.10), (0.85, -0.18, 1.10), (0.87, 0, 1.09), (0.85, 0.18, 1.10), (0.80, 0.33, 1.10)], 0.012, [CHR], root)
    for s in (-1, 1):
        cylinder(name + f".gripmesh{s}", 0.017, 0.12, [mat_rubber()], root, loc=(0.79, s * 0.37, 1.10), rot=(math.pi / 2, 0, math.radians(-12 * s)))
    rounded_box(name + ".meter", (0.08, 0.16, 0.12), 0.015, [BLK], root, loc=(0.92, 0.26, 1.16))

    # ---- roof + rear hood (black canvas, one padded shell) ----
    # rear hood: U shaped canvas wall from the rear belt line up to the roof, rounded rear corners
    hood_path = list(reversed(u_path(-1.39, -0.98, 0.655, 0.30, n=60, rear=True)))
    def hood_zb(u, x, y):
        t = max(0.0, min(1.0, (-0.35 - x) / 0.55))
        return 0.70 + 0.22 * (t * t * (3 - 2 * t)) - 0.01
    def hood_zt(u, x, y):
        return 1.63
    def hood_shape(u, v, x, y, z):
        # canvas bellies out a little between the frame bows
        k = 1 + 0.018 * math.sin(math.pi * v)
        return (x if x > -1.2 else -1.2 + (x + 1.2) * k, y * k, z)
    grid_surface(name + ".hood", hood_path, hood_zb, hood_zt, 8, [CAN], root, solid=0.01, subsurf=2, shape=hood_shape)
    # roof: rounded padded slab with soft edges
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((2.44, 1.33, 0.09)), verts=bm.verts)
    roof = _obj(name + ".roof", bm, [CAN], root, smooth=True)
    bv = roof.modifiers.new("round", "BEVEL"); bv.width = 0.04; bv.segments = 4
    sd = roof.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    roof.location = (-0.22, 0, 1.675)
    # crown + front roll: a simple deform
    sdf = roof.modifiers.new("crown", "SIMPLE_DEFORM"); sdf.deform_method = "BEND"; sdf.angle = math.radians(4); sdf.deform_axis = "Y"
    # front lip of the roof curling down over the windscreen
    smooth_tube(name + ".rooflip", [(0.99, -0.64, 1.64), (1.01, 0, 1.635), (0.99, 0.64, 1.64)], 0.035, [CAN], root)
    # canvas seams across the roof
    for xs in (-0.95, -0.35, 0.3):
        smooth_tube(name + f".seam{xs}", [(xs, -0.665, 1.63), (xs, 0, 1.725), (xs, 0.665, 1.63)], 0.006, [CAN], root)
    # rolled side curtains
    for s in (-1, 1):
        cylinder(name + f".roll{s}", 0.032, 1.05, [CAN], root, loc=(-0.45, s * 0.655, 1.585), rot=(0, math.pi / 2, 0), segs=16)
        for xs in (-0.85, -0.1):  # straps holding the roll
            tube(name + f".strap{s}{xs}", [(xs, s * 0.69, 1.63), (xs, s * 0.69, 1.55)], 0.006, [BLK], root)
    rounded_box(name + ".rearwindow", (0.012, 0.42, 0.20), 0.04, [mat_simple("plastic_window", (0.05, 0.055, 0.06), rough=0.08)], root, loc=(-1.405, 0, 1.30))
    tube(name + ".rearwindow_trim", [(-1.41, -0.22, 1.19), (-1.41, 0.22, 1.19), (-1.41, 0.22, 1.41), (-1.41, -0.22, 1.41), (-1.41, -0.22, 1.19)], 0.006, [CHR], root)

    # ---- markers for posing people ----
    def marker(n, loc):
        e = bpy.data.objects.new(f"{name}.{n}", None); bpy.context.scene.collection.objects.link(e)
        e.parent = root; e.location = loc; e.empty_display_size = 0.05
        return e
    marker("seat_driver", (0.40, 0, 0.77))
    marker("grip.L", (0.79, 0.37, 1.10))
    marker("grip.R", (0.79, -0.37, 1.10))
    marker("foot.L", (0.78, 0.12, 0.36))
    marker("foot.R", (0.78, -0.12, 0.36))
    marker("seat_rear", (-0.86, 0, 0.72))
    marker("elbow_pole", (0.2, 0, 1.6))
    return root


def make_plate_mat(name, text):
    """Yellow commercial number plate rendered as a texture with Blender's own font via a small image."""
    key = ("plate", text)
    if key in _MATS:
        return _MATS[key]
    W, H = 512, 160
    img = bpy.data.images.new("plate_" + text, W, H)
    px = [0.0] * (W * H * 4)
    # fill yellow
    for i in range(W * H):
        px[i * 4:i * 4 + 4] = (0.95, 0.75, 0.05, 1)
    # simple 5x7 bitmap font for plate characters
    F = {
        "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"], "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
        "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"], "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
        "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"], "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
        "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"], "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
        "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"], "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
        "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"], "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"], "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
        "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"], "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"], "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
        " ": ["00000"] * 7,
    }
    chars = [c for c in text if c in F]
    cw, ch, gap = 9, 14, 6
    total = len(chars) * (5 * cw + gap)
    x0 = (W - total) // 2; y0 = (H - 7 * ch) // 2
    for k, c in enumerate(chars):
        for r, row in enumerate(F[c]):
            for q, bit in enumerate(row):
                if bit == "1":
                    for yy in range(ch):
                        for xx in range(cw):
                            X = x0 + k * (5 * cw + gap) + q * cw + xx
                            Y = H - 1 - (y0 + r * ch + yy)
                            if 0 <= X < W and 0 <= Y < H:
                                i = (Y * W + X) * 4
                                px[i:i + 4] = (0.02, 0.02, 0.02, 1)
    img.pixels = px
    img.pack()
    m = bpy.data.materials.new("plate_mat_" + text); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    t = N.new("ShaderNodeTexImage"); t.image = img
    tc = N.new("ShaderNodeTexCoord")
    # map generated coords (box) to the plate face: use object coords Y,Z
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs[1], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
    L.new(comb.outputs[0], t.inputs[0])
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.35
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    _MATS[key] = m
    return m
