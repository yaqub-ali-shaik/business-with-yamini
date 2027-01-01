"""Scene 1 (IPL video): one ball = about 49 lakh.

Night, floodlit pitch. Slow-motion ball comes down the pitch toward a low camera, bounces,
rolls and stops against a neat stack of Rs 500 bundles at the batting crease.
Run:  Blender -b -P s01_ball_money.py -- [--stills] [--frames a b] [--samples N]
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
YT_BL = os.path.abspath(os.path.join(HERE, ".."))
REELS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "Telugu-Business-Reels", "blender", "scripts"))
sys.path.insert(0, REELS)
import scene as K  # shared kit from the reels

K.TEX = os.path.join(YT_BL, "assets", "tex")
OUT = os.path.join(YT_BL, "out", "s01")
os.makedirs(OUT, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STILLS = "--stills" in argv
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 32
FR = (int(argv[argv.index("--frames") + 1]), int(argv[argv.index("--frames") + 2])) if "--frames" in argv else None

FPS = 30
END = 180  # 6 s
random.seed(7)

K.reset()
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, END


# ---------- helpers ----------
def mat_color(name, col, rough=0.6, emit=None, emit_strength=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*K.srgb(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*K.srgb(emit), 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


def link(ob):
    sc.collection.objects.link(ob)
    return ob


# ---------- world: dark night sky, low ----------
K.HDRI = os.path.join(YT_BL, "assets", "hdri")
K.world("dikhololo_night_2k.hdr", strength=0.15)

# ---------- ground: outfield grass with mowing stripes ----------
def grass_mat():
    m = bpy.data.materials.new("outfield"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    # stripes along Y every 4 m
    mth = N.new("ShaderNodeMath"); mth.operation = "MULTIPLY"; mth.inputs[1].default_value = 1 / 4.0
    L.new(sep.outputs["X"], mth.inputs[0])
    fl = N.new("ShaderNodeMath"); fl.operation = "FLOOR"; L.new(mth.outputs[0], fl.inputs[0])
    md = N.new("ShaderNodeMath"); md.operation = "MODULO"; md.inputs[1].default_value = 2.0; L.new(fl.outputs[0], md.inputs[0])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 40; noise.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], noise.inputs["Vector"])
    a = N.new("ShaderNodeMix"); a.data_type = "RGBA"
    a.inputs["A"].default_value = (*K.srgb((0.20, 0.36, 0.12)), 1)
    a.inputs["B"].default_value = (*K.srgb((0.27, 0.45, 0.16)), 1)
    L.new(md.outputs[0], a.inputs["Factor"])
    v = N.new("ShaderNodeMix"); v.data_type = "RGBA"; v.blend_type = "MULTIPLY"; v.inputs["Factor"].default_value = 0.35
    L.new(a.outputs["Result"], v.inputs["A"]); L.new(noise.outputs["Color"], v.inputs["B"])
    L.new(v.outputs["Result"], b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 900
    L.new(tc.outputs["Object"], n2.inputs["Vector"]); L.new(n2.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs[0], b.inputs["Normal"])
    return m


K.plane("outfield", (220, 220), grass_mat(), loc=(0, 0, -0.005))

# pitch: 3.05 x 20.12 m, dry pale Indian pitch
pitch_m = K.pbr("brown_mud_dry", scale=1.6, tint=(1.45, 1.38, 1.22), bump=0.35, rough_mult=1.1)
pitch = K.plane("pitch", (3.05, 22.0), pitch_m, loc=(0, 0, 0))

white = mat_color("crease_paint", (0.92, 0.92, 0.88), rough=0.7)
lines = K.Batch("creases")
for sgn in (-1, 1):
    yb = sgn * 10.06          # bowling crease (stumps line)
    yp = sgn * 8.84           # popping crease
    lines.add((2.64, 0.05, 0.002), white, (0, yb, 0.001))
    lines.add((3.66, 0.05, 0.002), white, (0, yp, 0.001))
    for xr in (-1.32, 1.32):  # return creases
        lines.add((0.05, 2.44, 0.002), white, (xr, sgn * 9.45, 0.001))
lines.build()

# stumps + bails at both ends
wood = mat_color("stump_wood", (0.86, 0.80, 0.66), rough=0.45)
def stumps(y):
    for x in (-0.114, 0, 0.114):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.711, location=(x, y, 0.3555), vertices=16)
        s = bpy.context.object; s.data.materials.append(wood)
        bpy.ops.object.shade_smooth()
    for x in (-0.057, 0.057):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.11, location=(x, y, 0.716), rotation=(0, math.radians(90), 0), vertices=12)
        bpy.context.object.data.materials.append(wood)
stumps(10.06); stumps(-10.06)

# ---------- the cash stack: ~98 bundles of Rs 500 (4 columns x 25) ----------
def note_mat():
    m = bpy.data.materials.new("rs500"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75
    tc = N.new("ShaderNodeTexCoord")
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 900; wave.inputs["Distortion"].default_value = 2
    L.new(tc.outputs["Object"], wave.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"
    c.inputs["A"].default_value = (*K.srgb((0.55, 0.56, 0.50)), 1)   # Rs 500 stone grey
    c.inputs["B"].default_value = (*K.srgb((0.70, 0.71, 0.64)), 1)
    L.new(wave.outputs["Fac"], c.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.blend_type = "OVERLAY"; c2.inputs["Factor"].default_value = 0.35
    L.new(c.outputs["Result"], c2.inputs["A"]); L.new(nz.outputs["Color"], c2.inputs["B"])
    L.new(c2.outputs["Result"], b.inputs["Base Color"])
    return m

band = mat_color("band", (0.83, 0.74, 0.55), rough=0.8)
nm = note_mat()
STACK_Y = 9.46   # between popping crease and stumps
bt = K.Batch("cash_stack")
bw, bd, bh = 0.156, 0.066, 0.0112
for cx in range(2):
    for cy in range(2):
        cols = 25 if not (cx == 1 and cy == 1) else 23
        for k in range(cols):
            jx = random.uniform(-0.002, 0.002); jy = random.uniform(-0.002, 0.002); rz = random.uniform(-0.02, 0.02)
            x = (cx - 0.5) * (bw + 0.004) + jx
            y = STACK_Y + (cy - 0.5) * (bd + 0.004) + jy
            z = bh / 2 + k * bh
            bt.add((bw, bd, bh * 0.995), nm, (x, y, z), rz=rz)
            bt.add((0.032, bd + 0.0015, bh + 0.0012), band, (x, y, z), rz=rz)
stack = bt.build()
bv = stack.modifiers.new("b", "BEVEL"); bv.width = 0.0012; bv.segments = 1
STACK_FRONT = STACK_Y - (bd + 0.004) - 0.0  # front face (toward bowler)

# ---------- ball ----------
leather = bpy.data.materials.new("ball"); leather.use_nodes = True
Nb = leather.node_tree.nodes; Lb = leather.node_tree.links
bb = Nb["Principled BSDF"]; bb.inputs["Base Color"].default_value = (*K.srgb((0.55, 0.05, 0.04)), 1)
bb.inputs["Roughness"].default_value = 0.5
try:
    bb.inputs["Coat Weight"].default_value = 0.15
except Exception:
    pass
nt = Nb.new("ShaderNodeTexImage"); nt.image = bpy.data.images.load(os.path.join(K.TEX, "leather_red_02", "nor.jpg")); nt.image.colorspace_settings.name = "Non-Color"
nmap = Nb.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.5
Lb.new(nt.outputs["Color"], nmap.inputs["Color"]); Lb.new(nmap.outputs[0], bb.inputs["Normal"])

R = 0.036
ball = bpy.data.objects.new("ball", None); link(ball)
bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=48, ring_count=24)
sph = bpy.context.object; sph.data.materials.append(leather); bpy.ops.object.shade_smooth(); sph.parent = ball
seam = mat_color("seam", (0.93, 0.90, 0.80), rough=0.6)
for off in (-0.004, 0.0, 0.004):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * math.cos(off / R) + 0.0004, minor_radius=0.0016,
                                     major_segments=96, minor_segments=8, location=(off, 0, 0), rotation=(0, math.radians(90), 0))
    t = bpy.context.object; t.data.materials.append(seam if off == 0 else leather); t.parent = ball

# ball path: release at bowler's end, bounce at good length, roll to the stack
rest_y = STACK_FRONT - R - 0.002
keys = [  # frame, y, z
    (1, -6.0, 1.45),
    (70, 4.6, R),          # bounce
    (98, 6.6, 0.42),       # top of the bounce arc
    (122, 8.0, R),         # second touch
    (150, 8.95, R),
    (176, rest_y, R),
]
for f, y, z in keys:
    ball.location = (0.03, y, z); ball.keyframe_insert("location", frame=f)
# smooth arc: bezier with auto handles; make bounce point sharp
for fc in ball.animation_data.action.fcurves if hasattr(ball.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"
# seam spin (backspin slows down)
ball.rotation_euler = (0, 0, 0); ball.keyframe_insert("rotation_euler", frame=1)
ball.rotation_euler = (math.radians(-1500), 0, 0); ball.keyframe_insert("rotation_euler", frame=122)
ball.rotation_euler = (math.radians(-1500 - (rest_y - 8.0) / R * 57.3), 0, 0); ball.keyframe_insert("rotation_euler", frame=176)

# ---------- stadium: stands ring + floodlights (far, out of focus) ----------
stand_m = mat_color("stands", (0.16, 0.16, 0.18), rough=0.9)
crowd_m = bpy.data.materials.new("crowd_dots"); crowd_m.use_nodes = True
Nc = crowd_m.node_tree.nodes; Lc = crowd_m.node_tree.links
bc = Nc["Principled BSDF"]
vor = Nc.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 3.0
tcc = Nc.new("ShaderNodeTexCoord"); Lc.new(tcc.outputs["Object"], vor.inputs["Vector"])
ramp = Nc.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.08
ramp.color_ramp.elements[0].color = (1, 1, 1, 1); ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
Lc.new(vor.outputs["Distance"], ramp.inputs[0])
hue = Nc.new("ShaderNodeTexNoise"); hue.inputs["Scale"].default_value = 0.4
Lc.new(tcc.outputs["Object"], hue.inputs["Vector"])
cmix = Nc.new("ShaderNodeMix"); cmix.data_type = "RGBA"
cmix.inputs["A"].default_value = (1.0, 0.45, 0.08, 1)  # orange shirts / phone lights
cmix.inputs["B"].default_value = (1.0, 0.92, 0.75, 1)
Lc.new(hue.outputs["Fac"], cmix.inputs["Factor"])
em = Nc.new("ShaderNodeMix"); em.data_type = "RGBA"; em.blend_type = "MULTIPLY"; em.inputs["Factor"].default_value = 1
Lc.new(cmix.outputs["Result"], em.inputs["A"]); Lc.new(ramp.outputs["Color"], em.inputs["B"])
bc.inputs["Base Color"].default_value = (0.14, 0.14, 0.16, 1)
Lc.new(em.outputs["Result"], bc.inputs["Emission Color"]); bc.inputs["Emission Strength"].default_value = 8.0

bm = bmesh.new()
SEG = 160
rows = [(68, 0.0), (74, 3.0), (82, 8.0), (90, 14.0), (95, 19.0)]
grid = []
for r, z in rows:
    grid.append([bm.verts.new((r * math.cos(i / SEG * 2 * math.pi), r * math.sin(i / SEG * 2 * math.pi), z)) for i in range(SEG)])
for j in range(len(rows) - 1):
    for i in range(SEG):
        i2 = (i + 1) % SEG
        bm.faces.new((grid[j][i], grid[j][i2], grid[j + 1][i2], grid[j + 1][i]))
me = bpy.data.meshes.new("bowl"); bm.to_mesh(me); bm.free()
me.materials.append(crowd_m)
bowl = bpy.data.objects.new("bowl", me); link(bowl)
# wall at the boundary edge (advertising board height), dark
bm = bmesh.new()
lo = [bm.verts.new((66 * math.cos(i / SEG * 2 * math.pi), 66 * math.sin(i / SEG * 2 * math.pi), 0)) for i in range(SEG)]
hi = [bm.verts.new((66 * math.cos(i / SEG * 2 * math.pi), 66 * math.sin(i / SEG * 2 * math.pi), 1.2)) for i in range(SEG)]
for i in range(SEG):
    i2 = (i + 1) % SEG
    bm.faces.new((lo[i], lo[i2], hi[i2], hi[i]))
me = bpy.data.meshes.new("boards"); bm.to_mesh(me); bm.free()
me.materials.append(stand_m)
link(bpy.data.objects.new("boards", me))
roof = K.Batch("roof")
for i in range(80):
    a = i / 80 * 2 * math.pi
    roof.add((7.6, 9, 0.5), stand_m, (97 * math.cos(a), 97 * math.sin(a), 22), rz=a + math.pi / 2)
roof.build()

lamp_m = mat_color("lamp", (1, 1, 1), rough=0.3, emit=(1.0, 0.97, 0.9), emit_strength=25)
pole_m = mat_color("pole", (0.4, 0.4, 0.42), rough=0.5, metal=0.6)
for ang in (40, 140, 220, 320):
    a = math.radians(ang); r = 104
    x, y = r * math.cos(a), r * math.sin(a)
    K.box(f"pole{ang}", (1.2, 1.2, 50), pole_m, loc=(x, y, 25))
    head = K.Batch(f"lamps{ang}")
    for i in range(6):
        for j in range(4):
            head.add((1.1, 0.3, 0.9), lamp_m, ((i - 2.5) * 1.3, 0, j * 1.1))
    h = head.build(); h.location = (x * 0.97, y * 0.97, 50); h.rotation_euler = (math.radians(-25), 0, a + math.radians(90))
    L = bpy.data.objects.new(f"flood{ang}", bpy.data.lights.new(f"flood{ang}", "SPOT")); link(L)
    L.data.energy = 2.0e5; L.data.spot_size = math.radians(40); L.data.shadow_soft_size = 2.5
    L.data.color = (1.0, 0.97, 0.92)
    L.location = (x * 0.95, y * 0.95, 50); K.aim(L, (0, 2, 0))

# soft fill so the shadow side is not black
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA")); link(fill)
fill.data.energy = 300; fill.data.size = 12; fill.location = (0, 18, 10); K.aim(fill, (0, 9, 0))

# ---------- camera: low at the batting end, looking down the pitch ----------
cam = K.camera("cam", lens=40, loc=(1.05, 9.45, 0.24), look=(0.1, 0.0, 0.55))
cam.data.dof.use_dof = True
cam.data.dof.focus_object = ball
cam.data.dof.aperture_fstop = 2.8
cam.keyframe_insert("location", frame=1); cam.keyframe_insert("rotation_euler", frame=1)
cam.location = (1.02, 9.40, 0.22); K.aim(cam, (0.05, 5.5, 0.25))
cam.keyframe_insert("location", frame=100); cam.keyframe_insert("rotation_euler", frame=100)
cam.location = (0.92, 9.22, 0.13); K.aim(cam, (-0.05, 9.48, 0.10))
cam.keyframe_insert("location", frame=180); cam.keyframe_insert("rotation_euler", frame=180)

K.render_settings(w=1920, h=1080, samples=SAMPLES, motion_blur=True)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
K.haze(color=(0.06, 0.07, 0.09), start=40, depth=120, amount=0.5, glare=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "s01.blend"))

if STILLS:
    for f in (1, 40, 70, 110, 150, 180):
        sc.frame_set(f); K.still(os.path.join(OUT, f"still_{f:03d}.png"))
elif FR:
    sc.frame_start, sc.frame_end = FR
    sc.render.filepath = os.path.join(OUT, "f_")
    bpy.ops.render.render(animation=True)
