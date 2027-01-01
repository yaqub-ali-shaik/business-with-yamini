"""Build realistic people with MPFB (MakeHuman for Blender). All assets CC0.

make_person(spec) -> (body, rig)
spec keys: name, gender (0 female..1 male), age (0.5 = 25y, 0.6 ~ 35y),
weight, muscle, height, race {asian,caucasian,african}, skin, hair,
eyebrows, clothes [..], face {target_name: value}
"""
import bpy
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

DEFAULT = {
    "gender": 1.0, "age": 0.6, "muscle": 0.5, "weight": 0.55, "proportions": 0.5,
    "height": 0.45, "cupsize": 0.5, "firmness": 0.5,
    "race": {"asian": 0.45, "caucasian": 0.4, "african": 0.15},
}


def make_person(spec):
    info = HumanService._create_default_human_info_dict()
    ph = dict(DEFAULT)
    for k in ("gender", "age", "muscle", "weight", "proportions", "height", "cupsize", "firmness"):
        if k in spec:
            ph[k] = spec[k]
    if "race" in spec:
        ph["race"] = spec["race"]
    info["phenotype"] = ph
    info["name"] = spec.get("name", "person")
    info["rig"] = spec.get("rig", "default")
    info["eyes"] = "high-poly/high-poly.mhclo"
    info["eyebrows"] = spec.get("eyebrows", "eyebrow001/eyebrow001.mhclo")
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"
    info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"
    if spec.get("hair"):
        info["hair"] = spec["hair"]
    info["clothes"] = list(spec.get("clothes", []))
    info["skin_mhmat"] = spec.get("skin", "indian_male_mid/indian_male_mid.mhmat")
    info["skin_material_type"] = "ENHANCED_SSS"
    info["eyes_material_type"] = "MAKESKIN"
    info["targets"] = [{"target": k, "value": v} for k, v in spec.get("face", {}).items()]

    settings = HumanService.get_default_deserialization_settings()
    settings["subdiv_levels"] = spec.get("subdiv", 1)
    body = HumanService.deserialize_from_dict(info, settings)
    rig = body.parent if body.parent and body.parent.type == "ARMATURE" else None
    if spec.get("moustache"):
        add_moustache(body, rig, **spec["moustache"])
    return body, rig


def _landmarks(co):
    import numpy as np
    H = co[:, 2].max()
    cand = np.where((co[:, 2] > H - 0.27) & (np.abs(co[:, 0]) < 0.01))[0]
    nose = cand[np.argmin(co[cand, 1])]
    return co[nose]


def add_moustache(body, rig, count=7000, length=0.0062, thick=0.00011, color=(0.006, 0.005, 0.0045), style="full"):
    """Grow real hair strands on the upper lip. Parented to the head bone so it follows the head."""
    import numpy as np, random
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    mw = body.matrix_world
    co = np.array([mw @ v.co for v in me.vertices])
    xn, yn, zn = _landmarks(co)
    me.calc_loop_triangles()
    tris = []
    for t in me.loop_triangles:
        p = [Vector(co[i]) for i in t.vertices]
        c = (p[0] + p[1] + p[2]) / 3
        x, y, z = c.x - xn, c.y - yn, c.z - zn
        w = 0.029 + (0.006 if style == "full" else 0.0)
        if -0.0225 < z < -0.0110 and abs(x) < w - 0.25 * (z + 0.0225) and y < 0.042:
            area = (p[1] - p[0]).cross(p[2] - p[0]).length / 2
            n = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
            if n.y > 0:
                n = -n
            tris.append((p, n, area))
    ev.to_mesh_clear()
    if not tris:
        print("MOUSTACHE: no area found"); return None
    areas = np.array([t[2] for t in tris]); areas /= areas.sum()
    rnd = random.Random(3)
    pts = []
    for k in np.random.default_rng(5).choice(len(tris), count, p=areas):
        p, n, _ = tris[k]
        a, b = rnd.random(), rnd.random()
        if a + b > 1:
            a, b = 1 - a, 1 - b
        root = p[0] + (p[1] - p[0]) * a + (p[2] - p[0]) * b
        side = 1 if root.x - xn > 0 else -1
        lat = min(1.0, abs(root.x - xn) / 0.03)
        d = (n * 0.06 + Vector((side * (0.12 + 0.45 * lat), 0, -1.0))).normalized()
        L = length * (0.6 + 0.6 * rnd.random()) * (1.1 - 0.3 * lat)
        jitter = Vector((rnd.gauss(0, 0.12), rnd.gauss(0, 0.03), rnd.gauss(0, 0.08)))
        segs = []
        for s in range(4):
            f = s / 3
            droop = Vector((0, 0.12 * f * f * L, -0.2 * f * f * L))
            segs.append(root + (d + jitter * f) * L * f + droop + n * (0.0003 + 0.0006 * f))
        pts.append(segs)
    cv = bpy.data.hair_curves.new("moustache")
    cv.add_curves([4] * len(pts))
    flat = [c for s in pts for v in s for c in v]
    cv.attributes["position"].data.foreach_set("vector", flat)
    rad = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT")
    rv = []
    for _ in pts:
        rv += [thick, thick * 0.85, thick * 0.6, thick * 0.25]
    rad.data.foreach_set("value", rv)
    ob = bpy.data.objects.new(body.name.split(".")[0] + ".moustache", cv)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new("moustache_hair")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.62
    try:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    cv.materials.append(mat)
    if rig:
        head = next((b for b in ("head", "Head", "mixamorig:Head") if b in rig.data.bones), None)
        if head:
            ob.parent = rig
            ob.parent_type = "BONE"
            ob.parent_bone = head
            bm = rig.matrix_world @ rig.data.bones[head].matrix_local
            from mathutils import Matrix
            ob.matrix_parent_inverse = (bm @ Matrix.Translation((0, rig.data.bones[head].length, 0))).inverted()
    return ob


