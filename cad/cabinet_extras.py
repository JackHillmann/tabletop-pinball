# Cabinet extras (2026-11-17). Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\cabinet_extras.py").read())
#
#   VENT GRILLE (x2, black PETG): the 24 V supply (Mean Well LRS-350-24, fan cooled) sits in a closed box. One 2-1/2"
#     hole-saw hole low in the floor near the front (intake, air comes in under the cabinet between the levelling feet)
#     and one high in the back panel E by the supply (exhaust). Each hole gets this grille: a spigot that drops into the
#     hole (+0.8 fit) and a flange with finger-safe slots (3 mm wide, so a finger or a ball can't go in). 2 x #4 x 1/2"
#     flat-heads through countersunk holes in the flange. Flange face down on the bed, no supports.
#     Open area ~ 1500 mm2 per grille (the hole itself is 3167 mm2).
#   WIRE TIE MOUNT (x20, black PETG): screw-down base for a zip tie, for the U-shaped harness under the playfield and the
#     cabinet floor runs. 18 x 14 x 5, one #4 x 1/2" pan head (pilot 3/32" in the ply), a 4.5 x 1.8 tunnel across for a
#     standard 3-4 mm zip tie. Print base down (tunnel roof bridges 6 mm), no supports.
#   74HCT245 CRADLE (x1, black PETG): the level shifter chip (SN74HCT245N, DIP-20: body 26.0 x 6.35 x 4.6, legs on
#     7.62 mm rows) mounted "dead bug": upside down in a pocket, legs pointing up, so the wires solder straight onto the
#     legs (nothing to buy; user pick 2026-11-17). Pocket 26.8 x 7.1 x 3.0 (+0.8 / +0.75) with a 1.2 mm rest strip, so the
#     legs leave the body ~1.3 mm above the 5 mm rim and stand clear of it; a notch in the rim marks pin 1's end. Base 36 x 24 x 2; hot-glue it onto a free spot of brain_plate like the other modules. Print base down.
#     Wiring: pin numbers count the OTHER way round when the chip is upside down; the firmware README has the pinout.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

HOLE_D = 63.5                  # 2-1/2" hole saw
SPIG_OD = HOLE_D - 0.8
SPIG_ID = SPIG_OD - 4.0
SPIG_L = 8.0
FL_D, FL_T = 82.0, 2.4
SLOT_W, BAR_W = 3.0, 2.4
SCREW_R = (FL_D / 2 + HOLE_D / 2) / 2      # screw circle between hole edge and flange rim
CSK_D, SHANK_D = 7.0, 3.2                    # #4 flat head

def make_vent_grille():
    g = zcyl(FL_D, 0, FL_T)
    u(g, ring(SPIG_OD, SPIG_ID, FL_T - 0.01, FL_T + SPIG_L))
    # slots through the flange inside the spigot
    pitch = SLOT_W + BAR_W
    n = int((SPIG_ID - 2) // pitch)
    x = -(n * pitch - BAR_W) / 2
    win = zcyl(SPIG_ID - 2.0, -1, FL_T + 1)
    for k in range(n):
        s = rect(x + k * pitch, x + k * pitch + SLOT_W, -SPIG_ID / 2, SPIG_ID / 2, -1, FL_T + 1)
        cut(s, cut(rect(-60, 60, -60, 60, -2, FL_T + 2), copy(win)))   # clip the slot to the window circle
        cut(g, s)
    for a in (90, 270):
        cx, cy = SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))
        cut(g, zcyl(SHANK_D, -1, FL_T + 1, cx, cy))
        cut(g, cyl((cx, cy, -0.01), (cx, cy, (CSK_D - SHANK_D) / 2), CSK_D, SHANK_D))   # countersink, bed side = visible face
    return g

TM_L, TM_W, TM_H = 18.0, 14.0, 5.0
def make_tie_mount():
    m = rect(-TM_L / 2, TM_L / 2, -TM_W / 2, TM_W / 2, 0, TM_H)
    cut(m, zcyl(3.4, -1, TM_H + 1, -TM_L / 2 + 4.5, 0))                                   # #4 pan head screw hole
    cut(m, zcyl(7.5, 2.4, TM_H + 1, -TM_L / 2 + 4.5, 0))                                  # head counterbore
    cut(m, rect(1.0, 5.5, -TM_W / 2 - 1, TM_W / 2 + 1, 1.0, 2.8))                         # zip tie tunnel across
    return m

HCT_L, HCT_W = 26.0 + 0.8, 6.35 + 0.75
def make_hct_cradle():
    c = rect(-18, 18, -12, 12, 0, 2.0)
    u(c, rect(-HCT_L / 2 - 2, HCT_L / 2 + 2, -HCT_W / 2 - 2, HCT_W / 2 + 2, 1.99, 5.0))      # pocket rim
    cut(c, rect(-HCT_L / 2, HCT_L / 2, -HCT_W / 2, HCT_W / 2, 2.0, 6))                      # pocket, 3.0 deep
    u(c, rect(-HCT_L / 2 + 1, HCT_L / 2 - 1, -1.5, 1.5, 1.99, 3.2))                          # rest strip under the chip
    cut(c, zcyl(3.0, 4.0, 6, -HCT_L / 2 - 2, 0))                                              # pin-1 end mark (notch in the rim)
    return c

def build():
    app, des, root = new_doc()
    parts = {"vent_grille": make_vent_grille(), "wire_tie_mount": make_tie_mount(), "hct245_cradle": make_hct_cradle()}
    for n, b in parts.items():
        show(root, b, n)
        export(des, b, n + ".stl")
    return {n: size(b) for n, b in parts.items()}

result = build()
