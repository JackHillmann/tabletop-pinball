# Whole-machine collision audit. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\audit_machine.py", encoding="utf-8").read())
#
# Builds every printed part and hardware model exactly as cad/export_machine.py does, places every copy exactly as
# artifacts/machine/build_machine.py does, and adds what neither of those has: the AS-BUILT cabinet (bottom, sides,
# front, back, the F rails the playfield rests on, the 2x2 corner blocks), the playfield board with every hole from
# cad/holes.py cut through it, and the pan heads of the #4 screws driven up from under the board.
# Then it intersects everything with everything and prints each overlap (mm^3), largest first. Results also go to
# cad/audit_machine_result.txt.
#
# Cabinet numbers: NOTES.md 'CABINET AS-CUT' + 2026-10-13 notes. F rails = 1x2 ripped in half (~3/4 x 11/16), top
# edge 4" below the side top (plumb), 28-3/8 long butting against E. Which face is against the side is NOT recorded,
# so the rail is modelled 3/4 (19.05) wide into the cabinet (worst case).
import math, os, json, sys, time, importlib.util
_AUDIT_T0 = time.time()
CAD = r"C:\source\pinball\cad"
BODIES = {}

def load(script):
    src = open(os.path.join(CAD, script + ".py"), encoding="utf-8").read()
    src = src[:src.rindex("build()")]
    exec(src, globals())

def dump(name, body):
    BODIES[name] = adsk.fusion.TemporaryBRepManager.get().copy(body)

# ---- 1. build every part (export_machine.py, minus the file export) ----
em = open(os.path.join(CAD, "export_machine.py"), encoding="utf-8").read()
em = em[em.index("# ---------------- flippers"):em.index("_doc.close(False)")]
exec(em, globals())
# flipper_bat / flipper_bushing are STL copies in export_machine (not rebuilt here): listed as 'not modelled'

# ---- 1b. every printed part must be ONE solid (a floating tab or gap prints as a loose piece) ----
for nm, b in sorted(BODIES.items()):
    if nm.startswith("hw_"): continue
    if b.lumps.count != 1: print("NOT ONE PIECE: %s has %d separate solids" % (nm, b.lumps.count))

# ---- 2. placements (build_machine.py) ----
bm = open(r"C:\source\pinball\artifacts\machine\build_machine.py", encoding="utf-8").read()
bm = bm[bm.index("# ---------------- matrices"):bm.index("# ---------------- parts table")]
LAY = json.load(open(r"C:\source\pinball\layout\layout_locked.json", encoding="utf-8"))
exec(bm, globals())

def m3d(m):
    """4x4 row-major mm matrix -> Fusion Matrix3D (cm)."""
    M = adsk.core.Matrix3D.create()
    M.setWithArray([m[0], m[1], m[2], m[3] / 10.0, m[4], m[5], m[6], m[7] / 10.0, m[8], m[9], m[10], m[11] / 10.0, 0, 0, 0, 1])
    return M
def mm4(flat16): return [flat16[0:4], flat16[4:8], flat16[8:12], flat16[12:16]]
def place(body, flat16, frame):
    m = mm4(flat16)
    if frame == "pf": m = mul(PF, m)
    b = tbm.copy(body); tbm.transform(b, m3d([v for r in m for v in r])); return b

ITEMS = []      # (name, body, group)
missing = set()
for i in inst:
    if i["mesh"] not in BODIES: missing.add(i["mesh"]); continue
    ITEMS.append((i["id"], place(BODIES[i["mesh"]], i["m"], i["f"]), i["file"]))
for k, h in enumerate(hw):
    if h["mesh"] is None:
        m = mm4(h["m"]); m = mul(PF, m)
        b = tbm.createSphere(P(m[0][3], m[1][3], m[2][3]), MM(19.05 / 2))
        ITEMS.append(("ball %d" % k, b, "ball")); continue
    if h["mesh"] not in BODIES: missing.add(h["mesh"]); continue
    ITEMS.append(("%s %s %d" % (h["kind"], h["mesh"], k), place(BODIES[h["mesh"]], h["m"], h["f"]), h["mesh"]))
