# Slingshots (left + right). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\slingshot.py").read())
#
# How it works:
#   * SLING BODY (printed, sits on the playfield): a thin triangular base plate between the three layout points
#     top / bottom / corner, with an 8 mm post printed at each corner. A rubber ring (3" ID x 1/8" O-ring) is stretched
#     around ALL THREE posts, like a real machine, in a groove at the ball's centre height (9.5 mm). ~24% stretch.
#     (Until 2026-10-21 the ring went round 2 posts over 16 mm walls: the ring rode up above the ball, the ball hit
#     plastic, and the switch was walled off from the rubber.) The inlane guides moved out 3 mm (left) / 2 mm (right)
#     so the inlanes stay wider than the ball with rubber on that side.
#   * SWITCHES (2026-10-29): 2 LEAF SWITCHES per sling (Marco, measured M2), one each side of the kicker finger, so a
#     hit anywhere on the kick rubber closes one. A 68.5 mm switch can't lie inside the triangle (only ~24 mm deep
#     inside the rubber), so each one HANGS UNDER THE PLAYFIELD on a printed block (sling_leaf_mount: 2 x M3 through
#     the stack's eyelets into M3 inserts), blades vertical, and the LONG blade's tip comes up through a 3/8" hole
#     until it stands 13 mm above the playfield, just behind the rubber (rubber presses it 0.5 mm at rest; a hit
#     has to push it ~1 mm more to close the 1.0 mm contact gap). The 2 back tabs are the switch (solder there, under
#     the playfield); the side tab is mechanical only. (Was one KW12-3 roller switch: hits on the far half of the
#     rubber didn't reach it.)
# Built in world (playfield) mm for the left side; the right side is the mirror image about x = 189 (378 - x).
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

SL = LAY["slingshots"]["left"]
T0, B0, C0 = SL["top"], SL["bottom"], SL["corner"]
POST_D, POST_H = 8.0, 24.0
BASE_H = 5.5                         # base plate: as thick as fits under the switch's roller (z 6.25)
PLATE_OUT = 5.5                      # plate reaches 5.5 mm out past each post-to-post line, under the rubber (z 8+), so
                                     # each post's 12 mm foot sits inside the plate. A ball on the rubber clears its edge by ~1 mm
GROOVE_D, GROOVE_Z = 6.0, (7.7, 11.3) # rubber groove in every post, centred on the ball's centre (19.05 ball)
RUB_IN = GROOVE_D / 2                # kick-face rubber's inner surface, off the T-C line
FINGER_W, FINGER_T, FINGER_TOP = 30.0, 5.0, 16.0
FINGER_REST = 2.0                    # reference k for the slider, bracket and solenoid (unchanged since 10-19)
# 2026-10-30 bench test: with the finger 1 mm behind the rubber, a hit could only move the rubber 1 mm (less near the
# switches) and ~10% of hits fired. The finger tab now sits FINGER_BACK further back ON THE SLIDER (slider body, bracket,
# solenoid all unchanged): 4 mm of free rubber, 8 mm of push when fired.
# 2026-10-31 bench test #2: still too close to set the switches between "refires off its own rebound" and "the finger
# blocks the rubber". FINGER_BACK 3 -> 5: finger 6 mm behind the rubber, 6 mm of push. Body notch, slot and the
# middle body screw moved to suit.
FINGER_BACK = 5.0
FINGER_FACE = FINGER_REST - FINGER_BACK   # finger's outer face at rest (k)
NOTCH_K0 = FINGER_FACE - FINGER_T - 2.0   # body notch's back edge
# Hold-down (2026-10-22): 3 x #4 x 1/2" flat-head screws DOWN through countersunk bosses in the plate. The posts get no
# screw: a #4 from below into the 6 mm groove core wedged the post and tore it off the plate at the first try.
SCREW_SK = ((42.0, -6.0), (77.0, -18.0), (113.0, -8.0))   # middle one -15 -> -18 on 10-31 (deeper finger notch)   # (s, k), clear of the finger opening, switch pad, wire hole
SCREW_BOSS_D, SCREW_BOSS_H = 9.0, BASE_H
FLARE_D, FLARE_H = 12.0, 2.0                     # cone at each post's foot, so the post/plate joint isn't a sharp corner
# Leaf switch as MEASURED 2026-10-29 (sheet M2). Switch frame: w along the blades from the stack's back end (0) to the
# long blade's tip; t across the stack from the face on the long-blade side (0); h across the blade width (centred).
LF_A, LF_STACK_T, LF_SHORT, LF_GAP, LF_CONTACT_W = 68.5, 8.9, 34.2, 1.0, 49.5
LF_BLADE_W, LF_STACK_H, LF_HOLE_PITCH, LF_HOLE_W0, LF_HOLE_D, LF_STACK_L = 6.3, 9.4, 9.0, 4.5, 3.5, 18.8
LF_TAB_OUT, LF_SIDE_TAB_OUT, LF_SIDE_TAB_W = 9.7, 7.4, 14.4
LF_LONG_T, LF_SHORT_T = 1.7, 4.8
LF_S = (28.0, None)                  # switch s positions: 28 from the top post, and the same from the corner post
LF_TIP_Z = 13.0                      # long blade tip height above the playfield (rubber band z 8-11)
LF_PRELOAD = 0.5                     # rubber presses the long blade in this much at rest
LF_BLADE_K = RUB_IN + LF_PRELOAD     # long blade's plane (k): inside the rubber's inner face by the preload
LF_K0 = LF_BLADE_K + LF_LONG_T       # stack face (t = 0) k
LF_Z0 = LF_TIP_Z - LF_A              # stack back end z
LF_HOLE = 12.7                       # 1/2" hole through plate + playfield round the long blade. Was 3/8" (10-29): only
                                     # ~1.3 mm past the blade's edges, and a mount a little off made the blade rub (10-30)
