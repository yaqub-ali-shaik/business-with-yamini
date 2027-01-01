"""Test shot: auto + driver driving down a Hyderabad street, camera tracks low then pushes in to the driver.
Usage: blender -b --python shot_test.py -- [frames|all] [samples]"""
import bpy, sys, os, time, math, random
sys.path.insert(0, os.path.dirname(__file__))
import scene as S
from auto import build_auto
from street import build_street
from people import make_person, seat_driver, stand
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS, SECS = 30, 5.0
N = int(FPS * SECS)
LANE = -2.2
SPEED = 5.2  # m/s (~19 km/h)
X0 = -14.0

S.reset()
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", 1.0)
S.sun(elev=50, azim=60, energy=5.0)
build_street(-130, 130, seed=4)
auto = build_auto("auto")
DRIVER = {
    "name": "driver", "age": 0.7, "weight": 0.6, "muscle": 0.55,
    "race": {"asian": 0.35, "caucasian": 0.45, "african": 0.2},
    "skin": "indian_male_mid/indian_male_mid.mhmat", "hair": "short02_black/short02_black.mhclo",
    "eyebrows": "eyebrow009/eyebrow009.mhclo",
    "clothes": ["driver_khaki/driver_khaki.mhclo", "shoes03/shoes03.mhclo"],
    "face": {"head-square": 0.35, "head-fat-incr": 0.25, "nose-scale-horiz-incr": 0.35, "nose-flaring-incr": 0.35,
             "nose-volume-incr": 0.25, "nose-point-width-incr": 0.3, "chin-width-incr": 0.25, "mouth-scale-horiz-incr": 0.15,
             "eyebrows-trans-down": 0.2, "l-cheek-volume-incr": 0.2, "r-cheek-volume-incr": 0.2},
    "moustache": {"count": 7000},
}
body, rig = make_person(DRIVER)
seat_driver(rig, "auto")
# the driver rides with the auto
mw = rig.matrix_world.copy()
rig.parent = auto
rig.matrix_parent_inverse = auto.matrix_world.inverted()
for o in bpy.data.objects:
    if o.name.startswith("driver.") and o.parent is None and o.type == "EMPTY":
        m = o.matrix_world.copy(); o.parent = auto; o.matrix_parent_inverse = auto.matrix_world.inverted()

# people on the footpaths
CROWD = [
    ({"name": "p1", "gender": 0.0, "age": 0.45, "skin": "indian_female_young/indian_female_young.mhmat",
      "hair": "braid01_black/braid01_black.mhclo", "eyebrows": "eyebrow011/eyebrow011.mhclo",
      "clothes": ["female_casualsuit02/female_casualsuit02.mhclo", "shoes02/shoes02.mhclo"]}, (-9.0, -5.8), math.radians(170)),
    ({"name": "p2", "age": 0.55, "skin": "indian_male_young/indian_male_young.mhmat", "hair": "short04_black/short04_black.mhclo",
      "clothes": ["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"], "moustache": {"count": 4000}}, (-12.5, -6.2), math.radians(200)),
    ({"name": "p3", "age": 0.8, "weight": 0.7, "skin": "indian_male_clean/indian_male_clean.mhmat", "hair": "short01_black/short01_black.mhclo",
      "clothes": ["male_worksuit01/male_worksuit01.mhclo", "shoes01/shoes01.mhclo"]}, (-6.0, 6.0), math.radians(-15)),
    ({"name": "p4", "gender": 0.0, "age": 0.6, "weight": 0.62, "skin": "indian_female_mid/indian_female_mid.mhmat",
      "hair": "long01_black/long01_black.mhclo", "clothes": ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes04/shoes04.mhclo"]},
     (-15.0, 6.1), math.radians(25)),
]
for spec, at, face in CROWD:
    b, r = make_person(spec)
    stand(r, at, face)

wheels = [o for o in bpy.data.objects if o.name.startswith("auto.wheel_") and o.type == "EMPTY"]
cam = S.camera(lens=24, dof=2.8)
rnd = random.Random(2)


def ease(t):
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# camera keys relative to the auto: (time, cam_offset, look_offset, lens)
CK = [(0.0, (7.5, -1.6, 0.75), (0.0, 0, 0.95), 30),
      (2.4, (3.6, -2.2, 1.1), (0.3, 0, 1.05), 30),
      (5.0, (1.05, -1.55, 1.50), (0.40, 0.0, 1.36), 40)]


def cam_at(t):
    for (t0, c0, l0, f0), (t1, c1, l1, f1) in zip(CK[:-1], CK[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0))
            return lerp(c0, c1, u), lerp(l0, l1, u), f0 + (f1 - f0) * u
    return CK[-1][1], CK[-1][2], CK[-1][3]


for f in range(1, N + 1):
    t = (f - 1) / FPS
    x = X0 + SPEED * t
    bounce = 0.006 * math.sin(t * 17) + 0.004 * math.sin(t * 29 + 1)
    auto.location = (x, LANE, bounce)
    auto.rotation_euler = (0.006 * math.sin(t * 11), 0.004 * math.sin(t * 13), 0)
    auto.keyframe_insert("location", frame=f); auto.keyframe_insert("rotation_euler", frame=f)
    for w in wheels:
        w.rotation_euler[1] = (x - X0) / 0.215
        w.keyframe_insert("rotation_euler", index=1, frame=f)
    co, lo, lens = cam_at(t)
    shake = Vector((rnd.gauss(0, 0.004), rnd.gauss(0, 0.004), rnd.gauss(0, 0.003)))
    cam.location = Vector((x + co[0], LANE + co[1], co[2])) + shake
    S.aim(cam, (x + lo[0], LANE + lo[1], lo[2]))
    cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector((x + lo[0], LANE + lo[1], lo[2])) - cam.location).length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.keyframe_insert("lens", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f)

samples = int(args[1]) if len(args) > 1 else 16
S.render_settings(1080, 1920, samples=samples, motion_blur=True)
S.haze(color=(0.80, 0.80, 0.78), amount=0.45)
OUT = os.path.join(S.ROOT, "out", "test_shot")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.ROOT, "qc", "shot_test.blend"))
which = args[0] if args else "all"
frames = range(1, N + 1) if which == "all" else [int(v) for v in which.split(",")]
t0 = time.time()
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
print("RENDERED", len(frames), "frames in", round(time.time() - t0, 1), "s")
