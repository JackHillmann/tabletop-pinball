# Tabletop pinball - real flipper drive (v2): crank with fixed link hole, flat link, solenoid wall bracket.
# Run via fusion_execute (paste whole file). Creates a new Fusion document and exports STLs to ../stl.
# Coordinates match flipper_rig.py: playfield top = Z0, Z up, pivot at origin, bat at rest along +X.
# Crank arm at rest points opposite the bat (-X), so the solenoid runs toward the front of the machine
# instead of toward the other flipper. Bat and crank are set-screwed to the shaft, so that angle is set at
# assembly. Left flipper (bat swings CCW from above). Right flipper = mirror in X.
# Solenoid dims: cad/solenoid_dims.md. All dims in mm; TBRM geometry built in cm via MM().
import adsk.core, adsk.fusion, math, os

STL_DIR = r"C:\source\pinball\stl"

# ---- board / existing flipper stack (from flipper_rig.py, non-bolt mode) ----
PLY_T = 19.05
BORE_CLR = 6.15
INSERT_HOLE = 4.0                 # M3 heat-set insert
CRANK_HUB_D, CRANK_T = 18.0, 10.0
CRANK_TOP = -PLY_T - 0.5          # 0.5 mm thrust boss above this
CRANK_BOT = CRANK_TOP - CRANK_T

# ---- drive geometry ----
R_PIN = 17.5          # link hole radius on the crank (the spot that worked on the test rig)
STROKE = 12.0         # measured
L_LINK = 20.0         # link hole-to-hole
ARM_W = 10.0
M3_CLR, M3_HEAD_D, M3_HEAD_H = 3.4, 6.0, 3.2

# ---- solenoid (1039B) ----
SOL_LEN, SOL_H, SOL_D = 39.6, 19.8, 26.2   # frame length (axis), mounting-face height, depth
PLUNGER_D = 9.4
TIP_OUT = 25.1        # plunger tip past frame front face at rest (fully extended, tail nut on frame)
TIP_HOLE = 3.0        # cross-hole centre back from the tip end            (measured 2026-10-10)
TIP_SLOT_W = 2.5
PLUNGER_FROM_TOP = 12.0        # mounting-face top edge to plunger axis      (measured 2026-10-10)
# Mounting holes, in the seller drawing's view (face toward you, plunger to the right):
HOLE_A_FROM_FRONT, HOLE_A_FROM_TOP = 6.0, 3.0        # hole near the plunger end, near top edge   (measured)
HOLE_B_FROM_BACK, HOLE_B_FROM_BOTTOM = 11.0, 3.0     # hole near the back end, near bottom edge   (measured)
M4_CLR = 4.5

# ---- link ----
LINK_T = 2.4          # sits in the 2.5 mm plunger slot
LINK_R_PLUNGER, LINK_R_CRANK = 3.25, 4.5
LINK_GAP = 0.4        # below the crank
LINK_ZC = CRANK_BOT - LINK_GAP - LINK_T / 2
AXIS_Z = LINK_ZC      # plunger axis height

# ---- bracket ----
WALL_T, FLANGE_T, FLANGE_W = 6.0, 4.0, 14.0
WALL_EXT = 8.0        # wall/flange run past each end of the solenoid frame
WOOD_SCREW, WOOD_CSK = 3.6, 7.4   # #6 wood screw clearance + countersink

# ---- placement template ----
TPL_T, TPL_RIM, TPL_CLR = 3.0, 6.0, 0.4   # plate thickness, border, window clearance around the bracket
TPL_PEG_D, TPL_PEG_H = 18.7, 8.0          # peg into the 3/4" (19.05) flipper hole
TPL_ARM = 75.0                            # bat-rest arm length from the shaft

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def V(x, y, z=0.0): return adsk.core.Vector3D.create(x, y, z)

# ---------------- kinematics (pure math, mm) ----------------
def add2(a, b): return (a[0] + b[0], a[1] + b[1])
def sub2(a, b): return (a[0] - b[0], a[1] - b[1])
def mul2(a, k): return (a[0] * k, a[1] * k)
def dot2(a, b): return a[0] * b[0] + a[1] * b[1]
def polar(r, a): return (r * math.cos(a), r * math.sin(a))

TH_REST = math.pi          # crank arm direction at rest
def solve_line(swing):
    mid = TH_REST + swing / 2
    d = polar(1.0, mid + math.pi / 2)            # pull direction = crank tangent at mid-stroke
    c0 = add2(polar(R_PIN, mid), mul2(d, L_LINK))  # plunger pin at mid-stroke
    def s_of(th):
        q = polar(R_PIN, th)
        w = sub2(q, c0)
        along = dot2(w, d)
        perp2 = dot2(w, w) - along * along
        return along + math.sqrt(L_LINK ** 2 - perp2)
    return d, c0, s_of

