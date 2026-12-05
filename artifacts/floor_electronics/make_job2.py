# Rebuilds job 2 (power hub + 24 V wiring) in index.html between the <!-- JOB 2 --> and <!-- JOB 3 --> markers:
#   1. a big close-up of the hub: every Wago port, its wire number and where that wire goes
#   2. a floor map (x mm from the left side's inside face, mm from the back panel's inside face; hub per
#      cad/power_hub.py) with the routes spread apart so they can be read
#   3. the cut table. Tapping a table row or any wire on either drawing highlights that wire and fades the rest.
import math, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, "index.html"); s = open(p, encoding="utf-8").read()
R, B = "var(--w-red)", "var(--w-black)"

# ---------------------------------------------------------------- 1. hub close-up
# port order (left to right) chosen so the link and the fuse lead are next-door and the plug wires sit on the right
WAGOS = [("GND B", "=", [(8, B, "capacitor −"), (9, B, "rack, left column"), (10, B, "rack, right column"), None, (12, B, None)]),
         ("GND A", "−", [(12, B, None), (13, B, "ESP32 GND"), (2, B, "supply −V"), (6, B, "converter IN−"), (16, B, "plug L pin 3")]),
         ("+24 V", "+", [(7, R, "capacitor +"), (14, R, "plug C pin 1"), (15, R, "plug L pin 5"), (5, R, "converter IN+"), (3, R, None)])]
cu = []
W0, WW, GAP, Y0 = 30, 190, 22, 250
port_x = {}
for k, (name, mark, ports) in enumerate(WAGOS):
    x0 = W0 + k * (WW + GAP)
    cu.append('<rect x="%d" y="%d" width="%d" height="70" rx="8" fill="var(--bg)" stroke="var(--fg)" stroke-width="1.5"/>' % (x0, Y0, WW))
    for j in range(5):
        cx = x0 + 19 + j * 38
        cu.append('<rect x="%d" y="%d" width="30" height="44" rx="4" fill="var(--w-orange)" stroke="var(--fg)" stroke-width="1"/>' % (cx - 15, Y0 + 12))
        port_x[(k, j)] = cx
        pt = ports[j]
        if pt is None:
            cu.append('<text x="%d" y="%d" text-anchor="middle" font-size="11" class="muted">spare</text>' % (cx, Y0 - 8)); continue
        n, c, dest = pt
        if dest is None: continue
        cu.append('<g data-w="%d"><path d="M%d,%d V%d" stroke="%s" stroke-width="6" fill="none"/>'
                  '<circle cx="%d" cy="%d" r="13" fill="var(--card)" stroke="%s" stroke-width="2.5"/><text x="%d" y="%d" text-anchor="middle" font-size="13" font-weight="600">%d</text>'
                  '<text transform="translate(%d,%d) rotate(-55)" font-size="13" class="lbl">%s</text></g>'
                  % (n, cx, Y0 + 12, Y0 - 50, c, cx, Y0 - 50, c, cx, Y0 - 45, n, cx + 4, Y0 - 70, dest))
    cu.append('<text x="%d" y="%d" text-anchor="middle" font-size="17" class="lbl">%s</text>' % (x0 + WW / 2, Y0 + 98, name))
# link 12: GND B port 5 <-> GND A port 1
a, b = port_x[(0, 4)], port_x[(1, 0)]
cu.append('<g data-w="12"><path d="M%d,%d V%d H%d V%d" stroke="%s" stroke-width="6" fill="none" stroke-linejoin="round"/>'
          '<circle cx="%d" cy="%d" r="13" fill="var(--card)" stroke="%s" stroke-width="2.5"/><text x="%d" y="%d" text-anchor="middle" font-size="13" font-weight="600">12</text></g>'
          % (a, Y0 + 12, Y0 - 22, b, Y0 + 12, B, (a + b) / 2, Y0 - 22, B, (a + b) / 2, Y0 - 17))
# fuse to the right of +24 V, lead 3 into +24 V port 5, lead 4 out to the inline splice
fx = W0 + 3 * (WW + GAP) - 4
cu.append('<rect x="%d" y="%d" width="78" height="70" rx="16" fill="#2a2d31" stroke="var(--fg)"/><text x="%d" y="%d" text-anchor="middle" font-size="14" style="fill:#fff">fuse</text>'
          '<text x="%d" y="%d" text-anchor="middle" font-size="11" style="fill:#fff">7.5 A</text>' % (fx, Y0, fx + 39, Y0 + 32, fx + 39, Y0 + 48))
