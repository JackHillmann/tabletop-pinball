# Plunger-lane wall (3 segments, the top one carries the one-way gate hinge), the gate flap, and the apron with the
# ball-return rail built in (left + right halves). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\lane_parts.py").read())
# Playfield mm (layout/layout_locked.json): x across from the left edge, y up the table, z up from the playfield top.
# Everything is held down by screws from UNDER the playfield, so nothing sticks out into a ball path and the parts come
# off without lifting anything else. Since 2026-10-23: M3 x 25 into M3 heat-set inserts wherever a boss fits on a side
# no ball reaches (the whole apron, the lane wall's bottom screw); #4 x 1-1/4" pan heads into 2.5 mm pilots elsewhere.
# The apron also carries the 3 trough IR heads (decision Q1) and the ball release hood (decision Q5): see make_apron().
import adsk.core, adsk.fusion, math, os, json

STL_DIR = r"C:\source\pinball\stl"
LAY = json.load(open(r"C:\source\pinball\layout\layout_locked.json", encoding="utf-8"))
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

WALL_H = 22.0
PILOT_D, PILOT_DEPTH = 2.5, 15.0
LANE_FACE = 381.0                     # ball-side face of the lane wall (layout wall_x 378 + 3)
WALL_X0 = 374.0                       # 7 mm thick so the pilot holes have meat around them
WALL_Y0, WALL_Y1 = LAY["plunger_lane"]["wall_y"]
SEG_Y = [WALL_Y0, 219.0, 399.0, WALL_Y1]
DEFLECT_TO = 52.0                     # lane-side bottom corner cut back to here: a ball hitting it is pushed into the lane

# The gate runs on a slant, from just above the lane wall's top end up to the outer wall, so a ball that lands on top
# of it rolls off to the left onto the playfield instead of sitting there. Axle above the ball (ball top = 19 mm).
GATE_A, GATE_B = (381.0, 586.0), (406.0, 604.0)
AXLE_Z = 26.0
FLAP_S0, FLAP_S1 = 0.6, 25.5          # flap span along the axle. 2026-10-23: was 28.5, which left the M3 pan head
                                      # poking ~1.3 mm into the cabinet side; the 5 mm gap left is far too small for a ball
ARM_Z0 = 23.0                         # overhead arm: a ball rolling off the gate passes under it
ROOT_L = 24.0                         # 2026-12-01: solid arm root along the wall top (the old 4 mm neck snapped)
FLAP_T, FLAP_BOTTOM = 2.0, 4.0
SLEEVE_OD, SLEEVE_ID = 7.0, 3.4
INSERT_D, INSERT_DEPTH = 4.0, 6.0     # M3 heat-set insert, axle = M3 x 30 pan-head from the outer-wall side
# One-way stop (2026-10-23; the old stop tab didn't touch the wall, so it printed as a loose piece): a LUG on top of
# the flap's sleeve, at its wall end, rests STOP_GAP from a STOP POST on the arm. A ball coming back down the lane
# pushes the flap the wrong way, the lug swings into the post and the flap holds. All of it sits above the axle,
# well over the ball (top 19 mm).
LUG_T, LUG_L, LUG_TOP = 2.0, 2.0, AXLE_Z + 7.0
STOP_GAP = 0.3

