# C and Y standup targets with leaf switches (2026-10-31). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\targets.py").read())
#
# Why it looks like this: both targets stand against the LEFT side wall, right over the left F rail, so (unlike the
# slings) nothing can hang under the board. Each leaf switch (measured M2, same Marco switch as the slings) LIES on the
# playfield behind its face: blades vertical, running along the wall (-y from the stack), long blade toward the ball.
#   * FACE: a 27 x 21 mm plate on an ARM that pivots on a vertical M3 x 16 (through a printed sleeve, into an M3
#     heat-set insert in a boss). A hit swings the face back; a NUB on its back pushes the long blade near the switch's
#     contacts. A hard STOP column catches the face's far end first, so the ball's hit goes into the housing and its
#     screws, never into the switch blades. The long blade's own spring (pre-pressed 0.3 mm) holds the arm against a
#     forward-stop POST at rest, so the face can't rattle.
#   * SWITCH: sits in a pocket (back wall, blade-end wall, 2 posts at the tab end) and a CLAMP screws down over it with
#     2 x #6 x 3/4" pan heads into the board; a 45 deg rib on the clamp pushes the stack back against the back wall, so
#     the blade's position doesn't depend on the pocket's clearance. The SIDE tab (mechanical only) must point UP, into
#     the clamp's window; if it points down on your switch, snip it off.
#   * WIRES: soldered on the 2 back tabs, straight down a 1/4" hole drilled at 45 deg (holes.py; the leapfrog jig has an
#     angled guide). It comes out under the board at x ~24, past the rail.
#   * Y's stack is ABOVE its face, so Y's nub is at the face's LOWER end (31 mm from the blade root, right at the
#     contacts: the face moves the contacts 1:1). C's stack is above C's face too; C's nub is at C's UPPER end.
#   * The housing (one part, 205 mm long) is held by 4 x #4 x 1/2" flat heads down through its 3 mm base.
# The ramp-made IR lead comes down from the ramp's cup arm into the 45 deg hole at the housing's front end.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())
exec(open(r"C:\source\pinball\cad\geom_rules.py", encoding="utf-8").read())

# leaf switch, measured 2026-10-29 (slingshot.py has the same numbers)
LF_A, LF_STACK_T, LF_STACK_H, LF_STACK_L, LF_BLADE_W = 68.5, 8.9, 9.4, 18.8, 6.3
LF_LONG_T, LF_SHORT_T, LF_SHORT, LF_CONTACT_W, LF_GAP, LF_TAB_OUT = 1.7, 4.8, 34.2, 49.5, 1.0, 9.7
LF_HOLE_W = (4.5, 13.5)
LF_SIDE_TAB_W = 14.4                  # back end -> side tab middle (sticks out 7.4 across the blade width)

TG = LAY["targets"]
BASE_T = 3.0                          # housing base on the board (countersunk #4 flat heads)
XB = 1.0                              # back wall (board edge at x = 0)
X_T0 = XB + LF_STACK_T                # stack face on the long-blade side
XL = X_T0 - LF_LONG_T                 # long blade plane at rest (free)
XS = X_T0 - LF_SHORT_T                # short blade plane
Z0 = BASE_T                           # stack bottom
ZB0 = Z0 + (LF_STACK_H - LF_BLADE_W) / 2; ZB1 = ZB0 + LF_BLADE_W    # blade band
POCKET = 0.7                          # stack pocket clearance at EACH end in y (1.4 total; 11-03: 0.4 bound on the print)
POCKET_X = 1.2                        # gap from the stack front to the clamp columns: the eyelet heads stick out ~0.5 on BOTH faces
                                      # (11-03 print bound on them); the clamp rib pushes the stack back to XB, so x is set by the back wall
