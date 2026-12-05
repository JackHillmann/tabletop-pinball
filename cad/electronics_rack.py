# Electronics mounting plates for the cabinet floor (wiring plan zones DRIVERS and BRAIN). Run inside Fusion 360:
#   exec(open(r"C:\source\pinball\cad\electronics_rack.py").read())
#
# Board sizes are the user's caliper numbers (NOTES.md 'M4 MEASUREMENTS', 2026-10-28).
# * driver_rack: the 10 MOSFET boards (XY-MOS D4184, 34 x 17, 2 x 2.4 holes at the J1 end, 13 apart, 1.6 in from the
#   end) in 2 columns of 5. J1 ends face the middle, so the 10 signal wires run down one centre channel and the blue
#   screw terminals face out to the 24V / coil wiring on both sides. Each board: 2 x M2 x 8 self-tappers into 1.6 pilots
#   in 5 mm standoffs at the J1 end; the board's middle (under the SMD MOSFETs: no pins there) rests on a rail of the
#   same height. A ring at one end holds the 4700 uF capacitor upright (18.1 x 30.4) with a zip tie.
# * brain_plate: ESP32 on its 38-pin screw-terminal breakout (77.7 x 63.2, 4 x 3.1 holes at 71.5 x 57.5) on 4 M3
#   heat-set inserts in 6 mm standoffs (M3 x 6). The boards without usable holes (MCP23017, 2 x DFPlayer, AMS1117 3.3V)
#   sit between low corner locators with a dab of hot glue. The DFPlayers' microSD edges face out.
# * The TOBSUN buck converter screws straight to the floor through its own ears (2 x #6 x 1/2", 57.3 apart): no part.
# Both plates: 4 x #6 x 1/2" pan heads into the floor. Print flat as modelled (bottom on the bed), PLA or PETG, no
# supports.
exec(open(r"C:\source\pinball\cad\pf_common.py", encoding="utf-8").read())

PLATE_T = 3.0
CORNER_HOLE_IN = 5.0                 # #6 holes this far in from each corner

# ---------------- driver rack ----------------
MOS_L, MOS_W = 34.0, 17.0
MOS_HOLE_IN, MOS_HOLE_SP, MOS_HOLE_D = 1.6, 13.0, 2.4
STANDOFF = 5.0                       # PCB bottom height above the plate: clears J1's through-hole pins
M2_PILOT, M2_BOSS = 1.6, 4.6
CHANNEL = 16.0                       # gap between the two columns' J1 ends (signal wires)
ROW_P, ROWS = 22.0, 5                # 17 board + 5 between rows
RAIL_AT = (14.0, 19.0)               # rail under the board's middle, mm from the J1 end
CAP_D, CAP_RING_T, CAP_RING_H = 18.1 + 0.6, 2.0, 10.0
MARGIN = 5.0
ROW0 = 13.0                          # first row starts past the #6 pan heads at the corners (head r 4.75 at y 5)

def mos_boards():
    """(x of the J1 end, side, y centre) for each board: side -1 = left column (terminals toward -x)."""
    out = []
    for k in range(ROWS):
        yc = ROW0 + MOS_W / 2 + k * ROW_P
        for s in (-1, 1): out.append((s * CHANNEL / 2, s, yc))
    return out

def make_driver_rack():
    xw = CHANNEL / 2 + MOS_L + MARGIN
    y_top = ROW0 + MOS_W + (ROWS - 1) * ROW_P + MARGIN
    cap_y = y_top + CAP_D / 2 + CAP_RING_T + 1.0
    y_end = cap_y + CAP_D / 2 + CAP_RING_T + MARGIN
    plate = rect(-xw, xw, 0, y_end, 0, PLATE_T)
    for x0, s, yc in mos_boards():
        hx = x0 + s * MOS_HOLE_IN
        for e in (-1, 1):
            u(plate, zcyl(M2_BOSS, PLATE_T - 0.01, PLATE_T + STANDOFF, hx, yc + e * MOS_HOLE_SP / 2))
        r0, r1 = sorted((x0 + s * RAIL_AT[0], x0 + s * RAIL_AT[1]))
        u(plate, rect(r0, r1, yc - MOS_W / 2 + 1.5, yc + MOS_W / 2 - 1.5, PLATE_T - 0.01, PLATE_T + STANDOFF))
    # capacitor ring in the middle, past the last row, with a zip-tie slot through its foot
    u(plate, ring(CAP_D + 2 * CAP_RING_T, CAP_D, PLATE_T - 0.01, PLATE_T + CAP_RING_H, 0, cap_y))
    for x0, s, yc in mos_boards():
        hx = x0 + s * MOS_HOLE_IN
        for e in (-1, 1): cut(plate, zcyl(M2_PILOT, 1.0, PLATE_T + STANDOFF + 1, hx, yc + e * MOS_HOLE_SP / 2))
    cut(plate, rect(-CAP_D / 2 - CAP_RING_T - 1, CAP_D / 2 + CAP_RING_T + 1, cap_y - 2, cap_y + 2, PLATE_T + 3, PLATE_T + 6))   # zip-tie slot through the ring
    for i in range(3):                                                    # zip-tie slots down the signal channel
        y = ROW0 + MOS_W / 2 + (i * 2) * ROW_P
        cut(plate, rect(-1.75, 1.75, y - 4, y + 4, -1, PLATE_T + 1))
    for x in (-xw + CORNER_HOLE_IN, xw - CORNER_HOLE_IN):
        for y in (CORNER_HOLE_IN, y_end - CORNER_HOLE_IN): cut(plate, zcyl(WOOD6, -1, PLATE_T + 1, x, y))
    return plate

