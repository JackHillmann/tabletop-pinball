# Leapfrog drill jigs for the playfield top (2026-10-31). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\chain_jigs.py").read())
# The plan (which jig drills which hole, and what locates it) is cad/chain_plan.py; this file only builds the parts.
# Each jig: a guide TUBE over every hole it drills (round, 10 mm tall, bore = bit + 0.3), joined by flat struts, with a
# FENCE that hooks a board edge. Locating tubes are a different shape so they can't be confused with drill guides:
#   SQUARE  = PEG: drop the shank of the bit that drilled the hole below through it (slotted along the fence)
#   DIAMOND = CHECK: the same bit must fall freely into the hole below; if it doesn't, the jig is off: stop
# Exported top-down (struts + tube tops on the bed, fences up): no supports.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
import sys
sys.path.insert(0, r"C:\source\pinball\cad")
import importlib
for _m in ("geom_rules", "holes", "chain_plan"):
    if _m in sys.modules: importlib.reload(sys.modules[_m])     # Fusion keeps modules between runs
import chain_plan as CP

TUBE_H, STRUT_Z0, STRUT_W, WALL = 10.0, 5.0, 8.0, 3.0
FENCE_T, FENCE_D, RAIL_W = 4.0, 10.0, 10.0
PEG_SLOT = 1.5            # peg guide is a slot +-1.5 mm along the fence

def tube(x, y, d, shape="round"):
    gd = CP.guide_d(d); od = gd + 2 * WALL
    if shape == "round": return zcyl(od, 0, TUBE_H, x, y)
    s = od + 3.0
    b = rect(x - s / 2, x + s / 2, y - s / 2, y + s / 2, 0, TUBE_H)
    return rotz(b, 45, (x, y)) if shape == "diamond" else b

def bore(x, y, d, slot=None):
    gd = CP.guide_d(d)
    b = zcyl(gd, -1, TUBE_H + 1, x, y)
    if gd <= 2.5:   # lead-in so a tiny bit finds the guide
        u(b, tbm.createCylinderOrCone(P(x, y, TUBE_H - 1.5), MM(gd / 2), P(x, y, TUBE_H + 0.01), MM(2.5)))
    if slot:
        dx, dy = slot
        for s in (-1, 1): u(b, zcyl(gd, -1, TUBE_H + 1, x + dx * PEG_SLOT * s, y + dy * PEG_SLOT * s))
        u(b, obox((x, y), (dx, dy), 2 * PEG_SLOT, gd, -1, TUBE_H + 1))
    return b

def bar(a, b, w=STRUT_W):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return obox(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] - a[0], b[1] - a[1]), L + w, w, STRUT_Z0, TUBE_H)

def struts(nodes):
    """Minimum spanning tree over the tubes, plus each tube's second-nearest neighbour (triangles = stiffer)."""
    n = len(nodes); edges = set()
    inn = {0}
    while len(inn) < n:
        i, j = min(((i, j) for i in inn for j in range(n) if j not in inn), key=lambda e: math.dist(nodes[e[0]], nodes[e[1]]))
        edges.add((min(i, j), max(i, j))); inn.add(j)
    for i in range(n):
        near = sorted((j for j in range(n) if j != i), key=lambda j: math.dist(nodes[i], nodes[j]))[:2]
        for j in near: edges.add((min(i, j), max(i, j)))
    return [bar(nodes[i], nodes[j]) for i, j in edges]

TILT_LEN = 14.0          # a 45 deg guide tube stays under the jig's top face (z <= TUBE_H), so it still prints flat

def tilted(x, y, d, ax):
    """Guide tube for a hole drilled at an angle: ax = the drill's direction going IN (unit, z < 0)."""
    gd = CP.guide_d(d); top = (x - ax[0] * TILT_LEN, y - ax[1] * TILT_LEN, -ax[2] * TILT_LEN)
    t = cyl((x + ax[0] * 2, y + ax[1] * 2, ax[2] * 2), top, gd + 2 * WALL)
    t = tbm.copy(t); tbm.booleanOperation(t, rect(x - 40, x + 40, y - 40, y + 40, 0, TUBE_H), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    b = cyl((x + ax[0] * 10, y + ax[1] * 10, ax[2] * 10), (x - ax[0] * 40, y - ax[1] * 40, -ax[2] * 40), gd)
    return t, b

def make(j):
    fx0, fx1, fy0, fy1 = CP.footprint(j)
    tilt = {h["c"]: h["tilt"] for h in CP.HL.holes() if "tilt" in h}
    pts = [(x, y, d, "round", None) for x, y, d, _ in j["drills"] if (x, y) not in tilt]
    angled = [(x, y, d, tilt[(x, y)]) for x, y, d, _ in j["drills"] if (x, y) in tilt]
    for kind, x, y, d, _ in j["locs"]:
        slot = None
        if kind == "peg":
            slot = (0, 1) if "front" in j["fences"] else (1, 0)    # front fence fixes y -> peg fixes x; side fence fixes x -> peg fixes y
        pts.append((x, y, d, "square" if kind == "peg" else "diamond", slot))
    body = None
    for x, y, d, shape, _ in pts:
        t = tube(x, y, d, shape); body = t if body is None else u(body, t)
    tbores = []
    for x, y, d, ax in angled:
        t, b = tilted(x, y, d, ax); body = t if body is None else u(body, t); tbores.append(b)
    nodes = [(p[0], p[1]) for p in pts] + [(a[0], a[1]) for a in angled]
    for s in struts(nodes): u(body, s)
    # fences: a lip down past the board edge + a flat rail along it; the 2 nearest tubes brace to the rail
    for f in j["fences"]:
        if f in ("left", "right"):
            xe = 0.0 if f == "left" else CP.BOARD_W; sgn = -1 if f == "left" else 1
            u(body, rect(min(xe, xe + sgn * FENCE_T), max(xe, xe + sgn * FENCE_T), fy0, fy1, -FENCE_D, TUBE_H))
            u(body, rect(min(xe, xe - sgn * RAIL_W), max(xe, xe - sgn * RAIL_W), fy0, fy1, STRUT_Z0, TUBE_H))
            for x, y in sorted(nodes, key=lambda p: abs(p[0] - xe))[:3]: u(body, bar((x, y), (xe - sgn * RAIL_W / 2, y)))
        else:
            u(body, rect(fx0, fx1, -FENCE_T, 0, -FENCE_D, TUBE_H))
            u(body, rect(fx0, fx1, 0, RAIL_W, STRUT_Z0, TUBE_H))
            for x, y in sorted(nodes, key=lambda p: p[1])[:3]: u(body, bar((x, y), (x, RAIL_W / 2)))
    for x, y, d, shape, slot in pts: cut(body, bore(x, y, d, slot))
    for b in tbores: cut(body, b)
    return body

def build():
    app, des, root = new_doc()
    show(root, rect(0, CP.BOARD_W, 0, 760.6, -PLY_T, 0), "Playfield (ref)")
    for j in CP.plan():
        b = make(j)
        show(root, b, "jig_" + j["name"])
        export(des, b, "jig_top_%s.stl" % j["name"], FLIP)
        print(j["name"], size(b), "holes", len(j["drills"]))
    app.activeViewport.fit()

build()
