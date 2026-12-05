import json, math, pickle, networkx as nx
from shapely.geometry import LineString, Point
PT = 18.26
TRUNKS = {
 "LF": [(96, 12), (42, 12), (29, 30)],
 "LT": [(29, 30), (29, 494)],
 "RF": [(282, 12), (328, 12), (328, 95), (377, 95)],
 "RT": [(377, 20), (377, 318)],
 "XC": [(29, 318), (377, 318)],
 "XU": [(29, 460), (280, 460)],
 "MS": [(250, 460), (250, 420), (250, 318)],
 "LN": [(130, 732), (240, 732), (240, 460)],
 "TF": [(282, 12), (215, 12), (215, 128)],      # v6b: branch to the trough tray (centre, behind the drain)
}
TIE_TRUNKS = ["LF", "LT", "RF", "RT", "XC", "XU", "MS", "LN"]   # mount numbering frozen at v5 (TF gets new mounts NC1, NC2)
D = (250, 420)            # drop to the plugs
# 2026- v6: hubs are Wago 221-415 5-ways in printed 2-pocket trays (cad/pf_hub_tray.py), placed by trays.py checks.
# Each hub = the trunk point its tray's wire face looks at, + a stub (face -> trunk) added to every wire that lands there.
HUBS = {"A": (292, 318), "G": (96, 318), "P": (184, 318), "N": (184, 318), "V": (330, 318), "K": (330, 318),
        "popA24": (154, 460), "popG": (154, 460), "laneP": (240, 694), "laneN": (240, 694), "trP": (215, 128), "trN": (215, 128)}
STUB = {"A": 15, "G": 10, "P": 15, "N": 15, "V": 60, "K": 60, "popA24": 15, "popG": 15, "laneP": 35, "laneN": 35, "trP": 15, "trN": 15}
ST = HUBS["A"]
# plug pins: centre x (playfield frame) of S1, S2, C, L; pin 1 nearest the LEFT wall; 5.08 pitch
PLUGX = {"S1": 84, "S2": 160, "C": 246, "L": 322}
def pinx(plug, n): return PLUGX[plug] - 22.86 + 5.08 * (n - 1)
DROP_V, SLACK, PLUG_Y = 110, 150, 430
# devices: name -> (terminal point, branch waypoints ending ON a trunk, extra vertical mm at the device)
DEV = {
 "flipper L coil": ((96, 20), [(96, 12)], 40),
 "flipper R coil": ((282, 20), [(282, 12)], 40),
 "sling L coil":   ((124, 275), [(124, 318)], 40),
 "sling R coil":   ((255, 275), [(255, 318)], 40),
 "sling L switches": ((54, 270), [(29, 270)], 30),
 "sling R switches": ((325, 270), [(377, 270)], 30),
 "pop A coil+switch": ((77, 545), [(77, 460)], 100),
 "pop B coil+switch": ((162, 552), [(162, 460)], 100),
 "pop C coil+switch": ((120, 472), [(120, 460)], 100),
 "saucer coil":    ((325, 505), [(300, 505), (300, 480), (280, 480), (280, 460)], 110),
 "saucer IR":      ((287, 465), [(280, 465), (280, 460)], 20),
 "spinner sensor": ((253, 490), [(253, 460)], 15),
 "disc motor":     ((237, 378), [(250, 378)], 30),
 "ramp IR":        ((47, 344), [(29, 344)], 20),
 "target C switch": ((24, 494), [(29, 494)], 10),
 "target Y switch": ((24, 414), [(29, 414)], 10),
 "lane I IR":      ((130, 708), [(130, 732)], 20),
 "lane S IR":      ((170, 708), [(170, 732)], 20),
 "lane U IR":      ((210, 708), [(210, 732)], 20),
 "trough 1 IR":    ((349, 19), [(349, 10), (328, 12)], 30),
 "trough 2 IR":    ((331, 21), [(328, 21)], 30),
 "trough 3 IR":    ((312, 24), [(312, 12)], 30),
 "shooter IR":     ((393, 22), [(377, 22)], 30),
 "release coil":   ((360, 34), [(377, 34)], 90),
}
# extra trunk points (so every attach/hub point is a node)
EXTRA = [D] + list(HUBS.values()) + [w[-1] for _, w, _ in DEV.values()]
G = nx.Graph()
def add_trunk(name, pts):
    for a, b in zip(pts, pts[1:]):
        seg = LineString([a, b]); on = [p for p in EXTRA + list(set(sum(TRUNKS.values(), []))) if seg.distance(Point(p)) < 0.6]
        on = sorted(set(on) | {a, b}, key=lambda p: seg.project(Point(p)))
        for p, q in zip(on, on[1:]):
            G.add_edge(p, q, w=math.dist(p, q), t=name)
