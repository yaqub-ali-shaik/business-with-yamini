"""Reel 10: Mumbai Indians bought Pathirana for 28 cr, he gets 18. Auction hall + money desk + trophy.
Blender -b --python reel_ipl10.py -- keys|all|t:1.0,2.0  [samples]
Shot times live in SH (start of each shot); set from the voice's word times.
"""
import bpy, sys, os, math, time, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import scene as S, auction as AU, home
from people import make_person
from auto import mat_simple

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
t_build = time.time()
FPS = 30
UI = os.path.join(S.ROOT, "assets", "ui")
# shot starts (s). Placeholder until the voice comes; retime_10.json overrides.
SH = {"hook": 0.0, "screen": 3.4, "grid": 6.2, "split": 9.2, "cap": 13.6, "over": 18.6, "purse": 22.6,
      "empty": 26.8, "mini": 30.0, "trophy": 33.6, "track": 38.4, "cta": 43.0, "end": 48.0, "strike": 2.6}
_rt = os.path.join(S.ROOT, "audio", "ipl", "r10_shots.json")
if os.path.exists(_rt):
    SH.update(json.load(open(_rt)))
DUR = SH["end"]
N = int(round(DUR * FPS))
S.reset(); sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
w = bpy.data.worlds.new("W") if sc.world is None else sc.world
sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.01, 1)

# ---------------- hall ----------------
P = AU.hall()
SCR = P["screens"]
MIX, MIY = P["tables"]["mi"]
SUIT = ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"]
AUC = {"name": "auctioneer", "age": 0.78, "weight": 0.6, "skin": "indian_male_mid/indian_male_mid.mhmat",
       "hair": "short02_black/short02_black.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": SUIT}
AR, AROOT, AT = AU.stand_person(AUC)
AROOT.location = (P["auctioneer"][0], P["auctioneer"][1], 0.6)
bpy.context.view_layer.update()
BL = P["block"] - AROOT.location            # block in auctioneer-local space (root not rotated)
H_UP = (BL.x, BL.y + 0.30, BL.z + 0.50)
H_HIT = (BL.x, BL.y + 0.17, BL.z + 0.24)
H_REST = (BL.x + 0.02, BL.y + 0.20, BL.z + 0.25)
AT["L"].location = (0.22, -0.30, 1.05)
AT["R"].location = H_UP; bpy.context.view_layer.update()
GV = AU.gavel("gavel")
pb = AR.pose.bones["wrist.R"]; m = AR.matrix_world @ pb.matrix
GV.parent = AR; GV.parent_type = "BONE"; GV.parent_bone = "wrist.R"; bpy.context.view_layer.update()
GV.matrix_world = Matrix.Translation(m.translation + Vector((0, -0.03, -0.02))) @ Matrix.Rotation(math.pi, 4, "Z")

# MI table: two people in suits, a paddle and the purse monitor
SEATS = []
for k, (dx, age, skin) in enumerate(((-0.8, 0.62, "indian_male_mid/indian_male_mid.mhmat"), (0.0, 0.5, "indian_male_young/indian_male_young.mhmat"))):
    _, r = make_person({"name": f"mi{k}", "age": age, "weight": 0.55, "skin": skin, "hair": "short02_black/short02_black.mhclo",
                        "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": SUIT})
    T = home.seat(r, (MIX + dx, MIY - 0.75), facing=math.pi, seat_z=0.49)
    T["L"].location = (0.16, -0.42, 0.78); T["R"].location = (-0.16, -0.42, 0.78)
    SEATS.append((r, T))
PR, PT = SEATS[1]
P_UP = (-0.22, -0.30, 1.62); P_DN = (-0.16, -0.44, 0.80)
PT["R"].location = P_UP; bpy.context.view_layer.update()
PAD = AU.paddle("paddle", os.path.join(UI, "paddle_mi.png"))
pb = PR.pose.bones["wrist.R"]; m = PR.matrix_world @ pb.matrix
PAD.parent = PR; PAD.parent_type = "BONE"; PAD.parent_bone = "wrist.R"; bpy.context.view_layer.update()
PAD.matrix_world = Matrix.Translation(m.translation + Vector((0, 0, 0.02))) @ Matrix.Rotation(math.pi, 4, "Z")
mon = mat_simple("monitor", (0.01, 0.01, 0.012), rough=0.3)
S.box("purse_mon", (0.62, 0.04, 0.38), mon, (MIX - 0.4, MIY - 0.1, 0.98), rot=(math.radians(12), 0, 0))
from props import img_mat, quad
PURSE = {}
for n in ("on", "off"):
    PURSE[n] = quad("purse." + n, 0.58, 0.326, img_mat("purse_" + n, os.path.join(UI, f"purse_mi_{n}.png"), rough=0.3, emit=1.4), None,
                    (MIX - 0.4, MIY - 0.125, 0.98), (math.pi / 2 + math.radians(12), 0, 0))
