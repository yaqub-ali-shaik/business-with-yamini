"""quality_test.py -- <scene night|home|table> <engine now|eevee|cycles> <frame> <samples> <out.png>"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import quality as Q
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; scn, eng, f, smp, out = a[0], a[1], int(a[2]), int(a[3]), a[4]; sc = bpy.context.scene; sc.frame_set(f)
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
if eng != "now":
    if scn == "night":
        c = sc.camera.matrix_world.translation; lamp = next(o for o in bpy.data.objects if o.type == "MESH" and any(m and m.name == "scooter_lamp" for m in o.data.materials)); x = (lamp.matrix_world @ Vector(lamp.bound_box[0])).x
        Q.wet_night_street(focus=x); Q.rain(-20, 45, -5, 7, 1, 82); Q.headlight(lamp)
    elif scn == "home": 
        ph = bpy.data.objects["ps_home"] if "ps_home" in bpy.data.objects else next(o for o in bpy.data.objects if o.name.startswith("ph24")); p = ph.matrix_world.translation; h = Vector((3000, -.95, 1.32)); Q.evening_room("hw", ["hw2"], p + (h - p).normalized() * .03, h)
    elif scn == "table": Q.contrast_lights(["t_k"], ["t_bg"], "t_r")
    sc.camera.data.dof.aperture_fstop = {"night": 2.8, "home": 2.8, "table": 4.5}[scn]
    Q.engine(eng, smp)
if os.environ.get("SEQ"):                     # SEQ=first,last,step,start : a clip, frames into folder <out>
    p, q, st, k = map(int, os.environ["SEQ"].split(",")); os.makedirs(out, exist_ok=True); t = time.time()
    for n, fr in enumerate(range(p + k, q + 1, st)):
        sc.frame_set(fr); sc.render.filepath = os.path.abspath(f"{out}/f{fr:04d}.png"); bpy.ops.render.render(write_still=True)
    print("TIME seq", n + 1, "frames", round((time.time() - t) / (n + 1), 1), "s each"); sys.exit()
sc.render.filepath = os.path.abspath(out); t = time.time(); bpy.ops.render.render(write_still=True); a = time.time() - t
if os.environ.get("ONCE"): print("TIME", scn, eng, round(a, 1)); sys.exit()
t = time.time(); bpy.ops.render.render(write_still=True); print("TIME", scn, eng, smp, "first", round(a, 1), "s, next", round(time.time() - t, 1), "s")
