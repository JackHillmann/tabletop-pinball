# Per-hole audit of the playfield (2026-11-08, before the real board is drilled). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\hole_audit.py", encoding="utf-8").read())
# Builds the whole machine exactly as audit_machine.py does (sections 1-4), then for EVERY hole in holes.py asks:
#   IN    which solids sit inside the hole itself (z = underside..top): the part that fills it (insert, cup, sleeve...)
#   ABOVE which solids a column over the hole hits (z 0..+40): the part this hole serves
#   PATH  for screws: does solid block the screw's path just above the board (z 0..+4, M3/#4 core)? Must be empty
#         when the part has its insert bore / pilot there. For top pilots: column z 0..+30, 1.4 wide: must be empty
#   BELOW which solids a column under the hole hits (underside..-40): what a screw head / wire / driver meets
# Writes cad/hole_audit_result.txt.
import os
_src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
exec(_src[:_src.index("# ---- 4b.")], globals())

def bbx(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
SOLIDS = [(n, b, g, bbx(b)) for n, b, g in ITEMS if g not in ("board", "ball")]
def hits(test, skip=()):
    tb = bbx(test); out = []
    for n, b, g, bb_ in SOLIDS:
        if g in skip: continue
        if not all(tb[i] < bb_[i + 3] and bb_[i] < tb[i + 3] for i in range(3)): continue
        c = tbm.copy(test)
        try: tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        except Exception: out.append((n, -1)); continue
        v = sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
        if v > 0.02: out.append((n, round(v, 2)))
    return out
def col(h, d, z0, z1):
    if h["kind"] == "round": return to_cab(zcyl(d, z0, z1, *h["c"]))
    return to_cab(obox(h["c"], h["dir"], h["len"], h["w"], z0, z1))

lines = []
for k, h in enumerate(HOLES):
    d = h.get("d", 0)
    screw_below = h["kind"] == "round" and abs(d - 3.5) < 0.01
    pilot_top = h["kind"] == "round" and d <= 2.5
    rec = {"IN": hits(col(h, d - 0.2 if d else 0, UNDER + 0.05, -0.05)) if h["kind"] == "round" else hits(col(h, 0, UNDER + 0.05, -0.05)),
           "ABOVE": hits(col(h, max(d, 3.0) if d else 0, 0.05, 40), skip=("cabinet",)),
           "BELOW": hits(col(h, max(d, 3.0) if d else 0, UNDER - 40, UNDER - 0.05))}
    if screw_below: rec["PATH"] = hits(col(h, 2.4, 0.05, 4.0), skip=("cabinet",))
    if pilot_top: rec["PATH"] = hits(col(h, 1.4, 0.05, 30.0), skip=("cabinet",))
    c = h["c"]
    lines.append("#%d %-62s (%6.1f, %6.1f) d %s" % (k, h["what"][:62], c[0], c[1], d if d else "slot"))
    for key in ("IN", "ABOVE", "PATH", "BELOW"):
        if key in rec: lines.append("     %-5s %s" % (key, ", ".join("%s %.1f" % x for x in rec[key]) or "-"))
out = "\n".join(lines)
open(r"C:\source\pinball\cad\hole_audit_result.txt", "w", encoding="utf-8").write(out + "\n")
print("holes:", len(HOLES), "items:", len(SOLIDS))
