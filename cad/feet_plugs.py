# Levelling feet jig + playfield plug brackets (2026-11-17). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\feet_plugs.py", encoding="utf-8").read())
# cad/check_feet_plugs.py places the brackets + plugs in the whole-machine model and checks for collisions.
#
# LEVELLING FEET (4, 1/4-20, on hand; measured 2026-11-17: stud 18, height 25, pad 25.5; tee nut flange 17.5,
#   length 9.6, barrel 7.6): one under each 2x2 corner block, 37.3 mm in from both outside edges (the block's centre).
#   The TEE NUT GOES IN FROM BELOW (flange on the outside bottom face): the cabinet's weight pushes the foot up, which
#   presses the flange into the wood, so it can't pull out, and nothing pokes up inside (the 18 mm stud ends inside
#   the floor + block). That frees the inside floor completely.
#   JIG_FOOT (x1, any colour): an L that hooks the bottom corner (cabinet upside down) with lips on the two outside
#   faces, kept 30 mm away from the corner so they miss the gold corner trims; a 10 mm long guide for a 3/32" pilot.
#   Then 5/16" (the tee nut barrel is 7.6) on the pilot, 20 mm deep, and tap the tee nut in.
# PLUG BRACKET (x2, black PETG): the 4 MECCANIXITY 10-pin panel-mount pairs. Each holds 2 pin halves in open-top slots
#   (so a screwdriver reaches the wire screws of both blocks from above), flange against the front face, fixed with
#   M2 x 16 + nut through the flange's outer holes (2.6 mm, 66 c-c) and the bracket's slotted holes. The green plugs
#   face the front of the cabinet (playfield harness), the pin halves' back blocks face the back (cabinet wiring).
#   Measured: flange 71.1 x 7.8 thick, body 52.6 x 15, flange->plug wire face 9.1, flange->back block face 11.4,
#   height 15.2.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

FOOT_IN = CAB_T + 0.75 * IN          # 37.3: centre of the 1-1/2" corner block, from both outside faces
def jig_foot():
    """Print frame: plate on the bed (z 0..10); its top face (z = 10) lies on the cabinet's bottom face; the corner is
    at the origin, cabinet at x > 0, y > 0; lips stand up along x = 0 and y = 0 beyond 30 mm from the corner."""
    j = rect(0, 70, 0, 70, 0, 10)
    u(j, rect(-4, 0.01, 30, 70, 0, 20))
    u(j, rect(30, 70, -4, 0.01, 0, 20))
    cut(j, zcyl(2.8, -1, 11, FOOT_IN, FOOT_IN))
    cut(j, rect(-1, 22, -1, 22, -1, 11))           # corner cut-out: room for the corner trim's rounded edge
    return j

# plug bracket
PL_PITCH = 76.0                      # plug centre to centre (flange 71.1 + 4.9 for fingers)
BODY_W, BODY_H = 52.6 + 0.8, 15.0 + 0.8
HOLE_CC, FL_T = 66.0, 7.8
PLATE_T = 4.0
SLOT_BOTTOM = 20.0                   # body bottom above the floor (wires lead out underneath)
BR_W = 2 * PL_PITCH + 8.0
BR_H = SLOT_BOTTOM + BODY_H          # upright top = top of the body (open slots)
BASE_D = 30.0                        # foot plate going back from the upright
def plug_bracket():
    """Frame: x along the cabinet width (centred), y = height above the floor, z toward the front of the cabinet.
    Upright front face at z = 0 (flanges against it), base behind it (z < 0). Built in the frame, then exported
    upright-face down."""
    b = rect(-BR_W / 2, BR_W / 2, 0, BR_H, -PLATE_T, 0)                       # upright
    u(b, rect(-BR_W / 2, BR_W / 2, 0, 4.0, -BASE_D, 0))                       # base plate on the floor
    for xc in (-PL_PITCH / 2, PL_PITCH / 2):
        cut(b, rect(xc - BODY_W / 2, xc + BODY_W / 2, SLOT_BOTTOM, BR_H + 1, -PLATE_T - 1, 1))
        for s in (-1, 1):                                                     # M2 slotted holes (+-2 up/down)
            hx, hy = xc + s * HOLE_CC / 2, SLOT_BOTTOM + BODY_H / 2
            cut(b, rect(hx - 1.2, hx + 1.2, hy - 2, hy + 2, -PLATE_T - 1, 1))
            cut(b, cyl((hx, hy - 2, -PLATE_T - 1), (hx, hy - 2, 1), 2.4))
            cut(b, cyl((hx, hy + 2, -PLATE_T - 1), (hx, hy + 2, 1), 2.4))
    for xg in (-BR_W / 2 + 2, 0 - 2, BR_W / 2 - 6):                          # 3 gussets, 4 thick
        g = rect(xg, xg + 4, 4, 4 + 14, -PLATE_T - 14, -PLATE_T + 0.01)
        cut(g, cyl((xg - 1, 4 + 14, -PLATE_T - 14), (xg + 5, 4 + 14, -PLATE_T - 14), 28.0))
        u(b, g)
    for xs in (-PL_PITCH / 2, PL_PITCH / 2):                                  # 2 x #6 pan head into the floor
        cut(b, cyl((xs, -1, -PLATE_T - 10 - 6), (xs, 5, -PLATE_T - 10 - 6), 3.8))
    return b

def plug_envelope(xc):
    """Pin half + green plug, plugged in, in the bracket frame (for the collision check): flange, back block,
    green plug, and 25 mm of wire bend room off each wire face."""
    y0, y1 = SLOT_BOTTOM, SLOT_BOTTOM + 15.2
    e = rect(xc - 71.1 / 2, xc + 71.1 / 2, y0, y1, 0, FL_T)                    # flange
    u(e, rect(xc - 26.3, xc + 26.3, y0, y1, -11.4, 0.01))                      # back block, through the slot
    u(e, rect(xc - 26.3, xc + 26.3, y0, y1, FL_T - 0.01, FL_T + 9.1))          # green plug
    return e

PARTS = {"jig_foot": jig_foot, "plug_bracket": plug_bracket}

def build():
    app, des, root = new_doc()
    out = {}
    for n, f in PARTS.items():
        b = f(); show(root, b, n)
        export(des, b, n + ".stl", FLIP if n == "plug_bracket" else None)
        out[n] = (size(b), b.lumps.count)
    return out

if not globals().get("FP_NO_BUILD"):
    result = build()
