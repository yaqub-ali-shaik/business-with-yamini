"""Pexels helper for Business with Yamini long videos (9:16 portrait reels).

Key: PEXELS_API_KEY from the environment, or from the existing .env in
the .env file in the main Yamini folder. The key is never printed.

Usage:
  python pexels_landscape.py count queries.json        -> how many HD landscape clips each query has
  python pexels_landscape.py sheet queries.json --out d -> thumbnail contact sheet per query (pick by eye)
  python pexels_landscape.py get <id> --out file.mp4    -> download 1920x1080, conform to 30 fps, no audio
"""
import argparse, json, os, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parents[3] / ".env"


def api_key() -> str:
    k = os.environ.get("PEXELS_API_KEY")
    if not k and ENV.exists():
        for line in ENV.read_text().splitlines():
            if line.startswith("PEXELS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"')
    if not k:
        sys.exit("No PEXELS_API_KEY found")
    return k


def call(url: str) -> dict:
    req = urllib.request.Request(url, headers={"Authorization": api_key(), "User-Agent": "yamini-docs"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def search(query: str, n: int = 15) -> dict:
    q = urllib.parse.urlencode({"query": query, "orientation": "portrait", "size": "medium", "per_page": n})
    return call(f"https://api.pexels.com/videos/search?{q}")


def fetch(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def best_file(video: dict) -> dict | None:
    files = [f for f in video["video_files"] if f.get("width") and f["height"] >= f.get("width", 0)]
    files = [f for f in files if f["height"] <= 1920] or files
    return max(files, key=lambda f: f["height"], default=None)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("count"); c.add_argument("queries_json")
    s = sub.add_parser("sheet"); s.add_argument("queries_json"); s.add_argument("--out", required=True); s.add_argument("--n", type=int, default=6)
    g = sub.add_parser("get"); g.add_argument("id", type=int); g.add_argument("--out", required=True)
    a = ap.parse_args()

    if a.cmd == "count":
        for key, q in json.load(open(a.queries_json)).items():
            r = search(q, 1)
            print(f"{key:28} {r.get('total_results', 0):6}  {q}")
    elif a.cmd == "sheet":
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        for key, q in json.load(open(a.queries_json)).items():
            for v in search(q, a.n).get("videos", []):
                img = out / f"{key}__{v['id']}.jpg"
                fetch(v["image"], img)
        print("thumbnails in", out)
    elif a.cmd == "get":
        v = call(f"https://api.pexels.com/videos/videos/{a.id}")
        f = best_file(v)
        raw = Path(a.out).with_suffix(".raw.mp4")
        fetch(f["link"], raw)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-an",
                        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
                        "-c:v", "libx264", "-crf", "16", "-g", "30", "-pix_fmt", "yuv420p", a.out], check=True)
        raw.unlink()
        print("saved", a.out)


if __name__ == "__main__":
    main()
