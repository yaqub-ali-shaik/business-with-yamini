"""Tiny captions, exact script spelling. Chrome shapes the Telugu. -> out/cap_c01/<k>.png + list.json
python captions_job01.py  (word times: r01_align.json)"""
import json, os, subprocess, time
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "out", "cap_c01"); os.makedirs(OUT, exist_ok=True)
A = json.load(open(os.path.join(H, "../../../Telugu-Careers-Channel/reels/01-amazon-sde/audio/r01_align.json")))
G = [2, 4, 1+0, 2, 2, 5-0, 0]  # unused, groups are written as text below
T = """Amazon freshers ని|software engineer గా తీసుకుంటోంది,|package దాదాపు|twenty seven lakhs.|Twenty twenty five,|twenty twenty six batch వాళ్ళకి|Hyderabad,|Bangalore,|Chennai లో openings ఉన్నాయి.|World లోనే biggest companies లో|ఒకటైన Amazon లో|మీ career start చేసే chance ఇది.|First job ఏ Amazon అంటే,|తర్వాత ఏ company కి వెళ్ళినా|మీ resume కి value ఉంటది.|ఎలా prepare అవ్వాలో తెలియదా?|Tension పడకండి.|JOB అని comment చేయండి,|official apply link,|step by step preparation plan|రెండూ DM చేస్తాను.|Applications ఇప్పటికే తీసుకుంటున్నారు,|so ఈరోజే apply చేయండి.|మీ batch group లో ఈ video share చేయండి.|ఇలాంటి high paying jobs కోసం|follow అవ్వండి.""".split("|")
W = " ".join(T).split(); assert W == [a["word"] for a in A], [(x, a["word"]) for x, a in zip(W, A) if x != a["word"]][:3]
i = 0; L = []
for t in T:
    k = len(t.split()); L.append([t, A[i]["start"] - 0.04, A[i + k - 1]["end"]]); i += k
for a, b in zip(L, L[1:]): a[2] = b[1] if b[1] - a[2] < 0.5 else a[2] + 0.15
L[0][1] = 0.0; L[-1][2] = 34.1
RH = 150
html = "<meta charset=utf-8><style>body{margin:0;background:transparent}div{width:1080px;height:%dpx;display:flex;align-items:center;justify-content:center;font:600 45px 'SF Pro Display',-apple-system,'Kohinoor Telugu';color:#fff;-webkit-text-stroke:7px rgba(0,0,0,.62);paint-order:stroke fill;text-shadow:0 0 14px rgba(0,0,0,.8),0 0 30px rgba(0,0,0,.75),0 0 46px rgba(0,0,0,.6);white-space:nowrap}</style>" % RH + "".join(f"<div><span>{t}</span></div>" for t, _, _ in L)
p = os.path.join(OUT, "cap.html"); open(p, "w").write(html); png = os.path.join(OUT, "all.png")
if os.path.exists(png): os.remove(png)
c = subprocess.Popen([__import__("bwy_paths").chrome(), "--headless=new", "--user-data-dir=" + __import__("tempfile").mkdtemp() + "", "--hide-scrollbars", "--default-background-color=00000000", f"--window-size=1080,{RH * len(L)}", f"--screenshot={png}", "file://" + p.replace("$", "%24").replace(" ", "%20")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(40):
    time.sleep(0.5)
    if os.path.exists(png) and os.path.getsize(png): time.sleep(0.7); break
c.kill(); im = Image.open(png).convert("RGBA"); print(im.size, len(L))
for k in range(len(L)): q = im.crop((0, k * RH, 1080, (k + 1) * RH)); q.save(os.path.join(OUT, f"{k:02d}.png")); bb = q.getbbox(); assert bb and bb[2] - bb[0] < 1060, (k, bb)
json.dump(L, open(os.path.join(OUT, "list.json"), "w"), ensure_ascii=False, indent=0)
