"""Auction-hall kit for reel 10.
hall() -> dict: stage LED screens, tables, MI table seats, podium point
desk(origin) -> a dark product table with a top light (money shots)
brick(name, loc) -> a bundle of notes with a paper band
gavel(name), paddle(name, logo_png), trophy(name, loc), crate(name, loc, logo_png)
stand_person(spec) -> (rig, root, T) standing person with hand IK
"""
import bpy, math, os
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder
from props import img_mat, quad

UI = os.path.join(S.ROOT, "assets", "ui")
TEAMS = ["mi", "csk", "rcb", "kkr", "srh", "dc", "pbks", "rr", "gt", "lsg"]
BRICK = (0.16, 0.07, 0.034)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def light(name, kind, loc, energy, size=1.0, col=(1, 1, 1), look=None, spot=None, parent=None):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = col
    if kind == "AREA":
        L.size = size
    if kind == "SPOT":
        L.spot_size = math.radians(spot or 40); L.spot_blend = 0.6; L.shadow_soft_size = size
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    if look:
        S.aim(o, look)
    if parent:
        o.parent = parent
    return o


def stand_person(spec):
    from people import make_person, add_ik, empty, curl_fingers
    body, rig = make_person(spec)
    root = link(bpy.data.objects.new(spec["name"] + ".root", None))
    rig.parent = root; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    T = {}
    for s, sg in (("L", 1), ("R", -1)):
        T[s] = empty(f"{spec['name']}.handIK.{s}", (sg * 0.21, 0.02, 0.80), parent=root)
        T["pole" + s] = empty(f"{spec['name']}.elb.{s}", (sg * 0.35, 0.35, 0.95), parent=root)
        add_ik(rig, f"lowerarm02.{s}", T[s], 4, T["pole" + s], math.radians(-90))
        curl_fingers(rig, s, 0.75, 0.5)
    return rig, root, T


def cash_mat():
    m = bpy.data.materials.get("cash500")
    if m:
        return m
    m = bpy.data.materials.new("cash500"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 260; wv.inputs["Distortion"].default_value = 1.5
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    def rgb(node, name):
        return [s for s in node.inputs if s.name == name and s.type == "RGBA"][0]

    def res(node):
        return [s for s in node.outputs if s.name == "Result" and s.type == "RGBA"][0]
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    rgb(mx, "A").default_value = (0.13, 0.14, 0.12, 1); rgb(mx, "B").default_value = (0.24, 0.25, 0.21, 1)
    L.new(wv.outputs["Fac"], mx.inputs["Factor"])
    mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    L.new(res(mx), rgb(mx2, "A")); rgb(mx2, "B").default_value = (0.20, 0.16, 0.13, 1)
    L.new(nz.outputs["Fac"], mx2.inputs["Factor"])
    L.new(res(mx2), b.inputs["Base Color"])
    return m


def brick(name, loc=(0, 0, 0), parent=None):
    w, d, h = BRICK
    ob = S.box(name, (w, d, h), cash_mat(), (0, 0, 0), bevel=0.002)
    band = S.box(name + ".band", (0.03, d + 0.002, h + 0.002), mat_simple("paper_band", (0.55, 0.40, 0.22), rough=0.8), (0, 0, 0))
    band.parent = ob
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def gavel(name):
    root = link(bpy.data.objects.new(name, None))
    wood = mat_simple("gavel_wood", (0.20, 0.09, 0.04), rough=0.35, coat=0.6)
    brass = mat_simple("gavel_brass", (0.85, 0.62, 0.25), rough=0.25, metal=1.0)
    cylinder(name + ".handle", 0.012, 0.24, [wood], root, loc=(0, 0.12, 0), rot=(math.pi / 2, 0, 0))
    cylinder(name + ".head", 0.032, 0.13, [wood], root, loc=(0, 0.25, 0), rot=(0, math.pi / 2, 0))
    for sx in (-1, 1):
        cylinder(name + f".ring{sx}", 0.034, 0.012, [brass], root, loc=(sx * 0.05, 0.25, 0), rot=(0, math.pi / 2, 0))
    return root


def paddle(name, png):
    root = link(bpy.data.objects.new(name, None))
    wood = mat_simple("paddle_handle", (0.08, 0.08, 0.09), rough=0.4)
    cylinder(name + ".handle", 0.013, 0.5, [wood], root, loc=(0, 0, 0.0))
    face = img_mat("paddle_" + os.path.basename(png), png, rough=0.4)
    disc = mat_simple("paddle_white", (0.95, 0.95, 0.95), rough=0.5)
    cylinder(name + ".disc", 0.13, 0.008, [disc], root, loc=(0, 0, 0.34), rot=(math.pi / 2, 0, 0), segs=48)
    for sgn in (1, -1):
        q = quad(name + f".face{sgn}", 0.18, 0.18, face, root, (0, sgn * 0.0045, 0.34), (math.pi / 2, 0, 0 if sgn < 0 else math.pi))
    return root


def crate(name, loc, png):
    root = link(bpy.data.objects.new(name, None)); root.location = loc
    wood = S.pbr("fine_grained_wood", scale=0.5, tint=(0.55, 0.4, 0.28))
    W, D, H, t = 0.62, 0.42, 0.22, 0.02
    S.box(name + ".bot", (W, D, t), wood, (0, 0, t / 2)).parent = root
    for sx in (-1, 1):
        S.box(name + f".sx{sx}", (t, D, H), wood, (sx * (W - t) / 2, 0, H / 2)).parent = root
    for sy in (-1, 1):
        S.box(name + f".sy{sy}", (W, t, H), wood, (0, sy * (D - t) / 2, H / 2)).parent = root
    quad(name + ".label", 0.36, 0.12, img_mat("crate_label", png, rough=0.5), root, (0, -D / 2 - 0.002, H / 2), (math.pi / 2, 0, 0))
    return root


def trophy(name, loc):
    root = link(bpy.data.objects.new(name, None)); root.location = loc
    gold = mat_simple("trophy_gold", (1.0, 0.72, 0.28), rough=0.16, metal=1.0)
    blk = mat_simple("trophy_base", (0.02, 0.02, 0.022), rough=0.25, coat=0.8)
    cylinder(name + ".base", 0.16, 0.10, [blk], root, loc=(0, 0, 0.05), segs=48)
    cylinder(name + ".base2", 0.12, 0.05, [gold], root, loc=(0, 0, 0.125), segs=48, r2=0.09)
    cylinder(name + ".stem", 0.035, 0.22, [gold], root, loc=(0, 0, 0.26), segs=32, r2=0.05)
    cylinder(name + ".bowl_lo", 0.05, 0.12, [gold], root, loc=(0, 0, 0.43), segs=48, r2=0.15)
    cylinder(name + ".bowl_hi", 0.15, 0.18, [gold], root, loc=(0, 0, 0.58), segs=48, r2=0.17)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012, location=(sx * 0.18, 0, 0.56), rotation=(math.pi / 2, 0, 0))
        h = bpy.context.object; h.data.materials.append(gold); h.parent = root
        bpy.ops.object.shade_smooth()
    return root


