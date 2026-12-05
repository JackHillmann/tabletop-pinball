# Printed drill jigs for every screw that goes UP into the playfield underside (and the plunger housing on the front
# panel). Run inside Fusion 360, after cad/drill_audit.py (which writes the pilot positions from the parts' own CAD):
#   exec(open(r"C:\source\pinball\cad\under_jigs.py", encoding="utf-8").read())
#
# Why: those screws are blind (they never come through the top), so the paper template can't show them. Until
# 2026-10-29 their spots were set by eye (e.g. "point the saucer slot with a straightedge"). Each jig here:
#   * PEGS that drop into 2-3 holes already drilled from the TOP (template + top jigs), sized so it only fits ONE way
#     (different peg sizes, or a third peg that has no partner when the jig is turned round);
#   * GUIDE holes for a 3/32" bit at every pilot, 10 mm long (the plate's thickness) so the bit goes in straight.
#     Tape flag on the bit at 3/4" from the tip = 9 mm into the wood (3/8"), never through the 18.3 mm board;
#   * a flat face that lies on the underside; pegs up. Prints exactly as exported (pegs up, no supports).
# Use each one after that mechanism's top holes are drilled and before any of its parts go on (it needs the bare
# underside around them). docs/drilling.md lists every hole in the machine and what locates it.
#
#   jig_under_saucer      pegs: 1-3/8" saucer hole + 3/4" saucer light insert. 2 cup flange + 3 kicker bracket pilots
#   jig_under_pop         pegs: 2 rod holes + switch stem hole. 2 coil bracket + 2 switch plate pilots. Used 3 times
#   jig_under_sling_L/R   pegs: 2 x 1/2" switch blade holes + a key in the kicker slot. 3 bracket + 4 switch mount pilots
#   jig_under_disc        pegs: 2-1/2" disc hole + 3/4" insert. 2 motor mount pilots
#   jig_under_lanes       pegs: 3 lane IR cup holes + the post screw hole at (110, 650). 3 IR board pilots (#4)
#   jig_under_trough      pegs: trough pocket + shooter IR cup + 1/4" trough wire hole. 2 release coil bracket pilots
#                         + a slot to pencil both edges and the end of the shooter IR lead groove
#   jig_plunger_housing   front panel OUTSIDE: peg in the 1/2" plunger hole, fence round the right side panel's face.
#                         2 housing pilots straight above/below the hole
# Flipper brackets already have placement_template_left/right (flipper_v2.py): not here.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
import sys
sys.path.insert(0, r"C:\source\pinball\cad")
import importlib
if "geom_rules" in sys.modules: importlib.reload(sys.modules["geom_rules"])
import holes as HL
importlib.reload(HL)

PILOTS = json.load(open(r"C:\source\pinball\cad\drill_audit_result.json", encoding="utf-8"))
JT = 10.0                    # plate = guide length
BAR_W = 12.0
GUIDE = 2.38 + 0.35          # 3/32" bit (printed holes come out a little small)
PEG_CLR, PEG_H, PEG_CH = 0.4, 8.0, 1.0
IR_BOARD_HOLE = 19.9         # lane IR module: its screw hole is 19.9 mm +y of the cup centre (NOTES 2026-10-27)
Z0, Z1 = UNDER - JT, UNDER   # plate; pegs go up from Z1 into the board

def bar(a, b, w=BAR_W):
    L = math.dist(a, b)
    if L < 0.1: return None
    return obox(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] - a[0], b[1] - a[1]), L, w, Z0, Z1)

def peg(x, y, hole_d):
    d = hole_d - PEG_CLR
    p = zcyl(d, Z1 - 0.01, Z1 + PEG_H - PEG_CH, x, y)
    u(p, zcyl(d, Z1 + PEG_H - PEG_CH - 0.01, Z1 + PEG_H, x, y, d1=d - 2 * PEG_CH))     # chamfered tip
    if d > 24: cut(p, zcyl(d - 6, Z1 + 1.5, Z1 + PEG_H + 1, x, y))                     # big pegs: a ring
    return p

def rect_peg(c, dvec, L, W):
    return obox(c, dvec, L, W, Z1 - 0.01, Z1 + PEG_H)