lo, hi = 0.3, 1.2
for _ in range(60):
    sw = (lo + hi) / 2
    d, c0, s_of = solve_line(sw)
    if s_of(TH_REST + sw) - s_of(TH_REST) < STROKE: lo = sw
    else: hi = sw
SWING = (lo + hi) / 2
D, C0, S_OF = solve_line(SWING)
S_REST = S_OF(TH_REST)
P_REST = add2(C0, mul2(D, S_REST))               # plunger cross-hole at rest
Q_REST = polar(R_PIN, TH_REST)                   # crank link hole at rest
N = (-D[1], D[0])
HUB_SIDE = 1 if dot2(sub2((0, 0), C0), N) > 0 else -1
W = -HUB_SIDE                                    # bracket wall goes on the side away from the shaft
E2 = mul2(N, W)
F0 = add2(P_REST, mul2(D, TIP_OUT - TIP_HOLE))   # frame front face, on the plunger axis

# ---------------- solid helpers (TemporaryBRepManager) ----------------
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType

def box(center, ldir, wdir, l, w, h):
    obb = adsk.core.OrientedBoundingBox3D.create(P(*center), V(*ldir), V(*wdir), MM(l), MM(w), MM(h))
    return tbm.createBox(obb)

def cylp(p1, p2, r1, r2=None):
    return tbm.createCylinderOrCone(P(*p1), MM(r1), P(*p2), MM(r2 if r2 is not None else r1))

def u(a, b): tbm.booleanOperation(a, b, UNION); return a
def cut(a, b): tbm.booleanOperation(a, b, DIFF); return a

def frame_pt(e1, e2, z):
    """Point in the bracket frame: e1 along the pull direction from the solenoid front face, e2 toward the wall."""
    x = F0[0] + D[0] * e1 + E2[0] * e2
    y = F0[1] + D[1] * e1 + E2[1] * e2
    return (x, y, z)

def fbox(e1a, e1b, e2a, e2b, za, zb):
    c = frame_pt((e1a + e1b) / 2, (e2a + e2b) / 2, (za + zb) / 2)
    return box(c, (D[0], D[1], 0), (E2[0], E2[1], 0), e1b - e1a, e2b - e2a, zb - za)

# ---------------- parts ----------------
def make_crank():
    zc = (CRANK_TOP + CRANK_BOT) / 2
    ax, ay = math.cos(TH_REST), math.sin(TH_REST)
    hx, hy = Q_REST
    b = cylp((0, 0, CRANK_BOT), (0, 0, CRANK_TOP), CRANK_HUB_D / 2)
    u(b, box((hx / 2, hy / 2, zc), (ax, ay, 0), (-ay, ax, 0), R_PIN, ARM_W, CRANK_T))
    u(b, cylp((hx, hy, CRANK_BOT), (hx, hy, CRANK_TOP), ARM_W / 2))
    u(b, cylp((0, 0, CRANK_TOP), (0, 0, CRANK_TOP + 0.5), 4.0))                    # thrust boss on bearing inner race
    cut(b, cylp((0, 0, CRANK_BOT - 1), (0, 0, CRANK_TOP + 1), BORE_CLR / 2))       # shaft bore
    cut(b, cylp((-ax, -ay, zc), (-ax * (CRANK_HUB_D / 2 + 1), -ay * (CRANK_HUB_D / 2 + 1), zc), INSERT_HOLE / 2))  # radial M3 insert (set screw), opposite the arm
    cut(b, cylp((hx, hy, CRANK_BOT - 1), (hx, hy, CRANK_TOP + 1), M3_CLR / 2))     # link screw
    cut(b, cylp((hx, hy, CRANK_TOP - M3_HEAD_H), (hx, hy, CRANK_TOP + 1), M3_HEAD_D / 2 + 0.2))  # head recess (top)
    return b

def make_link():
    q, p = Q_REST, P_REST
    za, zb = LINK_ZC - LINK_T / 2, LINK_ZC + LINK_T / 2
    b = cylp((q[0], q[1], za), (q[0], q[1], zb), LINK_R_CRANK)
    u(b, cylp((p[0], p[1], za), (p[0], p[1], zb), LINK_R_PLUNGER))
    ln = math.hypot(p[0] - q[0], p[1] - q[1])
    ld = ((p[0] - q[0]) / ln, (p[1] - q[1]) / ln)
    mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, LINK_ZC)
    u(b, box(mid, (ld[0], ld[1], 0), (-ld[1], ld[0], 0), ln, 2 * LINK_R_PLUNGER, LINK_T))
    for c in (q, p):
        cut(b, cylp((c[0], c[1], za - 1), (c[0], c[1], zb + 1), M3_CLR / 2))
    return b