LF_HOLE_K = LF_BLADE_K - (LF_SHORT_T - LF_LONG_T) / 2   # centred on the blade pack
MNT_T, MNT_FL_K, MNT_FL_S = 10.8, 16.0, 9.0              # mount block thickness (k), flange depth past it, flange half-width
MNT_SCREW = ((-5.0, 18.8), (5.0, 18.8))                  # #6 x 1/2" in the flange: (s offset, k depth past the block face)
MNT_SLOT = 3.0                       # flange holes are slots +-3 mm along k (+-2 on 10-30), so each switch slides until its
                                     # blade presses the rubber (pilots stay at the slot centres)
SLIDER_L, SLIDER_Z0 = 16.0, UNDER - 18.5
TAB_K0 = -6.0                        # bracket screw tabs' inner end (k)
AX_Z = UNDER - SOL_Z1 - 2.0          # plunger axis height: frame top edge 2 mm under the playfield

def frame(side):
    F = (lambda p: (p[0], p[1])) if side == "left" else (lambda p: (378.0 - p[0], p[1]))
    T, B, C = F(T0), F(B0), F(C0)
    L = math.hypot(C[0] - T[0], C[1] - T[1]); d = ((C[0] - T[0]) / L, (C[1] - T[1]) / L)
    n = (-d[1], d[0])
    if (B[0] - T[0]) * n[0] + (B[1] - T[1]) * n[1] > 0: n = (-n[0], -n[1])    # n points out of the triangle
    return T, B, C, d, n, L

def at(T, d, n, s, k):               # point s along the kick face from T, k out along n
    return (T[0] + d[0] * s + n[0] * k, T[1] + d[1] * s + n[1] * k)

def tri_prism(a, b, c, z0, z1):
    """Solid triangle a-b-c between z0 and z1 (as the intersection of three half-space boxes)."""
    body = rect(min(a[0], b[0], c[0]) - 1, max(a[0], b[0], c[0]) + 1, min(a[1], b[1], c[1]) - 1, max(a[1], b[1], c[1]) + 1, z0, z1)
    for p, q, r in ((a, b, c), (b, c, a), (c, a, b)):
        dd = (q[0] - p[0], q[1] - p[1]); L = math.hypot(*dd); dd = (dd[0] / L, dd[1] / L); nn = (-dd[1], dd[0])
        if (r[0] - p[0]) * nn[0] + (r[1] - p[1]) * nn[1] > 0: nn = (-nn[0], -nn[1])
        m = ((p[0] + q[0]) / 2 + nn[0] * 200, (p[1] + q[1]) / 2 + nn[1] * 200)
        cut(body, obox(m, dd, L + 600, 400, z0 - 1, z1 + 1))
    return body

