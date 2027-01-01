"""Reel 16 sets: energy meter with a live LCD, meter wall, rolling unit counter, flip rate board, geyser, AC, ceiling fan."""
import bpy, math, os
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder, smooth_tube
from street import text_obj
from props import quad, img_mat, UI

FH = os.path.join(S.ROOT, "assets", "fonts", "NumHeavy.ttf"); FM = os.path.join(S.ROOT, "assets", "fonts", "NumMedium.ttf")
FACE = (math.pi / 2, 0, 0)          # text / quads that face -Y


def root_at(name, loc):
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); r.location = loc
    return r


def _poly(name, pts, mat, parent, loc):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, 0, z) for x, z in pts], [], [tuple(range(len(pts)))]); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    return o


SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def lcd_digit(name, w, h, mat, parent, loc):
    """Seven thin bars; returns {segment: object}."""
    t = w * 0.17; g = t * 0.18
    def bar(x0, z0, x1, z1):
        if abs(z0 - z1) < 1e-9:
            return [(x0 + g, z0), (x0 + g + t / 2, z0 + t / 2), (x1 - g - t / 2, z0 + t / 2), (x1 - g, z0), (x1 - g - t / 2, z0 - t / 2), (x0 + g + t / 2, z0 - t / 2)]
        return [(x0, z0 + g), (x0 + t / 2, z0 + g + t / 2), (x0 + t / 2, z1 - g - t / 2), (x0, z1 - g), (x0 - t / 2, z1 - g - t / 2), (x0 - t / 2, z0 + g + t / 2)]
    W, H = w / 2, h / 2
    P = {"a": bar(-W, H, W, H), "g": bar(-W, 0, W, 0), "d": bar(-W, -H, W, -H), "f": bar(-W, 0, -W, H), "b": bar(W, 0, W, H),
         "e": bar(-W, -H, -W, 0), "c": bar(W, -H, W, 0)}
    return {k: _poly(f"{name}.{k}", v, mat, parent, loc) for k, v in P.items()}


def meter(name, parent, loc, s=1.0):
    """Indian single-phase electronic meter (about 13 x 20 cm), front faces -Y. Returns dict: root, digits (5 dicts), led material."""
    r = root_at(name, loc); r.parent = parent; r.scale = (s, s, s)
    shell = mat_simple("mtr_shell", (0.78, 0.79, 0.78), rough=0.38, coat=0.3)
    plate = mat_simple("mtr_plate", (0.60, 0.62, 0.64), rough=0.45)
    base = mat_simple("mtr_base", (0.10, 0.11, 0.12), rough=0.5)
    ink = mat_simple("mtr_ink", (0.03, 0.035, 0.05), rough=0.6)
    brass = mat_simple("mtr_brass", (0.75, 0.58, 0.28), rough=0.3, metal=1.0)
    rounded_box(name + ".back", (0.150, 0.03, 0.235), 0.012, [base], r, loc=(0, -0.015, -0.01))
    rounded_box(name + ".body", (0.138, 0.05, 0.150), 0.012, [shell], r, loc=(0, -0.045, 0.025))
    rounded_box(name + ".plate", (0.122, 0.004, 0.132), 0.0015, [plate], r, loc=(0, -0.0708, 0.026))
    rounded_box(name + ".term", (0.138, 0.042, 0.062), 0.010, [shell], r, loc=(0, -0.041, -0.088))
    for sx in (-0.05, 0.05):
        cylinder(name + ".screw", 0.0055, 0.004, [brass], r, loc=(sx, -0.063, -0.088), rot=(math.pi / 2, 0, 0), segs=20)
    # LCD
    rounded_box(name + ".lcdframe", (0.088, 0.005, 0.035), 0.002, [base], r, loc=(-0.012, -0.0735, 0.062))
    glow = mat_simple("mtr_lcd", (0.42, 0.62, 0.70), rough=0.25, emit=(0.38, 0.72, 0.88), emit_strength=0.75)
    quad(name + ".lcd", 0.081, 0.029, glow, r, (-0.012, -0.0764, 0.062), FACE)
    dg = mat_simple("mtr_digit", (0.01, 0.03, 0.05), rough=0.6)
    D = [lcd_digit(f"{name}.d{i}", 0.0082, 0.0175, dg, r, (-0.0435 + i * 0.0125, -0.0767, 0.0615)) for i in range(5)]
    text_obj(name + ".kwh", "kWh", 0.0068, dg, (0.0205, -0.0767, 0.0555), FACE, parent=r, font=FH, extrude=0.0)
    text_obj(name + ".t1", "STATIC ENERGY METER", 0.0068, ink, (-0.008, -0.0731, 0.036), FACE, parent=r, font=FH, extrude=0.0)
    text_obj(name + ".t2", "1 Phase  2 Wire  240V  50Hz  5-30A", 0.0045, ink, (-0.008, -0.0731, 0.027), FACE, parent=r, font=FM, extrude=0.0)
    led_off = mat_simple("mtr_led", (0.5, 0.02, 0.02), rough=0.15, emit=(1.0, 0.05, 0.03), emit_strength=6.0)
    cylinder(name + ".led", 0.0035, 0.004, [led_off], r, loc=(-0.035, -0.0745, 0.004), rot=(math.pi / 2, 0, 0), segs=20)
    text_obj(name + ".t3", "3200 imp/kWh", 0.0045, ink, (-0.008, -0.0731, 0.004), FACE, parent=r, font=FM, extrude=0.0)
    cylinder(name + ".btn", 0.010, 0.008, [brass], r, loc=(0.048, -0.075, 0.062), rot=(math.pi / 2, 0, 0), segs=32)
    # clear cover edges (thin acrylic frame, so the face stays readable)
    acr = mat_simple("mtr_acrylic", (0.75, 0.82, 0.86), rough=0.08, coat=1.0, alpha=0.35)
    for sx in (-0.092, 0.092):
        rounded_box(name + ".cov", (0.006, 0.095, 0.265), 0.002, [acr], r, loc=(sx, -0.047, -0.01))
    for sz in (-0.142, 0.122):
        rounded_box(name + ".cov", (0.19, 0.095, 0.006), 0.002, [acr], r, loc=(0, -0.047, sz))
    return {"root": r, "digits": D, "led": led_off}


