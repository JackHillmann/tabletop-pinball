# Pop bumper (x3, identical). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\pop_bumper.py").read())
#
# How it works (same idea as a real pop bumper, built from printed parts + one of our 12 V solenoids):
#   * BODY: fixed post in the middle (light-pipe core + decorative cap). 2 M3 inserts; M3 x 25 up from under the playfield.
#   * COLLAR + SKIRT: the skirt is a loose disc resting on a thin collar around the body's base. A ball pushing on the
#     skirt's edge tips it a few degrees over the collar's rim; gravity drops it back flat.
#   * CONTACT SWITCH: an M3 x 20 screw hangs from a boss under the skirt, down through the playfield, through the
#     middle of two M6 washers held apart in two printed CONTACT PLATES (each washer has a ring terminal clamped on
#     it). Tip the skirt any direction -> the screw swings over and touches both washers -> switch closed -> the ESP32
#     fires the coil. Nothing to preload, so the skirt sits flat.
#   * RING: rides 2 M3 x 60 countersunk screws ("rods") that go down through the playfield to the YOKE on the
#     solenoid's plunger tip. Fire the coil -> plunger pulls 12 mm down -> the ring slams down on the ball's upper side
#     and throws it away from the bumper. The solenoid's built-in spring lifts it back.
#   * BRACKET: hangs the solenoid vertically under the bumper (2 x #6 x 1/2" into the playfield underside, 2 x M4 x 8
#     into the solenoid).
#   (make_piston / make_switch_holder / make_skirt_v1 are the old microswitch design, kept for reference, not printed.)
# Bumper-local frame: bumper centre at (0,0), playfield top z = 0. Rods on the x axis, switch stem on +y, bracket on -y.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

CORE_D, CORE_H, LIGHT_D = 24.0, 30.0, 8.0
CAP_D, CAP_T = 52.0, 6.0
SKIRT_OD, SKIRT_ID, SKIRT_T = 60.0, 29.0, 3.0           # 2.5 mm of slide each way around the core
RING_OD, RING_ID, RING_T, RING_REST = 68.0, 28.0, 4.0, 20.0   # ring bottom 20 mm up at rest, 8 mm when fired
ROD_R, ROD_HOLE_PF, ROD_HOLE_SKIRT = 22.0, 5.0, 8.0
STEM_R, STEM_D, STEM_HOLE = 20.0, 6.0, 11.0
STEM_BOTTOM = UNDER - 14.0                               # cone tip height
PISTON_D, PISTON_H = 13.0, 17.6                          # 2026-10-16: was 9 tall and ended 2 mm INSIDE the tube, so the switch
                                                         # lever hit the tube rim before it reached the click point; now it sticks
TUBE_LEN = 11.0                                          # 4 mm out below the tube, and the longer guide stops it tipping
PISTON_BORE = PISTON_D + 1.3                              # 2026-10-16: was +0.5 and the printed piston scraped and stuck
PIN_Z = -34.0                                            # yoke cross-pin height at rest (keeps the yoke clear of the light)
BODY_PILOT_R = 8.0           # 2026-10-23: M3 heat-set inserts (were #4 pilots at 7): 2 mm of plastic to the light pipe and
                             # to the outside. M3 x 25 up through the playfield.

NUT_T, NUT_D = 2.4, 6.35                                  # plain M3 nut (across corners), drawn as a cylinder
def rods_with_nuts():
    """Reference hardware for the guide/planner: the two M3 x 60 countersunk rods at their rest position, each with 3 nuts:
    a plain one tight under the ring (the heads only stop the ring going up), and a nylon lock nut each side of the yoke bar."""
    top = RING_REST + RING_T
    out = None
    for x in (-ROD_R, ROD_R):
        r = u(zcyl(3.0, top - 60, top, x, 0), zcyl(6.0, top - 1.7, top, x, 0, d1=3.0))
        for z0 in (RING_REST - NUT_T, YOKE_Z0 + 6, YOKE_Z0 - NUT_T):
            u(r, zcyl(NUT_D, z0, z0 + NUT_T, x, 0))
        out = r if out is None else u(out, r)
    return out

def make_body():
    b = u(zcyl(CORE_D, 0, CORE_H), zcyl(CAP_D, CORE_H - 0.01, CORE_H + CAP_T))
    cut(b, zcyl(LIGHT_D, -1, CORE_H + CAP_T - 1.2))        # light pipe, closed 1.2 mm skin on top (print in white)
    for x in (-BODY_PILOT_R, BODY_PILOT_R): cut(b, zcyl(4.0, -1, 7.0, x, 0))     # M3 insert holes
    return b

