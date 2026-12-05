# Ball shooter (plunger). Run inside Fusion 360: exec(open(r"C:\source\pinball\cad\plunger.py").read())
#
# How it works: an 8 mm rod runs through a sleeve in the front panel (D). Outside, a printed housing is screwed to D.
# A collar set-screwed to the rod sits inside the housing, with the main spring between the collar and the housing's
# end cap. Pull the knob -> the collar compresses the spring -> let go -> the rod shoots in until the collar hits the
# front panel (an O-ring on the rod there softens the stop).
# 2026-10-23: the tube was closed at both ends (base plate and cap), so the 14 mm collar and the spring could never be
# put inside it. The tube now runs open through the base plate: collar + spring go in from the panel side before the
# housing is screwed on, and the panel face (with the glued-in sleeve's end) is the stop.
# At rest the bare rod end sits 13 mm inside the panel, touching the ball; at full pull it retracts into the sleeve.
# Panel hole: 1/2" (12.7 mm), centre 15-1/2" from D's left end, 4-11/16" up (the cabinet artifact).
import adsk.core, adsk.fusion, math, os

STL_DIR = r"C:\source\pinball\stl"
ROD = 8.0
ROD_CLR = 8.8          # free-running hole
ROD_GRIP = 8.15        # collar / knob bore (set screw locks it)
INSERT = 4.0           # M3 heat-set insert hole
PANEL_T = 18.26          # 23/32" birch as measured
HOLE = 12.7

PLATE_T = 5.0          # 2026-11-30: 4 -> 5 (4 screws, the pull loads them in tension); TUBE_L lost 1 mm so the rod length holds
PLATE_X0, PLATE_Y = -28.0, 30.0                 # plate x -28..PLATE_R, y -30..+30 (top stays 7 mm under the glass-rail apron)
PLATE_R = 7.5          # plate stops 7.5 mm right of the axis: the gold corner trim's 24 mm leg covers the panel up to
                       # 18.3 mm of it (axis = 9/16" from the right seam = 32.6 mm from the outside corner)
SCREW_D = 3.8                                   # #6 pan-head
# 2026-11-30 (user): 2 screws not enough for a part that's yanked on -> 4. The tube is 30 OD now, so the screws moved out
# to clear its wall with their heads (8 mm). The old pair at (0, +-18) ends up under the plate; new ones are 6+ mm away.
SCREWS = [(0.0, 24.0), (0.0, -24.0), (-22.0, 11.0), (-22.0, -11.0)]
# 2026-11-30 REDESIGN (user): the 14 mm collar left 2.9 mm of wall, so a 5.6 mm M3 insert stuck out half way and the
# collar wouldn't go in the tube; half-height inserts stripped in PETG. Collar is 22 OD now (7 mm wall = full insert +
# the M3x6 set screw sits 1 mm UNDER the surface, nothing sticks out). Tube ID = 22 + 0.8. The cap end narrows on a
# 45 deg cone back to 15.8 so the old 14 mm spring spacer still seats there (and the cap prints without a bridge).
TUBE_OD, TUBE_ID, TUBE_L = 30.0, 22.8, 59.0      # spring chamber
# 2026-11-21: TUBE_ID 15.0 -> 15.8. The spring bought is uxcell 14 OD x 1.0 wire x 50 free; 15.0 left 0.5 mm a side
# (rubs once printed + the coil OD grows a little when compressed). 15.8 = the +0.8 drop-in rule. Walls still 3.1 mm.
SPACER_L = 6.0         # printed spring spacer at the cap end: 50 mm spring in ~51 mm of rest space had no preload,
                       # so the rod would float loose. 6 mm spacer -> ~5 mm preload; print a second one to stiffen the shot.
CAP_T = 4.0
SEAT_D = 15.8          # spacer seat at the cap end (old tube ID: the printed 14 mm spacers fit it)
# Window for the 1.5 mm hex key. 2026-11-30: the old one (z 16..54) didn't reach the collar's REST spot (screw z ~8), so
# a proud screw head hit its end. The screw is recessed now; the window covers the screw from rest to full pull anyway.
SLOT_W, SLOT_Z = 6.0, (1.5, 45.0)               # measured from the plate top
COLLAR_OD, COLLAR_L = 22.0, 12.0
SET_DEPTH = 1.0        # set-screw top under the collar surface (M3x6 on the rod: wall 6.9 - 6)
KNOB_D, KNOB_L, KNOB_BORE = 26.0, 30.0, 20.0
PULL = 25.0
TIP_INSIDE = 13.0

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
def zcyl(d, z0, z1, x=0.0, y=0.0, d1=None):
    return tbm.createCylinderOrCone(P(x, y, z0), MM(d / 2), P(x, y, z1), MM((d1 if d1 else d) / 2))
def xcyl(d, x0, x1, y=0.0, z=0.0):
    return tbm.createCylinderOrCone(P(x0, y, z), MM(d / 2), P(x1, y, z), MM(d / 2))

