"""Hyderabad commercial street kit. Road runs along X; y=0 is the road centre.
build_street(x0, x1, seed) builds road, kerbs, footpaths, both building rows, poles and wires."""
import bpy, bmesh, math, os, random
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder, tube, smooth_tube, _obj

ROAD_W = 4.6      # half width of the carriageway
PATH_W = 2.6      # footpath width
KERB_H = 0.16
FONT = __import__("bwy_paths").BOLD
FONT_N = __import__("bwy_paths").NARROW

SHOPS = [
    ("SRI LAKSHMI KIRANA & GENERAL STORES", (0.75, 0.05, 0.04), (1, 0.92, 0.2)),
    ("BALAJI MOBILES", (0.02, 0.18, 0.55), (1, 1, 1)),
    ("NEW HYDERABAD TIFFIN CENTRE", (0.05, 0.38, 0.12), (1, 0.95, 0.3)),
    ("VIJAYA MEDICAL & GENERAL", (0.9, 0.9, 0.88), (0.05, 0.35, 0.1)),
    ("RAJU XEROX & STATIONERY", (0.95, 0.65, 0.02), (0.6, 0.02, 0.02)),
    ("STAR HAIR SALOON", (0.08, 0.08, 0.1), (1, 0.85, 0.1)),
    ("AL-NOOR TEA & BAKERY", (0.55, 0.08, 0.35), (1, 1, 1)),
    ("SAI RAM HARDWARES", (0.0, 0.32, 0.45), (1, 0.95, 0.2)),
    ("MAHALAXMI SWEETS", (0.85, 0.35, 0.02), (1, 1, 0.95)),
    ("KRISHNA ELECTRICALS", (0.02, 0.1, 0.35), (1, 0.8, 0.1)),
    ("GANESH FANCY & GIFTS", (0.7, 0.1, 0.55), (1, 1, 1)),
    ("SRINIVASA RICE DEPOT", (0.1, 0.4, 0.15), (1, 1, 1)),
]
# plaster texture + tint pairs (Hyderabad: faded pastels, whitewash, ochre)
WALLS = [  # (texture, paint colour in sRGB) - Hyderabad pastels and whitewash
    ("yellow_plaster", (0.96, 0.86, 0.56)), ("white_plaster_rough_02", (0.93, 0.92, 0.88)),
    ("painted_plaster_wall", (0.62, 0.80, 0.90)), ("worn_plaster_wall", (0.95, 0.76, 0.74)),
    ("plastered_wall_05", (0.72, 0.88, 0.72)), ("rough_plaster_brick", (0.95, 0.72, 0.46)),
    ("white_plaster_rough_02", (0.78, 0.74, 0.92)), ("worn_plaster_wall", (0.98, 0.95, 0.80)),
    ("painted_plaster_wall", (0.55, 0.75, 0.68)), ("yellow_plaster", (0.98, 0.70, 0.30)),
]


def text_obj(name, txt, size, mat, loc, rot, parent=None, font=FONT, width=None, extrude=0.004):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = txt
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    ob.location = loc; ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    bpy.context.view_layer.update()
    if width and ob.dimensions.x > width:
        f = width / ob.dimensions.x
        cu.size = size * f
    return ob


OPEN = False      # True: every shutter up (busy street)
COUNTERS = None   # set to [] to add a counter to every shop and collect (top_centre, facing) for props
HERO = {}


