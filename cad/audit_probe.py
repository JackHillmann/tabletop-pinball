# Build the whole machine (audit_machine.py sections 1-4) and then run the code in cad/_probe_task.py against it.
# Scratch tool for the 2026-11-08 playfield audit. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\audit_probe.py", encoding="utf-8").read())
_src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
exec(_src[:_src.index("# ---- 4b.")], globals())
def bbx(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
SOLIDS = [(n, b, g, bbx(b)) for n, b, g in ITEMS if g not in ("board", "ball")]
def vol_with(test, body):
    c = tbm.copy(test)
    try: tbm.booleanOperation(c, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    except Exception: return -1
    return sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
def hits(test, skip=()):
    tb = bbx(test); out = []
    for n, b, g, bb_ in SOLIDS:
        if g in skip: continue
        if not all(tb[i] < bb_[i + 3] and bb_[i] < tb[i + 3] for i in range(3)): continue
        v = vol_with(test, b)
        if v > 0.02: out.append((n, round(v, 2)))
    return out
exec(open(r"C:\source\pinball\cad\_probe_task.py", encoding="utf-8").read(), globals())
