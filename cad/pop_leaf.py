"""Pop bumper LEAF-SWITCH proposal (2026-12-04, NOT built, NOT ordered). trimesh, runs outside Fusion:
    python cad/pop_leaf.py            -> checks printed + meshes in artifacts/pop_leaf/parts/*.stl (bumper-local frame)

Why: the current pop switch (cad/pop_bumper.py contact switch) is an M3 screw hanging FREE from the skirt between two
washers with ~1.2 mm of gap: a pendulum. Any shake of the playfield (coils, flippers, disc) swings it into the washers,
so phantom pops and one pop setting off the others (user, 2026-12-04).
How a real machine does it: the skirt's stem presses a SPOON on the long blade of a leaf switch. Here: a printed stem with
a 60 deg CONE on the end hangs from the skirt boss (same M3 into the same boss); the cone sits 0.5 mm above a blind hole
in a printed spoon on the switch's long blade. Tip the skirt any way -> the cone moves sideways, rides the hole's edge and
pushes the spoon down -> the blade closes on the short blade. To close, the skirt has to bend the blade (spring) as well
as tip, so a shake alone has to do real work. The mount reuses the 2 contact-plate #6 holes (+1 new pilot, drilled
through the mount itself).
Frame = bumper local (cad/pop_bumper.py): centre (0,0), playfield top z 0, underside z -18.26, stem on +y, coil
bracket on -y. Pops are not rotated on the playfield, so +y here = +y on the playfield (toward the back).
"""
import math, os, sys
import numpy as np, trimesh
from trimesh.creation import box as tbox, cylinder as tcyl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "artifacts", "pop_leaf", "parts"); os.makedirs(OUT, exist_ok=True)
PARTS = os.path.join(ROOT, "artifacts", "machine", "parts")

U = -18.26                      # playfield underside
STEM_R = 20.0                   # stem axis at (0, 20) (pop_bumper.py STEM_R)
BOSS_BOT = -16.0                # skirt boss bottom (inside the 11 mm board hole)
PIVOT_R, PIVOT_Z = 15.0, 2.0    # skirt rocks on the collar's outer edge (collar OD 30, top z 2)
RIM_R = 30.0
# Marco leaf switch as measured (slingshot.py LF_*)
LF_A, LF_STACK_T, LF_STACK_H, LF_STACK_L = 68.5, 8.9, 9.4, 18.8
LF_LONG_T, LF_SHORT_T, LF_SHORT, LF_CONTACT_W, LF_GAP = 1.7, 4.8, 34.2, 49.5, 1.0
LF_HOLES = (4.5, 13.5)          # mounting holes from the back end, 3.5 mm
LF_BLADE_W, LF_TAB_OUT = 6.3, 9.7
SNIP = 4.0                      # long blade tip cut off (else the tip ends 1 mm from the yoke)

S_SPOON = 54.0                  # spoon centre from the stack back end (max that keeps pop B 3 mm off the lane-S IR board)
Y_BACK = STEM_R + S_SPOON       # 74
Y_FRONT = Y_BACK - LF_STACK_L   # 55.2
SPOON_TOP = -40.0
SPOON_H = 6.5                   # spoon top above the long blade's top face (room for the cone to go 5 mm into the hole)
HOLE_DEEP = 6.0                 # blind hole: 0.5 mm floor over the blade
ZF = SPOON_TOP - SPOON_H - 0.15 + LF_LONG_T     # stack face (up, against the mount)
Z_LONG = ZF - LF_LONG_T
Z_SHORT = ZF - LF_SHORT_T
GAP = 0.5                       # cone above the spoon at rest (set by how far the M3 goes into the boss)
HOLE_D = 14.0                   # spoon hole (cone touches its top edge)
CONE_HALF = math.radians(30.0)  # 60 deg cone, point down
CONE_TIP_D, CONE_TOP_D, STEM_D = 8.0, 18.0, 7.0   # tip 8 holds the M3 head; (14-8)/2 = 3 mm of sideways cam range
TRAVEL_CLOSE = LF_GAP * S_SPOON / LF_CONTACT_W          # spoon travel when the contacts touch (1.09)
STOP_TRAVEL = 2.6               # printed stop under the spoon