def set_reading(m, value, frame):
    for obj, ch in zip(m["digits"], f"{value:05d}"):
        on = SEG[int(ch)]
        for k, o in obj.items():
            o.hide_render = k not in on; o.keyframe_insert("hide_render", frame=frame)


def meter_wall(loc):
    """Front of a home: painted wall, meter on a board at eye height, pipes, switch, door, plant."""
    r = root_at("mwall", loc)
    wall = S.pbr("painted_plaster_wall", scale=0.7, paint=S.srgb((0.93, 0.80, 0.55)), paint_mix=0.62)
    S.box("mw_wall", (9, 0.2, 4.2), wall, (0, 0.1, 2.1)).parent = r
    skirt = S.pbr("painted_plaster_wall", scale=0.7, paint=S.srgb((0.45, 0.22, 0.16)), paint_mix=0.7)
    S.box("mw_dado", (9, 0.22, 0.8), skirt, (0, 0.095, 0.4)).parent = r
    S.box("mw_floor", (9, 5, 0.1), S.pbr("square_tiles_03", scale=0.9), (0, -2.5, -0.05)).parent = r
    wood = S.pbr("wood_table_worn", scale=0.9, tint=(0.75, 0.5, 0.35))
    S.box("mw_board", (0.46, 0.03, 0.62), wood, (0, -0.015, 1.52)).parent = r
    M = meter("meter", r, (0, -0.03, 1.56), 1.35)
    # main switch below the meter, wires between
    white = mat_simple("mw_white", (0.85, 0.85, 0.82), rough=0.4, coat=0.2); blk = mat_simple("mw_blk", (0.02, 0.02, 0.02), rough=0.5)
    rounded_box("mcb", (0.13, 0.06, 0.10), 0.008, [white], r, loc=(0, -0.055, 1.275))
    rounded_box("mcb_t", (0.03, 0.03, 0.03), 0.004, [blk], r, loc=(0, -0.09, 1.285))
    red = mat_simple("w_red", (0.55, 0.02, 0.02), rough=0.45); bl = mat_simple("w_blk", (0.015, 0.015, 0.015), rough=0.45)
    for k, (x, m) in enumerate(((-0.03, red), (-0.01, bl), (0.012, red), (0.034, bl))):
        smooth_tube(f"mw_w{k}", [(x * 1.5, -0.08, 1.40), (x * 1.6, -0.095, 1.365), (x * 1.1, -0.085, 1.335), (x, -0.07, 1.31)], 0.0045, [m], r)
    pvc = mat_simple("pvc", (0.72, 0.72, 0.70), rough=0.5)
    cylinder("pipe1", 0.016, 2.4, [pvc], r, loc=(-0.15, -0.02, 3.03), segs=16); cylinder("pipe2", 0.016, 1.2, [pvc], r, loc=(0.13, -0.02, 0.6), segs=16)
    # door
    dw = S.pbr("wood_table_worn", scale=0.6, tint=(0.55, 0.30, 0.17)); fr = mat_simple("doorframe", (0.16, 0.08, 0.05), rough=0.5)
    S.box("door", (0.95, 0.06, 2.1), dw, (1.35, -0.02, 1.05)).parent = r
    for dx in (-0.52, 0.52):
        S.box("df", (0.09, 0.14, 2.2), fr, (1.35 + dx, -0.03, 1.1)).parent = r
    S.box("dft", (1.13, 0.14, 0.09), fr, (1.35, -0.03, 2.2)).parent = r
    for px in (-0.22, 0.22):
        for pz in (0.55, 1.5):
            rounded_box("dpanel", (0.34, 0.03, 0.75), 0.012, [fr], r, loc=(1.35 + px, -0.045, pz))
    cylinder("knob", 0.03, 0.05, [mat_simple("brass2", (0.7, 0.52, 0.2), rough=0.25, metal=1.0)], r, loc=(0.97, -0.09, 1.05), rot=(math.pi / 2, 0, 0))
    # marigold toran over the door
    for k in range(17):
        a = k / 16; x = 0.85 + a; z = 2.15 - 0.16 * math.sin(math.pi * a)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.035, location=(x, -0.13, z)); o = bpy.context.object
        o.data.materials.append(mat_simple(f"mari{k % 2}", ((0.95, 0.36, 0.01), (0.98, 0.62, 0.02))[k % 2], rough=0.9)); o.parent = r
    pot = mat_simple("pot2", (0.50, 0.20, 0.12), rough=0.8); leaf = mat_simple("leaf2", (0.05, 0.22, 0.05), rough=0.6)
    cylinder("mpot", 0.13, 0.32, [pot], r, loc=(-0.95, -0.35, 0.16), r2=0.18)
    for k in range(26):
        a = k * 2.4; q = 0.05 + 0.15 * ((k * 7) % 10) / 10
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=10, ring_count=6, location=(-0.95 + q * math.cos(a), -0.35 + q * math.sin(a), 0.40 + 0.02 * k))
        o = bpy.context.object; o.scale = (1.3, 0.35, 0.8); o.rotation_euler = (0.5 * math.sin(a), 0.4, a); o.data.materials.append(leaf); o.parent = r
    return r, M


