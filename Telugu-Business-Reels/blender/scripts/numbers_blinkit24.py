"""Gold 3D numbers for reel 24 (Blinkit). Uses numbers3d.py unchanged, adds this reel's moments in memory.
Blender -b --python numbers_blinkit24.py -- r24 [all|t:...]"""
import os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers3d.py"); src = open(p).read()
M = '''    "r24": [
        dict(kind="drop", a=5.20, b=6.1667, main=R + "5", sub="APPROX", y=0.11),
        dict(kind="count", a=6.88, b=8.6667, main=R + "520", sub="", y=0.13, num=520, fmt=R + "{}"),
        dict(kind="push", a=11.98, b=12.8667, main=R + "5", sub="", y=0.15),
        dict(kind="count", a=16.20, b=18.9667, main=R + "184 CR", sub="OPERATING PROFIT", y=0.12, num=184, fmt=R + "{} CR"),
        dict(kind="slam", a=20.64, b=22.4333, main="\u2013 " + R + "156 CR", sub="LAST YEAR", y=0.72, col="red"),
        dict(kind="count", a=26.60, b=27.9667, main="40 CRORE", sub="ORDERS, APPROX", y=0.10, num=40, fmt="{} CRORE"),
        dict(kind="slide", a=28.10, b=29.2667, main=R + "5", sub="", y=0.13),
        dict(kind="drop", a=29.45, b=32.0667, main=R + "5", sub="", y=0.12, grow=(" \u00d7 40 CR", 30.28)),
    ],
}[REEL]'''
assert src.count("\n}[REEL]") == 1; exec(compile(src.replace("\n}[REEL]", "\n" + M).replace('REEL == "r20"', 'REEL == "r24"'), p, "exec"))
