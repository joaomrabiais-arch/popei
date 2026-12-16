import commons, sys, time, json
def acceptable_any(p):
    ii = (p.get("imageinfo") or [{}])[0]
    if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff") or ii.get("width", 0) < 1000: return None
    lic = commons.strip(ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value"))
    if not commons.OK_LIC.match(lic) or "nc" in lic.lower(): return None
    return dict(license=lic, width=ii["width"], height=ii["height"])
qs = sys.argv[1:]
for q in qs:
    ps = []
    for attempt in range(4):
        try:
            ps = commons.candidates(q, 25)
        except Exception as e:
            print(q, "ERR", e, flush=True)
        if ps: break
        time.sleep(20)
    ok = [(p['title'], acceptable_any(p)) for p in ps]
    print(f"## {q}", flush=True)
    for t, a in ok:
        if a: print(f"   {t} | {a['license']} | {a['width']}x{a['height']}", flush=True)
    time.sleep(8)