# ---------------- posing ----------------

def _bone_world(rig, name, tail=False):
    b = rig.data.bones[name]
    return rig.matrix_world @ (b.tail_local if tail else b.head_local)


def add_ik(rig, bone, target, chain, pole=None, pole_angle=0.0):
    pb = rig.pose.bones[bone]
    c = pb.constraints.new("IK")
    c.target = target
    c.chain_count = chain
    if pole is not None:
        c.pole_target = pole
        c.pole_angle = pole_angle
    return c


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.04
    if parent:
        e.parent = parent
    e.location = loc
    return e


def curl_fingers(rig, side, amount=1.0, thumb=0.6):
    import math
    for f in range(2, 6):
        for k in range(1, 4):
            n = f"finger{f}-{k}.{side}"
            if n in rig.pose.bones:
                pb = rig.pose.bones[n]; pb.rotation_mode = "XYZ"
                pb.rotation_euler = (math.radians(55 * amount if k == 1 else 70 * amount), 0, 0)
    for k in range(1, 4):
        n = f"finger1-{k}.{side}"
        if n in rig.pose.bones:
            pb = rig.pose.bones[n]; pb.rotation_mode = "XYZ"
            pb.rotation_euler = (math.radians(25 * thumb), 0, math.radians((-20 if side == "L" else 20) * thumb))


def seat_driver(rig, auto_name, lean=8.0):
    """Sit a person on the auto's driver seat, hands on the grips, feet on the floor (IK)."""
    import math
    from mathutils import Matrix, Vector
    auto = bpy.data.objects[auto_name]
    bpy.context.view_layer.update()
    seat = bpy.data.objects[f"{auto_name}.seat_driver"].matrix_world.translation
    # face the auto's +X: MPFB humans face -Y
    rig.rotation_euler = (0, 0, auto.matrix_world.to_euler().z + math.pi / 2)
    bpy.context.view_layer.update()
    # hip centre in rest pose (between the upper legs)
    hip = (rig.data.bones["upperleg01.L"].head_local + rig.data.bones["upperleg01.R"].head_local) / 2
    rig.location = Vector((0, 0, 0))
    bpy.context.view_layer.update()
    hip_w = rig.matrix_world @ hip
    rig.location = seat - hip_w + Vector((0, 0, 0.09))
    bpy.context.view_layer.update()
    fwd = auto.matrix_world.to_3x3() @ Vector((1, 0, 0))
    up = Vector((0, 0, 1))
    targets = {}
    # legs
    for s in ("L", "R"):
        foot = bpy.data.objects[f"{auto_name}.foot.{s}"]
        tgt = empty(f"{rig.name}.footIK.{s}", (0, 0, 0)); tgt.parent = foot
        knee = empty(f"{rig.name}.kneePole.{s}", (foot.location.x + 0.4, foot.location.y, foot.location.z + 0.6), parent=auto)
        add_ik(rig, f"lowerleg02.{s}", tgt, 4, knee, math.radians(-90))
        # hands
        grip = bpy.data.objects[f"{auto_name}.grip.{s}"]
        tg = empty(f"{rig.name}.handIK.{s}", tuple(grip.location), parent=auto)
        targets[s] = tg
        side = 1 if s == "L" else -1
        side_v = auto.matrix_world.to_3x3() @ Vector((0, side, 0))
        elbow = empty(f"{rig.name}.elbowPole.{s}", (grip.location.x - 0.5, grip.location.y + side * 0.45, grip.location.z - 0.35), parent=auto)
        add_ik(rig, f"lowerarm02.{s}", tg, 4, elbow, math.radians(-90))
        curl_fingers(rig, s, 1.0)
    # lean the upper body a little forward
    for b in ("spine03", "spine02"):
        pb = rig.pose.bones[b]; pb.rotation_mode = "XYZ"
        pb.rotation_euler = (math.radians(lean / 2), 0, 0)
    # the driver rides with the auto
    mw = rig.matrix_world.copy(); rig.parent = auto; rig.matrix_world = mw
    bpy.context.view_layer.update()
    return targets


