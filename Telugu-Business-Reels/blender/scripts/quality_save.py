"""Builds reel 24 with its own script (unchanged), saves the scene as a .blend for quality tests, prints what is in it."""
import sys, os
import bpy
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel_blinkit24.py")
src = open(P).read(); cut = src.rindex("t0 = time.time()\nfor f in frames:")
sys.argv = [sys.argv[0], "--", "t:1.0", "12"]
g = {"__file__": P, "__name__": "reel"}; exec(compile(src[:cut], P, "exec"), g)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(P), "..", "out", "quality", "r24.blend"), compress=False)
for o in bpy.data.objects:
    if o.type == "LIGHT": print("LIGHT", o.name, o.data.type, round(o.data.energy, 1), [round(v, 1) for v in o.location])
print("MATS", sorted(m.name for m in bpy.data.materials))