p5 = port_x[(2, 4)]
cu.append('<g data-w="3"><path d="M%d,%d V%d H%d V%d" stroke="%s" stroke-width="6" fill="none" stroke-linejoin="round"/>'
          '<circle cx="%d" cy="%d" r="13" fill="var(--card)" stroke="%s" stroke-width="2.5"/><text x="%d" y="%d" text-anchor="middle" font-size="13" font-weight="600">3</text></g>'
          % (fx + 20, Y0, Y0 - 22, p5, Y0 + 12, R, (fx + 20 + p5) / 2, Y0 - 22, R, (fx + 20 + p5) / 2, Y0 - 17))
cu.append('<g data-w="4"><path d="M%d,%d V%d" stroke="%s" stroke-width="6" fill="none"/>'
          '<circle cx="%d" cy="%d" r="13" fill="var(--card)" stroke="%s" stroke-width="2.5"/><text x="%d" y="%d" text-anchor="middle" font-size="13" font-weight="600">4</text>'
          '<text transform="translate(%d,%d) rotate(-55)" font-size="13" class="lbl">to the inline splice</text></g>'
          % (fx + 58, Y0, Y0 - 50, R, fx + 58, Y0 - 50, R, fx + 58, Y0 - 45, fx + 62, Y0 - 70))
closeup = ('<svg viewBox="0 0 790 375" role="img" aria-label="Close-up of the power hub: the three Wagos and the fuse, each port numbered with where its wire goes">'
           '<text x="10" y="22" font-size="13" class="lbl">THE HUB, looking down. Wires leave toward the back of the cabinet (up the page).</text>'
           + "".join(cu) + '</svg>')

# ---------------------------------------------------------------- 2. floor map
wires = [  # n, colour, points, label point
    (1, R, [(382, 58), (382, 32), (266, 32), (266, 228)], (322, 32)),
    (2, B, [(330, 58), (330, 44), (274, 44), (274, 244), (131, 244), (131, 272)], (274, 150)),
    (4, R, [(218, 290), (270, 290), (270, 272)], (258, 290)),
    (5, R, [(196, 250), (196, 258), (171, 258), (171, 272)], None),
    (6, B, [(208, 250), (208, 253), (137, 253), (137, 272)], None),
    (7, R, [(208, 156), (177, 156), (177, 262), (154, 262), (154, 272)], (177, 210)),
    (8, B, [(220, 160), (220, 186), (86, 186), (86, 272)], (140, 186)),
    (9, B, [(92, 272), (92, 200), (158, 200), (158, 118), (167, 118)], (92, 236)),
    (10, B, [(104, 272), (104, 180), (266, 180), (266, 118), (261, 118)], (214, 180)),
    (12, B, [(109, 272), (109, 266), (120, 266), (120, 272)], None),
    (13, B, [(60, 172), (60, 256), (126, 256), (126, 272)], (60, 218)),
    (14, R, [(159, 272), (159, 266), (228, 266), (228, 327)], (228, 284)),
    (15, R, [(165, 272), (165, 263), (235, 263), (235, 314), (320, 314), (320, 327)], (288, 314)),
    (16, B, [(143, 272), (143, 260), (242, 260), (242, 322), (310, 322), (310, 327)], (242, 306)),
]
paths = []
for n, c, pts, lab in wires:
    d = "M" + " L".join("%g,%g" % q for q in pts)
    g = '<g data-w="%d"><path d="%s" stroke="%s" stroke-width="%s" fill="none" stroke-linejoin="round"/>' % (n, d, c, "1.6" if n == 13 else "2.6")
    if lab:
        g += ('<circle cx="%g" cy="%g" r="7.5" fill="var(--card)" stroke="%s" stroke-width="1.6"/>'
              '<text x="%g" y="%g" text-anchor="middle" font-size="9" font-weight="600">%d</text>' % (lab[0], lab[1], c, lab[0], lab[1] + 3.2, n))
    paths.append(g + "</g>")
