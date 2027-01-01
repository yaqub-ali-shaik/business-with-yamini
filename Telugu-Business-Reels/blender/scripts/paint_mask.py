import json, sys
from PIL import Image, ImageDraw
S = 2048
polys = json.load(open(sys.argv[1]))
imgs = [Image.new("L", (S, S), 0) for _ in range(3)]; d = [ImageDraw.Draw(i) for i in imgs]
for z, pts in polys:
    pp = [(u * S, (1 - v) * S) for u, v in pts]
    for k in range(3):
        if z[k]: d[k].polygon(pp, fill=255)
Image.merge("RGB", imgs).save(sys.argv[2])
