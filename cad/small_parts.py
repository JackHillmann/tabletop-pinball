# Smaller playfield mechanisms. Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\small_parts.py").read())
#
#   BALL RELEASE (multiball trough feeder). The return rail doubles as the ball trough. A 16 mm hole in the playfield
#     at the end of the rail is a POCKET: the front ball drops 4 mm into it and stays put, and the balls behind it
#     queue up against it. A solenoid stands upright under the pocket with its TAIL (the end that pushes out when the
#     coil fires) pointing up. A printed CAP on the tail sits just under the ball, a little upstream of centre. Fire
#     -> the cap pops the ball up and downstream, out of the pocket and through the lane-wall gap onto the plunger.
#     The next ball rolls into the pocket. One coil, no linkage.
#   ROLLOVER SWITCH: SUPERSEDED 2026-10-23 by IR sensors (make_ir_cup); kept for reference, not exported.
#     (Was: top lanes I/S/U, drain, shooter lane.) A printed FLAP hinges under the playfield and pokes a
#     rounded fin 3 mm up through a 4 x 20 mm slot. A ball rolling over pushes the fin down onto a roller microswitch.
#     The microswitch lever pushes it back up until the arm's tip stops against the holder plate. The HOLDER screws
#     to the underside. Redrawn 2026-10-23 for the measured KW12-3 (the first version held the switch clicked at
#     rest, and its fin jammed against the slot end before it was flush): see make_rollover_flap().
#   STANDUP TARGET (C, Y): SUPERSEDED 2026-10-31 by cad/targets.py (leaf switches); still exported for reference only.
#   SPINNER. The flag hangs on an M3 x 60 countersunk axle (head flush in the left wall, nylon lock nut outside the right
#     wall) between the two spinner-lane walls (8 mm, M3 inserts from below: geom_rules spinner_*).
#     A 6 x 3 mm magnet in the flag hub passes an A3144 hall sensor in the wall once per turn.
#   SPINNING DISC. A 62.5 mm printed disc sits flush in a 2-1/2" (63.5 mm) hole saw hole, riding on the N20 gear motor's D-shaft. The motor
#     hangs from a bridge plate screwed to the underside (gearbox is a snug push fit; add a dab of hot glue).
#   INSERT (light). A white/clear printed cup in a 3/4" hole, flush with the top, with a WS2812 LED glued underneath.
#   POST. 8 mm printed post, 24 mm tall, M3 heat-set insert in its foot + one M3 x 25 screw from below. Rubber O-ring
#     on every free post except the two inlane-guide tops (LAY posts_bare).
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

# ---------------- ball release ----------------
RAIL_A, RAIL_B = LAY["ball_return"]["rail"]
_rl = math.hypot(RAIL_B[0] - RAIL_A[0], RAIL_B[1] - RAIL_A[1])
RR = ((RAIL_B[0] - RAIL_A[0]) / _rl, (RAIL_B[1] - RAIL_A[1]) / _rl)    # downstream
RN = (-RR[1], RR[0])                                                 # off the rail toward the ball
def on_path(s):   # ball-centre point s mm along the rail
    return (RAIL_A[0] + RR[0] * s + RN[0] * 12.5, RAIL_A[1] + RR[1] * s + RN[1] * 12.5)
