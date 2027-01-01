"""Props: brand stickers, phone with screen, cash bundles, glass tower, traffic signal."""
import bpy, bmesh, math, os
from mathutils import Vector
import scene as S
from auto import mat_simple, rounded_box, cylinder, tube, _obj

UI = os.path.join(S.ROOT, "assets", "ui")
_M = {}


def img_mat(name, path, rough=0.4, emit=0.0):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "CLIP"
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit:
        L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    _M[name] = m
    return m


def quad(name, w, h, mat, parent, loc, rot):
    """Plane with UVs 0..1, normal +Z before rotation."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob


def stickers(auto_name, kind):
    """Brand stickers on both rear sides and the rear canvas."""
    root = bpy.data.objects[auto_name]
    m = img_mat(f"sticker_{kind}", os.path.join(UI, f"sticker_{kind}.png"), rough=0.35)
    # sides: normal +Z rotated to face +/-Y
    quad(f"{auto_name}.stk_L", 0.36, 0.15, m, root, (-0.78, 0.625, 0.76), (math.pi / 2, 0, math.pi))
    quad(f"{auto_name}.stk_R", 0.36, 0.15, m, root, (-0.78, -0.625, 0.76), (math.pi / 2, 0, 0))
    quad(f"{auto_name}.stk_B", 0.42, 0.18, m, root, (-1.415, 0, 1.06), (math.pi / 2, 0, -math.pi / 2))


def phone(name, screen_png, parent=None, emit=1.2):
    """Phone 7.5 x 16 cm. Screen faces +Z of the phone object; long axis is local Y."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    rounded_box(name + ".body", (0.075, 0.16, 0.009), 0.006, [mat_simple("phone_body", (0.02, 0.02, 0.025), rough=0.25, metal=0.5)], root)
    scr = quad(name + ".screen", 0.069, 0.15, img_mat(f"screen_{os.path.basename(screen_png)}", screen_png, rough=0.08, emit=emit), root,
               (0, 0, 0.0047), (0, 0, 0))
    return root, scr


def set_screen(scr, png, emit=1.2):
    scr.data.materials[0] = img_mat(f"screen_{os.path.basename(png)}", png, rough=0.08, emit=emit)


def note_mat():
    if "note" in _M:
        return _M["note"]
    m = bpy.data.materials.new("cash_note"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.7
    tc = N.new("ShaderNodeTexCoord")
    w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 60; w.inputs["Distortion"].default_value = 4
    L.new(tc.outputs["Object"], w.inputs["Vector"])
    cr = N.new("ShaderNodeMapRange"); cr.inputs[3].default_value = 0.0; cr.inputs[4].default_value = 1.0
    L.new(w.outputs["Fac"], cr.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.20, 0.15, 0.30, 1); mix.inputs["B"].default_value = (0.36, 0.30, 0.46, 1)
    L.new(cr.outputs[0], mix.inputs["Factor"]); L.new(mix.outputs["Result"], b.inputs["Base Color"])
    _M["note"] = m
    return m


def notes(name, count=6, parent=None, fan=6.0):
    """A small fanned bundle of plain cash notes (15 x 6.6 cm). Returns root; children are the notes in order."""
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    if parent:
        root.parent = parent
    kids = []
    for i in range(count):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=6, y_segments=2, size=0.5)
        bmesh.ops.scale(bm, vec=Vector((0.15, 0.066, 1)), verts=bm.verts)
        for v in bm.verts:  # slight bend
            v.co.z += 0.004 * (v.co.x / 0.075) ** 2
        ob = _obj(f"{name}.n{i}", bm, [note_mat()], root, smooth=True, solidify=0.0004)
        ob.location = (0, 0, i * 0.0008)
        ob.rotation_euler = (0, 0, math.radians((i - count / 2) * fan / count))
        kids.append(ob)
    return root, kids


def glass_tower(name, loc, size=(22, 22, 78)):
    m = bpy.data.materials.new("tower_glass"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    br = N.new("ShaderNodeTexBrick"); br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.06
    br.inputs["Brick Width"].default_value = 1.5; br.inputs["Row Height"].default_value = 3.6
    br.inputs["Color1"].default_value = (0.05, 0.09, 0.13, 1); br.inputs["Color2"].default_value = (0.07, 0.11, 0.15, 1)
    br.inputs["Mortar"].default_value = (0.55, 0.57, 0.6, 1)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    add = N.new("ShaderNodeMath"); L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(add.outputs[0], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
    L.new(comb.outputs[0], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.04; rr.inputs[4].default_value = 0.5
    L.new(br.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], b.inputs["Roughness"])
    mm = N.new("ShaderNodeMapRange"); mm.inputs[3].default_value = 0.7; mm.inputs[4].default_value = 0.2
    L.new(br.outputs["Fac"], mm.inputs[0]); L.new(mm.outputs[0], b.inputs["Metallic"])
    t = S.box(name, size, m, loc=(loc[0], loc[1], size[2] / 2))
    S.box(name + ".crown", (size[0] * 0.8, size[1] * 0.8, 3), mat_simple("crown", (0.6, 0.62, 0.65), rough=0.4, metal=0.6),
          loc=(loc[0], loc[1], size[2] + 1.5))
    return t


def signal_pole(name, loc, facing=0.0):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, facing)
    metal = mat_simple("signal_metal", (0.12, 0.12, 0.12), rough=0.5, metal=0.6)
    cylinder(name + ".pole", 0.07, 4.2, [metal], root, loc=(0, 0, 2.1), segs=12)
    rounded_box(name + ".head", (0.3, 0.32, 0.95), 0.03, [metal], root, loc=(0, 0, 4.4))
    lights = []
    for i, (c, on) in enumerate((((1, 0.05, 0.02), 1), ((1, 0.6, 0.02), 0), ((0.05, 1, 0.2), 0))):
        m = mat_simple(f"sig{i}{name}", (c[0] * 0.2, c[1] * 0.2, c[2] * 0.2), rough=0.1, emit=c, emit_strength=8 if on else 0.0)
        lights.append(cylinder(name + f".l{i}", 0.09, 0.04, [m], root, loc=(-0.17, 0, 4.7 - i * 0.29), rot=(0, math.pi / 2, 0), segs=20))
    return root, lights