print("not modelled:", sorted(missing))

# ---- 3. cabinet (cab frame: x right, y up, z toward the player, front face z = 0) ----
IN = 25.4
Tc, W, CL, HF, HB, BL = CAB["T"], CAB["W"], CAB["CL"], CAB["HF"], CAB["HB"], CAB["BL"]
def side_top(z): return Tc + HF + (HB - HF) * (-z) / CL
def slab_side(x0, x1):                         # side panel standing on B, sloped top from Tc+HF (front) to Tc+HB (back)
    b = rect(x0, x1, Tc, Tc + HB + 5, -CL, 0)
    big = rect(x0 - 1, x1 + 1, -600, 0, -2000, 2000)           # top face y = 0, tilted +phi about x: rises toward -z
    m = adsk.core.Matrix3D.create(); m.setToRotation(phi, V(1, 0, 0), P(0, 0, 0)); tbm.transform(big, m)
    tbm.transform(big, m3d([1, 0, 0, 0, 0, 1, 0, Tc + HF, 0, 0, 1, 0, 0, 0, 0, 1]))
    tbm.booleanOperation(b, big, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return b
CABP = []
CABP.append(("cab B bottom", rect(0, W, 0, Tc, -BL, 0)))
CABP.append(("cab C left side", slab_side(0, Tc)))
CABP.append(("cab C right side", slab_side(W - Tc, W)))
CABP.append(("cab D front", cut(rect(Tc, W - Tc, Tc, Tc + CAB["D_H"], -Tc, 0), cyl((px, py, 1), (px, py, -Tc - 1), 12.7))))   # 1/2" plunger hole
CABP.append(("cab E back", rect(Tc, W - Tc, Tc, Tc + HB, -CL, -CL + Tc)))
RW, RH, RL = 0.75 * IN, 11 / 16 * IN, (28 + 3 / 8) * IN
for nm, x0, x1 in (("left", Tc, Tc + RW), ("right", W - Tc - RW, W - Tc)):
    z1 = -CL + Tc; z0 = z1 + RL                                   # back end against E, runs forward RL
    zs = [z1 + (z0 - z1) * k / 40 for k in range(41)]
    for a, b_ in zip(zs[:-1], zs[1:]):                          # sloped rail as 8 short boxes (top follows the slope)
        top = min(side_top(a), side_top(b_)) - CAB["RAIL_DROP"] - 0.05   # box top stays under the slope
        CABP.append(("cab F rail %s" % nm, rect(x0, x1, top - RH, top, a, b_)))
BLK = 1.5 * IN
for nm, x0 in (("left", Tc), ("right", W - Tc - BLK)):
    CABP.append(("cab corner block front %s" % nm, rect(x0, x0 + BLK, Tc, Tc + 3 * IN, -Tc - BLK, -Tc)))
    CABP.append(("cab corner block back %s" % nm, rect(x0, x0 + BLK, Tc, Tc + 3 * IN, -CL + Tc, -CL + Tc + BLK)))
# 24 V supply on its printed plate (NOTES 2026-10-26: back-right corner, 5..130 in from the right side's inner face,
# 55..270 forward of E, top 39.5 above the floor; fan on TOP). Added 2026-10-29: the tilted saucer coil hangs over it.
CABP.append(("psu LRS-350 + plate", rect(W - Tc - 130, W - Tc - 5, Tc, Tc + 39.5, -CL + Tc + 55, -CL + Tc + 270)))
# Electronics on the floor (2026-10-29, positions fixed so nothing is screwed down by eye; docs/drilling.md has the
# tape measurements). (name, x from the LEFT side's inner face, forward from E's inner face, size x, size forward,
# height incl. parts + 10 mm for wires). Each plate is its own drill guide: 3/32" pilots through its #6 holes.
FLOOR_PARTS = (("brain_plate", 8.0, 45.0, 130.0, 150.0, 40.0),        # in front of the back-left corner block (38.1)
               ("driver_rack", 167.0, 12.0, 94.0, 152.0, 46.0),       # 4700 uF cap stands 33.4 over the floor
               ("buck converter", 182.0, 175.0, 63.6, 52.8, 30.0))
for nm, xi, dz, sx, sz, h in FLOOR_PARTS:
    CABP.append((nm, rect(Tc + xi, Tc + xi + sx, Tc, Tc + h, -CL + Tc + dz, -CL + Tc + dz + sz)))
for nm, b in CABP: ITEMS.append((nm, b, "cabinet"))

# ---- 4. playfield board with every hole, and the #4 pan heads under it ----
if "geom_rules" in sys.modules: importlib.reload(sys.modules["geom_rules"])    # Fusion keeps modules between runs
spec = importlib.util.spec_from_file_location("holes", os.path.join(CAD, "holes.py")); H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
HOLES = H.holes()
board = rect(0, CAB["PF_W"], 0, CAB["PF_L"], UNDER, 0)
heads = []
for h in HOLES:
    if h["kind"] == "round":
        cut(board, zcyl(h["d"], UNDER - 1, 1, *h["c"]))
        if abs(h["d"] - 3.5) < 0.01:                                # #4 x 1-1/4" driven up from below: pan head under the board
            heads.append(zcyl(5.6, UNDER - 2.0, UNDER, *h["c"]))
    else:
        d, c, L, w = h["dir"], h["c"], h["len"], h["w"]
        if w >= L:                                               # jigsaw rectangle (sling kicker slot)
            cut(board, obox(c, d, L, w, UNDER - 1, 1)); continue
        cut(board, obox(c, d, L - w, w, UNDER - 1, 1))                # drilled ends, filed between
        for s in (-1, 1): cut(board, zcyl(w, UNDER - 1, 1, c[0] + d[0] * s * (L - w) / 2, c[1] + d[1] * s * (L - w) / 2))
pfm = [v for r in PF for v in r]
def to_cab(b): tbm.transform(b, m3d(pfm)); return b
ITEMS.append(("playfield board", to_cab(board), "board"))
for k, b in enumerate(heads): ITEMS.append(("#4 pan head %d" % k, to_cab(b), "screwhead"))
# ---- 4a. C/Y targets: the real leaf-switch assembly from cad/targets.py (2026-10-31), already in playfield mm.
#          The machine artifact still places the old target_standup; drop it here.
ITEMS[:] = [it for it in ITEMS if it[2] != "target_standup" and "target_standup" not in it[0]]
load("targets")
_stops = {}
for _ch in ("Y", "C"):
    _t = tgt(_ch); _cl, _r, _rn, _a = theta_needed(_t); _stops[_ch] = stop_x(_t, _cl + 0.9 / _rn)
ITEMS.append(("target_housing", to_cab(housing(_stops)), "target"))
for _ch in ("Y", "C"):
    _t = tgt(_ch)
    ITEMS.append(("target_face_" + _ch, to_cab(face(_t)), "target"))
    ITEMS.append(("target_clamp " + _ch, to_cab(clamp_at(_t)), "target"))
    ITEMS.append(("leaf switch " + _ch, to_cab(switch_ref(_t)), "target"))

# ---- 4b. flipper bat sweeps (rest -> full swing), bat + rubber, from layout + flipper_rig dims ----
BAT_R_, TIP_R_, BAT_L_, BZ0, BH, RUB = 9.0, 4.5, 52.0, 2.0, 16.0, 1.5
for side in ("left", "right"):
    f = LAY["flippers"][side]; px_, py_ = f["pivot"]
    sweep = None
    for k in range(11):
        a = math.radians(f["rest_deg"] + f["swing_deg"] * k / 10)
        for t in [i / 8 for i in range(9)]:
            r = BAT_R_ + (TIP_R_ - BAT_R_) * t + RUB
            c_ = zcyl(2 * r, BZ0, BZ0 + BH, px_ + math.cos(a) * BAT_L_ * t, py_ + math.sin(a) * BAT_L_ * t)
            sweep = c_ if sweep is None else u(sweep, c_)
    ITEMS.append(("flipper sweep " + side, to_cab(sweep), "sweep"))

# ---- 4c. glass: tallest parts vs the acrylic (G rails 3/16" under the side top; acrylic sits on them) ----
GLASS = (CAB["RAIL_DROP"] - Tc - 3 / 16 * IN) * math.cos(phi)      # perpendicular, board top -> acrylic underside
nrm = (0, math.cos(phi), math.sin(phi)); o = top0
tall = []
for nm, b, g in ITEMS:
    if g in ("cabinet", "board", "screwhead", "sweep") or nm.startswith(("corner", "side_rail", "plunger")): continue
    hmax = max(((v.geometry.x * 10 - o[0]) * nrm[0] + (v.geometry.y * 10 - o[1]) * nrm[1] + (v.geometry.z * 10 - o[2]) * nrm[2]) for v in b.vertices) if b.vertices.count else 0
    tall.append((hmax, nm))
tall.sort(reverse=True)
print("glass %.1f mm above the playfield (before sag). Tallest:" % GLASS)
for h_, nm in tall[:6]: print("   %5.1f  %s  (%.1f mm under the glass)" % (h_, nm, GLASS - h_))
print("items:", len(ITEMS), " built in %.0f s" % (time.time() - _AUDIT_T0))

# ---- 5. intersect everything ----
def bb(b):
    x = b.boundingBox; return (x.minPoint.x, x.minPoint.y, x.minPoint.z, x.maxPoint.x, x.maxPoint.y, x.maxPoint.z)
BB = [bb(b) for _, b, _ in ITEMS]
def touch(a, b): return all(a[i] < b[i + 3] and b[i] < a[i + 3] for i in range(3))
hits = []
for i in range(len(ITEMS)):
    for j in range(i + 1, len(ITEMS)):
        if ITEMS[i][2] == ITEMS[j][2] == "cabinet": continue
        if not touch(BB[i], BB[j]): continue
        c = tbm.copy(ITEMS[i][1])
        try:
            tbm.booleanOperation(c, ITEMS[j][1], adsk.fusion.BooleanTypes.IntersectionBooleanType)
        except Exception as e:
            hits.append((-1, ITEMS[i][0], ITEMS[j][0], "boolean failed")); continue
        v = sum(l.volume for l in c.lumps) * 1000.0 if c.lumps.count else 0.0
        if v > 0.05:
            cb = c.boundingBox
            ctr = ((cb.minPoint.x + cb.maxPoint.x) * 5, (cb.minPoint.y + cb.maxPoint.y) * 5, (cb.minPoint.z + cb.maxPoint.z) * 5)
            ext = ((cb.maxPoint.x - cb.minPoint.x) * 10, (cb.maxPoint.y - cb.minPoint.y) * 10, (cb.maxPoint.z - cb.minPoint.z) * 10)
            hits.append((v, ITEMS[i][0], ITEMS[j][0], "at cab (%.0f, %.0f, %.0f) size %.1f x %.1f x %.1f" % (ctr + ext)))
hits.sort(key=lambda h: -h[0])
lines = ["%9.1f mm3  %-40s x  %-40s %s" % h for h in hits]
out = "\n".join(lines)
open(os.path.join(CAD, "audit_machine_result.txt"), "w", encoding="utf-8").write(out + "\n")
print(len(hits), "overlaps; %.0f s total" % (time.time() - _AUDIT_T0))
print(out)
