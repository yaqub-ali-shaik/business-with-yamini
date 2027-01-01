"""3D number motion graphics for the reels, rendered as a transparent overlay.
Blender -b --python numbers3d.py -- <reel> [all|t:1.2,4.0]
Writes out/num_<reel>/f####.png (only frames where a number is on screen, 1-based like the reel frames).
Every moment has its own move (drop, count-up, flip, push-in, slide, slam) so nothing repeats.
"""
import bpy, sys, os, math
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
import scene as S

args = sys.argv[sys.argv.index("--") + 1:]
REEL = args[0]
WHICH = args[1] if len(args) > 1 else "all"
FPS = 30
FONT = os.path.join(S.ROOT, "assets", "fonts", "NumHeavy.ttf")
FONT_M = os.path.join(S.ROOT, "assets", "fonts", "NumMedium.ttf")
R = "₹"

# kind, start, end, main text (final), sub text, height on screen (0 top .. 1 bottom), colour, extra
MOMENTS = {
    "c01": [
        dict(kind="count", a=3.02, b=4.60, main=R + "27 LAKHS", sub="PER YEAR, APPROX", y=0.21, num=27, fmt=R + "{} LAKHS"),
        dict(kind="drop", a=4.70, b=5.66, main="2025", sub="", y=0.155),
        dict(kind="flip", a=5.66, b=7.1667, main="2026", sub="", y=0.155, prev="2025"),
    ],
    "r08": [
        dict(kind="drop", a=1.12, b=3.78, main="10 SEC", sub="", y=0.20),
        dict(kind="count", a=4.66, b=6.72, main=R + "18 LAKH", sub="", y=0.20, num=18, fmt=R + "{} LAKH"),
        dict(kind="flip", a=6.72, b=7.50, main=R + "50 LAKH", sub="FINAL", y=0.20, prev=R + "18 LAKH"),
        dict(kind="count", a=12.78, b=16.94, main=R + "48,390 CR", sub="", y=0.17, num=48390, fmt=R + "{:,} CR",
             sub2=("/ 5 YEARS", 15.85)),
        dict(kind="slide", a=18.70, b=20.56, main=R + "118 CR", sub="/ MATCH", y=0.19),
        dict(kind="push", a=21.04, b=22.00, main=R + "49 LAKH", sub="/ BALL", y=0.19),
    ],
    "r09": [
        dict(kind="drop", a=4.58, b=8.22, main=R + "100", sub="", y=0.74, grow=(" – 125 CR", 5.50)),
        dict(kind="slide", a=10.54, b=12.42, main=R + "118 CR", sub="/ MATCH", y=0.18),
        dict(kind="slam", a=37.86, b=39.84, main="– " + R + "60 CR", sub="", y=0.20, col="red"),
    ],
    "r10": [
        dict(kind="drop", a=3.40, b=4.92, main=R + "28 CR", sub="", y=0.17),
        dict(kind="count", a=9.05, b=10.28, main=R + "18 CR", sub="", y=0.15, num=18, fmt=R + "{} CR"),
        dict(kind="slide", a=10.95, b=14.66, main=R + "10 CR", sub="", y=0.15),
        dict(kind="slam", a=27.60, b=28.98, main="– " + R + "28 CR", sub="", y=0.16, col="red"),
        dict(kind="push", a=42.40, b=43.38, main=R + "20 CR", sub="", y=0.16),
        dict(kind="drop", a=43.45, b=47.45, main=R + "20 CR", sub="", y=0.16, grow=("  <  " + R + "28 CR", 46.10)),
    ],
    "r11": [
        dict(kind="count", a=3.55, b=4.95, main=R + "85 CR", sub="/ YEAR", y=0.18, num=85, fmt=R + "{} CR"),
        dict(kind="push", a=4.98, b=7.90, main="2012", sub="", y=0.17),
        dict(kind="count", a=18.10, b=20.45, main=R + "660 CR", sub="/ YEAR", y=0.17, num=660, fmt=R + "{} CR"),
    ],
    "r12": [
        dict(kind="slam", a=7.38, b=8.78, main="0%", sub="INTEREST", y=0.20, col="red"),
        dict(kind="push", a=23.86, b=26.75, main="18%", sub="GST", y=0.10),
    ],
    "r13": [
        dict(kind="drop", a=3.12, b=4.48, main=R + "200", sub="SHOP", y=0.16),
        dict(kind="flip", a=4.48, b=5.06, main=R + "220", sub="APP", y=0.16, prev=R + "200"),
        dict(kind="slam", a=5.95, b=8.70, main="+" + R + "20", sub="", y=0.17, col="red"),
        dict(kind="count", a=25.95, b=27.88, main="80", sub="RESTAURANTS", y=0.20, num=80, fmt="{}"),
        dict(kind="push", a=29.05, b=31.92, main="8 / 10", sub="", y=0.17),
        dict(kind="drop", a=32.92, b=33.98, main="10%", sub="AVG", y=0.15),
        dict(kind="slide", a=35.30, b=36.78, main="30%+", sub="", y=0.13),
    ],
    "r16": [
        dict(kind="drop", a=1.02, b=2.46, main="+1 UNIT", sub="", y=0.13),
        dict(kind="slam", a=4.60, b=6.06, main="+" + R + "220", sub="", y=0.20, col="red"),
        dict(kind="push", a=7.58, b=9.92, main="200 UNITS", sub="", y=0.17),
        dict(kind="count", a=9.98, b=11.76, main=R + "930", sub="", y=0.17, num=930, fmt=R + "{}"),
        dict(kind="flip", a=12.12, b=13.96, main="201 UNITS", sub="", y=0.17, prev="200 UNITS"),
        dict(kind="slam", a=14.02, b=15.46, main=R + "1,150", sub="", y=0.17, col="red"),
        dict(kind="drop", a=25.80, b=27.30, main=R + "0", sub="", y=0.33),
        dict(kind="slide", a=28.68, b=29.80, main="200 UNITS", sub="", y=0.17),
        dict(kind="push", a=29.86, b=30.61, main=R + "0", sub="", y=0.17),
        dict(kind="slam", a=30.72, b=32.30, main="+1 UNIT", sub="", y=0.22, col="red"),
        dict(kind="slide", a=38.44, b=40.86, main="20 DAYS", sub="", y=0.15),
        dict(kind="count", a=41.44, b=42.96, main="130 UNITS", sub="", y=0.14, num=130, fmt="{} UNITS"),
    ],
    "r17": [
        dict(kind="drop", a=9.70, b=11.73, main=R + "15,000", sub="INSURANCE", y=0.17),
        dict(kind="push", a=11.80, b=13.30, main="14%", sub="INTEREST", y=0.17),
        dict(kind="slide", a=13.36, b=14.28, main="5 YEARS", sub="", y=0.17),
        dict(kind="drop", a=16.20, b=18.10, main=R + "15,000", sub="", y=0.17),
        dict(kind="flip", a=18.10, b=19.38, main=R + "20,941", sub="", y=0.17, prev=R + "15,000"),
        dict(kind="slam", a=21.40, b=22.78, main="+" + R + "5,941", sub="INTEREST", y=0.19, col="red"),
    ],
    "r18": [
        dict(kind="type", a=0.40, b=1.60, main="482916", sub="OTP", y=0.17, step=0.13, col="red"),
        dict(kind="slam", a=8.42, b=9.58, main="– " + R + "10,000", sub="", y=0.17, col="red"),
        dict(kind="count", a=9.80, b=12.38, main=R + "8,500", sub="UP TO", y=0.17, num=8500, fmt=R + "{:,}"),
        dict(kind="push", a=13.06, b=14.10, main=R + "25,000", sub="", y=0.235),
        dict(kind="drop", a=16.04, b=17.92, main=R + "50,000", sub="", y=0.16, grow=("+", 16.82)),
        dict(kind="slide", a=22.24, b=23.40, main="5 DAYS", sub="", y=0.13),
        dict(kind="flip", a=32.18, b=33.02, main="1930", sub="", y=0.15, prev="CALL"),
    ],
    "r19": [
        dict(kind="count", a=4.06, b=6.52, main="10 YEARS", sub="", y=0.17, num=10, fmt="{} YEARS"),
        dict(kind="count", a=10.54, b=13.38, main=R + "70,000 CR", sub="", y=0.17, num=70000, fmt=R + "{:,} CR"),
        dict(kind="drop", a=30.12, b=31.28, main=R + "0", sub="", y=0.14),
    ],
    "r20": [
        dict(kind="count", a=2.02, b=4.88, main=R + "16,660 CR", sub="", y=0.13, num=16660, fmt=R + "{:,} CR"),
        dict(kind="push", a=7.80, b=9.42, main="2008", sub="", y=0.17),
        dict(kind="drop", a=11.20, b=13.02, main=R + "450 CR", sub="", y=0.24),
        dict(kind="count", a=26.06, b=27.72, main=R + "545 CR", sub="/ YEAR", y=0.15, num=545, fmt=R + "{} CR"),
        dict(kind="slide", a=28.50, b=31.26, main=R + "16,660 CR", sub=R + "545 CR / YEAR", div=True, y=0.14),
        dict(kind="slam", a=31.34, b=32.62, main="30 YEARS", sub="", y=0.16),
        dict(kind="flip", a=35.72, b=36.94, main="10 TEAMS", sub="", y=0.13, prev="IPL"),
    ],
}[REEL]

