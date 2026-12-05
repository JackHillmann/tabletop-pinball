"""Leapfrog drill jigs for the whole playfield top (2026-10-31): the plan. Plain Python (no Fusion), used by chain_jigs.py.
    python cad/chain_plan.py      prints every jig: what it drills, what locates it, its print size

Replaces the 24 x 36 paper drill template (the user didn't want a print-shop sheet). The board is split into 10 jigs in
2 columns (L = left, R = right) and 5 rows. Each jig is a frame of guide tubes, one per hole, and is LOCATED by:
  * a FENCE that hooks a board edge (left edge for the L column, right edge for the R column, the front edge on row 1),
  * plus ONE PEG: the shank of the same bit that drilled a hole with an EARLIER jig, dropped through this jig's peg
    guide into that hole. Where a fence already fixes one direction, the peg guide is a short slot along the fence, so
    peg and fence never fight.
  * L1 needs no peg: it hooks the front-left corner (both edges).
  * R1 hooks the front edge and pegs into a rail screw hole L1 drilled, so the right flipper is placed from the left
    flipper's jig, not from the board's measured width.
  * A CHECK hole (where there is one): a second earlier hole under this jig. Drop the same bit through it; it must fall
    in freely. If it doesn't, stop: the jig is off.
Board edges: x = 0 left, y = 0 front (as the paper template was lined up), right edge at the AS-CUT width 404.8.
Drill order is L1, R1, L2, R2, ... R5: each jig only needs holes from jigs before it.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import holes as HL

BOARD_W = 404.8          # as-cut playfield width (NOTES.md 'CABINET AS-CUT'); the R fences hook this edge
BED = 250.0              # P1S bed is 256: keep every jig inside 250

# name, region (x0, x1, y0, y1) of holes it DRILLS (first match wins, in order), fences, peg hole, check hole.
# Peg / check holes are given by position and must have been drilled by an earlier jig.
JIGS = [
    ("L1", (0, 215, 0, 165),   ("left", "front"), None,            None),
    ("R1", (0, 410, 0, 165),   ("front",),        (204.8, 33.4),   None),
    ("L2", (0, 215, 165, 310), ("left",),         (49.0, 156.9),   (90.5, 133.4)),
    ("R2", (0, 410, 165, 310), ("right",),        (328.2, 156.9),  (287.2, 133.4)),
    ("L3", (0, 215, 310, 490), ("left",),         (29.0, 290.0),   (29.0, 262.5)),
    ("R3", (0, 410, 310, 440), ("right",),        (348.0, 290.0),  (348.0, 262.5)),   # stops at 440: all 4 spinner screws go in R4 together
    # 2026-11-08: L3/L4 split 480 -> 490 so both C-target clamp pilots (474, 484.8) come from ONE jig
    ("L4", (0, 215, 490, 620), ("left",),         (203.0, 455.0),  None),
    ("R4", (0, 410, 440, 620), ("right",),        (377.5, 419.0),  (377.5, 379.0)),
    ("L5", (0, 245, 620, 770), ("left",),         (156.0, 592.0),  (71.0, 582.0)),
    ("R5", (0, 410, 620, 770), ("right",),        (297.0, 550.0),  (250.0, 550.0)),
]

SAW_PILOT = 6.35          # hole-saw holes (saucer 1-3/8", disc 2-1/2"): the jig guides the saw's 1/4" pilot bit only
SLOT_CORNER = 9.53        # sling kicker slot: 3/8" holes at its 4 corners, then jigsaw between them (as mech_jigs.py)

def guide_d(d):
    """Guide tube bore for a bit of diameter d (prints a touch small; same allowances as the older jigs)."""
    if d <= 2.0: return 2.0
    if d >= 15.0: return d + 0.4
    return d + 0.3

def expand(h):
    """A hole from holes.py -> the drill points a jig guides: [(x, y, bit_d, label)]."""
    x, y = h["c"]
    if h["kind"] == "slot":
        d = h["dir"]; n = (-d[1], d[0]); ins = SLOT_CORNER / 2 / math.sqrt(2); out = []
        for a in (-1, 1):
            for b in (-1, 1):
                out.append((x + d[0] * a * (h["len"] / 2 - ins) + n[0] * b * (h["w"] / 2 - ins),
                            y + d[1] * a * (h["len"] / 2 - ins) + n[1] * b * (h["w"] / 2 - ins), SLOT_CORNER, '3/8" slot corner'))
        return out
    if h["d"] > 30: return [(x, y, SAW_PILOT, h["what"] + " (hole-saw pilot)")]
    return [(x, y, h["d"], h["what"])]

def find(H, p):
    best = min(H, key=lambda h: math.dist(h["c"], p))
    assert math.dist(best["c"], p) < 0.2, "no hole at %s" % (p,)
    return best

def plan():
    H = HL.holes()
    owner = {}
    for i, h in enumerate(H):
        for name, (x0, x1, y0, y1), *_ in JIGS:
            if x0 <= h["c"][0] < x1 and y0 <= h["c"][1] < y1:
                if name.startswith("L") and h["c"][0] >= x1: continue
                owner[i] = name; break
    # an R jig's region starts where its row's L jig stops
    for i, h in enumerate(H):
        if i not in owner: raise SystemExit("unassigned hole %s" % (h,))
    out = []
    done = set()
    for name, reg, fences, peg, check in JIGS:
        drills = [p for i, h in enumerate(H) if owner[i] == name for p in expand(h)]
        locs = []
        for kind, p in (("peg", peg), ("check", check)):
            if p is None: continue
            h = find(H, p)
            assert owner[H.index(h)] in done, "%s %s of %s is drilled by %s, not earlier" % (kind, p, name, owner[H.index(h)])
            assert h["kind"] == "round" and h["d"] >= 3.0, "%s %s: needs a twist-bit hole >= 1/8" % (kind, p)
            locs.append((kind, h["c"][0], h["c"][1], h["d"], h["what"]))
        out.append({"name": name, "fences": fences, "drills": drills, "locs": locs})
        done.add(name)
    return out

def footprint(j, wall=3.0, fence_t=4.0):
    pts = [(x, y, guide_d(d) / 2 + wall) for x, y, d, _ in j["drills"]] + [(x, y, guide_d(d) / 2 + wall + 1.5) for _, x, y, d, _ in j["locs"]]
    x0 = min(x - r for x, y, r in pts); x1 = max(x + r for x, y, r in pts)
    y0 = min(y - r for x, y, r in pts); y1 = max(y + r for x, y, r in pts)
    if "left" in j["fences"]: x0 = -fence_t
    if "right" in j["fences"]: x1 = BOARD_W + fence_t
    if "front" in j["fences"]: y0 = -fence_t
    return x0, x1, y0, y1

if __name__ == "__main__":
    P = plan(); total = 0
    for j in P:
        x0, x1, y0, y1 = footprint(j)
        total += len(j["drills"])
        ok = "OK" if max(x1 - x0, y1 - y0) <= BED else "TOO BIG"
        print("%s  %3d holes  %5.0f x %3.0f mm %s  fences %s" % (j["name"], len(j["drills"]), x1 - x0, y1 - y0, ok, "+".join(j["fences"])))
        for kind, x, y, d, w in j["locs"]: print("      %-5s (%5.1f, %5.1f) %s" % (kind, x, y, w))
    print("drill points:", total)
