# Kickout saucer ("Hilton"). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\saucer.py").read())
#
# How it works:
#   * CUP (printed) drops into a 1-3/8" hole in the playfield from below; its flange screws to the underside.
#     The ball settles in a shallow cone. "Ball in saucer" = a TCRT5000 module (whole, as bought: bench test B1
#     2026-10-27) under the cup: its head sits in a pocket DEAD CENTRE under the floor and looks up through a 3.5 x 10
#     window at the ball's lowest point (~1 mm, like B1). 2026-10-28: the head was beside the arm slot (8 mm off
#     centre): the ball's surface there faces sideways and the bench test never triggered. The board hangs flat under
#     the flange pointing left (-x), pot facing down, face flat on the flange's bottom, held by 1 x M3x6 into an M3
#     insert in the flange. The flange bottom is one flat face: print rim-up, NO supports.
#     (Was a pin on a KW12-3 roller microswitch: its >100 g click force can't feel a 28 g ball.)
#   * KICKER (2026-10-29, after the fork ARM failed its bench test 0/10): DIRECT. The solenoid hangs tilted 65 deg under
#     the back of the cup with its TAIL (acorn-nut end, pushes out 12 mm when fired) aiming at the ball. A printed FORK
#     glued on the acorn nut runs 2 fingers up through the cup's 2 slots, either side of the sensor strip. Fire: the
#     fingers punch the ball up and down the table along that 65 deg line. No pivot, no link (see the kicker section).
#   * BRACKET: one wall against the solenoid's mounting face (M4 SLOTS along the axis to set the fingertip height) up to
#     the underside, a flange out to the side with 3 x #6 x 1/2", 2 gussets. Same layout as the proven pop bracket.
# Saucer-local frame: centre of the hole at (0,0), playfield top z = 0, +y = up the table.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
# 2026-12-03 COIL AXIS FIX (user calipers, artifacts/measure_saucer_coil): the plunger is CENTRED across the mounting
# face (3.4 / 3.4 mm to the two sides, 8.5 to the face, rod 9.5), not 12 from the A edge as pf_common has it. Rolling the
# coil 180 deg flipped that 2.1 mm error: the real axis sat 2.1 down-front (-KE) of the model instead of 2.1 up-back (+KE)
# as on the old bracket -> fingertips under the ball, kick went UP and back. Here: the real coil (holes 3 from each edge),
# and AX_E puts its axis 2.1 up-back of the design axis = exactly where the old (working) bracket held it, just turned.
SOL_Z0, SOL_Z1 = -SOL_H / 2, SOL_H / 2
HOLE_A = (6.0, SOL_Z0 + 3.0)
HOLE_B = (SOL_LEN - 11.0, SOL_Z1 - 3.0)
AX_E = 2.1

HOLE_D = 34.925                  # 1-3/8" hole saw: in the user's kit (2026-10-28; was 1-1/4", a bit they don't have)
CUP_TOP_ID, CUP_FLOOR_ID, CUP_DEPTH = 28.0, 12.0, 8.0
FLANGE_D = 58.0                  # 58 (was 52): room for the IR board; trimmed front (light insert) and back
FLANGE_SCREWS = ((-20.0, 13.0), (20.0, 13.0))   # #6 x 3/4": behind the IR board (head r 4.75 clears its back edge)
PRONG_X0, PRONG_X1 = 5.2, 8.2    # fork prongs |x| (2026-10-28); slots 0.5 wider a side -> 1.7 wall to the head pocket
SLOT_X0, SLOT_X1 = PRONG_X0 - 0.5, PRONG_X1 + 0.5
FLANGE_BACK_Y = 23.5            # cup flange cut flat at the back (as printed 10-28; was PIVOT y + 13.5 of the old arm)
INSERT_EDGE_Y = -32.0 + 19.05 / 2 + 1.0   # saucer light insert (3/4") centred 32 in front: flange stops 1 mm short (L11)
# IR module (M1 calipers, NOTES 2026-10-26): board 31 x 13.8 x 1; head 10 x 5.4, its top 11.9 + 3.7 above the board
# face; head centre 4.5 from the board's far end; mounting hole 3.2, 6.6 from the pin end (19.9 from the head centre).
# The board points -x (pins to the left): pointing -y put it under the light insert; +y/+x hit the arm and bracket.
TCRT_L, TCRT_W = 11.0, 6.2       # pocket = measured head 10 x 5.4 + 1.0 / + 0.8 (2026-10-28: +0.3 had to be jammed in and broke
                                 # 2 modules getting it out; the board's screw locates it, the pocket only has to clear it). 1.6 wall to the slots
