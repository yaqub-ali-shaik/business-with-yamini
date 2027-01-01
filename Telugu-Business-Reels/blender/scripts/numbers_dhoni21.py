"""Gold 3D numbers for reel 21. Uses numbers3d.py unchanged, adds this reel's moments in memory.
Blender -b --python numbers_dhoni21.py -- r21 [all|t:...]"""
import os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers3d.py"); src = open(p).read()
M = '''    "r21": [
        dict(kind="count", a=1.54, b=2.9333, main=R + "18 CR", sub="", y=0.12, num=18, fmt=R + "{} CR"),
        dict(kind="slam", a=3.46, b=4.40, main=R + "4 CR", sub="", y=0.12, col="red"),
        dict(kind="drop", a=7.25, b=9.70, main="2025", sub="", y=0.16),
        dict(kind="count", a=12.04, b=15.10, main="5 YEARS", sub="", y=0.075, num=5, fmt="{} YEARS"),
        dict(kind="push", a=18.14, b=19.60, main=R + "4 CR", sub="", y=0.17),
        dict(kind="slide", a=22.22, b=23.16, main=R + "12 CR", sub="", y=0.82),
        dict(kind="flip", a=23.16, b=24.60, main=R + "4 CR", sub="", y=0.82, prev=R + "12 CR"),
        dict(kind="count", a=28.18, b=30.10, main=R + "200 CR", sub="APPROX", y=0.075, num=200, fmt=R + "{} CR"),
    ],
}[REEL]'''
assert src.count("\n}[REEL]") == 1; exec(compile(src.replace("\n}[REEL]", "\n" + M), p, "exec"))