z_cone_r5 = SPOON_TOP + GAP
Z_TIP = z_cone_r5 - (HOLE_D / 2 - CONE_TIP_D / 2) / math.tan(CONE_HALF)
Z_CONE_TOP = Z_TIP + (CONE_TOP_D / 2 - CONE_TIP_D / 2) / math.tan(CONE_HALF)

def bx(x0, y0, z0, x1, y1, z1): return tbox(bounds=[[x0, y0, z0], [x1, y1, z1]])
def cyl(d, z0, z1, x=0.0, y=0.0, sec=48):
    c = tcyl(radius=d / 2, height=z1 - z0, sections=sec); c.apply_translation([x, y, (z0 + z1) / 2]); return c
def cone(d0, d1, z0, z1, x=0.0, y=0.0, sec=48):
    """frustum: d0 at z0, d1 at z1"""
    a = np.linspace(0, 2 * np.pi, sec, endpoint=False)
    v = np.vstack([np.c_[x + d0 / 2 * np.cos(a), y + d0 / 2 * np.sin(a), np.full(sec, z0)],
                   np.c_[x + d1 / 2 * np.cos(a), y + d1 / 2 * np.sin(a), np.full(sec, z1)], [[x, y, z0], [x, y, z1]]])
    f = []
    for i in range(sec):
        j = (i + 1) % sec
        f += [[i, j, sec + j], [i, sec + j, sec + i], [2 * sec, j, i], [2 * sec + 1, sec + i, sec + j]]
    return trimesh.Trimesh(v, f, process=True)
def U_(*ms): return trimesh.boolean.union(list(ms))
def D_(a, *ms): return trimesh.boolean.difference([a] + list(ms))

# ------------------------------------------------------------------ new parts
def make_stem():
    body = U_(cyl(STEM_D, Z_CONE_TOP - 0.01, BOSS_BOT), cone(CONE_TIP_D, CONE_TOP_D, Z_TIP, Z_CONE_TOP, 0, STEM_R) if False else
              cone(CONE_TIP_D, CONE_TOP_D, Z_TIP, Z_CONE_TOP))
    body.apply_translation([0, STEM_R, 0]) if False else None
    return body
def stem_local():
    b = U_(cyl(STEM_D, Z_CONE_TOP - 0.01, BOSS_BOT), cone(CONE_TIP_D, CONE_TOP_D, Z_TIP, Z_CONE_TOP))
    b = D_(b, cyl(3.4, Z_TIP - 1, BOSS_BOT + 1), cyl(6.0, Z_TIP - 1, Z_TIP + 3.2))      # M3 x 30 socket head from below
    b.apply_translation([0, STEM_R, 0]); return b

def make_spoon():
    top = SPOON_TOP; bt = Z_LONG + 0.15                      # blade top
    h = HOLE_D / 2 + 2
    s = bx(-h, STEM_R - h, bt, h, STEM_R + h, top)
    s = U_(s, bx(-h, STEM_R - h, Z_LONG - 0.45, -LF_BLADE_W / 2 - 0.2, STEM_R + h, bt + 0.01),
           bx(LF_BLADE_W / 2 + 0.2, STEM_R - h, Z_LONG - 0.45, h, STEM_R + h, bt + 0.01))   # side lips hug the blade
    return D_(s, cyl(HOLE_D, top - HOLE_DEEP, top + 1, 0, STEM_R))

STOP_TOP = Z_LONG - 0.15 - STOP_TRAVEL                       # blade bottom - travel
def make_mount():
    plate = bx(-16, 8, U - 4, 16, 44, U)
    neck = bx(-8, 43, U - 4, 8, Y_BACK + 2, U)
    col = bx(-8, 53, ZF, 8, Y_BACK + 2, U - 3.99)
    pil = [bx(13.5, 12, STOP_TOP - 3, 16.5, 18, U - 3.99), bx(-16.5, 12, STOP_TOP - 3, -13.5, 18, U - 3.99)]
    bar = bx(-16.5, 12, STOP_TOP - 3, 16.5, 18, STOP_TOP)
    m = U_(plate, neck, col, *pil, bar)
    cuts = [cyl(16, U - 5, U + 1, 0, STEM_R)]                                  # stem swings here
    for x in (-12, 12): cuts += [cyl(5.0, U - 5, U + 1, x, 34)]                # the old contact-plate holes (oversize #6)
    cuts += [cyl(3.8, U - 5, U + 1, 0, 48)]                                    # new #6: drill the pilot through it
    for s in LF_HOLES: cuts += [cyl(4.0, ZF - 1, ZF + 6, 0, Y_BACK - s)]       # M3 inserts for the switch stack
    return D_(m, *cuts)