def make_body(side):
    T, B, C, d, n, L = frame(side)
    b = tri_prism(T, B, C, 0, BASE_H)
    # 2026-10-22: the 3 mm plate snapped at the sharp top corner while the rubber went on (the post hung on a sliver of
    # plate). Now 5.5 mm thick, and a 5.5 mm strip out past every edge, under the rubber, so each post's foot is surrounded.
    for p, q in ((T, B), (B, C), (C, T)):
        dd = (q[0] - p[0], q[1] - p[1]); Lq = math.hypot(*dd); dd = (dd[0] / Lq, dd[1] / Lq); nn = (-dd[1], dd[0])
        r = [x for x in (T, B, C) if x not in (p, q)][0]
        if (r[0] - p[0]) * nn[0] + (r[1] - p[1]) * nn[1] > 0: nn = (-nn[0], -nn[1])
        u(b, obox(((p[0] + q[0]) / 2 + nn[0] * PLATE_OUT / 2, (p[1] + q[1]) / 2 + nn[1] * PLATE_OUT / 2), dd, Lq, PLATE_OUT, 0, BASE_H))
    # finger notch, open on the rubber side so the finger can kick out. Finger at rest k -8..-3 since 10-31 (-3..2 until
    # 10-30, -6..-1 on 10-30); the notch's back edge (k -10) is 2 mm behind it and 1 mm behind the playfield slot's
    cut(b, obox(at(T, d, n, L / 2, (NOTCH_K0 + 7.0) / 2), d, FINGER_W + 4, 7.0 - NOTCH_K0, -1, BASE_H + 1))
    for p in (T, B, C):
        u(b, zcyl(FLARE_D, 0, BASE_H, *p))                                   # plate goes all the way round each post
        u(b, zcyl(FLARE_D, BASE_H, BASE_H + FLARE_H, *p, d1=POST_D))         # flared foot
        u(b, zcyl(POST_D, 0, POST_H, *p))
        cut(b, ring(POST_D + 2, GROOVE_D, *GROOVE_Z, *p))                  # rubber groove
        cut(b, zcyl(4.0, POST_H - 6, POST_H + 1, *p))                        # M3 heat-set insert for the cover (solid post below it)
    for s_, k_ in SCREW_SK:                                                  # countersunk #4 flat heads, screwed down from the top
        q = at(T, d, n, s_, k_)
        u(b, zcyl(SCREW_BOSS_D, 0, SCREW_BOSS_H, *q))
        cut(b, zcyl(3.0, -1, SCREW_BOSS_H + 1, *q))
        cut(b, zcyl(3.0, SCREW_BOSS_H - 1.9, SCREW_BOSS_H, *q, d1=6.4))
        cut(b, zcyl(6.4, SCREW_BOSS_H - 0.01, SCREW_BOSS_H + 1, *q))
    # 1/2" holes for the 2 leaf switches' long blades (3/8" until 10-30; the KW12-3 pad, pilots and wire hole are gone)
    for s_ in leaf_s(L):
        cut(b, zcyl(LF_HOLE, -1, BASE_H + 1, *at(T, d, n, s_, LF_HOLE_K)))
    return b

def leaf_s(L):
    return (LF_S[0], L - LF_S[0])

def leaf_point(T, d, n, s_sw, h, t, w):
    q = at(T, d, n, s_sw + h, LF_K0 - t)
    return (q[0], q[1], LF_Z0 + w)

def leaf_box(T, d, n, s_sw, h0, h1, t0, t1, w0, w1):
    c = at(T, d, n, s_sw + (h0 + h1) / 2, LF_K0 - (t0 + t1) / 2)
    return obox(c, d, h1 - h0, t1 - t0, LF_Z0 + w0, LF_Z0 + w1)