RET = LAY["ball_return"]["rail"]      # [[0,62],[378,12]]  (RAIL_T, APRON_T, APRON_H: geom_rules)
# Ball release hood (decision Q5, 2026-10-23): the apron's cover plate carries on across the rail as a roof over the
# trough pocket, from HOOD_X0 to the rail's end, HOOD_W out from the rail's centre line. The release kicks the pocket
# ball up and downstream: it can rise 6 mm before it meets the roof, which turns it on toward the plunger lane and
# keeps it off the glass however hard the coil fires. Queued balls roll under it with 1.95 mm to spare.
HOOD_X0, HOOD_W = 335.0, 27.0
# The playfield tilts 6.5 deg back and its front edge is cut square, so its top front corner is what touches the
# front panel; anything standing on it leans forward by height x tan(6.5). The 22 mm-tall apron would lean 2.5 mm into
# the front panel, so its cover plate starts APRON_SETBACK back from the front edge.
APRON_SETBACK = 4.3                   # 2026-10-23: was 3.5 for the 22 mm apron; the 24.5 mm one reached 0.3 into the panel

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def V(x, y, z=0.0): return adsk.core.Vector3D.create(x, y, z)
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
def u(a, b): tbm.booleanOperation(a, b, UNION); return a
def cut(a, b): tbm.booleanOperation(a, b, DIFF); return a
def rect(x0, x1, y0, y1, z0, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                MM(x1 - x0), MM(y1 - y0), MM(z1 - z0)))
def obox(c, d, length, width, z0, z1):
    """Box centred at plan point c, long axis along unit vector d."""
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(c[0], c[1], (z0 + z1) / 2), V(d[0], d[1], 0), V(-d[1], d[0], 0),
                                                                MM(length), MM(width), MM(z1 - z0)))
def halfplane_cut(a, b, keep_side_pt, z0=-5, z1=60, big=400):
    """Box covering everything on the far side of line a->b from keep_side_pt."""
    d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L); n = (-d[1], d[0])
    side = (keep_side_pt[0] - a[0]) * n[0] + (keep_side_pt[1] - a[1]) * n[1]
    if side > 0: n = (-n[0], -n[1])
    m = ((a[0] + b[0]) / 2 + n[0] * big / 2, (a[1] + b[1]) / 2 + n[1] * big / 2)
    return obox(m, d, L + 2 * big, big, z0, z1)
def zcyl(d, z0, z1, x, y): return tbm.createCylinderOrCone(P(x, y, z0), MM(d / 2), P(x, y, z1), MM(d / 2))
def insert_lead(x, y, z=0.0, d=4.0):   # = pf_common.insert_lead (this script doesn't load pf_common)
    return tbm.createCylinderOrCone(P(x, y, z - 0.01), MM((d + 1.0) / 2), P(x, y, z + 0.5), MM(d / 2))
def xcyl(d, x0, x1, y, z): return tbm.createCylinderOrCone(P(x0, y, z), MM(d / 2), P(x1, y, z), MM(d / 2))
def pilots(b, pts):
    for x, y in pts: cut(b, zcyl(PILOT_D, -1, PILOT_DEPTH, x, y))
    return b

