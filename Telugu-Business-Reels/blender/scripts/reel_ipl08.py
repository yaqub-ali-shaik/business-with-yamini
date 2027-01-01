"""Reel 08: Ten seconds = 18 lakhs. A family watching IPL at home, cut with the floodlit stadium.
Blender -b --python reel_ipl08.py -- keys|all|t:1.0,2.0  [samples]
"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, cricket, home
from people import make_person
from props import phone
from auto import mat_simple, cylinder, rounded_box

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
t_build = time.time()
FPS = 30
DUR = 41.5
N = int(round(DUR * FPS))
UI = os.path.join(S.ROOT, "assets", "ui")
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N

# ---------------- stadium + players ----------------
P = cricket.stadium("srh")
bat_r, BAT, TB = cricket.player("srh", "bat1")
BAT.location = (0.35, -9.2, 0); BAT.rotation_euler = (0, 0, math.pi)
TB["L"].location = (0.02, -0.28, 0.86); TB["R"].location = (-0.04, -0.27, 0.80)
bpy.context.view_layer.update(); cricket.bat("bat", bat_r, "R"); cricket.helmet("helm", bat_r, "srh")
ns_r, NS, TN = cricket.player("srh", "nonstr", skin="indian_male_mid/indian_male_mid.mhmat")
bpy.context.view_layer.update(); cricket.bat("bat2", ns_r, "R"); cricket.helmet("helm2", ns_r, "srh")
bw_r, BW, TW = cricket.player("mi", "bowl1", skin="indian_male_mid/indian_male_mid.mhmat")
kp_r, KP, TK = cricket.player("mi", "keep1", skin="indian_male_young/indian_male_young.mhmat")
KP.location = (0.2, -12.0, 0); KP.rotation_euler = (0, 0, math.pi)
TK["L"].location = (0.18, -0.35, 0.75); TK["R"].location = (-0.18, -0.35, 0.75)
FIELD = []
for i, (x, y, skin) in enumerate(((24, -14, "indian_male_young/indian_male_young.mhmat"), (-22, 18, "indian_male_mid/indian_male_mid.mhmat"),
                                   (30, 26, "indian_male_young/indian_male_young.mhmat"))):
    r, ob, T_ = cricket.player("mi", f"field{i}", skin=skin)
    ob.location = (x, y, 0); ob.rotation_euler = (0, 0, math.atan2(-x, y) + math.pi)
    FIELD.append(ob)

# ball
red = mat_simple("ball_leather", (0.42, 0.03, 0.03), rough=0.35, coat=0.6)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.036, segments=32, ring_count=16); BALL = bpy.context.object; BALL.name = "ball"
BALL.data.materials.append(red); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_torus_add(major_radius=0.0362, minor_radius=0.0016, major_segments=48, minor_segments=6)
seam = bpy.context.object; seam.data.materials.append(mat_simple("seam", (0.9, 0.88, 0.8), rough=0.5)); seam.parent = BALL; seam.rotation_euler = (math.pi / 2, 0, 0)

# broadcast camera on a platform behind the bowler's end
bc = bpy.data.objects.new("bcam", None); sc.collection.objects.link(bc); bc.location = (8.0, 66.0, 3.2); bc.rotation_euler = (0, 0, math.radians(185))
dark = mat_simple("bc_body", (0.05, 0.05, 0.055), rough=0.4, metal=0.4)
grey = mat_simple("bc_grey", (0.35, 0.36, 0.38), rough=0.4, metal=0.6)
glass = mat_simple("bc_glass", (0.02, 0.02, 0.03), rough=0.05, metal=0.2, coat=1.0)
rounded_box("bc_box", (0.32, 0.55, 0.34), 0.03, [dark], bc, loc=(0, 0.05, 1.45))
cylinder("bc_lens", 0.11, 0.62, [grey], bc, loc=(0, -0.48, 1.47), rot=(math.pi / 2, 0, 0))
cylinder("bc_glass", 0.095, 0.01, [glass], bc, loc=(0, -0.795, 1.47), rot=(math.pi / 2, 0, 0))
rounded_box("bc_vf", (0.16, 0.12, 0.12), 0.02, [dark], bc, loc=(0.2, 0.25, 1.62))
tally = mat_simple("tally", (1, 0.05, 0.03), emit=(1, 0.05, 0.03), emit_strength=20.0)
rounded_box("bc_tally", (0.04, 0.03, 0.025), 0.005, [tally], bc, loc=(0.0, -0.12, 1.64))
for k in range(3):
    a = k * 2 * math.pi / 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.4, location=(0.32 * math.cos(a), 0.32 * math.sin(a), 0.62))
    leg = bpy.context.object; leg.rotation_euler = (0.22 * math.sin(a), -0.22 * math.cos(a), 0); leg.data.materials.append(grey); leg.parent = bc
cylinder("bc_head", 0.09, 0.14, [grey], bc, loc=(0, 0, 1.25))
bpy.context.view_layer.update(); BCB = bpy.data.objects["bc_box"].matrix_world.translation.copy()
S.box("bc_platform", (3.0, 3.0, 3.2), S.pbr("dirty_concrete", scale=0.3, tint=(0.4, 0.4, 0.42)), (8.0, 66.0, 1.6))

# ---------------- living room + family ----------------
HX, HY = 2000.0, 0.0
R = home.living_room((HX, HY))
TVS = R["tv_screens"]; TVL = R["tv_light"]
DAD = {"name": "dad", "age": 0.72, "weight": 0.62, "muscle": 0.5, "skin": "indian_male_mid/indian_male_mid.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
       "clothes": ["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"]}
SON = {"name": "son", "age": 0.32, "weight": 0.45, "muscle": 0.5, "skin": "indian_male_young/indian_male_young.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo",
       "clothes": ["male_casualsuit06/male_casualsuit06.mhclo", "shoes06/shoes06.mhclo"]}
_, DADR = make_person(DAD); TD = home.seat(DADR, R["seats"][0][:2])
_, SONR = make_person(SON); cricket.apply_kit(SONR, "srh"); TS = home.seat(SONR, R["seats"][2][:2])
D_LAP_R = tuple(TD["R"].location); D_PHONE_R = (-0.04, -0.30, 1.00)
# dad's phone: attach to his right wrist while the hand is raised, screen toward his eyes
TD["R"].location = D_PHONE_R; bpy.context.view_layer.update()
PH, PH_SCR = phone("dadphone", os.path.join(UI, "phone_feed.png"), emit=1.4)
pb = DADR.pose.bones["wrist.R"]; m = DADR.matrix_world @ pb.matrix
pw = m.translation; d = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
eye = DADR.matrix_world @ Vector((0, -0.07, 1.20)) if False else (TD["root"].matrix_world @ Vector((0, -0.02, 1.22)))
c = pw + d * 0.07
c = c + (eye - c).normalized() * 0.04
PH.parent = DADR; PH.parent_type = "BONE"; PH.parent_bone = "wrist.R"; bpy.context.view_layer.update()
PH.matrix_world = Matrix.Translation(c) @ home.basis(eye - c, Vector((0, 0, 1))).to_4x4()
TD["R"].location = D_LAP_R; bpy.context.view_layer.update()
PHL = bpy.data.lights.new("phone_glow", "AREA"); PHL.size = 0.12; PHL.energy = 0.0; PHL.color = (0.7, 0.8, 1.0)
PHLO = bpy.data.objects.new("phone_glow", PHL); sc.collection.objects.link(PHLO); PHLO.parent = PH; PHLO.location = (0, 0, 0.02)

# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return tuple(lerp(x, y, u) for x, y in zip(a, b))


def keys(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            return lerp(v0, v1, ss(t0, t1, t))
    return ks[-1][1]


def H(x, y, z):   # living-room local -> world
    return (HX + x, HY + y, z)


TV_COL = {"tv_match": (0.55, 0.85, 0.55), "tv_ad1": (1.0, 0.22, 0.18), "tv_ad2": (0.35, 0.5, 1.0), "tv_ad3": (1.0, 0.68, 0.25)}
CUTS = [0, 3.82, 5.52, 7.52, 11.02, 16.96, 20.58, 22.02, 25.02, 27.0, 29.5, 33.16, 36.24, DUR]
B_HOME = (0.6, 9.6, 0.0)      # bowler at the crease end, facing -Y
BW_REST = {"L": (0.21, 0.02, 0.80), "R": (-0.21, 0.02, 0.80)}


def bowler_arm(t, t0):
    """Delivery: R arm back-up -> over the top -> across the body. t0 = release time."""
    R_ = keys(t, [(t0 - 0.55, (-0.22, 0.38, 1.55)), (t0 - 0.2, (-0.20, 0.25, 2.05)), (t0, (-0.15, -0.20, 2.05)),
                  (t0 + 0.35, (0.18, -0.55, 1.05)), (t0 + 1.4, (0.25, -0.35, 0.95))])
    L_ = keys(t, [(t0 - 0.55, (0.30, -0.45, 1.75)), (t0 - 0.1, (0.32, -0.35, 1.5)), (t0 + 0.35, (0.28, 0.15, 0.95)), (t0 + 1.4, (0.22, 0.05, 0.85))])
    return L_, R_


def state(T):
    st = {"tv": "tv_match", "cam": None, "fstop": 8.0, "ball": (0, 300, -5), "ball_rot": 0.0, "led_off": T * 0.02,
          "bw": (B_HOME[0], B_HOME[1] + 1.2, 0.0), "bwL": BW_REST["L"], "bwR": BW_REST["R"],
          "bat": (0.35, -9.2, math.pi), "batL": (0.02, -0.28, 0.86), "batR": (-0.04, -0.27, 0.80),
          "ns": (-1.3, 10.5, math.pi), "dadR": D_LAP_R, "phone_on": 0.0, "tv_e": 60.0}
    if T < 3.82:                                   # S1: family from behind the sofa, match -> ad at "ad"
        st["tv"] = "tv_match" if T < 1.42 else "tv_ad1"
        u = T / 3.82
        st["cam"] = (H(0.0, -2.42 + 0.3 * u, 1.48), H(0.0, 2.4, 1.12), 19); st["fstop"] = 4.0
    elif T < 5.52:                                 # S2a: TV close, the ad playing
        st["tv"] = "tv_ad1"; u = (T - 3.82) / 1.7
        st["cam"] = (H(0.22, 0.55 - 0.12 * u, 1.25), H(0.08, 2.35, 1.3), 36); st["fstop"] = 2.8
    elif T < 7.52:                                 # S2b: final night, the packed ground from the rope
        u = (T - 5.52) / 2.0
        st["cam"] = ((32 - 3 * u, -52 + 2 * u, 1.7), (-14, 38, 11), 22)
    elif T < 11.02:                                # S3a: the broadcast camera, tally light on
        u = (T - 7.52) / 3.5
        st["cam"] = (tuple(BCB + Vector((1.1 + 0.15 * u, 1.6, 0.25))), tuple(BCB + Vector((-0.6, -1.2, -0.25))), 30); st["fstop"] = 2.2
    elif T < 16.96:                                # S3b: the whole stadium from above, slow drift
        a = math.radians(-60 + 9 * (T - 11.02) / 5.94)
        st["cam"] = ((150 * math.cos(a), 150 * math.sin(a), 118), (0, 0, 0), 27)
    elif T < 20.58:                                # S4: broadcast angle, one delivery
        t0 = 18.0
        run = ss(16.96, t0, T)
        st["bw"] = (B_HOME[0], B_HOME[1] + 4.0 * (1 - run) - 1.2 * ss(t0, t0 + 0.8, T), 0.0)
        st["bwL"], st["bwR"] = bowler_arm(T, t0)
        if T >= t0:
            k = T - t0
            if k < 0.32:
                y = lerp(st["bw"][1] - 0.4, -4.6, k / 0.32); z = lerp(2.05, 0.04, (k / 0.32) ** 1.3)
            elif k < 0.55:
                kk = (k - 0.32) / 0.23; y = lerp(-4.6, -8.55, kk); z = 0.04 + 0.62 * math.sin(kk * math.pi / 2)
            else:
                kk = min(1.0, (k - 0.55) / 1.6); y = lerp(-8.55, -6.2, 1 - (1 - kk) ** 2); z = 0.04 + max(0.0, 0.62 * (1 - kk * 4))
            st["ball"] = (0.18, y, max(0.036, z)); st["ball_rot"] = k * 40
        else:
            hand = BW.matrix_world.translation
            st["ball"] = (st["bw"][0] - 0.2, st["bw"][1] + 0.25, -5)
        blk = ss(t0 + 0.3, t0 + 0.55, T)
        st["batL"] = lerp((0.02, -0.28, 0.86), (0.05, -0.45, 0.70), blk); st["batR"] = lerp((-0.04, -0.27, 0.80), (0.0, -0.44, 0.62), blk)
        u = (T - 16.96) / 3.62
        st["cam"] = ((0.4, 34.0 - 2.0 * u, 4.2), (0.0, -2.0, 1.2), 85 + 15 * u)
    elif T < 22.02:                                # S5: the ball, slow motion, toward the lens
        k = (T - 20.58) / 1.44
        st["bw"] = (B_HOME[0], B_HOME[1] - 1.2, 0.0); st["bwL"], st["bwR"] = (0.22, 0.05, 0.85), (0.25, -0.35, 0.95)
        st["ball"] = (0.12, lerp(4.2, -1.6, k), lerp(1.55, 0.75, k)); st["ball_rot"] = k * 9
        st["cam"] = ((0.05, -3.4, 0.55), (0.12, 1.4, 1.05), 55); st["fstop"] = 1.8
    elif T < 25.02:                                # S6: the ad boards, sliding along
        u = (T - 22.02) / 3.0
        a = math.radians(-120 + 6 * u)
        bx, by = cricket.A * 1.07 * math.cos(a), cricket.B * 1.07 * math.sin(a)
        ix, iy = cricket.A * 0.95 * math.cos(a + 0.05), cricket.B * 0.95 * math.sin(a + 0.05)
        st["cam"] = ((ix, iy, 0.75), (bx, by, 0.55), 30); st["fstop"] = 2.8
    elif T < 27.0:                                 # S7a: over done, the batters meet mid-pitch
        st["bat"] = (0.35, -0.9, math.pi * 0.5); st["ns"] = (-0.35, 0.9, -math.pi * 0.5)
        st["batL"] = (0.21, 0.02, 0.80); st["batR"] = (-0.12, -0.12, 0.95)
        st["bw"] = (6.0, 16.0, math.radians(160)); st["bwL"], st["bwR"] = BW_REST["L"], BW_REST["R"]
        u = (T - 25.02) / 1.98
        st["cam"] = ((9.5 - 0.6 * u, -3.5, 1.6), (0.0, 0.0, 1.3), 50); st["fstop"] = 2.8
    elif T < 29.5:                                 # S7b: the TV, ads one after another
        st["tv"] = "tv_ad1" if T < 28.0 else ("tv_ad2" if T < 28.78 else "tv_ad3")
        u = (T - 27.0) / 2.5
        st["cam"] = (H(-0.9, -0.35 + 0.1 * u, 1.25), H(0.0, 2.35, 1.3), 35); st["fstop"] = 4.0
    elif T < 33.16:                                # S8: the family's faces in the TV light
        st["tv"] = "tv_ad3"; u = (T - 29.5) / 3.66
        st["cam"] = (H(0.05, 1.7 - 0.35 * u, 1.12), H(0.0, -1.2, 1.12), 32); st["fstop"] = 2.8
    elif T < 36.24:                                # S9: the son, close, ads flicker on his face
        st["tv"] = "tv_ad3" if T < 34.42 else "tv_ad1"
        u = (T - 33.16) / 3.08
        st["cam"] = (H(0.25, -0.2 - 0.06 * u, 1.13), H(0.46, -1.2, 1.13), 70); st["fstop"] = 2.0
    else:                                          # S10: dad picks up his phone
        st["tv"] = "tv_ad2"
        lift = ss(37.9, 38.8, T)
        st["dadR"] = lerp(D_LAP_R, D_PHONE_R, lift); st["phone_on"] = lift
        u = (T - 36.24) / (DUR - 36.24)
        st["cam"] = (H(-0.05 - 0.05 * u, 0.75 - 0.12 * u, 1.12), H(-0.46, -1.2, 1.05), 45); st["fstop"] = 2.8
    st["tv_col"] = TV_COL[st["tv"]]
    return st


# ---------------- bake ----------------
cam = S.camera(lens=30); cam.data.dof.use_dof = True; sc.camera = cam
LEDM = bpy.data.materials["led"]; LEDMAP = [n for n in LEDM.node_tree.nodes if n.type == "MAPPING"][0]
t0 = time.time()
for f in range(1, N + 1):
    T = (f - 1) / FPS
    st = state(T)
    for n, q in TVS.items():
        q.hide_render = (n != st["tv"]); q.keyframe_insert("hide_render", frame=f)
    TVL.data.color = st["tv_col"]; TVL.data.energy = st["tv_e"]
    TVL.data.keyframe_insert("color", frame=f); TVL.data.keyframe_insert("energy", frame=f)
    BALL.location = st["ball"]; BALL.rotation_euler = (st["ball_rot"], 0, 0)
    BALL.keyframe_insert("location", frame=f); BALL.keyframe_insert("rotation_euler", frame=f)
    LEDMAP.inputs["Location"].default_value[0] = -st["led_off"]; LEDMAP.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    BW.location = st["bw"][:2] + (0,); BW.rotation_euler = (0, 0, st["bw"][2])
    BW.keyframe_insert("location", frame=f); BW.keyframe_insert("rotation_euler", frame=f)
    TW["L"].location = st["bwL"]; TW["R"].location = st["bwR"]
    TW["L"].keyframe_insert("location", frame=f); TW["R"].keyframe_insert("location", frame=f)
    BAT.location = st["bat"][:2] + (0,); BAT.rotation_euler = (0, 0, st["bat"][2])
    BAT.keyframe_insert("location", frame=f); BAT.keyframe_insert("rotation_euler", frame=f)
    TB["L"].location = st["batL"]; TB["R"].location = st["batR"]
    TB["L"].keyframe_insert("location", frame=f); TB["R"].keyframe_insert("location", frame=f)
    NS.location = st["ns"][:2] + (0,); NS.rotation_euler = (0, 0, st["ns"][2])
    NS.keyframe_insert("location", frame=f); NS.keyframe_insert("rotation_euler", frame=f)
    TD["R"].location = st["dadR"]; TD["R"].keyframe_insert("location", frame=f)
    PHL.energy = 2.5 * st["phone_on"]; PHL.keyframe_insert("energy", frame=f)
    cl, lk, lens = st["cam"]
    cam.location = cl; S.aim(cam, lk); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(lk) - Vector(cl)).length
    if T >= 20.58 and T < 22.02:
        cam.data.dof.focus_distance = (Vector(st["ball"]) - Vector(cl)).length
    cam.data.dof.aperture_fstop = st["fstop"]
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


# ---- speed: smooth people only near the camera; hide far people ----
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

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}
for ob in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + [LEDM.node_tree]:
    owners = [ob] + ([ob.data] if hasattr(ob, "data") and ob.data and getattr(ob.data, "animation_data", None) else [])
    for owner in owners:
        ad = getattr(owner, "animation_data", None)
        if not ad or not ad.action:
            continue
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                fr = int(round(kp.co[0]))
                kp.interpolation = "CONSTANT" if fr in cut_frames else "LINEAR"
print("baked", N, "frames in", round(time.time() - t0, 1), "s; build total", round(time.time() - t_build, 1), "s")

samples = int(args[1]) if len(args) > 1 else 12
S.render_settings(1080, 1920, samples=samples, fast=True, motion_blur=False)
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "ipl08")
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(S.ROOT, "qc"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_ipl08.blend"))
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