POCKET_S = 352.0
POCKET = on_path(POCKET_S)
POCKET_D = 16.0
# 2026-10-29 REDESIGN (after the saucer kicker's lessons). The old cap had 3 faults: (1) glued on the acorn nut (an
# impact joint must be mechanical), (2) its 8.9 bore was smaller than the nut's corners (8.9 across), (3) its FLAT top
# touched the ball at its lowest point, so it kicked STRAIGHT UP into the flat hood (21 mm up) and the ball fell back
# into the pocket. Now:
#   * the coil's own ACORN NUT is trapped in the cap (print pause), hex pocket +0.8 like the saucer fork;
#   * the cap's top is a 40 deg SLOPE (high upstream): it pushes the ball up AND downstream toward the plunger;
#   * a KEY rib on the cap rides in a key slot at the pocket's edge, so the slope can't turn away and the nut can't
#     unscrew (the same job the saucer fork's fingers do in their slots). Until 11-02 a drilled 1/8" keyway; now
#     moulded into ball_release_sleeve (see SLV_*);
#   * the cap is centred under the pocket (13 mm in the 5/8" hole: 1.4 mm all round).
CAP_D = 13.0                     # the printed cap (11-08 STL, acorn nut trapped): kept; the SLEEVE now fits it (11-27)
K_SLOPE = 40.0                   # top face tilt; the ball touches it 6.1 mm upstream of the axis (cap radius 6.5)
REST_GAP = 1.0                   # top face to the seated ball
ACORN_AF, ACORN_H, TAIL_OUT = 7.7, 9.9, 13.0      # measured on the saucer coil 2026-10-29 (same 1039B); CHECK on the release coil
NUT_CLR, NUT_TOP_GAP, CEIL, FLOOR_T, ROD_HOLE = 0.8, 0.5, 1.5, 1.8, 5.2
KEY_W, KEY_R1, KEY_TOP = 2.0, 9.0, -12.0          # key rib: 2 wide, out to r 9, top 12 under the playfield (fired: flush)
PLATE_SLOT_R = 9.4                                # the bracket plate's slot as printed 11-17 (the rib runs in it, 0.4 radial margin as bench-passed)
# 2026-11-02 SLEEVE (bench B2 passed, but the 1/8" keyway drilled first and the 5/8" Forstner over it did not come
# out clean: a Forstner wanders when half its cut is over an existing hole). The keyway is now PRINTED: one plain 1"
# Forstner hole, and ball_release_sleeve pushes up into it from below, flush with the top. Its bore is the 16 mm pocket
# with the key slot moulded in. It stands on a ring plate on ball_release_bracket; a lug under the sleeve sits in a
# notch in that plate, so the chain cap rib -> sleeve -> bracket -> its 2 screws holds the slope's direction.
SLV_HOLE = 25.4                                   # 1" Forstner (user owns it, NOTES 2026-11-02)
SLV_OD = SLV_HOLE - 0.8                           # +0.8 drop-in fit (memory: never +0.3)
SLV_BORE = POCKET_D + 0.3                         # printed holes come out a touch small: ~16 as printed
SLV_LEN = PLY_T - 0.15                            # a hair under flush, never proud of the playfield
SLV_SLOT_W, SLV_SLOT_R = KEY_W + 0.8, KEY_R1 + 0.8   # key slot, toward +RN; +0.8 deep
# 2026-11-27 STEPPED BORE (user: the 13 mm cap turned freely in the 16.3 bore: 1.65 side play vs a rib only 0.85 past
# the bore, so the rib slipped out of the slot). The printed cap keeps its trapped nut, so the SLEEVE changed: the 16 mm
# pocket only goes SLV_POCKET_DEPTH down (the ball seat needs 4.4), then a 45 deg cone to a GUIDE bore = cap + 0.8
# (0.4 a side): the rib now sits 2.1 past the guide bore and can't leave the slot.
SLV_POCKET_DEPTH = 6.0
SLV_GUIDE = CAP_D + 0.8
LUG_W, LUG_R0, LUG_R1, LUG_H = 5.0, 9.0, 11.5, 2.0  # anti-turn lug under the sleeve, on its upstream (-RR) side
REL_SLOT = 3.5                                    # bracket M4 holes slotted +-3.5 along the coil face (2026-11-28)
LUG_CLR = 0.4                                     # per side, in the plate's notch
PLATE_R, PLATE_T = 14.0, 4.0                      # ring plate under the sleeve (part of the bracket)
SHOOTER_LEAD_END = (363.0, 22.5)                  # the shooter IR leads drop out of their groove here: plate stays clear
BALL_Z = 9.525 - (9.525 - math.sqrt(9.525 ** 2 - (POCKET_D / 2) ** 2))   # seated ball centre (5.17)
_n = (math.sin(math.radians(K_SLOPE)), math.cos(math.radians(K_SLOPE)))   # top-face normal (downstream, up)
TOP_Z0 = BALL_Z - (9.525 + REST_GAP) / _n[1]       # top face height on the axis
# nut tip: under the lowest point of the face over the hex pocket's corners, minus a 1.5 mm roof
NUT_TIP = TOP_Z0 - (ACORN_AF + NUT_CLR) / math.sqrt(3) * math.tan(math.radians(K_SLOPE)) - CEIL - NUT_TOP_GAP
CAP_BOT = NUT_TIP - ACORN_H - FLOOR_T

def release_axis():
    return POCKET

def make_release_sleeve_local():
    """Sleeve in the cap's frame (u downstream, v off the rail, z up, axis at the origin): bore + key slot, lug below."""
    s = zcyl(SLV_OD, UNDER, UNDER + SLV_LEN)
    u(s, rect(-LUG_R1, -LUG_R0, -LUG_W / 2, LUG_W / 2, UNDER - LUG_H, UNDER + 0.01))          # lug toward -u
    zc = -SLV_POCKET_DEPTH - (SLV_BORE - SLV_GUIDE) / 2               # bottom of the 45 deg cone
    cut(s, zcyl(SLV_GUIDE, UNDER - LUG_H - 1, zc + 0.01))
    cut(s, zcyl(SLV_GUIDE, zc, -SLV_POCKET_DEPTH, d1=SLV_BORE))
    cut(s, zcyl(SLV_BORE, -SLV_POCKET_DEPTH - 0.01, 1))
    cut(s, rect(-SLV_SLOT_W / 2, SLV_SLOT_W / 2, 0, SLV_SLOT_R, UNDER - LUG_H - 1, 1))         # key slot toward +v
    return s

def make_release_sleeve():
    return xf(make_release_sleeve_local(), rel_local())

def make_release_sleeve_print():
    """Top face on the bed (the face the ball sees gets the bed's finish); the lug ends up on top. No supports."""
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.pi, V(1, 0, 0), P(0, 0, 0))
    return xf(move(make_release_sleeve_local(), 0, 0, -(UNDER + SLV_LEN)), m)

def release_plate_local():
    """Ring plate under the sleeve, in the cap frame; joins the bracket wall on the +v side."""
    p = zcyl(2 * PLATE_R, UNDER - PLATE_T, UNDER)
    u(p, rect(-PLATE_R, PLATE_R, 0, SOL_AX + BRK_WALL, UNDER - PLATE_T, UNDER))
    cut(p, zcyl(SLV_BORE, UNDER - PLATE_T - 1, UNDER + 1))
    cut(p, rect(-SLV_SLOT_W / 2, SLV_SLOT_W / 2, 0, PLATE_SLOT_R, UNDER - PLATE_T - 1, UNDER + 1))
    cut(p, rect(-LUG_R1 - LUG_CLR, -LUG_R0 + LUG_CLR, -LUG_W / 2 - LUG_CLR, LUG_W / 2 + LUG_CLR, UNDER - LUG_H - LUG_CLR, UNDER + 1))
    return p

