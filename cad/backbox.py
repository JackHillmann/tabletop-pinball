# Backbox front: 2 speaker grille panels + a clear acrylic window + a holder for the score display. Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\backbox.py", encoding="utf-8").read())
# Decided 2026-10-27 (user): printed grilles at both ends of the front, clear acrylic only in the middle over the display
# (a real machine's speaker panel look), 2 speakers behind each grille. No drilling in the wood or the acrylic.
#
# Backbox as built (measuring sheet M5, NOTES 2026-10-26): inside 352.4 wide (13-7/8) x 84.1 tall (3-5/16) x 69.9 deep
# (2-3/4) from the front edges to the back J.
# Speaker (x4): body 28 x 31 with 2 ears, ear holes 2.4 on 37.05 centres, cone 26.3, 15 deep, sealed back.
# Display (MAX7219 8-digit): board 82.2 x 15, 10.6 thick over the digits, holes 3.2 on 76.35 x 8.95, digits 57.8 wide.
#
# Frame (mm): x across (0 = middle, + = player's right), y up from the bottom board's inside face, z back from the
# front plane of the box (z = 0) toward J.
#   * grille_left / grille_right: 104 wide, the full inside height. A 3 mm front plate with slots over each cone, 2 pins
#     per speaker through its ear holes (speaker on the pins, a dab of hot glue on each), a rib on the inner edge with a
#     groove the acrylic slides into, 2 tabs on the bottom board + 1 on the side wall: 3 x #4 x 1/2" pan heads each.
#   * acrylic window: 152.4 x 83.3 (6" x 3-9/32"), 3 mm or thinner, sits on the bottom board in the 2 grooves.
#     Assembly: left grille in, acrylic into its groove, right grille onto the acrylic's other edge, screw both down.
#   * display_holder: stands on the bottom board behind the acrylic (2 x #4 x 1/2"); the display hangs on 4 pegs
#     through its corner holes with a dab of hot glue on each, digits 1 mm behind the acrylic. Solder the header on the
#     BACK. The pegs' bars sit right behind the 4 corner holes. Measured 2026-10-28: header holes 7.2 from the board's end,
#     corner holes 3.0 -> the bars stop 1.75 inboard of the holes, ~1.2 mm clear of plugged Dupont housings.
HDR_FROM_END = 7.2
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

IN_W, IN_H, IN_D = 352.4, 84.1, 69.9
BT_K = 23 / 32 * 25.4               # top/bottom boards (K) thickness
CLR = 0.25
PANEL_W = 104.0
INNER = IN_W / 2 - PANEL_W                  # 72.2: grille inner edge = acrylic window edge
PLATE_T = 3.0
RIB_W, RIB_D = 8.0, 10.0
GROOVE_D, LIP, ACR_T = 4.0, 1.2, 3.4        # groove depth into the rib, front lip, groove width (3 mm acrylic + slack)
SPK_X = (-152.0, -107.0)                    # left panel speaker centres (right panel = mirror)
SPK_Y = IN_H / 2
SPK_EAR = 37.05 / 2
SPK_W, SPK_H, SPK_D, SPK_CONE = 43.0, 28.0, 15.0, 26.3   # with ears (x) x body (y)
PIN_D, PIN_L = 2.1, 3.0
WOOD4_CLR = 3.4
FL_T, FL_OUT, FL_SCR = 2.5, 15.0, 9.0         # front flange: thickness, reach over the box edges (side wall/K = 18+), screw in from the inside face
FL_HOLES = ((-IN_W / 2 - FL_SCR, 14.0), (-IN_W / 2 - FL_SCR, IN_H - 14.0),   # into the side wall's front edge
            (-110.0, -FL_SCR), (-110.0, IN_H + FL_SCR))                       # into the bottom / top boards' front edges
ACRYLIC = (2 * INNER + 2 * GROOVE_D, IN_H - 0.8)           # 152.4 x 83.3
# display
DB_W, DB_H, DB_T, DB_HX, DB_HY = 82.2, 15.0, 10.6, 76.35 / 2, 8.95 / 2
DB_FRONT = LIP + ACR_T + 1.0                # digits 1 mm behind the acrylic's back
DB_BACK = DB_FRONT + DB_T                   # board's back face
DB_Y = IN_H / 2

