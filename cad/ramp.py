# The ramp. Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\ramp.py").read())
#
# A U-channel (36 mm inside, 14 mm walls, 2.5 mm floor) that follows layout ramp.path_xyz. It starts flush with the
# playfield next to the spinner, climbs and U-turns over the top lanes, runs down the left side, and ends in a ROUND
# FUNNEL CUP (no corners, so the ball can't stall). The cup floor slopes into a 24 mm hole centred over the left
# inlane, so the ball drops straight into the lane and rolls to the left flipper.
# The channel is built from many short straight pieces (about 7 mm each), so its walls always stay vertical.
# It is split into print pieces at fixed stations. Each piece carries a 12 mm LAP PLATE under the start of the next
# piece: glue them (CA or epoxy) with the next floor sitting on the plate.
# Supports:
#   * ENTRANCE: 2 bosses under the entrance floor, each with an M3 heat-set insert; M3 x 25 screws up through the
#     playfield hold the entrance down (2026-10-23, Q6: before this nothing held it and every ball hit moved it)
#   * 2 legs under the U-turn that stand on the tops of two top-lane guide walls. Each leg has an M3 insert in its foot;
#     one M3 x 50 comes up through the playfield AND the guide wall (3.4 mm hole up its full height) into it, clamping
#     wall and leg together (2026-10-23: the old #4 x 1/2" down through the floor was ~9 mm too short to reach the wall)
#   * 2 arms off the left run, screwed into the cabinet's left side panel (#6 x 1/2" into the wood); take these out to
#     lift the playfield. Their tabs reach the panel at x = -1.6 (the board is centred, 1.6 mm short of each side)
#   * the cup's pad rests on the left slingshot cover, plus 1 arm to the cabinet side at the cup
# Entrance (2026-10-23, Q6): the floor starts as a 0.8 mm lip lying on the playfield (like a real machine's metal flap)
#   and its slope eases in from 3 deg instead of jumping straight to 15.6 deg, so a fast ball doesn't hop.
# U-turn (2026-10-23, Q6): the OUTER wall is 24 mm tall round the turn (14 elsewhere): a fast ball rides up the outer
#   wall there. Top at z <= 68, still ~10 mm under the glass.
# Ramp-made switch: an IR head (TCRT5000 on a 4-wire lead) in the wall of a drop tube under the cup's hole (2026-10-28):
#   every made ramp falls past it within 0-2 mm. (The floor slot before the cup is gone: a board under it would hang
#   into the balls rolling into the left inlane, and a ball rolling off-centre on the 36 mm floor would miss it.)
# Print with tree supports under the floor. PETG or PLA.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

RP = LAY["ramp"]
PTS = [tuple(p) for p in RP["path_xyz"]]
HW = RP["inner_width"] / 2
WALL_T, FLOOR_T, WALL_H = 2.5, 2.5, RP["wall_h"]
CUP_C, CUP_HOLE, FUNNEL = (47.0, 312.0), 21.0, 8.0      # hole 24 -> 21 (2026-10-28): the ball passes the IR head within 0-2 mm
# Ramp-made sensor (2026-10-28, user chose option 1): a TCRT5000 head on a 4-wire lead in the wall of a short DROP TUBE
# under the cup's hole. Every made ramp falls through it. A whole board can't go here: under the ramp end it would hang
# into the balls rolling into the left inlane (board + LM393 reach ~13-17 mm above the playfield, ball top 19.05).
TUBE_BOT = 22.0                  # 2.95 mm over a ball rolling through the inlane underneath
TUBE_WALL = 2.5
HEAD_Z = 26.0                    # head centre height; its 10 mm (2 eyes) lies tangential, 5.4 tall
HEAD_ANG = -90.0                 # head on the FRONT of the tube (audit: 180/-90 clear, -50 hits the sling body). The lead
                                 # (2026-10-31) runs along the cup's arm to the cabinet side, down the side behind the
                                 # target housing, and into the housing's front 45 deg hole (geom_rules TGT_WIRE_HOLES).
                                 # The old route down the sling's wire hole died with the leaf-switch slings (no hole).
