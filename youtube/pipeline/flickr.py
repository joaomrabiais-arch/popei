"""Download photos from public Flickr albums (largest public size) + credits.

usage: python flickr.py <out_dir> <user> <album_id>[:prefix] ...
Writes <out_dir>/<prefix>-<photo_id>.jpg and appends to <out_dir>/credits.json
"""
import json, os, re, sys, time, urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64)"
ORDER = ["_o", "_k", "_h", "_b", "_c", "_z"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa
            time.sleep(3 * (i + 1))
            err = e
    raise err


def album(out, user, aid, prefix):
    html = get(f"https://www.flickr.com/photos/{user}/albums/{aid}").decode("utf8", "replace")
    html = html.replace("\\/", "/")
    urls = re.findall(r"live\.staticflickr\.com/\d+/(\d+)_([0-9a-f]+)(_[a-z])?\.jpg", html)
    best = {}
    for pid, sec, sz in urls:
        sz = sz or ""
        cur = best.get(pid)
        rank = ORDER.index(sz) if sz in ORDER else 99
        if cur is None or rank < cur[2]:
            best[pid] = (sec, sz, rank)
    title = re.search(r'<title>([^<]+)</title>', html)
    credits_path = os.path.join(out, "credits.json")
    credits = json.load(open(credits_path)) if os.path.exists(credits_path) else {}
    n = 0
    for pid, (sec, sz, _) in best.items():
        fn = f"{prefix}-{pid}.jpg"
        path = os.path.join(out, fn)
        if not os.path.exists(path):
            for s in [sz] + [x for x in ["_b", "_c", "_z"] if x != sz]:
                srv = re.search(rf"live\.staticflickr\.com/(\d+)/{pid}_", html).group(1)
                try:
                    data = get(f"https://live.staticflickr.com/{srv}/{pid}_{sec}{s}.jpg")
                    open(path, "wb").write(data)
                    break
                except Exception:
                    continue
        credits[fn] = {
            "page": f"https://www.flickr.com/photos/{user}/{pid}/",
            "album": title.group(1).strip() if title else aid,
            "author": "Ricardo Stuckert / PR" if user == "palaciodoplanalto" else user,
            "licence": "see page (Planalto: CC BY-ND 4.0)" if user == "palaciodoplanalto" else "see page",
        }
        n += 1
    json.dump(credits, open(credits_path, "w"), indent=1, ensure_ascii=False)
    print(aid, prefix, n, "photos")


if __name__ == "__main__":
    out, user = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for a in sys.argv[3:]:
        aid, _, prefix = a.partition(":")
        album(out, user, aid, prefix or aid)