ML = AU.light("purse_glow", "AREA", (MIX - 0.4, MIY - 0.3, 1.0), 25, size=0.5, col=(0.3, 0.55, 1.0), look=(MIX - 0.4, MIY - 1.2, 1.2))

# ---------------- money desk ----------------
DX, DY = 600.0, 0.0
AU.desk((DX, DY))
TOPZ = 0.775
bw, bd, bh = AU.BRICK
GRID = []                                    # 28 bricks: 4 across, 7 deep
for i in range(28):
    r, c = divmod(i, 4)
    GRID.append((DX - 0.78 + (c - 1.5) * 0.172, DY + (r - 3) * 0.082, TOPZ + bh / 2))
G = [AU.brick(f"g{i}", GRID[i]) for i in range(28)]
CR = (DX - 0.05, DY + 0.02, TOPZ)
AU.crate("bcci_crate", CR, os.path.join(UI, "placard_bcci.png"))


def crate_slot(j):
    lay, k = divmod(j, 15); a, b = divmod(k, 5)
    return (CR[0] + (a - 1) * 0.165, CR[1] + (b - 2) * 0.072, CR[2] + 0.02 + bh / 2 + lay * bh)


glass = mat_simple("glass_box", (0.7, 0.85, 1.0), rough=0.05, coat=1.0, alpha=0.18)
glass.surface_render_method = "DITHERED"
BX, BY = DX + 0.58, DY + 0.02
CAPN = 18
CAPH = CAPN * bh
for sx in (-1, 1):
    S.box(f"gb_x{sx}", (0.006, bd + 0.03, CAPH), glass, (BX + sx * (bw / 2 + 0.012), BY, TOPZ + CAPH / 2))
for sy in (-1, 1):
    S.box(f"gb_y{sy}", (bw + 0.03, 0.006, CAPH), glass, (BX, BY + sy * (bd / 2 + 0.012), TOPZ + CAPH / 2))
S.box("gb_rim", (bw + 0.05, bd + 0.05, 0.006), mat_simple("rim_gold", (1.0, 0.75, 0.3), metal=1.0, rough=0.2), (BX, BY, TOPZ + CAPH + 0.003))
C = [AU.brick(f"c{i}", (BX, BY, 5.0)) for i in range(28)]

# ---------------- trophy set ----------------
TX, TY = 1200.0, 0.0
S.box("t_floor", (14, 14, 0.02), mat_simple("t_floor", (0.02, 0.02, 0.025), rough=0.3, coat=0.4), (TX, TY, 0))
S.box("t_wall", (14, 0.1, 6), mat_simple("t_wall", (0.015, 0.018, 0.03), rough=0.8), (TX, TY + 2.5, 3))
plm = mat_simple("plinth", (0.04, 0.04, 0.045), rough=0.3, coat=0.5)
for k, x in enumerate((0.0, 0.9, 1.8)):
    S.box(f"plinth{k}", (0.5, 0.5, 0.9), plm, (TX + x, TY, 0.45))
AU.trophy("trophy", (TX, TY, 0.9))
S.box("t_led_frame", (6.4, 0.12, 2.9), mat_simple("t_led_frame", (0.01, 0.01, 0.01), rough=0.4), (TX + 0.9, TY + 2.38, 2.25))
quad("t_led", 6.0, 2.5, img_mat("rcb_champs", os.path.join(UI, "rcb_champs.png"), rough=0.3, emit=1.6), None, (TX + 0.9, TY + 2.3, 2.25), (math.pi / 2, 0, 0))
AU.light("t_led_glow", "AREA", (TX + 0.9, TY + 2.0, 2.2), 120, size=5, col=(1.0, 0.3, 0.25), look=(TX + 0.9, TY, 1.0))
S20 = [AU.brick(f"s20_{i}", (TX + 0.9, TY, 0.9 + bh / 2 + i * bh)) for i in range(20)]
S28 = [AU.brick(f"s28_{i}", (TX + 1.8, TY, 0.9 + bh / 2 + i * bh)) for i in range(28)]
for k, x in enumerate((0.0, 0.9, 1.8)):
    AU.light(f"t_spot{k}", "SPOT", (TX + x, TY - 0.6, 3.2), 700, size=0.2, col=(1.0, 0.9, 0.75), look=(TX + x, TY, 1.1), spot=28)
