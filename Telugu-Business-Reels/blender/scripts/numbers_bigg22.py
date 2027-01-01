"""Gold 3D numbers for reel 22. Uses numbers3d.py unchanged, adds this reel's moments in memory.
31 = weekend episodes counted on the calendar, 6 Sep to 20 Dec 2026 (our count, not published).
Blender -b --python numbers_bigg22.py -- r22 [all|t:...]"""
import os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers3d.py"); src = open(p).read()
M = '''    "r22": [
        dict(kind="count", a=6.30, b=7.8333, main="105 DAYS", sub="", y=0.11, num=105, fmt="{} DAYS"),
        dict(kind="drop", a=7.92, b=9.2333, main=R + "40 LAKH", sub="", y=0.73),
        dict(kind="count", a=11.08, b=12.4333, main=R + "40 CR", sub="APPROX", y=0.12, num=40, fmt=R + "{} CR"),
        dict(kind="slide", a=17.30, b=19.18, main=R + "40 CR", sub="31 EPISODES", div=True, y=0.11),
        dict(kind="slam", a=19.24, b=20.70, main=R + "1 CR+", sub="/ EPISODE", y=0.11),
        dict(kind="push", a=22.00, b=23.72, main=R + "40 LAKH", sub="", y=0.12),
        dict(kind="flip", a=23.76, b=25.2333, main=R + "1 CR+", sub="", y=0.12, prev=R + "40 LAKH"),
        dict(kind="drop", a=29.70, b=31.0333, main="6", sub="LANGUAGES", y=0.12),
        dict(kind="count", a=31.12, b=33.3333, main="95+ SPONSORS", sub="", y=0.87, num=95, fmt="{}+ SPONSORS"),
    ],
}[REEL]'''
assert src.count("\n}[REEL]") == 1; exec(compile(src.replace("\n}[REEL]", "\n" + M).replace('REEL == "r20"', 'REEL == "r22"'), p, "exec"))