# Which way up the solenoid sits. Its mounting face has 2 holes on a diagonal: hole A (plunger end) is 3 mm from one
# long edge, and the plunger axis is PLUNGER_FROM_TOP (12) from that same "A edge". The face has to touch the bracket
# wall and the plunger has to point at the crank, so each side can only go on one way:
#   LEFT  (checked on the real build 2026-10-14): the A edge is AWAY from the board.
#   RIGHT (the left turned half a turn about the face's normal): the A edge is TOWARD the board.
# Until 2026-10-14 both sides assumed "toward", which held the left solenoid 4.2 mm too close to the board.
A_EDGE_TO_BOARD = False      # left; build() sets True while making the bracket that gets mirrored into the right one

def frame_top():
    """z of the solenoid frame's board-side edge."""
    return AXIS_Z + (PLUNGER_FROM_TOP if A_EDGE_TO_BOARD else SOL_H - PLUNGER_FROM_TOP)

def hole_z(from_top_in_drawing, near_top):
    # The 4 bracket holes cover both diagonal patterns, 3 mm in from the frame's board-side edge (top) or far edge (bot).
    top = frame_top(); bot = top - SOL_H
    return (top - from_top_in_drawing) if near_top else (bot + from_top_in_drawing)

def make_bracket():
    ztop = -PLY_T
    zbot = frame_top() - SOL_H - 1.5
    e1a, e1b = -WALL_EXT, SOL_LEN + WALL_EXT
    w0, w1 = SOL_D / 2, SOL_D / 2 + WALL_T
    b = fbox(e1a, e1b, w0, w1, zbot, ztop)                                   # wall the solenoid face bolts to
    u(b, fbox(e1a, e1b, w1 - 0.01, w1 + FLANGE_W, ztop - FLANGE_T, ztop))    # flange against the board
    # four M4 holes = both diagonal patterns, so the same bracket mirrors for the right flipper
    holes = []
    for e1, dist in ((HOLE_A_FROM_FRONT, HOLE_A_FROM_TOP), (SOL_LEN - HOLE_B_FROM_BACK, HOLE_B_FROM_BOTTOM)):
        for near_top in (True, False):
            holes.append((e1, hole_z(dist, near_top)))
    for e1, z in holes:
        cut(b, cylp(frame_pt(e1, w0 - 1, z), frame_pt(e1, w1 + 1, z), M4_CLR / 2))
        if z + 4.5 > ztop - FLANGE_T:   # screw head would hit the flange: notch it
            cut(b, cylp(frame_pt(e1, w1, z), frame_pt(e1, w1 + FLANGE_W + 1, z), 4.6))
    # #6 wood screws through the flange, countersunk on the underside
    notch_e1 = sorted(set(round(e1, 2) for e1, z in holes))
    spots = [(e1a + notch_e1[0] - 4.6) / 2, (notch_e1[0] + notch_e1[-1]) / 2, (notch_e1[-1] + 4.6 + e1b) / 2]
    e2s = w1 + FLANGE_W / 2
    for e1 in spots:
        cut(b, cylp(frame_pt(e1, e2s, ztop - FLANGE_T - 1), frame_pt(e1, e2s, ztop + 1), WOOD_SCREW / 2))
        cut(b, cylp(frame_pt(e1, e2s, ztop - FLANGE_T - 0.01), frame_pt(e1, e2s, ztop - FLANGE_T + 1.9),
                    WOOD_CSK / 2, WOOD_SCREW / 2))
    return b, holes, spots

def make_template():
    """Placement template: plate against the board underside, peg in the 3/4" flipper hole (before the bushing
    goes in), a window the bracket drops into, and an arm whose slot lines up with a drawn bat-rest line.
    Screw the bare bracket in through the window, pull the template off, then bolt the solenoid on."""
    ztop, zbot = -PLY_T, -PLY_T - TPL_T
    sh_e1, sh_e2 = dot2(mul2(F0, -1), D), dot2(mul2(F0, -1), E2)       # shaft centre in bracket-frame coords
    e1a, e1b = -WALL_EXT - TPL_CLR, SOL_LEN + WALL_EXT + TPL_CLR          # bracket footprint on the board
    w0, w1 = SOL_D / 2 - TPL_CLR, SOL_D / 2 + WALL_T + FLANGE_W + TPL_CLR
    sh_m = TPL_PEG_D / 2 + 5                                            # plate margin around the peg
    b = fbox(min(e1a - TPL_RIM, sh_e1 - sh_m), e1b + TPL_RIM, min(w0 - TPL_RIM, sh_e2 - sh_m), w1 + TPL_RIM, zbot, ztop)
    cut(b, fbox(e1a, e1b, w0, w1, zbot - 1, ztop + 1))                  # bracket window
    u(b, cylp((0, 0, ztop - 0.01), (0, 0, ztop + TPL_PEG_H - 1), TPL_PEG_D / 2))
    u(b, cylp((0, 0, ztop + TPL_PEG_H - 1), (0, 0, ztop + TPL_PEG_H), TPL_PEG_D / 2, TPL_PEG_D / 2 - 1))  # chamfer
    cut(b, cylp((0, 0, zbot - 1), (0, 0, ztop + TPL_PEG_H + 1), 3.5))   # sight hole
    # bat-rest arm along +X with a centreline slot
    u(b, box((TPL_ARM / 2, 0, (zbot + ztop) / 2), (1, 0, 0), (0, 1, 0), TPL_ARM, 12, TPL_T))
    cut(b, box((TPL_ARM / 2 + 8, 0, (zbot + ztop) / 2), (1, 0, 0), (0, 1, 0), TPL_ARM - 12, 1.6, TPL_T + 2))
    return b

