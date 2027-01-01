"""Render a whole 3D reel on Windows or Mac. This replaces the old .sh files (those were Mac only, kept to look at).

Test stills first (40% size, one picture sheet):
  python render_reel.py still reel_blinkit24_v2.py --parts night table --out test1 [--at .3,.8] [--only ride]
Full reel (example = reel 24 v2, the newest and best pipeline):
  python render_reel.py full reel_blinkit24_v2.py --parts night bay morning phone table store home door shelf \\
     --numbers numbers_blinkit24.py --num-id r24 --frames 1642 --frames-dir blinkit24_v2 --audio blinkit/r24.wav --seconds 54.7333 --name "FINAL - 25 - Topic"
It never overwrites a finished video, and it continues where it stopped if the laptop was closed.
"""
import argparse, glob, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import bwy_paths as P
SC = P.HERE; ROOT = os.path.abspath(os.path.join(SC, "..")); OUT = os.path.join(ROOT, "out")
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", BWY_PYTHON=sys.executable)

def blender(script, *args, log, env=None):
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "w", encoding="utf-8") as f:
        subprocess.run([P.blender(), "-b", "--python-use-system-env", "--python", os.path.join(SC, script), "--", *args], stdout=f, stderr=subprocess.STDOUT, env=dict(ENV, **(env or {})), cwd=ROOT)
    t = open(log, encoding="utf-8", errors="replace").read()
    for l in t.splitlines():
        if "Traceback" in l or "Error" in l or "RENDERED" in l or "NUMBERS" in l: print("  ", l[:200], flush=True)
    if "Traceback" in t: sys.exit("Blender script failed, see " + log)
    if "buffer full" in t: print("   warning: too many shadow lights (shadow buffer full)")

def pngs(d): return sorted(glob.glob(os.path.join(d, "f*.png")))

def still(a):
    from PIL import Image, ImageDraw
    d = os.path.join(OUT, a.out); os.makedirs(d, exist_ok=True)
    env = dict(OUTDIR=d, PCT=str(a.pct), AT=a.at); env.update({"ONLY": a.only} if a.only else {})
    with ThreadPoolExecutor(a.jobs) as ex: list(ex.map(lambda g: blender(a.script, g, "still", str(a.samples), log=os.path.join(d, f"log_{g}.txt"), env=env), a.parts))
    fs = pngs(d)
    if not fs: sys.exit("no stills were made")
    c = min(6, len(fs)); w, h = 380, 676; S = Image.new("RGB", (c * w, ((len(fs) + c - 1) // c) * h)); dr = ImageDraw.Draw(S)
    for k, f in enumerate(fs):
        S.paste(Image.open(f).convert("RGB").resize((w, h)), (k % c * w, k // c * h)); dr.text((k % c * w + 6, k // c * h + 6), f"{(int(os.path.basename(f)[1:5]) - 1) / 30:.2f}s", fill="red")
    S.save(os.path.join(d, "sheet.jpg"), quality=88); print("look at", os.path.join(d, "sheet.jpg"))

def full(a):
    final = os.path.join(ROOT, "..", "reels", "Final Reels", a.name + ".mp4")
    if os.path.exists(final): sys.exit("already exists: " + final)
    t0 = time.time(); src = os.path.join(OUT, a.frames_dir); num = os.path.join(OUT, "num_" + a.num_id); dst = src + "_final"
    if not pngs(num): print("1/4 gold numbers"); blender(a.numbers, a.num_id, "all", log=os.path.join(OUT, "logs", a.num_id + "_numbers.txt"))
    print("2/4 3D scenes, this is the long part", flush=True)
    with ThreadPoolExecutor(a.jobs) as ex: list(ex.map(lambda g: blender(a.script, g, "all", str(a.samples), log=os.path.join(OUT, "logs", f"{a.num_id}_{g}.txt"), env=dict(OUTDIR=src)), a.parts))
    if len(pngs(src)) != a.frames: sys.exit(f"frames missing: {len(pngs(src))} of {a.frames}")
    print("3/4 numbers on top of the scenes", flush=True)
    ps = [subprocess.Popen([sys.executable, os.path.join(SC, "comp_numbers.py"), src, num, dst, ",".join(map(str, range(k, a.frames + 1, 5)))], env=ENV) for k in range(1, 6)]
    if any(p.wait() for p in ps) or len(pngs(dst)) != a.frames: sys.exit("final frames missing")
    print("4/4 making the video", flush=True); encode(dst, os.path.join(ROOT, "audio", a.audio), a.seconds, final); print("DONE", final, round((time.time() - t0) / 60), "min")

def encode(frames, audio, seconds, final):
    vf = "eq=contrast=1.06:saturation=1.12:brightness=.02:gamma=1.06,vignette=PI/11,scale=out_color_matrix=bt709"
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-framerate", "30", "-i", os.path.join(frames, "f%04d.png"), "-i", audio, "-af", "apad", "-t", str(seconds), "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", vf, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", final], check=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("still", "full"):
        s = sub.add_parser(n); s.add_argument("script"); s.add_argument("--parts", nargs="+", required=True); s.add_argument("--samples", type=int, default=24); s.add_argument("--jobs", type=int, default=1 if P.WIN else 2, help="2 is faster on a strong graphics card")
        if n == "still": s.add_argument("--out", required=True); s.add_argument("--pct", type=int, default=40); s.add_argument("--at", default=".75"); s.add_argument("--only")
        else:
            for k in ("numbers", "num-id", "frames-dir", "audio", "name"): s.add_argument("--" + k, required=True)
            s.add_argument("--frames", type=int, required=True); s.add_argument("--seconds", type=float, required=True)
    a = ap.parse_args(); (still if a.cmd == "still" else full)(a)
