"""Renders what plays on the living-room TV: a broadcast match frame and 3 ad product shots (invented brands).
Run in Blender:  Blender -b --python make_tv_frames.py -- match|ads
Then run tv_text.py (normal Python) to add the ad brand lines.
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import mat_simple, cylinder, rounded_box, build_auto

UI = os.path.join(S.ROOT, "assets", "ui")
mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "match"
S.reset(); sc = bpy.context.scene

if mode == "rain":
    import cricket
    cricket.stadium("rcb", wet=True)
    cricket.covers()
    r = cricket.rain("rain", (0, 0, 0), size=(70, 120, 30), count=60000, drop=0.9)
    cam = S.camera(lens=110); cam.location = (0.4, 34.0, 4.2); S.aim(cam, (0.0, -9.5, 1.3))
    S.render_settings(1280, 720, samples=16, fast=True)
    sc.render.filepath = os.path.join(UI, "tv_rain.png"); bpy.ops.render.render(write_still=True)
elif mode == "match":
    import cricket
    cricket.stadium("srh")
    rb, ob_, Tb = cricket.player("srh", "bat1", subdiv=0)
    ob_.location = (0.35, -9.2, 0.0); ob_.rotation_euler = (0, 0, math.pi)
    Tb["L"].location = (0.02, -0.28, 0.86); Tb["R"].location = (-0.04, -0.27, 0.80)
    bpy.context.view_layer.update(); cricket.bat("bat", rb, "R"); cricket.helmet("helm", rb, "srh")
    rw, ow, Tw = cricket.player("mi", "bowl1", skin="indian_male_mid/indian_male_mid.mhmat", subdiv=0)
    ow.location = (0.5, 9.4, 0.0)
    Tw["R"].location = (-0.18, -0.10, 2.05); Tw["L"].location = (0.30, -0.45, 1.10)
    rk, ok, Tk = cricket.player("mi", "keep1", skin="indian_male_mid/indian_male_mid.mhmat", subdiv=0)
    ok.location = (0.2, -12.0, 0.0); ok.rotation_euler = (0, 0, math.pi)
    ru, ou, Tu = cricket.player("srh", "nonstr", subdiv=0)
    ou.location = (-1.4, 10.4, 0.0); ou.rotation_euler = (0, 0, math.pi)
    cam = S.camera(lens=110); cam.location = (0.4, 34.0, 4.2); S.aim(cam, (0.0, -9.5, 1.3))
    S.render_settings(1280, 720, samples=16, fast=True)
    sc.render.filepath = os.path.join(UI, "tv_match.png"); bpy.ops.render.render(write_still=True)
else:
    # one studio per ad, rendered one after another
    ADS = {
        "tv_ad1": ((0.55, 0.03, 0.04), "can"),
        "tv_ad2": ((0.02, 0.06, 0.22), "phone"),
        "tv_ad3": ((0.75, 0.45, 0.03), "auto"),
    }
    for name, (bg, kind) in [(mode, ADS[mode])]:
        w = bpy.data.worlds.new("w"); sc.world = w
        w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
        back = mat_simple("sweep", bg, rough=0.6)
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); bpy.context.object.data.materials.append(back)
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(back)
        key = bpy.data.lights.new("key", "AREA"); key.size = 3; key.energy = 900
        ko = bpy.data.objects.new("key", key); sc.collection.objects.link(ko); ko.location = (-3, -3, 4); S.aim(ko, (0, 0, 0.5))
        rim = bpy.data.lights.new("rim", "AREA"); rim.size = 2; rim.energy = 700; rim.color = (1, 0.95, 0.9)
        ro = bpy.data.objects.new("rim", rim); sc.collection.objects.link(ro); ro.location = (3, 3, 3); S.aim(ro, (0, 0, 0.5))
        root = bpy.data.objects.new("prod", None); sc.collection.objects.link(root)
        cam = S.camera(lens=60)
        if kind == "can":
            alu = mat_simple("can_body", (0.85, 0.05, 0.06), rough=0.2, metal=0.8, coat=0.6)
            top = mat_simple("can_top", (0.8, 0.8, 0.82), rough=0.25, metal=1.0)
            for k, x in enumerate((-0.35, 0.35)):
                cylinder(f"can{k}", 0.165, 0.62, [alu], root, loc=(x - 0.6, 0.3 * k, 0.31), segs=48)
                cylinder(f"lid{k}", 0.15, 0.02, [top], root, loc=(x - 0.6, 0.3 * k, 0.63), segs=48)
                cylinder(f"band{k}", 0.167, 0.16, [mat_simple("can_band", (0.95, 0.93, 0.9), rough=0.25, coat=0.6)], root, loc=(x - 0.6, 0.3 * k, 0.36), segs=48)
                cylinder(f"stripe{k}", 0.168, 0.03, [mat_simple("can_stripe", (0.05, 0.05, 0.06), rough=0.3)], root, loc=(x - 0.6, 0.3 * k, 0.36), segs=48)
            cam.location = (-0.6, -3.2, 1.0); S.aim(cam, (-0.6, 0.15, 0.4))
            cam.location.x += 0.9; S.aim(cam, (-0.25, 0.15, 0.4))
        elif kind == "phone":
            body = mat_simple("ph_body", (0.75, 0.78, 0.82), rough=0.2, metal=1.0)
            from props import img_mat
            glass = img_mat("ph_wall", os.path.join(UI, "nova_wall.png"), rough=0.05, emit=1.0)
            rounded_box("ph", (0.38, 0.03, 0.8), 0.04, [body], root, loc=(-0.45, 0, 0.6), rot=(0, 0, 0.35))
            from props import quad
            quad("ph_scr", 0.35, 0.77, glass, root, (-0.4437, -0.0165, 0.6), (math.pi / 2, 0, 0.35))
            cam.location = (0.2, -3.0, 0.8); S.aim(cam, (-0.1, 0, 0.6))
        else:
            build_auto("ad_auto", plate="TS 09 EV 2027")
            bpy.data.objects["ad_auto"].rotation_euler[2] = math.radians(-35)
            bpy.data.objects["ad_auto"].location = (0.9, 0.5, 0)
            cam.data.lens = 40; cam.location = (1.6, -5.0, 1.2); S.aim(cam, (-0.2, 0.3, 0.8))
        S.render_settings(1280, 720, samples=16, fast=True)
        sc.render.filepath = os.path.join(UI, name + "_raw.png"); bpy.ops.render.render(write_still=True)