IR_C = (0.0, -5.5)               # head centre: under the ball (tilted table: the ball rests ~2.8 forward on the flat floor);
                                 # y -5.5 keeps the board's back edge (y 1.4) clear of the left prong to ~47 deg (stroke = 37)
IR_WIN = (3.5, 10.0)             # window (x, y) = the ir_cup slot
IR_SKIN = 1.2
HEAD_UP = 11.9 + 3.7             # board face -> head top
def cone_z(r): return -CUP_DEPTH + max(0.0, r - CUP_FLOOR_ID / 2) * (CUP_DEPTH - 2.0) / ((CUP_TOP_ID - CUP_FLOOR_ID) / 2)
IR_TOP = cone_z(0.0) - IR_SKIN   # head top: 1.2 under the flat floor (ball bottom sags 0.16 into the window -> ~1 mm)
BOARD_TOP = IR_TOP - HEAD_UP     # board face (head side, up)
FLANGE_T = UNDER - BOARD_TOP     # 6.54 (was 4 + a 2.35 boss): one flat bottom, so the cup prints rim-up with NO
                                 # supports (the flipped print's supports wouldn't come off and split the 1.7 wall)
IR_HOLE = (IR_C[0] - 19.9, IR_C[1])
INSERT_D = 4.0
# Ball at rest: on the flat 12 mm floor (centre z 1.53); it can roll 2.8 mm before the cone stops it, so on the tilted
# table it sits at y ~-2.8: inside the window (y -10.5..-0.5).

# ---------------- 2026-12-03 TURNED KICK (same holes) ----------------
# In the first real game the kick went down the RIGHT OUTLANE (it hit the divider peg at (348,290), ~4.8 deg right of
# the design line). The user's rule for the fix: REUSE EVERY HOLE (no jig under a wired playfield). So the whole kick
# group (finger slots, IR head pocket, fork, coil, bracket wall) turns KICK_TURN about the resting ball, while every
# hole stays where the 2026-11 jig drilled it: 2 cup flange screws, 3 bracket pilots, the 1-3/8" hole.
# New target = the upper half of the RIGHT flipper, between the right sling and the middle (the left flipper needed
# ~36 deg, which put a cup flange screw inside a finger slot). The cup and bracket are new prints; the fork is reused.
# The coil is ROLLED 180 deg about its own axis (mounting face now on the LEFT, -x'), because turned with the wall on the
# right, a bracket pilot landed straight above the wall/web. The bracket is now a thick top plate over the coil (the 3
# old pilots) joined to the wall by the web. ORDER: cup -> bracket (3 screws; one sits over the coil) -> coil + fork
# (2 x M4 from the wall's outside).
KICK_TURN = -21.0                # deg about +z (negative = the kick swings from straight down toward -x, the flippers)
KICK_PIVOT = (0.0, -2.8)         # turn about the resting ball, so the kick axis still runs through it
BOARD_TURN = 180.0               # IR board flipped end for end about its head: now points +x' (the bracket moved to -x'). Pointing -x' its
                                 # far end sat on the left flange screw head; turning it 8 deg cleared that but left 0.86 mm between
                                 # the head pocket and a finger slot. Flipped, the pocket lines up with the slots again (1.6 walls).
