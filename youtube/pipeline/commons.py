"""Fetch freely licensed images from Wikimedia Commons.

Usage: python3 commons.py <episode_dir> <queries.json>
queries.json: {"key": "search terms" | {"file": "File:Exact name.jpg"}}
Writes <episode_dir>/assets/images/<key>.jpg and credits.json (author/license/url
for every image, to paste into the YouTube description).
Only public domain, CC0, CC BY and CC BY-SA files are accepted.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "doc-video-pipeline/1.0 (personal project)"
OK_LIC = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? ?\d|cc-by(-sa)?-\d)", re.I)


def fetch(url, timeout=60):
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 10 * (attempt + 1)
            print(f"   429 on {url[:70]}, waiting {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("rate limited")


def get(params):
    q = urllib.parse.urlencode({**params, "format": "json"})
    return json.loads(fetch(f"{API}?{q}", 40))


def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def candidates(spec, n=12):
    common = dict(action="query", prop="imageinfo", iiprop="url|extmetadata|size|mime")
    if isinstance(spec, dict):
        d = get({**common, "titles": spec["file"]})
    else:
        d = get({**common, "generator": "search", "gsrnamespace": 6,
                 "gsrsearch": spec + " filetype:bitmap", "gsrlimit": n})
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    return pages


def acceptable(p, min_w=1500):
    ii = (p.get("imageinfo") or [{}])[0]
    if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff"):
        return None
    if ii.get("width", 0) < min_w or ii.get("width", 0) < ii.get("height", 1):
        return None  # want landscape, large
    md = ii.get("extmetadata", {})
    lic = strip(md.get("LicenseShortName", {}).get("value"))
    if not OK_LIC.match(lic) or "nc" in lic.lower() or "nd" in lic.lower().split():
        return None
    return dict(title=p["title"], url=ii["url"], page=ii.get("descriptionurl"),
                license=lic, author=strip(md.get("Artist", {}).get("value"))[:120],
                width=ii["width"], height=ii["height"])


def main(ep, qfile):
    queries = json.load(open(qfile))
    outdir = os.path.join(ep, "assets", "images")
    os.makedirs(outdir, exist_ok=True)
    cpath = os.path.join(ep, "credits.json")
    credits = json.load(open(cpath)) if os.path.exists(cpath) else {}
    for key, spec in queries.items():
        dest = os.path.join(outdir, key + ".jpg")
        if os.path.exists(dest) and key in credits:
            continue
        pick = None
        try:
            for p in candidates(spec):
                pick = acceptable(p, 1200 if isinstance(spec, dict) else 1500)
                if pick and not any(c["title"] == pick["title"] for k, c in credits.items() if k != key):
                    break
                pick = None
        except Exception as e:
            print(f"!! {key}: {e}")
        if not pick:
            print(f"-- {key}: no acceptable image for {spec!r}")
            continue
        raw = fetch(pick["url"], 300)
        from PIL import Image
        import io
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width > 2880:
            im = im.resize((2880, round(im.height * 2880 / im.width)), Image.LANCZOS)
        im.save(dest, quality=90)
        credits[key] = pick
        print(f"ok {key}: {pick['title']} [{pick['license']}]", flush=True)
        json.dump(credits, open(cpath, "w"), indent=1, ensure_ascii=False)
        time.sleep(2)
    json.dump(credits, open(cpath, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])


def download_titles(ep, mapping):
    """mapping: {key: "File:Exact.jpg"}; one API call per 45 titles, then direct downloads."""
    from PIL import Image
    import io
    Image.MAX_IMAGE_PIXELS = None
    outdir = os.path.join(ep, "assets", "images"); os.makedirs(outdir, exist_ok=True)
    cpath = os.path.join(ep, "credits.json")
    credits = json.load(open(cpath)) if os.path.exists(cpath) else {}
    todo = {k: t for k, t in mapping.items()
            if not (os.path.exists(os.path.join(outdir, k + ".jpg")) and credits.get(k, {}).get("title") == t)}
    titles = sorted(set(todo.values()))
    info = {}
    for i in range(0, len(titles), 45):
        d = get(dict(action="query", prop="imageinfo", iiprop="url|extmetadata|size|mime",
                     titles="|".join(titles[i:i + 45])))
        norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"].values():
            if "imageinfo" not in p:
                print("-- missing", p.get("title")); continue
            ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
            info[norm.get(p["title"], p["title"])] = dict(
                title=p["title"], url=ii["url"], page=ii.get("descriptionurl"),
                license=strip(md.get("LicenseShortName", {}).get("value")),
                author=strip(md.get("Artist", {}).get("value"))[:120], width=ii["width"], height=ii["height"])
        time.sleep(3)
    for k, t in todo.items():
        if t not in info:
            print("-- no info", k, t); continue
        meta = info[t]
        if not OK_LIC.match(meta["license"]) or "nc" in meta["license"].lower():
            print("-- license", k, meta["license"]); continue
        raw = fetch(meta["url"], 300)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width > 2880:
            im = im.resize((2880, round(im.height * 2880 / im.width)), Image.LANCZOS)
        im.save(os.path.join(outdir, k + ".jpg"), quality=90)
        credits[k] = meta
        json.dump(credits, open(cpath, "w"), indent=1, ensure_ascii=False)
        print("ok", k, meta["license"], flush=True)
        time.sleep(1)