def counter(loc):
    """Rolling unit counter with three drums and two lamps: up to 200 (green) and above 200 (red)."""
    r = root_at("counter", loc)
    S.box("cn_wall", (6, 0.1, 5), S.pbr("green_metal_rust", scale=1.0, tint=(0.35, 0.42, 0.42)), (0, 0.55, 0)).parent = r
    case = mat_simple("cn_case", (0.09, 0.10, 0.11), rough=0.35, metal=0.6, coat=0.4); trim = mat_simple("cn_trim", (0.55, 0.56, 0.58), rough=0.25, metal=1.0)
    drum = mat_simple("cn_drum", (0.90, 0.89, 0.84), rough=0.45); ink = mat_simple("cn_ink", (0.02, 0.02, 0.025), rough=0.5)
    rounded_box("cn_top", (1.10, 0.62, 0.26), 0.04, [case], r, loc=(0, 0.15, 0.335)); rounded_box("cn_bot", (1.10, 0.62, 0.34), 0.04, [case], r, loc=(0, 0.15, -0.375))
    for sx in (-0.505, 0.505):
        rounded_box("cn_side", (0.09, 0.62, 0.96), 0.03, [case], r, loc=(sx, 0.15, -0.02))
    S.box("cn_inside", (0.96, 0.02, 0.5), mat_simple("cn_dark", (0.01, 0.01, 0.01), rough=0.9), (0, 0.40, 0)).parent = r
    for sz in (0.208, -0.208):
        rounded_box("cn_trim", (0.96, 0.03, 0.014), 0.005, [trim], r, loc=(0, -0.165, sz))
    D = []
    for i in range(3):
        x = -0.30 + i * 0.30; e = root_at(f"drum{i}", (x, 0.12, 0)); e.parent = r
        cylinder(f"cn_d{i}", 0.27, 0.275, [drum], e, rot=(0, math.pi / 2, 0), segs=96)
        for k in range(10):
            h = bpy.data.objects.new(f"h{i}{k}", None); bpy.context.scene.collection.objects.link(h); h.parent = e; h.rotation_euler = (math.radians(36 * k), 0, 0)
            t = text_obj(f"n{i}{k}", str(k), 0.21, ink, (0, -0.2715, 0), FACE, parent=h, font=FH, extrude=0.0012)
        D.append(e)
    lamps = []
    white = mat_simple("cn_white", (0.92, 0.92, 0.90), rough=0.5, emit=(1, 1, 1), emit_strength=0.25)
    for sx, name, c in ((-0.26, "0 - 200", (0.05, 1.0, 0.25)), (0.26, "200 +", (1.0, 0.06, 0.03))):
        m = mat_simple("lamp_" + name, tuple(v * 0.25 for v in c), rough=0.12, emit=c, emit_strength=0.0, coat=1.0)
        cylinder("cn_bez", 0.052, 0.03, [trim], r, loc=(sx, -0.165, -0.32), rot=(math.pi / 2, 0, 0)); cylinder("cn_lamp", 0.042, 0.05, [m], r, loc=(sx, -0.17, -0.32), rot=(math.pi / 2, 0, 0))
        text_obj("cn_lbl", name, 0.075, white, (sx, -0.163, -0.445), FACE, parent=r, font=FH, extrude=0.001)
        L = bpy.data.lights.new("lampl_" + name, "POINT"); L.color = c; L.energy = 0; L.shadow_soft_size = 0.05
        lo = bpy.data.objects.new("lampl_" + name, L); bpy.context.scene.collection.objects.link(lo); lo.parent = r; lo.location = (sx, -0.42, -0.30)
        lamps.append((m, L))
    text_obj("cn_units", "UNITS", 0.10, white, (0, -0.163, 0.335), FACE, parent=r, font=FH, extrude=0.001)
    _area(r, (-1.6, -2.4, 1.8), (0, 0, 0), 1.6, 90, (1, 0.95, 0.88)); _area(r, (2.0, -1.5, 0.4), (0, 0, 0), 1.2, 35, (0.75, 0.85, 1))
    return r, D, lamps