OLD_BRK_PILOTS = ((32.1, 33.5), (32.1, 47.6), (24.1, 40.6))   # 2026-10-29 bracket's 3 x #6 pilots (as drilled by jig_under_saucer)
def rk(b, deg=None, about=None):
    """Turn a body built in the kick frame into the cup frame."""
    return rotz(b, KICK_TURN if deg is None else deg, KICK_PIVOT if about is None else about)
def rkp(p, deg=None, about=None):
    a = math.radians(KICK_TURN if deg is None else deg); o = KICK_PIVOT if about is None else about
    dx, dy = p[0] - o[0], p[1] - o[1]
    return (o[0] + dx * math.cos(a) - dy * math.sin(a), o[1] + dx * math.sin(a) + dy * math.cos(a))
def to_kick(p): return rkp(p, -KICK_TURN)
def board_frame(b):
    """IR board / head pocket: kick frame, then the extra BOARD_TURN about the head centre."""
    return rotz(b, BOARD_TURN, IR_C)
IR_HOLE_K = rkp(IR_HOLE, BOARD_TURN, IR_C)                    # board screw (kick frame)
IR_HOLE_W = rkp(IR_HOLE_K)                                     # board screw (cup frame)

def make_cup():
    c = zcyl(HOLE_D - 0.3, UNDER, 0)
    # 2026-12-03: the back cut is in the KICK frame (room for the turned bracket web); the front cut stays in the cup
    # frame (the light insert is in the wood). Re-cut the back of the circle in the kick frame:
    fl = zcyl(FLANGE_D, UNDER - FLANGE_T, UNDER + 0.01)
    cut(fl, rk(rect(-FLANGE_D, FLANGE_D, FLANGE_BACK_Y, FLANGE_D, UNDER - FLANGE_T - 1, UNDER + 1)))
    cut(fl, rect(-FLANGE_D, FLANGE_D, -FLANGE_D, INSERT_EDGE_Y, UNDER - FLANGE_T - 1, UNDER + 1))
    tg = rect(IR_HOLE[0] - 4, IR_C[0], IR_HOLE[1] - 5, IR_HOLE[1] + 5, UNDER - FLANGE_T, UNDER + 0.01)   # tongue out to the board's hole
    u(fl, rk(board_frame(tg)))
    u(c, fl)
    cut(c, zcyl(CUP_TOP_ID, -2.0, 0.01))                                       # straight upper part (2 mm)...
    cut(c, zcyl(CUP_FLOOR_ID, -CUP_DEPTH, -2.0 + 0.01, d1=CUP_TOP_ID))        # ...into a cone that centres the ball (S2: was a no-op)
    for sx in (-1, 1):                      # 2 prong slots (kick frame): back wall + floor + flange (0.5 a side)
        cut(c, rk(rect(*sorted((sx * SLOT_X0, sx * SLOT_X1)), -12, HOLE_D, UNDER - FLANGE_T - 1, 1)))
    for x, y in FLANGE_SCREWS: cut(c, zcyl(WOOD6, UNDER - FLANGE_T - 1, UNDER + 1, x, y))   # cup frame: the drilled pilots
    # IR head pocket (open below for the legs): turned with the board; window: kick frame (between the slots)
    pk = rect(IR_C[0] - TCRT_W / 2, IR_C[0] + TCRT_W / 2, IR_C[1] - TCRT_L / 2, IR_C[1] + TCRT_L / 2, UNDER - FLANGE_T - 1, IR_TOP)
    cut(c, rk(board_frame(pk)))
    cut(c, rk(rect(IR_C[0] - IR_WIN[0] / 2, IR_C[0] + IR_WIN[0] / 2, IR_C[1] - IR_WIN[1] / 2, IR_C[1] + IR_WIN[1] / 2, IR_TOP - 0.01, 1)))
    # the board's face lies flat on the flange's bottom; M3x6 up through the board into an insert pressed in from below
    # (hole open to the wood; M3x8 is too long: 6.4 mm past the board vs 6.54 to the wood)
    cut(c, zcyl(INSERT_D, BOARD_TOP - 1, UNDER + 0.01, *IR_HOLE_W))
    cut(c, insert_lead(*IR_HOLE_W, z=BOARD_TOP, d=INSERT_D))                   # this face prints on the bed
    return c

