"""PRO look for the 3D reels: what the "say these 10 words" reels do, done in Blender.
Real reflections + bounced light (ray tracing), night street with lit signs and wet road, rain, key/fill contrast, lens blur, grade.
Used after a reel is built. wet_night_street() for street scenes, contrast_lights() for indoor scenes, engine() for render settings."""
import bpy, math, random
from mathutils import Vector


def bsdf(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None


def glow(m, strength, color=None):
    b = bsdf(m); b.inputs["Emission Color"].default_value = color or b.inputs["Base Color"].default_value[:]; b.inputs["Emission Strength"].default_value = strength


def engine(kind="eevee", samples=32, blur=True, rt_scale="1"):
    sc = bpy.context.scene; r = sc.render
    if kind == "cycles":
        r.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; gt = __import__("bwy_paths").gpu(p)
        for d in p.devices: d.use = d.type == gt
        c = sc.cycles; c.device = "GPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True
        c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.sample_clamp_indirect = 4; r.use_persistent_data = True
    else:
        r.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = samples; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = rt_scale; e.ray_tracing_options.use_denoise = True
        e.shadow_ray_count = 2; e.shadow_step_count = 6; e.shadow_pool_size = "1024"; e.shadow_resolution_scale = .6; e.fast_gi_method = "GLOBAL_ILLUMINATION"
    r.use_motion_blur = blur; r.motion_blur_shutter = .45


def comp(haze=None, amount=None, bloom=(1.0, .3, .5)):
    for n in bpy.context.scene.compositing_node_group.nodes:
        if n.type == "MIX" and haze: n.inputs["B"].default_value = (*haze, 1)
        if n.type == "MATH" and amount is not None: n.inputs[1].default_value = amount
        if n.type == "GLARE":
            for k, v in zip(("Threshold", "Strength", "Size"), bloom): n.inputs[k].default_value = v


def area(name, loc, energy, size, color, look):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.size = size; l.color = color; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def mat_emit(name, color, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = bsdf(m); b.inputs["Base Color"].default_value = (0, 0, 0, 1); glow(m, s, (*color, 1)); return m


def quads(name, Q, mat):
    me = bpy.data.meshes.new(name); v = [c for q in Q for c in q]; me.from_pydata(v, [], [tuple(range(i, i + 4)) for i in range(0, len(v), 4)]); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def wet(m, dark=.45, puddle=.52):
    """Wet asphalt: darker, puddles are mirrors, the rest is damp. Uneven on purpose: one flat mirror looks like glass."""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = bsdf(m); tc = next(n for n in N if n.type == "TEX_COORD")
    ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .55; ns.inputs["Detail"].default_value = 5; ns.inputs["Roughness"].default_value = .55; L.new(tc.outputs["Object"], ns.inputs["Vector"])
    rp = N.new("ShaderNodeMapRange"); rp.inputs[1].default_value = puddle - .06; rp.inputs[2].default_value = puddle + .05; L.new(ns.outputs[0], rp.inputs[0])       # 0 = damp, 1 = puddle
    old = b.inputs["Roughness"].links[0].from_socket; dm = N.new("ShaderNodeMath"); dm.operation = "MULTIPLY"; dm.inputs[1].default_value = .42; L.new(old, dm.inputs[0])
    mr = N.new("ShaderNodeMix"); mr.data_type = "FLOAT"; L.new(rp.outputs[0], mr.inputs["Factor"]); L.new(dm.outputs[0], mr.inputs[2]); mr.inputs[3].default_value = .045; L.new(mr.outputs[0], b.inputs["Roughness"])
    c = b.inputs["Base Color"].links[0].from_socket; mc = N.new("ShaderNodeMix"); mc.data_type = "RGBA"; mc.blend_type = "MULTIPLY"; mc.inputs["Factor"].default_value = 1; L.new(c, mc.inputs["A"]); mc.inputs["B"].default_value = (dark, dark, dark * 1.05, 1); L.new(mc.outputs["Result"], b.inputs["Base Color"])
    nm = next(n for n in N if n.type == "NORMAL_MAP"); iv = N.new("ShaderNodeMapRange"); iv.inputs[3].default_value = .8; iv.inputs[4].default_value = .04; L.new(rp.outputs[0], iv.inputs[0]); L.new(iv.outputs[0], nm.inputs["Strength"])
    b.inputs["Specular IOR Level"].default_value = .6


def rain(x0, x1, y0, y1, f0, f1, cam_y=0.0, n=26000, speed=8.5, top=7.0, seed=3, length=.30, width=.0016, fps=30):
    """Falling rain between frames f0 and f1. Keeps a clear lane around the camera's path (cam_y) so no streak hits the lens."""
    r = random.Random(seed); fall = speed * (f1 - f0) / fps; Q = []
    for _ in range(n):
        y = r.uniform(y0, y1)
        if abs(y - cam_y) < 1.0: continue
        x, z = r.uniform(x0, x1), r.uniform(-.5, top + fall); a = r.uniform(0, 3.14); dx, dy = math.cos(a) * width, math.sin(a) * width; l = length * r.uniform(.6, 1.2)
        Q.append(((x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx + .02, y + dy, z + l), (x - dx + .02, y - dy, z + l)))
    m = mat_emit("rain_m", (.55, .65, .85), .35); b = bsdf(m); b.inputs["Alpha"].default_value = .35; m.surface_render_method = "BLENDED"; o = quads("rain_streaks", Q, m)
    for f, z in ((f0, 0), (f1, -fall)): o.location.z = z; o.keyframe_insert("location", frame=f)
    for la in o.animation_data.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"
    return o


def wet_night_street(road="pbr_worn_asphalt", x0=-25, x1=60, yf=7.2, focus=0.0, seed=5):
    sc = bpy.context.scene; rnd = random.Random(seed)
    sun = bpy.data.objects.get("sun"); sun.animation_data_clear(); sun.data.energy = .0
    wt = sc.world.node_tree; wt.animation_data_clear(); bg = next(n for n in wt.nodes if n.type == "BACKGROUND")
    for l in list(bg.inputs[0].links): wt.links.remove(l)
    bg.inputs[0].default_value = (.045, .085, .22, 1); bg.inputs[1].default_value = 1.15
    for m in bpy.data.materials:
        if m.name.startswith("signbg"): glow(m, 1.1)
        elif m.name.startswith("signfg"): glow(m, 2.6)
        elif m.name == "tubelight": glow(m, 14)
        elif m.name.startswith("goodc"): glow(m, .18)
        elif m.name == "shop_dark": glow(m, .16, (.95, .58, .30, 1))      # lit shop inside, not a black hole
        elif m.name.startswith("scooter_lamp"): glow(m, 25, (1, .9, .7, 1))
    wet(bpy.data.materials[road]); W = []; C = []
    for o in list(bpy.data.objects):
        if not o.name.startswith("building") or o.type != "MESH": continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; a, z = min(b.x for b in bb), max(b.x for b in bb); top = max(b.z for b in bb); side = 1 if bb[0].y > 0 else -1; x = (a + z) / 2; w = z - a
        if z < x0 or a > x1: continue
        col = rnd.choice([(1, .80, .55), (1, .86, .66), (.86, .93, 1), (1, .74, .45)]); 
        if abs(x - focus) < 26: area("shopglow", (x, side * 6.55, 2.95), 150, min(3.5, w * .55), col, (x, side * 2.2, 0)).data.use_shadow = side > 0 and -6 < x - focus < 14
        for f in range(1, int(round((top - .9) / 3.1))):
            n = max(1, int(w / 2.4)); ww = min(1.5, w / n - .6)
            for k in range(n):
                if rnd.random() < .38:
                    wx = x - w / 2 + (k + .5) * w / n; zc = f * 3.1 + 1.5; yy = side * (yf - .045); (W if rnd.random() < .7 else C).append(((wx - ww / 2, yy, zc - .62), (wx + ww / 2, yy, zc - .62), (wx + ww / 2, yy, zc + .62), (wx - ww / 2, yy, zc + .62)))
    if W: quads("win_warm", W, mat_emit("win_warm", (1, .62, .28), 1.5))
    if C: quads("win_cool", C, mat_emit("win_cool", (.7, .85, 1), 1.1))
    for k in range(-2, 4):                       # street lamps: warm pools of light, every 12 m, on alternate sides
        x = focus + 2 + k * 12; sd = 1 if k % 2 else -1; area("street_lamp", (x, sd * 3.6, 6.2), 420, .5, (1, .70, .40), (x, sd * 1.5, 0)).data.use_shadow = k in (0, 1)
    comp(haze=(.055, .085, .18), amount=.8, bloom=(1.0, .38, .55))


def contrast_lights(key, fills, rim=None, k=1.5, f=.35):
    """One strong warm key, weak cool fills: shape and depth instead of flat light."""
    for n in key: l = bpy.data.objects[n].data; l.energy *= k; l.size *= .7; l.color = (1, .84, .64)
    for n in fills: l = bpy.data.objects[n].data; l.energy *= f; l.color = (.62, .78, 1)
    if rim: l = bpy.data.objects[rim].data; l.energy *= 1.6; l.color = (.70, .84, 1)
    comp(bloom=(1.0, .25, .5))


def headlight(ob, forward=(1, 0, -.12)):
    """Scooter beam on the wet road plus a red tail glow, both ride with the scooter."""
    w = ob.matrix_world @ (sum((Vector(c) for c in ob.bound_box), Vector()) / 8); l = bpy.data.lights.new("beam", "SPOT"); l.energy = 900; l.spot_size = 1.0; l.spot_blend = .7; l.color = (1, .92, .76); l.shadow_soft_size = .05
    o = bpy.data.objects.new("beam", l); bpy.context.scene.collection.objects.link(o); o.location = w + Vector(forward) * .25; o.rotation_euler = Vector(forward).to_track_quat("-Z", "Y").to_euler()
    t = bpy.data.lights.new("tail", "POINT"); t.energy = 7; t.specular_factor = .15; t.color = (1, .06, .03); t.shadow_soft_size = .05; q = bpy.data.objects.new("tail", t); bpy.context.scene.collection.objects.link(q); q.location = w + Vector((-1.75, 0, -.22))
    bpy.context.view_layer.update()
    for x in (o, q): m = x.matrix_world.copy(); x.parent = ob; x.matrix_world = m


def evening_room(key, fills, phone=None, face=None):
    """Evening at home: one warm lamp from the side, blue dusk in the shadows, phone light on the face."""
    k = bpy.data.objects[key]; k.data.energy *= .75; k.data.size = .45; k.data.color = (1, .66, .36); k.location.z -= .5; k.location.x += .5
    for n in fills: l = bpy.data.objects[n].data; l.energy *= .30; l.color = (.40, .60, 1)
    wt = bpy.context.scene.world.node_tree; wt.animation_data_clear(); bg = next(n for n in wt.nodes if n.type == "BACKGROUND"); bg.inputs[1].default_value = .05
    if phone: area("phone_glow", phone, 1.6, .12, (.72, .86, 1), face)
    comp(bloom=(1.0, .25, .5))


def sky(v, color=None):
    """Fixed sky light for this part of the reel."""
    wt = bpy.context.scene.world.node_tree; wt.animation_data_clear(); bg = next(n for n in wt.nodes if n.type == "BACKGROUND"); bg.inputs[1].default_value = v
    if color:
        for l in list(bg.inputs[0].links): wt.links.remove(l)
        bg.inputs[0].default_value = (*color, 1)


def polish(prefix, k):
    """Polished floor: scales the roughness texture so tiles pick up soft reflections."""
    for m in bpy.data.materials:
        b = bsdf(m) if m.name.startswith(prefix) else None
        if b and b.inputs["Roughness"].links:
            nt = m.node_tree; src = b.inputs["Roughness"].links[0].from_socket; x = nt.nodes.new("ShaderNodeMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = k; nt.links.new(src, x.inputs[0]); nt.links.new(x.outputs[0], b.inputs["Roughness"])


def skin(spec=.28):
    """Skin is not plastic: less shine on every body material."""
    for m in bpy.data.materials:
        if m.name.endswith(".body") and m.node_tree:
            for b in [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]:
                if not b.inputs["Specular IOR Level"].links: b.inputs["Specular IOR Level"].default_value = min(spec, b.inputs["Specular IOR Level"].default_value)


def window_sun(src, look, energy, bars=3):
    """Morning sun through a window: hard warm light with the window bars' shadow on the table."""
    src, look = Vector(src), Vector(look); l = bpy.data.lights.new("winsun", "SPOT"); l.energy = energy; l.spot_size = math.radians(48); l.spot_blend = .25; l.shadow_soft_size = .018; l.color = (1, .74, .46)
    o = bpy.data.objects.new("winsun", l); bpy.context.scene.collection.objects.link(o); q = (look - src).to_track_quat("-Z", "Y"); o.location = src; o.rotation_euler = q.to_euler(); X, Y, Z = (q @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, -1)))
    c = src + Z * .62; Q_ = []; bar = lambda p, a, b: Q_.append(tuple(tuple(p + a * s + b * t) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))))
    for k in range(bars): bar(c + X * ((k - (bars - 1) / 2) * .20), X * .010, Y * .5)
    for k in (-1, 1): bar(c + Y * (k * .13), X * .5, Y * .010)
    m = bpy.data.materials.new("gobo"); quads("gobo", Q_, m).visible_camera = False; return o


def golden_morning(dirs, starts, main):
    """Low warm sun, long shadows, gold haze. dirs: {1: direction in the main shot, 0: in the others}."""
    sc = bpy.context.scene; s = bpy.data.objects["sun"]; s.animation_data_clear(); s.hide_render = False; s.data.energy = 6.5; s.data.color = (1, .64, .33); s.data.angle = math.radians(1.2); s.rotation_mode = "XYZ"
    for n, f in starts:
        s.rotation_euler = Vector(dirs[1 if n == main else 0]).to_track_quat("-Z", "Y").to_euler(); s.keyframe_insert("rotation_euler", frame=f)
    for la in s.animation_data.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    wt = sc.world.node_tree; wt.animation_data_clear(); bg = next(n for n in wt.nodes if n.type == "BACKGROUND"); src = bg.inputs[0].links[0].from_socket
    mx = wt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (1, .84, .68, 1); wt.links.new(src, mx.inputs["A"]); wt.links.new(mx.outputs["Result"], bg.inputs[0]); bg.inputs[1].default_value = .95
    comp(haze=(1.0, .60, .27), amount=.50, bloom=(1.0, .32, .6))
