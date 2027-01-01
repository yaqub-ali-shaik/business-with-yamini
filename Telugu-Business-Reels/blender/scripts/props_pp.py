"""PhonePe reel props: SmartSpeaker (from PhonePe's own product photos), kirana interior with goods, tower sign."""
import bpy, math, os, random
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder
from props import img_mat, quad, UI, glass_tower

PURPLE = S.srgb((95 / 255, 37 / 255, 159 / 255))


def speaker(name, loc, rz=0.0, parent=None):
    """PhonePe SmartSpeaker: white shell, purple side cheeks + top, purple QR card leaning back in the front slot.
    Faces -Y (towards the customer) before rotation. Returns (root, led_material)."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    root.location = loc; root.rotation_euler = (0, 0, rz)
    white = mat_simple("pp_white", (0.86, 0.86, 0.88), rough=0.35, coat=0.3)
    purple = mat_simple("pp_purple", PURPLE, rough=0.3, coat=0.4)
    dark = mat_simple("pp_grille", (0.03, 0.03, 0.035), rough=0.6)
    rounded_box(name + ".body", (0.104, 0.092, 0.066), 0.012, [white], root, loc=(0, 0.004, 0.033))
    for s in (-1, 1):
        rounded_box(name + f".cheek{s}", (0.008, 0.094, 0.074), 0.004, [purple], root, loc=(s * 0.054, 0.004, 0.037))
    rounded_box(name + ".top", (0.11, 0.055, 0.014), 0.006, [purple], root, loc=(0, 0.022, 0.074))
    for k in range(5):
        rounded_box(name + f".slot{k}", (0.05, 0.003, 0.002), 0.001, [dark], root, loc=(0, 0.008 + k * 0.007, 0.0815))
    led = mat_simple(name + "_led", (0.05, 0.4, 0.1), rough=0.2, emit=(0.15, 1.0, 0.3), emit_strength=0.0)
    cylinder(name + ".led", 0.0035, 0.002, [led], root, loc=(0.04, 0.0, 0.0815), segs=12)
    # QR card in the front slot, leaning back 15 deg
    card = img_mat("pp_qrcard", os.path.join(UI, "pp_qrcard.png"), rough=0.3)
    a = math.radians(75)
    rounded_box(name + ".cardback", (0.092, 0.004, 0.126), 0.003, [purple], root, loc=(0, -0.026, 0.092), rot=(math.radians(-15), 0, 0))
    quad(name + ".card", 0.088, 0.121, card, root, (0, -0.0285 - 0.0005, 0.092), (a, 0, 0))
    return root, led


class UVBatch:
    """Boxes in one mesh, each face UV-mapped to one cell of an atlas (8x8)."""
    def __init__(self, name, mat):
        self.name = name; self.mat = mat; self.v = []; self.f = []; self.uv = []

    def add(self, size, loc, cell, rz=0.0, ry=0.0):
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        cz, szr = math.cos(rz), math.sin(rz); cy, syr = math.cos(ry), math.sin(ry)
        b = len(self.v)
        for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            x, y, z = dx * sx, dy * sy, dz * sz
            x, z = x * cy + z * syr, -x * syr + z * cy
            self.v.append((loc[0] + x * cz - y * szr, loc[1] + x * szr + y * cz, loc[2] + z))
        i, j = cell % 8, cell // 8
        u0, v0, u1, v1 = i / 8 + 0.004, 1 - (j + 1) / 8 + 0.004, (i + 1) / 8 - 0.004, 1 - j / 8 - 0.004
        quadsuv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)):
            self.f.append(tuple(b + k for k in q)); self.uv.append(quadsuv)

    def build(self, parent=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        uvl = me.uv_layers.new()
        for pi, poly in enumerate(me.polygons):
            for k, li in enumerate(poly.loop_indices):
                uvl.data[li].uv = self.uv[pi][k]
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob


def kirana(H, seed=3):
    """Fill the hero shop (street.HERO: x, w, side=+1, yf) with a real kirana interior.
    Returns dict of key points (counter top, keeper spot, speaker spot)."""
    rnd = random.Random(seed)
    x, w, yf = H["x"], H["w"], H["yf"]
    in_ = lambda d: yf + d     # depth into the shop (side +1)
    root = bpy.data.objects.new("kirana", None); bpy.context.scene.collection.objects.link(root)
    BT = S.Batch("kirana_build")
    floor = S.pbr("square_tiles_03", scale=0.7)
    wallp = S.pbr("white_plaster_rough_02", scale=0.8, paint=S.srgb((0.93, 0.90, 0.78)), paint_mix=0.65)
    wood = mat_simple("shelf_wood", (0.32, 0.19, 0.09), rough=0.55, coat=0.15, bump=0.1, bump_scale=200)
    sw = w - 0.7
    FZ = 0.30   # shop floor (raised)
    BT.add((sw, 3.2, FZ - 0.16), floor, (x, in_(1.6), 0.16 + (FZ - 0.16) / 2))
    BT.add((sw, 0.12, 3.0), wallp, (x, in_(3.15), 1.6))
    for s in (-1, 1):
        BT.add((0.12, 3.2, 3.0), wallp, (x + s * (sw / 2), in_(1.6), 1.6))
    BT.add((sw, 3.2, 0.1), wallp, (x, in_(1.6), 3.08))
    tube = mat_simple("tube_k", (1, 1, 1), emit=(1, 0.98, 0.94), emit_strength=9.0)
    for k in (1.0, 2.4):
        BT.add((1.2, 0.04, 0.04), tube, (x, in_(k), 3.0))
    light = bpy.data.lights.new("shoplight", "AREA"); light.energy = 140; light.size = 2.0; light.color = (1, 0.96, 0.9)
    lo = bpy.data.objects.new("shoplight", light); bpy.context.scene.collection.objects.link(lo); lo.location = (x, in_(1.6), 2.9)
    # back wall shelves + side shelves
    goods = UVBatch("goods", img_mat("goods_atlas", os.path.join(UI, "goods_atlas.png"), rough=0.4))
    for r in range(6):
        z = FZ + 0.35 + r * 0.42
        BT.add((sw - 0.1, 0.38, 0.03), wood, (x, in_(2.9), z))
        gx = x - sw / 2 + 0.12
        while gx < x + sw / 2 - 0.15:
            gw = rnd.choice([0.07, 0.09, 0.12, 0.15, 0.2]); gh = rnd.uniform(0.14, 0.34); gd = rnd.uniform(0.08, 0.2)
            cell = rnd.randrange(64)
            for k in range(rnd.choice([1, 2, 2, 3])):
                goods.add((gw, gd, gh), (gx + gw / 2, in_(2.78 + k * 0.03) - k * 0.0, z + 0.015 + gh / 2), cell)
            gx += gw + rnd.uniform(0.005, 0.03)
    for s in (-1, 1):
        for r in range(5):
            z = FZ + 0.45 + r * 0.45
            BT.add((0.34, 1.9, 0.03), wood, (x + s * (sw / 2 - 0.23), in_(2.0), z))
            gy = 1.1
            while gy < 2.9:
                gw = rnd.choice([0.08, 0.1, 0.14, 0.18]); gh = rnd.uniform(0.14, 0.36)
                goods.add((gw, rnd.uniform(0.1, 0.2), gh), (x + s * (sw / 2 - 0.2), in_(gy + gw / 2), z + 0.015 + gh / 2),
                          rnd.randrange(64), rz=math.pi / 2)
                gy += gw + rnd.uniform(0.005, 0.03)
    # counter (wood body, laminate top), front at depth 0.15
    cx0, cx1 = x - sw / 2 + 0.3, x + 0.95
    ccx = (cx0 + cx1) / 2; cl = cx1 - cx0
    BT.add((cl, 0.55, 0.78), wood, (ccx, in_(0.45), FZ + 0.39))
    top = mat_simple("counter_top", (0.55, 0.52, 0.48), rough=0.3, coat=0.5)
    BT.add((cl + 0.04, 0.6, 0.03), top, (ccx, in_(0.45), FZ + 0.795))
    # side counter (glass display) to the right
    glass = mat_simple("disp_glass", (0.9, 0.95, 0.95), rough=0.03, transmission=1.0, alpha=0.2)
    BT.add((0.9, 0.5, 0.05), wood, (x + sw / 2 - 0.5, in_(0.45), FZ + 0.03))
    BT.add((0.9, 0.5, 0.75), glass, (x + sw / 2 - 0.5, in_(0.45), FZ + 0.42))
    for r in range(2):
        for k in range(6):
            goods.add((0.12, 0.14, 0.2), (x + sw / 2 - 0.88 + k * 0.15, in_(0.45), FZ + 0.15 + r * 0.36), rnd.randrange(64))
    TOPZ = FZ + 0.81
    # jars on the counter (clear plastic, red lids, sweets inside)
    jar = mat_simple("jar_plastic", (0.95, 0.97, 0.97), rough=0.05, transmission=1.0, alpha=0.25)
    lid = mat_simple("jar_lid", (0.6, 0.03, 0.03), rough=0.4)
    for k in range(4):
        jx = cx0 + 0.15 + k * 0.17
        cylinder(f"jar{k}", 0.07, 0.22, [jar], root, loc=(jx, in_(0.3), TOPZ + 0.11), segs=24)
        cylinder(f"jarlid{k}", 0.055, 0.04, [lid], root, loc=(jx, in_(0.3), TOPZ + 0.24), segs=24)
        cylinder(f"sweet{k}", 0.062, 0.12, [mat_simple(f"sweet{k}", rnd.choice([(0.9, 0.5, 0.05), (0.8, 0.1, 0.2), (0.95, 0.85, 0.4), (0.2, 0.5, 0.15)]),
                                                         rough=0.6, bump=0.6, bump_scale=200)], root, loc=(jx, in_(0.3), TOPZ + 0.065), segs=20)
    # weighing scale
    steel = mat_simple("steel", (0.75, 0.75, 0.76), rough=0.2, metal=1.0)
    BT.add((0.3, 0.3, 0.1), mat_simple("scale_body", (0.85, 0.85, 0.82), rough=0.4), (cx0 + 0.95, in_(0.5), TOPZ + 0.05))
    BT.add((0.28, 0.24, 0.01), steel, (cx0 + 0.95, in_(0.53), TOPZ + 0.105))
    BT.add((0.18, 0.03, 0.05), mat_simple("scale_disp", (0.02, 0.05, 0.02), emit=(0.3, 1.0, 0.3), emit_strength=1.5), (cx0 + 0.95, in_(0.36), TOPZ + 0.07))
    # gunny sacks of rice/dal by the counter
    sack = S.pbr("rough_plaster_brick", scale=3.0, paint=S.srgb((0.78, 0.68, 0.48)), paint_mix=0.85)
    for k, (sx, sy) in enumerate(((cx1 + 0.25, 0.25), (cx1 + 0.25, 0.75))):
        cylinder(f"sack{k}", 0.24, 0.55, [sack], root, loc=(sx, in_(sy), FZ + 0.27), segs=20)
        cylinder(f"grain{k}", 0.2, 0.02, [mat_simple(f"grain{k}", [(0.92, 0.9, 0.82), (0.85, 0.65, 0.15)][k], rough=0.9, bump=1, bump_scale=600)],
                 root, loc=(sx, in_(sy), FZ + 0.545), segs=20)
    # chips/snack strips hanging at the shop mouth (very kirana)
    shiny = UVBatch("chips", img_mat("goods_chips", os.path.join(UI, "goods_atlas.png"), rough=0.2))
    for s in (-1, 1):
        for col in range(3):
            sx = x + s * (sw / 2 - 0.15 - col * 0.2)
            cell = rnd.randrange(64)
            for k in range(7):
                shiny.add((0.15, 0.03, 0.2), (sx + rnd.uniform(-0.01, 0.01), in_(0.08), 2.75 - k * 0.21), cell, rz=rnd.uniform(-0.15, 0.15), ry=rnd.uniform(-0.1, 0.1))
    BT.add((sw, 0.02, 0.02), steel, (x, in_(0.08), 2.88))
    BT.build(root); goods.build(root); shiny.build(root)
    pts = {"counter_top": TOPZ, "speaker": (cx1 - 0.25, in_(0.33), TOPZ), "keeper": (ccx - 0.1, in_(1.05), FZ),
           "customer": (cx1 - 0.35, yf - 0.7, 0.16), "FZ": FZ, "in": in_}
    return pts


def tower(loc=(80.0, 52.0), size=(24, 24, 86)):
    t = glass_tower("pp_tower", loc, size)
    m = img_mat("pp_tower_sign", os.path.join(UI, "pp_tower_sign.png"), rough=0.3, emit=3.0)
    x, y = loc; sx, sy, sz = size
    quad("pp_sign_S", 19, 5.7, m, None, (x, y - sy / 2 - 0.3, sz - 6), (math.pi / 2, 0, 0))
    quad("pp_sign_W", 19, 5.7, m, None, (x - sx / 2 - 0.3, y, sz - 6), (math.pi / 2, 0, -math.pi / 2))
    return t, m
