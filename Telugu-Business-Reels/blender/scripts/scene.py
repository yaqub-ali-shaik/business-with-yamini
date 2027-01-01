"""Shared scene kit: world sky, sun, PBR textures, camera helpers, render settings."""
import bpy, math, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "assets", "tex")
HDRI = os.path.join(ROOT, "assets", "hdri")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def world(hdri="urban_street_03_2k.hdr", strength=1.0, rot=0.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("world"); sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree; N = nt.nodes; L = nt.links
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(HDRI, hdri), check_existing=True)
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value[2] = rot
    L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
    L.new(env.outputs[0], N["Background"].inputs[0])
    N["Background"].inputs[1].default_value = strength
    return w


def sun(elev=50, azim=35, energy=4.0, angle=1.5, color=(1.0, 0.96, 0.9)):
    ob = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    ob.data.energy = energy; ob.data.angle = math.radians(angle); ob.data.color = color
    ob.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim))
    bpy.context.scene.collection.objects.link(ob)
    return ob


_PBR = {}


def pbr(name, scale=1.0, tint=None, rough_mult=1.0, bump=1.0, triplanar=False, paint=None, paint_mix=0.6):
    """Poly Haven texture set as a material. Uses object/world coords so no UVs needed (box projection)."""
    key = (name, scale, tint, rough_mult, paint)
    if key in _PBR:
        return _PBR[key]
    d = os.path.join(TEX, name)
    m = bpy.data.materials.new(f"pbr_{name}"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs[0])

    def tex(fn, non_color):
        t = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True)
        if non_color:
            t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25
        L.new(mp.outputs[0], t.inputs[0])
        return t
    dif = tex("diff.jpg", False)
    col = dif.outputs["Color"]
    if os.path.exists(os.path.join(d, "ao.jpg")):
        ao = tex("ao.jpg", True)
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 0.8
        L.new(col, mul.inputs["A"]); L.new(ao.outputs["Color"], mul.inputs["B"]); col = mul.outputs["Result"]
    if tint:
        tm = N.new("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"; tm.inputs["Factor"].default_value = 1.0
        tm.inputs["B"].default_value = (*tint, 1)
        L.new(col, tm.inputs["A"]); col = tm.outputs["Result"]
    if paint:
        # painted plaster: paint colour carries the look, texture keeps the cracks/patches
        bw = N.new("ShaderNodeRGBToBW"); L.new(col, bw.inputs[0])
        rng = N.new("ShaderNodeMapRange"); rng.inputs[1].default_value = 0.05; rng.inputs[2].default_value = 0.6
        rng.inputs[3].default_value = 0.55; rng.inputs[4].default_value = 1.08
        L.new(bw.outputs[0], rng.inputs[0])
        pc = N.new("ShaderNodeMix"); pc.data_type = "RGBA"; pc.blend_type = "MULTIPLY"; pc.inputs["Factor"].default_value = 1.0
        pc.inputs["A"].default_value = (*paint, 1)
        L.new(rng.outputs[0], pc.inputs["B"])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = paint_mix
        L.new(col, mx.inputs["A"]); L.new(pc.outputs["Result"], mx.inputs["B"]); col = mx.outputs["Result"]
    L.new(col, b.inputs["Base Color"])
    r = tex("rough.jpg", True)
    if rough_mult != 1.0:
        rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough_mult
        L.new(r.outputs["Color"], rm.inputs[0]); L.new(rm.outputs[0], b.inputs["Roughness"])
    else:
        L.new(r.outputs["Color"], b.inputs["Roughness"])
    n = tex("nor.jpg", True)
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    _PBR[key] = m
    return m


def plane(name, size, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    hx, hy = size[0] / 2, size[1] / 2
    me.from_pydata([(-hx, -hy, 0), (hx, -hy, 0), (hx, hy, 0), (-hx, hy, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def box(name, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bt = Batch(name); bt.add(size, mat, (0, 0, 0))
    ob = bt.build(); ob.location = loc; ob.rotation_euler = rot
    if bevel:
        bv = ob.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    return ob


def camera(name="cam", lens=35, loc=(5, -5, 2), look=(0, 0, 1), dof=None):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = lens; cam.data.sensor_width = 36
    cam.location = loc
    aim(cam, look)
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(look) - Vector(loc)).length
        cam.data.dof.aperture_fstop = dof
    bpy.context.scene.camera = cam
    return cam


def aim(ob, look):
    d = Vector(look) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render_settings(w=1080, h=1920, samples=32, fast=False, motion_blur=False):
    sc = bpy.context.scene
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in ids else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    ee = sc.eevee
    ee.taa_render_samples = samples
    for attr, val in (("use_raytracing", not fast), ("use_shadows", True), ("shadow_ray_count", 1 if fast else 2),
                      ("shadow_step_count", 4 if fast else 6), ("use_gtao", True), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass
    try:
        ee.ray_tracing_options.resolution_scale = "2"
        ee.ray_tracing_method = "SCREEN"
    except Exception:
        pass
    sc.render.use_motion_blur = motion_blur
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False


def still(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


class Batch:
    """Collect many boxes into ONE mesh object (fast). add(size, mat, loc, rz=0)."""
    def __init__(self, name):
        self.name = name; self.v = []; self.f = []; self.mi = []; self.mats = []

    def add(self, size, mat, loc, rz=0.0):
        if mat not in self.mats:
            self.mats.append(mat)
        k = self.mats.index(mat)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        c, s = math.cos(rz), math.sin(rz)
        b = len(self.v)
        for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            x, y = dx * sx, dy * sy
            self.v.append((loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + dz * sz))
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.f.append(tuple(b + i for i in q)); self.mi.append(k)

    def build(self, parent=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob


def haze(color=(0.78, 0.80, 0.82), start=25, depth=160, amount=0.55, glare=True):
    """Distance haze using the mist pass in the compositor (Blender 5 API)."""
    sc = bpy.context.scene
    vl = sc.view_layers[0]; vl.use_pass_mist = True
    w = sc.world
    w.mist_settings.start = start; w.mist_settings.depth = depth; w.mist_settings.falloff = "QUADRATIC"
    tree = bpy.data.node_groups.new("comp", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = tree.nodes; L = tree.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = amount
    L.new(rl.outputs["Mist"], mul.inputs[0]); L.new(mul.outputs[0], mix.inputs["Factor"])
    L.new(rl.outputs["Image"], mix.inputs["A"]); mix.inputs["B"].default_value = (*color, 1)
    last = mix.outputs["Result"]
    if glare:
        try:
            g = N.new("CompositorNodeGlare")
            try:
                g.glare_type = "BLOOM"
            except Exception:
                g.glare_type = "FOG_GLOW"
            for k, v in (("Threshold", 1.2), ("Strength", 0.25), ("Size", 0.5)):
                if k in g.inputs:
                    g.inputs[k].default_value = v
            L.new(last, g.inputs[0]); last = g.outputs[0]
        except Exception as e:
            print("glare skipped", e)
    L.new(last, out.inputs[0])
    sc.compositing_node_group = tree
    return tree


def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
