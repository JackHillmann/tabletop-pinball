# Tabletop pinball - flipper test rig.
# Run via fusion_execute (paste whole file). Creates a new Fusion document.
# Coordinates: playfield top surface = Z0, Z up. Flipper pivot at origin, bat pointing +X.
# All dims in mm here; converted to cm (Fusion internal units) by MM().
import adsk.core, adsk.fusion, math

# ---- dimensions (mm) ----
PLY_T = 19.05          # 3/4" birch ply
BALL_D = 19.05         # 3/4" steel ball
SHAFT_D = 6.0          # 6mm stainless rod
BORE_CLR = 6.15        # bat/crank bore on the shaft
BRG_OD_FIT = 13.1      # F686ZZ OD 13 (+0.1 for PETG shrink, tap in)
BRG_W = 5.0            # F686ZZ total width incl. flange
BRG_FL_D, BRG_FL_T = 15.3, 1.1
BUSH_OD = 18.95        # into a 3/4" (19.05) drilled hole, CA glue
BUSH_FL_D, BUSH_FL_T = 24.0, 1.5
BAT_R, TIP_R, BAT_L = 9.0, 4.5, 52.0   # pivot radius, tip radius, pivot-to-tip
BAT_Z0, BAT_H = 2.0, 16.0
GROOVE_Z, GROOVE_W, GROOVE_D = 9.5, 3.2, 1.5  # 3mm cross-section O-ring (or TPU band)
INSERT_HOLE = 4.0      # M3 heat-set insert
# BOLT_MODE: cheap go/no-go test - a 1/4-20 x 2-1/4" hex bolt is the shaft (no bearings/inserts).
# Bat keys to the bolt head, crank keys to a nut locked by a second jam nut.
BOLT_MODE = True
BOLT_CLR = 6.6         # 1/4" = 6.35
HEX_AF = 11.4          # 7/16" head and nut (11.11) + clearance
HEAD_H, NUT_H = 4.4, 5.8
CRANK_HUB_D, CRANK_T = 18.0, 10.0
SLOT_R0, SLOT_R1, SLOT_W = 8.0, 17.0, 3.4    # solenoid pin slot (adjustable lever ratio)
ARM_W, ARM_R = 10.0, 22.0
SPRING_HOLE_R, SPRING_HOLE_D = 22.0, 2.5

def MM(v): return v / 10.0
def P(x, y, z=0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def VI(mm): return adsk.core.ValueInput.createByReal(MM(mm))
NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

def offset_plane(comp, base, axis, target_mm):
    """Plane parallel to base at coordinate target_mm along axis ('x','y','z'), sign-checked."""
    if abs(target_mm) < 1e-9:
        return base
    ci = comp.constructionPlanes.createInput()
    ci.setByOffset(base, VI(target_mm))
    cp = comp.constructionPlanes.add(ci)
    n = cp.geometry.normal
    comp_val = {'x': n.x, 'y': n.y, 'z': n.z}[axis]
    if comp_val < 0:  # base normal points negative along axis -> flip offset
        cp.deleteMe()
        ci = comp.constructionPlanes.createInput()
        ci.setByOffset(base, VI(-target_mm))
        cp = comp.constructionPlanes.add(ci)
    return cp

def zplane(comp, z): return offset_plane(comp, comp.xYConstructionPlane, 'z', z)

def all_profiles(sk):
    oc = adsk.core.ObjectCollection.create()
    for i in range(sk.profiles.count):
        oc.add(sk.profiles.item(i))
    return oc

def profile_by_loops(sk, loops):
    for i in range(sk.profiles.count):
        if sk.profiles.item(i).profileLoops.count == loops:
            return sk.profiles.item(i)
    raise RuntimeError("no profile with %d loops" % loops)

def smallest_profile(sk):
    best = None
    for i in range(sk.profiles.count):
        p = sk.profiles.item(i)
        a = p.areaProperties().area
        if best is None or a < best[0]:
            best = (a, p)
    return best[1]

def extrude(comp, prof, dist, op, symmetric=False):
    ei = comp.features.extrudeFeatures.createInput(prof, op)
    if symmetric:
        ei.setSymmetricExtent(VI(dist), True)
    else:
        ei.setDistanceExtent(False, VI(dist))
    return comp.features.extrudeFeatures.add(ei)

def circle(sk, x, y, d, z=0):
    return sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P(x, y, z)), MM(d / 2))

