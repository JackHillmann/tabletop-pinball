# Power hub (2026-11-18). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\power_hub.py", encoding="utf-8").read())
# cad/check_power_hub.py places it in the whole-machine model and checks it for collisions.
#
# One printed plate on the cabinet floor that holds every 24 V power joint in one fixed place (user: "I want this wiring
# to be a work of art"; no Wagos floating around). Left to right, seen from the front of the cabinet:
#   [GND B]  [GND A]  [+24 V]  [fuse]
#   GND B  : link from GND A, capacitor -, the two driver-rack VIN- chains
#   GND A  : supply -V, 5 V converter IN-, ESP32 GND, plug L pin 3, link to GND B   (the single ground point)
#   +24 V  : fuse out, capacitor +, 5 V converter IN+, plug C pin 1, plug L pin 5
#   fuse   : the user's inline blade fuse holder (leads only 96 mm, so it can't reach the supply directly)
#   The supply +V reaches the fuse through an INLINE Wago (1 in, 1 out; user's choice 2026-11-18) lying in the run just
#   right of the hub, zip-tied to one wire_tie_mount. (The first version had a 4th 'splice' pocket; dropped.)
# Each Wago 221-415 (measured 2026-11-18: 18 long along the wire x 29.5 wide x 8.1 tall, end wall 1.1, lever up 15.2)
# drops into a pocket (+0.8, the drop-in rule) and is held by a springy finger at each end with a small hook over the
# end wall's top edge: the hooks sit beside the outer levers, never over them, so every lever still opens. Spread the
# two fingers with a fingernail to lift a Wago out. A front wall + a low back lip stop it sliding. Wire entries face
# the BACK of the cabinet (the rack, the converter and the supply are behind the hub); the plug wires loop round.
# The fuse holder (rounded, measured roughly: 26 along the wire x 32 x 16) lies in a cradle between two low rails and
# is strapped down with one zip tie through two slots. Raised marks in front of the pockets: = (GND B), - (GND A), + (24 V).
# 4 x #6 x 1/2" pan heads into the floor. Print plate down, no supports (hook overhangs 0.9 mm).
#
# Local frame: x left -> right (cabinet x), y toward the BACK of the cabinet, z up. Wago entry faces at y = 0.
# Cabinet placement: hub x 0 at 80 mm from the left side's inside face, y 0 at 272 mm in front of the back panel's
# inside face (just behind the plug brackets, in front of the 5 V converter).
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

WG_A, WG_B, WG_C = 18.0, 29.5, 8.1
PK_A, PK_B = WG_A + 0.8, WG_B + 0.8          # pocket 18.8 deep (y) x 30.3 wide (x)
PLATE_T = 3.0
FING_T, FING_W, FING_GAP = 1.2, 7.0, 1.2     # finger thickness (x), width (y), free gap behind it
HOOK_IN, HOOK_T = 0.9, 1.2                   # hook reaches 0.9 over the end wall (1.1), 1.2 thick
HOOK_Z0 = PLATE_T + WG_C + 0.3               # hook underside 0.3 above the Wago's top
FING_TOP = HOOK_Z0 + HOOK_T
FRONT_T, FRONT_H = 2.0, 4.0
LIP_D, LIP_H = 2.5, 1.5
Y_FRONT = -PK_A - FRONT_T - 9.2              # front strip (marks + screws) to y = -30
FUSE_L, FUSE_W, FUSE_H = 34.0, 32.2 + 0.8, 16.1
CR_RAIL_T, CR_RAIL_H = 2.0, 4.0
PITCH = PK_B + 2 * FING_T + FING_GAP         # 33.9 between pocket starts
HUB_X0_CAB, HUB_Y0_CAB = 80.0, 272.0          # see header (x 100 -> 80: leaves a 24 mm wire pass between its right end and the supply)

def axbox(c, ex, ey, l, w, h):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), V(*ex), V(*ey), MM(l), MM(w), MM(h)))

def finger(xw, inward):
    """Finger whose pocket-side face is at x = xw; inward = +1 (pocket to its right) or -1."""
    yc = -PK_A / 2
    x0, x1 = (xw - FING_T, xw) if inward > 0 else (xw, xw + FING_T)
    f = rect(x0, x1, yc - FING_W / 2, yc + FING_W / 2, PLATE_T - 0.01, FING_TOP)
    hx0, hx1 = (xw - 0.01, xw + HOOK_IN) if inward > 0 else (xw - HOOK_IN, xw + 0.01)
    u(f, rect(hx0, hx1, yc - FING_W / 2, yc + FING_W / 2, HOOK_Z0, FING_TOP))
    # 45 deg lead-in on the hook's top inner edge, so pressing the Wago down spreads the finger
    s = 1 / math.sqrt(2)
    n = (inward * s, 0, s)
    p0 = (xw + inward * HOOK_IN, yc, HOOK_Z0 + 0.25)
    cut(f, axbox((p0[0] + n[0] * 10, p0[1], p0[2] + n[2] * 10), n, (0, 1, 0), 20, FING_W + 2, 20))
    return f