HEAD_SKIN = 1.0                  # between the head's face and the bore (window 10 x 3.5 through it)
HEAD_POCKET = (11.0, 6.2, 3.7)   # tangential, tall, radial: the measured 10 x 5.4 x 3.7 head + room (saucer lesson)
STATIONS = [0.0, 0.27, 0.50, 0.76, 1.0]          # print-piece split points (fraction of path length)
LAP = 12.0
TALL_H = 24.0                                      # outer wall round the U-turn
INSERT_D, INSERT_DEPTH = 4.0, 7.0                  # M3 heat-set insert hole (insert <= 6 mm long) + screw tip room
ENTRY_BOSS_D = 9.0          # boss diameter (positions: geom_rules.ramp_entry_points)
LEG_D = 10.0

PATH = ramp_path(LAY)
CUM = cumlen(PATH)
TOTAL = CUM[-1]

def heading(i):
    a, b = (PATH[i], PATH[i + 1]) if i + 1 < len(PATH) else (PATH[i - 1], PATH[i])
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360

def outer_heights():
    """Height of the OUTER wall (right of travel: the turn goes left) at each sample: TALL_H from 20 mm before the turn
    starts (heading past 100 deg) to 20 mm after it ends (heading 262 deg), easing over 15 mm at each end."""
    turn = [i for i in range(len(PATH)) if 100.0 <= heading(i) <= 262.0]
    s0, s1 = CUM[turn[0]] - 20.0, CUM[turn[-1]] + 20.0
    def h(s):
        f = min(1.0, max(0.0, min(s - (s0 - 15.0), (s1 + 15.0) - s) / 15.0))
        return WALL_H + (TALL_H - WALL_H) * f
    return [h(c) for c in CUM]
OUTER_H = outer_heights()

def box3(c, t, w, length, width, height):
    """Box centred at c, long axis t (3D unit), width axis w (horizontal unit), height = t x w."""
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), V(*t), V(*w), MM(length), MM(width), MM(height)))

def seg_dir(i):
    a, b = PATH[i], PATH[i + 1]
    d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(x * x for x in d))
    return [x / L for x in d]

def mitre_normal(j):
    """Unit normal of the joint plane at PATH[j]: the bisector of the two segments meeting there (square at the ends)."""
    if j <= 0: return seg_dir(0)
    if j >= len(PATH) - 1: return seg_dir(len(PATH) - 2)
    a, b = seg_dir(j - 1), seg_dir(j)
    s = [a[k] + b[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in s))
    return [x / L for x in s]

def halfspace(j, keep, slack=0.3):    # 0.02 gave ASM_EDGECOIN (near-coincident faces); 0.3 pokes ~0.02 mm into a bend
    """Box covering the side of the mitre plane at PATH[j] that keep = +1 (ahead) / -1 (behind) does NOT keep.
    slack moves the plane that far into the removed side, so neighbours overlap 2 x slack and fuse into one body."""
    n = mitre_normal(j); hl = math.hypot(n[0], n[1]); w = (-n[1] / hl, n[0] / hl, 0.0)
    c = [PATH[j][k] - keep * n[k] * (100 + slack) for k in range(3)]
    return box3(c, n, w, 200, 200, 200)

# 2026-11-18: each straight sample piece is built long, then trimmed to the mitre planes at both its ends. Before this
# the pieces were square-ended with only 0.6 mm extra at each end: at a 6.6 deg joint the outside of the bend opened
# ~2.4 mm at the wall's outer face, leaving a V-slit through the walls at every joint (slicer preview, ramp_2 worst;
# all 4 pieces had them). Mitred pieces meet face to face at any bend.

def channel(i0, i1):
    """Channel pieces between sample indices i0..i1 (inclusive)."""
    body = None
    for i in range(i0, i1):
        a, b = PATH[i], PATH[i + 1]
        d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(x * x for x in d)); t = [x / L for x in d]
        hl = math.hypot(t[0], t[1]); w = (-t[1] / hl, t[0] / hl, 0.0)
        up = (t[1] * w[2] - t[2] * w[1], t[2] * w[0] - t[0] * w[2], t[0] * w[1] - t[1] * w[0])
        if up[2] < 0: w = (-w[0], -w[1], 0.0); up = (-up[0], -up[1], -up[2])
        mid = [(a[j] + b[j]) / 2 for j in range(3)]
        ext = L + 40.0                                         # built long, trimmed to the mitre planes below
        fl = box3([mid[j] - up[j] * FLOOR_T / 2 for j in range(3)], t, w, ext, 2 * HW + 2 * WALL_T, FLOOR_T)
        right = (t[1] / hl, -t[0] / hl)                        # right of travel = outside of the (left-hand) U-turn
        for s in (-1, 1):
            off = s * (HW + WALL_T / 2)
            outer = (w[0] * s * right[0] + w[1] * s * right[1]) > 0
            wh = (OUTER_H[i] + OUTER_H[i + 1]) / 2 if outer else WALL_H
            c = [mid[0] + w[0] * off + up[0] * wh / 2, mid[1] + w[1] * off + up[1] * wh / 2, mid[2] + up[2] * wh / 2]
            u(fl, box3(c, t, w, ext, WALL_T, wh + FLOOR_T))
        cut(fl, halfspace(i, 1)); cut(fl, halfspace(i + 1, -1))
        body = fl if body is None else u(body, fl)
    return body