S.reset()
sc = bpy.context.scene
sc.render.film_transparent = True
S.render_settings(1080, 1920, samples=16, fast=True, motion_blur=False)
sc.render.film_transparent = True

cam = S.camera(lens=50)
cam.location = (0, -10, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
sc.camera = cam
VH = 2 * 10 * math.tan(math.atan(18 / 50))       # visible height at the text plane (sensor fit = height)
VW = VH * 1080 / 1920

# reflections need something to reflect: a soft studio world (invisible, film is transparent)
if sc.world is None:
    sc.world = bpy.data.worlds.new("W")
sc.world.use_nodes = True
w = sc.world.node_tree
bg = w.nodes["Background"]
grad = w.nodes.new("ShaderNodeTexGradient"); tc = w.nodes.new("ShaderNodeTexCoord"); mp = w.nodes.new("ShaderNodeMapping")
ramp = w.nodes.new("ShaderNodeValToRGB")
mp.inputs["Rotation"].default_value = (0, -math.pi / 2, 0)
w.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); w.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
w.links.new(grad.outputs["Fac"], ramp.inputs["Fac"]); w.links.new(ramp.outputs["Color"], bg.inputs["Color"])
ramp.color_ramp.elements[0].color = (0.02, 0.02, 0.025, 1); ramp.color_ramp.elements[1].color = (1.0, 0.95, 0.85, 1)
bg.inputs[1].default_value = 1.0