def grille_left():
    x0, x1 = -IN_W / 2 + CLR, -INNER
    b = rect(x0, x1, CLR, IN_H - CLR, 0, PLATE_T)
    u(b, rect(x1 - RIB_W, x1, CLR, IN_H - CLR, 0, RIB_D))                           # rib on the inner edge
    cut(b, rect(x1 - GROOVE_D, x1 + 1, -1, IN_H + 1, LIP, LIP + ACR_T))            # acrylic groove
    for sx in SPK_X:
        for k in range(-3, 4):                                                     # 7 slots, 1.8 tall on 3.6
            yc = SPK_Y + k * 3.6
            half = math.sqrt(max(0.0, (SPK_CONE / 2 - 0.5) ** 2 - (k * 3.6) ** 2))
            if half > 2: cut(b, rect(sx - half, sx + half, yc - 0.9, yc + 0.9, -1, PLATE_T + 1))
        for e in (-1, 1): u(b, zcyl(PIN_D, PLATE_T - 0.01, PLATE_T + PIN_L, sx + e * SPK_EAR, SPK_Y))
    # 2026-12-03 (user: no way to get a driver inside the 84 mm box): the bottom/side tabs are gone. A FLANGE on the
    # front face laps over the box's front edges (side wall + top and bottom boards) and takes 4 x #6 x 1/2" pan heads
    # driven straight in from the front, into the plywood edges (the flange holes are the pilot guide).
    fx0 = -IN_W / 2 - FL_OUT
    fl = rect(fx0, x1, -FL_OUT, IN_H + FL_OUT, -FL_T, 0.01)
    u(b, fl)                                         # solid over the plate too: the face is one flat plane (prints face down)
    for sx in SPK_X:                                 # re-cut the speaker slots through the flange
        for k in range(-3, 4):
            yc = SPK_Y + k * 3.6
            half = math.sqrt(max(0.0, (SPK_CONE / 2 - 0.5) ** 2 - (k * 3.6) ** 2))
            if half > 2: cut(b, rect(sx - half, sx + half, yc - 0.9, yc + 0.9, -FL_T - 1, PLATE_T + 1))
    for hx, hy in FL_HOLES:
        cut(b, cyl((hx, hy, -FL_T - 1), (hx, hy, 1), WOOD6))
    return b