def switch_model(side, pressed=False):
    """Reference: both leaf switches of one sling (stack, 2 blades 0.3 thick for visibility, contacts, back tabs)."""
    T, B, C, d, n, L = frame(side)
    out = None
    for s_sw in leaf_s(L):
        hw = LF_BLADE_W / 2
        sw = leaf_box(T, d, n, s_sw, -LF_STACK_H / 2, LF_STACK_H / 2, 0, LF_STACK_T, 0, LF_STACK_L)
        u(sw, leaf_box(T, d, n, s_sw, -hw, hw, LF_LONG_T - 0.15, LF_LONG_T + 0.15, LF_STACK_L - 0.1, LF_A))
        u(sw, leaf_box(T, d, n, s_sw, -hw, hw, LF_SHORT_T - 0.15, LF_SHORT_T + 0.15, LF_STACK_L - 0.1, LF_STACK_L + LF_SHORT))
        g0 = LF_LONG_T + 0.15; g1 = LF_SHORT_T - 0.15; gap0 = (g0 + g1) / 2 - LF_GAP / 2; gap1 = (g0 + g1) / 2 + LF_GAP / 2
        u(sw, leaf_box(T, d, n, s_sw, -1, 1, g0 - 0.01, gap0, LF_CONTACT_W - 1, LF_CONTACT_W + 1))
        u(sw, leaf_box(T, d, n, s_sw, -1, 1, gap1, g1 + 0.01, LF_CONTACT_W - 1, LF_CONTACT_W + 1))
        for tt in (LF_LONG_T, LF_SHORT_T):
            u(sw, leaf_box(T, d, n, s_sw, -1.5, 1.5, tt - 0.15, tt + 0.15, -LF_TAB_OUT, 0.01))
        out = sw if out is None else u(out, sw)
    return out

def mount_local(slotted=True):
    """sling_leaf_mount in its own frame: x = h (along the kick face), y = k (outward), z up; the switch's stack face
    toward the rubber at y = 0 (= LF_K0), stack back end at z = 0. Symmetric in x, so one part fits all 4 spots."""
    yb = -LF_STACK_T                          # block face (the stack's inner face)
    blk = rect(-LF_STACK_H / 2, LF_STACK_H / 2, yb - MNT_T, yb, 0, UNDER - LF_Z0)
    fl = rect(-MNT_FL_S, MNT_FL_S, yb - MNT_T - MNT_FL_K, yb - MNT_T + 0.01, UNDER - LF_Z0 - 4, UNDER - LF_Z0)
    u(blk, fl)
    for ds, kk in MNT_SCREW:
        y = yb - MNT_T - kk + MNT_T
        if not slotted:                    # drill_audit: the pilot is the slot's centre
            cut(blk, zcyl(WOOD6, UNDER - LF_Z0 - 5, UNDER - LF_Z0 + 1, ds, y)); continue
        for yy in (y - MNT_SLOT, y + MNT_SLOT):
            cut(blk, zcyl(WOOD6, UNDER - LF_Z0 - 5, UNDER - LF_Z0 + 1, ds, yy))
        cut(blk, rect(ds - WOOD6 / 2, ds + WOOD6 / 2, y - MNT_SLOT, y + MNT_SLOT, UNDER - LF_Z0 - 5, UNDER - LF_Z0 + 1))
    for w in (LF_HOLE_W0, LF_HOLE_W0 + LF_HOLE_PITCH):             # M3 inserts for the 2 stack screws
        cut(blk, cyl((0, yb + 0.01, w), (0, yb - 7.5, w), 4.0))
        cut(blk, tbm.createCylinderOrCone(P(0, yb + 0.01, w), MM(2.5), P(0, yb - 0.5, w), MM(2.0)))   # lead-in
    return blk

def mount_matrix(side, s_sw):
    T, B, C, d, n, L = frame(side)
    o = at(T, d, n, s_sw, LF_K0)
    ez = (0, 0, 1); ey = (n[0], n[1], 0); ex = (ey[1] * ez[2] - ey[2] * ez[1], ey[2] * ez[0] - ey[0] * ez[2], ey[0] * ez[1] - ey[1] * ez[0])
    return mat((o[0], o[1], LF_Z0), ex, ey, ez)

def make_leaf_mounts(side):
    T, B, C, d, n, L = frame(side)
    out = None
    for s_sw in leaf_s(L):
        b = xf(mount_local(), mount_matrix(side, s_sw))
        out = b if out is None else u(out, b)
    return out

def band_model(side):
    """Reference: the stretched ring round all three post grooves (2.9 mm thick when stretched)."""
    T, B, C, d, n, L = frame(side)
    r0, r1 = GROOVE_D / 2, GROOVE_D / 2 + 2.9
    z0, z1 = sum(GROOVE_Z) / 2 - 1.45, sum(GROOVE_Z) / 2 + 1.45
    band = None                     # three straight strips + a ring round each post
    for p, q in ((T, B), (B, C), (C, T)):
        dd = (q[0] - p[0], q[1] - p[1]); Lq = math.hypot(*dd); dd = (dd[0] / Lq, dd[1] / Lq); nn = (-dd[1], dd[0])
        r = [x for x in (T, B, C) if x not in (p, q)][0]
        if (r[0] - p[0]) * nn[0] + (r[1] - p[1]) * nn[1] > 0: nn = (-nn[0], -nn[1])
        k = (r0 + r1) / 2
        strip = obox(((p[0] + q[0]) / 2 + nn[0] * k, (p[1] + q[1]) / 2 + nn[1] * k), dd, Lq, r1 - r0, z0, z1)
        band = strip if band is None else u(band, strip)
    for p in (T, B, C):
        u(band, ring(2 * r1, 2 * r0, z0, z1, *p))
    return band

