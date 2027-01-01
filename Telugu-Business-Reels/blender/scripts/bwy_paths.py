"""One place for every computer-specific path, so the same scripts run on Windows and Mac."""
import os, sys, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, "..", "..", ".."))            # the "Yamini" project folder
FONTS = os.path.join(HERE, "..", "assets", "fonts")
WIN = sys.platform == "win32"
_v = os.path.join(HOME, ".venvs", "main", "Scripts" if WIN else "bin", "python.exe" if WIN else "python")
PY = os.environ.get("BWY_PYTHON") or (_v if os.path.exists(_v) else "python")   # normal Python, not Blender's own
def proj(*p): return os.path.join(HOME, *p)
def first(*c):
    for p in c:
        if p and os.path.exists(p): return p
    return c[-1]
def blender():
    if os.environ.get("BLENDER"): return os.environ["BLENDER"]
    w = sorted(glob.glob(os.path.join(os.environ.get("ProgramFiles", "C:/Program Files"), "Blender Foundation", "Blender 5.*", "blender.exe")))
    return first(*(w[::-1]), "/Applications/Blender.app/Contents/MacOS/Blender", shutil.which("blender") or "blender")
def chrome():
    return first(*[os.path.join(os.environ.get(k, ""), "Google", "Chrome", "Application", "chrome.exe") for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")],
                 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
def mpfb(*p):
    """Folder with the 3D people data (skins, hair, clothes)."""
    b = os.path.join(os.environ.get("APPDATA", ""), "Blender Foundation", "Blender") if WIN else os.path.expanduser("~/Library/Application Support/Blender")
    v = sorted(glob.glob(os.path.join(b, "5.*", "extensions", ".user", "blender_org", "mpfb", "data")))
    return os.path.join(v[-1] if v else proj("setup", "blender-addon", "mpfb-user-data", "data"), *p)
_w = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
_m = "/System/Library/Fonts/Supplemental"
UI = first(os.path.join(FONTS, "Inter.ttf"), os.path.join(_w, "SegUIVar.ttf"), os.path.join(FONTS, "Montserrat.ttf"))
HEAVY, MEDIUM = os.path.join(FONTS, "NumHeavy.ttf"), os.path.join(FONTS, "NumMedium.ttf")
BOLD = first(os.path.join(_w, "arialbd.ttf"), _m + "/Arial Bold.ttf", HEAVY)
REGULAR = first(os.path.join(_w, "arial.ttf"), _m + "/Arial.ttf", MEDIUM)
ROUNDED = first(os.path.join(_w, "ARLRDBD.TTF"), _m + "/Arial Rounded Bold.ttf", BOLD)
NARROW = first(os.path.join(_w, "ARIALNB.TTF"), _m + "/Arial Narrow Bold.ttf", BOLD)
MONO = first(os.path.join(_w, "consola.ttf"), "/System/Library/Fonts/Menlo.ttc", REGULAR)
_N = dict(ultralight=200, thin=100, light=300, regular=400, medium=500, semibold=600, bold=700, heavy=800, black=900)
def vary(f, w):
    """Set the weight of a variable font. w = a number, a name ("Semibold"), or Apple's 4-number list."""
    if isinstance(w, (list, tuple)): w = w[-1]
    if isinstance(w, bytes): w = w.decode()
    if isinstance(w, str): w = _N.get(w.lower().replace(" ", ""), 600)
    try: ax = f.get_variation_axes()
    except OSError: return f
    nm = lambda a: (a["name"].decode() if isinstance(a["name"], bytes) else a["name"]).lower()
    f.set_variation_by_axes([min(a["maximum"], max(a["minimum"], w)) if "weight" in nm(a) else a["default"] for a in ax]); return f
def link(src, dst):
    """Windows does not allow normal symlinks, so use a hard link there, and a copy if that fails."""
    if not WIN: return os.symlink(os.path.abspath(src), dst)
    try: os.link(os.path.realpath(src), dst)
    except OSError: shutil.copyfile(src, dst)
def gpu(prefs):
    """Pick the best graphics card type for Cycles."""
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: prefs.compute_device_type = t
        except TypeError: continue
        prefs.get_devices()
        if any(d.type == t for d in prefs.devices): return t
    prefs.compute_device_type = "NONE"; return "CPU"
