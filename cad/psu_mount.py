# Printable base plate for the 24 V supply (Mean Well LRS-350-24) on the cabinet floor. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\psu_mount.py").read())
# Supply (Mean Well drawing LRS-350-SPEC case 207A, matched by calipers 2026-10-26): 215 x 115 x 30, bottom
# 4 x M4 on a 150 x 50 rectangle, 32.5 from the terminal end and from each long side, screws max 3 mm into the case.
# Fan on the top face blows DOWN into the case; air leaves through the slots on both long sides -> keep WALL_GAP
# clear between the supply and side panel C.
# Placement: back-right corner of the floor, fan up, terminal end toward back panel E (the inlet is above it),
# +V terminals on the side-wall side. Fusion check (cad/check_inlet.py style): lowest thing above = saucer bracket,
# ~60 mm above the supply's top.
# Coordinates (mm): u = along the supply from its terminal end (u < 0 toward E), v = across from the long side
# facing the cabinet's middle (v = 115 is the side facing the side wall), z = up from the cabinet floor.
# Mounting: 4 x M4x8 up through the plate into the supply (head in a counterbore underneath, 2.8 mm into the case),
# then 4 x #6x1/2" pan heads through the end tabs into the floor. Locating: the foot touches the side wall; the
# terminal-end tabs sit 1-1/2" from E (clear of the 2x2 corner block).
# Prints as modelled (floor face on the bed), no supports.
import adsk.core, adsk.fusion, math, os

STL_DIR = r"C:\source\pinball\stl"
L, Wd = 215.0, 115.0
HOLES_U, HOLES_V = (32.5, 182.5), (32.5, 82.5)
T_BAR = 9.5                          # supply rests on the cross bars
WEB = 5.2                            # under the M4 head -> M4x8 goes 8 - 5.2 = 2.8 mm into the case (max 3)
M4_CLR, HEAD_D = 4.5, 8.8            # counterbore fits a pan or socket head
T_RAIL, T_TAB = 6.0, 5.0
TAB_L = 16.0
WOOD6 = 4.0                          # #6 clearance
E_GAP = TAB_L + 1.5 * 25.4           # supply terminal end -> back panel E: tab ends 1-1/2" from E (a finger to E made
                                     # the plate 286 long, too long for the 256 bed)
WALL_GAP = 20.0                      # supply long side -> side panel C (exhaust slots)
BLOCK = 38.1                         # 2x2 corner block (1-1/2" square) in the E / side corner

def MM(v): return v / 10.0
def P(x, y, z=0.0): return adsk.core.Point3D.create(MM(x), MM(y), MM(z))
def V(x, y, z=0.0): return adsk.core.Vector3D.create(x, y, z)
tbm = adsk.fusion.TemporaryBRepManager.get()
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
def u_(a, b): tbm.booleanOperation(a, b, UNION); return a
def cut(a, b): tbm.booleanOperation(a, b, DIFF); return a
def rect(x0, x1, y0, y1, z0, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(1, 0, 0), V(0, 1, 0),
                                                 MM(x1 - x0), MM(y1 - y0), MM(z1 - z0))
    return tbm.createBox(obb)
def cyl(c, d, z0, z1): return tbm.createCylinderOrCone(P(c[0], c[1], z0), MM(d / 2), P(c[0], c[1], z1), MM(d / 2))

TABS = [(-TAB_L / 2, v) for v in HOLES_V] + [(L + TAB_L / 2, v) for v in HOLES_V]

def make():
    b = None
    for hu in HOLES_U:                                                     # cross bars under each M4 pair
        bar = rect(hu - 10, hu + 10, 12, Wd - 12, 0, T_BAR)
        b = bar if b is None else u_(b, bar)
    for hv in HOLES_V:                                                     # rails along the M4 lines, out to the tabs
        u_(b, rect(-TAB_L, L + TAB_L, hv - 8, hv + 8, 0, T_RAIL))
    for c in TABS:
        u_(b, rect(c[0] - TAB_L / 2, c[0] + TAB_L / 2, c[1] - 10, c[1] + 10, 0, T_TAB))
    u_(b, rect(HOLES_U[1] - 8, HOLES_U[1] + 8, Wd - 12, Wd + WALL_GAP, 0, T_TAB))   # foot: its end touches the side wall
    for hu in HOLES_U:
        for hv in HOLES_V:
            cut(b, cyl((hu, hv), M4_CLR, -1, T_BAR + 1))
            cut(b, cyl((hu, hv), HEAD_D, -1, T_BAR - WEB))
    for c in TABS: cut(b, cyl(c, WOOD6, -1, T_TAB + 1))
    return b

def refs():
    psu = rect(0, L, 0, Wd, T_BAR, T_BAR + 30)
    e = rect(-E_GAP - 18.26, -E_GAP, -100, Wd + WALL_GAP + 18.26, 0, 280)
    side = rect(-E_GAP - 18.26, 300, Wd + WALL_GAP, Wd + WALL_GAP + 18.26, 0, 280)
    blk = rect(-E_GAP, -E_GAP + BLOCK, Wd + WALL_GAP - BLOCK, Wd + WALL_GAP, 0, 3 * 25.4)
    return psu, e, side, blk

def build():
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = adsk.fusion.Design.cast(app.activeProduct)
    des.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = des.rootComponent
    p = make()
    for name, r in zip(("LRS-350 (ref)", "E (ref)", "Side C (ref)", "Corner block (ref)"), refs()):
        root.bRepBodies.add(r).name = name
        c = tbm.copy(r); tbm.booleanOperation(c, p, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        print("plate x %s overlap: %.2f mm3" % (name, sum(l.volume for l in c.lumps) * 1000 if c.lumps.count else 0.0))
    root.bRepBodies.add(p).name = "PSU plate"
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(tbm.copy(p))
    opts = des.exportManager.createSTLExportOptions(tmp, os.path.join(STL_DIR, "psu_plate.stl"))
    opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    des.exportManager.execute(opts)
    occ.deleteMe()
    app.activeViewport.fit()
    bb = p.boundingBox
    print("size mm: %.1f x %.1f x %.1f" % ((bb.maxPoint.x - bb.minPoint.x) * 10, (bb.maxPoint.y - bb.minPoint.y) * 10,
                                          (bb.maxPoint.z - bb.minPoint.z) * 10), "vol cm3 %.1f" % p.volume, "lumps", p.lumps.count)

build()
