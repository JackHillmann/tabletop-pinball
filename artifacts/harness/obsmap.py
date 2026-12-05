import pickle, numpy as np, json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import MultiPoint, box, Point
from shapely.ops import unary_union
parts = pickle.load(open("under.pkl", "rb"))
L = json.load(open(r"C:\source\pinball\layout\layout_locked.json"))
obs = []
for n, v, f in parts:
    below = v[v[:, 2] < -18.6]
    if len(below) < 3: continue
    hull = MultiPoint([tuple(p) for p in below[:, :2]]).convex_hull
    obs.append((n, hull, float(v[:, 2].min())))
# LED holders 36x20 under each insert, IR boards 31x13.8 (+y from the cup) for the lane IRs; ramp/saucer/trough IR approx
for k, c in [("shoot_again", L["inserts"]["shoot_again"]), ("ramp", L["inserts"]["ramp"]), ("saucer", L["inserts"]["saucer"]), ("spinner", L["inserts"]["spinner"]), ("C", L["inserts"]["C"]), ("Y", L["inserts"]["Y"])] + [("lane%d" % i, c) for i, c in enumerate(L["inserts"]["lanes"])]:
    obs.append(("ledholder " + k, box(c[0] - 18, c[1] - 10, c[0] + 18, c[1] + 10), -24.0))
for k in ("lane I", "lane S", "lane U"):
    c = L["ir_spots"][k]; obs.append(("IR " + k, box(c[0] - 7, c[1] - 4, c[0] + 7, c[1] + 31), -31.0))
obs.append(("IR ramp", box(40, 330, 54, 365), -31.0))
obs.append(("F rail L", box(0, 38, 17.5, 762), -36)); obs.append(("F rail R", box(388.5, 38, 406, 762), -36))
pickle.dump(obs, open("obs.pkl", "wb"))
fig, ax = plt.subplots(figsize=(9, 16))
ax.add_patch(plt.Rectangle((0, 0), 406, 762, fc="#e8d5b0", ec="k"))
for n, h, z in obs:
    if h.geom_type != "Polygon": continue
    x, y = h.exterior.xy; ax.fill(x, y, fc=plt.cm.Reds(min(1, -z / 110)), ec="k", lw=0.5, alpha=0.8)
    c = h.centroid; ax.text(c.x, c.y, n.replace("hw:", "")[:16] + "\n%d" % z, fontsize=5, ha="center")
ax.set_xlim(-10, 416); ax.set_ylim(-10, 772); ax.set_aspect("equal"); ax.grid(True, lw=0.3); ax.set_xticks(range(0, 407, 25)); ax.set_yticks(range(0, 763, 25))
ax.tick_params(labelsize=6)
plt.savefig("obsmap.png", dpi=110, bbox_inches="tight")