AU.light("t_rim", "AREA", (TX + 0.9, TY + 1.5, 2.0), 250, size=3, col=(0.6, 0.7, 1.0), look=(TX + 0.9, TY, 1.0))
AU.light("t_fill", "AREA", (TX + 0.9, TY - 2.5, 1.4), 60, size=3, col=(1.0, 0.9, 0.8), look=(TX + 0.9, TY, 1.0))


# ---------------- timeline ----------------
def ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


ORDER = ["hook", "screen", "grid", "split", "cap", "over", "purse", "empty", "mini", "trophy", "track", "cta", "end"]
CUTS = [SH[k] for k in ORDER]


def shot(T):
    for k in range(len(ORDER) - 1):
        if T < SH[ORDER[k + 1]]:
            a, b = SH[ORDER[k]], SH[ORDER[k + 1]]
            return ORDER[k], (T - a) / (b - a), T - a
    return "cta", 1.0, 0.0


def brick_split(i, T):
    """S4: the last 10 bricks of the grid slide one by one into the BCCI crate."""
    j = i - 18
    if j < 0:
        return GRID[i], 0.0
    t0 = SH["split"] + 0.9 + j * 0.28
    u = ss(t0, t0 + 0.55, T)
    a = Vector(GRID[i]); b = Vector(crate_slot(j))
    p = a.lerp(b, u); p.z += math.sin(u * math.pi) * 0.12
    return tuple(p), u * 0.3


def brick_cap(i, T):
    """S5/S6: bricks drop into the glass box; past the limit they slide off into the crate."""
    t0 = SH["cap"] + 0.7 + i * (0.16 if i < CAPN else 0.0)
    if i >= CAPN:
        t0 = SH["over"] + 0.4 + (i - CAPN) * 0.32
    top = Vector((BX, BY, TOPZ + 1.4))
    if T < t0:
        return (BX, BY, 5.0), 0.0
    if i < CAPN:
        rest = Vector((BX, BY, TOPZ + bh / 2 + i * bh))
        u = min(1.0, (T - t0) / 0.22)
        return tuple(top.lerp(rest, u * u)), 0.0
    rim = Vector((BX, BY, TOPZ + CAPH + bh / 2 + 0.004))
    u = min(1.0, (T - t0) / 0.22)
    if u < 1.0:
        return tuple(top.lerp(rim, u * u)), 0.0
    v = ss(t0 + 0.32, t0 + 0.95, T)
    tgt = Vector(crate_slot(10 + i - CAPN))
    p = rim.lerp(tgt, v); p.z += math.sin(v * math.pi) * 0.1
    return tuple(p), v * 0.5