def stand(rig, at, facing, arm_out=0.06):
    """Place a person standing at 'at' (x,y) facing angle (radians, 0 = facing -Y default), arms hanging (IK)."""
    import math
    from mathutils import Vector
    rig.location = (at[0], at[1], 0.16 if len(at) < 3 else at[2])
    rig.rotation_euler = (0, 0, facing)
    bpy.context.view_layer.update()
    for s, sg in (("L", 1), ("R", -1)):
        sh = rig.matrix_world @ rig.data.bones[f"upperarm01.{s}"].head_local
        side = rig.matrix_world.to_3x3() @ Vector((sg, 0, 0))
        back = rig.matrix_world.to_3x3() @ Vector((0, 1, 0))
        hand = empty(f"{rig.name}.hand.{s}", sh + Vector((0, 0, -0.64)) + side * arm_out - back * 0.04)
        pole = empty(f"{rig.name}.elb.{s}", sh + Vector((0, 0, -0.3)) + back * 0.5 + side * 0.1)
        add_ik(rig, f"lowerarm02.{s}", hand, 4, pole, math.radians(-90))
        curl_fingers(rig, s, 0.35, 0.3)
    bpy.context.view_layer.update()


def seat_passenger(rig, auto_name, offset_y=0.0, hands="lap"):
    """Sit a person on the rear bench, facing forward. Returns dict of IK targets (hand.L/R) parented to the auto."""
    import math
    from mathutils import Vector
    auto = bpy.data.objects[auto_name]
    bpy.context.view_layer.update()
    rig.parent = None
    rig.rotation_euler = (0, 0, auto.matrix_world.to_euler().z + math.pi / 2)
    rig.location = (0, 0, 0)
    bpy.context.view_layer.update()
    hip = (rig.data.bones["upperleg01.L"].head_local + rig.data.bones["upperleg01.R"].head_local) / 2
    seat_local = Vector((-0.80, offset_y, 0.72 + 0.10))
    seat_w = auto.matrix_world @ seat_local
    rig.location = seat_w - (rig.matrix_world @ hip)
    bpy.context.view_layer.update()
    # ride with the auto
    mw = rig.matrix_world.copy(); rig.parent = auto; rig.matrix_world = mw
    up = Vector((0, 0, 1)); fwd = auto.matrix_world.to_3x3() @ Vector((1, 0, 0))
    tg = {}
    for s, sg in (("L", 1), ("R", -1)):
        foot = empty(f"{rig.name}.footIK.{s}", (-0.38, offset_y + sg * 0.13, 0.37), parent=auto)
        knee = empty(f"{rig.name}.knee.{s}", (0.1, offset_y + sg * 0.2, 1.1), parent=auto)
        add_ik(rig, f"lowerleg02.{s}", foot, 4, knee, math.radians(-90))
        hand = empty(f"{rig.name}.handIK.{s}", (-0.52, offset_y + sg * 0.12, 0.80), parent=auto)
        elb = empty(f"{rig.name}.elb.{s}", (-0.9, offset_y + sg * 0.45, 0.75), parent=auto)
        add_ik(rig, f"lowerarm02.{s}", hand, 4, elb, math.radians(-90))
        curl_fingers(rig, s, 0.4, 0.3)
        tg[s] = hand
    bpy.context.view_layer.update()
    return tg
