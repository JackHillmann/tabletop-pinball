# SUPERSEDED 2026-11-02: holes.py has no keyway any more (the pocket is a 1" hole + ball_release_sleeve), so this
# script no longer runs. Kept as the record of how bench test B2 was drilled.
#
# Bench-test drill jigs for the ball release (bench test B2, on a scrap board). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\bench_release_jigs.py", encoding="utf-8").read())
#
# On the real playfield the release holes come from the leapfrog top jig R1 (keyway + pocket) and jig_under_trough
# (bracket pilots, pegged on the pocket + shooter cup + trough wire hole). A scrap test board has none of those other
# holes, so until 2026-11-02 the bench guide said "mark a point 11/32" from the centre" and "mark the flange holes":
# drilling by eye. These two small jigs replace that, with the same hole positions as cad/holes.py and drill_audit:
#
#   jig_release_top     lies on the TOP face. 2 guides, 10 mm long: 1/8" for the keyway (drill it FIRST, straight
#                       through) and 1/16" at the pocket centre (a pilot for the 5/8" Forstner's centre spur).
#   jig_release_under   lies on the UNDERSIDE, peg up. One keyed peg = the pocket + keyway shape, 0.4 mm small, so it
#                       only goes in one way. 2 guides for the 3/32" bracket pilots (tape flag 3/4" from the tip).
# Both print exactly as exported, flat face down, no supports.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
import sys
sys.path.insert(0, r"C:\source\pinball\cad")
import importlib
if "geom_rules" in sys.modules: importlib.reload(sys.modules["geom_rules"])
import holes as HL
importlib.reload(HL)

PILOTS = json.load(open(r"C:\source\pinball\cad\drill_audit_result.json", encoding="utf-8"))
JT = 10.0                                  # plate thickness = guide length
CLR = 0.35                                 # printed holes come out a little small
PEG_CLR, PEG_H, PEG_CH = 0.4, 8.0, 1.0
PAD = 7.0                                  # plate margin round every feature

def find(what_start):
    hs = [h for h in HL.holes() if h["kind"] == "round" and h["what"].startswith(what_start)]
    if len(hs) != 1: raise RuntimeError("%d holes start with %s" % (len(hs), what_start))
    return hs[0]

def plate(pts, r):
    """Rounded plate (hull of discs) round pts, z 0..JT."""
    b = None
    for i, p in enumerate(pts):
        d = zcyl(2 * r, 0, JT, p[0], p[1])
        b = d if b is None else u(b, d)
        for q in pts[i + 1:]:
            L = math.dist(p, q)
            if L > 0.1: u(b, obox(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (q[0] - p[0], q[1] - p[1]), L, 2 * r, 0, JT))
    return b

def build():
    app, des, root = new_doc()
    pk, kw = find("trough pocket"), find('1/8" release keyway')
    pc, kc = pk["c"], kw["c"]
    pil = [(p[0], p[1]) for p in PILOTS["ball_release_bracket"]]
    if len(pil) != 2: raise RuntimeError("expected 2 release bracket pilots, got %s" % pil)
    loc = lambda p: (p[0] - pc[0], p[1] - pc[1])       # jig frame: pocket centre at the origin
    k = loc(kc); P = [loc(p) for p in pil]
    out = {}

    # top jig (seen from above, same frame as the playfield)
    t = plate([(0, 0), k], 12.0)
    cut(t, zcyl(3.175 + CLR, -1, JT + 1, k[0], k[1]))
    cut(t, zcyl(1.59 + CLR, -1, JT + 1, 0, 0))
    out["jig_release_top"] = t

    # under jig: built in the playfield frame with the board above (pegs +z), then it lies on the underside as is.
    # Seen from below the layout is mirrored; that is handled by building it in the same x/y as the holes.
    g = plate([(0, 0)] + P, 9.0)
    pegd = pk["d"] - PEG_CLR
    pg = zcyl(pegd, JT - 0.01, JT + PEG_H - PEG_CH, 0, 0)
    u(pg, zcyl(pegd, JT + PEG_H - PEG_CH - 0.01, JT + PEG_H, 0, 0, d1=pegd - 2 * PEG_CH))
    kd = kw["d"] - PEG_CLR
    u(pg, zcyl(kd, JT - 0.01, JT + PEG_H - PEG_CH, k[0], k[1]))          # key lobe (keyway) on the peg
    u(g, pg)
    for x, y in P: cut(g, zcyl(2.38 + CLR, -1, JT + 1, x, y))           # 3/32" bit
    out["jig_release_under"] = g

    for n, b in out.items():
        if b.lumps.count != 1: raise RuntimeError("%s: %d lumps" % (n, b.lumps.count))
        show(root, b, n); export(des, b, n + ".stl"); print(n, size(b))
    print("keyway offset from pocket centre:", tuple(round(v, 2) for v in k), "pilots:", [tuple(round(v, 2) for v in p) for p in P])
    app.activeViewport.fit()
    return out

build()
