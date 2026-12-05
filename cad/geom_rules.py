"""Shared placement rules, used by the CAD scripts (walls.py, small_parts.py, ramp.py), the drill list (holes.py) and the
audit, so a part and its holes can never disagree. Plain Python (no Fusion).
    from geom_rules import *                 (holes.py)
    exec(open(r"C:\\source\\pinball\\cad\\geom_rules.py", encoding="utf-8").read())    (Fusion scripts)
"""
import math

# Rubber posts (post.stl): 8 mm post, an O-ring of ~13 mm OD in its groove. A guide wall that ends at a post stops
# POST_WALL_CLR short of the ring, like a real machine, so the post + rubber sit at the wall's end (chosen 2026-10-23).
# A bare post (LAY "posts_bare", no ring: the inlane-guide tops, decision Q3 2026-10-23) gets the same 1 mm from its
# plastic instead. Since 2026-10-23 a post's foot is POST_FOOT_D wide up to POST_FOOT_H, then a 45 deg chamfer back to
# 8 mm, for wall round its M3 heat-set insert. A ball touching a bare post's 8 mm body never reaches the foot (its
# nearest point, the foot's top edge, stays 0.13 mm clear), so the foot changes no ball path.
POST_R, POST_RING_R, POST_WALL_CLR = 4.0, 6.5, 1.0
POST_FOOT_D, POST_FOOT_H = 10.0, 5.0
WALL_CAP_R = 3.0                      # guide walls are 6 mm thick with round end caps

# The playfield rests on the cabinet's F rails along both sides: as-cut board 404.8 wide (layout x = 0 at its left
# edge), rails 19.05 wide from the side panels, board centred with 1.6 mm each side -> rails under x < 17.5 and
# x > 387.4. Nothing can be screwed up from below there (a #4 pan head is 5.6 across), and nothing can hang below.
RAIL_FREE_X = (17.5 + 2.8 + 1.0, 387.4 - 2.8 - 1.0)

def post_points(LAY):
    """Free-standing rubber posts (the slingshot posts are part of the sling bodies)."""
    sl = {tuple(LAY["slingshots"][s][k]) for s in ("left", "right") for k in ("top", "corner")}
    return [tuple(p) for p in LAY["posts_r5"] if tuple(p) not in sl]

def bare_posts(LAY):
    """Posts with no rubber ring."""
    return {tuple(p) for p in LAY.get("posts_bare", [])}

def post_outer_r(p, bare=()):
    """Radius of what a ball or a wall end meets at post p: its ring, or the foot of a bare post (the foot is the
    widest plastic, 10 mm, up to 5 mm)."""
    return POST_FOOT_D / 2 if tuple(p) in bare else POST_RING_R

def trim_seg(a, b, posts, bare=(), cap_r=WALL_CAP_R):
    """Pull a wall segment's ends back from any post they sit on, so the round end cap stops POST_WALL_CLR short of
    the post's rubber ring (or of a bare post's foot)."""
    a, b = list(a), list(b)
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for p in posts:
        back = post_outer_r(p, bare) + POST_WALL_CLR + cap_r
        if math.dist(a, p) < 0.5: a = [a[0] + d[0] * back, a[1] + d[1] * back]
        if math.dist(b, p) < 0.5: b = [b[0] - d[0] * back, b[1] - d[1] * back]
    return tuple(a), tuple(b)

def square_end_y(y, post_y):
    """A square-ended wall along y whose end is at a post: where the end face goes instead."""
    return post_y - (POST_RING_R + POST_WALL_CLR) if post_y > y - 0.5 else post_y + (POST_RING_R + POST_WALL_CLR)

