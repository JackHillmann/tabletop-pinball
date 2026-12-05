# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_ir_boards.py", encoding="utf-8").read())
# B1 (2026-10-27) showed a WHOLE TCRT5000 module works with its head pushed up into an ir_cup from below (board flat
# against the playfield underside, head top ~2.7 mm under the surface). This checks, for each candidate 5/8" spot and
# each of the 4 ways the board can point, whether a keep-out box for the board + its bracket + the plugged Dupont
# housings hits anything under the playfield. Builds the whole machine (audit_machine.py steps 1-4b) first.
# Board (M1): 31 x 13.8; head centre 4.5 from the far end (head edge 1.8 + 5.4 / 2), so the board runs 4.5 behind the
# hole centre and 26.5 toward the pins; right-angle header + Dupont housings reach ~24 past the pin end.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
exec(src, globals())

BACK, FWD, HOUSING = 4.5 + 3.0, 26.5 + 3.0, 24.0      # +3 mm bracket margin at each end
HALF_W = 13.8 / 2 + 3.0                                # +3 mm bracket wall each side
DEPTH = 14.0                                           # board 1 + parts ~5 + bracket floor + slack, below the underside
SPOTS = {k: tuple(v) for k, v in LAY["ir_spots"].items()}
q = LAY["ball_trough"]["queue"]
SPOTS["trough 2 (cup)"], SPOTS["trough 3 (cup)"] = tuple(q[1]), tuple(q[2])
DIRS = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}

def bb(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))

def keepout(c, d, with_housing):
    far = FWD + (HOUSING if with_housing else 0.0)
    xs = (c[0] - d[0] * BACK, c[0] + d[0] * far) if d[0] else (c[0] - HALF_W, c[0] + HALF_W)
    ys = (c[1] - d[1] * BACK, c[1] + d[1] * far) if d[1] else (c[1] - HALF_W, c[1] + HALF_W)
    return to_cab(rect(min(xs), max(xs), min(ys), max(ys), UNDER - DEPTH, UNDER - 0.05))

lines = []
for name, c in SPOTS.items():
    for dn, d in DIRS.items():
        for hs in (False, True):
            k = keepout(c, d, hs); kb = bb(k); hits = []
            for nm, b, g in ITEMS:
                if g == "board" or not touch(kb, bb(b)): continue
                t = tbm.copy(k)
                try: tbm.booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                except Exception: hits.append(nm + "(bool fail)"); continue
                v = sum(l.volume for l in t.lumps) * 1000.0 if t.lumps.count else 0.0
                if v > 0.05: hits.append("%s %.0f" % (nm, v))
            lines.append("%-16s %s %-12s %s" % (name, dn, "w/ plugs" if hs else "board only", "CLEAR" if not hits else "; ".join(hits)))
out = "\n".join(lines)
open(r"C:\source\pinball\cad\check_ir_boards_result.txt", "w", encoding="utf-8").write(out + "\n")
print(out)