FACE_X0, FACE_X1 = TG["x_face"] - 3.0, TG["x_face"]
FACE_Z = (1.0, 22.0)
FACE_HW = TG["width"] / 2
ARM_Z = (16.0, 22.0)            # arm top = face top: the face prints upside down, flat
ARM_W = 4.5
PRELOAD = 0.3                         # nub presses the long blade in this much at rest
ROOT_RATIO = 1.0                      # (checked below) contact deflection / nub deflection
SLEEVE_OD, SLEEVE_H = 5.5, ARM_Z[1] - ARM_Z[0] + 0.3
FRONT_POST_T = 3.0
OVERTRAVEL = {"Y": 0.5, "C": 0.9}    # mm at the nub past contact closure (Y: 0.5 so its stop column clears the long blade)
# RETURN SPRING (2026-11-03: the leaf blade alone could not push the face back; the switch stayed closed). One compression
# spring per face from the Dianrui K-P-051-300 kit, the 15 mm row (0.3x4, 0.4x5 or 0.5x6 mm: swap to tune), lying along x
# ABOVE the blades: from a seat post at the cabinet wall (x 0..2.5) to the face's back (x 13). Both seats have a diamond
# pin (2.9 across: fits the 0.3x4 spring's 3.4 ID; prints without support) that keeps the spring in place.
SPR_Z = 17.0                          # spring axis height (blades top out at 10.85; OD 6 -> 14..20)
SPR_SEAT_X = 2.5                      # seat post face
SPR_PIN_L, SPR_PIN_D = 2.5, 2.9
SPR_Y = {"Y": 370.0, "C": 427.5}      # Y: face centre; C: between the stop column (ends 423) and the arm (432.5)
def diamond_pin(x0, x1, y, z, d=SPR_PIN_D):
    r2 = math.sqrt(0.5); a = d * r2
    return xf(rect(x0, x1, -a / 2, a / 2, -a / 2, a / 2), mat((0, y, z), (1, 0, 0), (0, r2, r2), (0, -r2, r2)))

def tgt(ch):
    """Per-target layout: face centre, switch back end (yb), blades run -y from the stack; pivot; nub y; far end."""
    cy = TG[ch]["y"]
    if ch == "Y":
        return dict(ch=ch, cy=cy, yb=408.0, pivot=(8.5, 334.0), near=cy - FACE_HW, far=cy + FACE_HW, nub=cy - FACE_HW + 2.0, stop=(cy + FACE_HW - 4.0, cy + FACE_HW))
    return dict(ch=ch, cy=cy, yb=488.8, pivot=(7.25, 505.0), near=cy + FACE_HW, far=cy - FACE_HW, nub=cy + FACE_HW - 2.0, stop=(418.0, 423.0))

def theta_needed(t):
    """Arm rotation (rad) that closes the contacts, and the one we allow at the stop."""
    root = t["yb"] - LF_STACK_L
    a = abs(root - t["nub"]); xc = LF_CONTACT_W - LF_STACK_L
    ratio = (3 * xc - a) / (2 * a) if xc >= a else xc * xc * (3 * a - xc) / (2 * a ** 3)
    r_nub = abs(t["nub"] - t["pivot"][1])
    close = (LF_GAP / ratio - PRELOAD) / r_nub
    return close, ratio, r_nub, a

def stop_x(t, th_max):
    r = max(abs(b - t["pivot"][1]) for b in t["stop"])     # outermost edge of the stop: the angled face touches there first
    return FACE_X0 - th_max * r

# ---------------- reference switch ----------------
def switch_ref(t, push=0.0):
    yb = t["yb"]
    s = rect(XB, X_T0, yb - LF_STACK_L, yb, Z0, Z0 + LF_STACK_H)
    u(s, rect(XL - 0.15 - push, XL + 0.15 - push, yb - LF_A, yb - LF_STACK_L + 0.1, ZB0, ZB1))
    u(s, rect(XS - 0.15, XS + 0.15, yb - LF_STACK_L - LF_SHORT, yb - LF_STACK_L + 0.1, ZB0, ZB1))
    for xx in (XL, XS): u(s, rect(xx - 0.15, xx + 0.15, yb - 0.01, yb + LF_TAB_OUT, Z0 + 3.2, Z0 + 6.2))
    return s