def flipper_outline(sk, R, r, L, z):
    """Two circles joined by external tangents, pivot at origin, tip at (L,0)."""
    phi = math.acos((R - r) / L)
    nx, ny = math.cos(phi), math.sin(phi)
    ms = sk.modelToSketchSpace
    a1, a2 = P(R * nx, R * ny, z), P(R * nx, -R * ny, z)
    b1, b2 = P(L + r * nx, r * ny, z), P(L + r * nx, -r * ny, z)
    lines, arcs = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    lines.addByTwoPoints(ms(a1), ms(b1))
    lines.addByTwoPoints(ms(a2), ms(b2))
    arcs.addByThreePoints(ms(a1), ms(P(-R, 0, z)), ms(a2))
    arcs.addByThreePoints(ms(b1), ms(P(L + r, 0, z)), ms(b2))

def hexagon(sk, af, z):
    rc = af / 2 / math.cos(math.pi / 6)
    pts = [sk.modelToSketchSpace(P(rc * math.cos(math.pi / 6 + k * math.pi / 3), rc * math.sin(math.pi / 6 + k * math.pi / 3), z)) for k in range(6)]
    for k in range(6):
        sk.sketchCurves.sketchLines.addByTwoPoints(pts[k], pts[(k + 1) % 6])

def hex_pocket(comp, z0, depth):
    sk = comp.sketches.add(zplane(comp, z0))
    hexagon(sk, HEX_AF, z0)
    extrude(comp, sk.profiles.item(0), depth, CUT)

