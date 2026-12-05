# Printable cut template for the IEC power inlet (EPLZON C14 + switch + fuse) in back panel E. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\inlet_template.py").read())
# Coordinates (mm), looking at the BACK of the machine: x = in from the cabinet's outside corner on the PLAYER'S RIGHT
# (side C's outer face), y = up from the table, z = out of E's back face (z < 0 is inside the wood).
# E's ends are hidden behind the sides, so the template references the outside corner (lip on side C) + the table
# (plate's bottom edge stands on it).
# Placement (2026-10-26): centre 3-3/4" in, 4-1/2" up. Measured inside E: bottom pocket mouths top out ~2.4" above
# E's bottom edge (right under this spot), end pockets at ~1-3/4" and 5-1/2" up next to the side, corner block
# 1-1/2" square x 3" tall. At 4-1/2" the lower ear nut sits ~1/2" above the pocket mouth.
# Inlet (calipers): body 47.3 x 27.1, flange hexagon 59.3 across the flats x 48.7 through the ears, ear holes
# ~3.4 mm on 39.3 mm centres (vertical). Mounts with 2 x M3x25 through-bolts + nylon lock nuts inside (25 tested OK 2026-10-26).
# Corner holes are 3/8" (jigsaw blade start), TANGENT to the cutout edges: no overcut past the flange; file the
# 4 small corner nubs square afterwards.
# Prints outside-face down (exported flipped), lip up, no supports.
import adsk.core, adsk.fusion, math, os

STL_DIR = r"C:\source\pinball\stl"
IN = 25.4
PLY = 18.26
CX, CY = 3.75 * IN, 4.5 * IN
CUT_W, CUT_H = 47.6, 27.4            # body 47.3 x 27.1 + 0.3
EAR_DY = 39.3 / 2
BIT_38 = 9.53 + 0.35                 # 3/8" bit guide
BIT_964 = 3.57 + 0.4                 # 9/64" bit guide (prints a touch small)
RING_OD = BIT_38 + 5.0
PLATE_T = 8.0                        # guide length
LIP_T, LIP_D = 4.0, 12.0             # lip that wraps around side C's outer face
PX1, PY1 = 135.0, CY + EAR_DY + 14.0 # plate extent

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
def cyl(c, d, z0, z1): return tbm.createCylinderOrCone(P(c[0], c[1], z0), MM(d / 2), P(c[0], c[1], z1), MM(d / 2))

CX0, CX1, CY0, CY1 = CX - CUT_W / 2, CX + CUT_W / 2, CY - CUT_H / 2, CY + CUT_H / 2
R38 = 9.53 / 2
CORNERS = [(CX0 + R38, CY0 + R38), (CX1 - R38, CY0 + R38), (CX0 + R38, CY1 - R38), (CX1 - R38, CY1 - R38)]
EARS = [(CX, CY - EAR_DY), (CX, CY + EAR_DY)]

def make():
    b = rect(0, PX1, 0, PY1, 0, PLATE_T)
    cut(b, rect(16, PX1 - 14, 14, CY0 - 16, -1, PLATE_T + 1))           # lightening window (L-frame below the pad)
    u(b, rect(-LIP_T, 0, 0, PY1, -LIP_D, PLATE_T))                       # lip on side C's outer face
    cut(b, rect(CX0, CX1, CY0, CY1, -1, PLATE_T + 1))                     # trace window = the cutout outline
    for c in CORNERS: u(b, cyl(c, RING_OD, 0, PLATE_T))
    for c in CORNERS: cut(b, cyl(c, BIT_38, -1, PLATE_T + 1))
    for c in EARS:
        cut(b, cyl(c, BIT_964, -1, PLATE_T + 1))
        cut(b, tbm.createCylinderOrCone(P(c[0], c[1], PLATE_T - 1.5), MM(BIT_964 / 2), P(c[0], c[1], PLATE_T + 0.01), MM(3.0)))
    return b

def refs():
    """E's back corner, side C, and the inlet in place (for the screenshot check only)."""
    e = rect(PLY, 16 * IN + PLY, PLY, 11 * IN + PLY, -PLY, 0)
    side = rect(0, PLY, 0, 11 * IN + PLY, -300, 0)
    cut(e, rect(CX0, CX1, CY0, CY1, -PLY - 1, 1))
    body = rect(CX - 47.3 / 2, CX + 47.3 / 2, CY - 27.1 / 2, CY + 27.1 / 2, -40, 0)
    pocket = rect(PLY + 4 * IN - 5, PLY + 4 * IN + 5, PLY, PLY + 2.4 * IN, -PLY - 2, -PLY)   # bottom pocket mouth zone
    return e, side, body, pocket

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
    for name, b in zip(("E (ref)", "Side C (ref)", "Inlet body (ref)", "Bottom pocket mouth (ref)"), refs()):
        root.bRepBodies.add(b).name = name
    t = make()
    root.bRepBodies.add(t).name = "Inlet template"
    export(des, t, "template_inlet.stl")
    app.activeViewport.fit()
    bb = t.boundingBox
    print("size mm: %.1f x %.1f x %.1f" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10,
                                          (bb.maxPoint.z - bb.minPoint.z) * 10), "vol cm3 %.1f" % t.volume, "lumps", t.lumps.count)
    print("ears", EARS, "corners", CORNERS)
    print("lower ear above E bottom %.1f mm, cut bottom above E bottom %.1f mm, pocket top %.1f" %
          (EARS[0][1] - PLY, CY0 - PLY, 2.4 * IN))

build()
