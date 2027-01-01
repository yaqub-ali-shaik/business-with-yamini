"""Home sets for the reels: a living room at night with a TV, sofa, and a way to sit people down.

living_room(origin=(HX, HY)) -> dict with 'tv_screens' (name -> quad), 'tv_light', 'sofa_seats' (world points), 'root'
seat(rig, root_loc, facing, seat_z) -> dict of IK targets ('L','R' hands, plus 'root')
The room's TV sits on the +Y wall facing -Y; the sofa faces +Y.
"""
import bpy, math, os
from mathutils import Vector, Matrix
import scene as S
from auto import mat_simple, rounded_box, cylinder
from props import img_mat, quad

UI = os.path.join(S.ROOT, "assets", "ui")


def _box(name, size, mat, loc, parent, rz=0.0):
    ob = S.box(name, size, mat, loc)
    ob.rotation_euler[2] = rz
    ob.parent = parent
    return ob


def living_room(origin=(2000.0, 0.0), tv_images=("tv_match", "tv_ad1", "tv_ad2", "tv_ad3")):
    ox, oy = origin
    root = bpy.data.objects.new("home", None); bpy.context.scene.collection.objects.link(root)
    root.location = (ox, oy, 0)
    W, D, H = 5.4, 5.0, 2.9           # room width (x), depth (y), height
    floor = S.pbr("fine_grained_wood", scale=0.6, tint=(0.78, 0.6, 0.45))
    wall = mat_simple("wall_paint", (0.62, 0.55, 0.47), rough=0.85)
    accent = mat_simple("wall_accent", (0.16, 0.22, 0.25), rough=0.8)
    ceil = mat_simple("ceiling", (0.7, 0.68, 0.64), rough=0.9)
    _box("floor", (W, D, 0.05), floor, (0, 0, -0.025), root)
    _box("ceil", (W, D, 0.05), ceil, (0, 0, H + 0.025), root)
    _box("wall_tv", (W, 0.1, H), accent, (0, D / 2 + 0.05, H / 2), root)
    _box("wall_back", (W, 0.1, H), wall, (0, -D / 2 - 0.05, H / 2), root)
    _box("wall_L", (0.1, D, H), wall, (-W / 2 - 0.05, 0, H / 2), root)
    # right wall with a curtained window (night outside)
    _box("wall_R_lo", (0.1, D, 0.9), wall, (W / 2 + 0.05, 0, 0.45), root)
    _box("wall_R_hi", (0.1, D, 0.6), wall, (W / 2 + 0.05, 0, H - 0.3), root)
    _box("wall_R_a", (0.1, 1.2, H), wall, (W / 2 + 0.05, -1.9, H / 2), root)
    _box("wall_R_b", (0.1, 1.2, H), wall, (W / 2 + 0.05, 1.9, H / 2), root)
    night = mat_simple("night_out", (0.02, 0.03, 0.06), emit=(0.03, 0.05, 0.12), emit_strength=1.0)
    _box("night", (0.05, 6.0, 4.0), night, (W / 2 + 2.2, 0, 1.6), root)
    cur = mat_simple("curtain", (0.45, 0.32, 0.22), rough=0.95)
    for k, yy in enumerate((-1.05, 1.05)):
        for j in range(6):   # folds
            _box(f"curtain{k}{j}", (0.06, 0.16, 2.6), cur, (W / 2 - 0.08 - 0.03 * (j % 2), yy + (j - 2.5) * 0.14, 1.35), root)
    # skirting + TV wall shelf
    wood = mat_simple("unit_wood", (0.22, 0.14, 0.09), rough=0.45, coat=0.3)
    _box("tv_unit", (2.4, 0.42, 0.45), wood, (0, D / 2 - 0.21, 0.225), root)
    _box("tv_unit_top", (2.44, 0.45, 0.03), mat_simple("unit_top", (0.08, 0.06, 0.05), rough=0.3, coat=0.5), (0, D / 2 - 0.22, 0.46), root)
    # TV: 65 inch, 1.44 x 0.81
    tvb = mat_simple("tv_bezel", (0.01, 0.01, 0.012), rough=0.25, metal=0.3)
    _box("tv_body", (1.48, 0.05, 0.85), tvb, (0, D / 2 - 0.12, 1.3), root)
    screens = {}
    for n in tv_images:
        q = quad("tv." + n, 1.44, 0.81, img_mat("tvimg_" + n, os.path.join(UI, n + ".png"), rough=0.12, emit=1.0), root,
                 (0, D / 2 - 0.15, 1.3), (math.pi / 2, 0, 0))
        screens[n] = q
    # TV light (glow onto the room); colour keyed per frame by the reel
    L = bpy.data.lights.new("tv_light", "AREA"); L.shape = "RECTANGLE"; L.size = 1.4; L.size_y = 0.8; L.energy = 60
    tl = bpy.data.objects.new("tv_light", L); bpy.context.scene.collection.objects.link(tl)
    tl.parent = root; tl.location = (0, D / 2 - 0.2, 1.3); tl.rotation_euler = (math.pi / 2, 0, math.pi)
    # sofa (3-seater) facing +Y
    fab = mat_simple("sofa_fabric", (0.09, 0.16, 0.17), rough=0.95, bump=0.3, bump_scale=400)
    sy = -1.05
    rounded_box("sofa_base", (2.3, 0.9, 0.33), 0.06, [fab], root, loc=(0, sy, 0.165))
    rounded_box("sofa_back", (2.3, 0.22, 0.55), 0.08, [fab], root, loc=(0, sy - 0.38, 0.68))
    for sx in (-1.22, 1.22):
        rounded_box("sofa_arm", (0.2, 0.9, 0.58), 0.07, [fab], root, loc=(sx, sy, 0.29))
    for k, sx in enumerate((-0.74, 0, 0.74)):
        rounded_box(f"cushion{k}", (0.72, 0.78, 0.12), 0.05, [fab], root, loc=(sx, sy + 0.04, 0.39))
    seats = [(ox + sx, oy + sy - 0.10, 0.45) for sx in (-0.46, 0.0, 0.46)]
    # rug, coffee table, lamp, plant pot, wall frames
    rug = mat_simple("rug", (0.42, 0.18, 0.12), rough=1.0, bump=0.5, bump_scale=600)
    _box("rug", (2.6, 1.8, 0.012), rug, (0, 0.3, 0.006), root)
    rounded_box("coffee_top", (1.1, 0.55, 0.04), 0.02, [wood], root, loc=(0, 0.15, 0.4))
    for dx in (-0.48, 0.48):
        for dy in (-0.22, 0.22):
            _box("leg", (0.04, 0.04, 0.38), wood, (dx, 0.15 + dy, 0.19), root)
    cup = mat_simple("cup", (0.85, 0.83, 0.78), rough=0.3)
    cylinder("cup", 0.04, 0.09, [cup], root, loc=(0.3, 0.12, 0.465))
    brass = mat_simple("brass", (0.6, 0.45, 0.2), rough=0.3, metal=1.0)
    cylinder("lamp_pole", 0.012, 1.5, [brass], root, loc=(-2.25, -1.85, 0.75))
    shade = mat_simple("lamp_shade", (1.0, 0.85, 0.6), emit=(1.0, 0.72, 0.42), emit_strength=3.0)
    cylinder("lamp_shade", 0.2, 0.3, [shade], root, loc=(-2.25, -1.85, 1.55), r2=0.14)
    lp = bpy.data.lights.new("lamp", "POINT"); lp.energy = 70; lp.color = (1.0, 0.68, 0.4); lp.shadow_soft_size = 0.2
    lo = bpy.data.objects.new("lamp", lp); bpy.context.scene.collection.objects.link(lo); lo.parent = root; lo.location = (-2.25, -1.85, 1.5)
    pot = mat_simple("pot", (0.55, 0.3, 0.2), rough=0.8)
    cylinder("pot", 0.18, 0.4, [pot], root, loc=(2.2, 2.1, 0.2), r2=0.14)
    leaf = mat_simple("leaf", (0.05, 0.16, 0.05), rough=0.6)
    for k in range(9):
        a = k * 0.7
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(2.2 + 0.18 * math.cos(a), 2.1 + 0.18 * math.sin(a), 0.6 + 0.12 * (k % 3)))
        o = bpy.context.object; o.scale = (1.0, 0.5, 1.4); o.data.materials.append(leaf); o.parent = root
    frame = mat_simple("frame", (0.04, 0.03, 0.03), rough=0.4)
    art = mat_simple("art", (0.55, 0.42, 0.3), rough=0.7)
    for k, (fx, fz, fw, fh) in enumerate(((-1.5, 1.6, 0.6, 0.8), (1.5, 1.7, 0.5, 0.5))):
        _box(f"frame{k}", (fw, 0.03, fh), frame, (fx, D / 2 - 0.02, fz), root)
        _box(f"art{k}", (fw - 0.08, 0.02, fh - 0.08), art, (fx, D / 2 - 0.04, fz), root)
    # soft room fill so the room isn't black
    fl = bpy.data.lights.new("room_fill", "AREA"); fl.size = 4.0; fl.energy = 35; fl.color = (1.0, 0.82, 0.62)
    fo = bpy.data.objects.new("room_fill", fl); bpy.context.scene.collection.objects.link(fo); fo.parent = root; fo.location = (0, -0.5, H - 0.05)
    return {"root": root, "tv_screens": screens, "tv_light": tl, "seats": seats, "tv_center": (ox, oy + D / 2 - 0.15, 1.3),
            "D": D, "W": W}


