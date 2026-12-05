# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_power_hub.py", encoding="utf-8").read())
# Whole machine (audit_machine.py steps 1-4b, with the 5 V converter where the user actually screwed it: 197 mm from the
# back panel, 2026-11-18 photo) + the power hub with a Wago in every pocket (levers UP) and the fuse holder in its cradle.
# Prints collisions and the gap from the hub's tallest point up to the lowest thing above it.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
src = src.replace('("buck converter", 182.0, 175.0, 63.6, 52.8, 30.0)', '("buck converter", 182.0, 197.0, 63.6, 52.8, 30.0)')
exec(src, globals())
PH_NO_BUILD = True
exec(open(r"C:\source\pinball\cad\power_hub.py", encoding="utf-8").read(), globals())
M = hub_to_cab()
xs, cr0, x_end = layout()
NEW = [("power_hub", xf(make_hub(), M))]
for k, x0 in enumerate(xs):
    NEW.append(("wago %d (lever up)" % k, xf(rect(x0 + 0.4, x0 + 0.4 + WG_B, -PK_A + 0.4, -0.4, PLATE_T, PLATE_T + 15.2), M)))
    NEW.append(("wires into wago %d" % k, xf(rect(x0 + 2, x0 + WG_B - 2, 0, 25, PLATE_T + 1, PLATE_T + 7), M)))
yc_f = -PK_A / 2 - 4.0
# inline splice Wago + its tie mount, in the gap between the driver rack and the supply (cab x 264-276, 228-272 from E)
NEW.append(("inline splice", xf(rect(184, 196, 0, 44, 0, 14), M)))
NEW.append(("fuse holder", xf(rect(cr0, cr0 + FUSE_L, yc_f - FUSE_W / 2 + 0.4, yc_f + FUSE_W / 2 - 0.4, PLATE_T, PLATE_T + FUSE_H), M)))
def bbx(b):
    x = b.boundingBox; return [v * 10 for v in (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)]
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
def vol(a, b):
    c = tbm.copy(a); tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
res = []
for nm, b in NEW:
    for nm2, b2, g2 in ITEMS:
        if touch(bbx(b), bbx(b2)):
            v = vol(b, b2)
            if v > 0.05: res.append((nm, nm2, round(v, 1)))
hb = bbx(NEW[0][1]); top = max(bbx(b)[4] for nm, b in NEW)
above = sorted((round(bbx(b)[1] - top, 1), nm) for nm, b, g in ITEMS
               if g != "cabinet" and bbx(b)[0] < hb[3] and bbx(b)[3] > hb[0] and bbx(b)[2] < hb[5] and bbx(b)[5] > hb[2] and bbx(b)[1] > top - 5)
print("COLLISIONS:", res if res else "none")
print("lowest things above the hub (gap mm):", above[:6])
print("hub footprint (cab mm, x/z):", [round(v) for v in (hb[0] - Tc, hb[3] - Tc, hb[2] + CL - Tc, hb[5] + CL - Tc)])