for k, v in TRUNKS.items(): add_trunk(k, v)
def route(dev):
    p, wps, vert = DEV[dev]
    pts = [p] + wps
    return pts, sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) + vert
def along(a, b):
    path = nx.shortest_path(G, a, b, weight="w")
    return path, nx.path_weight(G, path, weight="w")
def pigtail(plug, n): return DROP_V + abs(pinx(plug, n) - D[0]) + abs(PLUG_Y - D[1]) + SLACK
def cut(mm): return int(math.ceil((mm * 1.1 + 100) / 50.0) * 50)
W = []   # (id, from, to, kind, gauge/colour, raw mm, path)
def wire_to_plug(dev, label, plug, n, kind):
    pts, l0 = route(dev); path, l1 = along(pts[-1], D); L = l0 + l1 + pigtail(plug, n)
    W.append((label, dev, "%s pin %d" % (plug, n), kind, L, pts + path[1:]))
def wire_to_hub(dev, label, hub, kind):
    pts, l0 = route(dev); path, l1 = along(pts[-1], HUBS[hub]); L = l0 + l1 + 50 + STUB[hub]
    W.append((label, dev, "hub " + hub, kind, L, pts + path[1:]))
def hub_to_plug(hub, label, plug, n, kind):
    path, l1 = along(HUBS[hub], D); L = l1 + pigtail(plug, n) + 50 + STUB[hub]
    W.append((label, "hub " + hub, "%s pin %d" % (plug, n), kind, L, path))
def hub_link(h1, h2, label, kind):
    path, l1 = along(HUBS[h1], HUBS[h2]); W.append((label, "hub " + h1, "hub " + h2, kind, l1 + 100 + STUB[h1] + STUB[h2], path))
R16, B16 = "red 16", "black 16"
# ---- coils
wire_to_plug("flipper L coil", "LF+", "L", 5, R16); wire_to_plug("flipper L coil", "LF-", "C", 2, B16)
wire_to_plug("flipper R coil", "RF+", "L", 6, R16); wire_to_plug("flipper R coil", "RF-", "C", 3, B16)
for dev, lab, pin in [("sling L coil", "SL", 4), ("sling R coil", "SR", 5), ("saucer coil", "SA", 9), ("release coil", "RL", 10)]:
    wire_to_hub(dev, lab + "+", "A", R16); wire_to_plug(dev, lab + "-", "C", pin, B16)
for dev, lab, pin in [("pop A coil+switch", "PA", 6), ("pop B coil+switch", "PB", 7), ("pop C coil+switch", "PC", 8)]:
    wire_to_hub(dev, lab + "+", "popA24", R16); wire_to_plug(dev, lab + "-", "C", pin, B16)
wire_to_hub("disc motor", "DM+", "A", R16); wire_to_plug("disc motor", "DM-", "L", 4, B16)
hub_link("A", "popA24", "A>pops", R16); hub_to_plug("A", "A feed", "C", 1, R16)
# ---- contact switches (S1): signal straight to the pin, ground to hub G
for dev, lab, pin in [("sling L switches", "swSL", 2), ("sling R switches", "swSR", 3), ("pop A coil+switch", "swPA", 4),
                      ("pop B coil+switch", "swPB", 5), ("pop C coil+switch", "swPC", 6), ("target C switch", "swC", 7), ("target Y switch", "swY", 8)]:
    wire_to_plug(dev, lab, "S1", pin, "blue")
    if dev.startswith("pop"): wire_to_hub(dev, lab + " gnd", "popG", "brown")
    else: wire_to_hub(dev, lab + " gnd", "G", "brown")
hub_link("G", "popG", "G>pops", "brown"); hub_to_plug("G", "G feed", "S1", 1, "brown")
# ---- IR sensors: signal to the pin, 3.3 V + ground to hubs
IRS = [("lane I IR", "irI", "S1", 9, "lane"), ("lane S IR", "irS", "S1", 10, "lane"), ("lane U IR", "irU", "S2", 3, "lane"),
       ("shooter IR", "irSH", "S2", 4, "tr"), ("saucer IR", "irSA", "S2", 5, ""), ("ramp IR", "irR", "S2", 6, ""),
       ("trough 1 IR", "irT1", "S2", 7, "tr"), ("trough 2 IR", "irT2", "S2", 8, "tr"), ("trough 3 IR", "irT3", "S2", 9, "tr")]
for dev, lab, plug, pin, grp in IRS:
    wire_to_plug(dev, lab, plug, pin, "blue")
    hp, hn = {"lane": ("laneP", "laneN"), "tr": ("trP", "trN"), "": ("P", "N")}[grp]
    wire_to_hub(dev, lab + " 3.3V", hp, "orange"); wire_to_hub(dev, lab + " gnd", hn, "brown")