BEND = 60.0
KNEE_POLE = 90.0


def seat(rig, at, facing=math.pi, seat_z=0.45):
    """Sit an MPFB rig with hips at 'at' (x, y) and seat height seat_z, facing angle (pi = facing +Y)."""
    from people import add_ik, empty, curl_fingers
    root = bpy.data.objects.new(rig.name + ".seat", None); bpy.context.scene.collection.objects.link(root)
    root.location = (at[0], at[1], 0); root.rotation_euler = (0, 0, facing)
    rig.parent = None; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    hip = (rig.data.bones["upperleg01.L"].head_local + rig.data.bones["upperleg01.R"].head_local) / 2
    rig.parent = root
    rig.location = Vector((0, 0, seat_z + 0.105)) - hip
    bpy.context.view_layer.update()
    T = {"root": root}
    # pre-bend the legs so the IK solver bends the knees forward (a straight leg can flip)
    for s in ("L", "R"):
        for b, a in ((f"upperleg01.{s}", BEND), (f"lowerleg01.{s}", -BEND)):
            pb = rig.pose.bones[b]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(a), 0, 0)
    bpy.context.view_layer.update()
    for s, sg in (("L", 1), ("R", -1)):
        foot = empty(f"{rig.name}.footIK.{s}", (sg * 0.17, -0.40, 0.09), parent=root)
        knee = empty(f"{rig.name}.knee.{s}", (sg * 0.18, -0.75, seat_z + 0.35), parent=root)
        add_ik(rig, f"lowerleg02.{s}", foot, 4, knee, math.radians(KNEE_POLE))
        hand = empty(f"{rig.name}.handIK.{s}", (sg * 0.14, -0.26, seat_z + 0.16), parent=root)
        elb = empty(f"{rig.name}.elb.{s}", (sg * 0.45, 0.35, seat_z + 0.15), parent=root)
        add_ik(rig, f"lowerarm02.{s}", hand, 4, elb, math.radians(-90))
        curl_fingers(rig, s, 0.45, 0.3)
        T[s] = hand
    pb = rig.pose.bones["spine03"]; pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(-6), 0, 0)
    bpy.context.view_layer.update()
    return T


def basis(normal, up):
    n = Vector(normal).normalized(); u = Vector(up)
    x = u.cross(n).normalized(); y = n.cross(x).normalized()
    return Matrix((x, y, n)).transposed()


def hold_phone(rig, hand_target, raised_local, eye_local, root, png, name="phone", emit=1.4):
    """Put a phone in the right hand: move the hand to raised_local (root space), attach the phone to the wrist with the
    screen toward eye_local, and leave the hand there. Returns (phone_root, screen_quad)."""
    from props import phone as _phone
    hand_target.location = raised_local; bpy.context.view_layer.update()
    PH, SCR = _phone(name, png, emit=emit)
    pb = rig.pose.bones["wrist.R"]; m = rig.matrix_world @ pb.matrix
    pw = m.translation; d = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    eye = root.matrix_world @ Vector(eye_local)
    c = pw + d * 0.07
    c = c + (eye - c).normalized() * 0.04
    PH.parent = rig; PH.parent_type = "BONE"; PH.parent_bone = "wrist.R"; bpy.context.view_layer.update()
    PH.matrix_world = Matrix.Translation(c) @ basis(eye - c, Vector((0, 0, 1))).to_4x4()
    bpy.context.view_layer.update()
    return PH, SCR