def release_matrix():
    ax = release_axis()
    org_z = NUT_TIP - (SOL_LEN + TAIL_OUT)            # S origin = frame front face (bottom)
    ex = (0, 0, 1); ez = (RR[0], RR[1], 0)
    ey = (ez[1] * ex[2] - ez[2] * ex[1], ez[2] * ex[0] - ez[0] * ex[2], ez[0] * ex[1] - ez[1] * ex[0])
    return mat((ax[0], ax[1], org_z), ex, ey, ez), org_z

def rel_local():
    """Matrix from the cap's local frame (u downstream, v off the rail, z up; origin on the axis at z 0) to world."""
    return mat((POCKET[0], POCKET[1], 0), (RR[0], RR[1], 0), (RN[0], RN[1], 0), (0, 0, 1))

def make_release_cap_local():
    """The cap in its own frame: u = x (downstream), v = y (off the rail), z up, axis at the origin, playfield top z 0."""
    c = zcyl(CAP_D, CAP_BOT, TOP_Z0 + 10)
    u(c, rect(-KEY_W / 2, KEY_W / 2, CAP_D / 2 - 1.0, KEY_R1, CAP_BOT, KEY_TOP))      # key rib toward +v
    big = rect(-40, 40, -40, 40, 0, 60)                    # half-space above the sloped top face
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(K_SLOPE), V(0, 1, 0), P(0, 0, 0)); tbm.transform(big, m)
    cut(c, move(big, 0, 0, TOP_Z0))
    af = ACORN_AF + NUT_CLR                                 # hex pocket for the acorn nut (pause the print, drop it in)
    h = None
    for k in range(3):
        b = rect(-af / 2, af / 2, -af / (2 * math.sqrt(3)), af / (2 * math.sqrt(3)), NUT_TIP - ACORN_H, NUT_TIP + NUT_TOP_GAP)
        mr = adsk.core.Matrix3D.create(); mr.setToRotation(math.radians(60 * k), V(0, 0, 1), P(0, 0, 0)); tbm.transform(b, mr)
        h = b if h is None else u(h, b)
    cut(c, h)
    cut(c, zcyl(ROD_HOLE, CAP_BOT - 1, NUT_TIP - ACORN_H + 0.01))                     # floor: rod hole
    return c

def make_release_cap(fired=False):
    c = make_release_cap_local()
    if fired: c = move(c, 0, 0, STROKE)
    return xf(c, rel_local())

def make_release_cap_print():
    """Floor on the bed."""
    return move(make_release_cap_local(), 0, 0, -CAP_BOT)

def make_release_bracket():
    m, org_z = release_matrix()
    # 2026-11-28: the real coil sat off the hole centre along the face (cap rubbed/caught on the ring) -> the M4 holes are
    # SLOTS along the face height (+-REL_SLOT), wall 2 mm longer each end: the coil slides until the cap centres, then tighten.
    ws = sol_wall(x0=-4.0, x1=(UNDER - org_z), z0=SOL_Z0 - 6.0, z1=SOL_Z1 + 6.0)
    for hx, hz in (HOLE_A, HOLE_B):
        for dz in (-REL_SLOT, REL_SLOT):
            cut(ws, cyl((hx, -SOL_AX - BRK_WALL - 1, hz + dz), (hx, -SOL_AX + 1, hz + dz), M4_CLR))
        cut(ws, rect(hx - M4_CLR / 2, hx + M4_CLR / 2, -SOL_AX - BRK_WALL - 1, -SOL_AX + 1, hz - REL_SLOT, hz + REL_SLOT))
    w = xf(ws, m)
    # flange off the wall's top edge, on the side away from the solenoid
    _, ey = None, None
    ax = release_axis()
    away = (RN[0], RN[1])          # wall sits on the +RN side (mounting face), flange continues that way
    c = (ax[0] + away[0] * (SOL_AX + BRK_WALL + 9), ax[1] + away[1] * (SOL_AX + BRK_WALL + 9))
    fl = obox(c, RR, SOL_H + 14, 22, UNDER - 4, UNDER)
    for k in (-1, 1):
        cut(fl, zcyl(WOOD6, UNDER - 5, UNDER + 1, c[0] + RR[0] * k * (SOL_H / 2 + 3) + away[0] * 4, c[1] + RR[1] * k * (SOL_H / 2 + 3) + away[1] * 4))
    u(w, fl)
    pl = xf(release_plate_local(), rel_local())
    cut(pl, zcyl(8.0, UNDER - PLATE_T - 1, UNDER + 1, *SHOOTER_LEAD_END))     # keep clear of the shooter IR leads
    return u(w, pl)

# ---------------- rollover ----------------
RO_SLOT_L, RO_SLOT_W = 20.0, 4.0     # slot in the wood (jig_rollover: 4 mm holes at +-8, filed between)
RO_PIV = (-20.0, UNDER - 8.0)        # (u, z) of the flap hinge, u along the slot
RO_FIN_T, RO_FIN_TOP = 2.4, 3.0
# The flap swings about a hinge ~26 mm below the fin's top, so pressing the fin flush (8.9 deg) also slides it 4 mm
# toward +u. The fin therefore sits toward the hinge end of the slot (u -9..5) and reaches u 8.7 when flush, inside
# the slot's +-9.6 (at the fin's faces). Crest: 3 mm proud in the middle, flush at both ends.
RO_FIN_U = (-9.0, 5.0)
RO_ARM_END = 15.0                    # arm tip runs past the plate's fin opening (+-11): it is the up-stop at rest
# Switch: roller under the arm 12.8 mm from the hinge, so a flush fin moves it 2.0 mm. It rests 1.0 mm short of the
# click (roller top KW_CLICK + 1.0 above the body), clicks when the fin is ~1.4 mm down, and stays 1.0 mm off its
# own bottom when the fin is flush. Roller end toward the hinge.
RO_ROLL_U, RO_ROLL_REST = -7.2, KW_CLICK + 1.0