# ---------------- face + arm ----------------
def face(t, th_rest_nub=True):
    px, py = t["pivot"]; sgn = 1 if t["near"] > py else -1          # +1: face is above the pivot (Y)
    f = rect(FACE_X0, FACE_X1, t["cy"] - FACE_HW, t["cy"] + FACE_HW, FACE_Z[0], FACE_Z[1])
    # arm: pivot ring -> along y -> bridge into the face back at its near end
    y_end = t["near"] + sgn * 6.0
    u(f, rect(px - ARM_W / 2, px + ARM_W / 2, min(py, y_end), max(py, y_end), ARM_Z[0], ARM_Z[1]))
    u(f, zcyl(9.0, ARM_Z[0], ARM_Z[1], px, py))
    u(f, rect(px - ARM_W / 2, FACE_X0 + 0.01, min(t["near"], y_end), max(t["near"], y_end), ARM_Z[0], ARM_Z[1]))
    # nub on the face back at blade height, reaching PRELOAD past the free blade
    # its top slopes 45 deg (it faces down when the face prints upside down); the tip is 1.5 mm tall
    nub = rect(XL - PRELOAD, FACE_X0 + 0.01, t["nub"] - 2.0, t["nub"] + 2.0, ZB0 + 0.45, 15.0)   # top = one 45 deg slope to the face (no flat ledge to overhang)
    r2 = math.sqrt(0.5)
    # top: 45 deg (faces down when the face prints upside down), tip top at ZB0 + 4.45
    cut(nub, xf(rect(-30, 30, -10, 10, 0, 20), mat((XL - PRELOAD, t["nub"], ZB0 + 4.45), (r2, 0, r2), (0, 1, 0), (-r2, 0, r2))))
    # underneath: 45 deg lead-in 1.0 mm (2026-11-03): the face goes on LAST, straight down; this ramp meets the long
    # blade's top edge and pushes it in, so the nub ends up behind the blade without anyone holding the blade
    cut(nub, xf(rect(-30, 30, -10, 10, -20, 0), mat((XL - PRELOAD, t["nub"], ZB0 + 1.45), (r2, 0, -r2), (0, 1, 0), (r2, 0, r2))))
    u(f, nub)
    u(f, diamond_pin(FACE_X0 - SPR_PIN_L, FACE_X0 + 0.5, SPR_Y[t["ch"]], SPR_Z))      # return-spring seat
    cut(f, zcyl(SLEEVE_OD + 0.4, ARM_Z[0] - 1, ARM_Z[1] + 1, px, py))
    return f

def sleeve():
    s = u(zcyl(SLEEVE_OD, 0, SLEEVE_H), zcyl(9.0, SLEEVE_H, SLEEVE_H + 1.2))
    return cut(s, zcyl(3.4, -1, SLEEVE_H + 2))

# ---------------- clamp ----------------
CLAMP_T = 2.0
def clamp_local():
    """Clamp in the switch frame: y = 0 at the stack's back end, stack along -y. Same part for C and Y."""
    y0, y1 = -LF_STACK_L - POCKET, 0.0
    c = rect(XB, 16.7, y0, y1, Z0 + LF_STACK_H, Z0 + LF_STACK_H + CLAMP_T)
    # 45 deg rib along the stack's top front edge: its slope runs from (X_T0 - 0.1, top) to (X_T0 + POCKET, top - 0.5),
    # so a stack sitting forward in its pocket is pushed back to X_T0 (against the back wall) as the clamp screws down
    top = Z0 + LF_STACK_H
    d = POCKET_X + 0.1
    rib = rect(X_T0 - 0.1, X_T0 + POCKET_X, y0 + 1, y1 - 1, top - d, top + 0.01)
    r2 = math.sqrt(0.5)
    half = xf(rect(-20, 20, y0 - 1, y1 + 1, -20, 0), mat((X_T0 - 0.1 + d / 2, 0, top - d / 2), (r2, 0, -r2), (0, 1, 0), (r2, 0, r2)))
    cut(rib, half)
    u(c, rib)
    cut(c, rect(XB + 0.5, X_T0 - 1.0, -LF_SIDE_TAB_W - 3.5, -LF_SIDE_TAB_W + 3.5, Z0, Z0 + 20))     # side tab window
    for dy in (-LF_STACK_L + 4.0, -4.0): cut(c, zcyl(WOOD6, 0, 30, 14.0, dy))
    return c

