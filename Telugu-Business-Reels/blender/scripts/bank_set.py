"""Bank branch interior (APEX BANK, invented) for reel 17. bank(origin) -> dict of points and props.
The desk is at the origin: customers sit on the -Y side facing +Y, the officer on the +Y side facing -Y."""
import bpy, math, os
from mathutils import Vector
import scene as S
import street
from auto import mat_simple, rounded_box, cylinder
from props import img_mat, quad, UI
from auction import light

TOP = 0.76


def chair(name, loc, rz, col, parent):
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); r.parent = parent
    r.location = loc; r.rotation_euler = (0, 0, rz)       # front of the chair = local -Y
    fab = mat_simple("chair_" + name[:3], col, rough=0.8); met = mat_simple("chair_metal", (0.5, 0.52, 0.55), rough=0.3, metal=1.0)
    rounded_box(name + ".seat", (0.48, 0.46, 0.07), 0.03, [fab], r, loc=(0, 0, 0.42))
    rounded_box(name + ".back", (0.46, 0.06, 0.52), 0.03, [fab], r, loc=(0, 0.27, 0.78))
    for x in (-0.2, 0.2):
        for y in (-0.18, 0.25):
            cylinder(name + ".leg", 0.013, 0.40, [met], r, loc=(x, y, 0.20), segs=10)
    return r


def bank(origin):
    ox, oy = origin
    root = bpy.data.objects.new("bank", None); bpy.context.scene.collection.objects.link(root); root.location = (ox, oy, 0)

    def B(name, size, mat, loc):
        o = S.box(name, size, mat, loc); o.parent = root; return o
    W, Y0, Y1, H = 9.0, -5.0, 3.2, 3.0
    D = Y1 - Y0; cy = (Y0 + Y1) / 2
    wall = mat_simple("bank_wall", (0.72, 0.70, 0.65), rough=0.85)
    blue = mat_simple("bank_blue", (0.012, 0.07, 0.30), rough=0.45, coat=0.3)
    white = mat_simple("bank_white", (0.85, 0.86, 0.88), rough=0.4)
    B("bfloor", (W, D, 0.05), S.pbr("square_tiles_03", scale=0.8, tint=(0.95, 0.95, 1.0), rough_mult=0.6), (0, cy, -0.025))
    B("bceil", (W, D, 0.05), mat_simple("bank_ceil", (0.8, 0.8, 0.8), rough=0.9), (0, cy, H + 0.025))
    B("bback", (W, 0.1, H), wall, (0, Y1 + 0.05, H / 2))
    B("bfront", (W, 0.1, H), wall, (0, Y0 - 0.05, H / 2))
    for sx in (-1, 1):
        B(f"bside{sx}", (0.1, D, H), wall, (sx * (W / 2 + 0.05), cy, H / 2))
    B("bband", (W, 0.04, 0.75), blue, (0, Y1 - 0.02, 2.40))
    street.text_obj("banktxt", "APEX BANK", 0.42, mat_simple("bank_txt", (1, 1, 1), rough=0.4, emit=(1, 1, 1), emit_strength=0.8), (0, Y1 - 0.05, 2.40), (math.pi / 2, 0, 0), parent=root, extrude=0.012)
    tube = mat_simple("bank_tube", (1, 1, 1), emit=(1.0, 0.98, 0.94), emit_strength=5.0)
    for x in (-2.8, 0, 2.8):
        for y in (-3.4, -0.6, 1.9):
            B("panel", (1.2, 0.3, 0.02), tube, (x, y, H - 0.012))
    # desk
    wood = S.pbr("fine_grained_wood", scale=0.7, tint=(0.75, 0.52, 0.36))
    rounded_box("bdesk", (1.7, 0.80, 0.04), 0.008, [wood], root, loc=(0, 0, TOP - 0.02))
    B("bdeskp", (1.6, 0.03, 0.60), white, (0, 0.02, 0.42))
    for sx in (-1, 1):
        B("bdesks", (0.04, 0.72, TOP - 0.04), white, (sx * 0.80, 0, (TOP - 0.04) / 2))
    # monitor (screen toward the officer), keyboard, pen stand, name plate
    mon = bpy.data.objects.new("monitor", None); bpy.context.scene.collection.objects.link(mon); mon.parent = root
    mon.location = (-0.52, 0.02, TOP); mon.rotation_euler = (0, 0, math.radians(-22))
    blk = mat_simple("mon_black", (0.015, 0.015, 0.018), rough=0.35)
    rounded_box("mon.body", (0.52, 0.03, 0.33), 0.01, [blk], mon, loc=(0, 0, 0.30))
    cylinder("mon.neck", 0.018, 0.14, [blk], mon, loc=(0, -0.01, 0.08)); rounded_box("mon.foot", (0.22, 0.16, 0.012), 0.004, [blk], mon, loc=(0, 0, 0.006))
    quad("mon.scr", 0.495, 0.309, img_mat("ins_monitor", os.path.join(UI, "ins_monitor.png"), rough=0.2, emit=0.9), mon, (0, 0.0165, 0.30), (math.pi / 2, 0, math.pi))
    kb = rounded_box("kbd", (0.40, 0.13, 0.016), 0.005, [blk], root, loc=(-0.44, 0.27, TOP + 0.008), rot=(0, 0, math.radians(-10)))
    key = mat_simple("kbd_key", (0.10, 0.10, 0.11), rough=0.6)
    BT = S.Batch("keys")
    for r in range(4):
        for c in range(14):
            BT.add((0.022, 0.022, 0.006), key, (-0.182 + c * 0.028, -0.042 + r * 0.028, 0.010))
    BT.build(kb)
    cylinder("penpot", 0.035, 0.10, [blue], root, loc=(0.66, 0.18, TOP + 0.05))
    for k, c in enumerate(((0.02, 0.05, 0.4), (0.5, 0.02, 0.02), (0.02, 0.02, 0.02))):
        cylinder("ppen", 0.004, 0.14, [mat_simple(f"ppen{k}", c, rough=0.3)], root, loc=(0.65 + 0.012 * k, 0.18, TOP + 0.11), rot=(0.12 * (k - 1), 0.1 * (k - 1), 0), segs=10)
    # background: second counter with glass, cupboards, plant, queue rail
    B("ctr", (2.6, 0.6, 1.05), white, (3.0, 2.3, 0.525)); B("ctrt", (2.7, 0.7, 0.04), blue, (3.0, 2.3, 1.07))
    for k in range(3):
        B("cup", (0.85, 0.42, 1.75), mat_simple("cupb", (0.42, 0.46, 0.52), rough=0.45, metal=0.3), (-3.6 + k * 0.9, Y1 - 0.24, 0.875))
        B("cuph", (0.02, 0.03, 0.16), mat_simple("chair_metal", (0.5, 0.52, 0.55)), (-3.6 + k * 0.9 + 0.3, Y1 - 0.46, 0.95))
    leaf = mat_simple("bleaf", (0.05, 0.20, 0.05), rough=0.55)
    for px, py in ((1.35, 2.75), (-4.0, -4.4)):
        cylinder("bpot", 0.17, 0.4, [white], root, loc=(px, py, 0.2), r2=0.21)
        for k in range(14):
            a = k * 2.4; r = 0.10 + 0.10 * (k % 3)
            o = rounded_box("bleaf", (0.09, 0.012, 0.5), 0.005, [leaf], root, loc=(px + r * math.cos(a), py + r * math.sin(a), 0.62 + 0.05 * (k % 4)), rot=(0.35 * math.sin(a) * -1, 0.35 * math.cos(a), a))
    chair("off.chair", (0, 0.86, 0), 0, (0.03, 0.03, 0.035), root)
    chair("cus.chair", (0, -0.86, 0), math.pi, (0.02, 0.09, 0.34), root)
    # waiting row along the -X wall, facing +X
    seats = []
    for k in range(4):
        y = -3.7 + k * 0.72
        chair("way%d" % k, (-W / 2 + 0.45, y, 0), math.pi / 2, (0.02, 0.09, 0.34), root); seats.append((ox - W / 2 + 0.50, oy + y))
    # calendar on the back wall: JANUARY fixed, DECEMBER page falls
    CAL = Vector((-0.95, Y1 - 0.02, 1.62))
    B("calbar", (0.44, 0.03, 0.035), blk, (CAL.x, Y1 - 0.02, CAL.z + 0.265))
    quad("calJ", 0.42, 0.504, img_mat("ins_cal_jan", os.path.join(UI, "ins_cal_jan.png"), rough=0.6), root, (CAL.x, Y1 - 0.012, CAL.z), (math.pi / 2, 0, 0))
    dec = quad("calD", 0.42, 0.504, img_mat("ins_cal_dec", os.path.join(UI, "ins_cal_dec.png"), rough=0.6), root, (CAL.x, Y1 - 0.018, CAL.z), (math.pi / 2, 0, 0))
    # lights
    light("bk_a", "AREA", (0, -0.9, H - 0.08), 190, size=2.6, col=(1.0, 0.97, 0.92), look=None, parent=root)
    light("bk_b", "AREA", (-2.6, -2.6, H - 0.08), 150, size=2.4, col=(1.0, 0.97, 0.92), parent=root)
    light("bk_c", "AREA", (0, 2.0, H - 0.08), 120, size=2.4, col=(1.0, 0.97, 0.92), parent=root)
    k = light("bk_key", "AREA", (2.6, -2.2, 2.3), 120, size=1.2, col=(1.0, 0.93, 0.84), parent=root)
    S.aim(k, (0, 0, 1.0))
    return {"root": root, "O": Vector((ox, oy, 0)), "seats": seats, "dec": dec, "cal": CAL + Vector((ox, oy, 0)), "TOP": TOP}