def ro_switch_frame():
    """(u0, u1, z_top) of the KW12-3 body in the rollover's local frame (body along u, lever face up)."""
    u0 = RO_ROLL_U + KW_ROLL_END - KW_ROLL_D / 2
    return u0, u0 + MS_L, RO_PIV[1] - 3 - RO_ROLL_REST

def make_rollover_flap():
    """Local frame: slot centred at origin, slot length along +x."""
    pu, pz = RO_PIV
    arm = rect(pu, RO_ARM_END, -3, 3, pz - 3, pz + 4)                  # top at UNDER - 4 = the plate's underside
    u(arm, cyl((pu, -3, pz), (pu, 3, pz), 7.4))
    a, b = RO_FIN_U
    half, xc = (b - a) / 2, (a + b) / 2
    R = (half ** 2 + RO_FIN_TOP ** 2) / (2 * RO_FIN_TOP)              # crest arc through both flush ends
    fin = rect(a, b, -RO_FIN_T / 2, RO_FIN_T / 2, pz, -2.0)
    crest = cyl((xc, -RO_FIN_T / 2, RO_FIN_TOP - R), (xc, RO_FIN_T / 2, RO_FIN_TOP - R), 2 * R)
    cut(crest, rect(-60, a, -3, 3, -60, 60), rect(b, 60, -3, 3, -60, 60), rect(-60, 60, -3, 3, -80, -2.01))
    u(fin, crest)
    u(arm, fin)
    cut(arm, cyl((pu, -4, pz), (pu, 4, pz), 3.3))
    return arm

def ro_switch_model(pressed=0.0):
    """Reference KW12-3 under the flap: body + roller (roller top pushed down by `pressed` mm)."""
    u0, u1, zt = ro_switch_frame()
    sw = rect(u0, u1, -MS_W / 2, MS_W / 2, zt - MS_H, zt)
    rz = zt + RO_ROLL_REST - pressed - KW_ROLL_D / 2
    return u(sw, cyl((RO_ROLL_U, -1.5, rz), (RO_ROLL_U, 1.5, rz), KW_ROLL_D))

def make_rollover_holder():
    pu, pz = RO_PIV
    # plate: y -7.5..12 (narrow on -y: the drain rollover has a rail screw head 8.9 mm off the slot line there)
    plate = rect(pu - 7, RO_ARM_END + 4, -7.5, 12, UNDER - 4, UNDER)
    cut(plate, rect(-RO_SLOT_L / 2 - 1, RO_SLOT_L / 2 + 1, -3.5, 3.5, UNDER - 5, UNDER + 1))       # fin opening
    for sx in (-11.0, 17.0):                                             # #6 x 1/2" from below, clear of cheeks/arm
        cut(plate, zcyl(WOOD6, UNDER - 5, UNDER + 1, sx, 8.5))
    for sy in (-1, 1):                                                   # hinge cheeks, M3 x 16 + lock nut
        y0, y1 = sorted((sy * 3.3, sy * 7.3))
        ch = rect(pu - 4, pu + 4, y0, y1, pz - 6, UNDER - 3.99)
        cut(ch, cyl((pu, y0 - 1, pz), (pu, y1 + 1, pz), 3.3))
        u(plate, ch)
    # switch wall on -y: the switch's side face sits against it; M2 x 16 + nut through two vertical slots (+-1.5 mm
    # to fine-tune the rest height). Holes are KW_HOLE_IN up from the tab (bottom) edge, MS_HOLE_PITCH apart.
    u0, u1, zt = ro_switch_frame()
    y0 = -MS_W / 2 - 0.2
    wall = rect(u0 - 2, u1 + 2, y0 - 3, y0, zt - MS_H - 3, UNDER - 3.99)
    hz = zt - MS_H + KW_HOLE_IN
    for hx in ((u0 + u1) / 2 - MS_HOLE_PITCH / 2, (u0 + u1) / 2 + MS_HOLE_PITCH / 2):
        cut(wall, rect(hx - 1.1, hx + 1.1, y0 - 4, y0 + 1, hz - 1.5 - 1.1, hz + 1.5 + 1.1))
    return u(plate, wall)

# ---------------- standup target ----------------
def make_target():
    """Local frame: face centre at origin x = 0 (face toward +x), base on the playfield."""
    base = rect(-11, -1, -18, 18, 0, 4)
    for y in (-13, 13): cut(base, zcyl(WOOD4 + 0.6, -1, 5, -6, y))      # #4 screws from ABOVE here (hidden behind the face)
    flex = rect(-1.2, 0, -10, 10, 3.99, 20)                              # 1.2 mm PETG flexure
    face = rect(0, 3, -14, 14, 6, 26)
    u(base, flex, face, rect(-1.2, 3, -10, 10, 18, 26))
    # microswitch bay behind the face (switch lies on the base, roller toward +x touching the face's back)
    cut(base, rect(-11, -2, -MS_L / 2 - 0.3, MS_L / 2 + 0.3, 4, 4.5))
    return base