def clamp_at(t): return move(clamp_local(), 0, t["yb"])

# ---------------- housing ----------------
Y0, Y1 = 314.0, 519.0
def housing(stops):
    h = rect(0, 12.0, Y0, Y1, 0, BASE_T)
    u(h, rect(0, 15.0, Y0, 326.0, 0, BASE_T))                                       # wider at the front screw
    for ch in ("Y", "C"):
        t = tgt(ch); yb = t["yb"]; ys = yb - LF_STACK_L
        top = Z0 + LF_STACK_H
        u(h, rect(0, XB, ys - POCKET - 1.5, yb + 2.0, 0, top))                      # back wall
        # (no front wall since 11-03: the clamp columns + the clamp rib hold the stack; a wall here bound on the eyelets)
        bw = rect(0, 11.8, ys - POCKET - 1.5, ys - POCKET, 0, top)                   # blade-end wall + blade slot
        cut(bw, rect(XS - 1.2, XL + 1.2, ys - 5, ys + 1, ZB0 - 1.0, top + 1))           # slot OPEN TO THE TOP (switch drops in)
        u(h, bw)
        u(h, rect(XB, XB + 2.5, yb + 0.4, yb + 1.9, 0, top), rect(XL + 0.8, X_T0 + POCKET_X, yb + 0.4, yb + 1.9, 0, top))   # tab-end posts
        for yy in (ys + 4.0, yb - 4.0):                                              # clamp columns
            u(h, rect(X_T0 + POCKET_X, 16.7, yy - 3.5, yy + 3.5, 0, top))
            cut(h, zcyl(WOOD6, -1, top + 1, 14.0, yy))
        for w in LF_HOLE_W:                                                          # eyelet heads: relief through the back wall
            cut(h, rect(-1, XB + 0.01, yb - w - 3.5, yb - w + 3.5, Z0 + 0.8, top + 1))
        # pivot boss + M3 insert from the top (M3 x 16 through the sleeve: 11.7 mm of thread below the sleeve)
        px, py = t["pivot"]
        u(h, zcyl(9.0, 0, ARM_Z[0] - 0.2, px, py))
        cut(h, zcyl(4.0, ARM_Z[0] - 0.2 - 12.5, ARM_Z[0], px, py))
        # forward-stop post just in front of the arm, between pivot and face
        sgn = 1 if t["near"] > py else -1
        pyy = py + sgn * (9.0 if ch == "Y" else 55.0)
        u(h, rect(px + ARM_W / 2, px + ARM_W / 2 + FRONT_POST_T, pyy - 2.5, pyy + 2.5, 0, ARM_Z[1]))
        # STOP (2026-11-03): nothing may sit OVER the blades in plan, or the switch can't drop in (the 11-02 stop-box roof
        # did exactly that). The face's far end hits a column (x sx-1.6..sx, in front of the long blade) that is braced
        # IN THE LAYER PLANE, so the hit never bends a wall across its layers:
        #   Y: the column runs past the face's far end into a buttress (x sx-1.6..15) joined to Y's blade-end wall.
        #   C: the stop is past the long blade's tip, so it is a solid block from the stop face back to x 0 (it bears on
        #      the cabinet side wall: the hit is pure compression); a short column carries on over the blade tip.
        sx = stops[ch]; zt = FACE_Z[1] - 1.0
        b0, b1 = t["stop"]
        if ch == "Y":
            # Y: the column (x 9.0..sx, 0.65 clear of the long blade) runs past the face's far end into a buttress
            # (x 9..15) joined to Y's blade-end wall. Y's overtravel is 0.5 (not 0.9) so the column clears the blade.
            bwall = ys - POCKET - 1.5
            u(h, rect(XL + 0.8, sx, b0, t["far"] + 1.0, 0, zt), rect(XL + 0.8, 15.0, t["far"] + 1.0, bwall + 0.5, 0, zt))
        else:
            tip = t["yb"] - LF_A
            u(h, rect(0, sx, b0, tip - 0.8, 0, zt), rect(sx - 1.6, sx, tip - 0.8, b1, 0, zt))
            # the face's far end (beyond the stop, further from the pivot) swings deeper than sx: clear the base there
            cut(h, rect(sx - 1.0, 13.0, t["far"] - 1.0, b0 - 0.05, -1, BASE_T + 0.01))
        # return-spring seat post against the cabinet wall (behind the blades in plan: x < 3.9) + its pin
        sy = SPR_Y[ch]
        u(h, rect(0, SPR_SEAT_X, sy - 3.5, sy + 3.5, 0, SPR_Z + 3.5), diamond_pin(SPR_SEAT_X - 0.5, SPR_SEAT_X + 1.0, sy, SPR_Z))   # 1.0 long: the spring (on the face pin) is squeezed to ~9 mm and let go onto it; tip x 3.5 clears the short blade (4.95)
        # the base stops short of the face's swing (its 1 mm-high bottom edge would hit the base's edge first)
        cut(h, rect(sx, 13.0, t["cy"] - FACE_HW - 1.0, t["cy"] + FACE_HW + 1.0, -1, BASE_T + 0.01))
    # 2026-11-03 BRIDGE WALLS: a 45 deg wire hole cuts almost the whole 12 x 3 base (only ~1.3 mm left at the cabinet
    # side), and there were gaps with nothing tall beside the Y hole (Y back wall ends 410, C stop block starts 418) and
    # the C hole (C back wall ends 490.8, pivot boss starts 500.5): the printed housing bent there. A 2.5 x 12.4 wall
    # along the cabinet side joins them (x < 2.5: clear of the switch tabs at x >= 4.95; clamps end 1 mm before it).
    top = Z0 + LF_STACK_H
    u(h, rect(0, 2.5, 409.0, 418.5, 0, top))                                          # Y back wall -> C stop block
    u(h, rect(0, 2.5, 490.0, 510.0, 0, top), rect(0, 3.5, 500.0, 510.0, 0, top))      # C back wall -> C pivot boss
    # wire holes (45 deg) and #4 countersinks
    for (c, d2, _) in TGT_WIRE_HOLES:
        r = math.sqrt(0.5); ax = (d2[0] * r, d2[1] * r, -r)
        # 11-03: the first point's z was -ax*-30 = -21 (both ends under the board: the hole never cut the base). Fixed;
        # the cut is limited to the base so it can't notch the walls above it
        hole = cyl((c[0] - ax[0] * 30, c[1] - ax[1] * 30, -ax[2] * 30), (c[0] + ax[0] * 30, c[1] + ax[1] * 30, ax[2] * 30), TGT_WIRE_D + 0.5)
        tbm.booleanOperation(hole, rect(-60, 80, c[1] - 60, c[1] + 60, -40, BASE_T + 0.01), adsk.fusion.BooleanTypes.IntersectionBooleanType)
        cut(h, hole)
    for x, y in TGT_HOUSING_SCREWS:
        cut(h, zcyl(3.2, -1, BASE_T + 1, x, y), zcyl(3.2, BASE_T - 1.75, BASE_T + 0.01, x, y, d1=6.2))
    return h