def area(name, loc, size, energy, col=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA"); L.size = size; L.energy = energy; L.color = col
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; S.aim(o, (0, 0, 0))
    return o


area("key", (-4, -7, 6), 4, 1800, (1.0, 0.93, 0.82))
area("fill", (5, -8, -2), 6, 500, (0.8, 0.88, 1.0))
area("rim", (0, 5, 4), 5, 2500, (1.0, 0.85, 0.6))


def mat(name, base, metal, rough, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
    return m


GOLD = mat("gold", (1.0, 0.74, 0.30), 1.0, 0.22, 0.06)
RED = mat("red", (0.95, 0.12, 0.10), 0.6, 0.25, 0.25)
WHITE = mat("white", (0.95, 0.95, 0.95), 0.0, 0.35, 0.35)
fnt = bpy.data.fonts.load(FONT); fntm = bpy.data.fonts.load(FONT_M)


def text(name, body, size, m, f, extrude=0.09):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = f; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = extrude; cu.bevel_depth = 0.004 if (REEL == "r20" and name.startswith("sub")) else 0.014;   # thin edge keeps the dots of a divide sign apart
    cu.bevel_resolution = 3
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(m)
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


def width(o):
    bpy.context.view_layer.update()
    return o.dimensions.x


def ease(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3


def back(u, s=1.7):
    u = min(1.0, max(0.0, u)) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2


def build(m):
    col = RED if m.get("col") == "red" else GOLD
    full = m["main"] + (m["grow"][0] if "grow" in m else "")
    o = text("main", full, 1.0, col, fnt)
    sc_ = min(1.0, (VW * 0.86) / max(width(o), 1e-3))
    o.data.size = sc_
    so = text("sub", m["sub"], 0.30, WHITE, fntm, extrude=0.03) if m["sub"] else None
    s2 = text("sub2", m["sub2"][0], 0.34, WHITE, fntm, extrude=0.03) if "sub2" in m else None
    if m.get("div"):                                   # a divide sign from three parts: the font one closes up into a plus
        x = -width(so) / 2 - 0.24
        for nm, ch, sz, y in (("subd0", "\u2013", 0.46, 0.0), ("subd1", "\u2022", 0.26, 0.115), ("subd2", "\u2022", 0.26, -0.115)):
            c = text(nm, ch, sz, WHITE, fntm, extrude=0.03); c.data.align_y = "BOTTOM_BASELINE"; c.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
            bb = [sum(v[i] for v in c.bound_box) / 8 for i in range(3)]; c.parent = so; c.location = (x - bb[0], y - bb[1], 0)
    zc = VH / 2 - m["y"] * VH
    return o, so, s2, zc, sc_


def pose(m, T, parts):
    o, so, s2, zc, size = parts
    u = (T - m["a"]); k = m["kind"]
    body = m["main"]; loc = Vector((0, 0, zc)); rot = [math.pi / 2, 0, 0]; scl = 1.0
    if k == "drop":                                    # falls in from above with a little tilt, settles
        e = back(u / 0.45)
        loc.z = zc + (1 - e) * 2.2; rot[0] = math.pi / 2 + (1 - e) * 0.9
        rot[2] = 0.05 * math.sin(u * 1.3)
        if "grow" in m and T >= m["grow"][1]:
            body = m["main"] + m["grow"][0]
    elif k == "count":                                 # rolls up from zero
        e = ease(u / 0.9)
        body = m["fmt"].format(int(round(m["num"] * e)))
        scl = 0.85 + 0.15 * back(u / 0.35)
        rot[2] = -0.12 * (1 - ease(u / 1.2)) + 0.04 * math.sin(u * 0.9)
    elif k == "flip":                                  # the old number flips over to show the new one
        e = min(1.0, u / 0.32)
        if e < 0.5:
            body = m["prev"]; rot[0] = math.pi / 2 + e * math.pi
        else:
            rot[0] = math.pi / 2 - (1 - e) * math.pi
    elif k == "slide":                                 # slides in from the right with depth, slow drift
        e = back(u / 0.5, 1.2)
        loc.x = (1 - e) * VW * 1.1 - 0.08 * u; loc.y = (1 - e) * 3.0
        rot[2] = (1 - e) * -0.6 + 0.03 * math.sin(u)
    elif k == "push":                                  # comes at the camera, like the ball
        e = ease(u / 0.55)
        loc.y = 9.0 * (1 - e) - 1.2 + 0.4 * u
        scl = 1.0
    elif k == "slam":                                  # heavy hit down, short shake
        e = min(1.0, u / 0.18)
        loc.y = -6.5 * (1 - e * e)
        if u > 0.18:
            sh = math.exp(-(u - 0.18) * 9) * 0.06
            loc.x = sh * math.sin(u * 90); loc.z = zc + sh * math.cos(u * 77)
    elif k == "type":                                  # digits given away one by one
        c = min(len(m["main"]), 1 + int(u / m["step"])); body = m["main"][:c]; scl = 1 + 0.10 * math.exp(-(u % m["step"] if c < len(m["main"]) else u - m["step"] * (c - 1)) * 14)
        loc.x = -VW * 0.36 * (1 - c / len(m["main"]))
    out = m["b"] - T
    if out < 0.12:                                     # quick pop out before the cut
        scl *= max(0.0, out / 0.12) ** 0.6
    o.data.body = body
    o.location = loc; o.rotation_euler = rot; o.scale = (scl, scl, scl)
    bpy.context.view_layer.update()
    ztop = loc.z - o.dimensions.y * scl / 2 - 0.12
    if so:
        su = max(0.0, u - 0.25)
        so.location = (loc.x, loc.y, ztop - 0.22 + (1 - ease(su / 0.35)) * -0.3)
        so.scale = [scl * ease(su / 0.35)] * 3
        so.rotation_euler = rot
    if s2:
        su = max(0.0, T - m["sub2"][1])
        so2 = scl * ease(su / 0.3) if T >= m["sub2"][1] else 0.0
        s2.location = (loc.x + (1 - ease(su / 0.3)) * 1.2, loc.y, ztop - 0.3)
        s2.scale = [so2] * 3; s2.rotation_euler = rot


OUT = os.path.join(S.ROOT, "out", "num_" + REEL)
os.makedirs(OUT, exist_ok=True)
want = None
if WHICH.startswith("t:"):
    want = {int(float(v) * FPS) + 1 for v in WHICH[2:].split(",")}
n = 0
for m in MOMENTS:
    for ob in list(sc.objects):
        if ob.type == "FONT":
            bpy.data.objects.remove(ob)
    parts = build(m)
    f0, f1 = int(math.ceil(m["a"] * FPS)) + 1, int(m["b"] * FPS)
    for f in range(f0, f1 + 1):
        if want is not None and f not in want:
            continue
        T = (f - 1) / FPS
        pose(m, T, parts)
        sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True); n += 1
print("NUMBERS", REEL, n, "frames")
