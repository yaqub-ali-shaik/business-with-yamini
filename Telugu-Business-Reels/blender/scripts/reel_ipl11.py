"""Reel 11: Sun TV bought SRH for 85 cr a year; cricket now brings it about 660 cr a year.
Blender -b --python reel_ipl11.py -- keys|all|t:1.0,2.0  [samples]
One stadium that switches day (2012, empty) / night (now, packed) by keyframes.
"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, cricket, home
from auto import mat_simple, cylinder, rounded_box
from props import img_mat, quad, glass_tower
import auction as AU

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
t_build = time.time()
FPS = 30
UI = os.path.join(S.ROOT, "assets", "ui")
SH = {"bldg": 0.0, "sign": 2.40, "day": 4.98, "daylow": 8.0, "lights": 10.9, "aerial": 14.2, "sec": 20.45, "srh": 25.1,
      "bcam": 27.1, "boards": 30.3, "fans": 33.3, "queue": 36.4, "cta": 40.3, "end": 44.8}
SWITCH = 13.3                                   # floodlights come on ("SRH వచ్చింది")
ORDER = list(SH.keys())
CUTS = [SH[k] for k in ORDER]
DUR = SH["end"]; N = int(round(DUR * FPS))
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N

# ---------------- stadium (night build) + day switch ----------------
P = cricket.stadium("srh")
A, B = cricket.A, cricket.B
top_s, top_z = P["top"]; rowgeo = P["rowgeo"]
CROWD = bpy.data.objects["crowd"]
led = bpy.data.materials["led"]
for nd in led.node_tree.nodes:
    if nd.type == "TEX_IMAGE":
        nd.image = bpy.data.images.load(os.path.join(UI, "led_srhsun.png"), check_existing=True); LEDTEX = nd
    if nd.type == "MAPPING":
        LEDMAP = nd
# LED boards: mix the picture with black so they can be switched off
nt = led.node_tree; bsdf = nt.nodes["Principled BSDF"]
mixo = nt.nodes.new("ShaderNodeMix"); mixo.data_type = "RGBA"; mixo.inputs["B"].default_value = (0.01, 0.01, 0.012, 1)
nt.links.new(LEDTEX.outputs["Color"], mixo.inputs["A"])
nt.links.new(mixo.outputs["Result"], bsdf.inputs["Base Color"]); nt.links.new(mixo.outputs["Result"], bsdf.inputs["Emission Color"])
LEDOFF = mixo.inputs["Factor"]
EMITS = []
for name, night_val in (("led", 2.2), ("roof_lamp", 6.0), ("facade_light", 4.0), ("city_win", 1.2)):
    m = bpy.data.materials.get(name)
    if m:
        EMITS.append((m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], night_val))
FLOODS = [bpy.data.objects[f"flood{k}"].data for k in range(6)]
SUN = S.sun(elev=55, azim=40, energy=0.0)
w = sc.world; wn = w.node_tree.nodes; wl = w.node_tree.links
env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(S.HDRI, "kloofendal_48d_partly_cloudy_puresky_2k.hdr"), check_existing=True)
bg2 = wn.new("ShaderNodeBackground"); wl.new(env.outputs[0], bg2.inputs[0]); bg2.inputs[1].default_value = 1.0
mixs = wn.new("ShaderNodeMixShader"); out = wn["World Output"]
wl.new(wn["Background"].outputs[0], mixs.inputs[1]); wl.new(bg2.outputs[0], mixs.inputs[2]); wl.new(mixs.outputs[0], out.inputs["Surface"])
DAYMIX = mixs.inputs[0]

BIG = {}
for n in ("big_srh", "big_sec"):
    root, scr = cricket.big_screen(os.path.join(UI, n + ".png"), (0, -B * 1.19, top_z + 10.0), math.pi)
    BIG[n] = scr

# broadcast camera with a red tally light
bc = bpy.data.objects.new("bcam", None); sc.collection.objects.link(bc); bc.location = (8.0, 66.0, 3.2); bc.rotation_euler = (0, 0, math.radians(185))
dark = mat_simple("bc_body", (0.05, 0.05, 0.055), rough=0.4, metal=0.4)
grey = mat_simple("bc_grey", (0.35, 0.36, 0.38), rough=0.4, metal=0.6)
rounded_box("bc_box", (0.32, 0.55, 0.34), 0.03, [dark], bc, loc=(0, 0.05, 1.45))
cylinder("bc_lens", 0.11, 0.62, [grey], bc, loc=(0, -0.48, 1.47), rot=(math.pi / 2, 0, 0))
for k in range(3):
    a = k * 2 * math.pi / 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.4, location=(0.32 * math.cos(a), 0.32 * math.sin(a), 0.62))
    leg = bpy.context.object; leg.rotation_euler = (0.22 * math.sin(a), -0.22 * math.cos(a), 0); leg.data.materials.append(grey); leg.parent = bc
cylinder("bc_head", 0.09, 0.14, [grey], bc, loc=(0, 0, 1.25))
tally = mat_simple("tally", (1, 0.05, 0.03), emit=(1, 0.05, 0.03), emit_strength=20.0)
rounded_box("bc_tally", (0.04, 0.03, 0.025), 0.005, [tally], bc, loc=(0.0, -0.12, 1.64))
S.box("bc_platform", (3.0, 3.0, 3.2), S.pbr("dirty_concrete", scale=0.3, tint=(0.3, 0.3, 0.32)), (8.0, 66.0, 1.6))
bpy.context.view_layer.update(); BCB = bpy.data.objects["bc_box"].matrix_world.translation.copy()


def stand_pt(k, ang, dz=0.0, out=0.0):
    s_, z_ = rowgeo(k)
    return (A * (s_ + out) * math.cos(ang), B * (s_ + out) * math.sin(ang), z_ + dz)


# fans in the lower stand, one with a flag
FANS = []
ANG = -1.95
for i, (k, ang, skin) in enumerate(((2, ANG, "indian_male_young/indian_male_young.mhmat"), (2, ANG + 0.022, "indian_male_mid/indian_male_mid.mhmat"),
                                     (3, ANG + 0.008, "indian_male_young/indian_male_young.mhmat"))):
    s_, z_ = rowgeo(k)
    x, y = A * (s_ + 0.006) * math.cos(ang), B * (s_ + 0.006) * math.sin(ang)
    r, ob, T_ = cricket.player("srh", f"fan{i}", skin=skin, age=0.38 + 0.1 * i)
    ob.location = (x, y, z_); ob.rotation_euler = (0, 0, math.atan2(-x / A ** 2, y / B ** 2))
    FANS.append((r, ob, T_))
# the flag: a pole in fan1's right hand, cloth waved by a wave modifier
fr, fo, ft = FANS[1]
ft["R"].location = (-0.18, -0.12, 1.55); bpy.context.view_layer.update()
FLAG = bpy.data.objects.new("flag", None); sc.collection.objects.link(FLAG)
cylinder("flag_pole", 0.012, 1.6, [mat_simple("pole_blk", (0.05, 0.05, 0.05), rough=0.4)], FLAG, loc=(0, 0, 0.55))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=24, size=1.0)
cloth = bpy.context.object; cloth.name = "flag_cloth"; cloth.scale = (0.9, 0.6, 1); cloth.rotation_euler = (math.pi / 2, 0, 0)
cloth.location = (0.46, 0, 1.05); cloth.parent = FLAG
cloth.data.materials.append(img_mat("flag_img", os.path.join(UI, "flag_srh.png"), rough=0.8))
for poly in cloth.data.polygons:
    poly.use_smooth = True
wv = cloth.modifiers.new("wave", "WAVE"); wv.use_normal = True; wv.use_x = True; wv.use_y = False
wv.height = 0.05; wv.width = 0.35; wv.narrowness = 1.2; wv.speed = 0.04; wv.start_position_x = -0.6; wv.time_offset = -400
pb = fr.pose.bones["wrist.R"]; m = fr.matrix_world @ pb.matrix
FLAG.parent = fr; FLAG.parent_type = "BONE"; FLAG.parent_bone = "wrist.R"; bpy.context.view_layer.update()
FLAG.matrix_world = Matrix.Translation(m.translation) @ (fo.matrix_world.to_3x3().to_4x4())
ft["L"].location = (0.18, -0.2, 1.3)
r0, o0, t0_ = FANS[0]
R0_UP = ((0.24, -0.05, 1.95), (-0.24, -0.05, 1.95)); R0_DN = ((0.25, -0.2, 1.45), (-0.25, -0.2, 1.45))

# queue at a gate outside the stadium (back wall at -Y)
WY = -B * (top_s + 0.02)
orange = mat_simple("gate_orange", (1.0, 0.45, 0.08), emit=(1.0, 0.42, 0.06), emit_strength=5.0)
S.box("gate_l", (0.5, 0.6, 4.5), orange, (-2.2, WY - 0.3, 2.25)); S.box("gate_r", (0.5, 0.6, 4.5), orange, (2.2, WY - 0.3, 2.25))
S.box("gate_top", (4.9, 0.6, 0.6), orange, (0, WY - 0.3, 4.6))
S.box("gate_dark", (3.9, 0.2, 4.3), mat_simple("gate_in", (0.01, 0.01, 0.01), rough=0.9), (0, WY + 0.05, 2.15))
quad("gate_logo", 1.6, 1.07, img_mat("gate_flag", os.path.join(UI, "flag_srh.png"), rough=0.5, emit=1.2), None, (0, WY - 0.62, 5.9), (math.pi / 2, 0, 0))
S.box("gate_road", (40, 30, 0.04), mat_simple("gate_road", (0.05, 0.05, 0.055), rough=0.5, coat=0.2), (0, WY - 14, 0.0))
for sx in (-1, 1):
    S.box(f"rail{sx}", (0.05, 9.0, 1.0), mat_simple("rail", (0.5, 0.5, 0.52), metal=0.8, rough=0.3), (sx * 0.75, WY - 5.5, 0.5))
AU.light("gate_light", "AREA", (0, WY - 6, 7.5), 5000, size=6, col=(1.0, 0.8, 0.6), look=(0, WY - 5, 0))
AU.light("gate_rim", "AREA", (0, WY + 1.0, 4.5), 1500, size=4, col=(1.0, 0.55, 0.2), look=(0, WY - 6, 1))
Q = []
for i in range(6):
    r, ob, T_ = cricket.player("srh", f"q{i}", skin=("indian_male_young/indian_male_young.mhmat" if i % 2 == 0 else "indian_male_mid/indian_male_mid.mhmat"),
                               age=0.35 + 0.07 * (i % 3))
    ob.location = ((-0.12 + 0.24 * (i % 2)), WY - 2.0 - i * 0.85, 0.02); ob.rotation_euler = (0, 0, math.pi + (0.15 if i % 2 else -0.1))
    T_["L"].location = (0.2, -0.05, 0.85); T_["R"].location = (-0.2, -0.05, 0.85)
    Q.append((r, ob, T_))

# Sun TV building at night, far from the stadium
GX, GY = 3000.0, 0.0
S.box("g_ground", (400, 400, 0.04), mat_simple("g_road", (0.03, 0.03, 0.035), rough=0.6, coat=0.2), (GX, GY, 0))
glass_tower("hq", (GX, GY), size=(34, 22, 46))
win = mat_simple("hq_win", (1, 0.85, 0.6), emit=(1.0, 0.82, 0.55), emit_strength=0.7)
for fl in range(3, 15):
    for k in range(-5, 6):
        if (fl * 7 + k * 3) % 5:
            S.box(f"hw{fl}_{k}", (2.2, 0.1, 1.4), win, (GX + k * 2.9, GY - 11.06, fl * 3.1))
quad("hq_sign", 16.0, 9.0, img_mat("sign_sun", os.path.join(UI, "sign_suntv.png"), rough=0.4, emit=1.1), None, (GX, GY - 6.0, 54.0), (math.pi / 2, 0, 0))
S.box("hq_sign_frame", (16.6, 0.4, 9.6), mat_simple("sign_frame", (0.05, 0.05, 0.06), metal=0.5, rough=0.4), (GX, GY - 5.7, 54.0))
for k, (x, y, h) in enumerate(((-55, 20, 60), (50, 30, 70), (-30, 70, 40), (40, -60, 25), (-60, -50, 30), (80, 10, 50))):
    glass_tower(f"tw{k}", (GX + x, GY + y), size=(20, 20, h))
AU.light("hq_up", "AREA", (GX, GY - 40, 6), 2.5e4, size=20, col=(0.7, 0.8, 1.0), look=(GX, GY, 30))
AU.light("hq_sign_l", "AREA", (GX, GY - 14, 50), 600, size=6, col=(1.0, 0.75, 0.4), look=(GX, GY - 6, 54))


# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def shot(T):
    for k in range(len(ORDER) - 1):
        if T < SH[ORDER[k + 1]]:
            a, b = SH[ORDER[k]], SH[ORDER[k + 1]]
            return ORDER[k], (T - a) / (b - a)
    return "cta", 1.0


def state(T):
    sh, u = shot(T)
    st = {"fstop": 8.0, "day": 0.0, "crowd": True, "led_off": 0.0, "big": "big_srh", "scroll": 0.0, "cheer": 0.0}
    if sh == "bldg":
        st["cam"] = (lerp((GX + 9, GY - 46, 1.7), (GX + 8, GY - 43, 1.7), u), (GX, GY, 36), 22)
    elif sh == "sign":
        st["cam"] = (lerp((GX + 4, GY - 34, 34), (GX + 3, GY - 30, 36), u), (GX, GY - 6, 53), 40)
    elif sh in ("day", "daylow"):
        st["day"] = 1.0; st["crowd"] = False; st["led_off"] = 1.0; st["big"] = None
        if sh == "day":
            c = stand_pt(32, -2.05 + 0.03 * u, 1.6); st["cam"] = (c, (0, 0, 0), 24)
        else:
            st["cam"] = ((4 - 3 * u, -26 + 4 * u, 1.1), (0, 10, 0.8), 28); st["fstop"] = 5.6
    elif sh == "lights":
        on = T >= SWITCH
        st["day"] = 0.0 if on else 0.55; st["crowd"] = on; st["led_off"] = 0.0 if on else 1.0; st["big"] = "big_srh" if on else None
        st["cam"] = ((-6 + u, -30, 1.4), (A * 1.05 * math.cos(-1.3), B * 1.05 * math.sin(-1.3), top_z + 4), 22)
    elif sh == "aerial":
        a = math.radians(-60 + 14 * u)
        st["cam"] = ((150 * math.cos(a), 150 * math.sin(a), 112), (0, 0, 0), 27)
    elif sh == "sec":
        st["day"] = 1.0; st["big"] = "big_sec"; st["led_off"] = 1.0
        st["cam"] = ((3, -32 - 3 * u, 6.0), (0, -B * 1.19, top_z + 9.0), 40)
    elif sh == "srh":
        st["cam"] = ((-2, -48 - 2 * u, 9.0), (0, -B * 1.19, top_z + 10.0), 55)
    elif sh == "bcam":
        st["cam"] = (tuple(BCB + Vector((1.1 + 0.15 * u, 1.5, 0.28))), tuple(BCB + Vector((-0.6, -1.2, -0.2))), 30); st["fstop"] = 2.2
    elif sh == "boards":
        a = -0.55 + 0.1 * u
        c = (A * 1.03 * math.cos(a), B * 1.03 * math.sin(a), 0.6)
        lk = (A * 1.06 * math.cos(a + 0.18), B * 1.06 * math.sin(a + 0.18), 0.5)
        st["cam"] = (c, lk, 28); st["fstop"] = 4.0; st["scroll"] = 0.12 * u
    elif sh == "fans":
        st["cheer"] = 1.0
        c = stand_pt(2, ANG + 0.03, 1.55, -0.014); lk = stand_pt(2, ANG + 0.008, 1.5)
        st["cam"] = ((c[0] - 0.1 * u, c[1], c[2]), lk, 32); st["fstop"] = 2.8
    elif sh == "queue":
        st["cam"] = ((0.9 - 0.4 * u, WY - 9.5 + 1.2 * u, 1.6), (0, WY - 1.0, 2.0), 30); st["fstop"] = 4.0
    else:
        st["cheer"] = 1.0
        c = stand_pt(4, ANG + 0.02, 1.6)
        st["cam"] = ((c[0], c[1], c[2] + 0.2 * u), (0, 15, 0), 24); st["fstop"] = 8.0
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30); cam.data.dof.use_dof = True; sc.camera = cam
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    cl, lk, lens = st["cam"]
    cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(lk) - Vector(cl)).length; cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    d = st["day"]
    DAYMIX.default_value = d; DAYMIX.keyframe_insert("default_value", frame=f)
    SUN.data.energy = 4.0 * d; SUN.data.keyframe_insert("energy", frame=f)
    for L in FLOODS:
        L.energy = cricket.FLOOD * (1 - d) if d < 0.99 else 0.0; L.keyframe_insert("energy", frame=f)
    for inp, nv in EMITS:
        inp.default_value = nv * (1 - d); inp.keyframe_insert("default_value", frame=f)
    LEDOFF.default_value = st["led_off"]; LEDOFF.keyframe_insert("default_value", frame=f)
    LEDMAP.inputs["Location"].default_value[0] = -st["scroll"]; LEDMAP.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    CROWD.hide_render = not st["crowd"]; CROWD.keyframe_insert("hide_render", frame=f)
    for n, q in BIG.items():
        q.hide_render = (n != st["big"]); q.keyframe_insert("hide_render", frame=f)
    wave = 0.5 + 0.5 * math.sin(T * 7.0)
    for s_, (up, dn) in enumerate(zip(R0_UP, R0_DN)):
        t0_[("L", "R")[s_]].location = lerp(dn, up, st["cheer"] * (0.55 + 0.45 * wave))
        t0_[("L", "R")[s_]].keyframe_insert("location", frame=f)
    ft["R"].location = (-0.18, -0.12, 1.55 + 0.12 * st["cheer"] * math.sin(T * 4.0)); ft["R"].keyframe_insert("location", frame=f)
    for i, (r, ob, T_) in enumerate(Q):
        ob.rotation_euler[2] = math.pi + (0.15 if i % 2 else -0.1) + 0.06 * math.sin(T * 1.7 + i)
        ob.keyframe_insert("rotation_euler", frame=f)


def _top(o):
    while o.parent:
        o = o.parent
    return o


HEAVY = []
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVES") and o.parent and o.parent.type == "ARMATURE":
        subs = [m for m in o.modifiers if m.type == "SUBSURF"] if o.type == "MESH" else []
        HEAVY.append((o, _top(o), subs))
for f in range(1, N + 1):
    sc.frame_set(f)
    cpos = cam.matrix_world.translation
    for o, top, subs in HEAVY:
        dd = (top.matrix_world.translation - cpos).length
        far = dd > 90
        o.hide_render = far; o.keyframe_insert("hide_render", frame=f)
        for m in subs:
            m.show_render = (dd < 14) and not far
            m.keyframe_insert("show_render", frame=f)

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]} | {int(round(SWITCH * FPS))}
owners = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + [sc.world.node_tree] + list(bpy.data.materials)
for owner in owners:
    ad = getattr(owner, "animation_data", None)
    if owner in bpy.data.materials.values():
        ad = owner.node_tree.animation_data
    if not ad or not ad.action:
        continue
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "ipl11")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_ipl11.blend"))
which = args[0] if args else "keys"
if which == "all":
    frames = list(range(1, N + 1))
elif which == "keys":
    frames = []
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        frames += [int(a * FPS) + 2, int((a + b) / 2 * FPS) + 1, int(b * FPS) - 1]
elif which.startswith("t:"):
    frames = [int(float(v) * FPS) + 1 for v in which[2:].split(",")]
else:
    frames = [int(v) for v in which.split(",")]
t0 = time.time()
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    if not (which == "all" and os.path.exists(sc.render.filepath)):
        bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