def cup():
    """Round funnel cup at the end: a solid puck with a cone-shaped recess down to the 24 mm hole, a half-round wall
    around the front, and straight walls back to where the channel ends. The puck sits on the left slingshot cover."""
    z = PATH[-1][2]
    cx, cy = CUP_C
    ro = HW + WALL_T
    puck = u(zcyl(2 * ro, z - FUNNEL - FLOOR_T, z, cx, cy), rect(cx - ro, cx + ro, cy, PATH[-1][1] + 0.5, z - FLOOR_T, z))
    cut(puck, zcyl(CUP_HOLE, z - FUNNEL, z + 0.01, cx, cy, d1=2 * HW))             # funnel recess (cone)
    u(puck, zcyl(CUP_HOLE + 2 * TUBE_WALL, TUBE_BOT, z - FUNNEL - FLOOR_T + 0.01, cx, cy))   # drop tube
    a = math.radians(HEAD_ANG); rd = (math.cos(a), math.sin(a), 0.0); tg = (-math.sin(a), math.cos(a), 0.0)
    r0 = CUP_HOLE / 2; r1 = r0 + HEAD_SKIN + HEAD_POCKET[2] + 1.5
    def rbox(ra, rb, half_t, z0, z1):
        return box3((cx + rd[0] * (ra + rb) / 2, cy + rd[1] * (ra + rb) / 2, (z0 + z1) / 2), rd, tg, rb - ra, 2 * half_t, z1 - z0)
    u(puck, rbox(r0 - 1, r1, HEAD_POCKET[0] / 2 + 1.5, TUBE_BOT, z - FUNNEL - FLOOR_T + 0.01))        # boss round the head
    cut(puck, zcyl(CUP_HOLE, TUBE_BOT - 1, z, cx, cy))                                # the drop hole, down the tube
    # head pocket, open outward (legs + lead). Cut out past the puck's rim (ro): its top 1.6 mm sits under the cup, and
    # stopping at r1 left the cup's underside hanging over the mouth (4.6 mm opening for a 5.4 mm head, bench 2026-11-04).
    cut(puck, rbox(r0 + HEAD_SKIN, max(r1, ro) + 1, HEAD_POCKET[0] / 2, HEAD_Z - HEAD_POCKET[1] / 2, HEAD_Z + HEAD_POCKET[1] / 2))
    cut(puck, rbox(r0 - 2, r0 + HEAD_SKIN + 0.01, 5.0, HEAD_Z - 1.75, HEAD_Z + 1.75))  # 10 x 3.5 window into the bore
    wall = cut(ring(2 * ro, 2 * HW, z - 0.01, z + WALL_H, cx, cy), rect(cx - 40, cx + 40, cy, cy + 60, z - 5, z + WALL_H + 5))
    for s_ in (-1, 1):
        x0, x1 = sorted((cx + s_ * HW, cx + s_ * ro))
        u(wall, rect(x0, x1, cy, PATH[-1][1] + 0.5, z - 0.01, z + WALL_H))
    pad = zcyl(10.0, z - FUNNEL - FLOOR_T - 1.0, z - FUNNEL - FLOOR_T + 0.01, *LAY["slingshots"]["left"]["top"])  # rests on the cover
    return u(puck, wall, pad)