def seg_pilots(a, b):
    """Screw pilots along a straight guide wall: one per <= 50 mm, centred in each share."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L // 50) + 1)
    return [(a[0] + (b[0] - a[0]) * (k + 0.5) / n, a[1] + (b[1] - a[1]) * (k + 0.5) / n) for k in range(n)]

def arc_pilots(c, r_mid, a0, a1, pf_h):
    """Screw pilots along an arc wall (centreline radius r_mid), skipping any that would land over a side rail or
    off the back of the board."""
    L = math.radians(abs(a1 - a0)) * r_mid; n = max(2, int(L // 50) + 1)
    out = []
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        p = (c[0] + r_mid * math.cos(a), c[1] + r_mid * math.sin(a))
        if RAIL_FREE_X[0] <= p[0] <= RAIL_FREE_X[1] and p[1] < pf_h - 2: out.append(p)
    return out

# AS-BUILT cabinet (NOTES.md 'CABINET AS-CUT'), mm. 23/32" birch everywhere.
IN = 25.4
CAB_T = 18.26                         # ply thickness as measured
CAB_W, CAB_BL, CAB_CL = 17.5 * IN, 31.25 * IN, 31.375 * IN     # outside width, bottom length, side length
CAB_HF, CAB_HB, CAB_D_H = 7.5 * IN, 11 * IN, 7.25 * IN          # side height front/back (standing on B), front panel D
SIDE_TOP_LEN = math.hypot(CAB_CL, CAB_HB - CAB_HF)              # sloped top edge of a side panel (801.8)
LOCKDOWN_W = 1.5 * IN                 # 1x2 lockdown bar lying flat across the front of the side tops

# ---- ramp centre line (cad/ramp.py builds the channel on it; holes.py places the entrance screws from it) ----
# The path is a Catmull-Rom spline through layout ramp.path_xyz, sampled about every 7 mm; z = the floor's top face.
# Its first segment is re-shaped (2026-10-23, Q6): the floor starts as a RAMP_LIP-thick lip lying on the playfield and
# the slope eases in from 3 deg, meeting the spline at the next layout point (y 520) with the same height and slope.
RAMP_LIP, RAMP_LIP_SLOPE = 0.8, math.tan(math.radians(3.0))
RAMP_ENTRY_S, RAMP_ENTRY_X = 34.0, 11.0     # entrance insert bosses: mm along the path from the lip, +- across

def catmull(pts, step=7.0):
    """Catmull-Rom through pts, sampled about every `step` mm. Returns (points, cumulative lengths)."""
    P_ = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        L = math.dist(p1, p2); n = max(2, int(L / step))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    out.append(pts[-1])
    return out, cumlen(out)

def cumlen(path):
    cum = [0.0]
    for i in range(1, len(path)): cum.append(cum[-1] + math.dist(path[i - 1], path[i]))
    return cum

def ramp_path(LAY):
    pts = [tuple(p) for p in LAY["ramp"]["path_xyz"]]
    path = catmull(pts)[0]
    cum = cumlen(path)
    k = next(i for i, p in enumerate(path) if abs(p[1] - pts[1][1]) < 0.5 and abs(p[2] - pts[1][2]) < 0.5)
    S, z1 = cum[k], path[k][2]
    m1 = (path[k + 1][2] - path[k - 1][2]) / (cum[k + 1] - cum[k - 1])
    out = list(path)
    for i in range(k):                                     # cubic Hermite: (0, LIP, LIP_SLOPE) -> (S, z1, m1)
        t = cum[i] / S
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        out[i] = (path[i][0], path[i][1], h00 * RAMP_LIP + h10 * S * RAMP_LIP_SLOPE + h01 * z1 + h11 * S * m1)
    return out

def ramp_entry_points(LAY, with_z=False):
    path = ramp_path(LAY); cum = cumlen(path)
    p = path[next(k for k, c in enumerate(cum) if c >= RAMP_ENTRY_S)]
    return [(p[0] + sx * RAMP_ENTRY_X, p[1]) + ((p[2],) if with_z else ()) for sx in (-1, 1)]

# ---- fasteners (2026-10-23: the user prefers M3 heat-set inserts + M3 machine screws wherever they fit) ----
# A printed part held from under the playfield gets an M3 insert pressed into its underside and an M3 x 25 up through a
# 9/64" (3.5) hole in the board (18.26 board + 6.7 into the part). Insert hole 4.0 x 7 deep (inserts <= 6 mm long).
# A 6 mm guide wall is too thin round an insert (0.7 mm of plastic each side), so where one side of a wall is a dead
# area no ball can reach, the screw spot gets a BOSS on that side: 9 mm across, its edge flush with the ball-side face
# (centre INSERT_OFF toward the dead side). Where both sides see balls the wall keeps #4 x 1-1/4" wood screws in
# 2.5 mm pilots that run deeper than the screw (they can't wedge the way the old post pilots did).
INSERT_HOLE_D, INSERT_HOLE_DEPTH, BOSS_D = 4.0, 7.0, 9.0
def insert_off(wall_t): return BOSS_D / 2 - wall_t / 2      # boss centre offset so its edge is flush with the ball face

def unit2(dx, dy):
    L = math.hypot(dx, dy); return (dx / L, dy / L)

# ---- apron / return rail / trough (cad/lane_parts.py) ----
# The rail wall (6 mm, centred on LAY ball_return.rail) is also the ball trough. Decision Q1 (2026-10-23): the trough
# is sensed by 3 IR heads set into the rail's ball-side face at the pocket and the 2nd and 3rd ball spots, like a
# modern machine's trough. The firmware reads how many balls are home instead of counting drains. The heads sit in
# pockets through the rail wall behind a 1 mm lip; their leads run under the apron cover to one wire hole.
APRON_H = 24.5                      # rail + cover top (was 22): the release hood is part of the cover, its underside
                                    # 21 mm up, 1.95 mm over a queued ball (top 19.05)
APRON_T = 3.5
RAIL_T = 6.0
TCRT_L, TCRT_W, TCRT_H = 10.2, 5.8, 7.0     # TCRT5000 head, Vishay datasheet (check one with calipers: M1)
def rail_frame(LAY):
    a, b = LAY["ball_return"]["rail"]
    rr = unit2(b[0] - a[0], b[1] - a[1]); rn = (-rr[1], rr[0])        # downstream, toward the playfield
    return a, b, rr, rn
def rail_y(LAY, x):
    a, b = LAY["ball_return"]["rail"]; return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
def trough_sensors(LAY):
    """(x, y, z, name) of each IR head's window centre on the rail's ball-side face. Pocket ball sits 4.35 mm lower."""
    a, b, rr, rn = rail_frame(LAY)
    out = []
    for k, (bx, by) in enumerate(LAY["ball_trough"]["queue"]):
        fx, fy = bx - rn[0] * 9.525, by - rn[1] * 9.525            # where the ball touches the rail face
        r = 9.525; z = r - (r - math.sqrt(r * r - 64.0)) if k == 0 else r     # pocket: 16 mm hole -> ball 4.35 lower
        out.append((fx, fy, z, ("trough 1 (pocket)", "trough 2", "trough 3")[k]))
    return out
TROUGH_WIRE = (322.0, 10.0)         # 1/4" hole under the apron cover for the 3 trough heads' leads
def rail_fasteners(LAY):
    """Insert boss centres along the rail, on its south (under-cover, dead) side, clear of the trough heads."""
    a, b, rr, rn = rail_frame(LAY)
    xs = (30.0, 55.0, 120.0, 160.0, 205.0, 255.0, 298.0, 362.0)     # 362: x 372 put the screw head on the front corner block
    # 2026-11-08 audit: 95 -> 55 + 120. At 95 the left flipper coil sat 4 mm under the screw (it could only go in before the
    # coil, and the apron could not come off without pulling the coil). Under-board clear: x 40..55 and 115..150.
    off = insert_off(RAIL_T)
    return [(x - rn[0] * off, rail_y(LAY, x) - rn[1] * off) for x in xs]

def lane_wall_fasteners(LAY):
    """Insert spots in the plunger-lane wall (cad/lane_parts.py): only the bottom screw; its west face looks into the
    closed trough corner under the outlane deflector. The wall is 7 mm (x 374..381), lane face at 381."""
    return [((374.0 + 381.0) / 2 - insert_off(7.0), 52.0 + 20.0)]

# ---- guide walls (cad/walls.py): which screw spots take inserts ----
# Dead sides (no ball can reach): the south faces of both angled inlane walls (the closed corner above the return rail)
# and of the outlane deflector (the trough corner), and the outer (cabinet) side of the top arcs. The inlane/outlane
# dividers have balls on both faces: #4 wood screws. The top-lane guides are 8 mm thick (was 6) so an insert fits on
# their centre line: the lanes between them are still 32 mm, and the 26.3 mm between the post rubbers still sets the
# narrowest point.
GUIDE_T = 8.0
def wall_fasteners(a, b, dead, wt=6.0, centred_m3=False):
    """Screw spots along a trimmed straight wall a->b: [((x, y), "m3" | "wood")]. dead = +1 if the wall's left side
    (looking from a to b) is dead, -1 if its right side is, 0 if neither."""
    pts = seg_pilots(a, b)
    if centred_m3: return [(p, "m3") for p in pts]
    if not dead: return [(p, "wood") for p in pts]
    d = unit2(b[0] - a[0], b[1] - a[1]); n = (-d[1] * dead, d[0] * dead); off = insert_off(wt)
    return [((p[0] + n[0] * off, p[1] + n[1] * off), "m3") for p in pts]

BOARD_W, BOARD_H = 404.8, 760.4       # the playfield as cut (29-15/16" = 760.4; was 760.6 until 2026-11-08)
def arc_fasteners(c, r_mid, a0, a1, pf_h, wt=6.0):
    """Screw spots along an arc wall, one per <= 50 mm share. Clear of the side rails: an M3 insert boss on the outer
    (cabinet) side. Over a side rail (nothing can come up from below there): the same boss, but a #6 x 1-1/2" flat head
    goes DOWN through it into the board ("top4"), like the screws on top of a real machine's wooden rails. A spot whose
    boss would run off the board is skipped (the wall there is a sliver against the cabinet panel)."""
    off = insert_off(wt); out = []
    L = math.radians(abs(a1 - a0)) * r_mid; n = max(2, int(L // 50) + 1)
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
        p = (c[0] + r_mid * math.cos(a), c[1] + r_mid * math.sin(a))
        q = (c[0] + (r_mid + off) * math.cos(a), c[1] + (r_mid + off) * math.sin(a))
        far = (c[0] + (r_mid + off + BOSS_D / 2) * math.cos(a), c[1] + (r_mid + off + BOSS_D / 2) * math.sin(a))
        if not (0.5 < far[0] < BOARD_W - 0.5 and far[1] < BOARD_H - 0.5): continue
        out.append((q, "m3" if RAIL_FREE_X[0] <= p[0] <= RAIL_FREE_X[1] else "top4"))
    return out

def inlane_dead(a, b):
    """+1/-1: the side of an angled inlane wall a->b that faces south (toward the return rail)."""
    d = unit2(b[0] - a[0], b[1] - a[1]); return 1 if d[0] < 0 else -1      # left normal (-dy, dx) points south when dx < 0

def deflector_fasteners(LAY):
    a, b = LAY["ball_return"]["outlane_deflector_right"]
    d = unit2(b[0] - a[0], b[1] - a[1]); n = (-d[1], d[0])        # left of a->b = south-east: the trough side
    off = insert_off(6.0)
    return [((p[0] + n[0] * off, p[1] + n[1] * off), "m3") for p in LAY["ball_return"]["deflector_screws"]]

# ---- spinner walls (cad/small_parts.py) ----
# 2026-10-23: 8 mm thick (was 6), grown INWARD so the outer faces stay where they were (the left one is 0.5 mm from the
# ramp's outer wall) and the lane stays centred on x 273.5: lane 37 mm between the walls (ball 19), flag 34 wide.
# The extra width takes an M3 insert on each wall's centre line. Axle: M3 x 60 countersunk, outer faces 53 apart.
SPIN_WALL_T = 8.0
def spinner_wall_x0(LAY, which):
    x_l, x_r = LAY["spinner"]["lane_walls_x"]
    return x_l - 3.0 if which == "left" else x_r + 3.0 - SPIN_WALL_T
def spinner_fasteners(LAY):
    sp = LAY["spinner"]; y0, y1 = sp["lane_y"]
    out = []
    for which in ("left", "right"):
        x0 = spinner_wall_x0(LAY, which); ye = y1
        if (sp["lane_walls_x"][0 if which == "left" else 1], y1) in post_points(LAY): ye = square_end_y(y1, y1)
        out += [((x0 + SPIN_WALL_T / 2, y), "m3") for y in (y0 + 15, ye - 15)]
    return out
def spinner_hall_wire(LAY):
    return (spinner_wall_x0(LAY, "left") + SPIN_WALL_T - 1.8, LAY["spinner"]["axle_y"])

# ---------------- C / Y standup targets (2026-10-31, cad/targets.py) ----------------
# One printed housing along the left side wall holds both targets. Nothing can hang under the board here (the left F
# rail is under x < 17.5), so each leaf switch LIES on the playfield behind its face, blades along y, and its 2 wires
# go down a 1/4" hole drilled at 45 deg that comes out under the board past the rail. The ramp-made IR lead comes down
# the cabinet side from the ramp's cup arm and takes its own 45 deg hole at the housing's front end.
TGT_WIRE_HOLES = (((6.0, 326.0), (1.0, 0.0), "ramp IR lead"),       # (top centre, plan direction it runs DOWN toward)
                  ((6.0, 413.5), (0.94, -0.34), "Y target"),        # angled off the (30, 425) light insert
                  ((6.0, 494.0), (1.0, 0.0), "C target"))
TGT_WIRE_D = 6.35
TGT_HOUSING_SCREWS = ((11.0, 319.5), (6.0, 378.0), (6.0, 445.0), (6.0, 515.0))   # #4 x 1/2" flat heads DOWN through the base
# 2026-11-08 audit: x 3 / 3 / 4 -> 6.0 (a #4 at x 3 left ~1.6 mm of ply to the board edge: split risk). x 6.0, not more: the
# Y stop column starts at x 9.0 just past y 379, and the countersink (6.2) must stay clear of it.
TGT_CLAMP_SCREWS = ((14.0, 393.2), (14.0, 404.0), (14.0, 474.0), (14.0, 484.8))   # #6 x 3/4" pan heads: switch clamps -> board
