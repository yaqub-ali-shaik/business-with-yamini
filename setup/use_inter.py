"""Make the gold-number fonts from the free Inter font: python use_inter.py <Inter variable .ttf>"""
import os, sys, shutil
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Telugu-Business-Reels"); src = sys.argv[1]
axes = {a.axisTag: a for a in TTFont(src)["fvar"].axes}
for d in (T + "/blender/assets/fonts", T + "/build/public/fonts"):
    for name, w in (("NumHeavy", 800), ("NumMedium", 500)):
        loc = {"wght": w}
        if "opsz" in axes: loc["opsz"] = axes["opsz"].maxValue
        instantiateVariableFont(TTFont(src), loc).save(f"{d}/{name}.ttf")
shutil.copyfile(src, T + "/blender/assets/fonts/Inter.ttf"); print("Inter is now used for numbers and screens")
