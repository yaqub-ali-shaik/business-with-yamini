"""Make Indian skin variants (with optional moustache / stubble) from MPFB CC0 skins.
Run with normal python:  python3 scripts/make_skins.py"""
import os, re, shutil
import numpy as np
from PIL import Image, ImageFilter

D = __import__("bwy_paths").mpfb("skins")
HERE = os.path.dirname(os.path.abspath(__file__))
MASK = os.path.join(HERE, "..", "qc", "face_mask.png")
rng = np.random.default_rng(7)


def soft(a, r):
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def hair_noise(S, stretch=(1, 6), blur=0.8):
    n = rng.random((S // stretch[0], S // stretch[1])).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR)).astype(np.float32) / 255
    return soft(n, blur)


def make(base, new, target, moustache=0.0, stubble=0.0, lips=(0.92, 0.82, 0.82)):
    sd, nd = f"{D}/{base}", f"{D}/{new}"
    os.makedirs(nd, exist_ok=True)
    mh = open(f"{sd}/{base}.mhmat").read()
    tex = re.search(r"diffuseTexture (\S+)", mh).group(1)
    im = np.asarray(Image.open(f"{sd}/{tex}").convert("RGB")).astype(np.float32)
    S = im.shape[0]
    valid = im.sum(2) > 30
    mean = im[valid].mean(0)
    out = im / np.maximum(mean, 1) * np.array(target, np.float32)
    # keep detail but pull saturation a little toward luminance (less orange)
    lum = out.mean(2, keepdims=True)
    out = lum + (out - lum) * 0.85
    m = np.asarray(Image.open(MASK).convert("RGB").resize((S, S))).astype(np.float32) / 255
    mr, mg, mb = soft(m[..., 0], S / 300), soft(m[..., 1], S / 120), soft(m[..., 2], S / 400)
    out *= 1 - (1 - np.array(lips, np.float32)) * mb[..., None]
    if stubble:
        dots = (rng.random((S, S)) > 0.5).astype(np.float32)
        dots = soft(dots, 0.7)
        k = stubble * mg * (0.55 + 0.45 * dots)
        out = out * (1 - k[..., None]) + np.array([28, 22, 20], np.float32) * k[..., None]
    if moustache:
        strands = hair_noise(S, (1, 10), 0.6)
        k = np.clip(moustache * mr * (0.75 + 0.5 * strands), 0, 1)
        out = out * (1 - k[..., None]) + np.array([16, 13, 12], np.float32) * k[..., None]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{nd}/{new}_diffuse.png")
    for f in os.listdir(sd):
        if f.endswith(".thumb"):
            shutil.copy(f"{sd}/{f}", f"{nd}/{new}.thumb")
    mh = mh.replace(tex, f"{new}_diffuse.png")
    mh = re.sub(r"(?m)^name .*$", f"name {new}", mh, count=1)
    open(f"{nd}/{new}.mhmat", "w").write(mh)
    print("skin", new)


if __name__ == "__main__":
    make("middleage_asian_male", "indian_male_mid", (132, 94, 74), moustache=0.55, stubble=0.5)
    make("middleage_asian_male", "indian_male_clean", (138, 98, 77), stubble=0.15)
    make("young_asian_male", "indian_male_young", (150, 106, 82), moustache=0.35, stubble=0.3)
    make("young_asian_female", "indian_female_young", (168, 120, 96), lips=(0.85, 0.7, 0.72))
    make("middleage_asian_female", "indian_female_mid", (150, 104, 82), lips=(0.86, 0.72, 0.74))
