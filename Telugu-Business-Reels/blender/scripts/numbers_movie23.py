"""Gold 3D numbers for reel 23. Uses numbers3d.py unchanged. Rs 22 cr = 50 - 28 (the script's own example).
Blender -b --python numbers_movie23.py -- r23 [all|t:...]"""
import os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers3d.py"); src = open(p).read()
M = '''    "r23": [
        dict(kind="drop", a=1.14, b=2.70, main=R + "100", sub="", y=0.13),
        dict(kind="slam", a=4.26, b=5.80, main=R + "28", sub="", y=0.17),
        dict(kind="flip", a=8.84, b=9.80, main=R + "72", sub="", y=0.17, prev=R + "100"),
        dict(kind="count", a=19.60, b=22.06, main=R + "100 CR", sub="", y=0.13, num=100, fmt=R + "{} CR"),
        dict(kind="slide", a=22.40, b=23.70, main=R + "100 CR", sub="", y=0.12),
        dict(kind="drop", a=23.74, b=25.14, main="× 28%", sub="", y=0.12),
        dict(kind="flip", a=25.18, b=26.58, main=R + "28 CR", sub="", y=0.12, prev="× 28%"),
        dict(kind="push", a=27.56, b=29.50, main=R + "50 CR", sub="", y=0.14),
        dict(kind="slam", a=33.06, b=34.16, main="– " + R + "22 CR", sub="", y=0.13, col="red"),
    ],
}[REEL]'''
assert src.count("\n}[REEL]") == 1; exec(compile(src.replace("\n}[REEL]", "\n" + M), p, "exec"))
