# Cabinet trim: corner protectors and side rails, printed in gold PETG. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\cabinet_trim.py").read())
#
# CORNER PROTECTORS: an L-angle over each outside vertical corner. They hide the plywood end grain where a side meets
#   the front/back panel. Rounded outer corner, countersunk holes for #4 x 1/2" flat-head screws.
#     corner_front  x2 (front corner, from the table up to just under the side rail: 187 mm)
#     corner_back   x4 (the back corner is too tall for one print, so two 137 mm pieces stack per corner)
# SIDE RAILS: a cap over the top edge of each side panel. It covers the plywood edge, and its inward lip hangs over
#   the clear acrylic top and holds it down, like a real pinball side rail. The acrylic slides in from the front under
#   the lips, and the lockdown bar traps it. This needs the glass rails (G) set PARALLEL to the top of the sides with
#   the acrylic's top 1/16" below the side's top edge.
#     side_rail_1..4 x2 each (4 pieces per side, butt-joined). Every piece is mirror-symmetric, so one set of files
#     serves both sides.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())   # as-built cabinet numbers

PLY = CAB_T                 # 23/32" birch (was drawn for 3/4" until 2026-10-23)
T = 2.6                     # trim thickness
LEG = 24.0                  # corner leg: covers the 19 mm edge + 5 mm
R_OUT = 4.0
CS_D, CS_HEAD = 3.2, 6.5    # #4 flat head
FRONT_H = CAB_T + CAB_HF    # table to the top of the side at the front (the sides stand on the bottom panel)
BACK_H = CAB_T + CAB_HB
SIDE_LEN = SIDE_TOP_LEN     # sloped top edge of the side panel (as cut: 31-3/8" sides)
RAIL_SEGS = 4
RAIL_OUT = 22.0             # outer leg down the outside face of the side
RAIL_LIP = 9.0              # lip over the acrylic
CLR = 0.4
CORNER_GAP = 5.0           # back corner trim stops this far under the side rail

def countersink(b, p0, p1):
    """Countersunk screw hole from p0 (outer face) going in toward p1."""
    cut(b, cyl(p0, p1, CS_D))
    d = [p1[i] - p0[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]
    cut(b, cyl([p0[i] - d[i] * 0.01 for i in range(3)], [p0[i] + d[i] * 1.8 for i in range(3)], CS_HEAD, CS_D))

def corner(h, holes=3):
    """L in the XY plane, extruded along Z (print standing). Inner faces on x = 0 and y = 0."""
    a = rect(-T, LEG, -T, 0, 0, h)
    u(a, rect(-T, 0, -T, LEG, 0, h))
    # round the outside corner
    cut(a, rect(-T - 1, -T + R_OUT, -T - 1, -T + R_OUT, -1, h + 1))
    u(a, zcyl(2 * R_OUT, 0, h, -T + R_OUT, -T + R_OUT))
    cut(a, rect(0, LEG + 1, 0, LEG + 1, -1, h + 1))                          # keep it an L (trim the fill-in)
    for k in range(holes):
        z = h * (k + 0.5) / holes
        countersink(a, (LEG - 9, -T, z), (LEG - 9, 1, z))
        countersink(a, (-T, LEG - 9, z), (1, LEG - 9, z))
    # soften the top and bottom ends a little
    return a

def side_rail(length):
    """Built along X. Profile in YZ (z = 0 is the top of the side panel, y = 0 its inside face):
    a top plate from y = -RAIL_LIP (the lip over the acrylic) to the outer face, plus an outer leg down the outside."""
    yo = PLY + CLR                                          # inner face of the outer leg
    top = rect(0, length, -RAIL_LIP, yo + T, 0, T)
    u(top, rect(0, length, yo, yo + T, -RAIL_OUT, 0.01))
    cut(top, rect(-1, length + 1, -RAIL_LIP - 1, -RAIL_LIP + 1.2, 1.4, T + 1))   # small chamfer on the lip edge
    for k in range(2):                                      # 2 screws through the outer leg into the side
        x = length * (k + 0.5) / 2
        countersink(top, (x, yo + T, -RAIL_OUT / 2), (x, yo - 1, -RAIL_OUT / 2))
    return top

def build():
    app, des, root = new_doc()
    # corners stop just under the side rail's outer leg, so the two trims don't stack
    # (the back pair stops CORNER_GAP under the rail: the rail's end is square to the slope, so its outer leg reaches
    # ~2.5 mm further down at the back corner)
    out = {"corner_front": corner(FRONT_H - RAIL_OUT - 1), "corner_back": corner((BACK_H - RAIL_OUT - CORNER_GAP) / 2 - 0.5)}
    seg = (SIDE_LEN - LOCKDOWN_W) / RAIL_SEGS          # the lockdown bar covers the first 1-1/2" at the front
    out["side_rail"] = side_rail(seg)
    ROT = adsk.core.Matrix3D.create(); ROT.setToRotation(math.pi / 2, V(1, 0, 0), P(0, 0, 0))
    for n, b in out.items():
        show(root, b, n); export(des, b, n + ".stl", ROT if n == "side_rail" else None); print(n, size(b))
    print("side top edge %.0f mm -> %d rails of %.1f mm each side" % (SIDE_LEN, RAIL_SEGS, seg))
    app.activeViewport.fit()

build()