def new_comp(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ.component

def cyl(comp, x, y, d, z0, h, op=NEW):
    sk = comp.sketches.add(zplane(comp, z0))
    circle(sk, x, y, d, z0)
    return extrude(comp, sk.profiles.item(0), h, op)

def ring(comp, d_out, d_in, z0, h, op):
    sk = comp.sketches.add(zplane(comp, z0))
    circle(sk, 0, 0, d_out, z0); circle(sk, 0, 0, d_in, z0)
    return extrude(comp, profile_by_loops(sk, 2), h, op)

def radial_insert_hole(comp, axis, outer, inner, z):
    """M3 heat-set insert hole along -X ('x') or +Y ('y') from radius `outer` to `inner`."""
    mid = (outer + inner) / 2
    if axis == 'x':
        pl = offset_plane(comp, comp.yZConstructionPlane, 'x', -mid)
        sk = comp.sketches.add(pl); circle(sk, -mid, 0, INSERT_HOLE, z)
    else:
        pl = offset_plane(comp, comp.xZConstructionPlane, 'y', mid)
        sk = comp.sketches.add(pl); circle(sk, 0, mid, INSERT_HOLE, z)
    extrude(comp, sk.profiles.item(0), outer - inner + 1.0, CUT, symmetric=True)

def build():
    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = des.rootComponent

    # --- test board (3/4 ply scrap) ---
    board = new_comp(root, "Test Board (3-4 ply)")
    sk = board.sketches.add(zplane(board, -PLY_T))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(P(-60, -110, -PLY_T)), sk.modelToSketchSpace(P(240, 110, -PLY_T)))
    circle(sk, 0, 0, 19.05, -PLY_T)
    extrude(board, profile_by_loops(sk, 2), PLY_T, NEW)

    # --- flipper bushing (PETG) ---
    bush = new_comp(root, "Flipper Bushing")
    cyl(bush, 0, 0, BUSH_OD, -PLY_T, PLY_T)
    cyl(bush, 0, 0, BUSH_FL_D, 0, BUSH_FL_T, JOIN)
    top = BUSH_FL_T
    cyl(bush, 0, 0, (BOLT_CLR + 0.2) if BOLT_MODE else SHAFT_D + 0.6, -PLY_T, PLY_T + top, CUT)
    if not BOLT_MODE:
      cyl(bush, 0, 0, BRG_FL_D, top - BRG_FL_T, BRG_FL_T, CUT)                       # top flange pocket
      cyl(bush, 0, 0, BRG_OD_FIT, top - BRG_W, BRG_W - BRG_FL_T, CUT)                 # top bearing seat
      cyl(bush, 0, 0, BRG_FL_D, -PLY_T, BRG_FL_T, CUT)                                # bottom flange pocket
      cyl(bush, 0, 0, BRG_OD_FIT, -PLY_T + BRG_FL_T, BRG_W - BRG_FL_T, CUT)           # bottom bearing seat

    # --- flipper bat (PETG) ---
    bat = new_comp(root, "Flipper Bat")
    sk = bat.sketches.add(zplane(bat, BAT_Z0))
    flipper_outline(sk, BAT_R, TIP_R, BAT_L, BAT_Z0)
    extrude(bat, all_profiles(sk), BAT_H, NEW)
    ring(bat, 8.0, BORE_CLR, top, BAT_Z0 - top, JOIN)                               # thrust boss on bearing inner race
    bore = BOLT_CLR if BOLT_MODE else BORE_CLR
    cyl(bat, 0, 0, bore, top, BAT_Z0 + BAT_H - top, CUT)
    gz = GROOVE_Z - GROOVE_W / 2
    sk = bat.sketches.add(zplane(bat, gz))
    flipper_outline(sk, BAT_R, TIP_R, BAT_L, gz)
    flipper_outline(sk, BAT_R - GROOVE_D, TIP_R - GROOVE_D, BAT_L, gz)
    extrude(bat, profile_by_loops(sk, 2), GROOVE_W, CUT)
    if BOLT_MODE:
        hex_pocket(bat, BAT_Z0 + BAT_H - HEAD_H, HEAD_H)
    else:
      radial_insert_hole(bat, 'x', BAT_R + 0.5, BORE_CLR / 2 - 0.2, BAT_Z0 + BAT_H - 3.5)

    # --- crank (PETG), below the board ---
    crank = new_comp(root, "Flipper Crank")
    cz0 = -PLY_T - 0.5 - CRANK_T
    sk = crank.sketches.add(zplane(crank, cz0))
    ms = sk.modelToSketchSpace
    circle(sk, 0, 0, CRANK_HUB_D, cz0)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(ms(P(-ARM_W / 2, 0, cz0)), ms(P(ARM_W / 2, -ARM_R, cz0)))
    circle(sk, 0, -ARM_R, ARM_W, cz0)
    extrude(crank, all_profiles(sk), CRANK_T, NEW)
    ring(crank, 8.0, BORE_CLR, -PLY_T - 0.5, 0.5, JOIN)
    cyl(crank, 0, 0, bore, cz0, CRANK_T + 0.5, CUT)
    sk = crank.sketches.add(zplane(crank, cz0))
    ms = sk.modelToSketchSpace
    sk.sketchCurves.sketchLines.addTwoPointRectangle(ms(P(-SLOT_W / 2, -SLOT_R0, cz0)), ms(P(SLOT_W / 2, -SLOT_R1, cz0)))
    circle(sk, 0, -SLOT_R0, SLOT_W, cz0); circle(sk, 0, -SLOT_R1, SLOT_W, cz0)
    extrude(crank, all_profiles(sk), CRANK_T, CUT)
    cyl(crank, 0, -SPRING_HOLE_R, SPRING_HOLE_D, cz0, CRANK_T, CUT)
    if BOLT_MODE:
        hex_pocket(crank, cz0, NUT_H)
    else:
      radial_insert_hole(crank, 'y', CRANK_HUB_D / 2 + 0.5, BORE_CLR / 2 - 0.2, cz0 + CRANK_T / 2)

    # --- purchased parts (reference only) ---
    if BOLT_MODE:
        shaft = new_comp(root, "Bolt 1-4-20 x 2-1-4 (hardware store)")
        cyl(shaft, 0, 0, 6.35, BAT_Z0 + BAT_H - 57.15, 57.15)
    else:
        shaft = new_comp(root, "Shaft 6mm x 48 (buy)")
        cyl(shaft, 0, 0, SHAFT_D, cz0 + 0.5, (BAT_Z0 + BAT_H - 0.5) - (cz0 + 0.5))
    ball = new_comp(root, "Ball 3-4in (buy)")
    r = BALL_D / 2
    cx, cy = 32.0, 17.0
    tbm = adsk.fusion.TemporaryBRepManager.get()
    sph = tbm.createSphere(P(cx, cy, r), MM(r))
    bf = ball.features.baseFeatures.add(); bf.startEdit()
    try:
        ball.bRepBodies.add(sph, bf)
    finally:
        bf.finishEdit()

    app.activeViewport.fit()
    out = []
    for i in range(root.occurrences.count):
        c = root.occurrences.item(i).component
        for j in range(c.bRepBodies.count):
            b = c.bRepBodies.item(j)
            bb = b.boundingBox
            out.append("%s: vol %.2f cm3, z %.1f..%.1f mm" % (c.name, b.volume, bb.minPoint.z * 10, bb.maxPoint.z * 10))
    print("\n".join(out))

build()
