# Printed guide walls, generated from layout/layout_locked.json. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\walls.py").read())
# Every wall is 6 mm thick (the top-lane guides 8), centred on its layout line, and held down by screws from UNDER the
# playfield about every 50 mm, so no screw heads show on top. Since 2026-10-23 (the user prefers M3 inserts): an M3 x 25
# into an M3 heat-set insert in a boss on the wall's dead side (geom_rules.wall_fasteners), or on the centre line of the
# 8 mm guides; #4 x 1-1/4" into 2.5 mm pilots only where both faces see balls (the inlane/outlane dividers).
#   inlane_*      the angled inlane floor and the inlane/outlane divider, one piece per side (an L shape)
#   toplane_guide the 4 short walls between the I-S-U lanes (all identical)
#   arc_left      the curved top-left corner (inner face on the layout's r = 100 arc)
#   arc_right_1/2 the big top-right curve (r = 170) in two pieces, so each fits a 180 mm bed
# The straight outer walls are the cabinet's own side and back panels.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())
POSTS, BARE = post_points(LAY), bare_posts(LAY)

WT, GUIDE_H, ARC_H = 6.0, 22.0, 30.0

def seg(a, b, h=GUIDE_H, pilots=True, end_caps=(True, True), wt=WT, dead=0, centred_m3=False):
    """Straight wall a->b. An end that sits on a rubber post is pulled back so the post + its ring fit (geom_rules)."""
    a, b = trim_seg(a, b, POSTS, BARE, cap_r=wt / 2)
    d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d)
    w = obox(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), d, L, wt, 0, h)
    for cap, p in zip(end_caps, (a, b)):
        if cap: u(w, zcyl(wt, 0, h, *p))
    if pilots: fasten(w, wall_fasteners(a, b, dead, wt, centred_m3), h)
    return w

def fasten(w, spots, h):
    """Insert boss (14 mm tall, edge flush with the ball face) + insert hole, or a #4 pilot."""
    for p, kind in spots:
        if kind == "m3":
            u(w, zcyl(BOSS_D, 0, min(h, 14.0), *p)); cut(w, zcyl(INSERT_HOLE_D, -1, INSERT_HOLE_DEPTH, *p), insert_lead(*p))
        elif kind == "top4":            # #6 x 1-1/2" flat head down through a full-height boss into the board
            u(w, zcyl(BOSS_D, 0, h, *p)); cut(w, zcyl(3.8, -1, h + 1, *p), zcyl(7.4, h - 1.9, h + 0.01, *p, d1=3.6))
        else:
            cut(w, zcyl(WOOD4, -1, 14, *p))
    return w

def arc_wall(c, r, a0, a1, h=ARC_H, nseg=24, cap_ends=(True, True)):
    """Arc wall with its INNER face on radius r (the ball side). cap_ends=False at a joint between two pieces, so the
    pieces butt flat instead of overlapping. Insert bosses on the outer side, skipping spots over the cabinet's side
    rails (geom_rules.arc_fasteners)."""
    w = None
    rm = r + WT / 2
    pts = [(c[0] + rm * math.cos(math.radians(a0 + (a1 - a0) * i / nseg)), c[1] + rm * math.sin(math.radians(a0 + (a1 - a0) * i / nseg))) for i in range(nseg + 1)]
    for i in range(nseg):
        caps = (cap_ends[0] if i == 0 else True, cap_ends[1] if i == nseg - 1 else True)
        s = seg(pts[i], pts[i + 1], h, pilots=False, end_caps=caps)
        w = s if w is None else u(w, s)
    for cap, a in zip(cap_ends, (a0, a1)):      # a joint between two pieces: cut square to the radius, so they butt
        if not cap:
            t = math.radians(a); other = 1 if a == a0 else -1
            ang = (a1 - a0) * other          # sign: which way the rest of THIS piece lies
            d = (math.cos(t), math.sin(t)); tang = (-d[1], d[0]) if ang > 0 else (d[1], -d[0])
            cen = (c[0] + d[0] * rm - tang[0] * 50, c[1] + d[1] * rm - tang[1] * 50)
            cut(w, obox(cen, d, 120, 100, -5, h + 5))
    return fasten(w, arc_fasteners(c, rm, a0, a1, LAY["playfield"]["h"]), h)

def deflector():
    """Bottom of the right outlane (added 2026-10-16): turns the ball left onto the return rail upstream of the trough
    queue, instead of letting it fall past the pocket into the plunger lane. Its right end butts the lane wall; balls
    rolling along the rail pass under its free left end. Only two screws, at the right end: the right flipper's coil
    bracket is under the rest of it (layout ball_return.deflector_screws). Their bosses sit on the south (trough) side."""
    a, b = LAY["ball_return"]["outlane_deflector_right"]
    w = seg(a, b, pilots=False)
    return fasten(w, deflector_fasteners(LAY), GUIDE_H)

def build():
    app, des, root = new_doc()
    G = LAY["inlane_outlane_guides"]
    out = {}
    for side in ("left", "right"):
        (a, b), (b2, c) = G[side]
        out["inlane_" + side] = u(seg(a, b, dead=inlane_dead(a, b)), seg(b2, c))
    x0 = LAY["top_lanes"]["guides_x"][0]; y0, y1 = LAY["top_lanes"]["guides_y"]
    g = seg((x0, y0), (x0, y1), wt=GUIDE_T, centred_m3=True)           # built in place as guide 1; print 4 of these
    # two of the guides carry a ramp leg: an M3 x 50 runs up through the playfield and this 3.4 mm hole (full height)
    # into the insert in the leg's foot (cad/ramp.py). All 4 guides get the hole so they stay identical.
    cut(g, zcyl(3.4, -1, GUIDE_H + 1, x0, LAY["ramp"]["legs_on_guides"][0][1]))
    out["toplane_guide"] = g
    out["outlane_deflector"] = deflector()
    ta = LAY["top_arcs"]
    out["arc_left"] = arc_wall(ta["left"]["c"], ta["left"]["r"], 180, 90)
    out["arc_right_1"] = arc_wall(ta["right"]["c"], ta["right"]["r"], 90, 45, cap_ends=(True, False))
    out["arc_right_2"] = arc_wall(ta["right"]["c"], ta["right"]["r"], 45, 0, cap_ends=(False, True))
    W, H = BOARD_W, BOARD_H     # 2026-11-08: the AS-CUT board (was the 406 x 762 layout: arcs hung 1.6 past the top edge, 1.2 past the right)
    for n in out:     # trim anything that would poke past the board edge (into the cabinet's side/back panels)
        cut(out[n], rect(-50, 0, -50, H + 50, -5, 60), rect(W, W + 50, -50, H + 50, -5, 60), rect(-50, W + 50, H, H + 50, -5, 60))
    for n, b in out.items():
        show(root, b, n); export(des, b, n + ".stl"); print(n, size(b))
    app.activeViewport.fit()

build()