def make_cover(side):
    T, B, C, d, n, L = frame(side)
    c = tri_prism(at(T, d, n, -6, 4) if True else T, B, at(T, d, n, L + 6, 4), POST_H, POST_H + 2.5)
    c = u(c, tri_prism(T, B, C, POST_H, POST_H + 2.5))
    for p in (T, B, C):
        cut(c, zcyl(3.4, POST_H - 1, POST_H + 4, *p))
        cut(c, zcyl(6.0, POST_H + 1.0, POST_H + 4, *p))                      # screw head pocket
    return c

def sol_matrix(side):
    T, B, C, d, n, L = frame(side)
    # pin at rest sits 3 mm past the slider's outer end (n), on the slider centre line (s = L/2), at axis height
    slider_out = FINGER_REST + 3.0
    pin = at(T, d, n, L / 2, slider_out + 1.0 + TIP_HOLE)
    org = (pin[0] + n[0] * (-PIN_REST), pin[1] + n[1] * (-PIN_REST), AX_Z)    # S origin = frame front face on the axis
    ez = (0, 0, 1); ex = (n[0], n[1], 0); ey = (ez[1] * ex[2] - ez[2] * ex[1], ez[2] * ex[0] - ez[0] * ex[2], ez[0] * ex[1] - ez[1] * ex[0])
    return mat(org, ex, ey, ez), ey

def make_slider(side):
    T, B, C, d, n, L = frame(side)
    mid = L / 2
    k0, k1 = FINGER_REST - FINGER_T - SLIDER_L + FINGER_T + 2.0, FINGER_REST + 3.0     # slider spans k0..k1 along n
    s = obox(at(T, d, n, mid, (k0 + k1) / 2), n, k1 - k0, FINGER_W, SLIDER_Z0, UNDER - 0.6)
    u(s, obox(at(T, d, n, mid, FINGER_FACE - FINGER_T / 2), n, FINGER_T, FINGER_W, UNDER - 0.61, FINGER_TOP))
    m, _ = sol_matrix(side)
    u(s, xf(tongue(PIN_REST - 4.0, PIN_REST + 3.5), m))                 # tongue out of the slider's outer end
    u(s, xf(rect(PIN_REST - TIP_HOLE - 1.0 - 4.0, PIN_REST - TIP_HOLE - 0.9, -6, 6, -4, 4), m))   # boss joining it
    cut(s, xf(cyl((PIN_REST, 0, -8), (PIN_REST, 0, 8), 3.2), m))
    return s

