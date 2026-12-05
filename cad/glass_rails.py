# Glass rails (G), lockdown bar (H) and their jigs (2026-11-17). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\glass_rails.py", encoding="utf-8").read())
# cad/check_glass_rails.py places all of it in the whole-machine model and checks for collisions.
#
# THE ACRYLIC TOP (1/8" clear, 15-15/16 x 30-11/16) lies on the G rails, its top 1/16" under the side tops, so the gold
#   side rails' 9 mm lips hang over its edges. It slides in from the front, and the lockdown bar traps its front edge.
#
# G GLASS RAIL PIECE (x10, black PETG, A1 mini): 5 per side, 148 long, 12 deep (into the cabinet), 14 tall. They hang
#   on #6 x 1/2" pan-head screws in the side's inside face through 2 keyhole slots each, NO tools: to take one off,
#   push it 8 mm toward the back and pull it straight off the screw heads. Gravity (the top slopes down toward the
#   front) keeps each piece pushed forward onto its screws. They have to come off before the playfield can lift out:
#   they stick 12 mm over the playfield's edge. The slots run along the piece (not up/down) because the side rail's lip
#   above leaves no room to lift a piece. The piece is the same upside down, so every piece fits either wall; the
#   small dimple in one end face is the FRONT.
#   Keyhole (screw head <= 7.4 across, <= 2.8 tall): 2.6 neck plate with a 4.0 slot, a 3.4 deep x 8.4 channel behind it,
#   8.4 entry hole 8 mm in front of the rest point. The head stands 3.0 off the wall (set with the feeler).
#   Print back face (the wall side) down: the slot is open to the bed and the channel roof bridges 8.4. No supports.
# JIG_G_SCREWS (x1, any colour): sits on the side's top edge (bare: before the gold side rails go on, or take them
#   off) with its inner leg against the inside face; 2 guide holes for a 3/32" bit at the 2 screw spots of one rail
#   piece, 11.76 mm under the top edge (3/16" + 7 mm). Its front end goes on the pencil mark for each piece.
# G_FEELER (x1): a 3.0 mm fork. Slide it round the screw under the head and drive the screw until the head just
#   touches it.
# LOCKDOWN BAR (wood): a 1x2 (3/4 x 1-1/2) lying on the side tops across the front, 17-1/2 long (flush with both
#   outside faces), its front edge bevelled 6.4 deg so it stands plumb with the cabinet front, PLUS an apron board
#   (3/4 x 2-1/16 x 15-3/8) glued + screwed to that front edge, hanging down the front panel D between the two gold
#   corner trims. Two 1/4-20 male thumb knobs (1-1/4" stud) go through 5/16" holes in the apron into 1/4-20 brass
#   threaded inserts (<= 1/2" long) in D's FACE (a ply face, not an edge: an insert in the 18 mm edge of the side
#   panel would split it). Knobs out -> bar off -> acrylic slides out forward.
# JIG_APRON (x1): caps the end of the loose apron board; guide hole for a 3/32" pilot at the knob spot (23 mm from the
#   end, 41.2 mm under the top edge), then drill the 5/16" through on the pilot. Flip the board end for end (the hole
#   goes through, so front/back doesn't matter) for the other end.
# TRANSFER_BUSHING (x1): fits the apron's 5/16" hole and guides a 3/32" bit, so the bar (clamped in place on the
#   cabinet) is the jig for the insert pilots in D. Then the insert's own drill size follows each pilot.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

PHI = math.atan((CAB_HB - CAB_HF) / CAB_CL)
CP, SP = math.cos(PHI), math.sin(PHI)
GLASS_T = 3.18                       # 1/8" acrylic
TOP_DROP = 3 / 16 * IN               # side top -> acrylic underside = G top (perpendicular to the slope)
# G piece
GL, GD, GH = 148.0, 12.0, 14.0
G_GAP = 3.0
G_S0 = CAB_T / CP + 2.0              # first piece starts 2 mm behind the front panel D (D's top is only 1/4" under the side top)
G_S = [G_S0 + k * (GL + G_GAP) for k in range(5)]     # front end of each piece, along the top edge from the cabinet front
REST = (30.0, 118.0)                 # screw rest points along the piece
SLIDE = 8.0                          # entry hole is this far in front of the rest point
SLOT_W, HEAD_D, NECK_T, CHAN_T = 4.0, 8.4, 2.6, 3.4
SCREW_DEPTH = TOP_DROP + GH / 2      # screw centre under the side top (perpendicular) = 11.76
# lockdown bar
BAR_T, BAR_D = 0.75 * IN, LOCKDOWN_W
APRON_T, APRON_IN = 0.75 * IN, 27.0  # apron thickness; it stops 27 mm in from each outside face (corner trim leg 24 + 2.6)
KNOB_X, KNOB_DROP = 50.0, 22.0       # insert centre: in from the outside face, under the side top (at the front)
APRON_DROP = 34.0                    # apron bottom under the side top (plunger plate top is 46 under)
BAR_TOP_FRONT = BAR_T / CP           # bar top at the front face (bar lies on the slope, front edge bevelled plumb)
APRON_H = BAR_TOP_FRONT + APRON_DROP
APRON_L = CAB_W - 2 * APRON_IN
HOLE_IN_APRON = (KNOB_X - APRON_IN, BAR_TOP_FRONT + KNOB_DROP)     # from the apron's end, under its top edge