hub_link("P", "laneP", "P>lanes", "orange"); hub_link("N", "laneN", "N>lanes", "brown")
hub_link("P", "trP", "P>trough", "orange"); hub_link("N", "trN", "N>trough", "brown")
hub_to_plug("P", "P feed", "S2", 1, "orange"); hub_to_plug("N", "N feed", "S2", 2, "brown")
# ---- spinner sensor (5 V part) + LED chain power/data
wire_to_plug("spinner sensor", "spin", "S2", 10, "blue")
wire_to_hub("spinner sensor", "spin +5", "V", "orange-white"); wire_to_hub("spinner sensor", "spin gnd", "K", "brown-white")
hub_to_plug("V", "V feed", "L", 1, "orange-white"); hub_to_plug("K", "K feed", "L", 3, "brown-white")
pickle.dump((W, TRUNKS, HUBS, D, ST, DEV), open("harness.pkl", "wb"))
tot = {}
for lab, a, b, kind, L, path in W:
    print("%-12s %-20s -> %-11s %-13s %5.0f mm  cut %d cm" % (lab, a, b, kind, L, cut(L) / 10))
    tot[kind] = tot.get(kind, 0) + cut(L)
print(len(W), "wires;", {k: "%.1f m" % (v / 1000) for k, v in tot.items()})

# ---- sling leaf jumpers (the 2 leaf switches per sling are wired in parallel)
for lab, a, b in (("SL jumper", (76, 197), (54, 270)), ("SR jumper", (303, 197), (325, 270))):
    L = (abs(a[0] - b[0]) + abs(a[1] - b[1])) * 1.3 + 40
    for s in ("sig", "gnd"):
        W.append(("%s %s" % (lab, s), lab.split()[0] + " bottom leaf", lab.split()[0] + " top leaf", "blue" if s == "sig" else "brown", L, [a, b]))
# ---- tie mounts: every <= 120 mm along each trunk, at every corner, at each local hub, 1 per long branch
import numpy as np
TIES = set()
for k, pts in ((k, TRUNKS[k]) for k in TIE_TRUNKS):
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.dist(a, b) / 120.0)))
        for i in range(n + 1):
            t = i / n; TIES.add((round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t)))
for d, (p, wps, v) in DEV.items():
    pts = [p] + wps
    if sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) > 60: TIES.add((round(wps[0][0]), round(wps[0][1])) if len(wps) > 1 else (round((p[0] + wps[-1][0]) / 2), round((p[1] + wps[-1][1]) / 2)))
TIES.add((250, 415))
# merge mounts closer than 35 mm
from shapely.geometry import box as _box
_obs = pickle.load(open("obs.pkl", "rb"))
def _ok(t): return 11 <= t[1] <= 751 and 21 <= t[0] <= 377 and not (t[0] > 330 and t[1] < 90) and not any(_box(t[0] - 11, t[1] - 11, t[0] + 11, t[1] + 11).intersects(h) for n, h, z in _obs)
def _nudge(t):
    if _ok(t): return t
    for d in (12, -12, 20, -20, 30, -30):
        for c in ((t[0], t[1] + d), (t[0] + d, t[1])):
            if any(LineString(p).distance(Point(c)) < 0.6 for p in TRUNKS.values()) and _ok(c): return c
    return t
TIES -= {(96, 12), (282, 12), (377, 20)}
TIES |= {(60, 12), (310, 12)}
TIES = {_nudge(t) for t in TIES}
TIES = {t for t in TIES if _ok(t)}
T2 = []
for t in sorted(TIES):
    if all(math.dist(t, u) > 35 for u in T2): T2.append(t)
T2 = [t for t in T2 if not (230 <= t[0] <= 250 and 455 <= t[1] <= 480)]
if (262, 460) not in T2: T2.append((262, 460))
HUBPOS = {"A": (268, 345), "A2": (268, 345), "G": (300, 345), "G2": (300, 345), "P": (268, 298), "N": (300, 298), "V": (326, 345), "K": (326, 298),
          "popA24": (85, 470), "popG": (85, 470), "laneP": (256, 700), "laneN": (256, 700), "trP": (360, 125), "trN": (360, 125)}
HUBMOUNTS = sorted(set(HUBPOS.values()))
pickle.dump((W, TRUNKS, HUBS, D, ST, DEV, T2, HUBMOUNTS, HUBPOS), open("harness.pkl", "wb"))
print("tie mounts on trunks/branches:", len(T2), " hub mounts:", len(HUBMOUNTS), " wires:", len(W))
