import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
d, out, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 9
fs = sorted(glob.glob(os.path.join(d, "f*.png")))
F = ImageFont.truetype(__import__("bwy_paths").BOLD, 26)
for k in range(0, len(fs), per):
    grp = fs[k:k + per]; cols = min(per, 9) if per <= 9 else 9
    W, H = 300, 533
    o = Image.new("RGB", (W * len(grp), H), "black"); dr = ImageDraw.Draw(o)
    for i, f in enumerate(grp):
        o.paste(Image.open(f).convert("RGB").resize((W, H)), (i * W, 0))
        n = int(os.path.basename(f)[1:5]); dr.text((i * W + 6, 6), f"{(n-1)/30:.2f}s", font=F, fill="yellow")
    o.save(f"{out}_{k // per}.jpg", quality=85)
print("ok")