def make_lane_wall(i):
    y0, y1 = SEG_Y[i], SEG_Y[i + 1]
    b = rect(WALL_X0, LANE_FACE, y0, y1, 0, WALL_H)
    if i == 0:   # bottom end: lane-side corner cut back so an off-centre ball is pushed into the lane, not back out the gap
        cut(b, halfplane_cut((WALL_X0, y0), (LANE_FACE, DEFLECT_TO), (WALL_X0, y0 + 40)))
    if i == 2:   # top end: overhead arm that carries the gate axle, + the stop tab the flap rests against
        u(b, rect(WALL_X0, LANE_FACE, y1 - 4, GATE_A[1] + 10, ARM_Z0, AXLE_Z + 5))
        # arm ROOT (2026-12-01): was a 4 mm neck (y1-4..y1, z WALL_H..ARM_Z0 = ~23 mm2 of one layer joint once the
        # clearance cut ran through it) and the arm snapped off there while the gate axle was being tightened. Now a solid
        # block ROOT_L long from the wall top to the arm top (~168 mm2 joint, 6x the lever), plus a 2.5 mm chamfer under
        # the arm at the wall end (stays above the ball: ball top 19, chamfer bottom 20.5).
        u(b, rect(WALL_X0, LANE_FACE, y1 - ROOT_L, y1, WALL_H - 0.01, AXLE_Z + 5))
        ch = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((WALL_X0 + LANE_FACE) / 2, y1, ARM_Z0), V(1, 0, 0), V(0, 0.70710678, 0.70710678),
                                                                  MM(LANE_FACE - WALL_X0), MM(2.5 * math.sqrt(2)), MM(2.5 * math.sqrt(2))))
        u(b, ch)
        d, n = gate_frame()
        # M3 insert drilled into the arm along the axle line
        cut(b, tbm.createCylinderOrCone(P(GATE_A[0] - d[0] * INSERT_DEPTH, GATE_A[1] - d[1] * INSERT_DEPTH, AXLE_Z), MM(INSERT_D / 2),
                                        P(GATE_A[0] + d[0], GATE_A[1] + d[1], AXLE_Z), MM(INSERT_D / 2)))
        # clear the arm away from the flap as it swings up (anything within 9 mm of the axle past the flap's start)
        p0 = (GATE_A[0] + d[0] * (FLAP_S0 - 0.6), GATE_A[1] + d[1] * (FLAP_S0 - 0.6))
        clr = tbm.createCylinderOrCone(P(p0[0], p0[1], AXLE_Z), MM(9.0), P(p0[0] + d[0] * 40, p0[1] + d[1] * 40, AXLE_Z), MM(9.0))
        tbm.booleanOperation(clr, rect(300, 450, 500, 700, ARM_Z0, 60), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        cut(b, clr)
        # stop post: on the playfield (+n) side of the lug, above the sleeve, reaching back into the arm
        k0 = LUG_T / 2 + STOP_GAP; s0, s1 = -3.0, FLAP_S0 + LUG_L + 0.2
        c = (GATE_A[0] + d[0] * (s0 + s1) / 2 + n[0] * (k0 + 1.5), GATE_A[1] + d[1] * (s0 + s1) / 2 + n[1] * (k0 + 1.5))
        u(b, obox(c, d, s1 - s0, 3.0, AXLE_Z + 3.8, LUG_TOP))
    mid = (WALL_X0 + LANE_FACE) / 2
    if i == 0:
        # bottom screw: the wall's west side there faces the closed trough corner under the outlane deflector, so it
        # gets an insert boss (lane_wall_fasteners)
        (ix, iy), wood = lane_wall_fasteners(LAY)[0], [(mid, y1 - 20)]
        u(b, zcyl(BOSS_D, 0, WALL_H, ix, iy)); cut(b, zcyl(INSERT_HOLE_D, -1, INSERT_HOLE_DEPTH, ix, iy)); cut(b, insert_lead(ix, iy))
        cut(b, rect(LANE_FACE, LANE_FACE + 5, y0, y1, -1, WALL_H + 1))       # the boss stays flush with the lane face
        return pilots(b, wood)
    return pilots(b, [(mid, y0 + 20), (mid, y1 - 20)])

def gate_frame():
    d = (GATE_B[0] - GATE_A[0], GATE_B[1] - GATE_A[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
    return d, (-d[1], d[0])          # n points to the playfield side (where a returning ball comes from)

def make_flap():
    """Built along +x from the origin (the axle line), plate hanging in the xz plane. place_flap() puts it on the table."""
    L = FLAP_S1 - FLAP_S0
    b = xcyl(SLEEVE_OD, 0, L, 0, AXLE_Z)
    u(b, rect(0, L, -FLAP_T / 2, FLAP_T / 2, FLAP_BOTTOM, AXLE_Z))
    u(b, rect(0, LUG_L, -LUG_T / 2, LUG_T / 2, AXLE_Z, LUG_TOP))          # stop lug (see STOP_GAP)
    # the plate's wall-end corner would hit the lane wall before the flap is up far enough (72 deg) for a ball to pass.
    # A ball's centre never comes within 9.5 mm of the wall (axle s < 11.7), so the first 7.4 mm is cut short; the
    # notch it leaves next to the wall is ~6 mm wide, far too narrow for a ball
    cut(b, rect(-1, 8.0 - FLAP_S0, -FLAP_T, FLAP_T, FLAP_BOTTOM - 1, AXLE_Z - 8.0))
    cut(b, xcyl(SLEEVE_ID, -1, L + 1, 0, AXLE_Z))
    return b

def place_flap(b):
    d, _ = gate_frame()
    c = tbm.copy(b); m = adsk.core.Matrix3D.create()
    m.setToRotation(math.atan2(d[1], d[0]), V(0, 0, 1), P(0, 0, 0))
    m.translation = V(MM(GATE_A[0] + d[0] * FLAP_S0), MM(GATE_A[1] + d[1] * FLAP_S0), 0)
    tbm.transform(c, m); return c

def make_apron(x0, x1):
    a, c = RET
    yl = lambda x: a[1] + (c[1] - a[1]) * (x - a[0]) / (c[0] - a[0])
    d = (c[0] - a[0], c[1] - a[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
    _, _, rr, rn = rail_frame(LAY)
    # rail wall centred on the return line
    mx = (x0 + x1) / 2
    b = obox((mx, yl(mx)), d, (x1 - x0) / d[0], RAIL_T, 0, APRON_H)
    # cover plate from the rail to the front edge
    top = rect(x0, x1, APRON_SETBACK, yl(x0) + 5, APRON_H - APRON_T, APRON_H)
    cut(top, halfplane_cut(a, c, (mx, 0)))
    u(b, top)
    if x1 >= c[0] - 0.5:                                   # release hood over the pocket (right half only)
        hx = (HOOD_X0 + x1) / 2
        hood = obox((hx + rn[0] * HOOD_W / 2, yl(hx) + rn[1] * HOOD_W / 2), d, (x1 - HOOD_X0) / d[0] + 10, HOOD_W, APRON_H - APRON_T, APRON_H)
        cut(hood, rect(x0 - 50, HOOD_X0, -50, 200, -5, 60))
        u(b, hood)
    # insert bosses on the rail's south side (under the cover: no ball gets there)
    for x, y in rail_fasteners(LAY):
        if x0 < x < x1:
            u(b, zcyl(BOSS_D, 0, APRON_H, x, y)); cut(b, zcyl(INSERT_HOLE_D, -1, INSERT_HOLE_DEPTH, x, y)); cut(b, insert_lead(x, y))
    # trough IR heads: a 1 mm lip with a window on the ball side, the head's pocket behind it, open at the back
    for fx, fy, z, _ in trough_sensors(LAY):
        if not (x0 < fx < x1): continue
        cut(b, obox((fx - rn[0] * 0.5, fy - rn[1] * 0.5), d, TCRT_L - 0.8, 1.2, z - (TCRT_W - 1.2) / 2, z + (TCRT_W - 1.2) / 2))
        cut(b, obox((fx - rn[0] * (1.0 + RAIL_T / 2), fy - rn[1] * (1.0 + RAIL_T / 2)), d, TCRT_L + 0.2, RAIL_T, z - (TCRT_W + 0.2) / 2, z + (TCRT_W + 0.2) / 2))
    cut(b, rect(x0 - 50, x0, -50, 200, -5, 60)); cut(b, rect(x1, x1 + 50, -50, 200, -5, 60))
    return b

def export(des, body, fname, rot=None):
    c = tbm.copy(body)
    bb = c.boundingBox
    m = adsk.core.Matrix3D.create()
    if rot == "flip":      # print upside down (apron: cover plate on the bed)
        m.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0))
    elif rot == "endup":   # flap: stand it on the end of its sleeve
        m.setToRotation(math.pi / 2, V(0, 1, 0), P(0, 0, 0))
    tbm.transform(c, m)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(c)
    opts = des.exportManager.createSTLExportOptions(tmp, os.path.join(STL_DIR, fname))
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    des.exportManager.execute(opts)
    occ.deleteMe()

def build():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    root.bRepBodies.add(rect(0, 406, 0, 650, -19.05, 0)).name = "Playfield (ref)"
    out = {}
    for i in range(3): out["lane_wall_%d" % (i + 1)] = (make_lane_wall(i), None)
    out["lane_gate_flap"] = (make_flap(), "endup")
    out["apron_left"] = (make_apron(0, 189), "flip")
    out["apron_right"] = (make_apron(189, 378), "flip")
    for n, (b, rot) in out.items():
        root.bRepBodies.add(place_flap(b) if n == "lane_gate_flap" else b).name = n
        export(des, b, n + ".stl", rot)
        bb = b.boundingBox
        print(n, "%.0f x %.0f x %.0f mm" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10))
    app.activeViewport.fit()

build()
