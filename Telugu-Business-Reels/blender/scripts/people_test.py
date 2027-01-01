"""Line-up of people variants (faces + clothes) to pick from."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import scene as S, people, auction as AU, quality as Q
from mathutils import Vector
S.reset(); S.world("kloofendal_48d_partly_cloudy_puresky_2k.hdr", .15); sc = bpy.context.scene
SM = {"mouth-corner-puller": .7, "mouth-parling": .15, "eye-left-slit": .25, "eye-right-slit": .25}
IN = {"asian": .22, "caucasian": .60, "african": .18}
f = lambda **k: dict(gender=0.0, age=.50, weight=.42, race=IN, skin="indian_female_young/indian_female_young.mhmat", eyebrows="eyebrow009/eyebrow009.mhclo", **k); c = lambda n: [f"{n}/{n}.mhclo", "shoes02/shoes02.mhclo"]
m = lambda s, h, k, **q: dict(race=IN, weight=.5, skin=f"indian_male_{s}/indian_male_{s}.mhmat", hair=f"{h}_black/{h}_black.mhclo", eyebrows="eyebrow009/eyebrow009.mhclo", clothes=c(k), **q)
P = [f(hair="long01_black/long01_black.mhclo", clothes=c("female_casualsuit02"), face=SM), f(hair="ponytail01_black/ponytail01_black.mhclo", clothes=c("female_casualsuit01"), face=SM), f(hair="braid01_black/braid01_black.mhclo", clothes=c("female_elegantsuit01"), face=SM),
     m("young", "short01", "male_casualsuit06", age=.42, face=SM), m("mid", "short04", "male_casualsuit03", age=.72, face=SM, moustache={"count": 5000}), m("clean", "short02", "male_casualsuit05", age=.42, face=SM)]
for i, sp in enumerate(P):
    b, r = people.make_person({"name": f"p{i}", **sp}); people.stand(r, ((i - 2.5) * .75, 0), 0.0)
    print("PERSON", i, [k.name for k in (b.data.shape_keys.key_blocks if b.data.shape_keys else [])][:40])
wall = S.plane("w", (9, 5), S.pbr("painted_plaster_wall", scale=.5, paint=S.srgb((.42, .5, .5)), paint_mix=.8), (0, 1.3, 1.5), (math.pi / 2, 0, 0))
Q.area("k", (-2, -2.6, 2.6), 170, 1.0, (1, .86, .68), (0, 0, 1.4)); Q.area("r", (2.8, .8, 2.4), 120, .6, (.7, .84, 1), (0, 0, 1.4)); Q.area("f", (2, -3, 1.5), 25, 2, (.7, .85, 1), (0, 0, 1.3))
S.render_settings(1500, 1100, samples=32); S.haze(amount=0); Q.engine("eevee", 32, blur=False)
for n, loc, look, lens in (("faces", (0, -4.2, 1.60), (0, 0, 1.52), 46), ("bodies", (0, -5.2, 1.2), (0, 0, .92), 36)):
    cam = S.camera(n, lens, loc, look); cam.data.sensor_fit = "HORIZONTAL"; sc.render.resolution_y = 520 if n == "faces" else 800; sc.render.filepath = os.path.abspath(f"out/quality/ppl/{n}.png"); bpy.ops.render.render(write_still=True)