def make_leaf(defl=0.0):
    """Marco leaf switch: stack face up at ZF, blades toward -y. defl = spoon travel (long blade bent about the stack front)."""
    stack = bx(-LF_STACK_H / 2, Y_FRONT, ZF - LF_STACK_T, LF_STACK_H / 2, Y_BACK, ZF)
    tabs = [bx(-1.5 + dx, Y_BACK, ZF - t - 0.15, 1.5 + dx, Y_BACK + LF_TAB_OUT, ZF - t + 0.15) for dx, t in ((-2.5, LF_LONG_T), (2.5, LF_SHORT_T))]
    tip = Y_BACK - LF_A + SNIP
    long_ = bx(-LF_BLADE_W / 2, tip, Z_LONG - 0.15, LF_BLADE_W / 2, Y_FRONT + 0.1, Z_LONG + 0.15)
    short = bx(-LF_BLADE_W / 2, Y_BACK - LF_STACK_L - LF_SHORT, Z_SHORT - 0.15, LF_BLADE_W / 2, Y_FRONT + 0.1, Z_SHORT + 0.15)
    yc = Y_BACK - LF_CONTACT_W
    cl = cyl(2.4, Z_LONG - 0.15 - 0.5, Z_LONG - 0.15, 0, yc, 16)
    cs = cyl(2.4, Z_SHORT + 0.15, Z_SHORT + 0.15 + (LF_SHORT_T - LF_LONG_T - 0.3 - 0.5 - LF_GAP), 0, yc, 16)
    moving = trimesh.util.concatenate([long_, cl])
    if defl:
        ang = math.atan2(defl, Y_FRONT - STEM_R)
        M = trimesh.transformations.rotation_matrix(ang, [1, 0, 0], [0, Y_FRONT, Z_LONG])
        moving.apply_transform(M)
    return trimesh.util.concatenate([stack, *tabs, short, cs]), moving

# ------------------------------------------------------------------ the skirt rocking
def tilt_matrix(phi_deg, theta_deg):
    """Ball comes from direction phi (deg, 0 = +y = the stem side) and pushes that rim DOWN: the skirt rocks theta about
    the collar's edge on the ball's side."""
    p = math.radians(phi_deg); d = np.array([math.sin(p), math.cos(p), 0.0])
    P = np.array([PIVOT_R * d[0], PIVOT_R * d[1], PIVOT_Z])
    axis = np.cross([0, 0, 1.0], d)                                          # tangent
    M = trimesh.transformations.rotation_matrix(-math.radians(theta_deg), axis, P)
    # check sign: the rim point on the ball side must go down
    r = trimesh.transformations.transform_points([P + d * (RIM_R - PIVOT_R)], M)[0]
    if r[2] > P[2]: M = trimesh.transformations.rotation_matrix(math.radians(theta_deg), axis, P)
    return M

def cone_inside(pts_local):
    """points (in the stem's own rest frame) inside the cone/stem solid?"""
    r = np.hypot(pts_local[:, 0], pts_local[:, 1] - STEM_R); z = pts_local[:, 2]
    rc = np.where(z < Z_CONE_TOP, CONE_TIP_D / 2 + (z - Z_TIP) * math.tan(CONE_HALF), STEM_D / 2)
    return (z >= Z_TIP) & (r <= rc)

