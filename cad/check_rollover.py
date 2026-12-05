# Interference + travel check for the rollover switch (small_parts.py). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\check_rollover.py", encoding="utf-8").read())
# Sweeps the flap from rest to "fin flush with the playfield" and prints, at each angle: the fin's highest point,
# the roller's position vs the KW12-3 click, and any overlap (mm^3) of the flap with the wood, the holder or the
# switch body. Prints PASS/FAIL at the end.
import math
src = open(r"C:\source\pinball\cad\small_parts.py", encoding="utf-8").read()
exec(src[:src.rindex("build()")], globals())

def vol(a, b):
    c = tbm.copy(a); tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return sum(x.volume for x in c.lumps) * 1000.0 if c.lumps.count else 0.0   # cm^3 -> mm^3

def ry(b, deg, piv):
    m = adsk.core.Matrix3D.create(); m.setToRotation(math.radians(deg), V(0, 1, 0), P(piv[0], 0, piv[1])); return xf(b, m)

def top_z(b):
    return b.boundingBox.maxPoint.z * 10.0

wood = rect(-45, 45, -30, 30, UNDER, 0)                        # the playfield around the slot
cut(wood, zcyl(4.0, UNDER - 1, 1, -8, 0), zcyl(4.0, UNDER - 1, 1, 8, 0), rect(-8, 8, -2, 2, UNDER - 1, 1))
flap, holder = make_rollover_flap(), make_rollover_holder()
sw_body = rect(*ro_switch_frame()[:2], -MS_W / 2, MS_W / 2, ro_switch_frame()[2] - MS_H, ro_switch_frame()[2])
pu, pz = RO_PIV
ok = True
print("flap lumps", flap.lumps.count, " holder lumps", holder.lumps.count)
print("rest: holder x wood %.2f  flap x holder %.2f" % (vol(holder, wood), vol(flap, holder)))
deg = 0.0
while True:
    f = ry(flap, deg, RO_PIV)
    ft = top_z(f)
    drop = abs(RO_ROLL_U - pu) * math.sin(math.radians(deg))
    roll = RO_ROLL_REST - drop                                  # roller top above the switch body
    vw, vh, vs = vol(f, wood), vol(f, holder), vol(f, sw_body)
    flag = ""
    if vw > 0.01 or vh > 0.01 or vs > 0.01: flag = "  <-- COLLISION"; ok = False
    if roll < KW_CLICK - 2.0: flag += "  <-- roller near bottom"; ok = False
    print("%5.1f deg  fin top %+.2f  roller %.2f (%s)  wood %.2f holder %.2f switch %.2f%s" %
          (deg, ft, roll, "CLICK" if roll <= KW_CLICK else "open", vw, vh, vs, flag))
    if ft <= 0.0: break
    deg += 1.0 if ft > 0.6 else 0.25
print("rest roller %.1f vs click %.1f -> %s at rest" % (RO_ROLL_REST, KW_CLICK, "OPEN" if RO_ROLL_REST > KW_CLICK else "CLICKED (bad)"))
if RO_ROLL_REST <= KW_CLICK: ok = False
print("PASS" if ok else "FAIL")