def building(root, x, w, side, rng, shop_i, name=None, hero=False):
    """One building, front face on the footpath edge. side=+1 (left of road, y>0) or -1."""
    yf = side * (ROAD_W + PATH_W)               # facade plane
    depth = 9.0
    floors = rng.choice([2, 2, 3, 3, 3, 4])
    fh = 3.1
    H = floors * fh + 0.9
    tex, tint = rng.choice(WALLS)
    # slight random fade on the tint
    f = rng.uniform(0.9, 1.0)
    wall = S.pbr(tex, scale=0.8, paint=S.srgb(tuple(c * f for c in tint)), paint_mix=0.7)
    rot = (0, 0, 0 if side > 0 else math.pi)
    BT = S.Batch(f"building{shop_i}_{side}")
    # block
    BT.add((w - 0.06, depth, H - 3.1), wall, (x, yf + side * depth / 2, 3.1 + (H - 3.1) / 2))
    rec = 3.2 if hero else 1.2
    BT.add((w - 0.06, depth - rec, 3.1), wall, (x, yf + side * (rec + (depth - rec) / 2), 1.55))
    face = lambda dx, dz, out=0.0: (x + dx, yf - side * out, dz)
    dark = mat_simple("shop_dark", (0.02, 0.018, 0.016), rough=0.9)
    # ---- ground floor shop ----
    sw = w - 0.7
    if hero:
        HERO.update({"x": x, "w": w, "side": side, "yf": yf})
    if not hero:
        BT.add((sw, 0.2, 2.9), dark, face(0, 1.6, -1.15))
        BT.add((w - 0.2, 1.3, 0.04), S.pbr("square_tiles_03", scale=1.5), face(0, KERB_H + 0.02, -0.55))
        BT.add((sw * 0.8, 0.05, 0.04), mat_simple("tubelight", (1, 1, 1), emit=(1, 0.97, 0.92), emit_strength=6.0), face(0, 2.9, -0.7))
    if COUNTERS is not None and not hero:
        BT.add((sw * 0.42, 0.42, 0.85), mat_simple("counter_wood", (0.30, 0.18, 0.09), rough=0.6, coat=0.2), face(-sw * 0.18, KERB_H + 0.425, -0.42))
        COUNTERS.append((face(-sw * 0.18 + sw * 0.12, KERB_H + 0.85, -0.36), 0.0 if side > 0 else math.pi))
    # shelves with goods glimpsed inside (colour blocks in the dark)
    for k in (range(3) if not hero else []):
        BT.add((sw * 0.85, 0.05, 0.03), mat_simple("shelfwood", (0.2, 0.12, 0.06), rough=0.7), face(0, 0.9 + k * 0.55, -1.0))
        for g in range(int(sw / 0.25)):
            col = rng.choice([(0.6, 0.1, 0.05), (0.9, 0.7, 0.1), (0.1, 0.3, 0.6), (0.9, 0.9, 0.85), (0.1, 0.5, 0.2), (0.8, 0.3, 0.05)])
            BT.add((0.18, 0.04, rng.uniform(0.18, 0.4)), mat_simple(f"goodc{col}", col, rough=0.5),
                   face(-sw * 0.42 + g * 0.25 + 0.1, 0.92 + k * 0.55 + 0.12, -0.98))
    # rolling shutter, partly up (rolled drum + lowered part on some)
    shut = S.pbr(rng.choice(["painted_metal_shutter", "rusty_metal_shutter"]), scale=1.2)
    down = rng.choice([0.0, 0.0, 0.0, 0.5, 2.5])
    if hero or OPEN:
        down = 0.0
    cylinder(f"drum{shop_i}", 0.16, sw, [shut], root, loc=face(0, 2.95, 0.12), rot=(0, math.pi / 2, 0), segs=20)
    if down > 0:
        BT.add((sw, 0.03, down), shut, face(0, 2.85 - down / 2, 0.08))
    # side pillars
    for s in (-1, 1):
        BT.add((0.35, 1.4, 3.1), wall, face(s * (w / 2 - 0.2), 1.55, -0.5))
    # signboard
    name, bg, fg = name or SHOPS[shop_i % len(SHOPS)]
    BT.add((sw + 0.3, 0.08, 0.75), mat_simple(f"signbg{shop_i}", bg, rough=0.45, coat=0.4), face(0, 3.55, 0.2))
    text_obj(f"signtxt{shop_i}", name, 0.42, mat_simple(f"signfg{shop_i}", fg, rough=0.4), face(0, 3.57, 0.245), (math.pi / 2, 0, rot[2]),
             parent=root, width=sw * 0.95)
    # small phone number line under the name
    text_obj(f"signph{shop_i}", f"Cell: 9{rng.randint(100000000, 999999999)}", 0.11, mat_simple(f"signfg{shop_i}", fg, rough=0.4),
             face(0, 3.28, 0.245), (math.pi / 2, 0, rot[2]), parent=root, font=FONT_N)
    # awning slab (chajja) above the shop
    BT.add((w, 0.9, 0.08), wall, face(0, 4.05, 0.45))
    # ---- upper floors ----
    glass = mat_simple("win_glass", (0.05, 0.06, 0.07), rough=0.08, metal=0.0, coat=0.5)
    grill = mat_simple("grill", (0.12, 0.13, 0.12), rough=0.5, metal=0.6)
    frame = mat_simple("winframe", (0.85, 0.85, 0.82), rough=0.5)
    for f in range(1, floors):
        z0 = f * fh + 0.4
        nwin = max(1, int(w / 2.4))
        for k in range(nwin):
            wx = -w / 2 + (k + 0.5) * w / nwin
            ww = min(1.5, w / nwin - 0.6)
            BT.add((ww, 0.12, 1.3), glass, face(wx, z0 + 1.1, -0.02))
            BT.add((ww + 0.1, 0.06, 0.06), frame, face(wx, z0 + 0.42, 0.02))
            # iron grill bars
            for b in range(int(ww / 0.12)):
                BT.add((0.012, 0.012, 1.3), grill, face(wx - ww / 2 + 0.06 + b * 0.12, z0 + 1.1, 0.06))
            for b in range(3):
                BT.add((ww, 0.012, 0.012), grill, face(wx, z0 + 0.6 + b * 0.5, 0.06))
            # sunshade over each window
            BT.add((ww + 0.4, 0.5, 0.06), wall, face(wx, z0 + 1.9, 0.25))
            # AC unit on some
            if rng.random() < 0.3:
                BT.add((0.8, 0.3, 0.55), mat_simple("ac", (0.88, 0.88, 0.86), rough=0.4), face(wx + ww / 2 + 0.25, z0 + 0.35, 0.2))
        # balcony on some floors
        if rng.random() < 0.45:
            BT.add((w * 0.7, 1.1, 0.12), wall, face(0, z0 - 0.05, 0.55))
            for b in range(int(w * 0.7 / 0.15)):
                BT.add((0.015, 0.015, 0.9), grill, face(-w * 0.35 + b * 0.15, z0 + 0.45, 1.05))
            BT.add((w * 0.7, 0.04, 0.04), grill, face(0, z0 + 0.9, 1.05))
            if rng.random() < 0.5:  # clothes drying on the railing
                for c in range(3):
                    col = rng.choice([(0.7, 0.1, 0.1), (0.1, 0.2, 0.6), (0.9, 0.8, 0.2), (0.9, 0.9, 0.9), (0.2, 0.5, 0.3)])
                    BT.add((0.45, 0.01, 0.6), mat_simple(f"cl{col}", col, rough=0.9), face(-0.8 + c * 0.6, z0 + 0.62, 1.08))
    # parapet + water tank on the roof
    BT.add((w, 0.2, 0.9), wall, face(0, H - 0.45 + 0.45, 0.0))
    if rng.random() < 0.8:
        cylinder(f"tank{shop_i}", 0.55, 1.1, [mat_simple("tank_black", (0.02, 0.02, 0.022), rough=0.6, bump=0.05)], root,
                 loc=(x + rng.uniform(-w / 4, w / 4), yf + side * 3.0, H + 0.95), segs=24)
        BT.add((1.3, 1.3, 0.4), mat_simple("concrete_grey", (0.4, 0.39, 0.37), rough=0.9), (x, yf + side * 3.0, H + 0.2))

    BT.build(root)


