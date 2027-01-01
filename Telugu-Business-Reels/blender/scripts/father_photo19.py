"""Reel 19: the father's framed portrait (3D character, not a real person). blender -b --python father_photo19.py"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import mat_simple
from people import make_person
S.reset(); sc = bpy.context.scene
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 0.35)
body, rig = make_person({"name": "father", "age": 0.86, "weight": 0.6, "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2}, "skin": "indian_male_mid/indian_male_mid.mhmat",
    "hair": "short01/short01.mhclo", "eyebrows": "eyebrow009/eyebrow009.mhclo", "clothes": ["male_elegantsuit01/male_elegantsuit01.mhclo"], "face": {"nose-volume-incr": 0.3, "head-fat-incr": 0.2}, "moustache": {"count": 8000, "color": (0.18, 0.17, 0.16)}})
for o in bpy.data.objects:                       # grey hair
    if "short01" in o.name.lower():
        for m in o.data.materials:
            b = m.node_tree.nodes.get("Principled BSDF") or next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b:
                for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
                b.inputs["Base Color"].default_value = (0.22, 0.21, 0.20, 1)
top = max((body.matrix_world @ v.co).z for v in body.data.vertices)
S.box("bg", (4, 0.05, 4), mat_simple("bg", (0.10, 0.17, 0.26), rough=0.9), (0, 0.9, top - 0.3))
S.sun(elev=35, azim=-35, energy=2.6); 
L = bpy.data.lights.new("k", "AREA"); L.size = 1.2; L.energy = 35; k = bpy.data.objects.new("k", L); sc.collection.objects.link(k); k.location = (-0.9, -1.5, top + 0.3); S.aim(k, (0, 0, top - 0.15))
cam = S.camera(lens=80, loc=(0.0, -1.75, top - 0.13), look=(0, 0, top - 0.20))
S.render_settings(960, 1200, samples=48, fast=False)
S.still(os.path.join(S.ROOT, "assets", "ui", "b19_father_full.png")); print("FATHER OK")