# 2026-10-19 CONTACT SWITCH (replaces the piston + funnel + microswitch, which needed sideways-to-down force through
# PETG friction and a switch set to a fraction of a mm; on the bench only a straight-down push ever clicked it).
# Like a real pop bumper the skirt now ROCKS instead of sliding: it sits on a COLLAR ring (r 15) around the core with its
# rim 2 mm off the playfield. A ball pushes the near rim down, the skirt tips, and an M3 x 20 screw hanging from its boss
# swings sideways ~24 mm x the tilt. The screw is the moving contact: it touches two stacked M6 washers (the CONTACT
# plates, screwed to the underside) and shorts them. Gravity drops the skirt flat again, so nothing needs re-centring.
# Each washer has a 1/4" ring terminal clamped under it (no solder). Gap at rest = (6.4 - 3) / 2 = 1.7 mm = ~4 deg of tilt;
# the rim can drop 2 mm = ~7.6 deg, so a hit always reaches the washers.
COLLAR_OD, COLLAR_ID, COLLAR_H = 30.0, 24.4, 2.0
SKIRT_BORE = 25.2                                        # 0.6 mm clear of the core: room to tip without binding
BOSS_D, BOSS_BOT, PILOT_D, PILOT_DEEP = 6.0, -16.0, 2.6, 9.0   # M3 x 20 self-taps 8-9 mm up into the boss from below
W_POCKET, W_DEEP, RT_POCKET, RT_DEEP = 12.2, 1.3, 13.6, 0.8   # M6 washer (6.4/12/1.6) sits 0.3 PROUD of the plate face so the ring terminal on top is always clamped (2026-11-24: at 2.0 deep pop C washer sat too low, terminal never touched it)
PLATE_A_T, PLATE_B_BOT = 3.2, 8.0                        # A: UNDER-3.2..UNDER, B: UNDER-8..UNDER-3.2
HOLD_HOLE, HOLD_CB = 5.0, 8.5                            # oversize #6 holes: slide the plates to centre the washers on the screw

def make_collar():
    return ring(COLLAR_OD, COLLAR_ID, 0, COLLAR_H)

def make_skirt():
    z0 = COLLAR_H
    b = ring(SKIRT_OD, SKIRT_BORE, z0, z0 + SKIRT_T)
    for x in (-ROD_R, ROD_R): cut(b, zcyl(ROD_HOLE_SKIRT, z0 - 1, z0 + SKIRT_T + 1, x, 0))
    u(b, zcyl(BOSS_D, BOSS_BOT, z0 + 1, 0, STEM_R))
    return cut(b, zcyl(PILOT_D, BOSS_BOT - 1, BOSS_BOT + PILOT_DEEP, 0, STEM_R))

def _contact_plate(z0, z1, bore, top):
    """One contact plate (bumper frame): washer + ring-terminal pocket in its top face at z = top."""
    p = rect(-16, 16, STEM_R - 9, STEM_R + 21, z0, z1)
    cut(p, zcyl(bore, z0 - 1, z1 + 1, 0, STEM_R),
        zcyl(W_POCKET, top - W_DEEP, z1 + 1, 0, STEM_R), zcyl(RT_POCKET, top - RT_DEEP, z1 + 1, 0, STEM_R))
    for x in (-12, 12): cut(p, zcyl(HOLD_HOLE, z0 - 1, z1 + 1, x, STEM_R + 14))
    # wire notches, through both plates: top terminal points +y, bottom terminal +x (bend each tongue down a little)
    cut(p, rect(-4, 4, STEM_R + 7, STEM_R + 22, z0 - 1, z1 + 1), rect(8, 17, STEM_R - 4, STEM_R + 4, z0 - 1, z1 + 1))
    return p

def make_contact_top():
    p = _contact_plate(UNDER - PLATE_A_T, UNDER, 9.5, UNDER)
    return cut(p, rect(-3.75, 3.75, STEM_R, STEM_R + 8, UNDER - RT_DEEP, UNDER + 1))          # tongue channel to the notch

