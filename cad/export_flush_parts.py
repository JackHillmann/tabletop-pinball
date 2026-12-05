# Re-exports the parts whose TOP must sit flush with the playfield (the ball rolls over their edge) at the board's
# MEASURED thickness instead of the 18.26 nominal. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\export_flush_parts.py", encoding="utf-8").read())
#
# Why: the playfield measured 17.8 / 18.0 / 18.0 / 17.9 mm (2026-11-09). These parts are sized from the underside up
# to 18.26, so on the real board they would stand ~0.3 mm proud and a ball would clip the edge. Exporting at the
# thinnest reading (17.8) means they are never proud; at worst they sit 0.2 mm low.
#
# Only these 4 parts change. Everything else (mechanisms, jigs) stays at 18.26: the bench tests passed on a 17.6 board,
# so the mechanisms are proven either side of the real 17.9.
#   ball_release_sleeve  stands on the release bracket's ring plate (underside) -> length = board - 0.15
#   saucer_cup           flange under the board; the IR head height is fixed from the TOP, so the flange gets thicker
#   ir_cup               lane / shooter IR cups: skin flush with the top, module screwed under the board
#   insert               light inserts: plain full-thickness cylinders with a 1.2 mm top skin
# 2026-11-16 (docs/finishing.md): the light inserts, IR cups and saucer cup now go in BEFORE the playfield finish and get
# sanded flush with the bare wood, so they are exported 0.1 mm PROUD of the measured 17.9 board (= 18.0). The release
# sleeve goes in after the finish and keeps its "a hair under flush" rule at the measured 17.9.
# (The light inserts themselves are now multicolour: cad/insert_letters.py. The plain insert here is the shoot-again one.)
BOARD = 18.0          # inserts, IR cups, saucer cup
BOARD_SLEEVE = 17.9   # ball release sleeve

def _load(path, BOARD=BOARD):
    src = open(path, encoding="utf-8").read()
    src = src[:src.rstrip().rfind("build()")]          # definitions only, don't run the script's own build/export
    g = {"PLY_T_OVERRIDE": BOARD, "__name__": "flush_parts"}
    exec(src, g)
    if abs(g["PLY_T"] - BOARD) > 1e-9: raise RuntimeError("PLY_T override not picked up")
    return g

sp = _load(r"C:\source\pinball\cad\small_parts.py")
sa = _load(r"C:\source\pinball\cad\saucer.py")
sv = _load(r"C:\source\pinball\cad\small_parts.py", BOARD_SLEEVE)
app, des, root = sp["new_doc"]()
parts = [
    (sv, "ball_release_sleeve", sv["make_release_sleeve_print"](), None),
    (sp, "ir_cup", sp["make_ir_cup"](), sp["FLIP"]),
    (sp, "insert", sp["make_insert"](), sp["FLIP"]),
    (sa, "saucer_cup", sa["make_cup"](), None),
]
for g, n, b, m in parts:
    g["show"](root, b, n)
    g["export"](des, b, n + ".stl", m)
    print(n, g["size"](b))
print("saucer flange thickness %.2f (was 6.54 at 18.26)" % sa["FLANGE_T"])
app.activeViewport.fit()
