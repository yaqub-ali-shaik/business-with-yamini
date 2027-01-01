"""Zomato reel props: a Hyderabad biryani shop interior (copper dum handis, steel counter, foil parcel boxes,
menu board on the back wall, steel tables), a Zomato delivery bag, the Jefferies report on the counter.
Built inside street.HERO (side +1): shop depth runs +Y from the facade line yf."""
import bpy, bmesh, math, os, random
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder, _obj
from props import img_mat, quad, UI
from props_pp import UVBatch


def lathe(name, prof, mats, parent, loc, segs=48):
    """Revolve a profile [(r, z), ...] (bottom to top) around Z."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)]
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    if prof[0][0] > 0:
        bm.faces.new(list(reversed(rings[0])))
    ob = _obj(name, bm, mats, parent, smooth=True)
    ob.location = loc
    return ob


def copper():
    return mat_simple("copper", (0.72, 0.36, 0.20), rough=0.32, metal=1.0, bump=0.08, bump_scale=120)


def handi(name, parent, loc, s=1.0, sealed=True):
    """Dum biryani handi: wide copper belly, narrow neck, lid sealed with a ring of dough."""
    cu = copper()
    tin = mat_simple("tin_rim", (0.78, 0.78, 0.76), rough=0.25, metal=1.0)
    prof = [(0.0, 0.0), (0.20, 0.0), (0.30, 0.06), (0.35, 0.17), (0.34, 0.28), (0.27, 0.38), (0.235, 0.42), (0.24, 0.45), (0.25, 0.46)]
    prof = [(r * s, z * s) for r, z in prof]
    lathe(name, prof, [cu], parent, loc)
    x, y, z = loc
    lid = [(0.0, 0.52), (0.10, 0.515), (0.22, 0.49), (0.275, 0.465)]
    lathe(name + ".lid", [(r * s, zz * s) for r, zz in reversed(lid)], [tin], parent, (x, y, z))
    cylinder(name + ".knob", 0.025 * s, 0.04 * s, [tin], parent, loc=(x, y, z + 0.535 * s), segs=16)
    if sealed:
        dough = mat_simple("dough", (0.86, 0.74, 0.52), rough=0.85, bump=0.6, bump_scale=90)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.265 * s, minor_radius=0.022 * s, major_segments=48, minor_segments=10,
                                         location=(x, y, z + 0.462 * s))
        t = bpy.context.active_object; t.name = name + ".dough"; t.data.materials.append(dough); t.parent = parent
        bpy.ops.object.shade_smooth()
    # charcoal tray it sits on
    cylinder(name + ".stand", 0.30 * s, 0.06 * s, [mat_simple("iron_black", (0.04, 0.04, 0.04), rough=0.6, metal=0.6)], parent,
             loc=(x, y, z - 0.03 * s), segs=32)


def biryani_shop(H, seed=5):
    rnd = random.Random(seed)
    x, w, yf = H["x"], H["w"], H["yf"]
    in_ = lambda d: yf + d
    root = bpy.data.objects.new("bshop", None); bpy.context.scene.collection.objects.link(root)
    BT = S.Batch("bshop_build")
    sw = w - 0.7
    FZ = 0.30
    floor = S.pbr("square_tiles_03", scale=0.6)
    tiles = S.pbr("square_tiles_03", scale=0.35, paint=S.srgb((0.95, 0.95, 0.93)), paint_mix=0.8)
    paintw = S.pbr("white_plaster_rough_02", scale=0.8, paint=S.srgb((0.72, 0.88, 0.80)), paint_mix=0.7)
    BT.add((sw, 3.2, FZ - 0.16), floor, (x, in_(1.6), 0.16 + (FZ - 0.16) / 2))
    # back + side walls: white tiles to 1.5 m, mint paint above
    BT.add((sw, 0.12, 1.2), tiles, (x, in_(3.15), FZ + 0.6))
    BT.add((sw, 0.12, 3.0 - 1.5), paintw, (x, in_(3.15), FZ + 1.2 + 0.75))
    for s in (-1, 1):
        BT.add((0.12, 3.2, 1.2), tiles, (x + s * sw / 2, in_(1.6), FZ + 0.6))
        BT.add((0.12, 3.2, 1.5), paintw, (x + s * sw / 2, in_(1.6), FZ + 1.95))
    BT.add((sw, 3.2, 0.1), paintw, (x, in_(1.6), 3.08))
    tube = mat_simple("tube_b", (1, 1, 1), emit=(1, 0.98, 0.94), emit_strength=9.0)
    for k in (0.9, 2.3):
        BT.add((1.2, 0.04, 0.04), tube, (x - 0.6, in_(k), 3.0)); BT.add((1.2, 0.04, 0.04), tube, (x + 0.9, in_(k), 3.0))
    lt = bpy.data.lights.new("bshop_light", "AREA"); lt.energy = 170; lt.size = 2.4; lt.color = (1, 0.96, 0.9)
    lo = bpy.data.objects.new("bshop_light", lt); bpy.context.scene.collection.objects.link(lo); lo.location = (x, in_(1.4), 2.9)
    # menu board on the back wall (lit by its own little lamp)
    MB_W, MB_H = 1.8, 1.2
    mb_c = (x + 0.55, in_(3.08), FZ + 1.3 + MB_H / 2)
    BT.add((MB_W + 0.08, 0.04, MB_H + 0.08), mat_simple("mb_frame", (0.12, 0.07, 0.03), rough=0.5), (mb_c[0], in_(3.09), mb_c[2]))
    mb = quad("menuboard", MB_W, MB_H, img_mat("zm_menuboard", os.path.join(UI, "zm_menuboard.png"), rough=0.35, emit=0.35),
              root, (mb_c[0], in_(3.065), mb_c[2]), (math.pi / 2, 0, 0))
    # a wall clock and a framed Mecca-style calendar print, very common in such shops
    cylinder("clock", 0.16, 0.03, [mat_simple("clock_face", (0.95, 0.95, 0.92), rough=0.4)], root,
             loc=(x - 1.2, in_(3.07), FZ + 2.35), rot=(math.pi / 2, 0, 0), segs=32)
    # ---- the counter: steel, front at depth ~0.2, left part of the shop ----
    steel = mat_simple("steel_c", (0.78, 0.78, 0.79), rough=0.22, metal=1.0, bump=0.02, bump_scale=300)
    cx0, cx1 = x - sw / 2 + 0.25, x + 0.75
    ccx = (cx0 + cx1) / 2; cl = cx1 - cx0
    BT.add((cl, 0.62, 0.86), steel, (ccx, in_(0.48), FZ + 0.43))
    TOPZ = FZ + 0.86
    BT.add((cl + 0.04, 0.66, 0.025), mat_simple("granite", (0.10, 0.09, 0.09), rough=0.25, coat=0.6, bump=0.1, bump_scale=400),
           (ccx, in_(0.48), TOPZ + 0.012))
    TOPZ += 0.025
    # two handis on the counter (the hero one opened, with biryani inside)
    H1 = (cx0 + 0.42, in_(0.50), TOPZ + 0.06)
    H2 = (cx0 + 1.18, in_(0.52), TOPZ + 0.06)
    handi("handi1", root, H1, s=0.95, sealed=False)
    handi("handi2", root, H2, s=1.0, sealed=True)
    # the opened handi: remove the lid, fill with rice
    for n in ("handi1.lid", "handi1.knob"):
        bpy.data.objects.remove(bpy.data.objects[n])
    rice = bpy.data.materials.new("rice"); rice.use_nodes = True
    Nn = rice.node_tree.nodes; Ln = rice.node_tree.links; b = Nn["Principled BSDF"]
    vor = Nn.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 260
    ramp = Nn.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.97, 0.90, 0.72, 1); ramp.color_ramp.elements[1].color = (0.85, 0.38, 0.04, 1); ramp.color_ramp.elements[0].position = 0.42; ramp.color_ramp.elements[1].position = 0.6
    noi = Nn.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 14
    Ln.new(noi.outputs[0], ramp.inputs[0]); Ln.new(ramp.outputs[0], b.inputs["Base Color"])
    bp = Nn.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.7
    Ln.new(vor.outputs[0], bp.inputs["Height"]); Ln.new(bp.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = 0.7
    cylinder("handi1.rice", 0.232 * 0.95, 0.02, [rice], root, loc=(H1[0], H1[1], H1[2] + 0.41 * 0.95), segs=40)
    # a few chicken pieces on top
    chick = mat_simple("chicken", (0.30, 0.09, 0.03), rough=0.45, bump=0.9, bump_scale=35)
    for k in range(7):
        a = k * 0.9 + rnd.uniform(-0.2, 0.2); rr = rnd.uniform(0.05, 0.16)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=16, ring_count=10,
                                             location=(H1[0] + rr * math.cos(a), H1[1] + rr * math.sin(a), H1[2] + 0.405 * 0.95 + 0.012))
        o = bpy.context.active_object; o.name = f"leg{k}"; o.scale = (rnd.uniform(0.9, 1.4), rnd.uniform(0.7, 1.0), 0.45)
        o.rotation_euler = (0, 0, a); o.data.materials.append(chick); o.parent = root; bpy.ops.object.shade_smooth()
    # big steel serving spoon resting in it
    # foil parcel boxes, stacked, ready for delivery
    foil = mat_simple("foil", (0.80, 0.80, 0.80), rough=0.32, metal=1.0, bump=0.35, bump_scale=40)
    lidc = mat_simple("foil_lid", (0.93, 0.92, 0.88), rough=0.7)
    for k in range(6):
        px = cx1 - 0.42 + (k % 2) * 0.2; pz = TOPZ + 0.025 + (k // 2) * 0.052
        rounded_box(f"foil{k}", (0.18, 0.13, 0.045), 0.008, [foil], root, loc=(px, in_(0.40), pz))
        rounded_box(f"foillid{k}", (0.185, 0.135, 0.006), 0.002, [lidc], root, loc=(px, in_(0.40), pz + 0.025))
    # steel tables with stools in the right half (customers eat here)
    tabtop = mat_simple("table_steel", (0.70, 0.70, 0.71), rough=0.3, metal=1.0)
    for k, (tx, ty) in enumerate(((x + 1.35, in_(1.2)), (x + 1.35, in_(2.35)))):
        BT.add((0.9, 0.7, 0.03), tabtop, (tx, ty, FZ + 0.74))
        for lx in (-0.4, 0.4):
            for ly in (-0.3, 0.3):
                BT.add((0.03, 0.03, 0.74), tabtop, (tx + lx, ty + ly, FZ + 0.37))
        for sy in (-0.55, 0.55):
            cylinder(f"stool{k}{sy}", 0.17, 0.45, [mat_simple("stool_red", (0.55, 0.05, 0.05), rough=0.4)], root,
                     loc=(tx, ty + sy, FZ + 0.225), segs=20)
        # steel water glass + plate
        cylinder(f"glass{k}", 0.035, 0.11, [steel], root, loc=(tx + 0.2, ty - 0.1, FZ + 0.81), segs=20, r2=0.03)
        cylinder(f"plate{k}", 0.15, 0.015, [steel], root, loc=(tx - 0.1, ty, FZ + 0.765), segs=32)
    # Jefferies report lying on the counter's right end, near the keeper
    REP = (cx1 - 0.85, in_(0.62), TOPZ + 0.002)
    rep = quad("report", 0.21, 0.297, img_mat("zm_report", os.path.join(UI, "zm_report.png"), rough=0.6), root,
               REP, (0, 0, math.radians(-8)))
    for k in range(3):  # a few pages under it
        quad(f"report_pg{k}", 0.21, 0.297, mat_simple("paper", (0.93, 0.93, 0.91), rough=0.8), root,
             (REP[0] + 0.004 * k, REP[1] - 0.003 * k, REP[2] - 0.0005 * (k + 1)), (0, 0, math.radians(-8 + 3 * k)))
    BT.build(root)
    return {"counter_top": TOPZ, "FZ": FZ, "in": in_, "keeper": (ccx - 0.15, in_(1.12), FZ), "handi1": H1, "handi2": H2,
            "menu": mb_c, "report": REP, "cx0": cx0, "cx1": cx1}


def delivery_bag(name, parent=None, loc=(0, 0, 0), rz=0.0):
    """Zomato insulated delivery bag (red box, logo on the side)."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    root.location = loc; root.rotation_euler = (0, 0, rz)
    red = mat_simple("zm_red", S.srgb((226 / 255, 55 / 255, 68 / 255)), rough=0.55, bump=0.15, bump_scale=50)
    rounded_box(name + ".box", (0.42, 0.36, 0.42), 0.03, [red], root, loc=(0, 0, 0.21))
    logo = img_mat("zm_logo_white", os.path.join(S.ROOT, "assets", "logos", "zomato_white.png"), rough=0.5)
    for s in (-1, 1):
        quad(name + f".logo{s}", 0.36, 0.077, logo, root, (s * 0.2115, 0, 0.27), (math.pi / 2, 0, s * math.pi / 2))
    return root
