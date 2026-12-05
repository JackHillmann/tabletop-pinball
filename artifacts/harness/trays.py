# hub tray placements (playfield mm, x from left edge, y from front). tray = 69 x 32.5; entry face + 2.5 lip
import pickle
from shapely.geometry import box
TW, TD, LIP = 69.0, 30.0, 2.5      # width, entry face -> front edge, lip beyond entry face
# name: (x0 of footprint along the face, face coordinate, face direction, letters left->right as seen from above-board? (list))
TRAYS = {   # 2026- v2: re-placed after the underside photo (avoid board holes, screw heads, real mounts, flipper Wagos)
 "A":     dict(x0=258, face=331, dir="-y"),
 "G":     dict(x0=62, face=325, dir="-y"),
 "PN":    dict(x0=150, face=304.5, dir="+y"),
 "VK":    dict(y0=330, face=342, dir="-x"),
 "pops":  dict(x0=120, face=446, dir="+y"),
 "lanes": dict(y0=660, face=270, dir="-x"),
 "trough":dict(x0=181, face=142.5, dir="-y"),
}
def foot(t):
    d = t["dir"]; f = t["face"]
    if d == "-y": return box(t["x0"], f - LIP, t["x0"] + TW, f + TD), box(t["x0"], f - LIP - 12, t["x0"] + TW, f - LIP)
    if d == "+y": return box(t["x0"], f - TD, t["x0"] + TW, f + LIP), box(t["x0"], f + LIP, t["x0"] + TW, f + LIP + 12)
    if d == "-x": return box(f - LIP, t["y0"], f + TD, t["y0"] + TW), box(f - LIP - 12, t["y0"], f - LIP, t["y0"] + TW)
    if d == "+x": return box(f - TD, t["y0"], f + LIP, t["y0"] + TW), box(f + LIP, t["y0"], f + LIP + 12, t["y0"] + TW)
if __name__ == "__main__":
    obs = pickle.load(open("obs.pkl", "rb"))
    d = pickle.load(open("harness.pkl", "rb")); T2 = d[6]
    hubm = [(268, 345), (300, 345), (326, 345), (268, 298), (300, 298), (326, 298), (85, 470), (256, 700), (360, 125)]
    mounts = [box(x - 9.5, y - 9.5, x + 9.5, y + 9.5) for x, y in list(T2) + hubm + [(79, 524), (164, 534)]]
    for k, t in TRAYS.items():
        fp, wr = foot(t)
        hits = [(n, round(fp.distance(h), 1)) for n, h, z in obs if h.geom_type == "Polygon" and fp.distance(h) < 3]
        wh = [n for n, h, z in obs if h.geom_type == "Polygon" and wr.intersects(h)]
        mh = [m.centroid.coords[0] for m in mounts if fp.intersects(m)]
        md = min(fp.distance(m) for m in mounts)
        od = min(fp.distance(h) for n, h, z in obs if h.geom_type == "Polygon")
        print(k, [round(v) for v in fp.bounds], "obs<3:", hits, "wire-room hits:", wh, "mount overlaps:", mh, "min gap obs %.1f mounts %.1f" % (od, md))