def jig(pegs, guides, extra_pads=(), slots=(), key=None):
    """pegs: [(x, y, hole_d)]; guides: [(x, y)]; extra_pads: [(x, y, d)] plate discs; slots: [(a, b, w)] cut through."""
    nodes = [(p[0], p[1]) for p in pegs] + list(guides) + [(e[0], e[1]) for e in extra_pads]
    # minimum spanning tree of bars between all features
    inT, edges = {0}, []
    while len(inT) < len(nodes):
        best = min(((math.dist(nodes[i], nodes[j]), i, j) for i in inT for j in range(len(nodes)) if j not in inT))
        edges.append((best[1], best[2])); inT.add(best[2])
    b = None
    def add(x):
        nonlocal b
        if x is None: return
        b = x if b is None else u(b, x)
    for i, j in edges: add(bar(nodes[i], nodes[j]))
    if len(pegs) >= 2: add(bar(pegs[0][:2], pegs[1][:2]))
    for x, y, d in pegs: add(zcyl(d + 8, Z0, Z1, x, y))
    for x, y in guides: add(zcyl(11, Z0, Z1, x, y))
    for x, y, d in extra_pads: add(zcyl(d, Z0, Z1, x, y))
    for x, y, d in pegs: u(b, peg(x, y, d))
    if key: u(b, key)
    for x, y in guides: cut(b, zcyl(GUIDE, Z0 - 1, Z1 + PEG_H + 1, x, y))
    for (a, c, w) in slots:
        cut(b, obox(((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), (c[0] - a[0], c[1] - a[1]), math.dist(a, c), w, Z0 - 1, Z1 + 1))
    return b

def pilots(*names): return [(p[0], p[1]) for n in names for p in PILOTS[n] if abs(p[2] - 4.0) > 0.05]   # 4.0 = M3 insert hole, not a pilot

def find(what_start, near, maxd=40):
    best = min((h for h in HL.holes() if h["kind"] == "round" and h["what"].startswith(what_start)), key=lambda h: math.dist(h["c"], near))
    if math.dist(best["c"], near) > maxd: raise RuntimeError("no %s near %s" % (what_start, near))
    return best

def build():
    app, des, root = new_doc()
    out = {}
    # ---- saucer ----
    sc = LAY["saucer"]["c"]
    s_hole, s_ins = find('1-3/8"', sc), find('3/4" insert', (sc[0], sc[1] - 32))
    out["jig_under_saucer"] = jig([(*s_hole["c"], s_hole["d"]), (*s_ins["c"], s_ins["d"])], pilots("saucer_cup", "saucer_bracket"))
    # ---- pop (built at bumper A, the same jig fits B and C) ----
    pc = LAY["pop_bumpers"]["centers"][0]
    rods = [h for h in HL.holes() if h["what"] == "pop rod 5" and math.dist(h["c"], pc) < 30]
    stem = find("pop switch stem", (pc[0], pc[1] + 20), 5)
    pegs = [(*r["c"], r["d"]) for r in rods] + [(*stem["c"], stem["d"])]
    out["jig_under_pop"] = jig(pegs, pilots("pop_bracket_A", "pop_contact_top_A"))
    # check: the 3 bumpers have the same pilots relative to their centres
    for k, c in enumerate(LAY["pop_bumpers"]["centers"]):
        rel = sorted((round(x - c[0], 1), round(y - c[1], 1)) for x, y in pilots("pop_bracket_" + "ABC"[k], "pop_contact_top_" + "ABC"[k]))
        if k == 0: rel0 = rel
        elif rel != rel0: raise RuntimeError("pop %s pilots differ from A: %s vs %s" % ("ABC"[k], rel, rel0))
    # ---- slings ----
    for side in ("left", "right"):
        sl = LAY["slingshots"][side]; T, C = sl["top"], sl["corner"]
        mid = ((T[0] + C[0]) / 2, (T[1] + C[1]) / 2)
        blades = [h for h in HL.holes() if "sling switch blade" in h["what"] and math.dist(h["c"], mid) < 90]
        slot = [h for h in HL.holes() if h["kind"] == "slot" and h["group"] == "sling" and math.dist(h["c"], mid) < 90][0]
        # key: 2 mm smaller than the jigsawed slot all round; it is off the blade-hole line, so turned round it can't go in
        key = rect_peg(slot["c"], slot["dir"], slot["len"] - 4, slot["w"] - 4)
        g = pilots("sling_bracket_" + side, "sling_leaf_mount_%s_0" % side, "sling_leaf_mount_%s_1" % side)
        out["jig_under_sling_" + side[0].upper()] = jig([(*h["c"], h["d"]) for h in blades], g, extra_pads=[(*slot["c"], max(slot["len"], slot["w"]) + 6)], key=key)
    # ---- disc ----
    dc = LAY["cyclone_disc"]["c"]
    d_hole = find('2-1/2"', dc, 1)
    d_ins = min((h for h in HL.holes() if h["what"] == '3/4" insert'), key=lambda h: math.dist(h["c"], dc))
    out["jig_under_disc"] = jig([(*d_hole["c"], d_hole["d"]), (*d_ins["c"], d_ins["d"])], pilots("disc_motor_mount"))
    # ---- lane IR boards ----
    cups = [find('5/8" IR cup ' + n, LAY["ir_spots"][n], 1) for n in ("lane I", "lane S", "lane U")]
    # 4th peg: the post screw hole at (110, 650). The 3 cups are in a symmetric row; turned 180 deg this peg would need a
    # hole at (230, 700), which doesn't exist, so the jig only fits one way. (Until 2026-11-08 it was the lane S light
    # insert at (170, 632); those lights moved to the centre row.)
    key_hole = find("post screw", (110, 650), 1)
    out["jig_under_lanes"] = jig([(*h["c"], h["d"]) for h in cups] + [(*key_hole["c"], key_hole["d"])],
                                 [(h["c"][0], h["c"][1] + IR_BOARD_HOLE) for h in cups])
    # ---- trough: release bracket + shooter lead groove ----
    pk = find("trough pocket", LAY["ball_trough"]["pocket"], 1)
    sh = find('5/8" IR cup shooter', LAY["ir_spots"]["shooter"], 1)
    tw = find('1/2" trough sensor', (322, 10), 5)
    (ga, gb, gw, gdep, _), = HL.underside_grooves()
    g_end = (ga[0] - (sh["d"] / 2 + 1.0), ga[1])                    # stop the slot 1 mm short of the cup hole's edge
    out["jig_under_trough"] = jig([(*pk["c"], pk["d"]), (*sh["c"], sh["d"]), (*tw["c"], tw["d"])], pilots("ball_release_bracket"),
                                  extra_pads=[((gb[0] + g_end[0]) / 2, gb[1], 20)], slots=[(gb, g_end, gw)])
    # pads round the groove slot: a bar along it on both sides
    gs = out["jig_under_trough"]
    for s in (-1, 1):
        u(gs, obox(((gb[0] + g_end[0]) / 2, gb[1] + s * (gw / 2 + 4)), (1, 0), abs(g_end[0] - gb[0]) + 8, 8, Z0, Z1))
    cut(gs, obox(((gb[0] + g_end[0]) / 2, gb[1]), (1, 0), abs(g_end[0] - gb[0]), gw, Z0 - 1, Z1 + 1))
    # ---- plunger housing: in the front panel's frame (x = player's right, y up, hole at the origin, outer face z = 0;
    # the jig lies on the outer face at z 0..JT, peg goes into the hole toward -z) ----
    PR = 32.6                                                   # hole centre -> outside corner (plunger.py PLATE_R note)
    # 2026-11-30: 4 screws (plunger.py SCREWS) for the 30 mm tube housing
    pj = rect(-32, PR, -32, 32, 0, JT)
    u(pj, rect(PR - 0.01, PR + 5, -32, 32, -14, JT))           # fence over the right side panel's outer face
    u(pj, zcyl(12.7 - PEG_CLR, -PEG_H, 0.01))
    for x, y in [(0.0, 24.0), (0.0, -24.0), (-22.0, 11.0), (-22.0, -11.0)]: cut(pj, zcyl(GUIDE, -1, JT + 1, x, y))
    mf = adsk.core.Matrix3D.create(); mf.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0))   # print: outer-face side up
    out["jig_plunger_housing"] = xf(pj, mf)

    for n, b in out.items():
        if b.lumps.count != 1: raise RuntimeError("%s: %d lumps" % (n, b.lumps.count))
        bb = b.boundingBox
        if (bb.maxPoint.x - bb.minPoint.x) * 10 > 250 or (bb.maxPoint.y - bb.minPoint.y) * 10 > 250: raise RuntimeError(n + " too big for the bed")
        show(root, b, n); export(des, b, n + ".stl"); print(n, size(b))
    app.activeViewport.fit()
    return out

build()