def _area(parent, loc, look, size, energy, col):
    L = bpy.data.lights.new("ar", "AREA"); L.size = size; L.energy = energy; L.color = col
    o = bpy.data.objects.new("ar", L); bpy.context.scene.collection.objects.link(o); o.location = loc; S.aim(o, look); o.parent = parent
    return o


def rate_board(loc):
    """Wall board; the two old rates sit on flaps that turn over to the new rate."""
    r = root_at("board", loc)
    S.box("rb_wall", (7, 0.1, 5), S.pbr("plastered_wall_05", scale=0.7, paint=S.srgb((0.55, 0.72, 0.74)), paint_mix=0.65), (0, 0.12, 0)).parent = r
    fr = S.pbr("wood_table_worn", scale=0.8, tint=(0.55, 0.35, 0.22)); bd = mat_simple("rb_green", (0.018, 0.075, 0.052), rough=0.75, bump=0.1)
    S.box("rb_bd", (1.70, 0.05, 1.50), bd, (0, 0.03, 0)).parent = r
    for sx in (-0.88, 0.88):
        S.box("rb_f", (0.08, 0.10, 1.66), fr, (sx, 0.01, 0)).parent = r
    for sz in (-0.79, 0.79):
        S.box("rb_f", (1.84, 0.10, 0.08), fr, (0, 0.01, sz)).parent = r
    chalk = mat_simple("rb_chalk", (0.90, 0.90, 0.84), rough=0.8, emit=(1, 1, 0.92), emit_strength=0.12)
    g = mat_simple("rb_g", (0.10, 0.75, 0.28), rough=0.4, emit=(0.10, 0.9, 0.3), emit_strength=0.35); rd = mat_simple("rb_r", (0.95, 0.09, 0.05), rough=0.4, emit=(1, 0.08, 0.04), emit_strength=0.55)
    text_obj("rb_h", "RATE  /  UNIT", 0.15, chalk, (0, -0.002, 0.60), FACE, parent=r, font=FH)
    flap = mat_simple("rb_flap", (0.04, 0.045, 0.05), rough=0.4, coat=0.3); FL = []
    for i, (lab, a, b) in enumerate((("100 units", "₹3.40", "₹5.10"), ("100 units", "₹4.80", "₹5.10"), ("+1 unit", "₹7.70", None))):
        z = 0.26 - i * 0.38
        text_obj(f"rb_l{i}", lab, 0.125, chalk, (-0.44, -0.002, z), FACE, parent=r, font=FM)
        e = root_at(f"flap{i}", (0.40, -0.05, z)); e.parent = r
        rounded_box(f"rb_flap{i}", (0.72, 0.03, 0.30), 0.012, [flap], e)
        text_obj(f"rb_a{i}", a, 0.215, g if b else rd, (0, -0.0165, 0), FACE, parent=e, font=FH, extrude=0.002)
        if b:
            text_obj(f"rb_b{i}", b, 0.215, rd, (0, 0.0165, 0), (-math.pi / 2, 0, 0), parent=e, font=FH, extrude=0.002)
        FL.append(e)
    tube = mat_simple("rb_tube", (1, 1, 1), emit=(1, 0.97, 0.9), emit_strength=6.0)
    cylinder("rb_tl", 0.018, 1.3, [tube], r, loc=(0, -0.12, 1.05), rot=(0, math.pi / 2, 0)); rounded_box("rb_tb", (1.4, 0.05, 0.07), 0.01, [mat_simple("rb_tbm", (0.8, 0.8, 0.78), rough=0.5)], r, loc=(0, -0.05, 1.07))
    _area(r, (0, -1.3, 1.7), (0, 0, 0), 1.4, 60, (1, 0.97, 0.9))
    return r, FL


