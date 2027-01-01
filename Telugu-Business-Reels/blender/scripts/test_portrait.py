import bpy, sys, os, time, math
sys.path.insert(0, os.path.dirname(__file__))
from people import make_person
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(ROOT, "qc", "portrait.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
body, rig = make_person({
    "name": "driver", "age": 0.7, "weight": 0.6, "muscle": 0.55,
    "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
    "skin": "indian_male_mid/indian_male_mid.mhmat",
    "hair": "short02_black/short02_black.mhclo",
    "eyebrows": "eyebrow009/eyebrow009.mhclo",
    "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
    "face": {"head-square": 0.35, "head-fat-incr": 0.25, "nose-scale-horiz-incr": 0.35,
             "nose-flaring-incr": 0.35, "nose-volume-incr": 0.25, "nose-point-width-incr": 0.3,
             "chin-width-incr": 0.25, "mouth-scale-horiz-incr": 0.15,
             "eyebrows-trans-down": 0.2, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2},
    "moustache": {"count": 5000},
})
print("PERSON BUILT in", round(time.time() - t0, 1), "s")

sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(ROOT, "assets/hdri/urban_street_03_2k.hdr"))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0])
nt.nodes["Background"].inputs[1].default_value = 1.0
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5; sun.data.angle = math.radians(2)
sun.rotation_euler = (math.radians(50), 0, math.radians(35)); sc.collection.objects.link(sun)

# head height
zs = [ (body.matrix_world @ v.co).z for v in body.data.vertices ]
top = max(zs)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.lens = 85
cam.location = (0.35, -1.35, top - 0.10)
d = Vector((0, 0, top - 0.13)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
sc.eevee.taa_render_samples = 64
try:
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = OUT
t1 = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER took", round(time.time() - t1, 1), "s")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "qc", "portrait.blend"))
