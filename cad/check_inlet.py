# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_inlet.py", encoding="utf-8").read())
# Builds the whole machine (audit_machine.py steps 1-4b) then checks an inlet keep-out zone against every item.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
exec(src, globals())
IN_ = 25.4
def bb(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
cx = W - 3.75 * IN_; cy = 4.5 * IN_
zE = -CL + Tc                                   # inside face of E
res = []
for depth in (45, 80, 120):
    keep = rect(cx - 30, cx + 30, cy - 26, cy + 26, zE, zE + depth)
    kb = bb(keep)
    for nm, b, g in ITEMS:
        if nm == "cab E back": continue
        if not touch(kb, bb(b)): continue
        c = tbm.copy(keep)
        tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        v = sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
        if v > 0.05: res.append((depth, nm, round(v, 1)))
print("keep-out hits:", res)
# clearances: lowest item bottom above the zone footprint, and the playfield board underside there
pb = [b for nm, b, g in ITEMS if nm == "playfield board"][0]
col = rect(cx - 30, cx + 30, cy + 26, 400, zE, zE + 120)
c = tbm.copy(col); tbm.booleanOperation(c, pb, adsk.fusion.BooleanTypes.IntersectionBooleanType)
print("board underside above zone top: %.1f mm" % ((c.boundingBox.minPoint.y * 10) - (cy + 26)) if c.lumps.count else "no board above")
low = []
for nm, b, g in ITEMS:
    if g in ("cabinet",): continue
    c = tbm.copy(col)
    if not touch(bb(col), bb(b)): continue
    tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if c.lumps.count: low.append((round(c.boundingBox.minPoint.y * 10 - (cy + 26), 1), nm))
low.sort(); print("lowest things above the zone (gap mm, name):", low[:8])