def make_contact_base():
    top = UNDER - PLATE_A_T
    p = _contact_plate(UNDER - PLATE_B_BOT, top, 11.0, top)                                   # 11 bore: screw head swings here
    cut(p, rect(0, 9, STEM_R - 3.75, STEM_R + 3.75, top - RT_DEEP, top + 1))
    for x in (-12, 12): cut(p, zcyl(HOLD_CB, UNDER - PLATE_B_BOT - 1, UNDER - 5, x, STEM_R + 14))   # #6 x 1/2" heads sink in
    return p

def make_skirt_v1():
    b = ring(SKIRT_OD, SKIRT_ID, 0, SKIRT_T)
    for x in (-ROD_R, ROD_R): cut(b, zcyl(ROD_HOLE_SKIRT, -1, SKIRT_T + 1, x, 0))
    u(b, zcyl(STEM_D, STEM_BOTTOM + 3, 0.01, 0, STEM_R))
    u(b, zcyl(2.4, STEM_BOTTOM + 1.2, STEM_BOTTOM + 3.01, 0, STEM_R, d1=STEM_D))   # cone, point down...
    u(b, adsk.fusion.TemporaryBRepManager.get().createSphere(P(0, STEM_R, STEM_BOTTOM + 1.2), MM(1.2)))   # ...with a rounded tip (a sharp one digs into the layer lines)
    return b

def make_ring():
    b = ring(RING_OD, RING_ID, RING_REST, RING_REST + RING_T)
    for x in (-ROD_R, ROD_R):
        cut(b, zcyl(3.4, RING_REST - 1, RING_REST + RING_T + 1, x, 0))
        cut(b, zcyl(3.4, RING_REST + RING_T - 1.7, RING_REST + RING_T + 0.01, x, 0, d1=6.8))   # countersink
    # chamfer the outer bottom edge so it rides down the ball instead of hitting it square
    cut(b, ring(RING_OD + 10, RING_OD - 3, RING_REST - 1, RING_REST + 1.5))
    return b

# solenoid S frame -> bumper frame: axis straight down, tip up; cross-pin axis along x (rods direction); face on -y
S2B = mat((0, 0, PIN_Z + PIN_REST), (0, 0, -1), (0, 1, 0), (1, 0, 0))
YOKE_Z0 = PIN_Z + TIP_HOLE + 1.0                         # 1 mm above the plunger tip end

def make_yoke():
    """Tongue in the plunger slot + a bar across the top of the tip carrying the two rods (built in bumper frame)."""
    t = xf(tongue(PIN_REST - TIP_HOLE - 1.5, PIN_REST + 3.5), S2B)   # from just below the pin up past the tip end
    bar = rect(-ROD_R - 5, ROD_R + 5, -4.5, 4.5, YOKE_Z0, YOKE_Z0 + 6)
    for x in (-ROD_R, ROD_R): cut(bar, zcyl(3.4, YOKE_Z0 - 1, YOKE_Z0 + 7, x, 0))
    u(bar, t)
    return bar

def make_bracket():
    frame_top = PIN_Z + PIN_REST                            # S X = 0 in bumper z
    w = xf(sol_wall(x0=-(UNDER - frame_top) - 0.0, x1=SOL_LEN + 4), S2B)   # wall runs from the underside down past the frame
    flange = rect(SOL_Z0 - 4, SOL_Z1 + 4, -SOL_AX - BRK_WALL - 22, -SOL_AX, UNDER - 4, UNDER)
    for x in (SOL_Z0 + 2, SOL_Z1 - 2): cut(flange, zcyl(WOOD6, UNDER - 5, UNDER + 1, x, -SOL_AX - BRK_WALL - 13))
    gus = rect(SOL_Z0 - 4, SOL_Z0 - 0.5, -SOL_AX - BRK_WALL - 18, -SOL_AX - BRK_WALL + 0.01, UNDER - 22, UNDER - 3.9)
    gus2 = rect(SOL_Z1 + 0.5, SOL_Z1 + 4, -SOL_AX - BRK_WALL - 18, -SOL_AX - BRK_WALL + 0.01, UNDER - 22, UNDER - 3.9)
    return u(w, flange, gus, gus2)

def make_piston():
    p = zcyl(PISTON_D, 0, PISTON_H)
    # funnel walls ~40 deg from horizontal. Steeper gives more travel per mm of skirt slide, but the side load on the
    # piston grows and plastic-on-plastic friction jams it (52 deg locks at mu 0.4; 40 deg still moves). With the switch
    # set right at its click point the piston only needs ~0.5 mm, so friction wins over gain. Dry PTFE lube helps a lot.
    return cut(p, zcyl(0.5, PISTON_H - 4.0, PISTON_H + 0.01, d1=13.0 - 2 * 1.0 - 0.8))

