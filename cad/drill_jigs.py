# Printable drill guides for the playfield top. Run inside Fusion 360: exec(open(r"C:\source\pinball\cad\drill_jigs.py").read())
# Coordinates are playfield mm (layout/layout_locked.json): x across from the left edge, y up the table, z = 0 on the top face.
# jig_flipper_left:  hooks over the bottom-left corner of the bare board; guides the left 3/4" hole + its 1/16" pilot.
# jig_flipper_right: peg drops into the finished left hole, fence on the bottom edge; guides the right hole + pilot.
# Both print plate-down (exported flipped), no supports.
import adsk.core, adsk.fusion, math, os, json

STL_DIR = r"C:\source\pinball\stl"
LAY = json.load(open(r"C:\source\pinball\layout\layout_locked.json", encoding="utf-8"))

PLATE_T = 10.0        # guide length for the bits
FENCE_D = 10.0        # how far the fences / peg reach down past the top face
FENCE_T = 4.0
RAIL_T = 5.0          # frame thickness; flush with the boss tops so the jig prints flat, top-down
BIG_HOLE = 19.05 + 0.4  # 3/4" bit guide
PILOT = 2.0             # 1/16" bit guide (prints a touch small)
PEG_D = 19.05 - 0.3
HUB_OD = 34.0
PILOT_AT = 45.0         # pilot on the bat-rest line, same as the drill template / placement template
STRUT = 14.0

FL = LAY["flippers"]
L_P, R_P = FL["left"]["pivot"], FL["right"]["pivot"]
def pilot(f):
    a = math.radians(f["rest_deg"])
    return (f["pivot"][0] + PILOT_AT * math.cos(a), f["pivot"][1] + PILOT_AT * math.sin(a))
L_PIL, R_PIL = pilot(FL["left"]), pilot(FL["right"])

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
def bar(a, b, w, z0, z1):
    """Strut of width w from point a to point b (plan view)."""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
    obb = adsk.core.OrientedBoundingBox3D.create(P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2),
                                                 V(dx / L, dy / L, 0), V(-dy / L, dx / L, 0), MM(L + w), MM(w), MM(z1 - z0))
    return tbm.createBox(obb)
def cyl(c, d, z0, z1): return tbm.createCylinderOrCone(P(c[0], c[1], z0), MM(d / 2), P(c[0], c[1], z1), MM(d / 2))

def guides(body, hub, pil):
    u(body, cyl(hub, HUB_OD, 0, PLATE_T)); u(body, cyl(pil, 11, 0, PLATE_T))
    u(body, bar(hub, pil, 10, PLATE_T - RAIL_T, PLATE_T))
    cut(body, cyl(hub, BIG_HOLE, -1, PLATE_T + 1)); cut(body, cyl(pil, PILOT, -1, PLATE_T + 1))
    # countersink-style lead-in on the pilot so the tiny bit finds it
    cut(body, tbm.createCylinderOrCone(P(pil[0], pil[1], PLATE_T - 1.5), MM(PILOT / 2), P(pil[0], pil[1], PLATE_T + 0.01), MM(2.5)))
    return body

def make_left():
    hub, pil = L_P, L_PIL
    x_end = max(hub[0] + HUB_OD / 2, pil[0] + 5.5)
    b = rect(0, x_end, 0, STRUT, PLATE_T - RAIL_T, PLATE_T)                                   # bottom rail
    u(b, rect(0, STRUT, 0, hub[1] + HUB_OD / 2, PLATE_T - RAIL_T, PLATE_T))                     # left rail
    u(b, rect(-FENCE_T, x_end, -FENCE_T, 0, -FENCE_D, PLATE_T))                 # bottom fence
    u(b, rect(-FENCE_T, 0, -FENCE_T, hub[1] + HUB_OD / 2, -FENCE_D, PLATE_T))   # left fence
    u(b, bar((STRUT / 2, hub[1]), hub, STRUT, PLATE_T - RAIL_T, PLATE_T))                       # left rail -> hub
    u(b, bar((hub[0], STRUT / 2), hub, STRUT, PLATE_T - RAIL_T, PLATE_T))                       # bottom rail -> hub
    u(b, bar((pil[0], STRUT / 2), pil, 10, PLATE_T - RAIL_T, PLATE_T))                          # bottom rail -> pilot
    u(b, bar((STRUT / 2, STRUT / 2), hub, STRUT, PLATE_T - RAIL_T, PLATE_T))                    # diagonal brace
    return guides(b, hub, pil)

def make_right():
    hub, pil, peg = R_P, R_PIL, L_P
    x0, x1 = peg[0] - PEG_D / 2 - 4, hub[0] + HUB_OD / 2
    b = rect(x0, x1, 0, STRUT, PLATE_T - RAIL_T, PLATE_T)                                       # bottom rail
    u(b, rect(x0, x1, -FENCE_T, 0, -FENCE_D, PLATE_T))                           # bottom fence
    u(b, cyl(peg, PEG_D + 10, 0, PLATE_T))                                       # peg collar
    u(b, cyl(peg, PEG_D, -FENCE_D, 0))                                           # peg into the left flipper hole
    u(b, tbm.createCylinderOrCone(P(peg[0], peg[1], -FENCE_D - 1.5), MM(PEG_D / 2 - 1.2), P(peg[0], peg[1], -FENCE_D + 0.01), MM(PEG_D / 2)))
    cut(b, cyl(peg, 7, -FENCE_D - 2, PLATE_T + 1))                                # sight hole
    u(b, bar(peg, hub, STRUT, PLATE_T - RAIL_T, PLATE_T))                                        # peg -> hub
    u(b, bar((peg[0], STRUT / 2), peg, STRUT, PLATE_T - RAIL_T, PLATE_T))                        # bottom rail -> peg
    u(b, bar((hub[0], STRUT / 2), hub, STRUT, PLATE_T - RAIL_T, PLATE_T))                        # bottom rail -> hub
    u(b, bar((pil[0], STRUT / 2), pil, 10, PLATE_T - RAIL_T, PLATE_T))                           # bottom rail -> pilot
    return guides(b, hub, pil)

def export(des, body, fname):
    b = tbm.copy(body)
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0)); tbm.transform(b, m)  # plate-down
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(b)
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
    board = rect(0, 406, 0, 300, -19.05, 0)
    cut(board, cyl(L_P, 19.05, -20, 1))
    root.bRepBodies.add(board).name = "Playfield corner (ref)"
    jl, jr = make_left(), make_right()
    root.bRepBodies.add(jl).name = "Jig flipper L"
    root.bRepBodies.add(jr).name = "Jig flipper R"
    export(des, jl, "jig_flipper_left.stl")
    export(des, jr, "jig_flipper_right.stl")
    app.activeViewport.fit()
    for n, j in (("L", jl), ("R", jr)):
        bb = j.boundingBox
        print(n, "size mm: %.0f x %.0f x %.0f" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10, (bb.maxPoint.z - bb.minPoint.z) * 10),
              "vol cm3 %.1f" % j.volume)
    print("pilots", L_PIL, R_PIL)

build()
