# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_feet_plugs.py", encoding="utf-8").read())
# Whole machine (audit_machine.py steps 1-4b) + the 2 plug brackets with their plugged-in pairs at PB_BACK mm in front
# of the back panel's inside face (bracket front face), centred across the cabinet. Prints collisions and the gap
# from the top of the plugs up to the lowest thing above them.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
exec(src, globals())
FP_NO_BUILD = True
exec(open(r"C:\source\pinball\cad\feet_plugs.py", encoding="utf-8").read(), globals())
PB_BACK = globals().get("PB_BACK", 340.0)
z0 = -CL + Tc + PB_BACK
NEW = []
for k, xb in enumerate((W / 2 - BR_W / 2 - 1, W / 2 + BR_W / 2 + 1)):
    m = adsk.core.Matrix3D.create(); m.translation = V(MM(xb), MM(Tc), MM(z0))
    NEW.append(("plug_bracket %d" % k, xf(plug_bracket(), m), "br"))
    for s in (-1, 1):
        NEW.append(("plug pair %d%s" % (k, "ab"[s > 0]), xf(plug_envelope(s * PL_PITCH / 2), m), "plug"))
def bbx(b):
    x = b.boundingBox; return [v * 10 for v in (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)]
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
def vol(a, b):
    c = tbm.copy(a); tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
res = []
for nm, b, g in NEW:
    for nm2, b2, g2 in ITEMS:
        if touch(bbx(b), bbx(b2)):
            v = vol(b, b2)
            if v > 0.05: res.append((nm, nm2, round(v, 1)))
# what is above the plug row (footprint +- 20 mm), and how low it comes
fx0, fx1 = W / 2 - 2 * PL_PITCH - 20, W / 2 + 2 * PL_PITCH + 20
fz0, fz1 = z0 - 40, z0 + 40
top = Tc + SLOT_BOTTOM + 15.2
above = []
for nm, b, g in ITEMS:
    if g in ("cabinet",): continue
    x = bbx(b)
    if x[0] < fx1 and x[3] > fx0 and x[2] < fz1 and x[5] > fz0 and x[1] > top - 5:
        above.append((round(x[1] - top, 1), nm))
above.sort()
print("COLLISIONS:", res if res else "none")
print("lowest things above the plugs (gap mm):", above[:8])
print("floor parts nearby:", [(nm, [round(v) for v in bbx(b)]) for nm, b, g in ITEMS if g == "cabinet" and nm in ("brain_plate", "driver_rack", "buck converter", "psu LRS-350 + plate")])