# 2026-10-16: the piston top used to sit at the stem tip's height, which left the tip floating ~3.5 mm above the funnel
# wall (2.8 on the real 23/32 birch): even a full 2.5 mm skirt slide never touched the piston, so only a downward push
# fired it. Now the top is 2.6 mm higher: on the real board the tip rests ~0.3 mm above the funnel and a full slide
# pushes the piston down ~2 mm (checked by sliding the stem in Fusion). The bottom and the tube are unchanged.
PISTON_TOP = STEM_BOTTOM + 0.3 + 2.6
TUBE_BOT = STEM_BOTTOM + 0.3 - TUBE_LEN
def make_switch_holder():
    """Piston guide tube + a cradle for the microswitch under it, screwed to the underside at the stem.
    The switch lies along y with its roller end under the piston (turn the switch around if yours is the other way). Two vertical slots (M2 x 12 screws
    through the switch's holes) let you slide it up until it clicks when you nudge the skirt, then back off a hair."""
    pist_bot = PISTON_TOP - PISTON_H
    tube = ring(PISTON_BORE + 4.6, PISTON_BORE, TUBE_BOT, UNDER, 0, STEM_R)   # piston sticks out below it
    plate = rect(-16, 16, STEM_R - 9, STEM_R + 21, UNDER - 4, UNDER)   # stays clear of the yoke (y < 4.5)
    cut(plate, zcyl(PISTON_BORE, UNDER - 5, UNDER + 1, 0, STEM_R))
    for x in (-12, 12): cut(plate, zcyl(WOOD6, UNDER - 5, UNDER + 1, x, STEM_R + 14))
    body_top = pist_bot - 6.0 + 1.0                      # roller sticks ~6 mm above the body; 1 mm preload
    y0, y1 = STEM_R - 3, STEM_R - 3 + MS_L                   # switch body runs +y from under the piston
    cradle = None
    for sx in (-1, 1):                                   # two cheeks either side of the switch body
        x0 = sx * (MS_W / 2 + 0.3); x1 = sx * (MS_W / 2 + 3.3)
        cheek = rect(min(x0, x1), max(x0, x1), y0 - 2, y1 + 2, body_top - MS_H - 5, UNDER - 3.99)
        # -x cheek: 2.4 mm clearance slots (screw heads here); +x cheek: 1.8 mm slots the M2 self-tappers cut their own
        # thread into (2026-10-16: both used to be 2.4, so a self-tapper had nothing to bite without a nut)
        sw_ = 1.2 if sx < 0 else 0.9
        for hy in ((y0 + y1) / 2 - MS_HOLE_PITCH / 2, (y0 + y1) / 2 + MS_HOLE_PITCH / 2):
            cut(cheek, rect(min(x0, x1) - 1, max(x0, x1) + 1, hy - sw_, hy + sw_, body_top - MS_H + 0.5, body_top - MS_H + 7.5))
        cradle = cheek if cradle is None else u(cradle, cheek)
    # the cheeks must not block the piston bore
    cut(cradle, zcyl(PISTON_BORE, pist_bot - 3, UNDER + 1, 0, STEM_R))
    return u(tube, plate, cradle)

def build():
    app, des, root = new_doc()
    show(root, cut(rect(-60, 60, -60, 60, UNDER, 0), zcyl(LIGHT_D, -30, 1), zcyl(STEM_HOLE, -30, 1, 0, STEM_R),
                   zcyl(ROD_HOLE_PF, -30, 1, -ROD_R), zcyl(ROD_HOLE_PF, -30, 1, ROD_R)), "Playfield (ref)")
    parts = {"pop_body": (make_body(), FLIP), "pop_skirt": (make_skirt(), FLIP), "pop_ring": (make_ring(), None),
             "pop_yoke": (make_yoke(), None), "pop_bracket": (make_bracket(), FLIP), "pop_collar": (make_collar(), None),
             "pop_contact_top": (make_contact_top(), None), "pop_contact_base": (make_contact_base(), None)}
    for n, (b, m) in parts.items():
        show(root, b, n)
        export(des, b, n + ".stl", m)
        print(n, size(b))
    show(root, xf(sol_model(), S2B), "Solenoid (ref)")
    show(root, zcyl(3.0, BOSS_BOT - 12, BOSS_BOT + 8, 0, STEM_R), "M3x20 contact screw (ref)")
    app.activeViewport.fit()

build()
