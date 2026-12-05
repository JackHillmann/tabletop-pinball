import pickle, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from fractions import Fraction
W, TR, H, D, ST, DEV, T2, HM, HP = pickle.load(open("harness.pkl", "rb"))
obs = pickle.load(open("obs.pkl", "rb"))
hubn = {(268, 345): "hub A", (300, 345): "hub G", (268, 298): "hub P", (300, 298): "hub N", (326, 345): "hub V", (326, 298): "hub K",
        (85, 470): "hub pops", (256, 700): "hub lanes", (360, 125): "hub trough"}
pts = [(t, None) for t in T2] + [(t, n) for t, n in hubn.items()]
pts.sort(key=lambda p: (p[0][1], -p[0][0]))
def inch(mm):
    f = Fraction(round(mm / 25.4 * 8), 8); w = int(f); r = f - w
    return ("%d" % w if w else "") + ((" " if w else "") + "%d/%d" % (r.numerator, r.denominator) if r else "") + '"'
X = lambda x: 406 - x
fig = plt.figure(figsize=(15, 13))
ax = fig.add_axes([0.02, 0.04, 0.5, 0.92])
ax.add_patch(plt.Rectangle((0, 0), 406, 762, fc="#ead8b4", ec="k", lw=1.5))
for n, h, z in obs:
    if h.geom_type != "Polygon" or n.startswith("F rail"): continue
    x, y = h.exterior.xy; ax.fill([X(v) for v in x], y, fc="#b5aa9e", ec="none", alpha=0.6)
for k, p in TR.items():
    ax.plot([X(a) for a, b in p], [b for a, b in p], color="#a6192e", lw=4, alpha=0.6, solid_capstyle="round")
rows = []
for i, (t, n) in enumerate(pts, 1):
    c = "#c9a227" if n else "#1f6fd1"
    ax.add_patch(plt.Rectangle((X(t[0]) - 9.5, t[1] - 9.5), 19, 19, fc=c, ec="k", lw=0.8))
    ax.text(X(t[0]), t[1], str(i), ha="center", va="center", fontsize=8, fontweight="bold", color="white" if not n else "black")
    rows.append((i, inch(t[1]), inch(t[0]), n or ""))
ax.text(203, -30, "FRONT EDGE  (measure UP from here)", ha="center", fontsize=12, fontweight="bold")
ax.text(420, 380, "LEFT EDGE\n(measure IN from here)", ha="left", va="center", fontsize=12, fontweight="bold", rotation=90)
ax.text(-14, 380, "right edge (shooter side)", ha="right", va="center", fontsize=10, rotation=90, color="#555")
ax.text(203, 775, "back edge", ha="center", fontsize=10, color="#555")
ax.set_xlim(-40, 450); ax.set_ylim(-50, 790); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("UNDERSIDE, board flipped over (left edge on your RIGHT)", fontsize=12)
tx = fig.add_axes([0.55, 0.04, 0.43, 0.92]); tx.axis("off")
tx.text(0, 1.0, "Mount centres (blue = route mount, gold = hub)", fontsize=13, fontweight="bold", va="top")
tx.text(0, 0.968, "UP = from the FRONT edge,  IN = from the LEFT edge (player's left)", fontsize=10.5, va="top")
y = 0.93
tx.text(0.00, y, "#", fontweight="bold", fontsize=11); tx.text(0.08, y, "UP", fontweight="bold", fontsize=11); tx.text(0.30, y, "IN", fontweight="bold", fontsize=11); tx.text(0.52, y, "", fontsize=11)
for i, up, inn, n in rows:
    y -= 0.0272
    tx.text(0.00, y, str(i), fontsize=11, family="monospace")
    tx.text(0.08, y, up, fontsize=11, family="monospace")
    tx.text(0.30, y, inn, fontsize=11, family="monospace")
    tx.text(0.52, y, n, fontsize=11, color="#8a6d00")
tx.text(0, y - 0.045, "Stick + #4 x 1/2\" pan screw through the centre.\nHub spots: zip-tie the Wagos onto them.", fontsize=10.5, va="top")
plt.savefig("mount_spots.png", dpi=110)
for r in rows: print(r)