def state(T):
    sh, u, tl = shot(T)
    st = {"fstop": 5.6, "screen": "auction_idle", "hand": H_UP, "pad": P_UP, "purse": "on"}
    ts = SH["strike"]
    if T >= ts:
        st["screen"] = "auction_sold"
    if T < ts - 0.12:
        st["hand"] = lerp(H_REST, H_UP, ss(ts - 1.2, ts - 0.2, T))
    else:
        st["hand"] = lerp(H_UP, H_HIT, ss(ts - 0.12, ts, T)) if T < ts + 0.1 else lerp(H_HIT, H_REST, ss(ts + 0.25, ts + 0.9, T))
    st["pad"] = P_UP if T < ts + 0.6 else lerp(P_UP, P_DN, ss(ts + 0.6, ts + 1.4, T))
    if sh == "hook":
        st["cam"] = (lerp((MIX - 0.85, MIY - 2.05, 1.62), (MIX - 0.75, MIY - 1.9, 1.62), u), (-3.9, 9.3, 1.85), 30); st["fstop"] = 5.6
    elif sh == "screen":
        st["cam"] = ((-0.6 * u, -2.5 + 5.0 * u, 2.4 + 0.6 * u), (-1.2 * u, 12.6, 4.1), 26 + 6 * u)
    elif sh == "grid":
        st["cam"] = (lerp((DX - 0.78, DY - 0.78, 1.62), (DX - 0.78, DY - 0.68, 1.5), u), (DX - 0.78, DY, TOPZ), 40); st["fstop"] = 4.0
    elif sh == "split":
        st["cam"] = (lerp((DX - 0.42, DY - 1.05, 1.5), (DX - 0.36, DY - 0.98, 1.45), u), (DX - 0.42, DY, TOPZ + 0.05), 34); st["fstop"] = 5.6
    elif sh == "cap":
        st["cam"] = (lerp((BX + 0.25, BY - 1.25, 1.2), (BX + 0.2, BY - 1.1, 1.22), u), (BX, BY, TOPZ + 0.36), 40); st["fstop"] = 5.6
    elif sh == "over":
        st["cam"] = (lerp((DX + 0.32, DY - 1.25, 1.55), (DX + 0.28, DY - 1.15, 1.5), u), (DX + 0.3, DY, TOPZ + 0.35), 34); st["fstop"] = 5.6
    elif sh == "purse":
        st["cam"] = (lerp((MIX + 0.15, MIY - 1.85, 1.42), (MIX + 0.05, MIY - 1.65, 1.38), u), (MIX - 0.4, MIY - 0.1, 0.98), 32); st["fstop"] = 2.8
        st["purse"] = "on" if u < 0.42 else "off"
    elif sh == "empty":
        x = -6.0 + 10.0 * u
        st["cam"] = ((x, -5.6, 1.15), (x + 3.2, -2.4, 0.75), 28); st["fstop"] = 4.0
    elif sh == "mini":
        st["cam"] = (lerp((6.0, -12.5, 3.2), (4.8, -10.8, 3.0), u), (-1.0, 9.0, 2.6), 24); st["fstop"] = 8.0
    elif sh == "trophy":
        st["cam"] = (lerp((TX - 0.2, TY - 1.9, 1.5), (TX + 0.15, TY - 1.8, 1.48), u), lerp((TX + 0.1, TY, 1.3), (TX + 0.35, TY, 1.3), u), 35); st["fstop"] = 4.0
    elif sh == "track":
        e = ss(0.0, 1.0, u)
        st["cam"] = (lerp((TX + 0.5, TY - 2.6, 1.45), (TX + 1.25, TY - 2.9, 1.55), e), lerp((TX + 0.6, TY, 1.25), (TX + 1.2, TY, 1.3), e), 28); st["fstop"] = 5.6
    else:
        st["cam"] = (lerp((-4.3, 8.25, 1.85), (-4.25, 8.35, 1.85), u), (P["block"].x, P["block"].y, P["block"].z + 0.05), 45); st["fstop"] = 2.8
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
    for n, q in SCR.items():
        q.hide_render = (n != st["screen"]); q.keyframe_insert("hide_render", frame=f)
    for n, q in PURSE.items():
        q.hide_render = (n != st["purse"]); q.keyframe_insert("hide_render", frame=f)
    ML.data.energy = 25 if st["purse"] == "on" else 1.5; ML.data.keyframe_insert("energy", frame=f)
    AT["R"].location = st["hand"]; AT["R"].keyframe_insert("location", frame=f)
    PT["R"].location = st["pad"]; PT["R"].keyframe_insert("location", frame=f)
    for i, b in enumerate(G):
        p, r = brick_split(i, T); b.location = p; b.rotation_euler = (0, 0, r)
        b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
    for i, b in enumerate(C):
        p, r = brick_cap(i, T); b.location = p; b.rotation_euler = (0, r, 0)
        b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)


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
            m.show_render = (dd < 8) and not far
            m.keyframe_insert("show_render", frame=f)

cut_frames = {int(round(c * FPS)) for c in CUTS[1:-1]}
for owner in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras):
    ad = getattr(owner, "animation_data", None)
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
OUT = os.environ.get("OUTDIR") or os.path.join(S.ROOT, "out", "ipl10")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "reel_ipl10.blend"))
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