def floor_only(i0, i1, dz):
    body = None
    for i in range(i0, i1):
        a, b = PATH[i], PATH[i + 1]
        d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(x * x for x in d)); t = [x / L for x in d]
        hl = math.hypot(t[0], t[1]); w = (-t[1] / hl, t[0] / hl, 0.0)
        up = (t[1] * w[2] - t[2] * w[1], t[2] * w[0] - t[0] * w[2], t[0] * w[1] - t[1] * w[0])
        if up[2] < 0: w = (-w[0], -w[1], 0.0); up = (-up[0], -up[1], -up[2])
        mid = [(a[j] + b[j]) / 2 for j in range(3)]
        fl = box3([mid[j] - up[j] * (FLOOR_T / 2 + dz) for j in range(3)], t, w, L + 40.0, 2 * HW + 2 * WALL_T, FLOOR_T)
        cut(fl, halfspace(i, 1)); cut(fl, halfspace(i + 1, -1))
        body = fl if body is None else u(body, fl)
    return body

RSW = (47.0, 344.0)        # ramp-made switch: just before the funnel cup, on the channel centre line
def ramp_switch_slot(piece):
    """IR window for the ramp-made switch: a 3.5 x 10 mm slot through the floor (a ball sags only 0.16 mm into it).
    The TCRT5000 looks up through it from a holder under the floor (designed after measurement M1). Every ball that
    makes the ramp rolls over it on the way into the cup (MCP B5)."""
    z = PATH[-1][2]
    return cut(piece, rect(RSW[0] - 1.75, RSW[0] + 1.75, RSW[1] - 5, RSW[1] + 5, z - FLOOR_T - 1, z + 1))

def entry_boss_points():
    return ramp_entry_points(LAY, with_z=True)

def entry_bosses():
    """Two bosses from the playfield up into the entrance floor; each takes an M3 insert from below."""
    b = None
    for x, y, z in entry_boss_points():
        bo = zcyl(ENTRY_BOSS_D, 0, z - 0.5, x, y)
        b = bo if b is None else u(b, bo)
    return b

def idx_at(frac):
    target = frac * TOTAL
    for i, c in enumerate(CUM):
        if c >= target: return i
    return len(CUM) - 1

GUIDE_TOP = 22.0
def leg(xy, frac):
    """Leg standing on top of a top-lane guide wall (no new obstacle on the playfield: it is above the 19 mm ball).
    M3 insert in its foot; an M3 x 50 comes up through the playfield and the guide wall into it."""
    z = PATH[idx_at(frac)][2]
    l = zcyl(LEG_D, GUIDE_TOP, z - FLOOR_T + 0.5, *xy)
    u(l, rect(xy[0] - LEG_D / 2, xy[0] + LEG_D / 2, xy[1] - 8, xy[1] + 8, GUIDE_TOP, GUIDE_TOP + 4))   # foot along the wall
    return cut(l, zcyl(INSERT_D, GUIDE_TOP - 1, GUIDE_TOP + 11, *xy), insert_lead(*xy, z=GUIDE_TOP, d=INSERT_D))    # insert + room for the screw tip (9.7 mm in)

SIDE_X = -1.6        # the cabinet's left side panel (board 404.8 wide, centred in the 408 opening)
def wall_arm(frac):
    """Arm from the channel's outer (left) wall to a tab against the cabinet's left side panel."""
    i = idx_at(frac); p = PATH[i]
    zb = p[2] - FLOOR_T
    arm = rect(SIDE_X, p[0], p[1] - 4, p[1] + 4, zb - 6, zb)
    tab = rect(SIDE_X, 3.0, p[1] - 10, p[1] + 10, zb - 16, zb)
    cut(tab, cyl((SIDE_X - 1, p[1], zb - 9), (4, p[1], zb - 9), WOOD6))
    return u(arm, tab)

def joint_cut(j, keep):
    """Box covering the side of the plane through PATH[j] (normal = the path direction there) that keep = +1 (ahead)
    / -1 (behind) does NOT keep. Same mitre plane the sample pieces use (2026-11-18), no slack: pieces butt exactly."""
    return halfspace(j, keep, slack=0.0)

def post_clearance():
    """A notch round every free post the ramp passes over (post (250,550) grazed ramp_1's outer wall by 0.2 mm)."""
    b = None
    for p in post_points(LAY):
        n = zcyl(POST_FOOT_D + 1.0, -1, 25.0, *p)
        b = n if b is None else u(b, n)
    return b

