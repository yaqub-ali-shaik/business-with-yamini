"""Write src/lib/durations.json: {file name: seconds} for every mp4 under public/ (follows links)."""
import json, os, subprocess, sys
root = os.path.join(os.path.dirname(__file__), "..", "public")
out = {}
for dp, _, fs in os.walk(root, followlinks=True):
    for f in fs:
        if f.endswith(".mp4") and not f.endswith(".raw.mp4"):
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(dp, f)], capture_output=True, text=True).stdout.strip()
            if r: out[f] = round(float(r), 3)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "src", "lib", "durations.json"), "w"), indent=0, sort_keys=True)
print(len(out), "clips")