def make_ir_board():
    """Reference only (audit + screenshot): the module, its LM393/pot below, header + plugged Dupont housings."""
    x0, y0 = IR_C[0] + 4.5, IR_C[1]
    b = rect(x0 - 31, x0, y0 - 6.9, y0 + 6.9, BOARD_TOP - 1, BOARD_TOP)
    u(b, rect(x0 - 23, x0 - 11, y0 - 4, y0 + 4, BOARD_TOP - 6, BOARD_TOP - 0.99))
    u(b, rect(x0 - 55, x0 - 31 + 0.01, y0 - 5.2, y0 + 5.2, BOARD_TOP - 3.6, BOARD_TOP - 1))
    u(b, rect(IR_C[0] - 2.7, IR_C[0] + 2.7, IR_C[1] - 5, IR_C[1] + 5, IR_TOP - 3.7, IR_TOP))
    return rk(board_frame(b))

# ---------------- direct kicker (2026-10-29) ----------------
# The fork ARM failed its bench test (0 of 10 out): its tip sat straight above the pivot, so the swing went forward and
# DOWN while the ball has to climb 8 mm out of the cup. Now the solenoid itself is the kicker, like a real kickout hole:
# it hangs TILTED under the back of the cup with its TAIL (the end that pushes out when the coil fires) pointing at the
# ball. A printed FORK glued on the tail's acorn nut runs its two fingers up through the cup's two existing slots (either
# side of the sensor strip). Fire: the whole fork moves 12 mm straight along the axis, up and down the table, and the
# fingers punch the ball out. No pivot, no link. The 10-28 cup (sensor passed) is reused as printed.
K_ANG = 65.0                     # kick axis above horizontal. The ball rests against the front cone (y -2.8 on the
                                 # tilted table); a straight path at 65 deg clears the front lip (r 14) by ~1.3 mm,
                                 # 60 deg only ~0.9. Steeper also pushes the ball up the 8 mm it must climb.
KD = (0.0, -math.cos(math.radians(K_ANG)), math.sin(math.radians(K_ANG)))   # unit kick direction (fired motion)
KE = (0.0, math.sin(math.radians(K_ANG)), math.cos(math.radians(K_ANG)))    # perpendicular in the y-z plane (up-back)
BALL_REST = (0.0, -2.8, -CUP_DEPTH + 9.525)                                 # tilted-table rest: on the floor, against the cone
FING_X0, FING_X1 = PRONG_X0, PRONG_X1    # fingers run in the cup's 2 slots (0.5 clearance a side)
FING_GAP = 1.5                   # fingertip to ball at rest (the ball's slice at |x| 5.2 has r 7.98)
FING_E = 2.0                     # finger half-width across the axis (4 mm)
T_TIP = math.sqrt(9.525 ** 2 - FING_X0 ** 2) + FING_GAP      # axis distance ball centre -> fingertips at rest
T_ARM, ARM_LEN, ARM_E = 46.0, 5.0, 4.0                      # cross-bar joining the fingers: fired, its top stays 2.8 under the flange
# The tail's own ACORN NUT is trapped inside the fork's cap (2026-10-29: user calipers: hex 7.7 across flats, 9.9 tall,
# dome tip 13 from the frame's back face at rest, nut NOT touching the frame). Pause the print, drop the nut in hex-down,
# the print closes over it. The fork screws onto the rod by the nut's own (odd, 4.3 mm) thread until the nut bottoms;
# the fingers in the cup slots stop it unscrewing. Metal thread, no glue. Under the nut: a 1.8 floor with a rod hole,
# 1 mm clear of the frame at rest. (Was a glued-on cap: rejected, an impact joint must be mechanical.)
ACORN_AF, ACORN_H, TAIL_OUT = 7.7, 9.9, 13.0
NUT_CLR, NUT_TOP_GAP, FLOOR_T, ROD_HOLE = 0.8, 0.5, 1.8, 5.2   # 2026-10-29: +0.3 had to be FORCED in (same as the 10-28 IR
                                 # pocket). +0.8 = the clearance that dropped in freely (IR head). Pocket 8.5 across flats still
                                 # stops the nut turning: its corners are 8.89 across.
