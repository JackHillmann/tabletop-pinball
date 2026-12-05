"""Every hole drilled through the playfield, computed from layout/layout_locked.json plus each mechanism's dimensions.
Plain Python (no Fusion). Used by drill_template.py. Run on its own to print the list and check for overlaps:
    python cad/holes.py

Kinds:
  round   {"c":(x,y), "d":mm}
  slot    {"c":(x,y), "len":mm, "w":mm, "dir":(dx,dy)}   long axis along dir
Each hole also has: "what" (label), "group" (which part), "now" (True = drill now, False = after the part is test-fitted).
Screws that hold printed parts down from UNDER the playfield (#4 x 1-1/4") need a clearance hole straight through the
playfield: those are listed with d = 3.5 (9/64").
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_rules import post_points, bare_posts, ramp_entry_points, rail_fasteners, lane_wall_fasteners, TROUGH_WIRE, wall_fasteners, arc_fasteners, deflector_fasteners, inlane_dead, GUIDE_T, spinner_fasteners, spinner_hall_wire, TGT_WIRE_HOLES, TGT_WIRE_D, TGT_HOUSING_SCREWS, TGT_CLAMP_SCREWS, trim_seg, seg_pilots, arc_pilots, square_end_y

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAY = json.load(open(os.path.join(ROOT, "layout", "layout_locked.json"), encoding="utf-8"))
SCREW4 = 3.5            # #4 or M3 clearance (9/64")
IR_CUP_HOLE = 15.875    # 5/8"

def unit(dx, dy):
    L = math.hypot(dx, dy); return (dx / L, dy / L)

def holes():
    H = []
    def rnd(c, d, what, group, now=False): H.append({"kind": "round", "c": tuple(c), "d": d, "what": what, "group": group, "now": now})
    def slot(c, L, w, dvec, what, group, now=False): H.append({"kind": "slot", "c": tuple(c), "len": L, "w": w, "dir": unit(*dvec), "what": what, "group": group, "now": now})

    # flippers (drill now)
    for side, f in LAY["flippers"].items():
        if side not in ("left", "right"): continue
        rnd(f["pivot"], f["hole_dia"], '3/4" flipper', "flipper", True)
        a = math.radians(f["rest_deg"])
        rnd((f["pivot"][0] + 45 * math.cos(a), f["pivot"][1] + 45 * math.sin(a)), 1.6, '1/16" pilot', "flipper", True)

    # pop bumpers (cad/pop_bumper.py): light 8, rods 5 at +-22 on x, skirt stem 11 at +20 on y, body screws (M3) at +-8 on x
    for c in LAY["pop_bumpers"]["centers"]:
        rnd(c, 8, "pop light 8", "pop")
        for s in (-1, 1):
            rnd((c[0] + 22 * s, c[1]), 5, "pop rod 5", "pop")
            rnd((c[0] + 8 * s, c[1]), SCREW4, "pop body screw (M3)", "pop")
        rnd((c[0], c[1] + 20), 11, "pop switch stem 11", "pop")

    # slingshots (cad/slingshot.py): kicker slot behind the rubber, body screw pilots, switch wire hole
    for side in ("left", "right"):
        sl = LAY["slingshots"][side]
        T, B, C = sl["top"], sl["bottom"], sl["corner"]
        d = unit(C[0] - T[0], C[1] - T[1]); n = (-d[1], d[0])
        if (B[0] - T[0]) * n[0] + (B[1] - T[1]) * n[1] > 0: n = (-n[0], -n[1])
        L = math.hypot(C[0] - T[0], C[1] - T[1])
        finger_rest, finger_t, stroke = -3.0, 5.0, 12.0     # finger face at rest (slingshot.py FINGER_FACE; 2.0 until 10-30, -1.0 on 10-30)
        k = finger_rest - finger_t / 2 + stroke / 2
        slot((T[0] + d[0] * L / 2 + n[0] * k, T[1] + d[1] * L / 2 + n[1] * k), finger_t + stroke + 2, 32, n, "sling kicker slot", "sling")
        # body hold-down: 3 x #4 x 1/2" flat heads screwed DOWN through the plate (cad/slingshot.py SCREW_SK, (s, k) along T->C)
        for s_, k_ in ((42.0, -6.0), (77.0, -18.0), (113.0, -8.0)):   # middle one -15 until 10-31
            rnd((T[0] + d[0] * s_ + n[0] * k_, T[1] + d[1] * s_ + n[1] * k_), 1.6, '1/16" pilot', "sling")
        # 2026-10-29: 2 leaf switches hang under the board; each long blade comes up through a 1/2" hole (3/8" until 10-30) behind the
        # rubber (cad/slingshot.py LF_S / LF_HOLE_K: s 28 from each post along T->C, k 1.95). The old wire hole is gone.
        for s_ in (28.0, L - 28.0):
            rnd((T[0] + d[0] * s_ + n[0] * 1.95, T[1] + d[1] * s_ + n[1] * 1.95), 12.7, '1/2" sling switch blade', "sling")

    # saucer + ball-release pocket
    rnd(LAY["saucer"]["c"], 34.925, '1-3/8" saucer', "saucer")
    # trough pocket (2026-11-02): one plain 1" Forstner hole. The printed ball_release_sleeve pushes up into it from
    # below; the 16 mm pocket and the cap's key slot are moulded in it (cad/small_parts.py SLV_*). Until 11-02 this was a
    # 5/8" hole + an overlapping 1/8" keyway, which did not drill clean on the bench (B2).
    rnd(LAY["ball_trough"]["pocket"], 25.4, 'trough pocket 1" (release sleeve)', "trough")

    # IR ball sensors (2026-10-23): a printed ir_cup in a 5/8" hole at each playfield spot; the trough heads sit in the
    # apron's rail (wire hole under the apron cover)
    for name, c in LAY["ir_spots"].items(): rnd(c, IR_CUP_HOLE, '5/8" IR cup ' + name, "ir")
    rnd(TROUGH_WIRE, 12.7, '1/2" trough sensor wires (opened from 1/4" 2026-11-30: soldered heads pass up through it)', "ir")
    ra, rb = LAY["ball_return"]["rail"]
    tl = LAY["top_lanes"]

    # C / Y targets (2026-10-31, cad/targets.py): 3 x 1/4" wire holes drilled at 45 deg (they start over the left F
    # rail and come out under the board past it: "tilt" is the drill's direction going in), 4 housing pilots, 4 switch
    # clamp pilots. The housing's own holes are its guide for nothing: the leapfrog jig drills all of these.
    for (c, d2, what) in TGT_WIRE_HOLES:
        r = math.sqrt(0.5)
        H.append({"kind": "round", "c": tuple(c), "d": TGT_WIRE_D, "what": '1/4" %s wires, 45 deg' % what, "group": "target",
                  "now": False, "tilt": (d2[0] * r, d2[1] * r, -r)})
    for p in TGT_HOUSING_SCREWS: rnd(p, 2.4, '3/32" pilot, target housing #4 x 1/2" flat head from the TOP', "target")
    for p in TGT_CLAMP_SCREWS: rnd(p, 2.4, '3/32" pilot, target switch clamp #6 x 3/4" pan head from the TOP', "target")

    # spinner: wall screws (M3 into inserts) + hall sensor wire
    for p, _ in spinner_fasteners(LAY): rnd(p, SCREW4, "spinner screw (M3)", "spinner")
    rnd(spinner_hall_wire(LAY), 4, "hall wire 4", "spinner")

    # ramp (cad/ramp.py): 2 M3 x 25 up into the entrance inserts; 2 M3 x 50 up through a top-lane guide into each leg
    for p in ramp_entry_points(LAY): rnd(p, SCREW4, "ramp entrance screw (M3)", "ramp")
    for p in LAY["ramp"]["legs_on_guides"]: rnd(p, SCREW4, "ramp leg screw (M3 x 50)", "ramp")

    # spinning disc
    rnd(LAY["cyclone_disc"]["c"], 63.5, '2-1/2" disc', "disc")

    # light inserts (3/4", same bit as the flippers)
    ins = LAY["inserts"]
    for name, p in ins.items():
        for q in (p if name == "lanes" else [p]):
            rnd(q, 19.05, '3/4" insert', "insert")

    # posts (8 mm printed, one M3 x 25 up into the insert in each foot) - the slingshot posts are part of the sling body
    for p in post_points(LAY): rnd(p, SCREW4, "post screw (M3)", "post")

    # guide walls (cad/walls.py, geom_rules.wall_fasteners): one screw per <=50 mm; M3 into an insert boss where the
    # wall has a dead side, #4 wood screws on the dividers
    posts, bare = post_points(LAY), bare_posts(LAY)
    def put(spots):
        for p, kind in spots:
            if kind == "top4": rnd(p, 2.4, '3/32" pilot, #6 x 1-1/2" flat head from the TOP', "wall")
            else: rnd(p, SCREW4, "wall screw (M3)" if kind == "m3" else "wall screw (#4)", "wall")
    for side in ("left", "right"):
        (a, b), (b2, c) = LAY["inlane_outlane_guides"][side]
        put(wall_fasteners(*trim_seg(a, b, posts, bare), inlane_dead(a, b)))
        put(wall_fasteners(*trim_seg(b2, c, posts, bare), 0))
    for x in tl["guides_x"]:
        put(wall_fasteners(*trim_seg((x, tl["guides_y"][0]), (x, tl["guides_y"][1]), posts, bare, cap_r=GUIDE_T / 2), 0, GUIDE_T, True))
    for key, a0, a1 in (("left", 180, 90), ("right", 90, 0)):
        c, r = LAY["top_arcs"][key]["c"], LAY["top_arcs"][key]["r"] + 3
        segs = [(a0, a1)] if key == "left" else [(90, 45), (45, 0)]
        for s0, s1 in segs: put(arc_fasteners(c, r, s0, s1, LAY["playfield"]["h"]))
    # right outlane deflector (cad/walls.py): screws only at its right end, the right flipper bracket is under the rest
    put(deflector_fasteners(LAY))
    # plunger lane wall (cad/lane_parts.py)
    ins = [tuple(p) for p in lane_wall_fasteners(LAY)]
    for p in ins: rnd(p, SCREW4, "lane wall screw (M3)", "wall")
    for y in (199, 239, 379, 419, 560): rnd((377.5, y), SCREW4, "lane wall screw", "wall")
    # apron / return rail (cad/lane_parts.py): M3 x 25 up into insert bosses on the rail's south side
    for p in rail_fasteners(LAY): rnd(p, SCREW4, "rail screw (M3)", "wall")
    return H

def extent(h):
    if h["kind"] == "round": return h["d"] / 2
    return max(h["len"], h["w"]) / 2

def overlaps(H, margin=1.0):
    bad = []
    for i in range(len(H)):
        for j in range(i + 1, len(H)):
            a, b = H[i], H[j]
            if "keyway" in a["what"] + b["what"]: continue      # the release keyway overlaps the pocket on purpose
            dist = math.hypot(a["c"][0] - b["c"][0], a["c"][1] - b["c"][1])
            if a["kind"] == "round" and b["kind"] == "round":
                lim = a["d"] / 2 + b["d"] / 2 + margin
            else:
                lim = extent(a) + extent(b) + margin if dist < extent(a) + extent(b) else 0   # coarse; refine below
                if lim and (a["kind"] == "slot" or b["kind"] == "slot"):
                    # check the round centre / slot centreline distance properly
                    s, o = (a, b) if a["kind"] == "slot" else (b, a)
                    d = s["dir"]; rx, ry = o["c"][0] - s["c"][0], o["c"][1] - s["c"][1]
                    along = max(-s["len"] / 2 + s["w"] / 2, min(s["len"] / 2 - s["w"] / 2, rx * d[0] + ry * d[1]))
                    px, py = s["c"][0] + d[0] * along, s["c"][1] + d[1] * along
                    dist = math.hypot(o["c"][0] - px, o["c"][1] - py)
                    lim = s["w"] / 2 + (o["d"] / 2 if o["kind"] == "round" else o["w"] / 2) + margin
            if lim and dist < lim: bad.append((a["what"], a["c"], b["what"], b["c"], round(dist, 1)))
    return bad

def underside_grooves():
    """Channels routed in the playfield's UNDERSIDE (not through): (from, to, width, depth, what)."""
    sx, sy = LAY["ir_spots"]["shooter"]
    # the shooter cup sits over the right front corner block (x > 368) and the F rail (x > 387): its leads turn into
    # this groove at the bottom of the cup hole and come out from under the board past the block
    return [((sx, sy), (363.0, sy), 6.35, 4.0, "shooter IR leads: 1/4\" wide x 5/32\" deep")]

if __name__ == "__main__":
    H = holes()
    from collections import Counter
    print(len(H), "holes:", dict(Counter(h["group"] for h in H)))
    bad = overlaps(H)
    print("overlaps:", len(bad))
    for b in bad: print("  ", b)
