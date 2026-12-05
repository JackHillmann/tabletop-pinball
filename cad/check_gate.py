# Swing check for the one-way gate (lane_parts.py). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\check_gate.py", encoding="utf-8").read())
# Rotates the flap about its axle. Forward (+, the way a launched ball pushes it) must be free to past 80 deg (a ball
# needs ~72-75 to pass under). Backward (-, a ball rolling back down the lane) must hit the stop within a few degrees.
# Also checks the axle head against the cabinet side and the right top arc.
import math
src = open(r"C:\source\pinball\cad\lane_parts.py", encoding="utf-8").read()
exec(src[:src.rindex("build()")])
tb = adsk.fusion.TemporaryBRepManager.get()
def vol(a, b):
    c = tb.copy(a); tb.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return sum(l.volume for l in c.lumps) * 1000 if c.lumps.count else 0.0
wall = make_lane_wall(2); flap = place_flap(make_flap()); d, n = gate_frame()
wsrc = open(r"C:\source\pinball\cad\walls.py", encoding="utf-8").read(); g2 = {}; exec(wsrc[:wsrc.rindex("build()")], g2)
ta = LAY["top_arcs"]; arc = g2["arc_wall"](ta["right"]["c"], ta["right"]["r"], 45, 0, cap_ends=(False, True))
cabside = rect(406.4, 450, 400, 800, -5, 80)        # cabinet right side, inner face at layout x 406.4
ok = wall.lumps.count == 1 and flap.lumps.count == 1
def rot(deg):
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(deg), V(d[0], d[1], 0), P(GATE_A[0], GATE_A[1], AXLE_Z))
    c = tb.copy(flap); tb.transform(c, m); return c
for deg in range(0, 101, 10):
    f = rot(deg); v = vol(f, wall) + vol(f, arc) + vol(f, cabside)
    if v > 0.01: ok = False; print("forward %d deg: hits (%.2f mm3)" % (deg, v))
stop = next((deg for deg in range(0, -15, -1) if vol(rot(deg), wall) > 0.01), None)
print("backward: stops at %s deg" % stop); ok = ok and stop is not None and stop >= -5
hc = (GATE_A[0] + d[0] * FLAP_S1, GATE_A[1] + d[1] * FLAP_S1)
head = tb.createCylinderOrCone(P(hc[0], hc[1], AXLE_Z), MM(2.8), P(hc[0] + d[0] * 2.4, hc[1] + d[1] * 2.4, AXLE_Z), MM(2.8))
hv = vol(head, cabside) + vol(head, arc); ok = ok and hv < 0.01
print("M3 x 30 axle: head clear %s, tip at s = %.1f (insert -6..+1)" % (hv < 0.01, FLAP_S1 - 30))
print("PASS" if ok else "FAIL")