CAP_D = 15.0                     # 2.9 wall round the hex corners
TIP_IN_CAP = 2.5                 # acorn tip this far below the cross-bar's top (the ceiling over the dome is in the bar)
CAP_LEN = TIP_IN_CAP + ACORN_H + FLOOR_T   # 14.2: floor 1.8 under the nut
M4_SLOT = 0.0                    # fixed M4 holes (slots could creep under the kick); position set by the measured nut

def kp(t, e=0.0, x=0.0):
    """Point on the kick axis t mm back (down) from the resting ball centre, offset e across it and x sideways."""
    return (x + BALL_REST[0], BALL_REST[1] - t * KD[1] + e * KE[1], BALL_REST[2] - t * KD[2] + e * KE[2])

def kbox(x0, x1, t0, t1, e0, e1):
    """Box in the kick frame (x sideways, t back along the axis, e across)."""
    m = mat(kp(0), (1, 0, 0), (-KD[0], -KD[1], -KD[2]), KE)     # local X = x, Y = t (back), Z = e
    b = rect(x0, x1, t0, t1, e0, e1)
    return xf(b, m)

def kcyl(t0, t1, d, e=0.0, x=0.0): return cyl(kp(t0, e, x), kp(t1, e, x), d)

def hexprism(af, t0, t1):
    """Hexagonal prism on the kick axis (across flats af) from t0 to t1, built from 3 boxes."""
    h = None
    for k in range(3):
        b = rect(-af / 2, af / 2, -af / (2 * math.sqrt(3)), af / (2 * math.sqrt(3)), 0, t1 - t0)   # local: z along the prism
        m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(60 * k), V(0, 0, 1), P(0, 0, 0)); tbm.transform(b, m)
        h = b if h is None else u(h, b)
    o = kp(t1); m = mat(o, (1, 0, 0), KE, KD)                 # local z = +KD (from t1 toward t0)
    return xf(h, m)

ACORN_TIP_T = T_ARM + TIP_IN_CAP                     # acorn tip (rest), measured along the axis