def make_bracket(side):
    T, B, C, d, n, L = frame(side)
    mid = L / 2
    k0, k1 = FINGER_REST - SLIDER_L + 2.0 - 2.0, FINGER_REST + 3.0 + STROKE + 2.0   # rails cover the slider's whole travel
    lip_z0 = SLIDER_Z0 - 3.0
    br = None
    for sgn in (-1, 1):
        side_off = sgn * (FINGER_W / 2 + 0.6)
        rail = obox(at(T, d, n, mid + sgn * (FINGER_W / 2 + 3.1), (k0 + k1) / 2), n, k1 - k0, 5.0, lip_z0, UNDER)
        lip = obox(at(T, d, n, mid + sgn * (FINGER_W / 2 - 1.0), (k0 + k1) / 2), n, k1 - k0, 4.0, lip_z0, SLIDER_Z0 - 0.4)
        # 2026-10-31: the tab starts at k -6 (was k0 = -14): its inner end blocked the switch mounts' flanges from
        # sliding toward the rubber. Screw unchanged at (k0 + k1) / 2.
        tk0 = TAB_K0
        tab = obox(at(T, d, n, mid + sgn * (FINGER_W / 2 + 11), (tk0 + k1) / 2), n, k1 - tk0, 12.0, UNDER - 4, UNDER)
        cut(tab, zcyl(WOOD6, UNDER - 5, UNDER + 1, *at(T, d, n, mid + sgn * (FINGER_W / 2 + 12), (k0 + k1) / 2)))
        part = u(rail, lip, tab)
        br = part if br is None else u(br, part)
    # solenoid wall + a web joining it to the rail on its side
    m, ey = sol_matrix(side)
    w = xf(sol_wall(x0=-4.0, x1=SOL_LEN + 4.0, z0=SOL_Z0 - 4.0, z1=SOL_Z1 + 2.0), m)
    wall_side = -1 if (ey[0] * d[0] + ey[1] * d[1]) > 0 else 1     # which rail the wall is next to
    web = obox(at(T, d, n, mid + wall_side * (SOL_AX + BRK_WALL / 2 + 1.5), (k1 + (FINGER_REST + 3 + 1 + TIP_HOLE - PIN_REST) - 1.0) / 2),
               n, (FINGER_REST + 3 + 1 + TIP_HOLE - PIN_REST) - k1 - 1.0, SOL_AX - FINGER_W / 2 + BRK_WALL + 6, lip_z0, UNDER)
    # screw-down tab beside the wall. 2026-10-22: it used to run 15 mm further and covered the solenoid's B screw (the
    # one 5 mm under the board): no room for its head or a hex key. Now it stops 1 mm short of that head.
    t0, t1 = FINGER_REST + 3 + 1 + TIP_HOLE - PIN_REST + 5, FINGER_REST + 3 + 1 + TIP_HOLE - PIN_REST + 24
    tab2 = obox(at(T, d, n, mid + wall_side * (SOL_AX + BRK_WALL + 8), (t0 + t1) / 2), n, t1 - t0, 16, UNDER - 4, UNDER)
    cut(tab2, zcyl(WOOD6, UNDER - 5, UNDER + 1, *at(T, d, n, mid + wall_side * (SOL_AX + BRK_WALL + 10), (t0 + t1) / 2)))
    u(br, w, web, tab2)
    # keep the slider's path and the plunger clear
    front = FINGER_REST + 3 + 1 + TIP_HOLE - PIN_REST                 # solenoid front face (n)
    cut(br, obox(at(T, d, n, mid, (k0 - 2 + front) / 2), n, front - k0 + 2, FINGER_W + 1.2, SLIDER_Z0 - 0.4, UNDER + 1))
    # 2026-10-21: end bar across the inner ends of the rails. Without it the bracket printed as 2 loose pieces (nothing
    # joined the far rail, and it had only 1 screw). 1.5 mm clear of the slider's inner end at rest.
    u(br, obox(at(T, d, n, mid, k0 - 1.75), n, 4.5, 2 * (FINGER_W / 2 + 5.6), lip_z0, UNDER))
    return br

def slot_cut(side):
    T, B, C, d, n, L = frame(side)
    return obox(at(T, d, n, L / 2, FINGER_FACE - FINGER_T / 2 + STROKE / 2), n, FINGER_T + STROKE + 2, FINGER_W + 2, UNDER - 1, 1)

def build():
    app, des, root = new_doc()
    pf = rect(0, 378, 140, 330, UNDER, 0)
    for side in ("left", "right"):
        cut(pf, slot_cut(side))
    show(root, pf, "Playfield (ref)").opacity = 0.4
    for side in ("left", "right"):
        show(root, switch_model(side), "Switch (ref) " + side)
        show(root, band_model(side), "Rubber (ref) " + side)
        show(root, make_leaf_mounts(side), "Leaf mounts " + side)
        parts = {"sling_body": (make_body(side), None), "sling_cover": (make_cover(side), FLIP),
                 "sling_slider": (make_slider(side), None), "sling_bracket": (make_bracket(side), FLIP)}
        for nme, (b, mm) in parts.items():
            show(root, b, nme + "_" + side)
            export(des, b, "%s_%s.stl" % (nme, side), mm)
            print(nme, side, size(b))
        m, _ = sol_matrix(side)
        show(root, xf(sol_model(), m), "Solenoid (ref) " + side)
    export(des, mount_local(), "sling_leaf_mount.stl", FLIP)       # x4 (2 per sling); flange on the bed
    print("sling_leaf_mount", size(mount_local()))
    app.activeViewport.fit()

build()