hub = []
for x0, lab in ((82.4, "GND B"), (116.3, "GND A"), (150.2, "+24 V")):
    hub.append('<rect x="%g" y="272.4" width="29.5" height="18" rx="2" fill="var(--card)" stroke="var(--fg)" stroke-width=".8"/>'
               '<text x="%g" y="301" text-anchor="middle" font-size="6.5" font-weight="600">%s</text>' % (x0 + 0.4, x0 + 15.2, lab))
hub.append('<rect x="184" y="268" width="34" height="32" rx="6" fill="#2a2d31"/><text x="201" y="287" text-anchor="middle" font-size="7" style="fill:#fff">fuse</text>')
splice = ('<rect x="261" y="228" width="10" height="44" rx="2" fill="var(--card)" stroke="var(--fg)" stroke-width="1"/>'
          '<text x="276" y="283" font-size="7" font-weight="600">inline splice</text>')
racks = "".join('<rect x="%d" y="%d" width="40" height="18"/>' % (x, y) for x in (169, 219) for y in (20, 42, 64, 86, 108))
floormap = (
    '<svg viewBox="30 -30 395 380" role="img" aria-label="Floor map with the power hub and the route of every power wire, numbered">'
    '<text x="40" y="-14" class="lbl" font-size="10">FLOOR MAP, looking down. Back panel at the top.</text>'
    '<rect x="30" y="-6" width="392" height="6" class="wood"/><rect x="408" y="0" width="14" height="350" class="wood"/>'
    '<rect x="30" y="0" width="378" height="350" fill="var(--card)"/>'
    '<rect x="370" y="0" width="38" height="38" class="wood"/>'
    '<rect x="278" y="55" width="125" height="215" class="old"/><text x="340" y="170" text-anchor="middle" font-size="11" class="muted">power supply</text>'
    '<g font-size="7.5" font-weight="600"><text x="382" y="70" text-anchor="middle">+V</text><text x="330" y="70" text-anchor="middle">−V</text></g>'
    '<rect x="30" y="45" width="108" height="150" class="old"/><text x="85" y="110" text-anchor="middle" font-size="11" class="muted">brain plate</text>'
    '<text x="64" y="166" font-size="7" class="muted">ESP32 GND</text>'
    '<rect x="167" y="12" width="94" height="152" class="old"/><text x="214" y="9" text-anchor="middle" font-size="8" class="muted">driver rack</text>'
    '<g fill="none" stroke="var(--muted)" stroke-width=".8">' + racks + '</g>'
    '<circle cx="214" cy="146" r="9" fill="var(--line)" stroke="var(--fg)" stroke-width=".8"/><text x="214" y="149" text-anchor="middle" font-size="6.5">cap</text>'
    '<rect x="182" y="197" width="64" height="53" class="old"/><text x="214" y="222" text-anchor="middle" font-size="8.5" class="muted">5 V converter</text>'
    '<rect x="80" y="262" width="141" height="46" rx="3" class="new"/>' + "".join(hub) + splice +
    '<rect x="43" y="310" width="160" height="30" class="old"/><rect x="205" y="310" width="160" height="30" class="old"/>'
    '<g font-size="9" font-weight="600"><text x="85" y="338" text-anchor="middle">S1</text><text x="161" y="338" text-anchor="middle">S2</text>'
    '<text x="247" y="338" text-anchor="middle">C</text><text x="323" y="338" text-anchor="middle">L</text></g>'
    + "".join(paths) + '</svg>')


# ---------------------------------------------------------------- 2b. rack ground chain close-up (wires 9-11)
BK = "var(--w-black)"
rk = []
LX, RX, BW, BH, Y0R, PITCH = 150, 400, 150, 66, 70, 86
def board(x, y, outer_left):
    g = '<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="var(--card)" stroke="var(--fg)" stroke-width="1.2"/>' % (x, y, BW, BH)
    bx = x + 4 if outer_left else x + BW - 34
    sx = bx + 15
    for k, (yy, lab) in enumerate(((y + 4, "OUT"), (y + 35, "VIN"))):
        g += '<rect x="%d" y="%d" width="30" height="27" rx="3" fill="var(--w-blue)" opacity=".85"/>' % (bx, yy)
        tx = bx + 36 if outer_left else bx - 6
        anc = "start" if outer_left else "end"
        g += '<text x="%d" y="%d" font-size="10" text-anchor="%s" class="muted">%s+</text>' % (tx, yy + 10, anc, lab)
        g += '<text x="%d" y="%d" font-size="10" text-anchor="%s" %s>%s−</text>' % (tx, yy + 24, anc, 'font-weight="700"' if lab == "VIN" else 'class="muted"', lab)
        for j in range(2):
            g += '<circle cx="%d" cy="%d" r="5" fill="#fff" stroke="#123" stroke-width="1"/>' % (sx, yy + 7 + j * 13)
    return g, (sx, y + 35 + 20)