def make_housing():
    """Prints plate-down. z = 0 is the face against the panel."""
    b = rect(PLATE_X0, PLATE_R, -PLATE_Y, PLATE_Y, 0, PLATE_T)
    u(b, zcyl(TUBE_OD, PLATE_T - 0.01, PLATE_T + TUBE_L + CAP_T))
    cone = (TUBE_ID - SEAT_D) / 2
    cut(b, zcyl(TUBE_ID, -1, PLATE_T + TUBE_L - cone))       # open through the plate: collar + spring go in this end
    cut(b, zcyl(TUBE_ID, PLATE_T + TUBE_L - cone - 0.01, PLATE_T + TUBE_L, d1=SEAT_D))   # 45 deg into the spacer seat
    cut(b, zcyl(ROD_CLR, -1, PLATE_T + TUBE_L + CAP_T + 1))
    for x, y in SCREWS:
        cut(b, zcyl(SCREW_D, -1, PLATE_T + 1, x, y)); cut(b, zcyl(8.0, PLATE_T - 0.01, PLATE_T + 20, x, y))   # head clearance
    cut(b, rect(-SLOT_W / 2, SLOT_W / 2, 0, TUBE_OD, PLATE_T + SLOT_Z[0], PLATE_T + SLOT_Z[1]))              # set-screw window
    # small chamfer into the cap hole so the rod finds it
    cut(b, zcyl(ROD_CLR, PLATE_T + TUBE_L + CAP_T - 1.2, PLATE_T + TUBE_L + CAP_T + 0.01, d1=ROD_CLR + 2.4))
    return b

def make_sleeve():
    """Press/glue into the 1/2" hole in D. Plain tube so the playfield edge can butt the panel."""
    b = zcyl(HOLE - 0.15, 0, PANEL_T)
    cut(b, zcyl(ROD + 0.5, -1, PANEL_T + 1))
    return b

def make_collar():
    b = zcyl(COLLAR_OD, 0, COLLAR_L)
    cut(b, zcyl(ROD_GRIP, -1, COLLAR_L + 1))
    cut(b, xcyl(INSERT, 0, COLLAR_OD, 0, COLLAR_L / 2))          # M3 insert, radial, full 5.6 length flush with the OD
    return b

def make_spacer():
    """Washer-tube that sits between the spring and the housing's end cap (drop in before the spring)."""
    b = zcyl(14.0, 0, SPACER_L)                                   # unchanged 2026-11-30 (the printed ones are reused)
    cut(b, zcyl(ROD_CLR + 0.4, -1, SPACER_L + 1))
    return b

def make_knob():
    b = zcyl(KNOB_D, 0, KNOB_L - 4)
    u(b, zcyl(KNOB_D, KNOB_L - 4 - 0.01, KNOB_L, d1=KNOB_D - 6))   # rounded-off pull end
    cut(b, zcyl(ROD_GRIP, -1, KNOB_BORE))
    cut(b, xcyl(INSERT, 0, KNOB_D, 0, 9.0))
    for i in range(12):                                            # grip flutes
        a = 2 * math.pi * i / 12
        cut(b, zcyl(3.0, 2, KNOB_L - 6, (KNOB_D / 2 + 0.6) * math.cos(a), (KNOB_D / 2 + 0.6) * math.sin(a)))
    return b

def export(des, body, fname):
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(tbm.copy(body))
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
    parts = {"plunger_housing": make_housing(), "plunger_sleeve": make_sleeve(),
             "plunger_collar": make_collar(), "plunger_knob": make_knob(),
             "plunger_spring_spacer": make_spacer()}
    for n, b in parts.items():
        export(des, b, n + ".stl")
    # assembly preview (z = outward from the panel's outer face; panel = z -19..0)
    def place(b, dz, name):
        c = tbm.copy(b); m = adsk.core.Matrix3D.create(); m.translation = V(0, 0, MM(dz)); tbm.transform(c, m)
        root.bRepBodies.add(c).name = name
    root.bRepBodies.add(cut(rect(-40, 25, -60, 60, -PANEL_T, 0), zcyl(HOLE, -PANEL_T - 1, 1))).name = "Front panel D (ref)"
    place(parts["plunger_sleeve"], -PANEL_T, "Sleeve")
    place(parts["plunger_housing"], 0, "Housing")
    place(parts["plunger_collar"], 0, "Collar (at rest, against the panel)")
    rod_out = PLATE_T + TUBE_L + CAP_T + PULL + 3                    # knob face position at rest
    place(parts["plunger_knob"], rod_out, "Knob")
    rod_len = TIP_INSIDE + PANEL_T + rod_out + KNOB_BORE
    root.bRepBodies.add(zcyl(ROD, -PANEL_T - TIP_INSIDE, -PANEL_T - TIP_INSIDE + rod_len)).name = "8 mm rod (cut to %.0f)" % rod_len
    app.activeViewport.fit()
    print("rod length %.0f mm; housing sticks out %.0f mm, knob end %.0f mm from the panel"
          % (rod_len, PLATE_T + TUBE_L + CAP_T, rod_out + KNOB_L))
    rest = PLATE_T + TUBE_L - COLLAR_L - SPACER_L - 3.0   # 3 = O-ring bumper between collar and panel
    print("spring space at rest %.1f mm, at full pull %.1f mm (50 mm spring: preload %.1f, compressed %.1f)"
          % (rest, rest - PULL, 50 - rest, 50 - rest + PULL))

build()
