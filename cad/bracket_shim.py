# Tabletop pinball - shim under the flipper solenoid bracket flange.
# Run via fusion_execute: exec(open(r"C:\source\pinball\cad\bracket_shim.py").read())
# Why: flipper_v2.py assumes a 3/4" (19.05 mm) playfield, but the birch is 23/32" (18.26 mm). The bushing/crank stack
# hangs from the board TOP and the bracket hangs from the board BOTTOM, so on 23/32" ply the solenoid would sit 0.8 mm
# too close to the board and the link would no longer line up with the plunger's 2.5 mm slot. This shim goes between
# the bracket flange and the board to put it back. Same footprint as the bracket's board face (wall top 6 + flange 14 = 20 wide) with the 3 screw holes
# (spots from flipper_v2.py / artifacts/install_guide/k.json). Left bracket as printed; right bracket: flip the shim over.
import adsk.core, adsk.fusion, os

STL_DIR = r"C:\source\pinball\stl"
SHIM_T = 0.8                      # 19.05 - 18.26 = 0.79; 4 layers at 0.2 mm
E1A, E1B = -8.0, 47.6             # flange ends (WALL_EXT past each end of the 39.6 mm solenoid frame)
FLANGE_W = 14.0
WALL_T = 6.0
W = WALL_T + FLANGE_W            # wall top + flange both touch the board
HY = WALL_T + FLANGE_W / 2        # hole line from the wall-side edge
SPOTS = [-3.3, 17.3, 40.4]        # wood screw positions along the flange
HOLE_D = 3.8                      # #6 screw clearance

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
tbm = adsk.fusion.TemporaryBRepManager.get()

def run(_context=None):
    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    L = E1B - E1A
    obb = adsk.core.OrientedBoundingBox3D.create(P(L / 2, W / 2, SHIM_T / 2), adsk.core.Vector3D.create(1, 0, 0),
                                                 adsk.core.Vector3D.create(0, 1, 0), MM(L), MM(W), MM(SHIM_T))
    b = tbm.createBox(obb)
    for s in SPOTS:
        c = tbm.createCylinderOrCone(P(s - E1A, HY, -1), MM(HOLE_D / 2), P(s - E1A, HY, SHIM_T + 1), MM(HOLE_D / 2))
        tbm.booleanOperation(b, c, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    body = des.rootComponent.bRepBodies.add(b)
    body.name = "Bracket shim"
    opts = des.exportManager.createSTLExportOptions(body, os.path.join(STL_DIR, "flipper_bracket_shim.stl"))
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    des.exportManager.execute(opts)
    bb = body.boundingBox
    print("shim %.1f x %.1f x %.2f mm, holes at %s" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10,
                                                      (bb.maxPoint.z - bb.minPoint.z) * 10, [round(s - E1A, 1) for s in SPOTS]))
