# Run inside Fusion: exec(open(r"C:\source\pinball\cad\check_glass_rails.py", encoding="utf-8").read())
# Builds the whole machine (audit_machine.py steps 1-4b), places the 10 G rail pieces, the acrylic, the lockdown bar
# and its apron (cad/glass_rails.py) in the cabinet and intersects each with every item. Also writes render meshes
# to GR_RENDER_DIR (if set) for the preview picture.
src = open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read()
src = src[:src.index("# ---- 4c.")]
exec(src, globals())
GR_NO_BUILD = True
exec(open(r"C:\source\pinball\cad\glass_rails.py", encoding="utf-8").read(), globals())

top0 = (0.0, Tc + HF, 0.0)                        # left side's top edge at the cabinet front (x set per part)
dA = (0.0, SP, -CP)                                # along the top edge, toward the back
nU = (0.0, CP, SP)                                 # perpendicular to the top edge, up
def at(x, a, h): return (x, top0[1] + a * dA[1] + h * nU[1], a * dA[2] + h * nU[2])
NEW = []
# G pieces: local x -> along the slope, local y -> up (piece is symmetric in y), local z -> into the cabinet
gp = g_piece()
for side, x_wall, ez in (("L", Tc, (1, 0, 0)), ("R", W - Tc, (-1, 0, 0))):
    for k, s0 in enumerate(G_S):
        ey = nU if side == "L" else tuple(-v for v in nU)
        h0 = -(TOP_DROP + GH) if side == "L" else -TOP_DROP
        NEW.append(("G%s%d" % (side, k + 1), xf(gp, mat(at(x_wall, s0, h0), dA, ey, ez)), "g"))
# acrylic
a0, a1 = 2.0 / CP, (CL - Tc - 1.0) / CP
acr = xf(rect(Tc + 1.6, W - Tc - 1.6, a0, a1, -TOP_DROP, -TOP_DROP + GLASS_T), mat((0, top0[1], 0), (1, 0, 0), dA, nU))
NEW.append(("acrylic", acr, "acrylic"))
# lockdown bar: on the side tops, front edge bevelled plumb (cut at the front face z = 0)
bar = xf(rect(0, W, 0, BAR_D, 0, BAR_T), mat((0, top0[1], 0), (1, 0, 0), dA, nU))
cut(bar, rect(-1, W + 1, 0, 400, 0, 50))
NEW.append(("lockdown bar", bar, "bar"))
apron = rect(APRON_IN, W - APRON_IN, top0[1] - APRON_DROP, top0[1] + BAR_TOP_FRONT, 0, APRON_T)
for xk in (KNOB_X, W - KNOB_X): cut(apron, cyl((xk, top0[1] - KNOB_DROP, -1), (xk, top0[1] - KNOB_DROP, APRON_T + 1), 7.94))
NEW.append(("apron", apron, "bar"))
for xk in (KNOB_X, W - KNOB_X):                   # insert (12.5 OD x 13) + 1-1/4" stud reach
    NEW.append(("insert %.0f" % xk, cyl((xk, top0[1] - KNOB_DROP, 0), (xk, top0[1] - KNOB_DROP, -13), 12.5), "insert"))

def bbx(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
def vol(a, b):
    c = tbm.copy(a); tbm.booleanOperation(c, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
EXPECT = {("insert", "cab D front")}               # the insert is meant to be inside D
res = []
for nm, b, g in NEW:
    for nm2, b2, g2 in ITEMS:
        if not touch(bbx(b), bbx(b2)): continue
        v = vol(b, b2)
        if v > 0.05 and (g, nm2) not in EXPECT: res.append((nm, nm2, round(v, 1)))
for i in range(len(NEW)):
    for j in range(i + 1, len(NEW)):
        if touch(bbx(NEW[i][1]), bbx(NEW[j][1])):
            v = vol(NEW[i][1], NEW[j][1])
            if v > 0.05: res.append((NEW[i][0], NEW[j][0], round(v, 1)))
# closest approach of the tallest parts to the G pieces (perpendicular gap under them, only parts within 14 mm of a wall)
near = []
for nm, b, g in ITEMS:
    if g in ("cabinet", "board", "screwhead") or "side_rail" in nm or "corner" in nm: continue
    bx = bbx(b)
    if bx[0] * 10 < Tc + GD + 2 or bx[3] * 10 > W - Tc - GD - 2:
        near.append(nm)
print("COLLISIONS:", res if res else "none")
print("parts within 14 mm of a side wall:", near)
if globals().get("GR_RENDER_DIR"):
    _app, _des, _root = new_doc()
    groups = {}
    for nm, b, g in ITEMS:
        if g == "cabinet" and not nm.startswith(("cab B", "cab C", "cab D", "cab E", "cab F")): continue
        if g in ("cabinet", "board") or "side_rail" in nm or "corner" in nm:
            key = "cab" if g == "cabinet" else ("board" if g == "board" else "trim")
            groups.setdefault(key, []).append(b)
    for nm, b, g in NEW: groups.setdefault(g, []).append(b)
    for key, bs in groups.items():
        acc = tbm.copy(bs[0])
        for b in bs[1:]: tbm.booleanOperation(acc, tbm.copy(b), adsk.fusion.BooleanTypes.UnionBooleanType)
        export(_des, acc, os.path.join(GR_RENDER_DIR, "r_%s.stl" % key))
    _app.activeDocument.close(False)
    print("render meshes:", list(groups))