def pocket(x0):
    """Wago pocket from x0 to x0 + PK_B: fingers, front wall, back lip. Returns the parts to add."""
    parts = [finger(x0, +1), finger(x0 + PK_B, -1)]
    parts.append(rect(x0, x0 + PK_B, -PK_A - FRONT_T, -PK_A, PLATE_T - 0.01, PLATE_T + FRONT_H))
    parts.append(rect(x0 + 2, x0 + PK_B - 2, 0, LIP_D, PLATE_T - 0.01, PLATE_T + LIP_H))
    return parts

def mark(xc, kind):
    y = Y_FRONT + 5.0; z0, z1 = PLATE_T - 0.01, PLATE_T + 0.8
    if kind == "+":
        return u(rect(xc - 4, xc + 4, y - 0.8, y + 0.8, z0, z1), rect(xc - 0.8, xc + 0.8, y - 4, y + 4, z0, z1))
    if kind == "-":
        return rect(xc - 4, xc + 4, y - 0.8, y + 0.8, z0, z1)
    return u(rect(xc - 4, xc + 4, y - 2.6, y - 1.0, z0, z1), rect(xc - 4, xc + 4, y + 1.0, y + 2.6, z0, z1))   # "="

def layout():
    xs = [FING_T + FING_GAP + k * PITCH for k in range(3)]               # GND B, GND A, +24 V
    cr0 = xs[2] + PK_B + FING_T + FING_GAP + 1.0                          # fuse cradle
    x_end = cr0 + FUSE_L + 3.0
    return xs, cr0, x_end

def make_hub():
    xs, cr0, x_end = layout()
    yc_f = -PK_A / 2 - 4.0                                                # fuse body centre (y)
    hub = rect(0, x_end, Y_FRONT, LIP_D, 0, PLATE_T)
    u(hub, rect(cr0 - 2, cr0 + FUSE_L + 2, yc_f - FUSE_W / 2 - CR_RAIL_T - 4.5, yc_f + FUSE_W / 2 + CR_RAIL_T + 4.5, 0, PLATE_T))
    for x0 in xs:
        for p in pocket(x0): u(hub, p)
    for xc, k in zip([x + PK_B / 2 for x in xs], ("=", "-", "+")): u(hub, mark(xc, k))
    # fuse cradle: two rails along x, zip-tie slots outside them
    for s in (-1, 1):
        yr = yc_f + s * (FUSE_W / 2 + CR_RAIL_T / 2)
        u(hub, rect(cr0, cr0 + FUSE_L, yr - CR_RAIL_T / 2, yr + CR_RAIL_T / 2, PLATE_T - 0.01, PLATE_T + CR_RAIL_H))
        ys = yc_f + s * (FUSE_W / 2 + CR_RAIL_T + 2.0)
        cut(hub, rect(cr0 + FUSE_L / 2 - 2.5, cr0 + FUSE_L / 2 + 2.5, ys - 1.0, ys + 1.0, -1, PLATE_T + 1))
    # 2026-11-19: underside channel joining the two slots, so the zip tie can pass under the plate once it is screwed
    # flat to the floor (v2 had none: the tie had to go in before screwing down and lifted the plate).
    ysn = yc_f - (FUSE_W / 2 + CR_RAIL_T + 2.0); ysp = yc_f + (FUSE_W / 2 + CR_RAIL_T + 2.0)
    cut(hub, rect(cr0 + FUSE_L / 2 - 3.0, cr0 + FUSE_L / 2 + 3.0, ysn - 1.0, ysp + 1.0, -1, 1.6))
    # 4 x #6 pan head holes in the front strip, between pockets / beside the cradle
    for xh in (xs[1] - FING_GAP / 2 - FING_T, xs[2] - FING_GAP / 2 - FING_T, cr0 - 1.5, cr0 + FUSE_L + 0.5):
        cut(hub, zcyl(3.8, -1, PLATE_T + 1, xh, Y_FRONT + 5.0))
    return hub

def hub_to_cab():
    """Matrix: hub local -> audit_machine cabinet frame (x across, y up from the outside bottom, z toward the front)."""
    return mat((Tc + HUB_X0_CAB, Tc, -CL + Tc + HUB_Y0_CAB), (1, 0, 0), (0, 0, -1), (0, 1, 0))

def build():
    app, des, root = new_doc()
    h = make_hub(); show(root, h, "power_hub"); export(des, h, "power_hub.stl")
    xs, cr0, x_end = layout()
    print("power_hub", size(h), "lumps", h.lumps.count, "| pockets at", [round(x, 1) for x in xs], "cradle", round(cr0, 1), "end", round(x_end, 1))

if not globals().get("PH_NO_BUILD"):
    build()