def pole_wires(root, xs, side, rng):
    y = side * (ROAD_W + 0.35)
    conc = mat_simple("pole_concrete", (0.55, 0.54, 0.5), rough=0.85, bump=0.2)
    wire = mat_simple("wire", (0.01, 0.01, 0.01), rough=0.6)
    BT = S.Batch(f"poles{side}")
    tops = []
    for x in xs:
        cylinder(f"pole{side}{x}", 0.11, 9.0, [conc], root, loc=(x, y, 4.5), r2=0.07, segs=12)
        BT.add((0.12, 1.3, 0.1), conc, (x, y, 8.4))
        BT.add((0.12, 1.0, 0.1), conc, (x, y, 7.6))
        # transformer box / cable bundle on some
        if rng.random() < 0.3:
            BT.add((0.5, 0.4, 0.7), mat_simple("tfmr", (0.35, 0.38, 0.36), rough=0.6, metal=0.4), (x, y - side * 0.3, 5.2))
        tops.append(x)
    BT.build(root)
    for a, b in zip(tops[:-1], tops[1:]):
        for k, (dz, dy) in enumerate([(8.45, -0.55), (8.45, 0.55), (7.65, -0.4), (7.65, 0.4), (6.8, 0.15), (6.6, -0.1)]):
            sag = 0.35 + 0.25 * rng.random()
            pts = []
            for i in range(9):
                t = i / 8
                pts.append((a + (b - a) * t, y + dy, dz - sag * 4 * t * (1 - t)))
            smooth_tube(f"wire{side}{a}{k}", pts, 0.008 if k < 4 else 0.016, [wire], root)