def sheet(name, png, w=0.21, h=0.297, thick=0.0006):
    """A paper with a printed top and a plain back; origin at its centre."""
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r)
    m = img_mat("sheet_" + name, png, rough=0.75)
    b = S.box(name + ".b", (w, h, thick), mat_simple("paper_white", (0.88, 0.87, 0.84), rough=0.8), (0, 0, 0)); b.parent = r
    quad(name + ".f", w, h, m, r, (0, 0, thick / 2 + 0.0003), (0, 0, 0))
    return r


def pen(name):
    """Pen with its tip at the origin, body along +Z."""
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r)
    bl = mat_simple("pen_blue", (0.01, 0.04, 0.35), rough=0.25, coat=0.5); mt = mat_simple("pen_metal", (0.8, 0.8, 0.82), rough=0.2, metal=1.0)
    cylinder(name + ".tip", 0.0006, 0.014, [mt], r, loc=(0, 0, 0.007), r2=0.0035, segs=16)
    cylinder(name + ".body", 0.0042, 0.115, [bl], r, loc=(0, 0, 0.0715), segs=20)
    cylinder(name + ".cap", 0.0045, 0.012, [mt], r, loc=(0, 0, 0.135), segs=20)
    return r


def ink(name, pts, r=0.0007, col=(0.55, 0.01, 0.01)):
    """Pen line that can be drawn on: animate data.bevel_factor_end 0..1."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 1
    cu.bevel_factor_mapping_end = "SPLINE"
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat_simple("ink_red", col, rough=0.6))
    return o