def build():
    app, des, root = new_doc()
    info = {}; stops = {}
    for ch in ("Y", "C"):
        t = tgt(ch)
        close, ratio, r_nub, a = theta_needed(t)
        th_max = close + OVERTRAVEL[ch] / r_nub         # overtravel at the nub past "closed"
        stops[ch] = stop_x(t, th_max)
        info[ch] = (t, close, th_max)
        r_far = abs(t["far"] - t["pivot"][1]); r_c = abs(t["cy"] - t["pivot"][1])
        print("%s: nub %.1f from the blade root (contact deflection / nub = %.2f), %.0f from the pivot; closes at %.1f mm of face travel (centre), "
              "stops at %.1f (centre) / %.1f (far end); stop column face at x %.2f" % (ch, a, ratio, r_nub, close * r_c, th_max * r_c, th_max * r_far, stops[ch]))
    H = housing(stops)
    show(root, rect(0, 60, 300, 530, -PLY_T, 0), "Playfield strip (ref)", False)
    show(root, H, "target_housing")
    parts = {"target_housing": (H, None), "target_clamp": (clamp_local(), FLIP), "target_sleeve": (sleeve(), FLIP)}
    for ch in ("Y", "C"):
        t, close, th_max = info[ch]
        F = face(t); parts["target_face_" + ch] = (F, FLIP)
        show(root, F, "Face " + ch)
        Cl = clamp_at(t); show(root, Cl, "Clamp " + ch)
        Sw = switch_ref(t); show(root, Sw, "Switch " + ch + " (ref)")
        # checks
        def vol(a, b):
            x = tbm.copy(a); tbm.booleanOperation(x, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
            return x.volume * 1000 if x else 0.0
        stack = rect(XB, X_T0, t["yb"] - LF_STACK_L, t["yb"], Z0, Z0 + LF_STACK_H)
        print("  %s checks (mm3): switch x housing %.2f | stack x clamp %.2f (rib press, expect > 0) | face x housing %.2f | face x switch %.2f (nub preload, expect small)"
              % (ch, vol(Sw, H), vol(stack, Cl), vol(F, H), vol(F, Sw)))
        px, py = t["pivot"]
        sgn = 1 if t["near"] > py else -1                  # +theta about z moves a point above the pivot toward -x
        Fp = rotz(F, sgn * math.degrees(th_max), (px, py))
        print("  %s fired to the stop: face x housing %.2f (expect ~0: just touching the stop), face x clamps %.2f" % (ch, vol(Fp, H), vol(Fp, Cl)))
        # ASSEMBLY ORDER (2026-11-03: the 11-02 housing could not take its switches). Each part is lowered straight down
        # onto what is already there, from 30 mm up to 0.3 mm above its place; every number must be 0.
        def drop(part, against):
            return max(vol(move(part, 0, 0, dz), against) for dz in (30, 20, 14, 10, 7, 5, 3, 2, 1, 0.3))
        stack_env = rect(XB, X_T0 + 0.5, t["yb"] - LF_STACK_L, t["yb"], Z0, Z0 + LF_STACK_H)   # stack + 0.5 eyelet heads in front
        u(stack_env, switch_ref(t))
        print("  %s ASSEMBLY drops (mm3, all must be 0): switch(+eyelets) into housing %.2f | clamp onto housing %.2f | face onto housing+clamp %.2f"
              % (ch, drop(stack_env, H), drop(Cl, H), drop(F, u(tbm.copy(H), tbm.copy(Cl)))))
        # return spring: installed tube (OD 6.2) seat to seat, at rest and with the face fired to the stop
        sy = SPR_Y[ch]
        spr = cut(cyl((SPR_SEAT_X, sy, SPR_Z), (FACE_X0, sy, SPR_Z), 6.2), cyl((SPR_SEAT_X - 1, sy, SPR_Z), (FACE_X0 + 1, sy, SPR_Z), 3.3))
        r_s = abs(sy - px if False else sy - t["pivot"][1])
        print("  %s spring: installed %.1f mm (free 15 -> preload %.1f), fired %.1f | spring x housing %.2f, x face %.2f, x switch %.2f, x clamp %.2f, x fired face %.2f"
              % (ch, FACE_X0 - SPR_SEAT_X, 15 - (FACE_X0 - SPR_SEAT_X), FACE_X0 - SPR_SEAT_X - th_max * r_s,
                 vol(spr, H), vol(spr, F), vol(spr, Sw), vol(spr, Cl), vol(spr, Fp)))
        # the face's nub meets the long blade only on its lead-in: above the blade's top edge nothing touches
        print("  %s face vs blade while lowering: dz 7 %.2f (expect 0), dz 3 %.2f (lead-in contact, expected > 0)"
              % (ch, vol(move(F, 0, 0, 7), Sw), vol(move(F, 0, 0, 3), Sw)))
    for n, (b, m) in parts.items():
        export(des, b, n + ".stl", m); print(n, size(b))
    app.activeViewport.fit()

build()
