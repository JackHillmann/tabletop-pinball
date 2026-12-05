# Racks for the TCRT5000 sensor boards (HW-870), under the playfield. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\ir_rack.py").read())
# Each TCRT5000 head moves off its board onto a 4-wire lead and sits at the ball (ir_cup, trough rail, saucer, ramp);
# the boards themselves (comparator + threshold pot) live together on these racks so every pot can be set with the
# playfield lifted (audit E9/E10). Two racks keep the leads short:
#   ir_rack_5: lanes I/S/U, saucer, ramp      -> under the board at x 245-335, y 300-335 (right of the disc)
#   ir_rack_4: shooter + 3 trough heads        -> under the board at x 154-226, y 128-163 (between flippers and slings)
# Both zones checked 2026-10-26: no playfield holes, no inserts, nothing hanging there (cad/audit_machine.py items).
# Board (calipers 2026-10-26, NOTES.md): 31 x 13.8 x 1, one 3.2 mm hole centred across, 6.6 mm from the pin end; a
# right-angle 4-pin header (AO DO GND VCC) sticks out past the pin end. Component side (pot) faces DOWN, away from the
# playfield, so the pots face you when the playfield is lifted. Each board: 1 x M3x8 into an M3 heat-set insert in its
# boss; cheeks at the far end stop it turning. Rack: 2 x #4 x 1/2" flat heads up into the playfield underside
# (9 mm of thread in the 18.3 mm board; never through).
# Local frame: plate on the bed z 0..PLATE_T (this face goes against the playfield), bosses up; board long axis +y,
# pin end at y = 0. Prints as modelled, no supports.
import adsk.core, adsk.fusion, math, os

STL_DIR = r"C:\source\pinball\stl"
BL, BW, BT = 31.0, 13.8, 1.0
HOLE_Y = 6.6
PITCH = BW + 4.2
PLATE_T, BOSS_H, BOSS_D = 3.0, 7.0, 8.0     # board 10 mm under the playfield: clears the header's solder tails
INSERT_D, INSERT_DEPTH = 4.0, 8.0           # 5.6 mm insert + room for an M3x8 tip (8 - 1 board = 7 in, 1 mm spare)
CHEEK_H, CHEEK_T = 2.5, 1.6
WOOD4, CSK4 = 3.3, 6.0                      # #4 flat head: clearance + countersink diameter
TAB = 12.0
UNDER = -18.26

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def V(x, y, z=0.0): return adsk.core.Vector3D.create(x, y, z)
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
def u(a, b): tbm.booleanOperation(a, b, UNION); return a
def cut(a, b): tbm.booleanOperation(a, b, DIFF); return a
def rect(x0, x1, y0, y1, z0, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                 MM(x1 - x0), MM(y1 - y0), MM(z1 - z0))
    return tbm.createBox(obb)
def cyl(c, d, z0, z1, d1=None):
    return tbm.createCylinderOrCone(P(c[0], c[1], z0), MM(d / 2), P(c[0], c[1], z1), MM((d1 if d1 else d) / 2))

def make(n):
    xs = [k * PITCH for k in range(n)]
    x0, x1 = xs[0] - PITCH / 2 - TAB, xs[-1] + PITCH / 2 + TAB
    b = rect(x0, x1, 0, BL + CHEEK_T + 1, 0, PLATE_T)
    top = PLATE_T + BOSS_H
    for x in xs:
        u(b, cyl((x, HOLE_Y), BOSS_D, PLATE_T - 0.01, top))
        u(b, rect(x - BW / 2, x + BW / 2, BL - 4, BL, PLATE_T - 0.01, top))                       # far-end rest
        for s in (-1, 1):                                                                          # cheeks
            xc = x + s * (BW / 2 + 0.3 + CHEEK_T / 2)
            u(b, rect(xc - CHEEK_T / 2, xc + CHEEK_T / 2, BL - 8, BL + CHEEK_T, PLATE_T - 0.01, top + CHEEK_H))
        u(b, rect(x - BW / 2 - 0.3 - CHEEK_T, x + BW / 2 + 0.3 + CHEEK_T, BL, BL + CHEEK_T, PLATE_T - 0.01, top + CHEEK_H))  # end stop
        cut(b, cyl((x, HOLE_Y), INSERT_D, top - INSERT_DEPTH, top + 1))
    for xt in (x0 + TAB / 2, x1 - TAB / 2):
        c = (xt, BL / 2)
        cut(b, cyl(c, WOOD4, -1, PLATE_T + 1))
        cut(b, cyl(c, WOOD4, PLATE_T - (CSK4 - WOOD4) / 2, PLATE_T + 0.01, d1=CSK4))              # 90 deg countersink
    return b, xs

def boards(xs):
    """Reference boards + header + plugged Dupont housings (clearance check only)."""
    top = PLATE_T + BOSS_H
    r = None
    for x in xs:
        bd = rect(x - BW / 2, x + BW / 2, 0, BL, top, top + BT)
        u(bd, rect(x - 4, x + 4, 8, 20, top + BT, top + BT + 6))                   # LM393 + pot
        u(bd, rect(x - 5.2, x + 5.2, -24, 0, top + BT, top + BT + 2.6))             # pins + Dupont housings
        r = bd if r is None else u(r, bd)
    return r

PLACES = {5: (245.0 + PITCH / 2, 335.0), 4: (154.0 + PITCH / 2, 163.0)}   # x of the first board, y of the pin end

def place(body, n):
    """Local -> playfield: 180 deg about x (plate up against the underside, pin end toward +y), then move."""
    b = tbm.copy(body)
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0)); tbm.transform(b, m)
    x0, yp = PLACES[n]
    t = adsk.core.Matrix3D.create(); t.translation = V(MM(x0), MM(yp), MM(UNDER)); tbm.transform(b, t)
    return b

def build():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    out = {}
    for n in (5, 4):
        b, xs = make(n)
        name = "ir_rack_%d" % n
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        tmp = occ.component.bRepBodies.add(b)
        opts = des.exportManager.createSTLExportOptions(tmp, os.path.join(STL_DIR, name + ".stl"))
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        des.exportManager.execute(opts)
        occ.deleteMe()
        pb, pr = place(b, n), place(boards(xs), n)
        root.bRepBodies.add(pb).name = name
        root.bRepBodies.add(pr).name = name + " boards (ref)"
        out[n] = (pb, pr)
        bb = b.boundingBox
        print(name, "size %.1f x %.1f x %.1f" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10,
                                               (bb.maxPoint.z - bb.minPoint.z) * 10), "lumps", b.lumps.count)
    app.activeViewport.fit()
    return out

RACKS = build()
