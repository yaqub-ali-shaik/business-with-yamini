"""Transparent product renders for the EMI motion-graphics reel: phone (two angles) + credit card.
Blender -b --python emi_assets.py  -> ../../build/public/emi/*.png
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from props import phone, quad, img_mat
from auto import rounded_box, mat_simple

OUT = os.path.join(S.ROOT, "..", "build", "public", "emi")
os.makedirs(OUT, exist_ok=True)
UI = os.path.join(S.ROOT, "assets", "ui")
S.reset(); sc = bpy.context.scene
S.render_settings(1400, 1400, samples=32, fast=False)
sc.render.film_transparent = True
sc.view_settings.look = "AgX - Base Contrast"
S.world("dikhololo_night_2k.hdr", 0.35)


def screen_mat(png):
    m = bpy.data.materials.new("scr"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 0.35
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(png); t.interpolation = "Cubic"
    L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.3
    return m


def light(name, loc, size, energy, col):
    L = bpy.data.lights.new(name, "AREA"); L.size = size; L.energy = energy; L.color = col
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; S.aim(o, (0, 0, 0))


light("key", (-0.7, -0.3, 0.6), 0.6, 40, (1.0, 0.9, 0.78))
light("rim", (0.6, 0.4, 0.3), 0.4, 80, (1.0, 0.72, 0.35))
light("fill", (0.4, -0.7, -0.2), 0.8, 15, (0.8, 0.85, 1.0))

PH, SCR = phone("ph", os.path.join(UI, "emi_product.png"))
SCR.data.materials[0] = screen_mat(os.path.join(UI, "emi_product.png"))
cam = S.camera(lens=85); sc.camera = cam

for name, rot, camloc in (("phone_front", (math.radians(4), math.radians(-10), math.radians(0)), (0, -0.52, 0.0)),
                          ("phone_tilt", (math.radians(16), math.radians(22), math.radians(-6)), (0, -0.52, 0.0))):
    PH.rotation_euler = (math.radians(90) + rot[0], rot[1], rot[2])
    cam.location = camloc; S.aim(cam, (0, 0, 0))
    S.still(os.path.join(OUT, name + ".png"))

PH.hide_render = True
for o in PH.children:
    o.hide_render = True
CARD = bpy.data.objects.new("card", None); sc.collection.objects.link(CARD)
rounded_box("card_body", (0.0856, 0.054, 0.0008), 0.003, [mat_simple("card_edge", (0.85, 0.85, 0.9), rough=0.3, metal=0.6)], CARD)
cf = bpy.data.materials.new("cf"); cf.use_nodes = True
bb = cf.node_tree.nodes["Principled BSDF"]; tt = cf.node_tree.nodes.new("ShaderNodeTexImage")
tt.image = bpy.data.images.load(os.path.join(UI, "emi_cardface.png")); cf.node_tree.links.new(tt.outputs["Color"], bb.inputs["Base Color"])
bb.inputs["Roughness"].default_value = 0.5; bb.inputs["Coat Weight"].default_value = 0.15
quad("card_face", 0.0856, 0.054, cf, CARD, (0, 0, 0.00045), (0, 0, 0))
CARD.rotation_euler = (math.radians(90 + 18), math.radians(-28), math.radians(8))
cam.location = (0, -0.24, 0.02); S.aim(cam, (0, 0, 0))
S.still(os.path.join(OUT, "card.png"))
print("ASSETS OK")