# ---------------- spinner ----------------
SP = LAY["spinner"]
SP_X0, SP_X1 = SP["lane_walls_x"]
SP_W = (spinner_wall_x0(LAY, "right") - (spinner_wall_x0(LAY, "left") + SPIN_WALL_T)) - 3.8   # 1.9 mm side play
# 2026-11-09 (bench B4): was -3.0 = 34 wide, leaving 0.1 per side between the 1.4 mm wall cones and the bearings. The
# printed walls sit a little closer than drawn, the cones' 4.2 tip is only ~0.15 inside the turning ZZ shield's edge, so
# the cones dragged on the shields (user: flag stuck, pulling the walls apart freed it). 33.2 wide = 0.5 per side, 1.0
# total float; the axle is level, so nothing pushes the flag sideways. Walls unchanged.
AXLE_Z, FLAG_H = 28.0, 22.0
# 2026-11-04 REDESIGN (found in the pre-print audit, before bench test B4):
#   1. The old magnet pocket (7 x 7) was wider than the 1.8 mm blade, so the magnet sat in a WINDOW held only by glue,
#      in a part that balls hit and that spins. Now the magnet is CAPTIVE: a closed pocket in a boss, dropped in at a
#      print PAUSE (like the ball release cap's acorn nut). Pocket +0.8.
#   2. The old magnet was BELOW the axle, i.e. right beside the A3144 while the flag hangs still: a half swing that
#      falls back counted as a spin. The magnet is now ABOVE the axle (opposite the blade): at rest it is 17 mm from
#      the sensor, and it only passes the sensor (at the bottom spot, where the old pocket was) on a full half turn.
#   3. BEARINGS (user, 2026-11-04): a 693ZZ (3 x 8 x 4) tapped into each end of the hub, same +0.1 tap-in fit as the
#      flipper bushing's F686ZZ seat (13.1 for 13, worked). The M3 x 60 axle goes through both inner races. A cone
#      boss on each wall's inner face touches only the inner race (tip 4.2 < race OD ~4.6), so the outer race and the
#      flag never rub a wall. Side play 0.1 per side.
BRG_D, BRG_W, BRG_FIT = 8.0, 4.0, 8.1
HUB_D = BRG_FIT + 2 * 1.6
MAG_D, MAG_T, MAG_FIT, MAG_SKIN = 6.0, 3.0, 0.8, 0.8
MAG_R = 8.5                       # magnet axis to axle: keeps its pocket 1 mm clear of the bearing seat
SPIN_BOSS_L, SPIN_BOSS_D0, SPIN_BOSS_D1 = 1.4, 7.0, 4.2
def spinner_mag_pocket():
    """Magnet pocket in flag-local coords (axle on x, flag centred on x 0). Its outer face is MAG_SKIN in from the
    flag's LEFT end (toward the sensor wall). Return (x0, x1) of the pocket."""
    x0 = -SP_W / 2 + MAG_SKIN
    return x0, x0 + MAG_T + MAG_FIT
def make_spinner_flag(ballast=True):
    f = rect(-SP_W / 2, SP_W / 2, -0.9, 0.9, -FLAG_H, 0)                 # blade, hangs down
    u(f, cyl((-SP_W / 2, 0, 0), (SP_W / 2, 0, 0), HUB_D))                # hub
    px0, px1 = spinner_mag_pocket()
    bd = MAG_D + MAG_FIT + 2 * 1.2
    bx1 = px1 + MAG_SKIN
    # fin above the axle, full width, out to the boss's far edge: the boss + cone stand on it when printed on end.
    # (2026-11-05: without it the cone tip ended in air past the hub; the 45 deg check had missed that.)
    u(f, rect(-SP_W / 2, SP_W / 2, -0.9, 0.9, 0, MAG_R + bd / 2))
    u(f, cyl((-SP_W / 2, 0, MAG_R), (bx1, 0, MAG_R), bd))                # magnet boss above the axle
    u(f, cyl((bx1, 0, MAG_R), (bx1 + bd / 2, 0, MAG_R), bd, 0.4))        # 45 deg cone under it (prints x-up: no support)
    cut(f, cyl((px0, 0, MAG_R), (px1, 0, MAG_R), MAG_D + MAG_FIT))       # closed pocket: PAUSE, drop magnet, resume
    cut(f, cyl((-SP_W / 2 - 1, 0, 0), (SP_W / 2 + 1, 0, 0), 3.6))        # screw clearance between the bearings
    for s in (-1, 1):                                                    # bearing seats, flush with the flag ends
        e = s * SP_W / 2
        cut(f, cyl((e + s * 1, 0, 0), (e - s * BRG_W, 0, 0), BRG_FIT))
    cut(f, cyl((SP_W / 2 + 0.01, 0, 0), (SP_W / 2 - 0.5, 0, 0), BRG_FIT + 1.0, BRG_FIT))   # bed-face mouth lead-in
    # 2026-11-09 BALLAST (bench test B4): the magnet above the axle nearly balanced the blade (~4.7 g mm of righting
    # torque) and the greased 693ZZs hold more than that, so the flag stopped wherever a ball left it, sometimes at an
    # angle a ball can pass under. A taped-on M3 x 30 (~46 g mm) was better but not enough (user), so: a piece of the
    # 8 mm stainless plunger rod sealed in a closed pocket along the blade's bottom edge, dropped in at the SAME print
    # pause as the magnet (both pockets end MAG_SKIN under the left end, the last face printed), CA-glued to the pocket
    # floor (the right end, away from the sensor). Pocket is full length so any piece 10-30 mm fits: 6.5 g mm per mm of
    # rod + ~20 for the flag. 15 mm (~118 g mm) is the pick: the ball is only 28 g (a real one is 80 g), so 30 mm
    # (~216) would need a faster ball to flip it over the top.
    if not ballast: return move(f, 0, 0, AXLE_Z)
    wz = -FLAG_H + WT_BEAD_D / 2
    e = SP_W / 2
    u(f, cyl((-e, 0, wz), (e, 0, wz), WT_BEAD_D))                                   # bead along the bottom edge
    cut(f, cyl((px0, 0, wz), (e - WT_FLOOR, 0, wz), WT_D + WT_FIT))                 # closed pocket: PAUSE, drop rod
    return move(f, 0, 0, AXLE_Z)