def mirror_x(b):
    m = adsk.core.Matrix3D.create(); m.setWithArray([-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
    return xf(b, m)

def display_holder():
    post_x = DB_W / 2 + 2.0                       # posts just past the board's ends
    z0, z1 = DB_BACK, DB_BACK + 6.0
    b = rect(-post_x - 6, post_x + 6, 0, 3, z0, z0 + 26)                            # foot on the bottom board
    for s in (-1, 1):
        px0, px1 = sorted((s * post_x, s * (post_x + 6)))
        u(b, rect(px0, px1, 0, DB_Y + DB_H / 2 + 5, z0, z1))                        # post
        hx = s * DB_HX
        bx0, bx1 = sorted((hx - s * 1.75, hx + s * 2.75))   # 2026-10-28: only 1.75 inboard of the holes (peg r 1.5): the input header
        u(b, rect(bx0, bx1, DB_Y - DB_H / 2 - 5, DB_Y + DB_H / 2 + 5, z0, z1))   # bar behind the 2 holes (was +-2.75)
        for y0, y1 in ((DB_Y - DB_H / 2 - 5, DB_Y - DB_H / 2 - 1), (DB_Y + DB_H / 2 + 1, DB_Y + DB_H / 2 + 5)):
            u(b, rect(min(hx, s * post_x) - 0.01, max(hx, s * post_x) + 0.01, y0, y1, z0, z1))   # links bar -> post
        for e in (-1, 1):
            u(b, cyl((hx, DB_Y + e * DB_HY, z0 + 0.01), (hx, DB_Y + e * DB_HY, z0 - 1.6 - 0.8), 3.0))   # peg through the board
    # 2026-12-03: screwed to the BACK wall (J) with 2 horizontal #6 x 1/2" pan heads driven from the open front (a driver
    # can't stand upright in the 84 mm box). The foot runs back to a plate on J's inside face; the screws pass between
    # the posts (display not on yet). Foot centred: its ends 121.2 mm from each side wall.
    zb = IN_D - 0.3                                   # 0.3 shy of J so the foot can't hold the plate off the wall
    u(b, rect(-30, 30, 0, 3, z0 + 26 - 0.01, zb))                                    # foot extension back to J
    u(b, rect(-30, 30, 0, 40, zb - 4, zb))                                           # plate against J
    u(b, rect(-30, 30, 2.99, 9, zb - 10, zb - 3.99))                                # corner bead: stiffens the foot/plate joint
    for x in (-15.0, 15.0): cut(b, cyl((x, 26, zb - 5), (x, 26, zb + 1), WOOD6))
    return b

# ---------------- one-piece front panel (2026-12-03, user: no acrylic, one panel with a display window) ----------------
# The panel covers the whole front of the box (its front edges included) and screws to those edges from the front. It is
# printed in 2 halves (P1S bed 256): split at x = SPLIT, joined behind by 2 straps (left half) onto 2 M3-insert bosses
# (right half), M3 x 10 from the back. Speakers on 2 pins each (ears), display on 4 standoff pegs behind a window.
# Front plane of the box = z 0; the panel is z -PNL_T..0; everything else hangs behind (z > 0). Print face down.
PNL_T = 3.0
PNL_X = 196.85 - 1.0                        # K boards are 15-1/2" (393.7) wide: panel 1 mm inside each end
PNL_Y0, PNL_Y1 = -BT_K + 1.0, IN_H + BT_K - 1.0
SPLIT = 50.0                                 # left half 245.9 wide, right 145.9
WIN_W, WIN_H = 61.0, 13.0                    # digits 57.8 wide
DSO_D, DSO_GAP = 5.5, 0.5                    # display standoffs; digits 0.5 behind the panel
DPCB_FRONT = DSO_GAP + (DB_T - 1.6)          # PCB front face (digits are 9.0 over the 1.6 board)
STRAP_Y = ((4.0, 28.0), (56.0, 80.0))        # 2 joiner plates, above / below the display board (y 34.6..49.6)
JOIN_DX, BOSS_D, BOSS_H, JOIN_T = 18.0, 10.0, 12.0, 3.0   # bosses at SPLIT -/+ 18 on each half; #6 x 1/2" self-taps into them
BOSS_PILOT = 2.8                              # #6 sheet-metal screw into PETG
PNL_SCREWS = [(-170.0, -BT_K / 2), (-95.0, -BT_K / 2), (-20.0, -BT_K / 2), (110.0, -BT_K / 2), (170.0, -BT_K / 2),
              (-170.0, IN_H + BT_K / 2), (-95.0, IN_H + BT_K / 2), (-20.0, IN_H + BT_K / 2), (110.0, IN_H + BT_K / 2), (170.0, IN_H + BT_K / 2),
              (-IN_W / 2 - 9.0, IN_H / 2), (IN_W / 2 + 9.0, IN_H / 2)]      # into the K edges (top/bottom) and the side walls

def front_panel():
    b = rect(-PNL_X, PNL_X, PNL_Y0, PNL_Y1, -PNL_T, 0)
    for s_ in (-1, 1):
        for sx in SPK_X:
            x = s_ * sx
            for k in range(-3, 4):
                yc = SPK_Y + k * 3.6
                half = math.sqrt(max(0.0, (SPK_CONE / 2 - 0.5) ** 2 - (k * 3.6) ** 2))
                if half > 2: cut(b, rect(x - half, x + half, yc - 0.9, yc + 0.9, -PNL_T - 1, 1))
            for e in (-1, 1): u(b, zcyl(PIN_D, -0.01, PIN_L, x + e * SPK_EAR, SPK_Y))
    cut(b, rect(-WIN_W / 2, WIN_W / 2, DB_Y - WIN_H / 2, DB_Y + WIN_H / 2, -PNL_T - 1, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * DB_HX, DB_Y + sy * DB_HY
            u(b, zcyl(DSO_D, -0.01, DPCB_FRONT, x, y))
            u(b, zcyl(3.0, DPCB_FRONT - 0.01, DPCB_FRONT + 1.6 + 0.8, x, y))
    for x, y in PNL_SCREWS: cut(b, cyl((x, y, -PNL_T - 1), (x, y, 1), WOOD6))
    return b

def panel_halves():
    full = front_panel()
    L = tbm.copy(full); tbm.booleanOperation(L, rect(-PNL_X - 5, SPLIT, PNL_Y0 - 5, PNL_Y1 + 5, -10, 40), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    R = tbm.copy(full); tbm.booleanOperation(R, rect(SPLIT, PNL_X + 5, PNL_Y0 - 5, PNL_Y1 + 5, -10, 40), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    for y0, y1 in STRAP_Y:
        yc = (y0 + y1) / 2
        for half, x in ((L, SPLIT - JOIN_DX), (R, SPLIT + JOIN_DX)):
            u(half, zcyl(BOSS_D, -0.01, BOSS_H, x, yc))
            cut(half, zcyl(BOSS_PILOT, 0.5, BOSS_H + 1, x, yc))
    return L, R

def panel_joiner():
    """Flat plate across the split, behind the panel: 2 x #6 x 1/2" pan heads into the 2 bosses. Print x2, flat."""
    h = (STRAP_Y[0][1] - STRAP_Y[0][0]) / 2
    j = rect(-JOIN_DX - 8, JOIN_DX + 8, -h, h, 0, JOIN_T)
    for x in (-JOIN_DX, JOIN_DX): cut(j, zcyl(WOOD6, -1, JOIN_T + 1, x, 0))
    return j

def refs():
    box = cut(rect(-IN_W / 2 - 18, IN_W / 2 + 18, -18, IN_H + 18, 0, IN_D + 18), rect(-IN_W / 2, IN_W / 2, 0, IN_H, -1, IN_D))
    acr = rect(-ACRYLIC[0] / 2, ACRYLIC[0] / 2, 0.4, 0.4 + ACRYLIC[1], LIP + 0.2, LIP + 0.2 + 3.0)
    disp = rect(-DB_W / 2, DB_W / 2, DB_Y - DB_H / 2, DB_Y + DB_H / 2, DB_FRONT, DB_BACK)
    spk = None
    for s in (-1, 1):
        for sx in SPK_X:
            k = rect(s * sx - SPK_W / 2, s * sx + SPK_W / 2, SPK_Y - SPK_H / 2, SPK_Y + SPK_H / 2, PLATE_T, PLATE_T + SPK_D)
            for e in (-1, 1): cut(k, zcyl(2.4, PLATE_T - 1, PLATE_T + 3, s * sx + e * SPK_EAR, SPK_Y))
            spk = k if spk is None else u(spk, k)
    return box, acr, disp, spk

def build():
    app, des, root = new_doc()
    pl, pr = panel_halves()                           # 2026-12-03: replaces the 2 grilles + acrylic + display holder
    box, acr, disp, spk = refs()
    disp = rect(-DB_W / 2, DB_W / 2, DB_Y - DB_H / 2, DB_Y + DB_H / 2, DSO_GAP, DSO_GAP + DB_T)
    spk = None
    for s_ in (-1, 1):
        for sx in SPK_X:
            k = rect(s_ * sx - SPK_W / 2, s_ * sx + SPK_W / 2, SPK_Y - SPK_H / 2, SPK_Y + SPK_H / 2, 0, SPK_D)
            for e in (-1, 1): cut(k, zcyl(2.4, -1, 3, s_ * sx + e * SPK_EAR, SPK_Y))
            spk = k if spk is None else u(spk, k)
    acr = rect(-1, 1, -1, 1, 300, 302)               # no acrylic any more (dummy far away)
    parts = {"backbox_panel_left": pl, "backbox_panel_right": pr, "backbox_panel_joiner": panel_joiner()}
    refs_ = {"Backbox (ref)": box, "Acrylic window (ref)": acr, "Display (ref)": disp, "Speakers (ref)": spk}
    for n, b in refs_.items(): show(root, b, n).opacity = 0.5 if n.startswith("Backbox") else 1.0
    UP = adsk.core.Matrix3D.create(); UP.setToRotation(math.pi / 2, V(1, 0, 0), P(0, 0, 0))    # holder: foot (y 0..3) -> z 0..3, on the bed
    for n, b in parts.items():
        show(root, b, n)
        export(des, b, n + ".stl", None)
        print(n, size(b), "lumps", b.lumps.count)
    names = list(parts.items()) + list(refs_.items())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            c = tbm.copy(names[i][1]); tbm.booleanOperation(c, names[j][1], adsk.fusion.BooleanTypes.IntersectionBooleanType)
            v = sum(l.volume for l in c.lumps) * 1000 if c.lumps.count else 0.0
            if v > 0.05: print("OVERLAP %s x %s: %.1f mm3" % (names[i][0], names[j][0], v))
    print("acrylic window %.1f x %.1f" % ACRYLIC)
    app.activeViewport.fit()

build()
