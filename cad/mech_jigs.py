# Printed drill guides for the mechanism holes. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\mech_jigs.py").read())
# Each jig is a plate with a raised guide boss over every hole in one group from cad/holes.py (the same list the paper
# template draws). How to use one:
#   1. Tape the paper template down.
#   2. Set the jig on it so the blue circles show through the jig's guide holes.
#   3. Clamp it and drill through the guides. The guides keep the bit straight and every hole in the right place
#      relative to the others, which matters most where moving parts must line up (pop bumper rods, sling slot).
#   jig_pop        one jig for all three pop bumpers (8 light, 2 x 5 rods, 11 stem, 2 x 3.5 M3 body screws at +-8)
#   jig_sling_*    slot corners (drill 3/8", then jigsaw between them), 3 body screw pilots (1/16"), 2 x 1/2" leaf switch blade holes
#   jig_spinner    4 wall screws + the hall sensor wire hole
# (jig_rollover is gone since 2026-10-23: the rollovers are IR cups in plain 5/8" holes.)
# Big single holes (saucer 32, disc 62, trough pocket 1", inserts 3/4", IR cups 5/8") just need a Forstner bit or hole saw on the
# template's centre mark. Walls, posts and the apron are their own guides: set the part on its outline and drill
# 2.5 mm down through its pilot holes, then open each hole to 3.5 mm.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
import sys
sys.path.insert(0, r"C:\source\pinball\cad")
import importlib
if "geom_rules" in sys.modules: importlib.reload(sys.modules["geom_rules"])    # Fusion keeps modules between runs
import holes as HL
importlib.reload(HL)

PLATE_T, BOSS_H, BOSS_WALL, MARGIN = 3.0, 10.0, 3.0, 8.0

def jig(hs, origin, extra=None):
    """hs: list of (x, y, d) relative to origin. Builds plate + bosses + through holes."""
    xs = [h[0] for h in hs]; ys = [h[1] for h in hs]; r = max(h[2] for h in hs) / 2 + BOSS_WALL
    b = rect(min(xs) - r - MARGIN, max(xs) + r + MARGIN, min(ys) - r - MARGIN, max(ys) + r + MARGIN, 0, PLATE_T)
    for x, y, d in hs: u(b, zcyl(d + 2 * BOSS_WALL, PLATE_T - 0.01, PLATE_T + BOSS_H, x, y))
    for x, y, d in hs: cut(b, zcyl(d + 0.3, -1, PLATE_T + BOSS_H + 1, x, y))
    # light-weighting windows between bosses would complicate small jigs; keep them solid
    return b

def rel(group_holes, origin):
    return [(h["c"][0] - origin[0], h["c"][1] - origin[1], h["d"]) for h in group_holes if h["kind"] == "round"]

def build():
    app, des, root = new_doc()
    H = HL.holes()
    out = {}
    # pop: holes around the first bumper
    c = LAY["pop_bumpers"]["centers"][0]
    pop = [h for h in H if h["group"] == "pop" and math.dist(h["c"], c) < 30]
    out["jig_pop"] = jig(rel(pop, c), c)
    # slings
    for side in ("left", "right"):
        sl = LAY["slingshots"][side]; T, C = sl["top"], sl["corner"]
        mid = ((T[0] + C[0]) / 2, (T[1] + C[1]) / 2)
        hs = [h for h in H if h["group"] == "sling" and math.dist(h["c"], mid) < 90]
        pts = rel(hs, mid)
        for h in hs:
            if h["kind"] == "slot":       # 3/8" holes at the slot's 4 corners (jigsaw blade starts)
                # Each hole's edge passes through its corner (dog-bone), so the corners come out square for the finger;
                # the hole pokes ~1.4 mm past the slot's sides, hidden under the sling body.
                d = h["dir"]; n = (-d[1], d[0]); CD = 9.53; ins = CD / 2 / math.sqrt(2)
                for a in (-1, 1):
                    for bb in (-1, 1):
                        x = h["c"][0] + d[0] * a * (h["len"] / 2 - ins) + n[0] * bb * (h["w"] / 2 - ins)
                        y = h["c"][1] + d[1] * a * (h["len"] / 2 - ins) + n[1] * bb * (h["w"] / 2 - ins)
                        pts.append((x - mid[0], y - mid[1], CD))
        out["jig_sling_" + side] = jig(pts, mid)
    # spinner
    sp = LAY["spinner"]; o = ((sp["lane_walls_x"][0] + sp["lane_walls_x"][1]) / 2, sp["axle_y"])
    out["jig_spinner"] = jig(rel([h for h in H if h["group"] == "spinner"], o), o)
    for n, b in out.items():
        show(root, b, n); export(des, b, n + ".stl"); print(n, size(b))
    app.activeViewport.fit()

build()
