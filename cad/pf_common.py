# Shared helpers for the playfield mechanism scripts. Each mechanism script starts with
#   exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
#
# World frame = playfield mm: x across from the left edge, y up the table, z up; playfield top z = 0, underside z = -PLY_T.
#
# Solenoid frame "S" (the measured 1039B-style open frame, same coil as the flippers):
#   origin on the plunger axis at the frame's front face (the spring / plunger-tip end)
#   +X  along the axis INTO the frame (tip is at X = -TIP_OUT at rest, pulls in by STROKE when fired)
#   +Z  along the mounting face's height, toward the top edge; the tip cross-hole axis is along Z
#   +Y  = Z x X ... the frame body spans Y -SOL_AX..+SOL_AX, the mounting face is the plane Y = -SOL_AX
import adsk.core, adsk.fusion, math, os, json

STL_DIR = r"C:\source\pinball\stl"
LAY = json.load(open(r"C:\source\pinball\layout\layout_locked.json", encoding="utf-8"))
PLY_T = globals().get("PLY_T_OVERRIDE", 18.26)   # 23/32" birch nominal (was 19.05 = 3/4"). The real playfield measured 17.8-18.0 (2026-11-09): flush-top parts are exported with PLY_T_OVERRIDE = 17.8 (cad/export_flush_parts.py)
UNDER = -PLY_T

SOL_LEN, SOL_H, SOL_D = 39.6, 19.8, 26.2
SOL_AX = SOL_D / 2                 # axis to mounting face
AX_FROM_TOP = 12.0                 # measured: the "A edge" of the mounting face (hole A's edge) to the plunger axis
# Hole handedness (fixed 2026-10-16; the user's pop coil would not bolt on): with X into the frame and the face on -Y,
# hole A sits on the -Z side, i.e. the A edge is at Z = -12. Checked against the left flipper that passed its bench test
# (flipper_v2: A edge = D x E2 direction). Until 10-16 this file had the mirror image (A at +Z).
SOL_Z0, SOL_Z1 = -AX_FROM_TOP, SOL_H - AX_FROM_TOP      # face spans Z -12 .. +7.8
HOLE_A = (6.0, SOL_Z0 + 3.0)       # (X, Z): 6 from the spring end, 3 from the A edge
HOLE_B = (SOL_LEN - 11.0, SOL_Z1 - 3.0)
TIP_OUT, TIP_HOLE, STROKE = 25.1, 3.0, 12.0
PIN_REST = -(TIP_OUT - TIP_HOLE)   # cross-hole X at rest (-22.1); fired: + STROKE
SLOT_W = 2.5
M4_CLR, BRK_WALL = 4.5, 5.0        # user's M4 x 8 screws: 5 mm wall leaves 3 mm of thread in the frame
WOOD6, WOOD4 = 3.8, 2.5            # #6 screw clearance / #4 pilot
MS_L, MS_W, MS_H, MS_HOLE_PITCH = 20.0, 6.5, 10.3, 9.5   # KW11/KW12-3 roller-lever microswitch body
# KW12-3 roller lever as MEASURED 2026-10-21 (calipers). Every switch mount must use these, not a guess:
# the roller top sits KW_ROLL_OUT above the lever-side face when free and clicks at KW_CLICK (3.1 mm pretravel);
# the roller (KW_ROLL_D) overhangs the body end by KW_ROLL_END; mounting holes are KW_HOLE_IN from the tab edge.
KW_ROLL_OUT, KW_CLICK, KW_ROLL_END, KW_HOLE_IN, KW_ROLL_D = 10.6, 7.5, 3.0, 2.8, 4.9
# Force to click, measured 2026-10-23 (kitchen scale against the roller): over 100 g. A ball weighs 28 g, so a KW12-3
# can NEVER be clicked by a ball sitting still on it, and a slow-rolling ball may not manage it either.
KW_CLICK_GF = 100.0

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def V(x, y, z=0.0): return adsk.core.Vector3D.create(x, y, z)
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
def u(a, *bs):
    for b in bs: tbm.booleanOperation(a, b, UNION)
    return a
def cut(a, *bs):
    for b in bs: tbm.booleanOperation(a, b, DIFF)
    return a
def rect(x0, x1, y0, y1, z0, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                                MM(x1 - x0), MM(y1 - y0), MM(z1 - z0)))
def obox(c, d, length, width, z0, z1):
    L = math.hypot(d[0], d[1]); d = (d[0] / L, d[1] / L)
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(c[0], c[1], (z0 + z1) / 2), V(d[0], d[1], 0), V(-d[1], d[0], 0),
                                                                MM(length), MM(width), MM(z1 - z0)))
def cyl(p0, p1, d, d1=None):
    return tbm.createCylinderOrCone(P(*p0), MM(d / 2), P(*p1), MM((d1 if d1 is not None else d) / 2))
def zcyl(d, z0, z1, x=0.0, y=0.0, d1=None): return cyl((x, y, z0), (x, y, z1), d, d1)
def insert_lead(x=0.0, y=0.0, z=0.0, d=4.0):
    """0.5 mm lead-in cone (d+1 -> d) at the mouth of a heat-set insert hole on a face that prints ON THE BED: the
    first layer's elephant's foot pinched those mouths shut so the insert's lip couldn't seat (saucer cup, 2026-10-28)."""
    return tbm.createCylinderOrCone(P(x, y, z - 0.01), MM((d + 1.0) / 2), P(x, y, z + 0.5), MM(d / 2))   # direct: some scripts redefine zcyl/cyl