vin = {}
for col, x in (("L", LX), ("R", RX)):
    for i in range(5):
        y = Y0R + i * PITCH
        g, pt = board(x, y, col == "L"); rk.append(g); vin[(col, i)] = pt
        cx = x + BW / 2 + (20 if col == "L" else -20)
        rk.append('<text x="%d" y="%d" text-anchor="middle" font-size="12" class="muted">%s%d</text>' % (cx, y + BH / 2 + 4, col, i + 1))
rk.append('<rect x="300" y="%d" width="100" height="%d" fill="none" stroke="var(--line)" stroke-dasharray="4 4"/>' % (Y0R - 6, 4 * PITCH + BH + 12))
rk.append('<text x="350" y="%d" text-anchor="middle" font-size="10" class="muted">centre channel</text>' % (Y0R - 12))
capy = Y0R + 4 * PITCH + BH + 34
rk.append('<circle cx="350" cy="%d" r="20" fill="var(--plate)"/><text x="350" y="%d" text-anchor="middle" font-size="10" style="fill:#fff">cap</text>' % (capy, capy + 4))
def badge(n, x, y): return '<circle cx="%d" cy="%d" r="12" fill="var(--card)" stroke="%s" stroke-width="2.5"/><text x="%d" y="%d" text-anchor="middle" font-size="12" font-weight="700">%s</text>' % (x, y, BK, x, y + 4, n)
# jumpers (11) up each column, on the outer side
for col, off in (("L", -40), ("R", 40)):
    for i in range(4):
        a, b = vin[(col, i + 1)], vin[(col, i)]
        ox = a[0] + off
        rk.append('<g data-w="11"><path d="M%d,%d H%d V%d H%d" stroke="var(--w-blue)" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
                  '%s</g>' % (a[0], a[1], ox, b[1], b[0], badge(11, ox, (a[1] + b[1]) / 2)))
# wire 9: GND B (bottom left) -> L5 VIN-
l5 = vin[("L", 4)]; r5 = vin[("R", 4)]
gy = capy + 95
rk.append('<rect x="20" y="%d" width="120" height="40" rx="6" fill="var(--bg)" stroke="var(--fg)" stroke-width="1.5"/>' % gy)
for j in range(5): rk.append('<rect x="%d" y="%d" width="18" height="26" rx="3" fill="var(--w-orange)" stroke="var(--fg)" stroke-width=".8"/>' % (27 + j * 22, gy + 7))
rk.append('<text x="80" y="%d" text-anchor="middle" font-size="13" font-weight="700">GND B</text>' % (gy + 58))
rk.append('<text x="80" y="%d" text-anchor="middle" font-size="10" class="muted">leftmost Wago on the hub</text>' % (gy + 72))
p9x = 27 + 1 * 22 + 9
rk.append('<g data-w="9"><path d="M%d,%d V%d H%d V%d H%d" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>%s</g>'
          % (p9x, gy + 7, gy - 30, l5[0] - 70, l5[1], l5[0], BK, badge(9, l5[0] - 70, (l5[1] + gy) / 2)))
# wire 10: L5 VIN- -> across the front, round the cap -> R5 VIN-
fy = capy + 40
p10x = 27 + 2 * 22 + 9
rk.append('<g data-w="10"><path d="M%d,%d V%d H%d V%d H%d" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>%s</g>'
          % (p10x, gy + 7, fy, r5[0] + 60, r5[1], r5[0], BK, badge(10, 350, fy)))
rk.append('<text x="350" y="40" text-anchor="middle" font-size="12" class="lbl">BACK OF THE CABINET</text>')
rk.append('<text x="350" y="%d" text-anchor="middle" font-size="12" class="lbl">FRONT (you)</text>' % (gy + 100))
rackfig = ('<svg viewBox="0 0 700 %d" role="img" aria-label="Driver rack seen from above: wire 9 from GND B to the front left board, wire 10 across to the front right board, and short jumpers 11 linking every VIN minus screw up each column">' % (gy + 112)
           + '<text x="10" y="18" font-size="13" class="lbl">THE GROUND CHAIN, looking down at the rack. Black = 16 marine; blue = one Cat6 wire.</text>'
           + "".join(rk) + '</svg>')

