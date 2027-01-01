"""Slow, polite Wikipedia/Commons fetcher (handles 429). Reads a JSON plan:
 {"out_name.png": {"page": "Article"}  -> logo from the article infobox (en.wikipedia)
  "out_name.jpg": {"file": "File:X.jpg", "site": "commons"|"en", "w": 1920}}
Writes files + CREDITS.md (licence + author) into the output folder."""
import json, re, sys, time, urllib.parse, urllib.request, urllib.error, os
UA = {"User-Agent": "yamini-docs-asset-fetch/1.0 (editorial video research)"}
def get(url, raw=False):
    for i in range(8):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            time.sleep(4)
            return d if raw else json.loads(d)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(30 * (i + 1))
    raise SystemExit("gave up: " + url)
def api(site, **p):
    p["format"] = "json"
    host = "commons.wikimedia.org" if site == "commons" else "en.wikipedia.org"
    return get(f"https://{host}/w/api.php?" + urllib.parse.urlencode(p))
plan, outdir = json.load(open(sys.argv[1])), sys.argv[2]
credits = open(os.path.join(outdir, "CREDITS.md"), "a")
for name, spec in plan.items():
    dest = os.path.join(outdir, name)
    if os.path.exists(dest): continue
    try:
        site, w = spec.get("site", "en"), spec.get("w", 1000)
        f = spec.get("file")
        if not f:
            wt = api("en", action="parse", page=spec["page"], prop="wikitext", section=0, redirects=1)["parse"]["wikitext"]["*"]
            m = re.findall(r"(?:logo|image)\s*=\s*\[?\[?(?:File:)?([^\|\]\n]+?\.(?:svg|png|jpg|jpeg|webp))", wt, re.I)
            if not m: print("NO LOGO", name); continue
            f = "File:" + m[spec.get("pick", 0)].strip()
        r = api(site, action="query", titles=f, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=w)
        ii = list(r["query"]["pages"].values())[0]["imageinfo"][0]
        open(dest, "wb").write(get(ii.get("thumburl") or ii["url"], raw=True))
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "?"); art = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "?"))
        credits.write(f"- {name}: {f} ({site}) | {lic} | {art.strip()[:80]} | {ii.get('descriptionurl','')}\n"); credits.flush()
        print("ok", name, lic)
    except Exception as e:
        print("FAIL", name, e)