def spoon_push(phi, theta):
    """how far the cone pushes the spoon's hole edge down (mm) at this tilt"""
    M = tilt_matrix(phi, theta); Mi = np.linalg.inv(M)
    a = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    pts = []
    for r in np.linspace(HOLE_D / 2, HOLE_D / 2 + 2, 5):                       # spoon top face round the hole
        pts.append(np.c_[r * np.cos(a), STEM_R + r * np.sin(a), np.full_like(a, SPOON_TOP)])
    for r in np.linspace(0, HOLE_D / 2, 6):                                    # hole floor
        pts.append(np.c_[r * np.cos(a), STEM_R + r * np.sin(a), np.full_like(a, SPOON_TOP - HOLE_DEEP)])
    pts = np.vstack(pts)
    for D in np.arange(0, 8, 0.01):
        q = pts.copy(); q[:, 2] -= D
        if not cone_inside(trimesh.transformations.transform_points(q, Mi)).any(): return D
    return 8.0

def close_angle(phi, need):
    for th in np.arange(0, 8, 0.02):
        if spoon_push(phi, th) >= need: return th
    return None

if __name__ == "__main__":
    print("cone tip z %.2f, cone top z %.2f, spoon top %.2f, stack face %.2f, long blade %.2f, short %.2f, stop top %.2f"
          % (Z_TIP, Z_CONE_TOP, SPOON_TOP, ZF, Z_LONG, Z_SHORT, STOP_TOP))
    print("spoon travel to close the contacts %.2f mm (+ %.1f rest gap) -> stop at %.1f" % (TRAVEL_CLOSE, GAP, STOP_TRAVEL))
    need = TRAVEL_CLOSE
    res = []
    for phi in range(0, 360, 15):
        th = close_angle(phi, need)
        rim = (RIM_R - PIVOT_R) * math.tan(math.radians(th))
        res.append((phi, th, rim)); print("ball from %3d deg: closes at %.2f deg tilt = rim down %.2f mm" % (phi, th, rim))
    # board hole limit: stem 7 in the 11 hole, at the underside
    print("max tilt before the stem touches the board hole wall ~ %.1f deg" % math.degrees(math.atan2((11 - STEM_D) / 2, PIVOT_Z - U)))
    # current design for comparison: sleeve OD 3.97 in the 6.4 washer hole, washers z -21.5..-26.3
    print("CURRENT contact switch: closes at ~%.1f deg in every direction (gap %.2f at z ~ -22)" % (math.degrees(math.atan2((6.4 - 3.97) / 2, PIVOT_Z + 22)), (6.4 - 3.97) / 2))
    stem = stem_local(); spoon = make_spoon(); mount = make_mount(); fixed, moving = make_leaf()
    fixed_h, moving_h = make_leaf(defl=TRAVEL_CLOSE + 0.6)
    # skirt + boss from the machine parts (bumper local)
    skirt = trimesh.load(os.path.join(PARTS, "pop_skirt.stl"))
    th_show = 3.0; Mh = tilt_matrix(180, th_show)
    stem_h = stem.copy(); stem_h.apply_transform(Mh); skirt_h = skirt.copy(); skirt_h.apply_transform(Mh)
    spoon_h = spoon.copy()
    dz = spoon_push(180, th_show); spoon_h.apply_transform(trimesh.transformations.rotation_matrix(math.atan2(dz, Y_FRONT - STEM_R), [1, 0, 0], [0, Y_FRONT, Z_LONG]))
    moving_h2 = make_leaf(defl=dz)[1]
    print("shown hit: ball from the far side, %.1f deg tilt -> spoon pushed %.2f mm (closes at %.2f)" % (th_show, dz, TRAVEL_CLOSE))
    for n, m in dict(pop_stem=stem, pop_spoon=spoon, pop_leaf_mount=mount, leaf_fixed=fixed, leaf_moving=moving,
                     stem_hit=stem_h, skirt_hit=skirt_h, spoon_hit=spoon_h, leaf_moving_hit=moving_h2).items():
        m.export(os.path.join(OUT, n + ".stl")); print(n, np.round(m.bounds, 1).tolist(), "watertight" if m.is_watertight else "")
    import json; json.dump(dict(res=res, need=need, th_show=th_show, dz=dz), open(os.path.join(OUT, "..", "sens.json"), "w"))
