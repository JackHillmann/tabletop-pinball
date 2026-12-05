# Finds every screw hole in every part that mounts UNDER the playfield, in playfield (world) mm, straight from the CAD.
# Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\drill_audit.py", encoding="utf-8").read())
# Each part is built by its own script (like export_machine.py) and placed the way artifacts/machine/build_machine.py
# places it. Then every vertical cylinder of screw size (r 1..2.6 mm) whose top ends at the playfield underside is a
# pilot someone has to drill up into the board. Writes cad/drill_audit_result.json: {part: [[x, y, d], ...]}.
# cad/under_jigs.py builds the underside drill jigs from that file, so a part change only needs this re-run.
import os, json, math

def load(script):
    src = open(r"C:\source\pinball\cad\%s.py" % script, encoding="utf-8").read()
    src = src[:src.rindex("build()")]
    exec(src, globals())

def m3d(rot_deg=0.0, t=(0.0, 0.0), mirror_x=False):
    """World = T(t) * Rz(rot) * (MX if mirror)."""
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    mx = -1.0 if mirror_x else 1.0
    m = adsk.core.Matrix3D.create()
    m.setWithArray([c * mx, -s, 0, t[0] / 10.0, s * mx, c, 0, t[1] / 10.0, 0, 0, 1, 0, 0, 0, 0, 1])
    return m

_tb = adsk.fusion.TemporaryBRepManager.get()
OUT = {}
def scan(name, body, m=None, z_under=None):
    b = _tb.copy(body)
    if m is not None: _tb.transform(b, m)
    zu = (z_under if z_under is not None else -18.26) / 10.0
    pts = []
    for f in b.faces:
        g = f.geometry
        if g.surfaceType != adsk.core.SurfaceTypes.CylinderSurfaceType: continue
        if abs(abs(g.axis.z) - g.axis.length) > 1e-4: continue          # vertical only
        r = g.radius * 10.0
        if not (1.0 <= r <= 2.6): continue
        bb = f.boundingBox
        if abs(bb.maxPoint.z - zu) > 0.06: continue                       # must open onto the underside
        x, y = g.origin.x * 10.0, g.origin.y * 10.0
        if any(math.hypot(x - p[0], y - p[1]) < 0.5 for p in pts): continue
        pts.append([round(x, 2), round(y, 2), round(2 * r, 2)])
    OUT[name] = pts

LAYJ = json.load(open(r"C:\source\pinball\layout\layout_locked.json", encoding="utf-8"))

# flippers: flipper_v2 frame (left, pivot at origin); board top z = 0 there too
load("flipper_v2")
for side in ("left", "right"):
    f = LAYJ["flippers"][side]
    A_EDGE_TO_BOARD = (side == "right")
    br = make_bracket()[0]
    m = m3d(-30, f["pivot"]) if side == "left" else m3d(30, f["pivot"], True)
    scan("flipper_bracket_" + side, br, m, z_under=-PLY_T)
A_EDGE_TO_BOARD = False

load("pop_bumper")
for i, c in enumerate(LAYJ["pop_bumpers"]["centers"]):
    for nm, fn in (("pop_bracket", make_bracket), ("pop_contact_top", make_contact_top), ("pop_contact_base", make_contact_base)):
        scan("%s_%s" % (nm, "ABC"[i]), fn(), m3d(0, c))

load("slingshot")
for side in ("left", "right"):
    T_, B_, C_, d_, n_, L_ = frame(side)
    scan("sling_bracket_" + side, make_bracket(side))
    for i_, s_sw in enumerate(leaf_s(L_)):
        scan("sling_leaf_mount_%s_%d" % (side, i_), xf(mount_local(slotted=False), mount_matrix(side, s_sw)))

load("saucer")
kd = LAYJ["saucer"]["kick_dir"]
rot = -math.degrees(math.atan2(-kd[0], -kd[1]))
for nm, b in (("saucer_cup", make_cup()), ("saucer_bracket", make_kbracket())):
    scan(nm, b, m3d(rot, LAYJ["saucer"]["c"]))

load("small_parts")
scan("ball_release_bracket", make_release_bracket())
scan("disc_motor_mount", make_disc_mount(), m3d(0, LAYJ["cyclone_disc"]["c"]))

json.dump(OUT, open(r"C:\source\pinball\cad\drill_audit_result.json", "w"), indent=1)
for k, v in OUT.items(): print(k, v)