def geyser(loc):
    r = root_at("bath", loc)
    tile = mat_simple("bt_tile", (0.72, 0.82, 0.86), rough=0.15, coat=0.6); grout = mat_simple("bt_grout", (0.55, 0.60, 0.62), rough=0.8)
    S.box("bt_wall", (5, 0.1, 4), grout, (0, 0.06, 1.6)).parent = r
    B = S.Batch("bt_tiles")
    for i in range(16):
        for k in range(13):
            B.add((0.294, 0.02, 0.294), tile, (-2.25 + i * 0.3, 0.005, 0.15 + k * 0.3))
    B.build(r); S.box("bt_floor", (5, 3, 0.1), S.pbr("square_tiles_03", scale=0.6), (0, -1.5, -0.05)).parent = r
    w = mat_simple("gy_white", (0.88, 0.88, 0.87), rough=0.22, coat=0.7); gr = mat_simple("gy_grey", (0.35, 0.37, 0.40), rough=0.35)
    chrome = mat_simple("gy_chrome", (0.75, 0.76, 0.78), rough=0.12, metal=1.0)
    cylinder("gy_body", 0.21, 0.52, [w], r, loc=(0, -0.24, 2.0), segs=64); cylinder("gy_top", 0.21, 0.05, [w], r, loc=(0, -0.24, 2.285), segs=64, r2=0.17)
    cylinder("gy_bot", 0.17, 0.05, [gr], r, loc=(0, -0.24, 1.715), segs=64, r2=0.21); cylinder("gy_band", 0.212, 0.03, [gr], r, loc=(0, -0.24, 1.80), segs=64)
    led = mat_simple("gy_led", (0.6, 0.03, 0.02), rough=0.1, emit=(1, 0.04, 0.01), emit_strength=2.5)
    cylinder("gy_l", 0.014, 0.02, [led], r, loc=(0, -0.45, 1.90), rot=(math.pi / 2, 0, 0)); cylinder("gy_k", 0.032, 0.03, [chrome], r, loc=(0.0, -0.455, 1.99), rot=(math.pi / 2, 0, 0))
    for sx, c in ((-0.07, (0.6, 0.05, 0.04)), (0.07, (0.05, 0.15, 0.6))):
        smooth_tube(f"gy_p{sx}", [(sx, -0.24, 1.70), (sx, -0.23, 1.58), (sx * 1.1, -0.12, 1.50), (sx * 1.1, -0.03, 1.46)], 0.011, [chrome], r)
        cylinder("gy_ring", 0.017, 0.02, [mat_simple(f"gy_c{sx}", c, rough=0.4)], r, loc=(sx, -0.24, 1.685))
    smooth_tube("tap", [(0, -0.01, 0.95), (0, -0.14, 0.96), (0, -0.20, 0.94), (0, -0.21, 0.88)], 0.014, [chrome], r); cylinder("tap_h", 0.03, 0.02, [chrome], r, loc=(0, -0.10, 1.0))
    wat = mat_simple("water", (0.72, 0.84, 0.90), rough=0.05, coat=1.0, alpha=0.55); cylinder("stream", 0.008, 0.60, [wat], r, loc=(0, -0.21, 0.58), segs=16)
    cylinder("bucket", 0.13, 0.30, [mat_simple("bk", (0.03, 0.18, 0.60), rough=0.35, coat=0.3)], r, loc=(0, -0.21, 0.15), segs=48, r2=0.17); cylinder("bk_w", 0.158, 0.004, [wat], r, loc=(0, -0.21, 0.303), segs=48)
    _area(r, (-1.0, -2.0, 2.9), (0, 0, 1.5), 1.3, 70, (1, 0.96, 0.9))
    return r