def ring(od, idd, z0, z1, x=0.0, y=0.0): return cut(zcyl(od, z0, z1, x, y), zcyl(idd, z0 - 1, z1 + 1, x, y))
def copy(b): return tbm.copy(b)

def mat(origin, ex, ey, ez):
    """Matrix taking local (X,Y,Z) to world: columns ex, ey, ez, translation origin (all in mm / unit vectors)."""
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P(*origin), V(*ex), V(*ey), V(*ez))
    return m
def xf(b, m):
    c = tbm.copy(b); tbm.transform(c, m); return c
def rotz(b, deg, about=(0, 0)):
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(deg), V(0, 0, 1), P(about[0], about[1], 0)); return xf(b, m)
def move(b, dx, dy, dz=0.0):
    m = adsk.core.Matrix3D.create(); m.translation = V(MM(dx), MM(dy), MM(dz)); return xf(b, m)

# ---------------- solenoid frame helpers ----------------
def sol_model(fired=False):
    """Reference body in S: frame box + plunger."""
    b = cut(rect(0, SOL_LEN, -SOL_AX, SOL_AX, SOL_Z0, SOL_Z1), rect(3, SOL_LEN - 3, -SOL_AX - 1, SOL_AX + 1, SOL_Z0 + 3, SOL_Z1 - 3))
    tip = -TIP_OUT + (STROKE if fired else 0)
    return u(b, cyl((tip, 0, 0), (SOL_LEN + 12.7, 0, 0), 9.4))

def sol_wall(x0=-6.0, x1=SOL_LEN + 4.0, z0=SOL_Z0 - 4.0, z1=SOL_Z1 + 4.0):
    """Bracket wall in S against the mounting face, with the two M4 clearance holes."""
    w = rect(x0, x1, -SOL_AX - BRK_WALL, -SOL_AX, z0, z1)
    for hx, hz in (HOLE_A, HOLE_B):
        cut(w, cyl((hx, -SOL_AX - BRK_WALL - 1, hz), (hx, -SOL_AX + 1, hz), M4_CLR))
    return w

def tongue(x_from, x_to, half_w=4.5):
    """Plate in S that sits in the plunger-tip clevis slot, pin hole at the rest cross-hole."""
    t = rect(x_from, x_to, -half_w, half_w, -(SLOT_W - 0.25) / 2, (SLOT_W - 0.25) / 2)
    return cut(t, cyl((PIN_REST, 0, -5), (PIN_REST, 0, 5), 3.2))

# ---------------- microswitch holder ----------------
def switch_holder(plate=True):
    """Holder for a KW11 roller-lever microswitch, in its own frame: switch body lies along X, roller at +X end pointing +Z.
    Two vertical slots (M2 screws) let you slide the switch up/down to set where it trips. Plate at z = 0 screws to the
    underside (two #6 holes) when plate=True."""
    b = rect(-2, MS_L + 2, -MS_W / 2 - 3, -MS_W / 2, -MS_H - 8, 0)            # back wall the switch screws against
    for sx in (MS_L / 2 - MS_HOLE_PITCH / 2, MS_L / 2 + MS_HOLE_PITCH / 2):
        cut(b, obox((sx, -MS_W / 2 - 1.5), (0, 1), 6, 2.4, -MS_H - 6, -MS_H + 1))   # slot as a stack of boxes
        cut(b, rect(sx - 1.2, sx + 1.2, -MS_W / 2 - 4, -MS_W / 2 + 1, -MS_H - 6, -MS_H + 1))
    if plate:
        u(b, rect(-10, MS_L + 10, -MS_W / 2 - 3, MS_W / 2 + 6, -4, 0))
        for sx in (-5, MS_L + 5): cut(b, zcyl(WOOD6, -5, 1, sx, 1.5))
    return b

def export(des, body, fname, m=None):
    b = tbm.copy(body)
    if m is not None: tbm.transform(b, m)
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(b)
    opts = des.exportManager.createSTLExportOptions(tmp, os.path.join(STL_DIR, fname))
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    des.exportManager.execute(opts)
    occ.deleteMe()
FLIP = None   # set in new_doc(): 180 deg about X (print upside down)
ONSIDE = None # set in new_doc(): 90 deg about Y (lay a part that is thin in x flat on the bed)

def new_doc():
    global FLIP
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    FLIP = adsk.core.Matrix3D.create(); FLIP.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0))
    global ONSIDE
    ONSIDE = adsk.core.Matrix3D.create(); ONSIDE.setToRotation(math.pi / 2, V(0, 1, 0), P(0, 0, 0))   # lay an x-thin part flat
    return app, des, des.rootComponent

def show(root, body, name, visible=True):
    bb = root.bRepBodies.add(body); bb.name = name; bb.isVisible = visible; return bb

def size(b):
    bb = b.boundingBox
    return "%.0f x %.0f x %.0f" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10)
