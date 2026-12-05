# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_vents.py", encoding="utf-8").read())
# Builds the whole machine (audit_machine.py steps 1-4b) and checks the two 2-1/2" vent holes (cad/cabinet_extras.py)
# against every item: a keep-out cylinder 70 mm across (hole + margin) running 40 mm into the cabinet from each hole.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
exec(src, globals())
IN_ = 25.4
def bb(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
def hits(zone, skip):
    out = []
    for nm, b, g in ITEMS:
        if nm in skip or not touch(bb(zone), bb(b)): continue
        c = tbm.copy(zone); tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        v = sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
        if v > 0.05: out.append((nm, round(v, 1)))
    return out
res = {}
# exhaust: back panel E, centre EX_IN in from the RIGHT outside corner, EX_UP up from the table
zE = -CL + Tc
for ex_in, ex_up in VENT_E:
    cx, cy = W - ex_in * IN_, ex_up * IN_
    zone = cyl((cx, cy, zE - Tc - 1), (cx, cy, zE + 40), 70)
    res["E %.2fin from right, %.2fin up" % (ex_in, ex_up)] = hits(zone, ("cab E back",))
# intake: floor B, centre FL_IN in from the RIGHT outside edge, FL_BK back from the FRONT outside edge
for fl_in, fl_bk in VENT_B:
    cx, cz = W - fl_in * IN_, -fl_bk * IN_
    zone = cyl((cx, -1, cz), (cx, Tc + 40, cz), 70)
    res["B %.2fin from right, %.2fin back" % (fl_in, fl_bk)] = hits(zone, ("cab B bottom",))
for k, v in res.items(): print(k, "->", v if v else "CLEAR")