WT_D, WT_FIT = 8.0, 0.8                            # 8 mm stainless rod, any length 10-30 (pocket 31.6); 15 recommended
WT_FLOOR = 1.6                                      # pocket floor at the right end (the bed face)
WT_BEAD_D = WT_D + WT_FIT + 2 * 1.2                 # 11.2: bottom still at the blade's old bottom edge (z 6)

def make_spinner_wall(which):
    x0 = spinner_wall_x0(LAY, which); x1 = x0 + SPIN_WALL_T
    y0, y1 = SP["lane_y"]
    lx = SP["lane_walls_x"][0 if which == "left" else 1]
    if (lx, y1) in post_points(LAY): y1 = square_end_y(y1, y1)        # stop short of the rubber post at the top end
    w = rect(x0, x1, y0, y1, 0, AXLE_Z + 6)
    cut(w, cyl((x0 - 1, SP["axle_y"], AXLE_Z), (x1 + 1, SP["axle_y"], AXLE_Z), 3.3))
    if which == "left":
        # 2026-10-23 (decision Q7): axle = M3 x 60 countersunk from the LEFT, head flush in this 90 deg countersink, nylon
        # lock nut on the right wall's outside. The walls' outer faces are 53 mm apart, so an M3 x 50 never reached the
        # far wall. Head on the left because the left wall faces the ramp; the nut's side is open playfield, where the
        # nut (z 25..31) clears a ball's top (19) by 5.8 mm.
        cut(w, cyl((x0 - 0.01, SP["axle_y"], AXLE_Z), (x0 + 1.8, SP["axle_y"], AXLE_Z), 6.9, 3.3))
    for (x, y), _ in spinner_fasteners(LAY):                          # M3 inserts from below (2026-10-23)
        if x0 < x < x1: cut(w, zcyl(INSERT_HOLE_D, -1, INSERT_HOLE_DEPTH, x, y), insert_lead(x, y))
    # cone boss on the lane face around the axle: its 4.2 tip bears on the bearing's inner race only (2026-11-04)
    face, inward = (x1, 1) if which == "left" else (x0, -1)
    u(w, cyl((face - inward * 0.5, SP["axle_y"], AXLE_Z), (face, SP["axle_y"], AXLE_Z), SPIN_BOSS_D0))
    u(w, cyl((face, SP["axle_y"], AXLE_Z), (face + inward * SPIN_BOSS_L, SP["axle_y"], AXLE_Z), SPIN_BOSS_D0, SPIN_BOSS_D1))
    cut(w, cyl((face - inward * 9, SP["axle_y"], AXLE_Z), (face + inward * (SPIN_BOSS_L + 1), SP["axle_y"], AXLE_Z), 3.3))
    if which == "left":
        # A3144 (UA package 4.1 x 3.0 x 1.52, legs out the bottom) in a pocket in the lane face, branded face toward the
        # lane, centred on the magnet's BOTTOM spot (MAG_R under the axle). Pocket +0.8. Its legs + soldered wires drop
        # into an open groove below it (2.3 deep, so a ball touching the wall at z 9.5 can't reach them; a ball sags
        # 0.17 mm into a 3.6 groove) and go down the playfield hole under the groove. Sensor first, then the wall
        # goes down: the wires feed through the hole as the wall is lowered.
        # 2026-11-05: the old 3.6 x 2.3 groove was far too small for 3 soldered + heat-shrunk joints (bench). Now: a short
        # legs-only neck under the pocket, then a 7 x 4 bay to the floor that takes the 3 joints side by side (~2 mm
        # each) and covers the 5/32" board hole (jig unchanged). Ball sags 0.46 mm into a 7 mm slot; wires sit >= 2 back.
        zc = AXLE_Z - MAG_R
        ay = SP["axle_y"]
        # 2nd pass same day (bench photo): the user's heat shrink is ~2.5 mm, and the uncut legs reach z ~3, so the joints
        # would hang out the floor. Bay 9 x 4.5 (3 x 2.5 side by side; ball sags 0.77 mm), neck only 3 mm, and the legs
        # are CUT to 8 mm below the body: joints + shrink then sit at z ~5..15, inside the bay.
        neck_z = zc - 4.5
        cut(w, rect(x1 - 2.3, x1 + 0.1, ay - 2.45, ay + 2.45, zc - 1.9, zc + 1.9))       # sensor pocket
        cut(w, rect(x1 - 2.3, x1 + 0.1, ay - 1.7, ay + 1.7, neck_z - 0.1, zc - 1.5))     # legs only
        cut(w, rect(x1 - 4.5, x1 + 0.1, ay - 4.5, ay + 4.5, -1, neck_z))                 # joint bay, open at the floor
        hx, hy = spinner_hall_wire(LAY)
        assert x1 - 4.0 <= hx - 2.0 and abs(hy - ay) < 1.5, "board hole must sit inside the bay"
    return w