# ---------------------------------------------------------------- 3. table
rows = [
    (1, R, "Supply +V", "inline splice", "340 mm (13-3/8\")", "new 16 AWG: back past the supply's screws, forward down the gap between the rack and the supply, straight into the splice"),
    (2, B, "Supply −V", "GND A", "460 mm (18-1/8\")", "your existing black: down the same gap, then left behind the hub"),
    (3, R, "Fuse holder lead", "+24 V", "cut to fit (~40 mm)", "the next-door Wago"),
    (4, R, "Fuse holder lead (fork cut off)", "inline splice", "cut to fit (~80 mm)", "round the right end of the hub to the splice's front end"),
    (5, R, "Converter IN+", "+24 V", "70 mm (2-3/4\")", "short hop forward into the Wago"),
    (6, B, "Converter IN−", "GND A", "110 mm (4-1/4\")", "short hop forward into the Wago"),
    (7, R, "Capacitor +", "+24 V", "170 mm (6-3/4\")", "soldered to the leg; down the left side of the converter"),
    (8, B, "Capacitor −", "GND B", "240 mm (9-1/2\")", "soldered to the leg; across in front of the rack, then forward"),
    (9, B, "GND B", "left column front board VIN−", "210 mm (8-1/4\")", ""),
    (10, B, "GND B", "right column front board VIN−", "~350 mm (13-3/4\")", "16 marine; round the left of the converter, across in front of the rack"),
    (11, "var(--w-blue)", "VIN− to VIN−", "up each column", "8 × 45 mm (1-3/4\")", "one single Cat6 wire per jumper (a board screw takes 2 Cat6 wires, or one 16 + one Cat6)"),
    (12, B, "GND A", "GND B", "60 mm (2-3/8\")", "short loop between the two Wagos"),
    (13, B, "ESP32 GND", "GND A", "170 mm (6-3/4\")", "thin wire is fine"),
    (14, R, "+24 V", "plug C pin 1", "170 mm (6-3/4\")", "round the right end of the hub"),
    (15, R, "+24 V", "plug L pin 5", "260 mm (10-1/4\")", "+ a 15 mm jumper from L pin 5 to pin 6"),
    (16, B, "GND A", "plug L pin 3", "280 mm (11\")", "round the right end of the hub"),
]
tr = "".join('<tr data-w="%s"><td class="pin">%s</td><td><span class="w" style="background:%s"></span>%s</td><td>%s</td><td class="to">%s</td><td class="muted">%s</td></tr>'
             % (n, n, c, a, b, l, note) for n, c, a, b, l, note in rows)