def make_solenoid_ref():
    top = frame_top()
    b = fbox(0, SOL_LEN, -SOL_D / 2, SOL_D / 2, top - SOL_H, top)
    ax0, ax1 = frame_pt(-TIP_OUT, 0, AXIS_Z), frame_pt(SOL_LEN + 12.7, 0, AXIS_Z)
    u(b, cylp(ax0, ax1, PLUNGER_D / 2))
    return b

def make_board():
    return box((90, 0, -PLY_T / 2), (1, 0, 0), (0, 1, 0), 300, 220, PLY_T)

# ---------------- build ----------------
def add_body(root, name, body):
    bb = root.bRepBodies.add(body)
    bb.name = name
    return None, bb

def export(des, body, fname, flip=False):
    """Export a body to STL in mm. flip=True rotates 180 deg about X first (bracket prints flange-down)."""
    em = des.exportManager
    b = tbm.copy(body)
    if flip:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0))
        tbm.transform(b, m)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(b)
    opts = em.createSTLExportOptions(tmp, os.path.join(STL_DIR, fname))
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(opts)
    occ.deleteMe()

def build(do_export=True):
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent

    crank = make_crank(); link = make_link()
    bracket, holes, spots = make_bracket()
    sol = make_solenoid_ref()
    tpl = make_template()
    add_body(root, "Board (ref)", make_board())
    add_body(root, "Crank v2", crank)
    add_body(root, "Link", link)
    _, br = add_body(root, "Solenoid Bracket L", bracket)
    add_body(root, "Solenoid 1039B (ref)", sol)
    _, tb = add_body(root, "Placement Template L", tpl)
    tb.isVisible = False

    # right-hand bracket and template = mirror across the YZ plane
    def mirror(body):
        oc = adsk.core.ObjectCollection.create(); oc.add(body)
        root.features.mirrorFeatures.add(root.features.mirrorFeatures.createInput(oc, root.yZConstructionPlane))
        # MirrorFeature.bodies hands back the SOURCE body here (checked 2026-10-14: every right STL until then was a
        # copy of the left), so take the new body, which is always added last.
        return root.bRepBodies.item(root.bRepBodies.count - 1)
    global A_EDGE_TO_BOARD
    A_EDGE_TO_BOARD = True                       # the right solenoid sits the other way up: build its bracket that way
    _, br_src = add_body(root, "Solenoid Bracket (source for R)", make_bracket()[0])
    A_EDGE_TO_BOARD = False
    br_r = mirror(br_src)
    br_src.isVisible = False
    tb_r = mirror(tb)
    tb_r.isVisible = False

    if do_export:
        export(des, crank, "flipper_crank_v2.stl")
        export(des, link, "flipper_link.stl")
        export(des, bracket, "solenoid_bracket_left.stl", flip=True)
        export(des, br_r, "solenoid_bracket_right.stl", flip=True)
        export(des, tpl, "placement_template_left.stl")      # plate on the bed, peg up
        export(des, tb_r, "placement_template_right.stl")

    app.activeViewport.fit()
    print("swing %.1f deg, pull dir %.1f deg, wall side %+d" % (math.degrees(SWING), math.degrees(math.atan2(D[1], D[0])), W))
    print("crank pin rest (%.1f, %.1f), plunger pin rest (%.1f, %.1f), link len %.1f"
          % (Q_REST[0], Q_REST[1], P_REST[0], P_REST[1], math.hypot(P_REST[0] - Q_REST[0], P_REST[1] - Q_REST[1])))
    print("plunger axis z %.2f, solenoid top z %.2f (board underside %.2f)" % (AXIS_Z, frame_top(), -PLY_T))
    print("solenoid front face at (%.1f, %.1f); dist shaft->plunger axis %.1f"
          % (F0[0], F0[1], abs(dot2(sub2((0, 0), C0), N))))
    print("M4 holes (e1, z):", [(round(a, 1), round(z, 1)) for a, z in holes], " wood screws e1:", [round(s, 1) for s in spots])

build()