# ---------------- spinning disc ----------------
DC = LAY["cyclone_disc"]
DISC_D, DISC_T = 62.5, 18.0          # 2026-10-28: 2-1/2" hole saw (was 61 in a 62 mm hole = 2-7/16"), 0.5 gap a side
N20_W, N20_H, N20_HOLES = 12.0, 10.0, 9.0
def make_disc():
    d = cut(zcyl(DISC_D, -DISC_T, 0), zcyl(DISC_D - 4, -DISC_T - 1, -2.0))
    u(d, zcyl(8.0, -DISC_T + 2, -1.99))
    cut(d, cut(zcyl(3.1, -DISC_T, -4), rect(-5, 5, 1.0, 5, -DISC_T - 1, -3)))   # 3 mm D-bore
    return d

# N20 measured 2026-11-17 (calipers, artifacts/measure_n20): gearbox 11.9 x 9.9, gearbox face -> can back 24.0, shaft 10.
# Test print 1 had NO vertical stop (motor fell through; meant to be hot-glued). Test print 2 (lip + zip tie round 4 mm
# ears) held only by friction: the ears were too stiff to squeeze, and the motor pushed out by the shaft with little
# force (a ball landing on the disc pushes exactly that way). NOW (v3): the gearbox face bears up on a 1.2 mm LIP, and
# a screwed STRAP across the can's end cap pushes it up: clamped between lip and strap, no glue, no friction.
# End cap (photo 2026-11-17): solder tabs at the left/right edges (along the 11.9 side), a raised rear bearing boss in
# the middle. The strap crosses the cap along the 9.9 side, 4 mm wide (clear of the tabs), with a 6.5 x 1.8 recess
# over the boss; it bears on the cap face above and below the boss. 2 x M3x8 into M3 heat-set inserts in pads at the
# ear ends. The ears stop 0.2 short of the can back, so tightening the strap squeezes the motor 0.2 against the lip.
# Gearbox face = UNDER - 1.2 -> shaft tip 8.8 under the board top, 6.9 into the disc hub (hub 1.9 above the lip).
N20_LEN = 24.0
LIP_T = 1.2
EAR_T = 4.0
STRAP_T, STRAP_W, STRAP_END_W = 4.0, 4.0, 7.0
PAD_Y1 = 13.0                                  # pad outer face (plate edge is 14)
PAD_YC = (N20_H / 2 + 0.3 + PAD_Y1) / 2        # insert centre: 1.9 wall each side of the 4.0 hole
def disc_ear_bottom(): return UNDER - LIP_T - (N20_LEN - 0.2)
def make_disc_mount():
    pl = rect(-47, 47, -14, 14, UNDER - 4, UNDER)
    cut(pl, rect(-N20_W / 2 - 0.3, N20_W / 2 + 0.3, -N20_H / 2 - 0.3, N20_H / 2 + 0.3, UNDER - 5, UNDER - LIP_T))
    cut(pl, zcyl(5.0, UNDER - 5, UNDER + 1))                                # shaft + its bearing boss through the lip
    for x in (-40, 40): cut(pl, zcyl(WOOD6, UNDER - 5, UNDER + 1, x, 0))   # 8.25 mm of wood outside the 2-1/2" hole
    # 2026-11-17: rim relief. The disc is 18.0 thick and the board 17.9 (+ finish), so with the disc top flush its
    # rim (r 29.25..31.25) sits 0..0.1 mm above this plate's top face = it would rub. A 1.0 deep ring groove under
    # the rim gives ~1 mm clearance (feedback-tolerance-drag: never trust sub-0.3 gaps on a moving part).
    cut(pl, cut(zcyl(65.0, UNDER - 1.0, UNDER + 1), zcyl(57.0, UNDER - 2, UNDER + 2)))
    eb = disc_ear_bottom()
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (N20_H / 2 + 0.3), sy * (N20_H / 2 + 0.3 + EAR_T)))
        u(pl, rect(-N20_W / 2 - 4, N20_W / 2 + 4, y0, y1, eb, UNDER - 0.01))
        p0, p1 = sorted((sy * (N20_H / 2 + 0.3), sy * PAD_Y1))
        u(pl, rect(-5.0, 5.0, p0, p1, eb, UNDER - 0.01))                      # insert pad, full height = a buttress (no overhang)
        cut(pl, zcyl(INSERT_HOLE_D, eb - 1, eb + INSERT_HOLE_DEPTH, 0, sy * PAD_YC))
    return pl

def make_disc_strap():
    """Bar across the motor's end cap, in place (top face = the ear ends' plane, z = disc_ear_bottom())."""
    eb = disc_ear_bottom()
    st = rect(-STRAP_W / 2, STRAP_W / 2, -PAD_Y1, PAD_Y1, eb - STRAP_T, eb)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (N20_H / 2 + 0.3), sy * PAD_Y1))
        u(st, rect(-STRAP_END_W / 2, STRAP_END_W / 2, y0, y1, eb - STRAP_T, eb))
        cut(st, zcyl(3.4, eb - STRAP_T - 1, eb + 1, 0, sy * PAD_YC))          # M3 clearance
    cut(st, zcyl(6.5, eb - 1.8, eb + 1))                                      # rear bearing boss recess
    return st

# ---------------- insert + post ----------------
def make_insert():
    i = zcyl(19.05 - 0.25, -PLY_T, 0)
    return cut(i, zcyl(14.0, -PLY_T - 1, -1.2))      # 1.2 mm top skin: print in white/natural PLA, the LED glows through