job2 = '''<!-- JOB 2 -->
<section class="job" id="job2">
  <style>
    #job2 [data-w]{cursor:pointer;transition:opacity .15s}
    #job2.hl [data-w]{opacity:.12}
    #job2.hl [data-w].on{opacity:1}
    #job2.hl tr.on td{background:var(--goldfill)}
    #job2 .fig.big svg{min-width:560px}
  </style>
  <div class="jobhead"><span class="num">2</span><h2>Power hub and the 24 V wiring</h2><span class="when">supply unplugged</span></div>
  <p class="note">Every power joint lives on one printed hub screwed to the floor: <b>GND B · GND A · +24 V · fuse</b>, left to right. Each Wago snaps into a pocket between two springy hooks (spread them with a fingernail to lift it out), and the fuse holder straps into its cradle with one zip tie. The supply's +V joins the fuse through your inline Wago, which lies in the gap between the rack and the supply. <b>Tap any wire, number or table row to highlight just that wire</b>; tap it again to clear.</p>
  <div class="fig big">''' + closeup + '''</div>
  <div class="fig big">''' + floormap + '''</div>
  <h3 id="chain">Wires 9, 10 and 11: the ground chain on the rack</h3>
  <div class="fig big">''' + rackfig + '''</div>
  <ol class="steps">
    <li><b>Read the print on one board.</b> One blue block says <b>VIN+ / VIN−</b>, the other <b>OUT+ / OUT−</b>. Only the <b>VIN−</b> screw is used here. (The drawing puts VIN on the front block as an example: go by your board's print.)</li>
    <li><b>Wire 9 (16 marine):</b> GND B → <b>L5</b> (left column, front board) VIN−. About 210 mm.</li>
    <li><b>Wire 10 (16 marine):</b> GND B → round the left of the converter, across in front of the cap → <b>R5</b> VIN−. About 350 mm. (A board screw only takes one 16, so each column gets its own 16 from the Wago.)</li>
    <li><b>Jumpers 11 (Cat6):</b> one single Cat6 wire per jumper, strip 7 mm, VIN− to VIN− up each column: 5→4, 4→3, 3→2, 2→1. Each screw takes at most 2 Cat6 wires, or the 16 plus one Cat6 (L5 and R5). The boards have to come off the rack to reach VIN−: unscrew a whole column, wire it on the bench, screw it back.</li>
    <li>Tug every wire. <b>VIN+ stays empty on all 10 boards.</b></li>
  </ol>
  <div class="tbl"><table><thead><tr><th>#</th><th>From</th><th>To</th><th>Cut length</th><th>Route</th></tr></thead><tbody>''' + tr + '''</tbody></table></div>
  <div class="cols">
    <ol class="steps" data-job="2">
      <li>Print <b>power_hub.stl</b> (A1 mini, black PETG, plate down, no supports, 4 walls).</li>
      <li>Screw the hub down with 4 × #6 × 1/2" pan heads: its left end <span class="m">3-1/8"</span> from the left side wall, its front edge just behind the plug brackets' base plates (about a 1/16" gap).</li>
      <li>Snap the 3 Wagos in, entries facing the back, and strap the fuse holder into its cradle. Screw a wire-tie mount in the gap between the rack and the supply, about 1-3/4" behind the supply's front edge, for the inline splice.</li>
      <li>Cut each wire by the table: lay it along its route first, then cut. The lengths include 11 mm of bare wire at each end and a little slack.</li>
      <li>Wire 1 to 16 in order, each into the port the close-up shows.</li>
      <li>Hold the long runs (1, 2, 14, 15, 16) flat to the floor with the printed wire-tie mounts.</li>
    </ol>
    <div class="kit">
      <h3>Parts</h3>
      <ul><li><span class="q">1×</span>power_hub (print)</li><li><span class="q">3×</span>Wago 221-415</li><li><span class="q">1×</span>inline Wago (1 in, 1 out)</li><li><span class="q">1×</span>fuse holder + 7.5 A fuse</li><li><span class="q">4×</span>#6 × 1/2" pan head</li><li><span class="q">1×</span>zip tie</li><li><span class="q">7×</span>wire_tie_mount (print)</li></ul>
      <h3>Wire</h3>
      <ul><li><span class="w" style="background:var(--w-red)"></span>16 AWG marine, red tape: +24 V</li><li><span class="w" style="background:var(--w-black)"></span>16 AWG marine, black tape: ground</li></ul>
    </div>
  </div>
  <p class="note flag">Pin numbers on every plug: <b>pin 1 is the end nearest the LEFT side wall</b> (the player's left), counting to pin 10 at the right end. Same rule for all 4 plugs.</p>
  <p class="note">The boards' VIN+ terminals stay empty: each coil gets +24 V on the playfield, and the board only switches its return to ground. Leave the converter's 5 V output unconnected until job 5. Wire positions at the supply are approximate: use whichever screws are printed +V and −V.</p>
  <script>
  (function(){
    var sec=document.getElementById("job2"), cur=null;
    function show(n){
      sec.querySelectorAll("[data-w]").forEach(function(e){e.classList.toggle("on", e.getAttribute("data-w")===n);});
      sec.classList.toggle("hl", n!==null);
    }
    sec.querySelectorAll("[data-w]").forEach(function(e){
      e.addEventListener("click",function(ev){ev.stopPropagation(); var n=e.getAttribute("data-w"); cur=(cur===n)?null:n; show(cur);});
    });
  })();
  </script>
</section>

'''
i = s.index("<!-- JOB 2 -->"); j = s.index("<!-- JOB 3 -->")
s = s[:i] + job2 + s[j:]
open(p, "w", encoding="utf-8").write(s)
print("job 2 rebuilt")