def ac_unit(parent, loc):
    """Split AC on the back wall, faces +Y. Returns (display digits: 2 dicts)."""
    r = root_at("ac", loc); r.parent = parent; r.rotation_euler = (0, 0, math.pi)     # local -Y faces the room
    w = mat_simple("ac_white", (0.86, 0.87, 0.87), rough=0.25, coat=0.5); dk = mat_simple("ac_dark", (0.03, 0.03, 0.035), rough=0.6)
    rounded_box("ac_b", (0.90, 0.21, 0.29), 0.035, [w], r, loc=(0, -0.105, 0)); rounded_box("ac_v", (0.78, 0.06, 0.035), 0.008, [dk], r, loc=(0, -0.19, -0.128))
    fl = rounded_box("ac_f", (0.78, 0.085, 0.008), 0.003, [w], r, loc=(0, -0.235, -0.150), rot=(math.radians(28), 0, 0))
    dm = mat_simple("ac_disp", (0.3, 0.9, 1.0), emit=(0.35, 0.9, 1.0), emit_strength=5.0)
    return [lcd_digit(f"acd{i}", 0.024, 0.048, dm, r, (0.27 + i * 0.040, -0.2125, 0.02)) for i in range(2)]


def set_ac(D, v, frame):
    for o, ch in zip(D, f"{v:02d}"):
        for k, q in o.items():
            q.hide_render = k not in SEG[int(ch)]; q.keyframe_insert("hide_render", frame=frame)


def ceiling_fan(parent, loc):
    r = root_at("fan", loc); r.parent = parent
    br = mat_simple("fan_br", (0.22, 0.12, 0.07), rough=0.35, coat=0.4); cylinder("fan_rod", 0.012, 0.26, [br], r, loc=(0, 0, 0.13)); 
    s = root_at("fan_spin", (0, 0, 0)); s.parent = r; cylinder("fan_hub", 0.10, 0.09, [br], s)
    for k in range(3):
        e = root_at(f"bl{k}", (0, 0, 0)); e.parent = s; e.rotation_euler = (0, 0, k * 2 * math.pi / 3)
        rounded_box(f"blade{k}", (0.52, 0.13, 0.008), 0.003, [br], e, loc=(0.36, 0, 0), rot=(math.radians(10), 0, 0))
    return s