def desk(origin, size=(2.6, 1.6)):
    """A dark wooden table in a black room with a soft top light: the money shots."""
    ox, oy = origin
    root = link(bpy.data.objects.new("desk", None)); root.location = (ox, oy, 0)
    top = S.pbr("fine_grained_wood", scale=0.7, tint=(0.25, 0.16, 0.11))
    S.box("desk_top", (size[0], size[1], 0.05), top, (ox, oy, 0.75))
    S.box("desk_floor", (12, 12, 0.02), mat_simple("desk_floor", (0.03, 0.03, 0.035), rough=0.6), (ox, oy, 0))
    S.box("desk_wall", (12, 0.1, 6), mat_simple("desk_wall", (0.02, 0.025, 0.04), rough=0.8), (ox, oy + 3.5, 3))
    light("desk_key", "AREA", (ox - 0.4, oy - 0.6, 2.6), 90, size=1.4, col=(1.0, 0.9, 0.78), look=(ox, oy, 0.75))
    light("desk_rim", "AREA", (ox + 0.8, oy + 1.6, 1.6), 120, size=1.0, col=(0.7, 0.8, 1.0), look=(ox, oy, 0.8))
    return root


def hall():
    """Auction hall: stage with LED wall at +Y, ten team tables facing it. Returns points."""
    P = {}
    carpet = mat_simple("carpet", (0.03, 0.035, 0.07), rough=0.95)
    wallm = mat_simple("hall_wall", (0.015, 0.017, 0.03), rough=0.7)
    S.box("hall_floor", (34, 30, 0.04), carpet, (0, 0, -0.02))
    S.box("hall_back", (34, 0.2, 9), wallm, (0, 13.0, 4.5))
    S.box("hall_front", (34, 0.2, 9), wallm, (0, -15.0, 4.5))
    for sx in (-1, 1):
        S.box(f"hall_side{sx}", (0.2, 30, 9), wallm, (sx * 17, 0, 4.5))
    S.box("hall_ceil", (34, 30, 0.2), mat_simple("hall_ceil", (0.01, 0.01, 0.012), rough=0.9), (0, 0, 9.0))
    strip = mat_simple("wall_strip", (0.2, 0.35, 1.0), emit=(0.15, 0.3, 1.0), emit_strength=3.0)
    for k in range(-7, 8):
        for sx in (-1, 1):
            S.box(f"strip{sx}_{k}", (0.04, 0.08, 6.0), strip, (sx * 16.88, k * 1.9, 3.5))
    # stage
    stage = mat_simple("stage", (0.02, 0.02, 0.025), rough=0.25, coat=0.6)
    S.box("stage", (16, 5, 0.6), stage, (0, 10.4, 0.3))
    S.box("stage_lip", (16, 0.06, 0.08), mat_simple("stage_lip", (0.3, 0.5, 1.0), emit=(0.3, 0.55, 1.0), emit_strength=6), (0, 7.88, 0.6))
    frame = mat_simple("led_frame", (0.01, 0.01, 0.01), rough=0.4)
    S.box("led_frame", (13.2, 0.25, 5.8), frame, (0, 12.75, 4.1))
    scr = {}
    for n in ("auction_idle", "auction_sold"):
        q = quad("led." + n, 12.6, 5.25, img_mat("ledimg_" + n, os.path.join(UI, n + ".png"), rough=0.3, emit=2.2), None,
                 (0, 12.6, 4.1), (math.pi / 2, 0, 0))
        scr[n] = q
    P["screens"] = scr
    P["led_light"] = light("led_light", "AREA", (0, 11.8, 4.1), 2500, size=12, col=(0.35, 0.55, 1.0), look=(0, 0, 1.0))
    # podium + auctioneer spot
    pod = mat_simple("podium", (0.03, 0.03, 0.035), rough=0.3, coat=0.5)
    S.box("podium", (1.1, 0.6, 1.1), pod, (-3.6, 9.2, 0.6 + 0.55))
    quad("podium_logo", 0.7, 0.7 * 300 / 900 * 1.6, img_mat("podium_lbl", os.path.join(UI, "placard_bcci.png"), rough=0.4), None,
         (-3.6, 8.895, 1.3), (math.pi / 2, 0, 0))
    S.box("sound_block", (0.16, 0.16, 0.04), mat_simple("block_wood", (0.18, 0.08, 0.035), rough=0.35, coat=0.6), (-3.75, 9.05, 1.72))
    P["block"] = Vector((-3.75, 9.05, 1.74))
    P["auctioneer"] = (-3.6, 9.75)
    light("pod_spot", "SPOT", (-3.6, 4.0, 7.5), 9000, size=0.3, col=(1.0, 0.88, 0.72), look=(-3.6, 9.5, 1.6), spot=22)
    # team tables: two rows facing +Y
    cloth = mat_simple("table_cloth", (0.015, 0.015, 0.02), rough=0.85)
    chairm = mat_simple("chair", (0.05, 0.05, 0.06), rough=0.4, coat=0.3)
    tables = {}
    for i, t in enumerate(TEAMS):
        row, col = divmod(i, 5)
        x = (col - 2) * 5.6; y = 2.6 - row * 5.0
        S.box(f"table_{t}", (2.6, 0.8, 0.76), cloth, (x, y, 0.38))
        quad(f"placard_{t}", 0.9, 0.3, img_mat(f"plc_{t}", os.path.join(UI, f"placard_{t}.png"), rough=0.4, emit=0.3), None,
             (x, y + 0.402, 0.5), (math.pi / 2, 0, math.pi))
        for k in (-0.8, 0, 0.8):
            S.box(f"chair_{t}_{k}", (0.46, 0.46, 0.06), chairm, (x + k, y - 0.75, 0.46))
            S.box(f"chairb_{t}_{k}", (0.46, 0.06, 0.55), chairm, (x + k, y - 0.98, 0.76))
            for lx in (-0.2, 0.2):
                for ly in (-0.2, 0.2):
                    S.box(f"cleg_{t}_{k}_{lx}_{ly}", (0.03, 0.03, 0.44), chairm, (x + k + lx, y - 0.75 + ly, 0.22))
        light(f"table_light_{t}", "SPOT", (x, y - 0.4, 6.5), 1800, size=0.4, col=(1.0, 0.9, 0.75), look=(x, y - 0.3, 0.7), spot=34)
        tables[t] = (x, y)
    P["tables"] = tables
    light("hall_fill", "AREA", (0, -6, 8.5), 900, size=14, col=(0.55, 0.65, 1.0), look=(0, 2, 0))
    return P
