"""Make a UV mask for facial hair on the MakeHuman basemesh.
R = moustache, G = stubble/beard area, B = lips (to keep clean). Saves qc/face_mask.png"""
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from people import make_person

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
bpy.ops.wm.read_factory_settings(use_empty=True)
body, rig = make_person({"name": "m", "subdiv": 0, "clothes": []})
me = body.data
co = np.array([body.matrix_world @ v.co for v in me.vertices])
# head region: top 14% of height
H = co[:, 2].max()
head = co[:, 2] > H - 0.27
# nose tip = most forward (-y) head vertex near centre
cand = np.where(head & (np.abs(co[:, 0]) < 0.01))[0]
nose = cand[np.argmin(co[cand, 1])]
xn, yn, zn = co[nose]
print("NOSE", co[nose], "TOP", H)

S = 2048
mask = np.zeros((S, S, 3), np.float32)
uv = me.uv_layers.active.data

def zone(p):
    x, y, z = p[0] - xn, p[1] - yn, p[2] - zn
    front = y < 0.075
    r = g = b = 0.0
    # lips
    if abs(x) < 0.026 - 0.25 * max(0, abs(z + 0.034) - 0.0) and -0.047 < z < -0.024 and front:
        b = 1.0
    # moustache: between nose base and upper lip
    if -0.027 < z < -0.012 and abs(x) < 0.030 + 0.3 * (z + 0.027) * -1 and y < 0.045:
        r = 1.0
    # stubble: lower face + under jaw, front half of head
    if z < -0.006 and z > -0.125 and y < 0.07 and abs(x) < 0.075 and not b:
        # keep out of the cheek top near the eyes
        if z < -0.02 or abs(x) > 0.035:
            g = 1.0
    return r, g, b

import json
polys = []
for poly in me.polygons:
    ps = [co[me.loops[li].vertex_index] for li in poly.loop_indices]
    z = zone(np.mean(ps, axis=0))
    if any(z):
        polys.append([list(z), [[uv[li].uv[0], uv[li].uv[1]] for li in poly.loop_indices]])
json.dump(polys, open(os.path.join(ROOT, "qc", "face_polys.json"), "w"))
print("POLYS", len(polys))