def g_piece():
    """Print frame: x along the piece (0 = front end), y across its height (0..GH), z from the wall face (bed) inward."""
    g = rect(0, GL, 0, GH, 0, GD)
    yc = GH / 2
    for xr in REST:
        xe = xr - SLIDE
        cut(g, rect(xe, xr, yc - SLOT_W / 2, yc + SLOT_W / 2, -1, NECK_T + 0.01))        # neck slot
        cut(g, zcyl(SLOT_W, -1, NECK_T + 0.01, xr, yc))
        cut(g, rect(xe, xr, yc - HEAD_D / 2, yc + HEAD_D / 2, NECK_T, NECK_T + CHAN_T))  # head channel
        cut(g, zcyl(HEAD_D, NECK_T, NECK_T + CHAN_T, xr, yc))
        cut(g, zcyl(HEAD_D, -1, NECK_T + CHAN_T, xe, yc))                                 # entry hole
    cut(g, cyl((-1, yc, GD / 2), (2.0, yc, GD / 2), 3.0))                                 # FRONT dimple
    return g

def jig_g():
    """Print frame: top plate on the bed (z 0..4), legs up. y = 0 is the wall's inside face, wall at y < 0.
    In use: depth under the side top = z - 4."""
    W_ = CAB_T + 0.8
    L_ = REST[1] + 22.0
    j = rect(0, L_, -W_ - 4, 8, 0, 4)                         # top plate
    u(j, rect(0, L_, 0, 8, 3.99, 4 + SCREW_DEPTH + 10))      # inner leg (guide)
    u(j, rect(0, L_, -W_ - 4, -W_, 3.99, 12))                # outer leg
    for xr in REST:
        cut(j, cyl((xr, -1, 4 + SCREW_DEPTH), (xr, 9, 4 + SCREW_DEPTH), 2.8))
    return j

def g_feeler():
    f = rect(0, 40, 0, 14, 0, 3.0)
    cut(f, rect(-1, 20, 7 - 2.2, 7 + 2.2, -1, 4))
    cut(f, zcyl(4.4, -1, 4, 20, 7))
    return f

def jig_apron():
    """Print frame: face plate on the bed (z 0..8), the apron's face at z = 8. x = 0 is the apron's end (apron x > 0),
    y = 0 its top edge (apron y < 0)."""
    hx, hy = HOLE_IN_APRON
    j = rect(-4, hx + 17, -hy - 14, 4, 0, 8)                 # face plate
    u(j, rect(-4, hx + 17, 0, 4, 7.99, 8 + 10))              # lip on the top edge
    u(j, rect(-4, 0, -hy - 14, 4, 7.99, 8 + 10))             # lip on the end
    cut(j, zcyl(2.8, -1, 9, hx, -hy))
    return j

def transfer_bushing():
    b = zcyl(13.0, 0, 2.0)
    u(b, zcyl(7.94 - 0.3, 1.99, 2.0 + APRON_T))
    cut(b, zcyl(2.8, -1, APRON_T + 3))
    return b

PARTS = {"glass_rail_g": g_piece, "jig_g_screws": jig_g, "g_feeler": g_feeler, "jig_apron": jig_apron,
         "transfer_bushing": transfer_bushing}

def build():
    app, des, root = new_doc()
    out = {}
    for n, f in PARTS.items():
        b = f(); show(root, b, n); export(des, b, n + ".stl")
        out[n] = (size(b), b.lumps.count)
    out["marks"] = ["%.1f mm" % s for s in G_S]
    out["apron hole"] = HOLE_IN_APRON
    return out

if not globals().get("GR_NO_BUILD"):
    result = build()
