"""Wikimedia helper. search: list files with licence. get: download a file (PNG render for SVG) at a width.
  python commons.py search "Cameron Green cricketer" [--site commons|en]
  python commons.py get "File:X.jpg" out.png --w 1600 [--site en]
"""
import json, sys, urllib.parse, urllib.request, urllib.error, argparse, re
UA = {"User-Agent": "yamini-docs-asset-fetch/1.0 (editorial video research)"}
def api(site, **p):
    p.update(format="json")
    u = f"https://{'commons.wikimedia.org' if site=='commons' else 'en.wikipedia.org'}/w/api.php?" + urllib.parse.urlencode(p)
    import time
    for i in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (i + 1)); continue
        if "error" not in r: return r
        time.sleep(3 + 3 * i)
    sys.exit("API error: " + json.dumps(r.get("error"))[:200])
def info(site, titles, w):
    r = api(site, action="query", titles="|".join(titles), prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=w)
    for pg in r["query"]["pages"].values():
        ii = (pg.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        yield pg["title"], ii, md.get("LicenseShortName", {}).get("value", "?"), re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "?"))[:60]
a = argparse.ArgumentParser(); a.add_argument("cmd"); a.add_argument("q"); a.add_argument("out", nargs="?"); a.add_argument("--w", type=int, default=1600); a.add_argument("--site", default="commons"); a.add_argument("--n", type=int, default=12)
x = a.parse_args()
if x.cmd == "search":
    r = api(x.site, action="query", list="search", srsearch=x.q, srnamespace=6, srlimit=x.n)
    ts = [s["title"] for s in r["query"]["search"]]
    for t, ii, lic, art in info(x.site, ts, 400) if ts else []:
        print(f"{lic:16} {ii.get('width')}x{ii.get('height')} {t} | {art}")
else:
    t, ii, lic, art = next(info(x.site, [x.q], x.w))
    url = ii.get("thumburl") or ii["url"]
    open(x.out, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    print("saved", x.out, lic, "|", art)