def build_street(x0=-70, x1=70, seed=4, name="street", hero_x=None, special=None):
    """hero_x: the building on the +Y side covering this x gets a deep open shop (HERO holds its x, w).
    special: {(side, x): (name, bg, fg)} signboard overrides."""
    special = special or {}
    rng = random.Random(seed)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    L = x1 - x0; cx = (x0 + x1) / 2
    road = S.plane("road", (L, 2 * ROAD_W), S.pbr("worn_asphalt", scale=1.0, rough_mult=1.0), loc=(cx, 0, 0)); road.parent = root
    # faded centre dashes
    paint = mat_simple("road_paint", (0.75, 0.74, 0.68), rough=0.7, bump=0.2)
    BT = S.Batch("kerbs_dashes")
    for x in range(int(x0), int(x1), 6):
        BT.add((2.5, 0.12, 0.004), paint, (x, 0, 0.002))
    for side in (-1, 1):
        # kerb: black / white painted blocks
        for i, x in enumerate(range(int(x0), int(x1), 1)):
            col = (0.85, 0.85, 0.8) if i % 2 == 0 else (0.03, 0.03, 0.03)
            BT.add((0.98, 0.22, KERB_H), mat_simple(f"kerb{i % 2}", col, rough=0.8, bump=0.3), (x + 0.5, side * (ROAD_W + 0.11), KERB_H / 2))
        fp = S.box(f"footpath{side}", (L, PATH_W - 0.22, KERB_H), S.pbr("square_tiles_03", scale=0.9),
                   loc=(cx, side * (ROAD_W + 0.22 + (PATH_W - 0.22) / 2), KERB_H / 2)); fp.parent = root
        x = x0; i = 0 if side > 0 else 5
        while x < x1:
            w = rng.uniform(4.5, 7.5)
            nm = next((v for (sd, xt), v in special.items() if sd == side and x <= xt < x + w), None)
            hh = hero_x is not None and side > 0 and x <= hero_x < x + w
            building(root, x + w / 2, w, side, rng, i, name=(SHOPS[0] if hh else nm), hero=hh)
            x += w; i += 1
        pole_wires(root, list(range(int(x0) + 5, int(x1), 24)), side, rng)
    BT.build(root)
    return root