def make_kfork(fired=False, kick_frame=False):
    f = kcyl(T_ARM, T_ARM + CAP_LEN, CAP_D)
    u(f, kbox(-FING_X1, FING_X1, T_ARM, T_ARM + ARM_LEN, -ARM_E, ARM_E))
    arm_r = math.hypot(FING_X1, ARM_E) + 0.1                  # 45 deg cone under the cross-bar: prints with no supports
    u(f, cyl(kp(T_ARM + ARM_LEN - 0.01), kp(T_ARM + ARM_LEN + arm_r - CAP_D / 2), 2 * arm_r, CAP_D))
    for sx in (-1, 1):
        x0, x1 = sorted((sx * FING_X0, sx * FING_X1))
        u(f, kbox(x0, x1, T_TIP + FING_E, T_ARM + 0.01, -FING_E, FING_E))
        u(f, cyl(kp(T_TIP + FING_E, 0, x0), kp(T_TIP + FING_E, 0, x1), 2 * FING_E))        # rounded tip
    # nut cavity: hex (+0.3) from the nut's base up past its dome tip; floor below with the rod hole
    cut(f, hexprism(ACORN_AF + NUT_CLR, ACORN_TIP_T - NUT_TOP_GAP, ACORN_TIP_T + ACORN_H))
    cut(f, kcyl(ACORN_TIP_T + ACORN_H - 0.01, T_ARM + CAP_LEN + 1, ROD_HOLE))
    sh = STROKE if fired else 0.0                       # + AX_E: the fork rides on the real (shifted) coil axis
    f = xf(f, mat((KD[0] * sh + KE[0] * AX_E, KD[1] * sh + KE[1] * AX_E, KD[2] * sh + KE[2] * AX_E), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    return f if kick_frame else rk(f)

def make_acorn(fired=False):
    """Reference: the acorn nut (hex body + dome) where it sits at rest."""
    a = hexprism(ACORN_AF, ACORN_TIP_T + ACORN_AF / 2, ACORN_TIP_T + ACORN_H)
    u(a, tbm.createSphere(P(*kp(ACORN_TIP_T + ACORN_AF / 2)), MM(ACORN_AF / 2)))
    sh = STROKE if fired else 0.0
    a = xf(a, mat((KD[0] * sh + KE[0] * AX_E, KD[1] * sh + KE[1] * AX_E, KD[2] * sh + KE[2] * AX_E), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    return rk(a)

# solenoid frame S: X along +KD (into the frame from the plunger end = toward the tail and the ball), face on +x.
S_ORIGIN_T = ACORN_TIP_T + TAIL_OUT + SOL_LEN         # frame front face (plunger end)
def s2w():
    o = kp(S_ORIGIN_T, AX_E)
    ys = (1.0, 0.0, 0.0)                               # 2026-12-03: coil ROLLED 180 deg: S -Y (mounting face side) = kick-frame -x
    zs = (KD[1] * ys[2] - KD[2] * ys[1], KD[2] * ys[0] - KD[0] * ys[2], KD[0] * ys[1] - KD[1] * ys[0])
    return mat(o, KD, ys, zs)
def s2c():
    """Solenoid frame -> cup frame (kick frame turned by KICK_TURN)."""
    m = s2w(); r = adsk.core.Matrix3D.create()
    r.setToRotation(math.radians(KICK_TURN), V(0, 0, 1), P(KICK_PIVOT[0], KICK_PIVOT[1], 0)); m.transformBy(r); return m

KW_X0, KW_X1 = -SOL_AX - BRK_WALL, -SOL_AX           # bracket wall (kick-frame x) against the mounting face, now on the LEFT
K_Y0 = 25.0                                           # plate start: 1.5 behind the cup flange's back edge (23.5)
K_Y_FRONT = 17.0                                      # wall's front end below the cup flange
PLATE_T = 10.0                                        # top plate over the coil (bridges from the web to the 3 old pilots)
CB_D, CB_LEFT = 8.0, 4.0                              # #6 pan head (6.7) + 0.8 + ~0.5 counterbores from below (10 merged: the old
                                                      # pilots are only 10.6 apart -> 2.6 walls now), 4 mm of plate under the head:
                                                      # #6 x 1/2" still bites 8.7 mm into the wood, as on the old 4 mm flange

def make_kbracket():
    """Kick frame, then turned into the cup frame. Wall + web on the coil's left, plate over the coil to the 3 old pilots."""
    m = s2w()
    w = sol_wall(x0=-4.0 - M4_SLOT, x1=SOL_LEN + 4.0 + M4_SLOT, z0=SOL_Z0 - 4.0, z1=SOL_Z1 + 4.0)
    w = xf(w, m)
    bb = w.boundingBox
    y1 = bb.maxPoint.y * 10.0
    u(w, rect(KW_X0, KW_X1, K_Y_FRONT, y1, bb.minPoint.z * 10.0 + 6.0, UNDER))      # web from the wall up to the underside
    # front end: square at K_Y_FRONT, then a 45 deg chamfer up to K_Y0 under the cup flange: prints plate-down, no supports
    cut(w, rect(KW_X0 - 1, KW_X1 + 1, -100, K_Y_FRONT, -200, 10))
    zc = UNDER - FLANGE_T - 2.0
    ch = rect(KW_X0 - 1, KW_X1 + 1, -40, 40, 0, 60)
    mch = adsk.core.Matrix3D.create(); mch.setToRotation(math.radians(45), V(1, 0, 0), P(0, 0, 0)); tbm.transform(ch, mch)
    ch = move(ch, 0, K_Y0, zc)
    tbm.booleanOperation(ch, rect(KW_X0 - 2, KW_X1 + 2, -100, K_Y0, -200, 10), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    cut(w, ch)
    pk = [to_kick(p) for p in OLD_BRK_PILOTS]
    px1 = max(p[0] for p in pk) + 7.0
    py1 = max(max(p[1] for p in pk) + 7.0, y1)
    pl = rect(KW_X0, px1, K_Y0, py1, UNDER - PLATE_T, UNDER)
    for x, y in pk:
        cut(pl, zcyl(WOOD6, UNDER - PLATE_T - 1, UNDER + 1, x, y))
        cut(pl, zcyl(CB_D, UNDER - PLATE_T - 1, UNDER - CB_LEFT, x, y))
    u(w, pl)
    for hx, hz in (HOLE_A, HOLE_B):                     # M4 holes LAST (a web once filled them back in, 2026-10-29)
        cut(w, xf(cyl((hx, -SOL_AX - BRK_WALL - 1, hz), (hx, -SOL_AX + 1, hz), M4_CLR), m))
    return rk(w)

def FORK_PRINT():
    """Stand the fork on its cap end: rotate the kick axis (KD) onto +z. Every layer then holds the cross-bar whole, and
    the fingers only ever push along their length (compression)."""
    m = adsk.core.Matrix3D.create(); m.setToRotation(-math.radians(90.0 - K_ANG), V(1, 0, 0), P(0, 0, 0)); return m

EXPORT = True
def build():
    app, des, root = new_doc()
    pf = cut(rect(-60, 60, -50, 90, UNDER, 0), zcyl(HOLE_D, UNDER - 1, 1))
    show(root, pf, "Playfield (ref)").opacity = 0.4
    # 2026-12-03: the fork is UNCHANGED (reused as printed, turned with the coil): not re-exported
    parts = {"saucer_cup": (make_cup(), None),           # rim up, as installed: flat bottom, no supports
             "saucer_bracket": (make_kbracket(), FLIP)}  # plate on the bed
    br = parts["saucer_bracket"][0]
    for hx, hz in (HOLE_A, HOLE_B):                 # the M4 holes must be open (they were filled once by the web)
        plug = xf(cyl((hx, -SOL_AX - BRK_WALL - 0.5, hz), (hx, -SOL_AX + 0.5, hz), 4.0), s2c())
        tbm.booleanOperation(plug, tbm.copy(br), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        if plug.volume > 1e-6: raise RuntimeError("saucer_bracket M4 hole at %s is not open" % ((hx, hz),))
    for n, (b, m) in parts.items():
        show(root, b, n); print(n, size(b))
        if EXPORT: export(des, b, n + ".stl", m)
    show(root, make_kfork(), "Fork (ref)")
    show(root, xf(sol_model(), s2c()), "Solenoid (ref)")
    show(root, make_kfork(True), "Fork fired (ref)").opacity = 0.4
    show(root, make_ir_board(), "IR module (ref)")
    print("IR head top z %.2f, board face z %.2f, flange bottom z %.2f" % (IR_TOP, BOARD_TOP, UNDER - FLANGE_T))
    ball = adsk.fusion.TemporaryBRepManager.get().createSphere(P(0, -2.8, -CUP_DEPTH + 9.525), MM(9.525))
    show(root, ball, "Ball (ref)")
    app.activeViewport.fit()

build()
