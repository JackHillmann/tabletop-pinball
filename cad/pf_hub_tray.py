# Playfield hub trays (2026-11-23). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\pf_hub_tray.py", encoding="utf-8").read())
#
# The playfield harness joins shared wires (coil +24 V, switch ground, sensor 3.3 V / ground, +5 V / ground) at Wago
# 221-415 5-ways. Loose Wagos zip-tied to tie mounts block the levers and rattle when coils fire, so every hub is a
# small printed tray screwed to the underside of the playfield, holding 2 Wagos.
# The pocket (18.8 x 30.3, springy end fingers with hooks beside the outer levers, front wall, back lip) is the SAME
# proven pocket as cad/power_hub.py (user installed those Wagos 2026-11-19), reused by exec with PH_NO_BUILD.
#
# Tray: 69.0 (x) x 32.5 (y) x 3 mm plate; 2 pockets; wire entry faces at y = 0 (the lip side); front strip at y -30..-20.8
# carries a raised letter in front of each pocket and 3 holes for #4 x 1/2" pan heads (into the 18.26 playfield:
# 9.7 mm of thread in the wood, never through).
# Variants (letters left -> right, looking at the tray's top = what you see under the flipped playfield):
#   hub_tray_AA (1)  hub A  coil +24 V        two 5-ways joined by a red jumper
#   hub_tray_GG (1)  hub G  switch ground     two 5-ways joined by a brown jumper
#   hub_tray_PN (3)  P 3.3 V | N sensor gnd   hub station, lanes hub, trough hub
#   hub_tray_VK (1)  V +5 V  | K 5 V ground   hub station
#   hub_tray_AG (1)  pops hub: A side (+24 from hub A) | G side (ground from hub G)
# Placement on the playfield: artifacts/harness/trays.py (checked against every underside part and tie mount).
# Print plate down, no supports (hook overhangs 0.9 mm), black PETG or PLA, A1 mini fine.
PH_NO_BUILD = True
exec(open(r"C:\source\pinball\cad\power_hub.py", encoding="utf-8").read())

TRAY_XS = [FING_T + FING_GAP, FING_T + FING_GAP + PITCH]                 # pocket starts: 2.4, 36.3
TRAY_W = TRAY_XS[1] + PK_B + FING_T + FING_GAP                            # 69.0
SCREW_D = 3.3                                                             # #4 clearance
Y_STRIP = (Y_FRONT + (-PK_A - FRONT_T)) / 2                               # centre of the front strip (-25.4)

GLYPHS = {   # strokes in a unit box (x 0..1, y 0..1)
    "A": [((0, 0), (0.5, 1)), ((0.5, 1), (1, 0)), ((0.22, 0.38), (0.78, 0.38))],
    "G": [((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (1, 0.45)), ((0.5, 0.45), (1, 0.45))],
    "P": [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0.5)), ((1, 0.5), (0, 0.5))],
    "N": [((0, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (1, 1))],
    "V": [((0, 1), (0.5, 0)), ((0.5, 0), (1, 1))],
    "K": [((0, 0), (0, 1)), ((0, 0.45), (1, 1)), ((0.32, 0.63), (1, 0))],
}
GL_W, GL_H, GL_T, GL_Z = 4.6, 6.4, 1.2, 0.8

def glyph(ch, xc, yc, flip=False):
    body = None
    for (a, b) in GLYPHS[ch]:
        if flip: a, b = (1 - a[0], 1 - a[1]), (1 - b[0], 1 - b[1])
        p0 = (xc + (a[0] - 0.5) * GL_W, yc + (a[1] - 0.5) * GL_H); p1 = (xc + (b[0] - 0.5) * GL_W, yc + (b[1] - 0.5) * GL_H)
        L = math.dist(p0, p1)
        s = obox(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), (p1[0] - p0[0], p1[1] - p0[1]), L + GL_T * 0.9, GL_T, PLATE_T - 0.01, PLATE_T + GL_Z)
        body = s if body is None else u(body, s)
    return body

def make_tray(letters, flip=False):
    t = rect(0, TRAY_W, Y_FRONT, LIP_D, 0, PLATE_T)
    for x0, ch in zip(TRAY_XS, letters):
        for p in pocket(x0): u(t, p)
        u(t, glyph(ch, x0 + PK_B / 2, Y_STRIP, flip))
    for xh in (4.6, TRAY_XS[1] - FING_GAP / 2 - FING_T, TRAY_W - 4.6):
        cut(t, zcyl(SCREW_D, -1, PLATE_T + 1, xh, Y_STRIP))
    return t

# Letters stand upright for someone at the playfield's FRONT edge looking at the flipped board. Trays whose wire side
# faces the front (A, G, V K at the hub station) get their letters turned 180 deg so they don't read upside down.
FLIPPED = ("AA", "GG", "VK")

def build_trays():
    app, des, root = new_doc()
    for i, letters in enumerate(("AA", "GG", "PN", "VK", "AG")):
        t = make_tray(letters, flip=letters in FLIPPED)
        show(root, move(t, 0, i * 45), "hub_tray_" + letters)
        export(des, t, "hub_tray_%s.stl" % letters)
        print("hub_tray_" + letters, size(t), "lumps", t.lumps.count)

build_trays()
