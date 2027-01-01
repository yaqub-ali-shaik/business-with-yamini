"""Reel 22 cover B: the weighing scale, ray traced. Builds only the first part of reel_bigg22.py.
Blender -b --python cover_bigg22.py -- out.png [percent] [samples]"""
import os, sys, math
H0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H0); A = sys.argv[sys.argv.index("--") + 1:]
p = os.path.join(H0, "reel_bigg22.py"); src = open(p).read().split("# ---------------- home (2000)")[0]
sys.argv = sys.argv[:sys.argv.index("--")]; exec(compile(src.replace("__file__", repr(p)), p, "exec"))
import quality as Q
bpy.context.view_layer.update()
keep = {o for o in bpy.data.objects if abs(o.matrix_world.translation.x - 1000) < 8}
def fam(o): return {o} | set(o.children_recursive)
for s in PAN: keep |= fam(PAN[s])
keep |= fam(BEAM)
for o in list(bpy.data.objects):
    if o not in keep or o.name.split(".")[0] in ("sc_lf", "sc_logo", "sc_n", "sc_k", "sc_r", "sc_b"): bpy.data.objects.remove(o, do_unlink=True)
a = math.radians(-11); BEAM.rotation_euler = (0, -a, 0)
for sd, e_ in PAN.items(): e_.location = BEAM.location + V(sd * 1.17 * math.cos(a), 0, sd * 1.17 * math.sin(a) - .05)
S.box("cv_back", (40, .2, 20), mat_simple("cv_back", (.030, .018, .022), rough=.9), SC + V(0, 6, 10))
b = bpy.data.materials["gold"].node_tree.nodes["Principled BSDF"] if "gold" in bpy.data.materials else None
if b: b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = .24
w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .035, .03, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .35
Q.area("key", SC + V(-3.4, -4.2, 5.0), 520, 1.6, (1, .86, .66), SC + V(.4, 0, 1.3)); Q.area("rim", SC + V(3.6, 3.0, 3.6), 620, 1.2, (1, .62, .30), SC + V(0, 0, 1.6))
Q.area("rim2", SC + V(-3.4, 3.4, 2.6), 300, 1.0, (.62, .30, 1), SC + V(0, 0, 1.4)); Q.area("wall", SC + V(0, 4.4, .5), 240, 1.6, (.75, .22, .62), SC + V(0, 6, 2.6)); Q.area("fill", SC + V(1.6, -7, 2.0), 90, 3, (1, .9, .8), SC + V(.6, 0, 1.1))
c = bpy.data.cameras.new("cv"); co = bpy.data.objects.new("cv", c); sc.collection.objects.link(co); c.lens = 50; c.sensor_width = 36; co.location = SC + V(0, -10.2, 2.78); co.rotation_euler = (V(*SC) + V(0, .2, 2.35) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = co
c.dof.use_dof = True; c.dof.focus_distance = 10.3; c.dof.aperture_fstop = 1.2
S.render_settings(1080, 1920, samples=12, fast=True, motion_blur=False); Q.engine("cycles", int(A[2]) if len(A) > 2 else 64, blur=False)
sc.render.resolution_percentage = int(A[1]) if len(A) > 1 else 40; sc.render.filepath = os.path.abspath(A[0]); bpy.ops.render.render(write_still=True); print("COVER DONE")