def make_pieces():
    """The 4 print pieces in playfield position (also used by export_machine.py and audit_machine.py)."""
    idx = [idx_at(f) for f in STATIONS]; idx[-1] = len(PATH) - 1
    pieces = []
    for k in range(len(idx) - 1):
        i0, i1 = idx[k], idx[k + 1]
        b = channel(i0, i1)
        # cut each piece to the mitre plane at its joints so neighbouring print pieces butt (2026-10-23 L10; mitre 11-18)
        for j, keep in ((i0, 1), (i1, -1)):
            if 0 < j < len(PATH) - 1: cut(b, joint_cut(j, keep))
        if k < len(idx) - 2:                     # lap plate under the next piece's first 12 mm
            j = i1; acc = 0.0
            while j < len(PATH) - 1 and acc < LAP: acc += math.dist(PATH[j], PATH[j + 1]); j += 1
            # 2026-11-18: the plate also runs LAP back under this piece's own floor. Before, its only join to its own
            # piece was the sliver at the joint plane (0.6 mm, then 0.3 after the mitre fix): ramp_2's printed plate
            # snapped off in the user's hand. Now it is fused over 12 x 41 mm, the same as the area it carries.
            jb = i1; acc = 0.0
            while jb > i0 and acc < LAP: acc += math.dist(PATH[jb - 1], PATH[jb]); jb -= 1
            u(b, floor_only(jb, j, FLOOR_T))
        pieces.append(b)
    u(pieces[-1], cup())
    u(pieces[0], entry_bosses())
    for xy, f in zip(RP["legs_on_guides"], RP["leg_fracs"]): u(pieces[1], leg(xy, f))
    u(pieces[2], wall_arm(RP["arm_fracs"][0]))
    u(pieces[3], wall_arm(min(RP["arm_fracs"][1], 0.995)))
    # entry wing: the left wall continues down to the post at (203,455), flush on the playfield
    e0 = PATH[0]
    u(pieces[0], rect(e0[0] - HW - WALL_T, e0[0] - HW, square_end_y(e0[1] + 1, LAY["posts_r5"][-1][1]), e0[1] + 1, 0, WALL_H))   # starts 1 mm past the post's rubber
    for k, b in enumerate(pieces):
        cut(b, rect(-50, 500, -50, 900, -30, 0))                       # nothing below the playfield top
        cut(b, post_clearance())
    for x, y, z in entry_boss_points(): cut(pieces[0], zcyl(INSERT_D, -1, INSERT_DEPTH, x, y), insert_lead(x, y, d=INSERT_D))
    return pieces

def build():
    app, des, root = new_doc()
    for k, b in enumerate(make_pieces()):
        name = "ramp_%d" % (k + 1)
        show(root, b, name); export(des, b, name + ".stl"); print(name, size(b))
    # 2026-11-04 bench-test piece for the ramp-made sensor: just the funnel cup + drop tube + head pocket, cut flat at
    # the cup's rim and printed UPSIDE DOWN (rim on the bed, tube up): no supports, a few grams instead of all of ramp_4.
    # The pocket, window and bore are the real ones, so a pass here is a pass for ramp_4.
    zt = PATH[-1][2]; cx, cy = CUP_C
    t = cut(cup(), rect(cx - 60, cx + 60, cy - 60, cy + 80, zt, zt + 50))       # walls off at the rim
    cut(t, rect(cx - 60, cx + 60, cy + HW + WALL_T, cy + 80, -10, zt + 1))      # the channel stub behind the cup off
    cut(t, zcyl(10.4, zt - FUNNEL - FLOOR_T - 1.5, zt - FUNNEL - FLOOR_T, *LAY["slingshots"]["left"]["top"]))   # pad off (it overhangs the rim when flipped)
    show(root, t, "ramp_cup_test"); export(des, t, "ramp_cup_test.stl", FLIP); print("ramp_cup_test", size(t))
    print("path length %.0f mm" % TOTAL)
    print("entrance inserts at", [(round(x, 1), round(y, 1), round(z, 1)) for x, y, z in entry_boss_points()])
    print("outer wall %.0f mm from s = %.0f to %.0f" % (TALL_H, next(c for c, h in zip(CUM, OUTER_H) if h > WALL_H), max(c for c, h in zip(CUM, OUTER_H) if h > WALL_H)))
    app.activeViewport.fit()

build()