def mos_ref():
    b = None
    for x0, s, yc in mos_boards():
        x1 = x0 + s * MOS_L
        bd = rect(min(x0, x1), max(x0, x1), yc - MOS_W / 2, yc + MOS_W / 2, PLATE_T + STANDOFF, PLATE_T + STANDOFF + 1.6)
        hx = x0 + s * MOS_HOLE_IN
        for e in (-1, 1): cut(bd, zcyl(MOS_HOLE_D, PLATE_T, PLATE_T + STANDOFF + 3, hx, yc + e * MOS_HOLE_SP / 2))
        b = bd if b is None else u(b, bd)
    return b

# ---------------- brain plate ----------------
ESP_L, ESP_W, ESP_HX, ESP_HY = 77.7, 63.2, 71.5 / 2, 57.5 / 2
ESP_STANDOFF, ESP_BOSS = 6.0, 7.5
SMALL = {                         # name: (length x, width y, centre x, centre y)
    "mcp23017": (38.3, 23.2, -38.0, 25.0),
    "dfplayer_1": (21.2, 20.4, 8.0, 25.0),
    "dfplayer_2": (21.2, 20.4, 36.0, 25.0),
    "ams1117": (12.7, 8.5, 54.0, 50.0),
}
LOC_H, LOC_T, LOC_L, LOC_CLR = 3.0, 1.6, 5.0, 0.3
BRAIN_W, BRAIN_H = 130.0, 150.0
ESP_C = (0.0, 105.0)

def corner_locators(L, W, cx, cy):
    b = None
    hx, hy = L / 2 + LOC_CLR, W / 2 + LOC_CLR
    for sx in (-1, 1):
        for sy in (-1, 1):
            x_out, y_out = cx + sx * (hx + LOC_T), cy + sy * (hy + LOC_T)
            a = rect(*sorted((x_out, cx + sx * (hx - LOC_L))), *sorted((cy + sy * hy, y_out)), PLATE_T - 0.01, PLATE_T + LOC_H)
            u(a, rect(*sorted((cx + sx * hx, x_out)), *sorted((y_out, cy + sy * (hy - LOC_L))), PLATE_T - 0.01, PLATE_T + LOC_H))
            b = a if b is None else u(b, a)
    return b

def make_brain_plate():
    plate = rect(-BRAIN_W / 2, BRAIN_W / 2, 0, BRAIN_H, 0, PLATE_T)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = ESP_C[0] + sx * ESP_HX, ESP_C[1] + sy * ESP_HY
            u(plate, zcyl(ESP_BOSS, PLATE_T - 0.01, PLATE_T + ESP_STANDOFF, x, y))
            cut(plate, zcyl(INSERT_HOLE_D, 1.0, PLATE_T + ESP_STANDOFF + 1, x, y))
    for L, W, cx, cy in SMALL.values(): u(plate, corner_locators(L, W, cx, cy))
    for x in (-BRAIN_W / 2 + CORNER_HOLE_IN, BRAIN_W / 2 - CORNER_HOLE_IN):
        for y in (CORNER_HOLE_IN, BRAIN_H - CORNER_HOLE_IN): cut(plate, zcyl(WOOD6, -1, PLATE_T + 1, x, y))
    return plate

def brain_ref():
    b = rect(ESP_C[0] - ESP_L / 2, ESP_C[0] + ESP_L / 2, ESP_C[1] - ESP_W / 2, ESP_C[1] + ESP_W / 2, PLATE_T + ESP_STANDOFF, PLATE_T + ESP_STANDOFF + 1.6)
    for sx in (-1, 1):
        for sy in (-1, 1): cut(b, zcyl(3.1, 0, 20, ESP_C[0] + sx * ESP_HX, ESP_C[1] + sy * ESP_HY))
    for L, W, cx, cy in SMALL.values(): u(b, rect(cx - L / 2, cx + L / 2, cy - W / 2, cy + W / 2, PLATE_T, PLATE_T + 1.6))
    return b

INSERT_HOLE_D = 4.0

def build():
    app, des, root = new_doc()
    dr, br = make_driver_rack(), make_brain_plate()
    show(root, dr, "driver_rack"); export(des, dr, "driver_rack.stl"); print("driver_rack", size(dr), "lumps", dr.lumps.count)
    m = adsk.core.Matrix3D.create(); m.translation = adsk.core.Vector3D.create(MM(160), 0, 0)
    br_show = tbm.copy(br); tbm.transform(br_show, m)
    show(root, br_show, "brain_plate"); export(des, br, "brain_plate.stl"); print("brain_plate", size(br), "lumps", br.lumps.count)
    for nm, part, ref in (("driver", dr, mos_ref()), ("brain", br, brain_ref())):
        a = tbm.copy(part); tbm.booleanOperation(a, ref, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        print(nm, "plate x boards overlap mm3: %.2f" % (a.volume * 1000 if a else 0))
    app.activeViewport.fit()

build()
