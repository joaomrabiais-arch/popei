"""Render documentary maps (static PNGs and animated frame sequences).

python3 maps.py <out_dir> [preset ...]
Static presets write <out_dir>/<preset>.png (3840x2160).
Animated presets (globe_spin, missiles) write <out_dir>/<preset>/%04d.png (1920x1080, 30 fps).
"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager, patheffects
import cartopy.crs as ccrs
from shapely.geometry import shape, LineString, Point

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

for f in font_manager.findSystemFonts():
    if "Inter" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"

BG = "#070d17"; OCEAN = "#08111f"; LAND = "#273548"; EDGE = "#3d4f69"
GREEN = "#f2a93b"  # Greenland highlight (amber)
RED = "#e5484d"; BLUE = "#4c9aff"; TEXT = "#e9eef6"; MUTED = "#8a98ad"; TEAL = "#3fc1a5"
GEO = ccrs.PlateCarree()
GD = ccrs.Geodetic()

_countries = None
def countries():
    global _countries
    if _countries is None:
        d = json.load(open(os.path.join(DATA, "ne_50m_admin_0_countries.geojson")))
        _countries = {f["properties"]["ADMIN"]: shape(f["geometry"]) for f in d["features"]
                      if f["properties"]["ADMIN"] != "Antarctica"}
    return _countries

def state(name):
    d = json.load(open(os.path.join(DATA, "ne_50m_admin_1.geojson")))
    for f in d["features"]:
        if f["properties"].get("name") == name:
            return shape(f["geometry"])


def fig_ax(proj, extent=None, w=3840, h=2160, globe=False):
    dpi = 200
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], projection=proj)
    ax.set_facecolor(BG if globe else OCEAN)
    if extent:
        lon0, lat0, hh = extent[:3]
        frame(ax, proj, lon0, lat0, hh, *extent[3:])
    else:
        ax.set_global()
    ax.spines["geo"].set_visible(globe)
    if globe:
        ax.spines["geo"].set_edgecolor("#2a3a52"); ax.spines["geo"].set_linewidth(2)
        ax.add_patch(plt.Circle((0, 0), 6.4e6, transform=proj, color=OCEAN, zorder=0))
    return fig, ax


def frame(ax, proj, lon, lat, half_h_km, dx_km=0, dy_km=0):
    x, y = proj.transform_point(lon, lat, GEO)
    x += dx_km * 1e3; y += dy_km * 1e3
    h = half_h_km * 1e3; w = h * 16 / 9
    ax.set_xlim(x - w, x + w); ax.set_ylim(y - h, y + h)


def draw_land(ax, highlight=None, dim=None, lw=0.6):
    highlight = highlight or {}
    for name, geom in countries().items():
        color = highlight.get(name, LAND)
        alpha = 0.45 if dim and name not in highlight else 1
        ax.add_geometries([geom], GEO, facecolor=color, edgecolor=EDGE, linewidth=lw, alpha=alpha, zorder=2)


def stroke(w=6, c=BG):
    return [patheffects.withStroke(linewidth=w, foreground=c)]


def label(ax, lon, lat, text, size=28, color=TEXT, weight="bold", ha="center", va="center", **kw):
    pe = [] if color == BG else stroke(size * 0.35)
    ax.text(lon, lat, text, transform=GEO, fontsize=size, color=color, weight=weight, ha=ha, va=va,
            path_effects=pe, zorder=10, **kw)


def dot(ax, lon, lat, color=RED, size=180, ring=True):
    ax.scatter([lon], [lat], transform=GEO, s=size, color=color, zorder=11, edgecolor="white", linewidth=2)
    if ring:
        ax.scatter([lon], [lat], transform=GEO, s=size * 5, facecolor="none", edgecolor=color, linewidth=2.5, alpha=0.6, zorder=11)


def headline(fig, text, sub=None):
    fig.text(0.04, 0.92, text, fontsize=58, color=TEXT, weight="bold", path_effects=stroke(18))
    if sub:
        fig.text(0.04, 0.865, sub, fontsize=32, color=MUTED, path_effects=stroke(12))


def gc(lon1, lat1, lon2, lat2, n=200):
    """Great-circle points."""
    p1, p2 = np.radians([lat1, lon1]), np.radians([lat2, lon2])
    v1 = np.array([math.cos(p1[0]) * math.cos(p1[1]), math.cos(p1[0]) * math.sin(p1[1]), math.sin(p1[0])])
    v2 = np.array([math.cos(p2[0]) * math.cos(p2[1]), math.cos(p2[0]) * math.sin(p2[1]), math.sin(p2[0])])
    om = math.acos(np.clip(v1 @ v2, -1, 1))
    t = np.linspace(0, 1, n)
    pts = (np.sin((1 - t) * om)[:, None] * v1 + np.sin(t * om)[:, None] * v2) / math.sin(om)
    lat = np.degrees(np.arcsin(pts[:, 2])); lon = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
    return lon, lat


def save(fig, path):
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    print("wrote", path)


POLAR = ccrs.NorthPolarStereo(central_longitude=-40)
PLACES = dict(pituffik=(-68.70, 76.53), nuuk=(-51.72, 64.18), narsarsuaq=(-45.43, 61.16),
              mestersvig=(-23.93, 72.24), moscow=(37.62, 55.75), washington=(-77.04, 38.90),
              newyork=(-74.0, 40.71), chicago=(-87.6, 41.9), severomorsk=(33.42, 69.07),
              kvanefjeld=(-45.98, 60.97), tanbreez=(-45.70, 60.85), reykjavik=(-21.9, 64.15),
              beijing=(116.4, 39.9), ilulissat=(-51.1, 69.22), qaqortoq=(-46.03, 60.72))


def polar_base(extent=(0, 90, 4300, 0, -500), highlight=None, dim=False):
    fig, ax = fig_ax(POLAR, extent=extent)
    draw_land(ax, highlight or {"Greenland": GREEN}, dim=dim)
    ax.gridlines(color="#22314a", linewidth=1, alpha=0.6, xlocs=range(-180, 181, 30), ylocs=[50, 60, 70, 80])
    return fig, ax


# ------------------------------------------------------------------ presets

def m_arctic(out):
    fig, ax = polar_base(extent=(0, 90, 3600, 0, -300))
    for n, lo, la, s in [("RUSSIA", 95, 66, 40), ("CANADA", -100, 62, 40), ("GREENLAND", -41, 74, 44),
                         ("ALASKA", -152, 64, 28), ("ICELAND", -18.5, 64.9, 22), ("NORWAY", 14, 66, 24)]:
        label(ax, lo, la, n, s, GREEN if n == "GREENLAND" else TEXT)
    dot(ax, 0, 90, BLUE, 120, ring=False); label(ax, 0, 87.6, "North Pole", 22, MUTED, "normal")
    headline(fig, "The Arctic, seen from above")
    save(fig, os.path.join(out, "arctic.png"))


def m_missiles_frames(out, frames=150):
    d = os.path.join(out, "missiles"); os.makedirs(d, exist_ok=True)
    arcs = [gc(*PLACES["moscow"], *PLACES["washington"]), gc(*PLACES["moscow"], *PLACES["newyork"]),
            gc(*PLACES["moscow"], *PLACES["chicago"]), gc(60.6, 56.8, -104.8, 38.8)]
    for i in range(frames):
        t = min(1, i / (frames * 0.7))
        e = 1 - (1 - t) ** 3
        fig, ax = fig_ax(POLAR, w=1920, h=1080, extent=(0, 90, 5800, 0, -1800))
        draw_land(ax, {"Greenland": GREEN, "Russia": "#3a2a30", "United States of America": "#22344f"}, lw=0.4)
        for lon, lat in arcs:
            k = max(2, int(len(lon) * e))
            ax.plot(lon[:k], lat[:k], transform=GD, color=RED, linewidth=3, zorder=8, solid_capstyle="round")
            ax.scatter([lon[k - 1]], [lat[k - 1]], transform=GEO, s=40, color="white", zorder=9)
        a = min(1, max(0, (i - frames * 0.55) / (frames * 0.2)))
        if a > 0:
            ax.add_geometries([Point(*PLACES["pituffik"]).buffer(1)], GEO, facecolor="none", edgecolor=BLUE, alpha=0)
            # radar coverage ring (~4,800 km) drawn as geodesic circle
            lons, lats = circle(*PLACES["pituffik"], 4800)
            ax.plot(lons, lats, transform=GD, color=BLUE, linewidth=2.5, linestyle="--", alpha=a, zorder=7)
            dot(ax, *PLACES["pituffik"], BLUE, 70)
            ax.text(*PLACES["pituffik"], "  Pituffik radar", transform=GEO, fontsize=17, color=BLUE, weight="bold",
                    alpha=a, path_effects=stroke(6), zorder=12, va="bottom")
        label(ax, 80, 62, "RUSSIA", 20, MUTED); label(ax, -98, 42, "UNITED STATES", 18, MUTED)
        fig.text(0.04, 0.9, "The shortest path runs over the Arctic", fontsize=30, color=TEXT, weight="bold",
                 path_effects=stroke(9))
        fig.savefig(os.path.join(d, f"{i:04d}.png"), facecolor=BG); plt.close(fig)
    print("wrote", d)


def circle(lon, lat, km, n=180):
    R = 6371.0; d = km / R; la1, lo1 = math.radians(lat), math.radians(lon)
    b = np.linspace(0, 2 * math.pi, n)
    la2 = np.arcsin(math.sin(la1) * math.cos(d) + math.cos(la1) * math.sin(d) * np.cos(b))
    lo2 = lo1 + np.arctan2(np.sin(b) * math.sin(d) * math.cos(la1), math.cos(d) - math.sin(la1) * np.sin(la2))
    return np.degrees(lo2), np.degrees(la2)


def m_globe_frames(out, frames=120):
    d = os.path.join(out, "globe_spin"); os.makedirs(d, exist_ok=True)
    for i in range(frames):
        t = i / (frames - 1); e = t * t * (3 - 2 * t)
        lat = 15 + e * 72; lon = -30 - e * 12
        proj = ccrs.Orthographic(central_longitude=lon, central_latitude=lat)
        fig, ax = fig_ax(proj, w=1920, h=1080, globe=True)
        ax.set_global()
        draw_land(ax, {"Greenland": GREEN}, lw=0.4)
        ax.gridlines(color="#22314a", linewidth=0.8, alpha=0.6)
        fig.savefig(os.path.join(d, f"{i:04d}.png"), facecolor=BG); plt.close(fig)
    print("wrote", d)


def m_greenland_size(out):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-70, central_latitude=55)
    fig, ax = fig_ax(proj, extent=(-70, 55, 3300, -400, 500))
    draw_land(ax, {"Greenland": GREEN}, dim=True)
    tx = state("Texas")
    if tx is not None:
        ax.add_geometries([tx], GEO, facecolor=RED, edgecolor="white", linewidth=1.2, zorder=4)
        label(ax, -99, 31, "TEXAS", 26)
    label(ax, -58, 77, "GREENLAND", 40, GREEN, ha="right")
    label(ax, -58, 74.6, "2.16 million km²", 28, TEXT, "semibold", ha="right")
    headline(fig, "Largest island on Earth", "Equal-area projection — true relative size")
    save(fig, os.path.join(out, "greenland_size.png"))


def m_kingdom(out):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-20, central_latitude=65)
    fig, ax = fig_ax(proj, extent=(-20, 65, 1900, 0, 300))
    draw_land(ax, {"Greenland": GREEN, "Denmark": RED, "Faroe Islands": RED}, dim=True)
    label(ax, -41, 71, "GREENLAND", 32, BG); label(ax, -41, 69.2, "self-governing since 2009", 22, BG, "semibold")
    label(ax, 9.5, 57.2, "DENMARK", 28); label(ax, -7, 63.2, "FAROE ISLANDS", 20)
    headline(fig, "The Kingdom of Denmark", "Foreign policy and defense: Copenhagen")
    save(fig, os.path.join(out, "kingdom.png"))


def m_thule(out):
    fig, ax = polar_base(extent=(-62, 62, 2600, 0, 200))
    ny, th = PLACES["newyork"], PLACES["pituffik"]
    lon, lat = gc(*th, *ny); ax.plot(lon, lat, transform=GD, color=MUTED, linewidth=3, linestyle="--", zorder=8)
    ax.plot([th[0], th[0]], [th[1], 90], transform=GD, color=BLUE, linewidth=4, zorder=8)
    dot(ax, *th, RED); dot(ax, *ny, MUTED, 120, False); dot(ax, 0, 90, BLUE, 120, False)
    label(ax, th[0] - 18, th[1] + 1, "THULE AIR BASE", 30, RED)
    label(ax, ny[0] + 2, ny[1] - 3, "New York", 24, MUTED, "semibold")
    label(ax, 30, 87.5, "North Pole", 24, BLUE, "semibold")
    label(ax, -84, 60, "≈ 4,000 km", 26, MUTED, "semibold")
    label(ax, -10, 84.5, "≈ 1,500 km", 26, BLUE, "semibold")
    headline(fig, "Closer to the North Pole than to New York")
    save(fig, os.path.join(out, "thule_location.png"))


def m_giuk(out):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-5, central_latitude=65)
    fig, ax = fig_ax(proj, extent=(-5, 65, 1550, 0, 450))
    draw_land(ax, {"Greenland": GREEN, "Iceland": "#2b3d57", "United Kingdom": "#2b3d57", "Russia": "#3a2a30"}, dim=True)
    gap = [((-31.5, 67.6), (-22.5, 66.2)), ((-13.5, 64.6), (-7, 62.1)), ((-6.6, 61.9), (-1.0, 60.3))]
    for (a, b) in gap:
        ax.plot([a[0], b[0]], [a[1], b[1]], transform=GEO, color=BLUE, linewidth=7, zorder=8, solid_capstyle="round")
    path = [(33.4, 69.6), (20, 72.2), (5, 70.5), (-6, 66.5), (-11, 62.8), (-18, 57), (-26, 51)]
    xs, ys = zip(*path)
    ax.plot(xs, ys, transform=GEO, color=RED, linewidth=5, linestyle=(0, (3, 2)), zorder=9)
    ax.annotate("", xy=path[-1], xytext=path[-2], xycoords=GEO._as_mpl_transform(ax),
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=5, mutation_scale=50), zorder=9)
    dot(ax, *PLACES["severomorsk"], RED)
    label(ax, 37, 66.2, "Russian Northern Fleet", 26, RED)
    label(ax, -16, 66.8, "GIUK GAP", 44, BLUE)
    label(ax, -41, 73, "GREENLAND", 34, BG); label(ax, -18.7, 64.9, "ICELAND", 20)
    label(ax, -2.5, 54, "UK", 24); label(ax, -30, 52.5, "ATLANTIC", 28, MUTED, "normal")
    headline(fig, "The GIUK Gap", "Greenland – Iceland – United Kingdom")
    save(fig, os.path.join(out, "giuk.png"))


def m_routes(out):
    fig, ax = polar_base(extent=(0, 90, 3800))
    nsr = [(30, 71), (55, 74), (75, 76.5), (100, 78), (130, 75), (160, 71.5), (-172, 66)]
    nwp = [(-60, 66), (-70, 73.5), (-90, 74.5), (-105, 70), (-125, 70.5), (-140, 70.5), (-160, 71.5), (-169, 66)]
    tsr = [(0, 75), (0, 82), (0, 90), (180, 82), (175, 72), (-172, 66)]
    for pts, c, name, lo, la in [(nsr, RED, "Northern Sea Route", 95, 72.5), (nwp, BLUE, "Northwest Passage", -100, 66.5),
                                 (tsr, TEAL, "Transpolar Route", 25, 85)]:
        xs, ys = zip(*pts)
        ax.plot(xs, ys, transform=GD, color=c, linewidth=6, zorder=8, solid_capstyle="round")
        label(ax, lo, la, name, 26, c)
    label(ax, -41, 74, "GREENLAND", 36, BG)
    headline(fig, "New shipping lanes at the top of the world")
    save(fig, os.path.join(out, "routes.png"))


def m_minerals(out):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-42, central_latitude=72)
    fig, ax = fig_ax(proj, extent=(-42, 71, 1550, 0, 150))
    draw_land(ax, {"Greenland": GREEN})
    for k, name, dx in [("kvanefjeld", "Kvanefjeld", -6), ("tanbreez", "Tanbreez", 6)]:
        lo, la = PLACES[k]; dot(ax, lo, la, RED, 160)
        label(ax, lo + dx, la + 1.4, name, 28, TEXT, ha="right" if dx < 0 else "left")
    headline(fig, "Rare earth deposits", "Among the largest known outside China")
    save(fig, os.path.join(out, "minerals.png"))


def m_china(out):
    fig, ax = polar_base(extent=(0, 90, 6400, 0, 1200), highlight={"Greenland": GREEN, "China": RED})
    nsr = [(120, 38), (140, 45), (165, 60), (-172, 66), (175, 71), (140, 74.5), (100, 78), (70, 76), (40, 71), (5, 63)]
    xs, ys = zip(*nsr)
    ax.plot(xs, ys, transform=GD, color=RED, linewidth=4, linestyle=(0, (4, 3)), zorder=8)
    label(ax, 104, 35, "CHINA", 34); label(ax, 140, 66, "“Polar Silk Road”", 26, RED)
    for k in ("nuuk", "ilulissat", "qaqortoq"):
        dot(ax, *PLACES[k], BLUE, 70, False)
    label(ax, -28, 64, "2018 airport bids", 22, BLUE, ha="left")
    headline(fig, "A self-declared “near-Arctic state”")
    save(fig, os.path.join(out, "china_arctic.png"))


def m_arctic_all(out):
    fig, ax = polar_base(extent=(0, 90, 5600, 0, -1200), highlight={"Greenland": GREEN, "Russia": "#3a2a30",
                                                               "United States of America": "#22344f", "China": "#3a2a30"})
    for a in [gc(*PLACES["moscow"], *PLACES["washington"]), gc(60.6, 56.8, -104.8, 38.8)]:
        ax.plot(*a, transform=GD, color=RED, linewidth=3, alpha=0.8, zorder=8)
    nsr = [(30, 71), (55, 74), (75, 76.5), (100, 78), (130, 75), (160, 71.5), (-172, 66)]
    ax.plot(*zip(*nsr), transform=GD, color=TEAL, linewidth=4, alpha=0.8, zorder=8)
    for (a, b) in [((-31.5, 67.6), (-22.5, 66.2)), ((-13.5, 64.6), (-1.0, 60.3))]:
        ax.plot([a[0], b[0]], [a[1], b[1]], transform=GEO, color=BLUE, linewidth=6, zorder=8)
    for k in ("pituffik", "kvanefjeld"):
        dot(ax, *PLACES[k], GREEN if k == "kvanefjeld" else BLUE, 90)
    label(ax, -41, 74, "GREENLAND", 40, BG)
    fig.text(0.04, 0.12, "Missiles  •  Submarines  •  Shipping  •  Minerals  •  China", fontsize=34,
             color=TEXT, weight="bold", path_effects=stroke(10))
    headline(fig, "The high ground of the 21st century")
    save(fig, os.path.join(out, "arctic_all.png"))


def m_troops(out):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-15, central_latitude=60)
    fig, ax = fig_ax(proj, extent=(-15, 60, 2500, 0, 600))
    sent = ["France", "Germany", "United Kingdom", "Norway", "Sweden", "Netherlands"]
    hl = {"Greenland": GREEN, "Denmark": RED, **{c: BLUE for c in sent}}
    draw_land(ax, hl, dim=True)
    target = (-50.7, 67.0)
    caps = {"France": (2.35, 48.85), "Germany": (10.4, 51.2), "United Kingdom": (-1.5, 52.5), "Norway": (10.7, 60.5),
            "Sweden": (15.5, 60.5), "Netherlands": (5.3, 52.2), "Denmark": (9.5, 56.0)}
    for c, (lo, la) in caps.items():
        lon, lat = gc(lo, la, *target, 80)
        ax.plot(lon[:70], lat[:70], transform=GEO, color="white", linewidth=2.5, alpha=0.85, zorder=8)
        ax.annotate("", xy=(lon[70], lat[70]), xytext=(lon[66], lat[66]), xycoords=GEO._as_mpl_transform(ax),
                    arrowprops=dict(arrowstyle="-|>", color="white", lw=2.5, mutation_scale=30), zorder=9)
    label(ax, -41, 74, "GREENLAND", 38, BG)
    headline(fig, "Europe sends troops", "France • Germany • UK • Norway • Sweden • Netherlands • Denmark")
    save(fig, os.path.join(out, "troops.png"))


def _sites(out, name, extra=False):
    proj = ccrs.LambertAzimuthalEqualArea(central_longitude=-42, central_latitude=72)
    fig, ax = fig_ax(proj, extent=(-42, 71, 1550, 0, 150))
    draw_land(ax, {"Greenland": GREEN})
    pts = {"PITUFFIK": PLACES["pituffik"], "NARSARSUAQ": PLACES["narsarsuaq"], "MESTERSVIG": PLACES["mestersvig"]}
    if extra:
        names = list(pts.values())
        for i in range(3):
            a, b = names[i], names[(i + 1) % 3]
            ax.plot(*gc(*a, *b, 60), transform=GEO, color="white", linewidth=3, linestyle=(0, (3, 3)), zorder=8)
    for n, (lo, la) in pts.items():
        dot(ax, lo, la, RED if n == "PITUFFIK" else BLUE, 220)
    label(ax, -68.7, 78.1, "PITUFFIK", 32, RED)
    label(ax, -51.5, 60.6, "NARSARSUAQ", 32, BLUE, ha="right")
    label(ax, -21.2, 73.6, "MESTERSVIG", 32, BLUE, ha="left")
    if extra:
        headline(fig, "A permanent US footprint", "No end date • no non-NATO bases")
    else:
        headline(fig, "Two new US defense areas", "Terms still to be negotiated")
    save(fig, os.path.join(out, name + ".png"))


PRESETS = dict(arctic=m_arctic, missiles=m_missiles_frames, globe_spin=m_globe_frames, greenland_size=m_greenland_size,
               kingdom=m_kingdom, thule_location=m_thule, giuk=m_giuk, routes=m_routes, minerals=m_minerals,
               china_arctic=m_china, arctic_all=m_arctic_all, troops=m_troops,
               sites=lambda o: _sites(o, "sites"), sites_all=lambda o: _sites(o, "sites_all", True))
ANIMATED = {"missiles", "globe_spin"}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for p in sys.argv[2:] or PRESETS:
        PRESETS[p](out)