POST_INSERT_D, POST_INSERT_DEPTH = 4.0, 8.0
def make_post():
    # 2026-10-23 (decision Q4): held by an M3 x 25 machine screw up through the playfield into an M3 heat-set insert
    # pressed into the FOOT. The old #4 x 1-1/4" wood screw went 13.5 mm into a 12 mm pilot, wedging inside the thin
    # groove core (how the sling post snapped). The insert sits in z 0..~6 under the groove; the hole runs 8 deep so
    # the screw tip (6.7 mm in) never bottoms. Foot 10 mm wide to z 5 for wall round the insert, then 45 deg to 8 mm.
    p = zcyl(8.0, 0, 24.0)
    u(p, zcyl(POST_FOOT_D, 0, POST_FOOT_H), zcyl(POST_FOOT_D, POST_FOOT_H, POST_FOOT_H + 1.0, d1=8.0))
    cut(p, zcyl(POST_INSERT_D, -1, POST_INSERT_DEPTH))
    cut(p, insert_lead(d=POST_INSERT_D))                              # the foot prints on the bed
    # groove for an AS568-202 O-ring (sold as 1/4" ID x 1/2" OD x 1/8"; really 5.94 ID x 3.53 thick): 3.6 wide, centred
    # near the ball's centre height. Core stays 6.6; the ring stretches ~11% onto it. Bare posts (LAY posts_bare) are
    # the same part without the ring.
    return cut(p, ring(10, 6.6, 8.6, 12.2))

# ---------------- IR cup (ball sensor) ----------------
# 2026-10-23. A TCRT5000 head (on a 4-wire lead to its module) pushed up into a printed cup that fills a 5/8" hole,
# flush with the playfield top. The cup's IR_SKIN top has a 3.5 x 10 slot over the head's emitter + detector, so the
# head sees a ball from ~1.5 mm and a ball rolling over sags only 0.16 mm into the slot (an open 1/2" hole would drop it
# 2.4 mm: a bump on every pass, and a dimple under a ball resting on the plunger). Print in BLACK (no IR bleed through
# the plastic). The head is a datasheet size (geom_rules TCRT_*): test-print one and try the head before printing all.
# A notch at the bottom lets the leads turn sideways (the shooter cup's leads run in an underside groove).
IR_CUP_D, IR_SKIN, IR_SLOT = 15.875 - 0.2, 1.2, (3.5, 10.0)
def make_ir_cup():
    c = zcyl(IR_CUP_D, UNDER, 0)
    cut(c, rect(-(TCRT_L + 0.3) / 2, (TCRT_L + 0.3) / 2, -(TCRT_W + 0.3) / 2, (TCRT_W + 0.3) / 2, UNDER - 1, -IR_SKIN))
    cut(c, rect(-IR_SLOT[1] / 2, IR_SLOT[1] / 2, -IR_SLOT[0] / 2, IR_SLOT[0] / 2, -IR_SKIN - 1, 1))
    cut(c, rect(-IR_CUP_D, 0, -3.2, 3.2, UNDER - 1, UNDER + 5.0))          # lead notch toward -x
    return c

def build():
    app, des, root = new_doc()
    out = {
        "ball_release_cap": (make_release_cap_print(), None),     # floor on the bed; PAUSE to drop the acorn nut in
        "ball_release_bracket": (make_release_bracket(), FLIP),
        "ball_release_sleeve": (make_release_sleeve_print(), None),   # top face on the bed, no supports
        "target_standup": (make_target(), None),
        "spinner_flag": (make_spinner_flag(), ONSIDE),
        "spinner_wall_left": (make_spinner_wall("left"), None),
        "spinner_wall_right": (make_spinner_wall("right"), None),
        "disc": (make_disc(), FLIP),
        "disc_motor_mount": (make_disc_mount(), FLIP),
        "disc_motor_strap": (make_disc_strap(), None),
        "insert": (make_insert(), FLIP),
        "post": (make_post(), None),
        "ir_cup": (make_ir_cup(), FLIP),
    }
    for n, (b, m) in out.items():
        show(root, b, n, visible=n.startswith("ball_release"))
        export(des, b, n + ".stl", m)
        print(n, size(b))
    m, org_z = release_matrix()
    show(root, xf(sol_model(), m), "Release solenoid (ref)")
    pf = cut(rect(300, 406, 0, 70, UNDER, 0), zcyl(SLV_HOLE, UNDER - 1, 1, *POCKET))
    show(root, make_release_sleeve(), "Sleeve in place (ref)")
    show(root, make_release_cap(), "Cap at rest (ref)")
    # fit checks: the cap must not touch the sleeve or the bracket, at rest or fired
    for fired in (False, True):
        cp = make_release_cap(fired)
        for nm, other in (("sleeve", make_release_sleeve()), ("bracket", make_release_bracket())):
            hit = tbm.copy(cp); tbm.booleanOperation(hit, other, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            print("cap %s vs %s: %s" % ("fired" if fired else "rest", nm, "CLEAR" if hit.volume < 1e-6 else "OVERLAP %.4f cm3" % hit.volume))
    hit = make_release_sleeve(); tbm.booleanOperation(hit, make_release_bracket(), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    print("sleeve vs bracket:", "CLEAR" if hit.volume < 1e-6 else "OVERLAP %.4f cm3" % hit.volume)
    show(root, pf, "Playfield (ref)").opacity = 0.4
    show(root, adsk.fusion.TemporaryBRepManager.get().createSphere(P(POCKET[0], POCKET[1], 9.525 - (9.525 - math.sqrt(9.525 ** 2 - 64))), MM(9.525)), "Ball in pocket (ref)")
    print("pocket at (%.1f, %.1f), release axis at (%.1f, %.1f), frame front z %.1f" % (POCKET[0], POCKET[1], release_axis()[0], release_axis()[1], org_z))
    app.activeViewport.fit()

build()
