"""Builds the 3D install guides for the saucer, the ball release and the trough sensors.
python artifacts/mech_install/build.py      -> Saucer Install.html, Release Install.html, Trough Install.html (this folder)
Same page + engine as artifacts/pop_install/pop_src.html (head/CSS reused), generic engine below.
Meshes: artifacts/machine/parts (playfield frame, z 0 = playfield top). Board + every round holes.py hole.
New spots worked out (checked vs obs.pkl machine parts, holes.py, hub trays, tie mounts, the
underside photo): trough/shooter IR boards B1-B4, saucer + release coil Wago glue spots. See.
"""
import base64, json, math, os, struct, sys
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "cad"))
from holes import holes
P = os.path.join(ROOT, "artifacts", "machine", "parts")
PT = 18.26
UNDER = -PT

def b64(m):
    tris = m.triangles.astype(np.float32)
    out = bytearray(80) + struct.pack("<I", len(tris))
    for t in tris:
        out += struct.pack("<3f", 0, 0, 0) + t.tobytes() + b"\x00\x00"
    return base64.b64encode(bytes(out)).decode()

def load(n, M=None):
    m = trimesh.load(os.path.join(P, n + ".stl"))
    if M is not None: m.apply_transform(M)
    return m
def cat(ms): return trimesh.util.concatenate(ms)
def bx(x0, y0, z0, x1, y1, z1): return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
def ball(x, y, z):
    s = trimesh.creation.icosphere(subdivisions=2, radius=9.525); s.apply_translation([x, y, z]); return s

def board_and_holes():
    pf = bx(0, 0, -PT, 406, 762, 0)
    discs = []
    for h in holes():
        if h["kind"] != "round": continue
        for z in (0.08, -PT - 0.08):
            d = trimesh.creation.cylinder(radius=h["d"] / 2, height=0.05, sections=32); d.apply_translation([h["c"][0], h["c"][1], z]); discs.append(d)
    return pf, cat(discs)

def Mxy(x, y, deg=0.0):
    m = trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1]); m[0, 3], m[1, 3] = x, y; return m

def wago_pair(cx, cy, rot=False):
    w, h = (31, 19) if not rot else (19, 31)
    return bx(cx - w / 2, cy - h / 2, UNDER - 8.5, cx + w / 2, cy + h / 2, UNDER)

def ir_board(x0, y0, pins_down=True):
    """TCRT5000 module flat under the playfield, pot side down. Board 13.8 x 31 along y; header 15 mm past the pin end."""
    parts = [bx(x0, y0, UNDER - 1.6, x0 + 13.8, y0 + 31, UNDER)]
    if pins_down:
        parts += [bx(x0 + 2, y0 - 9, UNDER - 4, x0 + 11.8, y0, UNDER - 1.6), bx(x0 + 3, y0 + 9, UNDER - 7, x0 + 11, y0 + 19, UNDER - 1.6)]
    return cat(parts)

pf, hl = board_and_holes()

# ------------------------------------------------------------------ saucer
SA_ROT = -math.degrees(math.atan2(24, 850))
MS = Mxy(338, 470, SA_ROT)
saucer = {"pf": pf, "holes": hl,
          "cup": load("saucer_cup", MS), "ir": load("hw_saucer_ir", MS), "bracket": load("saucer_bracket", MS),
          "fork": load("saucer_fork", MS), "sol": load("hw_saucer_sol", MS),
          "ball": ball(*trimesh.transformations.transform_points([[0, -2.8, 1.53]], MS)[0]),
          "wago": wago_pair(312, 530, rot=True)}
# fire direction (local (0,-cos65, sin65)) in the playfield frame
k = math.radians(65); d = trimesh.transformations.transform_points([[0, -math.cos(k), math.sin(k)]], Mxy(0, 0, SA_ROT))[0]
SA_FIRE = [["fork", *(12 * d)], ["ball", d[0] * 60, d[1] * 140, 30]]

# ------------------------------------------------------------------ release
release = {"pf": pf, "holes": hl, "sleeve": load("ball_release_sleeve"), "cap": load("ball_release_cap"),
           "bracket": load("ball_release_bracket"), "sol": load("hw_release_sol"),
           "ball": ball(350.6, 28.2, 6.6), "wago": wago_pair(354, 78)}
RL_FIRE = [["cap", 0, 0, 12], ["ball", 30, 10, 40]]

# ------------------------------------------------------------------ trough + shooter sensors
B = {"B1": (167, 97), "B2": (185, 97), "B3": (252, 140), "B4": (268.5, 140)}     # board x0, pin-end y (header toward -y)
heads = [(349, 19), (331, 21), (312, 24)]
cupM = Mxy(393, 22.5)
trough = {"pf": pf, "holes": hl,
          "apron_r": load("apron_right"), "apron_l": load("apron_left"),
          "heads": cat([bx(x - 3, y - 2.7, 3, x + 3, y + 2.7, 13) for x, y in heads]),
          "release": cat([load("ball_release_sleeve"), load("ball_release_cap"), load("ball_release_bracket"), load("hw_release_sol")]),
          "cup": load("ir_cup", cupM), "shead": bx(390, 20, -8, 396, 25, -2),
          "boards": cat([ir_board(x0, y0) for x0, y0 in B.values()]),
          "tray": bx(181, 140, UNDER - 10, 250, 172.5, UNDER),
          "balls": cat([ball(350.6, 28.2, 6.6), ball(331.5, 31.5, 9.6), ball(312.5, 34.5, 9.6)]),
          "inserts": cat([trimesh.creation.cylinder(radius=2.8, height=5, sections=16).apply_translation([x, y, UNDER - 2.5]) for x, y in
                          [(204.8, 33.4), (254.8, 26.8), (297.8, 21.1), (361.8, 12.6), (159.8, 39.3), (120, 41), (55, 48), (30, 51)]])}

C = dict(wood="C.wood", hole="C.hole", red="C.red", gold="C.gold", white="C.white", steel="C.steel", dark="C.dark", blue="C.blue", green="C.green", copper="C.copper")

GUIDES = {
 "saucer": dict(
  title="Saucer Install", h1="Saucer on the playfield",
  intro="The kickout saucer, one step at a time, on your real playfield. The cup is already in the board. Same direct kicker that passed its bench test (out every time). Drag to orbit, scroll or pinch to zoom.",
  meshes=saucer, ctr=[338, 470],
  colors=dict(pf="wood", holes="hole", cup="dark", ir="steel", bracket="dark", fork="dark", sol="copper", ball="steel", wago="white"),
  pre=["cup"], labels=[["Saucer", [338, 470], 30]], views=dict(top=[0, 170, 190], under=[0, 170, 190], side=[170, 70, 150]),
  bench={"ir": 70, "bracket": 40, "fork": 40, "sol": 40}, fire=SA_FIRE,
  steps=[
   dict(title="What you are building", view="top", show=["cup", "ball"], hi=[], labels=True,
        t="The <b>cup</b> is already in its hole. Underneath it go a <b>ball sensor</b> (a whole TCRT5000 board, as bought) and the <b>coil</b> on its bracket. When a ball sits in the cup the sensor sees it, the coil fires, and the 2 fingers of the <b>fork</b> come up through the cup's slots and throw the ball toward the right inlane."),
   dict(title="Bench: solder the sensor wires", view="top", show=["ir"], hi=["ir"], bench=True,
        t="Cut <b>blue 26\"</b> (irSA), <b>orange 20\"</b> (irSA 3.3V), <b>brown 20\"</b> (irSA gnd). Solder them to the board's 4 header pins: <b>DO</b> = blue, <b>VCC</b> = orange, <b>GND</b> = brown. <b>AO</b> gets nothing. Heat shrink on each pin (slide it on first). Tape-flag the far ends: <b>S2-5</b>, <b>P</b>, <b>N</b>."),
   dict(title="Bench: coil, bracket, fork", view="top", show=["bracket", "sol", "fork"], hi=["bracket", "sol", "fork"], bench=True,
        t="Bolt the coil to <code>saucer_bracket</code> with <b>2 × M4×8</b> from outside, rod end toward the notched end. Screw the <b>fork</b> onto the coil's tail rod by its trapped nut, then back it off up to <b>½ turn</b> so the 2 fingers stand straight out from the wall."),
   dict(title="Flip: sensor under the cup", view="under", flip=True, show=["ir"], hi=["ir"],
        t="Flip the board. Push the sensor's head up into the pocket under the cup floor and clip the board into the flange, lying flat, <b>header pins toward the left side wall</b>, pot facing you. <b>No screw</b> through the board's hole: a metal screw there shorted the first board and burned it out. Hold it for now; glue comes after the test."),
   dict(title="Coil bracket", view="under", flip=True, show=["bracket", "sol", "fork"], hi=["bracket", "fork"],
        t="Feed the fork's <b>2 fingers up into the cup's 2 slots</b>, set the bracket's flange on its <b>3 pilots</b> and drive <b>3 × #6 × ½\" pan heads</b>. <b>Hand check:</b> push the coil's plunger in by hand: the fingers rise through the slots without rubbing and drop back on their own."),
   dict(title="Coil wires", view="under", flip=True, show=["wago"], hi=["wago"],
        t="Same as the slings: <b>2 three-way Wagos</b> with the diode across them. Striped side: coil lead + diode stripe + <b>red SA+ 26\"</b>. Other Wago: coil lead + diode + <b>black SA- 30\"</b>. Glue the pair flat at <b>UP 20 ⅞\", IN 12 ¼\"</b> (from the front edge / the left edge), long side along the board. Red into a free port of <b>hub A</b> (port plan: SA+), black to <b>plug C pin 9</b>."),
   dict(title="Sensor wires", view="under", flip=True, show=[], hi=["ir"],
        t="Run the 3 sensor wires with the coil wires to the cross run (harness map). <b>Blue</b> to <b>plug S2 pin 5</b>. <b>Orange</b> into the <b>P</b> side of the station tray P N, <b>brown</b> into its <b>N</b> side. Tie at each mount you pass, away from the fork."),
   dict(title="Test", view="side", flip=False, show=[], hi=["fork", "ball"], fire=True,
        t="First check the sensor board's <b>power LED is on</b> (power on). Dark = power off and stop: a dark board on 3.3 V is dead. Board in, plugs in, USB unplugged, hold <b>START</b> at power-on until the flippers work (test mode). Set a ball in the cup: the console should show <b>saucer CLOSED</b>, and <b>open</b> when you lift it out. Then, hands clear, type <b>k 7</b>: the ball goes out toward the right inlane. If the sensor doesn't see the ball, turn its pot (faces down, reach it from below). Once it reads right both ways: <b>hot glue</b> the board's edge to the flange, off the IR eyes and the pot."),
  ],
  parts="""<li>Already in: <code>saucer_cup</code> (screwed to the board)</li>
<li>Printed: <code>saucer_bracket</code>, <code>saucer_fork</code> (its acorn nut is trapped inside: the test fork is the final one)</li>
<li>1 coil + 1 1N5408 diode + 2 three-way Wagos</li>
<li>1 TCRT5000 board (whole, as bought) + hot glue (no screw)</li>
<li>2 × M4×8 (coil to bracket), 3 × #6 × ½" pan head (bracket)</li>""",
  wires=[("SA+ red 16 AWG", "hub A, port SA+", 26), ("SA- black 16 AWG", "plug C pin 9", 30), ("irSA Cat6 blue", "plug S2 pin 5", 26),
         ("irSA 3.3V Cat6 orange", "station tray P N, P side", 20), ("irSA gnd Cat6 brown", "station tray P N, N side", 20)]),

 "release": dict(
  title="Ball Release Install", h1="Ball release on the playfield",
  intro="The ball release, one step at a time, on your real playfield. Same parts as the bench test that passed (80% power), with the production sleeve and ring plate. Do this before the trough guide: the apron goes on over it. Drag to orbit, scroll or pinch to zoom.",
  meshes=release, ctr=[350, 40],
  colors=dict(pf="wood", holes="hole", sleeve="dark", cap="dark", bracket="dark", sol="copper", ball="steel", wago="white"),
  pre=[], labels=[["Ball release", [350.6, 28.2], 25]], views=dict(top=[0, 150, 170], under=[0, 150, 170], side=[150, 60, 140]),
  bench={"cap": 60, "bracket": 60, "sol": 60}, fire=RL_FIRE,
  steps=[
   dict(title="What you are building", view="top", show=["sleeve", "cap", "ball"], hi=[], labels=True,
        t="Every drained ball rolls down the apron's rail into this <b>pocket</b> (the 1\" hole). The coil underneath pushes the <b>cap</b> up, which pops the front ball toward the plunger lane. A printed <b>sleeve</b> lines the hole and keys the cap so it can't turn."),
   dict(title="Bench: cap + coil + bracket", view="top", show=["cap", "bracket", "sol"], hi=["cap", "bracket", "sol"], bench=True,
        t="Screw the <b>cap</b> onto the coil's tail rod by its trapped nut, then back it off (up to <b>1 turn</b>) until its <b>key rib</b> points toward the bracket wall. Bolt the coil to <code>ball_release_bracket</code> (the <b> print with slotted coil holes</b>) with <b>2 × M4×8</b>, rod end up, <b>only snug</b>: the coil must still slide along the slots."),
   dict(title="Flip: the sleeve", view="under", flip=True, show=["sleeve"], hi=["sleeve"],
        t="Flip the board. Push <code>ball_release_sleeve</code> up into the 1\" hole from below until its top sits a hair under the playfield surface, <b>key slot toward the side away from the rail</b> (its lug ends up toward the flange's notch in the next step)."),
   dict(title="Coil assembly up", view="under", flip=True, show=["cap", "bracket", "sol"], hi=["cap", "bracket"],
        t="Push the cap up into the sleeve with its <b>rib in the key slot</b> and the sleeve's <b>lug in the ring plate's notch</b>. The sloped top of the cap is high on the side away from the plunger. Drive <b>2 × #6 × ½\" pan heads</b> through the flange into the pilots. Now slide the coil along its slots until the cap moves up and down <b>without rubbing</b> anywhere, then tighten the 2 M4s. <b>Hand check:</b> push the cap up from above with a finger: it slides freely and drops back flush-ish, never sticking, and when you try to <b>twist</b> it, it <b>can't turn</b> (the rib stays in the slot)."),
   dict(title="Coil wires", view="under", flip=True, show=["wago"], hi=["wago"],
        t="<b>2 three-way Wagos</b> with the diode across them. Striped side: coil lead + diode stripe + <b>red RL+ 28\"</b>. Other Wago: coil lead + diode + <b>black RL- 44\"</b>. Glue the pair flat at <b>UP 3 1/16\", IN 13 15/16\"</b>, long side along the front edge, between the 2 tie mounts behind the release (push the right flipper's wires aside). If the coil leads don't reach, glue it as close as they do in that clear patch. Red into a free port of <b>hub A</b> (port plan: RL+), black to <b>plug C pin 10</b>."),
   dict(title="Test", view="side", flip=False, show=[], hi=["cap"], fire=True,
        t="Test mode (hold <b>START</b> until the flippers work). <b>No ball yet</b>: without the apron's hood a ball could fly. Hands clear, fire <b>k 8</b>: the cap snaps up and drops back. The real ball test comes at the end of the trough guide, with the apron on."),
  ],
  parts="""<li>Printed: <code>ball_release_sleeve</code> <b>from the file</b> (stepped bore that holds the cap's key in its slot: the older sleeve let the cap turn); <code>ball_release_cap</code> (acorn nut trapped inside, unchanged) and <code>ball_release_bracket</code> <b>from the file</b> (coil holes are slots so the coil can slide until the cap is centred: the print held it off-centre and the cap caught on the ring)</li>
<li>1 coil + 1 1N5408 diode + 2 three-way Wagos</li>
<li>2 × M4×8 (coil to bracket), 2 × #6 × ½" pan head (flange)</li>""",
  wires=[("RL+ red 16 AWG", "hub A, port RL+", 28), ("RL- black 16 AWG", "plug C pin 10", 44)]),

 "trough": dict(
  title="Trough Sensors Install", h1="Trough + shooter sensors",
  intro="The apron (with the return rail and the release hood), the 3 trough sensors and the shooter-lane sensor. Each sensor head sits at the ball on a 4-wire lead; its board is screwed flat under the playfield. Do the ball release guide first. Drag to orbit, scroll or pinch to zoom.",
  meshes=trough, ctr=[270, 60],
  colors=dict(pf="wood", holes="hole", apron_r="red", apron_l="red", heads="blue", release="dark", cup="dark", shead="blue", boards="green", tray="dark", balls="steel", inserts="gold"),
  pre=["release", "cup", "tray"], labels=[["B1 trough 3", [174, 112], -30], ["B2 trough 2", [192, 112], -30], ["B3 trough 1", [259, 155], -30], ["B4 shooter", [275, 155], -30]],
  views=dict(top=[0, 230, 250], under=[0, 230, 250], side=[200, 90, 200]),
  bench={"heads": 40, "boards": 40, "apron_r": 40, "inserts": 40}, fire=[["balls", 0, 0, 0]],
  steps=[
   dict(title="What you are building", view="top", show=["apron_r", "apron_l", "balls"], hi=[], labels=False,
        t="The apron's <b>rail</b> brings every drained ball to the release pocket. <b>3 sensors</b> look through windows in the rail's face and see the pocket ball and the 2 behind it, so the game always knows how many balls are home. The cover over the pocket (the <b>hood</b>) turns a popped ball into the plunger lane. A 4th sensor sits in the shooter-lane cup."),
   dict(title="Bench: 3 heads onto leads", view="top", show=["heads", "boards"], hi=["heads", "boards"], bench=True,
        t="For each of 3 boards: mark the side of the head's clear eye on the board edge, then <b>cut the head off at mid-leg</b> (stubs stay on the board). Solder <b>4 Cat6 wires, 20\" each</b> between each head leg and its own stub: marked side = <b>orange</b> (leg nearer the pins) and <b>orange-white</b>; other side = <b>green</b> and <b>green-white</b>. Heat shrink every joint. Tape the boards <b>T1</b>, <b>T2</b>, <b>T3</b>. The shooter head is already on its lead from B1: tape that board <b>SH</b>; if its lead is shorter than 18\", splice it longer at the board end."),
   dict(title="Bench: board wires", view="top", show=["boards"], hi=["boards"], bench=True,
        t="On each of the 4 boards, solder to the header pins: <b>DO</b> = <b>blue 60\"</b>, <b>VCC</b> = <b>orange 12\"</b>, <b>GND</b> = <b>brown 12\"</b>; <b>AO</b> gets nothing. Heat shrink on each pin. Tape-flag each blue's far end: <b>SH → S2-4</b>, <b>T1 → S2-7</b>, <b>T2 → S2-8</b>, <b>T3 → S2-9</b>."),
   dict(title="Bench: apron inserts + heads", view="top", show=["apron_r", "inserts", "heads"], hi=["inserts", "heads"], bench=True,
        t="Apron pieces upside down. Press an <b>M3 insert</b> into every screw boss under the covers (4 per apron). On <code>apron_right</code>, push a head into each of the 3 pockets in the back of the rail, <b>lenses toward the window</b>: <b>T1</b> nearest the pocket end, then <b>T2</b>, then <b>T3</b>. A dab of hot glue behind each. Run the 3 leads together under the cover to the spot over the <b>¼\" hole</b>."),
   dict(title="Aprons on", view="top", show=["apron_r", "apron_l", "heads", "inserts"], hi=["apron_r", "apron_l"], drop=["apron_r", "apron_l", "heads", "inserts"],
        t="Board right side up. Feed the 3 leads down the <b>¼\" hole</b> and set each apron on its outline. Then flip and drive <b>M3×25</b> up through each rail screw hole into the inserts (4 per apron). Don't pinch a lead under the cover."),
   dict(title="Shooter head", view="under", flip=True, show=["shead"], hi=["shead", "cup"],
        t="Board flipped. From below, push the <b>SH</b> head up into the shooter-lane cup, <b>lenses under the slot</b>, and hold it with a dab of hot glue. Its lead runs through the gap over the front corner block."),
   dict(title="Mount the 4 boards", view="under", flip=True, show=["boards"], hi=["boards"], labels=True,
        t="<b>No screws through the boards</b> (a metal screw shorted and burned out the saucer board). Each board lies flat on the wood with <b>2 dabs of hot glue</b> on its edges, off the IR parts and the pot, board flat, <b>pot facing you</b>, header pins pointing at the <b>front edge</b>. Spots (the board's hole centre, UP from the front edge / IN from the left edge; mark them, no drilling): <b>B1 T3</b> 4 1/16\" / 6 ⅞\"; <b>B2 T2</b> 4 1/16\" / 7 9/16\"; <b>B3 T1</b> 5 ¾\" / 10 3/16\"; <b>B4 SH</b> 5 ¾\" / 10 13/16\". All 4 checked clear of parts, holes, the trays and the tie mounts."),
   dict(title="Leads and wires", view="under", flip=True, show=[], hi=["boards", "tray"],
        t="The 3 trough leads go from the ¼\" hole along the front run and up the trough branch to their boards; the shooter lead along the right edge run and the front-right channel. Tie them at each mount, slack coiled at the board. <b>Orange</b> from each board into the <b>trough tray P</b> side, <b>brown</b> into its <b>N</b> side. The 4 <b>blues</b> go down the trough branch and round the runs to <b>plug S2</b> pins 4, 7, 8, 9."),
   dict(title="Test", view="top", flip=False, show=[], hi=["balls", "heads"], fire=True,
        t="Power on: all <b>4 board power LEDs</b> on (if one is dark, power off and check its wires). Test mode. Roll a ball down the rail: the console should show <b>trough 1</b> CLOSED with a ball in the pocket, then <b>trough 2</b> and <b>trough 3</b> as you queue the 2nd and 3rd. Set a ball on the shooter cup: <b>shooter</b> CLOSED. Then with 3 balls queued, hands clear, fire <b>k 8</b>: exactly one ball goes onto the plunger and the next rolls into the pocket. Any sensor that misses: turn its pot (faces you from below)."),
  ],
  parts="""<li>Printed: <code>apron_left</code>, <code>apron_right</code> (cardinal)</li>
<li>8 M3 inserts + 8 × M3×25 (4 per apron)</li>
<li>4 TCRT5000 boards: 3 whole ones (heads cut off onto leads) + the shooter's lead board from B1</li>

<li>Cat6: 12 × 20" for the 3 leads (orange, orange-white, green, green-white)</li>
<li>Hot glue (3 trough heads + the shooter head + the 4 boards)</li>""",
  wires=[("irSH / irT1 / irT2 / irT3 Cat6 blue", "plug S2 pins 4 / 7 / 8 / 9", 60), ("4 × 3.3V Cat6 orange", "trough tray, P side", 12),
         ("4 × gnd Cat6 brown", "trough tray, N side", 12), ("head leads, 4 per trough head", "head legs → board stubs", 20)]),
}

# ------------------------------------------------------------------ plunger
# Panel frame (plunger.py / export_machine): hole centre at the origin, x = player's right, y up, z out of D's outer face.
# World here: X = x, Y = -z (into the cabinet), Z = y (up). Right side panel outer face x = 32.6 (under_jigs PR).
PW = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
def pl(m): m = m.copy(); m.apply_transform(PW); return m
def zring(od, idd, z0, z1):
    a = trimesh.creation.annulus(r_min=idd / 2, r_max=od / 2, height=z1 - z0, sections=40); a.apply_translation([0, 0, (z0 + z1) / 2]); return a
jig = trimesh.load(os.path.join(ROOT, "stl", "jig_plunger_housing.stl"))
jig.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))        # back from print pose to the panel frame
hole_disc = trimesh.creation.cylinder(radius=6.35, height=0.1, sections=40); hole_disc.apply_translation([0, 0, 0.1])
oring = trimesh.creation.torus(major_radius=5.6, minor_radius=1.6); oring.apply_translation([0, 0, -1.5])
plunger = {
 "panel": pl(bx(-140, -119, -PT, 14.3, 70, 0)),
 "sidep": pl(bx(14.3, -119, -220, 32.6, 70, 0)),
 "pfld": pl(bx(-140, -9.525 - PT, -220, 14.3, -9.525, -PT)),
 "hole": pl(hole_disc),
 "sleeve": pl(load("plunger_sleeve")), "housing": pl(load("plunger_housing")),
 "rod": pl(load("hw_plunger_rod")), "oring": pl(oring), "collar": pl(load("plunger_collar").apply_translation([0, 0, 3.0])),
 "spring": pl(zring(14, 12, 15.0, 58.0)), "spacer": pl(trimesh.load(os.path.join(ROOT, "stl", "plunger_spring_spacer.stl")).apply_translation([0, 0, 58.0])),
 "knob": pl(load("plunger_knob")), "jig": pl(jig),
 "ball": ball(0, PT + 13 + 9.525, 0),
}
PL_FIRE = [["rod", 0, 25, 0], ["collar", 0, 25, 0], ["knob", 0, 25, 0], ["ball", 0, 120, 0]]
GUIDES["plunger"] = dict(
  title="Plunger Install", h1="Ball shooter (plunger)",
  intro="The plunger, one step at a time. Pull the knob, let go: the spring drives the steel rod into the ball and up the lane. <b>v2:</b> the collar is now 22 mm across so a <b>full</b> M3 insert fits and the set screw sits <b>under</b> its surface; the housing is wider to match and has <b>4 screws</b>. Rod, sleeve, knob and spacer are unchanged. Drag to orbit, scroll or pinch to zoom.",
  meshes=plunger, ctr=[0, 0],
  colors=dict(panel="red", sidep="red", pfld="wood", hole="hole", sleeve="dark", housing="dark", rod="steel", oring="dark", collar="dark",
              spring="steel", spacer="dark", knob="gold", jig="white", ball="steel"),
  pre=["panel", "sidep", "pfld", "hole"], labels=[["front panel (outside)", [-90, -1, 50], 0], ["right side panel", [33, 80, 50], 0], ["playfield", [-60, 120, -10], 0]],
  views=dict(top=[170, 150, 330], under=[-170, 130, -260], side=[330, 80, 90]),
  bench={"rod": 90, "oring": 90, "collar": 90, "spring": 90, "spacer": 90, "housing": 90, "knob": 90}, fire=PL_FIRE,
  steps=[
   dict(title="What you are building", view="top", show=["sleeve", "housing", "rod", "oring", "collar", "spring", "spacer", "knob", "ball"], hi=[], labels=True, tag="OUTSIDE, FRONT RIGHT CORNER",
        t="A steel <b>rod</b> runs through a <b>sleeve</b> in the front panel. Outside, the <b>housing</b> holds the <b>spring</b>; a <b>collar</b> locked on the rod pushes it. Pull the <b>knob</b>, let go: the rod shoots in until the collar hits the panel (a small <b>O-ring</b> softens that stop). At rest the rod's tip sits <b>½\" inside</b> the panel, holding the ball right over the shooter sensor cup. Press <b>Fire</b> to see it move."),
   dict(title="Bench: cut the rod", view="top", show=["rod"], hi=["rod"], bench=True,
        t="Cut the <b>8 mm steel rod</b> to <b>5 25/32\"</b> (a hair under 5 13/16\") with a hacksaw. File both ends smooth with a small chamfer so they slide through the sleeve and don't scratch the ball."),
   dict(title="Bench: inserts + set screws", view="top", show=["collar", "knob"], hi=["collar", "knob"], bench=True,
        t="Press a <b>full-length M3 insert</b> into the side hole of the new <code>plunger_collar</code>, <b>flush</b> with the outside (the knob's insert is already done). Start an <b>M3×6 set screw</b> a turn or two: the rod must still slide through. It ends up about 1 mm <b>below</b> the collar's surface once tight, so nothing sticks out."),
   dict(title="Bench: load the housing", view="top", show=["rod", "oring", "collar", "spring", "spacer", "housing"], hi=["oring", "collar", "spring", "spacer"], bench=True,
        t="Stand the <b>housing</b> on its small end, so the <b>flat plate</b> and the big opening face <b>up</b>. Drop in, in this order: <b>1</b> one <code>plunger_spring_spacer</code> (it falls to the bottom), <b>2</b> the <b>spring</b>, <b>3</b> the <b>collar</b> (set screw loose). Now push the <b>rod</b> straight down through the collar, the spring and the spacer until it comes out the <b>small hole</b> at the bottom by a few inches. Last, slip the <b>O-ring</b> (a spare ¼\" ID post O-ring) onto the top of the rod and slide it down against the collar. The end sticking out the bottom is the <b>knob end</b>; the top end goes into the cabinet."),
   dict(title="Sleeve in the panel", view="top", show=["sleeve"], hi=["sleeve", "hole"], tag="OUTSIDE OF THE FRONT PANEL",
        t="Glue <code>plunger_sleeve</code> into the <b>½\" hole</b> in the front panel (CA or wood glue on its outside), its end <b>flush with the outside face</b>. Wipe any squeeze-out off the inside end: the rod has to run free."),
   dict(title="Housing on + drill through it", view="top", show=["rod", "oring", "collar", "spring", "spacer", "housing"], hi=["housing"], drop=["rod", "oring", "collar", "spring", "spacer", "housing"], tag="OUTSIDE OF THE FRONT PANEL",
        t="Feed the rod's <b>cabinet end</b> (not the knob end) through the sleeve into the cabinet: the rod centres the housing. Push the plate flat on the panel, slot facing <b>up</b>, and turn it until its <b>right edge</b> is <b>1\" from the cabinet's right corner</b> at both its top and bottom corner. Hold it there and drill the <b>4 pilots</b> through the plate's own holes with the <b>#6 self-centering (Vix) bit</b>. Drive <b>4 × #6 × ¾\" pan heads</b>. The old 2 pilots end up under the plate."),
   dict(title="Knob", view="top", show=["knob"], hi=["knob"], tag="OUTSIDE OF THE FRONT PANEL",
        t="Push the <b>knob</b> onto the rod's outside end, all the way on, and tighten its set screw with a <b>1.5 mm hex key</b>."),
   dict(title="Set the rest point", view="under", show=["ball"], hi=["rod", "collar"], tag="INSIDE THE CABINET",
        t="With the collar's set screw turned up to the slot (the slot runs from the plate out, so it shows at rest too), slide the rod through the collar so that at rest (collar back against the O-ring) the rod's tip is <b>½\" inside the panel</b>. Tighten the collar's set screw through the slot with the <b>1.5 mm hex key</b>. Let go and check the ½\" again."),
   dict(title="Test", view="side", show=["ball"], hi=["rod", "ball"], fire=True, tag="TEST",
        t="Pull and let go a few times: the collar stops on the O-ring and the rod <b>doesn't rattle</b> at rest. Power on in test mode and set a ball against the rod's tip: the console reads <b>shooter CLOSED</b> (live). Then a real shot: the ball reaches the top of the lane. Too weak: add the <b>2nd spacer</b>, but only if the spring's coils still don't touch at full pull."),
  ],
  parts="""<li><b>Print new (v2):</b> <code>plunger_housing</code>, <code>plunger_collar</code> (no jig: the rod centres the housing)</li>
<li>Keep: <code>plunger_sleeve</code> (glued), <code>plunger_knob</code>, 1 × <code>plunger_spring_spacer</code> (2nd one spare)</li>
<li>8 mm steel rod, cut to 5 25/32"</li>
<li>Spring: uxcell 14 mm OD × 1 mm wire × 50 mm</li>
<li>1 spare post O-ring (¼" ID) as the bumper</li>
<li>1 M3 insert (5.6 mm, full length) + M3×6 set screw for the collar, 4 × #6 × ¾" pan heads</li>
<li>#6 self-centering (Vix) bit, 1.5 mm hex key</li>""",
  wires=[])

# ------------------------------------------------------------------ walls + posts
# All wall meshes are in the playfield frame already except post / hw_post_ring (local, placed here) and toplane_guide
# (one copy at x 110, repeated every 40 mm). Checked (scratchpad wall_access.py / wall_order.py): every
# wall/post screw hole reachable from below (no under part within 60 mm of a 4 mm driver ring), no plan-view overlap
# between wall parts or with the aprons / slings / target housing, so any order works; the gate flap goes onto
# lane_wall_3 at the bench (its M3x30 head ends 2 mm from the cabinet wall). Outlane deflector's left screw (334.5,86.5)
# is ~1 mm from the planned release Wago pair (354,78) edge.
POSTS = [(29, 290), (348, 290), (250, 550), (297, 550), (110, 650), (150, 650), (190, 650), (230, 650), (203, 455)]
BARE = {(29, 290), (348, 290)}
def Lw(n, dx=0.0, dy=0.0): return load(n, Mxy(dx, dy))
walls = {"pf": pf, "holes": hl,
         "apron": cat([load("apron_left"), load("apron_right")]),
         "slings": cat([load("sling_body_left"), load("sling_body_right"), load("sling_cover_left"), load("sling_cover_right")]),
         "posts": cat([Lw("post", x, y) for x, y in POSTS]),
         "rings": cat([Lw("hw_post_ring", x, y) for x, y in POSTS if (x, y) not in BARE]),
         "guides": cat([Lw("toplane_guide", dx) for dx in (0, 40, 80, 120)]),
         "inlanes": cat([load("inlane_left"), load("inlane_right")]),
         "deflector": load("outlane_deflector"),
         "arcs": cat([load("arc_left"), load("arc_right_1"), load("arc_right_2")]),
         "lane12": cat([load("lane_wall_1"), load("lane_wall_2")]),
         "lane3": load("lane_wall_3"), "flap": load("lane_gate_flap"),
         "wago": wago_pair(354, 78),
         "ball": ball(390.5, 470, 9.525)}
WALL_ALL = ["posts", "rings", "guides", "inlanes", "deflector", "arcs", "lane12", "lane3", "flap"]
GUIDES["walls"] = dict(
  title="Walls Install", h1="Walls, posts and the shooter lane",
  intro="Every wall and post on the playfield, one group at a time: 9 posts, 4 top-lane guides, the 2 inlanes, the outlane deflector, the 3 top arcs and the shooter-lane wall with its one-way gate. All holes are already drilled. Everything is screwed from <b>below</b> except 2 screws that go <b>down from the top</b> through the arcs. Drag to orbit, scroll or pinch to zoom.",
  meshes=walls, ctr=[203, 400],
  colors=dict(pf="wood", holes="hole", apron="red", slings="gold", posts="red", rings="dark", guides="red", inlanes="gold",
              deflector="gold", arcs="red", lane12="gold", lane3="gold", flap="gold", wago="white", ball="steel"),
  pre=["apron", "slings"],
  labels=[["posts + guides", [170, 690], 30], ["arcs", [60, 740], 35], ["arcs", [380, 680], 35], ["inlane", [60, 200], 28],
          ["inlane", [318, 200], 28], ["deflector", [320, 95], 28], ["shooter lane wall + gate", [378, 380], 40], ["post", [203, 455], 30]],
  views=dict(top=[0, 820, 560], under=[0, 820, 560], side=[620, 360, 420], lane=[520, 300, 300]),
  bench={"posts": 60, "rings": 60, "guides": 60, "inlanes": 60, "deflector": 60, "arcs": 60, "lane12": 60, "lane3": 60, "flap": 60}, fire=[["ball", 0, 175, 0]],
  steps=[
   dict(title="What you are building", view="top", show=WALL_ALL, hi=[], labels=True,
        t="These are the parts that steer the ball. A shot goes up the <b>shooter lane</b>, through the <b>one-way gate</b> at the top, round the <b>arcs</b> and down into the top lanes, whose <b>guides</b> end on <b>posts</b>. Lower down, the <b>inlanes</b> feed each flipper and the <b>deflector</b> turns a right-outlane ball onto the apron rail so it goes back through the trough. All of it is already printed: cardinal posts, guides and arcs; gold inlanes, deflector and lane walls."),
   dict(title="Bench: 29 inserts", view="top", show=WALL_ALL, hi=WALL_ALL, bench=True,
        t="Press an <b>M3 heat-set insert</b> into every round boss on the bottom (flat) face, flush: <b>1</b> in the foot of each of the <b>9 posts</b>, <b>2</b> in each of the <b>4 top-lane guides</b>, <b>2</b> in each <b>inlane</b> (only the bosses on the angled part; the long straight divider takes wood screws), <b>2</b> in the <b>deflector</b> (both at its right end), <b>1</b> in <code>arc_left</code>, <b>2</b> in <code>arc_right_1</code>, <b>1</b> in <code>arc_right_2</code>, <b>1</b> in the bottom boss of <code>lane_wall_1</code>. (<code>lane_wall_3</code>'s sideways insert waits for the reprint, step 10.) Picture of every part with its insert holes: claude.ai/artifact/V4CJtgFCkNTECBmoaQjEhv. Leave the countersunk holes in <code>arc_left</code> and <code>arc_right_2</code> empty: wood screws go down through those. <b>Done.</b>"),
   dict(title="Bench: post rubbers", view="top", show=["posts", "rings"], hi=["rings"], bench=True,
        t="Stretch a post O-ring (the ¼\" ID ones) into the groove of <b>7</b> posts. <b>2 stay bare</b>: they go on the tops of the two inlanes, where a rubber would make the inlane opening too narrow for the ball."),
   dict(title="Posts", view="top", show=["posts", "rings"], hi=["posts"], labels=False,
        t="Stand each post on its hole, the <b>2 bare ones on the inlane tops</b> (the holes about 11½\" up from the front edge: 1⅛\" in from the left side, and 2¼\" in from the right side). From below: <b>M3×25</b> with an <b>M3 washer</b> under the head, up into the post's insert. <b>Snug only</b>: it's plastic. Do this for every M3 screw from below in this guide: the washer stops the screw bottoming out in the insert."),
   dict(title="Top-lane guides", view="top", show=["guides"], hi=["guides"],
        t="The 4 guides stand between the 3 top lanes (I, S, U), their round <b>lower end</b> against the post you just fitted, a hair short of its rubber. Each has 2 bosses over its 2 holes: <b>2 × M3×25 + washer</b> from below. Each guide also has a hole straight up its full height: leave it empty, the ramp legs clamp through two of them later."),
   dict(title="Inlanes", view="top", show=["inlanes"], hi=["inlanes"],
        t="Each inlane is a long straight <b>divider</b> plus an <b>angled part</b> that sits over the rail by the flipper. The divider's top end stops 1 mm short of the bare post. From below: <b>2 × M3×25 + washer</b> into the angled part's inserts, then <b>3 × #4 × 1¼\"</b> wood screws up into the divider (balls run on both of its faces, so it has no room for an insert boss)."),
   dict(title="Outlane deflector", view="top", show=["deflector", "wago"], hi=["deflector", "wago"],
        t="The deflector sits in the right outlane, its left end free over the rail (rail balls pass under it). Both screws are at its <b>right end</b>: <b>2 × M3×25 + washer</b> from below. <b>Check first:</b> the left of the 2 holes is only about 1 mm from the ball release's <b>Wago pair</b> (white, shown where it was meant to be glued). If your Wagos ended up over that hole, move them first."),
   dict(title="Top arcs", view="top", show=["arcs"], hi=["arcs"],
        t="3 pieces round the top: <code>arc_left</code>, then <code>arc_right_1</code> and <code>arc_right_2</code>, which butt together on a square joint. Where an arc sits over a cabinet side rail nothing can come up from below, so <b>2 screws go down from the top</b>: a <b>#6 × 1½\" flat head</b> through the countersunk hole of <code>arc_left</code> (top-left corner) and of <code>arc_right_2</code> (right side) into the 3/32\" pilot that's already there. Drive those first, snug, so each arc is held. Then from below: <b>M3×25 + washer</b> into each arc insert (left 1, right_1 2, right_2 1). Run a finger along the inside of both joints: no step the ball could catch on."),
   dict(title="Lane walls 1 and 2", view="lane", show=["lane12"], hi=["lane12"],
        t="The first 2 of the 3 lane-wall segments, end to end along the lane from the trough up: <code>lane_wall_1</code> (its chamfered bottom end at the trough), then <code>lane_wall_2</code>. From below: <code>lane_wall_1</code> gets <b>1 × M3×25 + washer</b> (bottom boss) and <b>1 × #4 × 1¼\"</b>; <code>lane_wall_2</code> gets <b>2 × #4 × 1¼\"</b>. Check the joint: the lane face is flush, no step facing an upward ball. The gap above them is where <code>lane_wall_3</code> goes once it's reprinted."),
   dict(title="When the reprint is done: gate onto lane wall 3", view="lane", show=["lane3", "flap"], hi=["lane3", "flap"], bench=True,
        t="The reprinted <code>lane_wall_3</code> has a <b>solid block under the arm's root</b> (the first print snapped at a thin neck there). First its one insert: <b>sideways</b> into the arm, in the round hole on the arm's ball-side face about ⅜\" from its end. The hole is <b>slanted about 35°</b>: follow its slant with the iron and push until it stops; it ends flush on one side and up to 2 mm proud on the other, which is right. Then hang <code>lane_gate_flap</code> under the arm and put the <b>M3×30</b> pan head in from the flap's <b>cabinet-wall end</b> (the end away from this wall), through the flap's sleeve and into the insert. Snug it, then back off about <b>¼ turn</b> so the flap swings freely. <b>Don't crank it:</b> hold the arm with your other hand while you turn, so the screwdriver's twist goes into your hand, not the arm. <b>Hand check:</b> push the flap from the lane side (the way a shot travels, up the table): it swings up out of the way and drops back. Push it from the other side: its little lug hits the stop and it <b>won't open</b>. That's what stops a ball rolling back down into the plunger. It has to go on now: once the wall is screwed down, that screw head is 2 mm from the cabinet wall."),
   dict(title="Lane wall 3 with the gate", view="lane", show=["lane3", "flap"], hi=["lane3", "flap"],
        t="Set <code>lane_wall_3</code> on the board above <code>lane_wall_2</code>, flap toward the top, lowering it <b>straight down</b> so the flap clears the cabinet wall. From below: <b>2 × #4 × 1¼\"</b>. Check the joint with <code>lane_wall_2</code>: the lane face is flush, no step facing an upward ball. Push the flap up once more from the lane side to be sure it still swings free."),
   dict(title="Test", view="top", show=["ball"], hi=["ball", "flap"], fire=True,
        t="<b>Power on</b> in test mode with the console open. <b>1</b> Plunge a few shots, soft to hard: the ball goes up the lane, through the gate, round the arcs and down into the top lanes or the playfield. <b>2</b> Shoot <b>softly</b> so the ball barely passes the gate and rolls back: the gate holds it and it drops onto the playfield, <b>never back down the lane</b>. <b>3</b> Roll a ball down each <b>inlane</b> by hand: it reaches the flipper without a bump. <b>4</b> Drop a ball into each <b>outlane</b>: it goes onto the rail and into the trough, and the console should show <b>trough 1 CLOSED</b>. Anything that catches or bounces back: find where and fix it before going on."),
  ],
  parts="""<li>Printed (final colours, all on hand): <code>post</code> ×9, <code>toplane_guide</code> ×4, <code>arc_left</code>, <code>arc_right_1</code>, <code>arc_right_2</code> (cardinal); <code>inlane_left</code>, <code>inlane_right</code>, <code>outlane_deflector</code>, <code>lane_wall_1</code>, <code>lane_wall_2</code>, <code>lane_wall_3</code>, <code>lane_gate_flap</code> (gold)</li>
<li><b>29</b> M3 heat-set inserts</li>
<li><b>28</b> × M3×25 + <b>28</b> M3 flat washers (one under every head from below)</li>
<li><b>1</b> × M3×30 pan head (gate axle)</li>
<li><b>11</b> × #4 × 1¼" (6 inlane dividers, 5 lane walls)</li>
<li><b>2</b> × #6 × 1½" flat head (down through the arcs from the top)</li>
<li><b>7</b> post O-rings (AS568-202, ¼" ID)</li>""",
  wires=[])

# ------------------------------------------------------------------ top-lane IR sensors
# Cups (slots left-right) at (130/170/210, 675). Whole TCRT5000 module, head up in the cup, board pointing
# +y (pins toward the back edge), hot glue only (no screw).
# 2026- scratchpad lane_clear.py: board + header + soldered wires (y 668..718, +-9 mm) hit no hole, under part or
# tie mount. Wire cuts from the harness page (artifacts/harness/harness.html).
LANES = [("I", 130), ("S", 170), ("U", 210)]
def lane_board(cx):
    return cat([bx(cx - 6.9, 670.5, UNDER - 1.6, cx + 6.9, 701.5, UNDER),             # board, flat on the wood
                bx(cx - 5, 672, UNDER + 0.01, cx + 5, 677.5, UNDER + 15.5),           # head on its legs, up into the cup
                bx(cx - 5, 701.5, UNDER - 4, cx + 5, 710, UNDER - 1.6)])              # header + soldered wire ends
lanes = {"pf": pf, "holes": hl,
         "cups": cat([load("ir_cup", Mxy(x, 675)) for _, x in LANES]),
         "guides": cat([Lw("toplane_guide", dx) for dx in (0, 40, 80, 120)]),
         "posts": cat([Lw("post", x, 650) for x in (110, 150, 190, 230)] + [Lw("hw_post_ring", x, 650) for x in (110, 150, 190, 230)]),
         "bI": lane_board(130), "bS": lane_board(170), "bU": lane_board(210),
         "tray": bx(236, 682, UNDER - 10, 276, 718, UNDER),
         "ball": ball(170, 700, 9.525)}
GUIDES["lanes"] = dict(
  title="Lane Sensors Install", h1="Top-lane sensors I, S, U",
  intro="The 3 ball sensors in the top lanes. Each one is a <b>whole TCRT5000 board</b>, as bought, under its black cup (the cups have been in the board). It looks up through the cup's slot and sees a ball rolling over it. Same setup as the shooter cup, which already works. Drag to orbit, scroll or pinch to zoom.",
  meshes=lanes, ctr=[170, 690],
  colors=dict(pf="wood", holes="hole", cups="dark", guides="red", posts="red", bI="green", bS="green", bU="green", tray="dark", ball="steel"),
  pre=["cups", "guides", "posts", "tray"],
  labels=[["I", [130, 675], 28], ["S", [170, 675], 28], ["U", [210, 675], 28], ["lanes hub tray", [256, 700], -25]],
  views=dict(top=[0, 200, 230], under=[0, 200, 230], side=[160, 80, 160]),
  bench={"bI": 50, "bS": 50, "bU": 50}, fire=[["ball", 0, -60, 0]],
  steps=[
   dict(title="What you are building", view="top", show=["ball"], hi=["cups"], labels=True,
        t="The black <b>cups</b> in the 3 top lanes are already in. Under each one goes a <b>sensor board</b>: its little black head pushes up into the cup and looks through the slot. A ball rolling down the lane passes over it and the game scores the letter. Press <b>Fire</b> to see a ball roll through lane S."),
   dict(title="Bench: solder the wires", view="top", show=["bI", "bS", "bU"], hi=["bI", "bS", "bU"], bench=True,
        t="3 boards. On each, solder to the header pins: <b>DO</b> = <b>Cat6 blue</b>, <b>VCC</b> = <b>Cat6 orange</b>, <b>GND</b> = <b>Cat6 brown</b>. <b>AO</b> gets nothing. Heat shrink on each pin (slide it on first). Lengths: <b>I</b> blue 44\", orange + brown 18\"; <b>S</b> blue 42\", orange + brown 16\"; <b>U</b> blue 38\", orange + brown 14\". Tape-flag each blue's far end: <b>I → S1-9</b>, <b>S → S1-10</b>, <b>U → S2-3</b>, and tape the boards I, S, U."),
   dict(title="Bench: power LED check", view="top", show=["bI", "bS", "bU"], hi=["bI", "bS", "bU"], bench=True,
        t="Before they go in: each board's <b>power LED</b> must light on 3.3 V. Easiest with the machine: power off, push the orange and brown ends of one board into a free port of the <b>P</b> and <b>N</b> hubs at the station (or the lanes hub), power on, look, power off. Dark = dead board, swap it for a spare. Do all 3."),
   dict(title="Flip: boards under the cups", view="under", flip=True, show=["bI", "bS", "bU"], hi=["bI", "bS", "bU"], labels=True,
        t="Flip the board. From below, push each board's <b>head up into its cup</b> until the board lies <b>flat on the wood</b>. The board points toward the <b>back edge</b> (header pins and wires toward the back), <b>pot facing you</b>. The head sits across the board's width, so it lines up with the cup's slot, which runs across the lane. <b>No screw</b> through the board's hole (a metal screw shorted and burned out the saucer board). Hold each with a tiny dab of hot glue on one edge for now; the real glue comes after the test."),
   dict(title="Wires", view="under", flip=True, show=[], hi=["bI", "bS", "bU", "tray"], labels=True,
        t="Run each board's wires straight back to the <b>top-lanes run</b> behind the cups, then along it to the right. <b>Orange</b> from each board into the <b>P</b> side of the <b>lanes hub</b> tray (about 27\" up, 10\" in), <b>brown</b> into its <b>N</b> side (3 wires each side). The 3 <b>blues</b> continue down the run toward the plugs: <b>I → S1 pin 9</b>, <b>S → S1 pin 10</b>, <b>U → S2 pin 3</b>. Tie at each mount you pass. Keep wires off the heads and the pots."),
   dict(title="Test", view="top", flip=False, show=["ball"], hi=["ball", "cups"], fire=True,
        t="Power on: all 3 <b>power LEDs</b> on (if one is dark, power off and check its wires). Test mode (hold <b>START</b> at power-on until the flippers work), Serial Monitor or wireless console open. Set a ball on each cup: the console should show <b>lane I</b> / <b>lane S</b> / <b>lane U CLOSED</b>, and <b>open</b> when you lift it. Then roll a ball down each lane by hand, slow and fast: one CLOSED each time. A sensor that misses or chatters: turn its pot a little (faces you from below). When all 3 read right: <b>2 dabs of hot glue</b> on each board's edges, off the IR head and the pot."),
  ],
  parts="""<li>Already in: 3 black <code>ir_cup</code> (slots across the lane)</li>
<li>3 TCRT5000 boards (whole, as bought) + a spare</li>
<li>Hot glue (no screws)</li>""",
  wires=[("irI Cat6 blue", "plug S1 pin 9", 44), ("irS Cat6 blue", "plug S1 pin 10", 42), ("irU Cat6 blue", "plug S2 pin 3", 38),
         ("3 × 3.3V Cat6 orange (I / S / U)", "lanes hub, P side", 18), ("3 × gnd Cat6 brown (I / S / U)", "lanes hub, N side", 18)])
GUIDES["lanes"]["wires"][3:] = [("3.3V Cat6 orange: I 18, S 16, U 14", "lanes hub, P side", 18), ("gnd Cat6 brown: I 18, S 16, U 14", "lanes hub, N side", 18)]

# ------------------------------------------------------------------ C / Y standup targets
# Built + ball-tested on the bench (v2 bridged housing, NO springs). Final colour prints: housing gold,
# faces + clamps cardinal; sleeves from the bench. Everything fixes from the TOP (left F rail under x < 17.5).
# Pivots: Y (8.5, 334), C (7.25, 505); arm z 16..22, sleeve 6.3 tall + 1.2 flange.
def S(n, M=None):
    m = trimesh.load(os.path.join(ROOT, "stl", n + ".stl"))
    if M is not None: m.apply_transform(M)
    return m
def sleeve_at(x, y):
    m = S("target_sleeve"); m.apply_translation([x, y, 23.5]); return m
targets = {"pf": pf, "holes": hl,
           "housing": load("target_housing"),
           "leafC": load("hw_target_leaf_C"), "leafY": load("hw_target_leaf_Y"),
           "clampC": load("target_clamp_C"), "clampY": load("target_clamp_Y"),
           "faceC": load("target_face_C"), "faceY": load("target_face_Y"),
           "sleeves": cat([sleeve_at(8.5, 334), sleeve_at(7.25, 505)]),
           "inserts": cat([trimesh.creation.cylinder(radius=2.8, height=5, sections=16).apply_translation([x, y, 13.5]) for x, y in ((8.5, 334), (7.25, 505))]),
           "slings": cat([load("sling_body_left"), load("sling_cover_left")]),
           "ball": ball(60, 425, 9.525)}
GUIDES["targets"] = dict(
  title="Targets Install", h1="Standup targets C and Y",
  intro="The C and Y targets against the left side wall. One printed housing holds both. Each face is on a pivoting arm: a hit swings it back onto a hard stop, and a nub on its back presses a leaf switch lying in the housing. Same design that passed its ball test on the bench: no springs, the switch blade returns the face. All screws go in from the <b>top</b> (the left side rail is under this edge). Drag to orbit, scroll or pinch to zoom.",
  meshes=targets, ctr=[30, 420],
  colors=dict(pf="wood", holes="hole", housing="gold", leafC="steel", leafY="steel", clampC="red", clampY="red", faceC="red", faceY="red", sleeves="white", inserts="gold", slings="gold", ball="steel"),
  pre=["slings"],
  labels=[["C", [16, 425], 30], ["Y", [16, 370], 30], ["C switch", [5, 460], 20], ["Y switch", [5, 378], 20]],
  views=dict(top=[170, 120, 260], under=[170, 120, 260], side=[200, 0, 150]),
  bench={"housing": 50, "leafC": 50, "leafY": 50, "inserts": 50, "clampC": 50, "clampY": 50, "faceC": 50, "faceY": 50, "sleeves": 50}, fire=[["ball", -30, 0, 0]],
  steps=[
   dict(title="What you are building", view="top", show=["housing", "leafC", "leafY", "clampC", "clampY", "faceC", "faceY", "sleeves", "ball"], hi=[], labels=True,
        t="The gold <b>housing</b> lies along the left side wall. In it lie 2 <b>leaf switches</b> (the 2 spare Marco switches from the sling order), each held down by a <b>clamp</b>. The 2 <b>faces</b> (C above, Y below) swing on arms. A ball hitting a face pushes it back, its nub closes the switch, and the blade springs it back out. Press <b>Fire</b>."),
   dict(title="Bench: switch wires", view="top", show=["leafC", "leafY"], hi=["leafC", "leafY"], bench=True,
        t="Each switch: solder 2 wires to the <b>2 back tabs</b> (the tabs at the end away from the blades), one per tab, heat shrink on each. <b>C</b>: <b>Cat6 blue 38\"</b> + <b>Cat6 brown 18\"</b>. <b>Y</b>: <b>Cat6 blue 38\"</b> + <b>Cat6 brown 16\"</b>. Either tab can take either wire. Snip off the <b>side tab</b> (mechanical only), the same as on the bench. Tape-flag the blues' far ends <b>C → S1-7</b>, <b>Y → S1-8</b>. If your bench switches still have wires on and they're long enough, keep them."),
   dict(title="Bench: 2 inserts", view="top", show=["housing", "inserts"], hi=["inserts"], bench=True,
        t="Press an <b>M3 heat-set insert</b> into the top of each round <b>pivot boss</b> on the housing, flush. (This is the new gold housing, so its bosses are empty.)"),
   dict(title="Housing down", view="top", show=["housing", "inserts"], hi=["housing"], drop=["housing", "inserts"],
        t="Set the housing on its spot against the left side wall (its holes line up with the 4 pilots already drilled). Drive <b>4 × #4 × ½\" flat heads</b> down through it. Snug: it's plastic."),
   dict(title="Switches in", view="top", show=["leafC", "leafY", "clampC", "clampY"], hi=["leafC", "leafY", "clampC", "clampY"],
        t="Feed each switch's 2 wires <b>down its own ¼\" hole</b> at the switch's tab end (they're drilled at 45°, so push the wires in angled toward the wall). Lay the switch in its pocket: stack against the back wall, blades through the end-wall slot, long blade toward the playfield. Then the <b>clamp</b> over it: <b>2 × #6 × ¾\" pan heads</b> through the clamp and the housing into the pilots. The clamp's sloped rib pushes the stack back against the wall as you tighten. The front hole (by Y's lower end) stays empty: the ramp sensor's lead goes there later."),
   dict(title="Faces on", view="top", show=["faceC", "faceY", "sleeves"], hi=["faceC", "faceY", "sleeves"],
        t="If an arm's pivot hole is rough, clean it with a <b>15/64\" bit</b> turned by hand, and sand any blobs off the sleeve. Lower each face <b>straight down</b> over its boss (the nub's slope pushes the long blade aside), put a <code>target_sleeve</code> in the arm's ring, <b>flange up</b>, and an <b>M3×16</b> down through the sleeve into the insert. Tighten it: the sleeve is 0.3 mm taller than the arm, so the arm still swings freely. <b>Hand check:</b> push each face in: it swings back, clicks, and springs out on its own."),
   dict(title="Wires underneath", view="under", flip=True, show=[], hi=["housing"],
        t="Flip the board. The 4 wires come out of the 45° holes just inside the left side rail. Run them along the <b>left edge run</b> with the other wires there (tie at each mount). <b>Browns</b> into free ports of <b>hub G</b> (port plan). <b>Blues</b> to <b>plug S1 pin 7</b> (C) and <b>pin 8</b> (Y)."),
   dict(title="Test", view="top", flip=False, show=["ball"], hi=["faceC", "faceY", "ball"], fire=True,
        t="Test mode, console open. Push each face lightly: the console should show <b>target C CLOSED</b> then <b>open</b> as it springs back (and the same for Y). Then roll and throw a ball at each face, soft to hard: one CLOSED per hit, face comes back every time, and a hard hit stops on the housing, not on the switch. A face that doesn't trigger: bend its long blade a hair toward the face."),
  ],
  parts="""<li>Printed (final): <code>target_housing</code> (gold), <code>target_face_C</code>, <code>target_face_Y</code>, <code>target_clamp</code> ×2 (cardinal); 2 × <code>target_sleeve</code> (from the bench build)</li>
<li>2 Marco leaf switches (side tab snipped)</li>
<li>2 M3 heat-set inserts + 2 × M3×16</li>
<li>4 × #4 × ½" flat head (housing), 4 × #6 × ¾" pan head (clamps)</li>
<li>15/64" bit only if a pivot hole is rough (turned by hand)</li>""",
  wires=[("swC Cat6 blue", "plug S1 pin 7", 38), ("swC gnd Cat6 brown", "hub G", 18), ("swY Cat6 blue", "plug S1 pin 8", 38), ("swY gnd Cat6 brown", "hub G", 16)])

# ------------------------------------------------------------------ spinner
# Walls at x 247..256.4 / 290.6..300, lane y 430..550; flag on the axle at (273.5, 490); wall screws (251/296, 445/527.5)
# M3 into inserts; hall wire hole 5/32" at (253.2, 490). Flag must be the 33.2 mm reprint (the 34.5 one rubs the 693ZZ
# shields); reprint not recorded as done.
flag = load("spinner_flag", Mxy(273.5, 490))
fv = flag.vertices[np.abs(flag.vertices[:, 0] - 273.5) > 16.5]
AXZ = float((fv[:, 2].min() + fv[:, 2].max()) / 2)
axle = trimesh.creation.cylinder(radius=1.5, height=58, sections=16)
axle.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])); axle.apply_translation([273.5, 490, AXZ])
spinner = {"pf": pf, "holes": hl,
           "wallL": load("spinner_wall_left"), "wallR": load("spinner_wall_right"),
           "flag": flag, "axle": axle,
           "hall": bx(256.4, 487.5, AXZ - 9, 258, 492.5, AXZ - 5),
           "ball": ball(273.5, 445, 9.525)}
GUIDES["spinner"] = dict(
  title="Spinner Install", h1="Spinner",
  intro="The spinner: a gold flag on 2 bearings between 2 walls. A ball through the lane flips it round; a magnet sealed in the flag passes a hall sensor in the left wall once per turn and the game counts every spin. Same parts as bench test B4. Do it <b>before the ramp</b>: the ramp's outer wall ends up right next to the left wall. Drag to orbit, scroll or pinch to zoom.",
  meshes=spinner, ctr=[273.5, 490],
  colors=dict(pf="wood", holes="hole", wallL="red", wallR="red", flag="gold", axle="steel", hall="dark", ball="steel"),
  pre=[], labels=[["left wall (sensor)", [251, 545], 40], ["right wall", [296, 545], 40], ["flag", [273.5, 490], 45]],
  views=dict(top=[0, 170, 170], under=[0, 170, 170], side=[160, 60, 90]),
  bench={"wallL": 60, "wallR": 60, "flag": 60, "hall": 60}, fire=[["ball", 0, 110, 0]],
  steps=[
   dict(title="What you are building", view="top", show=["wallL", "wallR", "flag", "axle", "ball"], hi=[], labels=True,
        t="Two walls make a short lane. The <b>flag</b> hangs between them on an <b>M3 axle</b> running through 2 bearings in its hub. A ball running up the lane spins it. Press <b>Fire</b>."),
   dict(title="Bench: the right flag", view="top", show=["flag"], hi=["flag"], bench=True,
        t="Use the <b>33.2 mm wide</b> flag (measure across the hub ends). The 34.5 mm one you measured rubs the bearing shields. If the 33.2 isn't printed yet, print <code>spinner_flag.stl</code> first: gold, P1S, <b>0.4 nozzle</b>, supports OFF, 5 mm brim, <b>pause at ~32.4 mm</b>. At the pause: a drop of CA in the round magnet pocket, magnet in with its <b>south face up</b> (the face that switched the sensor in B4), press down, wait a minute; a drop of CA in the long pocket and a <b>15 mm piece of the 8 mm rod</b> pushed to the bottom; resume."),
   dict(title="Bench: bearings", view="top", show=["flag"], hi=["flag"], bench=True,
        t="Tap a <b>693ZZ bearing</b> into each end of the flag's hub, flush (reuse the 2 from the old flag). Spin the flag on a 3 mm screw held in your fingers: it should coast."),
   dict(title="Bench: sensor + inserts", view="top", show=["wallL", "wallR", "hall"], hi=["wallL", "wallR", "hall"], bench=True,
        t="If your bench left wall still has its sensor glued in with long enough wires, keep it. Otherwise: A3144 legs cut to <b>8 mm</b> below the body; solder (flat printed face toward you, legs down) <b>left leg</b> = <b>Cat6 orange-white 22\"</b> (+5 V), <b>middle</b> = <b>Cat6 brown-white 22\"</b> (ground), <b>right</b> = <b>Cat6 blue 24\"</b> (signal); heat shrink each. Seat it in the left wall's pocket, <b>printed face toward the lane</b>, joints in the bay below, dab of hot glue. Flag the blue <b>S2-10</b>. Press <b>2 M3 inserts</b> into each wall's base (4), flush."),
   dict(title="Walls down", view="top", show=["wallL", "wallR", "hall"], hi=["wallL", "wallR"], drop=["wallL", "wallR", "hall"],
        t="Feed the sensor's 3 wires down the <b>small hole</b> beside the left wall's spot as you lower the left wall on. Set the right wall on its holes. Flip and drive <b>M3×25 + washer</b> up into each insert (2 per wall). Snug only."),
   dict(title="Axle", view="side", show=["flag", "axle"], hi=["flag", "axle"],
        t="Hold the flag between the walls with its <b>magnet end</b> (the bump above the hub) toward the <b>left wall</b>; at rest the bump is on top. Push an <b>M3×60 countersunk</b> screw in from the <b>left</b>, through the left wall, both bearings and the right wall. <b>Nylon lock nut</b> on the right, snug. The small cone on each wall presses only the bearing's inner ring, so the flag still spins free with the nut snug. <b>Hand check:</b> flick it: it coasts several turns and always ends hanging straight down."),
   dict(title="Wires underneath", view="under", flip=True, show=[], hi=["wallL"],
        t="Flip. The 3 sensor wires come out of the small hole under the left wall. Take them to the <b>upper cross run</b> just below and along to the hubs: <b>orange-white</b> into a free port of <b>hub V</b>, <b>brown-white</b> into <b>hub K</b> (the 5 V hubs, not P/N: this sensor runs on 5 V). <b>Blue</b> to <b>plug S2 pin 10</b>. Tie at each mount."),
   dict(title="Test", view="top", flip=False, show=["ball"], hi=["flag", "ball"], fire=True,
        t="Test mode, console open. Flick the flag round once: the console should show <b>spinner +1</b> (new firmware line, flashed when you power on). Flick it hard: the count goes up once per turn, never on a swing that falls back. Then shoot balls up through the lane by hand. No count at all: the magnet's south face may be facing the wrong way; check that before you take anything apart."),
  ],
  parts="""<li>Printed: <code>spinner_wall_left</code>, <code>spinner_wall_right</code> (cardinal); <code>spinner_flag</code> <b>33.2 mm wide</b> (gold, with magnet + rod sealed in)</li>
<li>2 × 693ZZ bearings (3 × 8 × 4), from the old flag</li>
<li>A3144 hall sensor (from bench test B4)</li>
<li>4 M3 inserts + 4 × M3×25 + 4 M3 washers</li>
<li>1 × M3×60 countersunk + 1 M3 nylon lock nut</li>""",
  wires=[("spin Cat6 blue", "plug S2 pin 10", 24), ("spin +5 Cat6 orange-white", "hub V", 22), ("spin gnd Cat6 brown-white", "hub K", 22)])

# ------------------------------------------------------------------ spinning disc
# Disc (190, 378), 2-1/2" hole; mount 2 x #6 x 1/2" into the drilled pilots (x +-40). Motor + strap passed.
# Motor Wago pair scratchpad disc_wago.py (obs map + holes.py round holes + tie mounts/hubs, 3 mm margin):
# nearest clear spot to the motor's end that isn't on a trunk = (188, 428), long side along x.
MD = Mxy(190, 378)
disc = {"pf": pf, "holes": hl,
        "disc": load("disc", MD), "mount": load("disc_motor_mount", MD),
        "strap": S("disc_motor_strap", MD),
        "motor": cat([bx(184, 373, -43.3, 196, 383, -19.5), trimesh.creation.cylinder(radius=1.5, height=9, sections=12).apply_translation([190, 378, -14])]),
        "wago": wago_pair(188, 428)}
GUIDES["disc"] = dict(
  title="Disc Install", h1="Spinning disc",
  intro="The spinning disc in the middle of the playfield: a cardinal disc with the gold spiral, on a small N20 gear motor underneath. It must turn <b>counter-clockwise seen from above</b> (the spiral's arms trail behind). The motor and its mount already passed their fit test. Drag to orbit, scroll or pinch to zoom.",
  meshes=disc, ctr=[190, 380],
  colors=dict(pf="wood", holes="hole", disc="red", mount="dark", strap="dark", motor="steel", wago="white"),
  pre=[], labels=[["disc", [190, 378], 25]],
  views=dict(top=[0, 160, 150], under=[0, 160, 150], side=[170, 50, 70]),
  bench={"mount": 70, "strap": 70, "motor": 70}, fire=[],
  steps=[
   dict(title="What you are building", view="top", show=["disc"], hi=["disc"], labels=True,
        t="The disc sits in the 2½\" hole, its top flush with the playfield and a hair of gap all round. It's pressed onto the shaft of the motor, which hangs in a printed <b>mount</b> screwed under the hole. In a game: still during play, a slow turn now and then in attract, and jumping between 30/40/50% during multiball."),
   dict(title="Bench: motor leads", view="top", show=["mount", "strap", "motor"], hi=["motor"], bench=True,
        t="The motor is already clamped in its mount by the strap (from the fit test). Solder a <b>6\" Cat6 lead</b> to each of the motor's 2 tabs (any 2 colours), heat shrink. No diode on the motor itself: it goes in the Wagos, so you can swap the leads if it spins the wrong way."),
   dict(title="Flip: mount under the hole", view="under", flip=True, show=["mount", "strap", "motor"], hi=["mount"],
        t="Flip the board. Set the mount under the disc hole, shaft up through the hole, its 2 ears on the 2 pilots already drilled. Drive <b>2 × #6 × ½\" pan heads</b>."),
   dict(title="Motor Wagos", view="under", flip=True, show=["wago"], hi=["wago"],
        t="<b>2 three-way Wagos</b> with a <b>1N5408 diode</b> across them, like the coils. <b>Red Wago</b>: one motor lead + the diode's <b>stripe</b> + <b>red DM+ 14\"</b>. <b>Other Wago</b>: the other motor lead + the diode's plain end + <b>black DM- 24\"</b>. Glue the pair flat at <b>UP 16 ⅞\", IN 7 ⅜\"</b> (front edge / left edge), long side along the front edge, just behind the disc hole (toward the back edge). Red into a free port of <b>hub A</b> (port plan: DM+), black to <b>plug L pin 4</b>."),
   dict(title="Disc on", view="top", flip=False, show=["disc"], hi=["disc"],
        t="Board right side up. Press the disc onto the shaft (its D-flat lines up with the flat in the disc's hole) until its <b>top is flush</b> with the playfield. Support the motor from below with your other hand while you press. Spin it by hand: it turns smoothly, the gap is even all round, and the rim doesn't touch the mount."),
   dict(title="Test", view="top", flip=False, show=[], hi=["disc"],
        t="Test mode, hands clear. Type <b>d 30</b> for a few seconds. Watch from above: it must turn <b>counter-clockwise</b>. If it turns clockwise: power off, swap the 2 <b>motor</b> leads between the Wagos (the diode and the red/black wires stay where they are), and run it again. Then <b>d 50</b> (the most it ever runs): smooth, no wobble, no rubbing noise. Then <b>d 0</b>."),
  ],
  parts="""<li>Already done: N20 motor clamped in <code>disc_motor_mount</code> by <code>disc_motor_strap</code> (2 × M3×8 into the ear inserts)</li>
<li>Printed: the multicolour <code>disc</code> (cardinal + gold spiral)</li>
<li>1 1N5408 diode + 2 three-way Wagos</li>
<li>2 × #6 × ½" pan head (mount)</li>
<li>2 × 6" Cat6 leads (motor tabs to the Wagos)</li>""",
  wires=[("DM+ red 16 AWG", "hub A, port DM+", 14), ("DM- black 16 AWG", "plug L pin 4", 24), ("2 motor leads, Cat6", "motor tabs → the 2 Wagos", 6)])

# ------------------------------------------------------------------ ramp
# 4 printed pieces (gold 1/3, cardinal 2/4, all printed) glued on their lap plates IN PLACE on the playfield.
# Entrance: 2 M3 inserts, M3x25 + washer from below at (215.1/237.1, 504.3). Legs: M3 insert in each foot, M3x50 + washer
# up through the playfield + the top-lane guide's full-height hole at (110/150, 682). Cup pad rests on the left sling cover.
# ARM TABS (ramp_3 y 482.5, ramp_4 y 333): found (scratchpad arm_access.py): the screw hole is only 3.0 mm
# under the arm, so a #6 pan head (r 3.3) can't seat and no driver fits; ramp_4's also lines up with the Y target's
# pivot screw head. Tabs rest against the side panel, no screws, until the arm fastening is redesigned.
# Ramp IR: head on a 4-wire lead in the drop-tube pocket (front, HEAD_ANG -90): pocket centre (47, 298.6, 26).
# Lead: cup -> cabinet side -> housing front 45 deg hole (6, 326) -> board under at harness spot (47, 344): board x 40.2..54,
# y 333..364, header toward the front edge; checked vs obs.pkl + holes.py (nearest: LED holder Y 8 mm). Wires from the
# harness (irR 744 mm -> 38", 3.3V/gnd 284 mm -> 18").
ramp_ins = cat([trimesh.creation.cylinder(radius=2.8, height=5.7, sections=16).apply_translation([x, y, z]) for x, y, z in
                [(215.1, 504.3, 2.85), (237.1, 504.3, 2.85), (110, 682, 24.85), (150, 682, 24.85)]])
ramp = {"pf": pf, "holes": hl,
        "r1": load("ramp_1"), "r2": load("ramp_2"), "r3": load("ramp_3"), "r4": load("ramp_4"),
        "ctx": cat([load("toplane_guide"), load("spinner_wall_left"), load("spinner_wall_right"), load("post"), load("inlane_left"), load("arc_left")]),
        "targets": cat([load("target_housing"), load("target_face_C"), load("target_face_Y")]),
        "sling": cat([load("sling_body_left"), load("sling_cover_left")]),
        "inserts": ramp_ins,
        "head": bx(42, 296.8, 23.3, 52, 300.5, 28.7),
        "board": ir_board(40.2, 333),
        "ball": ball(47, 318, 40)}
GUIDES["ramp"] = dict(
  title="Ramp Install", h1="Cyclone ramp",
  intro="The ramp: 4 printed pieces glued into one. It starts flat on the playfield beside the spinner, climbs and U-turns over the top lanes, runs down the left side and ends in a round cup that drops the ball into the left inlane. A sensor in the tube under the cup counts every made ramp. Drag to orbit, scroll or pinch to zoom.",
  meshes=ramp, ctr=[125, 490],
  colors=dict(pf="wood", holes="hole", r1="gold", r2="red", r3="gold", r4="red", ctx="red", targets="gold", sling="gold", inserts="gold", head="blue", board="green", ball="steel"),
  pre=["ctx", "targets", "sling"],
  labels=[["1 entrance", [226, 520], 30], ["2 U-turn", [130, 670], 75], ["3", [40, 560], 70], ["4 cup", [47, 330], 55]],
  views=dict(top=[0, 520, 430], under=[0, 520, 430], side=[330, 230, 260], cup=[-60, 230, 430]),
  bench={"r1": 60, "r2": 60, "r4": 60, "inserts": 60, "head": 60}, fire=[["ball", 0, 0, -32]],
  steps=[
   dict(title="What you are building", view="top", show=["r1", "r2", "r3", "r4", "ball"], hi=[], labels=True,
        t="Four pieces: <b>1</b> (gold) the entrance next to the spinner, <b>2</b> (cardinal) the climb and U-turn, <b>3</b> (gold) the run down the left side, <b>4</b> (cardinal) the cup. Each piece has a flat <b>lap plate</b> under its far end; the next piece sits on it. The ramp is screwed down at the entrance (2 screws) and at 2 legs that stand on the top-lane guides; the cup rests on the left sling cover. Press <b>Fire</b>: the ball drops through the cup's tube, past the sensor, into the inlane."),
   dict(title="Bench: 4 inserts", view="top", show=["r1", "r2", "inserts"], hi=["inserts"], bench=True,
        t="Press an <b>M3 heat-set insert</b> flush into the bottom of each of the 2 round <b>bosses under piece 1's entrance</b>, and into the bottom of each of piece 2's <b>2 legs</b>. 4 in all. Let them cool before anything sits on them."),
   dict(title="Bench: sensor head on a lead", view="cup", show=["r4", "head"], hi=["head"], bench=True,
        t="Same as the trough heads. Take one IR board, mark the side of the head's clear eye on the board edge, <b>cut the head off at mid-leg</b> (stubs stay on the board). Solder <b>4 Cat6 wires, 12\" each</b>, head leg to its own stub: marked side = <b>orange</b> (leg nearer the pins) and <b>orange-white</b>; other side = <b>green</b> and <b>green-white</b>. Heat shrink every joint. If your ramp bench-test head is already on a lead of 10\" or more, use that one."),
   dict(title="Bench: head into the cup", view="cup", show=["r4", "head"], hi=["head"], bench=True,
        t="Piece 4 upside down. The tube under the cup has a pocket on its <b>front</b> (the side toward the flippers). Push the head in <b>eyes first</b>, until they sit at the small window into the tube. A dab of hot glue behind it (the fit is a little loose: that's expected from the bench test). Lead pointing out of the pocket."),
   dict(title="Bench: board wires", view="under", flip=True, show=["board"], hi=["board"], bench=True,
        t="On the IR board's header: <b>DO</b> = <b>Cat6 blue 38\"</b>, <b>VCC</b> = <b>orange 18\"</b>, <b>GND</b> = <b>brown 18\"</b>; <b>AO</b> gets nothing. Heat shrink each pin. Tape-flag the blue's far end <b>RAMP → S2-6</b>."),
   dict(title="Dry fit", view="side", show=["r1", "r2", "r3", "r4"], hi=["r1", "r2", "r3", "r4"], drop=["r1", "r2", "r3", "r4"],
        t="No glue yet. Set the pieces on the playfield in order: <b>1</b> with its 2 bosses over the 2 holes by the spinner; <b>2</b> with its legs on the <b>2 middle top-lane guides</b>; <b>3</b>; <b>4</b> with its pad on the <b>left sling cover</b>. Feed the sensor lead toward the left side wall. Each piece's end sits on the previous piece's lap plate and butts square against it. <b>Check</b>: the floor is smooth across every joint (a lip, if any, steps <b>down</b> in the ball's direction); piece 1 doesn't touch the spinner; the 2 arm tabs (pieces 3 and 4) just touch the left side panel."),
   dict(title="Glue the 3 joints", view="side", show=[], hi=["r2", "r3", "r4"],
        t="Leave everything in place. At each joint lift the upper piece's end a little, put <b>medium CA</b> (or 5-minute epoxy) on the lap plate, set it back down butted tight, and hold it 30 seconds. Do the joints <b>1–2</b>, then <b>2–3</b>, then <b>3–4</b>. Let the CA set 10 minutes before you move the ramp."),
   dict(title="Screws from below", view="under", flip=True, show=["inserts"], hi=["inserts"],
        t="Two strips of painter's tape over the entrance and the cup so the ramp can't slide, then raise the playfield the way you always do. Keep it centred: the arm tabs ride close to the side panel. Entrance: <b>2 × M3×25 + washer</b> up into the 2 inserts. Legs: <b>2 × M3×50 + washer</b> up through the empty full-height hole in each of the 2 middle guides, into the leg inserts. Snug only: it's plastic."),
   dict(title="Sensor lead down", view="top", flip=False, show=[], hi=["r4", "targets"],
        t="Playfield back down, tape off. Run the sensor lead from under the cup to the <b>left side panel</b>, then down the panel to the <b>front end of the target housing</b>, and push it down the <b>front ¼\" hole</b> there (the empty one by the Y target's lower end). Keep the lead <b>in front of the Y face</b> (toward the flippers) and tight to the panel, so it never touches the face when it swings. A dab of hot glue on the cup underside and one on the panel hold it."),
   dict(title="Board underneath", view="under", flip=True, show=["board"], hi=["board"],
        t="Flip the board. The lead comes out of the 45° hole just inside the left side rail. Solder its 4 wires to the 4 head stubs on the board: <b>orange</b> to the marked side's stub nearer the pins, and so on, colour for colour. Heat shrink. <b>No screw</b> through the board. Glue it flat with <b>2 dabs of hot glue</b> on its edges, pot facing you, header pins toward the <b>front edge</b>, its hole centre at <b>UP 13 ⅜\", IN 1 ⅞\"</b> (front edge / left edge). Spot checked clear of parts, holes and wire runs. Run the 3 wires to the <b>left edge run</b> just beside it: <b>orange</b> into <b>hub P</b>, <b>brown</b> into <b>hub N</b>, <b>blue</b> to <b>plug S2 pin 6</b>. Tie at each mount, slack coiled at the board."),
   dict(title="Arm tabs: no screws yet", view="side", flip=False, show=[], hi=["r3", "r4"],
        t="The 2 arm tabs stay <b>unscrewed</b> for now. Their screw holes sit only 3 mm under the arm, so a #6 head barely seats and a straight screwdriver doesn't fit: screwing them is optional. The side panel already stops the ramp moving left, the entrance and legs hold it, and the cup sits on the sling cover: fine for testing and playing."),
   dict(title="Test", view="cup", flip=False, show=["ball"], hi=["ball", "r4"], fire=True,
        t="Test mode, console open. Drop a ball into the cup by hand: the console should show <b>switch ramp CLOSED</b> then <b>open</b>, once per ball, and the ball rolls down the left inlane. Then roll balls up the ramp from the entrance, slow to fast: every made ramp counts once, a fast ball stays in round the U-turn, and a ball too slow to make it rolls back out cleanly. No count at all: the first suspect is the board's pot (sensitivity)."),
  ],
  parts="""<li>Printed: <code>ramp_1</code>, <code>ramp_3</code> (gold), <code>ramp_2</code>, <code>ramp_4</code> (cardinal)</li>
<li>4 M3 heat-set inserts; 2 × M3×25 + 2 × M3×50, each with an M3 washer</li>
<li>Medium CA (or 5-minute epoxy), painter's tape, hot glue</li>
<li>1 IR board (TCRT5000), head cut onto a 4-wire lead</li>""",
  wires=[("irR Cat6 blue", "plug S2 pin 6", 38), ("irR 3.3V Cat6 orange", "hub P", 18), ("irR gnd Cat6 brown", "hub N", 18), ("head lead, 4 Cat6", "head legs → board stubs", 12)])

# ------------------------------------------------------------------ insert lights
# 9 WS2812B strip pieces in insert_led_holder(s), one chain. Route + order worked out (scratchpad ledmap.py):
# obs.pkl machine parts + hub trays + trough boards B1-B4; every holder/route >= 8 mm from parts (Y holder 8 from the ramp
# IR board, saucer holder 2.5 from the cup flange = the trimmed design). Lane holders turned 90 deg: along x the
# 36 mm holders at 34 mm spacing overlapped. The vertical run to the lanes uses the 54 mm gap between the sling coils
# at x 189. Firmware enum reordered to match. Pops: no holder yet, at the chain end in firmware.
LZ = UNDER - 3.6
LED_SPOTS = [("SAUCER", 338, 438, 0, True), ("SPINNER", 273.5, 390, 0, False), ("RAMP", 226, 440, 0, False), ("C", 80, 425, 0, False),
             ("Y", 80, 370, 0, False), ("I", 155, 190, 90, False), ("S", 189, 190, 90, False), ("U", 223, 190, 90, False), ("SHOOT AGAIN", 189, 52, 0, False)]
def holder_at(x, y, deg, saucer):
    m = trimesh.load(os.path.join(ROOT, "stl", "insert_led_holder_saucer.stl" if saucer else "insert_led_holder.stl"))
    m.apply_transform(Mxy(x, y, deg)); m.apply_translation([0, 0, LZ]); return m
def tube(pts, z=UNDER - 3.0, r=1.6):
    parts = []
    for a, b in zip(pts, pts[1:]):
        p0, p1 = np.array([a[0], a[1], z]), np.array([b[0], b[1], z])
        if np.linalg.norm(p1 - p0) < 0.1: continue
        parts.append(trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=10))
    for p in pts:
        s = trimesh.creation.icosphere(subdivisions=1, radius=r); s.apply_translation([p[0], p[1], z]); parts.append(s)
    return cat(parts)
LED_ROUTES = {
 "feed": [(250, 420), (250, 415), (362, 415), (362, 438), (356, 438)],          # data from the plug drop
 "pwr": [(330, 318), (362, 330), (362, 436)],                                   # +5 / gnd from hubs V + K
 "h1": [(320, 438), (310, 438), (310, 390), (291.5, 390)],                        # saucer -> spinner
 "h2": [(255.5, 390), (250, 390), (250, 440), (244, 440)],                        # spinner -> ramp
 "h3": [(208, 440), (208, 452), (98, 452), (98, 425)],                            # ramp -> C
 "h4": [(62, 425), (55, 425), (55, 370), (62, 370)],                              # C -> Y
 "h5": [(98, 370), (98, 330), (189, 330), (189, 218), (155, 218), (155, 208)],    # Y -> I (between the sling coils)
 "h6": [(155, 172), (155, 166), (189, 166), (189, 172)],                          # I -> S
 "h7": [(189, 208), (189, 214), (223, 214), (223, 208)],                          # S -> U
 "h8": [(223, 172), (223, 162), (158, 162), (158, 62), (171, 52)],                # U -> shoot again
}
lights = {"pf": pf, "holes": hl,
          "ins": cat([load("insert", Mxy(x, y)) for _, x, y, _, _ in LED_SPOTS]),
          "glow": cat([trimesh.creation.cylinder(radius=9.4, height=0.6, sections=24).apply_translation([x, y, 0.4]) for _, x, y, _, _ in LED_SPOTS]),
          "holders": cat([holder_at(x, y, d, s) for _, x, y, d, s in LED_SPOTS]),
          "ctx": cat([load(n) for n in ("saucer_cup",) if os.path.exists(os.path.join(P, n + ".stl"))] + [bx(85, 233, UNDER - 40, 162, 269, UNDER), bx(216, 233, UNDER - 40, 293, 269, UNDER)]),
          "feed": tube(LED_ROUTES["feed"]), "pwr": tube(LED_ROUTES["pwr"], z=UNDER - 6.0),
          "chain": cat([tube(LED_ROUTES["h%d" % k]) for k in range(1, 9)]),
          "ball": ball(338, 470, 9.525)}
GUIDES["lights"] = dict(
  title="Insert Lights Install", h1="Insert lights",
  intro="One WS2812B LED under each of the 9 inserts, all on one chain: data comes in from <b>plug L pin 2</b>, +5 V and ground from <b>hubs V and K</b>, and each LED passes the data on to the next. Order: <b>saucer → spinner → ramp → C → Y → I → S → U → shoot again</b>. The pop lights come later (no holder yet). Drag to orbit, scroll or pinch to zoom.",
  meshes=lights, ctr=[200, 300],
  colors=dict(pf="wood", holes="hole", ins="white", glow="gold", holders="white", ctx="red", feed="blue", pwr="copper", chain="green", ball="steel"),
  pre=["ins"],
  labels=[[n, [x, y], 22] for n, x, y, _, _ in LED_SPOTS] + [["from plug L", [250, 415], -18], ["hubs V/K", [330, 318], -18]],
  views=dict(top=[0, 330, 620], under=[0, 330, 620], side=[200, 120, 300]),
  bench={"holders": 50, "chain": 50, "feed": 50, "pwr": 50}, fire=[["ball", 0, 0, 0]],
  steps=[
   dict(title="What you are building", view="top", show=["glow"], hi=["glow"], labels=True,
        t="The 9 inserts that light up: the <b>saucer</b>, <b>spinner</b> and <b>ramp</b> arrows, the <b>C</b> and <b>Y</b> targets, the <b>I S U</b> lanes and <b>shoot again</b>. Under each one goes an LED in a white holder. That's the progress you couldn't see in your games."),
   dict(title="Bench: 9 LED pieces", view="top", show=["holders"], hi=["holders"], bench=True,
        t="Cut <b>9 single LEDs</b> off the WS2812B strip: cut straight across the <b>middle of the copper pads</b>, so each piece keeps half-pads at both ends. Each piece has a little <b>arrow</b>: data flows the way it points. The end the arrow comes <b>from</b> is <b>DIN</b>, the end it points <b>to</b> is <b>DOUT</b>. Tape-label the 9: <b>SAUCER, SPIN, RAMP, C, Y, I, S, U, SA</b>."),
   dict(title="Bench: solder the chain", view="top", show=["holders", "chain"], hi=["chain"], bench=True,
        t="Lay the 9 pieces out in order: SAUCER, SPIN, RAMP, C, Y, I, S, U, SA. Join each piece's <b>DOUT</b> end to the next piece's <b>DIN</b> end with <b>3 Cat6 wires</b>, matching pads: <b>+5V</b> = <b>orange-white</b>, <b>GND</b> = <b>brown-white</b>, <b>DIN/DO</b> = <b>green</b>. Hop lengths are in the wire table. On the SAUCER piece's <b>DIN</b> end solder the 3 tails: <b>green 26\"</b> (flag it <b>L-2</b>), <b>orange-white 16\"</b> (<b>V</b>), <b>brown-white 16\"</b> (<b>K</b>). SA's DOUT end gets nothing."),
   dict(title="Bench: into the holders", view="top", show=["holders", "chain"], hi=["holders"], bench=True,
        t="Each piece drops <b>LED-up</b> into the pocket of a holder, wires out of the end channels (it fit square in the test). <b>SAUCER</b> goes in the holder with the <b>trimmed edge</b>. Nothing is screwed yet: the chain hangs loose for the test."),
   dict(title="Tails in + light test", view="under", flip=True, show=["holders", "chain", "feed", "pwr"], hi=["feed", "pwr"], labels=True,
        t="<b>Power off.</b> Land the 3 tails at their final spots now: <b>green → plug L pin 2</b> (playfield side, the empty pin), <b>orange-white → a free port in hub V</b>, <b>brown-white → hub K</b>. Let the chain hang. Power on in test mode and type <code>l</code>. All 9 light <b>red, green, blue, red…</b> in chain order: SAUCER red, SPIN green, RAMP blue, C red and so on. The first one dark or wrong = the joint just before it."),
   dict(title="Holders on", view="under", flip=True, show=["holders", "chain"], hi=["holders"], labels=True,
        t="Each holder's 2 tabs push up into its insert's bore, LED facing the insert. The <b>I, S, U</b> holders go in <b>turned</b>, long side running front to back (side by side the long way they'd overlap). Drill <b>2 × 3/32\" pilots</b> through the holder's 2 countersunk holes, <b>tape flag at 1/2\"</b> on the bit so it can't come through the top, then <b>2 × #4 × 1/2\" flat heads</b>. Snug only."),
   dict(title="Route + tie", view="under", flip=True, show=["holders", "chain", "feed", "pwr"], hi=["chain", "feed", "pwr"], labels=True,
        t="Follow the green line: saucer → spinner → up the middle run to the ramp → across to C → down to Y → along the cross run and down <b>through the gap between the two sling coils</b> → I, S, U → down the left of the trough boards to shoot again. Tie at every mount you pass (the 3 wires as one bundle). Keep clear of the sling brackets and the flipper cranks."),
   dict(title="Test in a game", view="top", flip=False, show=["glow"], hi=["glow"],
        t="Play a game. Lanes light as you make I/S/U, C and Y as you hit them, the saucer blinks red when it's lit, the ramp blinks red during multiball, the spinner flashes on every spin, shoot again blinks during ball save. When it all works: a small dab of hot glue over each piece's solder joints."),
  ],
  parts="""<li>9 single LEDs cut from the WS2812B strip (60/m)</li>
<li>Printed: 8 × <code>insert_led_holder</code> + 1 × <code>insert_led_holder_saucer</code></li>
<li><b>18 × #4 × 1/2\" flat head</b> screws (2 per holder): check you have 18</li>
<li>3/32\" bit with a tape flag at 1/2\"; hot glue</li>""",
  wires=[("feed data Cat6 green", "SAUCER DIN → plug L pin 2", 26), ("feed +5 Cat6 orange-white", "SAUCER DIN → hub V", 16), ("feed gnd Cat6 brown-white", "SAUCER DIN → hub K", 16),
         ("hop SAUCER → SPIN (3 wires)", "orange-white, brown-white, green", 9), ("hop SPIN → RAMP", "3 wires", 8), ("hop RAMP → C", "3 wires", 12),
         ("hop C → Y", "3 wires", 9), ("hop Y → I", "3 wires", 17), ("hop I → S", "3 wires", 7), ("hop S → U", "3 wires", 7), ("hop U → SA", "3 wires", 12)])

# ------------------------------------------------------------------ sound + display + backbox
# Frame: x across from E's player-left end (0..406.4), y = depth (+ toward the BACK; E's outer face y 0, inner -18.26),
# z up from the table. E 16 x 11 on B (z 18.26..297.7). Backbox (cad/backbox.py, inside 352.4 x 84.1 x 69.9) on E, flush
# at the back, J centred: inside x 27..379.4, inside bottom z 328.7, front y -88.2. Holes: E 1/2" at
# 3-1/4" from the left outside edge (x 64.3), 2" up (z 50.8); J 1/2" 2-1/8" from its left end (x 60.3), 1-3/4" up (z 342.2).
# Brain plate x 8..138, 45..195 forward of E (audit_machine FLOOR_PARTS); its inner layout is schematic here.
BT = 18.26
E_TOP = BT + 279.4
BXc, BZ0, BYF = 203.2, E_TOP + 12.7 + BT, -88.2
def bb(xb, yb, zb): return (BXc + xb, BYF + zb, BZ0 + yb)          # backbox.py frame -> this frame
def bbox(x0, x1, y0, y1, z0, z1):
    a, b = bb(x0, y0, z0), bb(x1, y1, z1)
    return bx(min(a[0], b[0]), min(a[1], b[1]), min(a[2], b[2]), max(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2]))
def tube3(pts, r=1.4):
    parts = []
    for a, b in zip(pts, pts[1:]):
        p0, p1 = np.array(a, float), np.array(b, float)
        if np.linalg.norm(p1 - p0) < 0.1: continue
        parts.append(trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=10))
    for q in pts:
        sp = trimesh.creation.icosphere(subdivisions=1, radius=r); sp.apply_translation(q); parts.append(sp)
    return cat(parts)
def ring(x, y, z, axis, r=7.0):
    c = trimesh.creation.annulus(r_min=r - 0.01, r_max=r + 1.2, height=0.6, sections=28)
    if axis == "y": c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    c.apply_translation([x, y, z]); return c
E_HOLE, J_HOLE = (64.3, 50.8), (60.3, E_TOP + 44.45)
cab = cat([bx(0, -420, 0, 406.4, BT, BT),                                   # floor B (strip)
           bx(0, -BT, BT, 406.4, 0, E_TOP),                                 # back wall E
           bx(-BT, -420, 0, 0, BT, E_TOP)])                                  # left side
hole_marks = cat([ring(E_HOLE[0], 0.4, E_HOLE[1], "y"), ring(E_HOLE[0], -BT - 0.4, E_HOLE[1], "y"),
                  ring(J_HOLE[0], 0.4, J_HOLE[1], "y"), ring(J_HOLE[0], -BT - 0.4, J_HOLE[1], "y")])
shell = cat([bx(6.35, -BT, E_TOP, 400.05, 0, E_TOP + 133.35),               # J back
             bx(6.35, BYF, BZ0 - BT, 400.05, -BT, BZ0),                      # K bottom
             bx(6.35, BYF, BZ0 + 84.1, 400.05, -BT, BZ0 + 84.1 + BT),        # K top
             bx(6.35, BYF, BZ0, 27.0, -BT, BZ0 + 84.1), bx(379.4, BYF, BZ0, 400.05, -BT, BZ0 + 84.1)])
plates = cat([bx(x - 12, 0, E_TOP - 40, x + 12, 1.5, E_TOP + 40) for x in (110, 296)])
def grille(sgn):
    g = [bbox(sgn * 176.2, sgn * 72.2, 0, 84.1, 0, 3), bbox(sgn * 80.2, sgn * 72.2, 0, 84.1, 0, 10),
         bbox(sgn * 191.2, sgn * 72.2, -15, 99.1, -2.5, 0)]                     # front flange over the box edges
    return cat(g)
SPK_XS = (-152.0, -107.0, 107.0, 152.0)
def speaker(xb):
    c = trimesh.creation.cylinder(radius=13.15, segment=[bb(xb, 42.05, 3), bb(xb, 42.05, 18)], sections=28)
    return cat([c, bbox(xb - 21.5, xb + 21.5, 38, 46, 3, 5)])
acrylic = bbox(-76.2, 76.2, 0.4, 83.7, 1.2, 4.2)
display = cat([bbox(-41.1, 41.1, 34.55, 49.55, 5.6, 7.2), bbox(-28.9, 28.9, 35.5, 48.6, 7.2, 16.2)])
holder = cat([bbox(-49.1, 49.1, 0, 3, 16.2, 42.2), bbox(-49.1, -43.1, 0, 54.6, 16.2, 22.2), bbox(43.1, 49.1, 0, 54.6, 16.2, 22.2),
              bbox(-43.1, -36.4, 29.5, 54.6, 16.2, 22.2), bbox(36.4, 43.1, 29.5, 54.6, 16.2, 22.2),
              bbox(-30, 30, 0, 3, 42.2, 69.6), bbox(-30, 30, 0, 40, 65.6, 69.6)])        # foot back to a plate on J
# cabinet floor electronics (schematic): brain plate, ESP, 2 sound boards, Wago row in front, 4 speaker Wagos on E
BP = (8, 138, -BT - 195, -BT - 45)
brain = cat([bx(BP[0], BP[2], BT, BP[1], BP[3], BT + 3), bx(34, -BT - 185, BT + 9, 112, -BT - 122, BT + 20)])
DF = [(81.0, -BT - 70), (109.0, -BT - 70)]                                   # MUSIC (left), EFFECTS (right)
dfp = cat([bx(x - 10.6, y - 10.2, BT + 3, x + 10.6, y + 10.2, BT + 9) for x, y in DF])
WAGO_ROW = {"BLACK": 40.0, "RED B": 75.0, "RED A": 110.0}
wagos = cat([bx(x - 10, -BT - 228, BT, x + 10, -BT - 208, BT + 9) for x in WAGO_ROW.values()])
SPKW = [(100.0 + 22 * k, -BT - 4, 62.0) for k in range(4)]                   # M+, M-, E+, E- on E's inner face
spk_wagos = cat([bx(x - 6.5, y - 9, z - 9, x + 6.5, y + 0.0, z + 9) for x, y, z in SPKW])
pz = BT + 9
P15, P0 = (112.0, -BT - 160, BT + 20), (112.0, -BT - 140, BT + 20)
def lead(a, b, via=None, r=1.1): return tube3([a] + (via or []) + [b], r)
df_power = cat([lead((x - 6, y - 10, pz), (WAGO_ROW[w], -BT - 208, BT + 9), [(x - 6, -BT - 200, pz)]) for x, y in DF for w in ("RED B", "BLACK")])
df_data = cat([lead((DF[0][0] + 6, DF[0][1] - 10, pz), P0, [(DF[0][0] + 6, -BT - 140, pz + 4)]),
               lead((DF[1][0] + 6, DF[1][1] - 10, pz), P15, [(DF[1][0] + 6, -BT - 160, pz + 4)])])
df_spk = cat([lead((x + 4 * k, y + 10, pz), (SPKW[i][0], -BT - 6, SPKW[i][2] - 9), [(x + 4 * k, -BT - 12, pz), (SPKW[i][0], -BT - 12, pz + 10)])
              for i, ((x, y), k) in enumerate([(DF[0], -1), (DF[0], 1), (DF[1], -1), (DF[1], 1)])])
# backbox speaker leads: Wago -> E hole -> up the back of E -> J hole -> inside to the speaker; series jumpers inside
def up_route(w, end, dx):
    x = E_HOLE[0] + dx
    return [(w[0], -BT - 6, w[2] + 9), (x, -BT - 6, E_HOLE[1]), (x, 2.0, E_HOLE[1]), (J_HOLE[0] + dx, 2.0, J_HOLE[1]),
            (J_HOLE[0] + dx, -BT - 4, J_HOLE[1]), (J_HOLE[0] + dx, -40, BZ0 + 4), (end[0], -40, BZ0 + 4), end]
def spk_tab(xb, side): return bb(xb + side * 6, 42.05 - 10, 18)
spk_leads = cat([tube3(up_route(SPKW[0], spk_tab(-152, -1), -2.0), 1.1), tube3(up_route(SPKW[1], spk_tab(152, 1), -0.7), 1.1),
                 tube3(up_route(SPKW[2], spk_tab(-107, -1), 0.7), 1.1), tube3(up_route(SPKW[3], spk_tab(107, 1), 2.0), 1.1)])
jump = cat([tube3([spk_tab(-152, 1), bb(-146, 3, 26), bb(146, 3, 26), spk_tab(152, -1)], 1.1),
            tube3([spk_tab(-107, 1), bb(-101, 5, 30), bb(101, 5, 30), spk_tab(107, -1)], 1.1)])
DISP_IN = bb(0, 42.05, 17.5)
disp_wires = cat([tube3([(60 + 3 * k, -BT - 150, BT + 22), (60 + 3 * k, -BT - 30, BT + 22), (E_HOLE[0] - 1 + k, -BT - 6, E_HOLE[1]),
                         (E_HOLE[0] - 1 + k, 3.2, E_HOLE[1]), (J_HOLE[0] - 1 + k, 3.2, J_HOLE[1]), (J_HOLE[0] - 1 + k, -BT - 4, J_HOLE[1]),
                         (J_HOLE[0], -50, BZ0 + 8), (DISP_IN[0] - 6 + 3 * k, -50, BZ0 + 8), (DISP_IN[0] - 6 + 3 * k, DISP_IN[1] + 6, DISP_IN[2])], 1.0)
                  for k in range(4)])
disp_pwr = tube3([(WAGO_ROW["RED B"], -BT - 208, BT + 9), (75, -BT - 30, BT + 26), (E_HOLE[0] + 3, -BT - 6, E_HOLE[1] + 2),
                  (E_HOLE[0] + 3, 3.2, E_HOLE[1] + 2), (J_HOLE[0] + 3, 3.2, J_HOLE[1] + 2), (J_HOLE[0] + 3, -BT - 4, J_HOLE[1] + 2),
                  (J_HOLE[0] + 3, -50, BZ0 + 10), (DISP_IN[0] + 6, -50, BZ0 + 10), (DISP_IN[0] + 6, DISP_IN[1] + 6, DISP_IN[2])], 1.1)
def bb_stl(n):
    m = trimesh.load(os.path.join(ROOT, "stl", n + ".stl"))
    M = np.array([[1, 0, 0, BXc], [0, 0, 1, BYF], [0, 1, 0, BZ0], [0, 0, 0, 1]], float); m.apply_transform(M); return m
panel = cat([bb_stl("backbox_panel_left"), bb_stl("backbox_panel_right")])
joiners = cat([bbox(24, 76, y0, y1, 12, 15) for y0, y1 in ((4, 28), (56, 80))])
bwagos = cat([bbox(-60 + 12 * k - 5.5, -60 + 12 * k + 5.5, 0, 8, 40, 58) for k in range(11)])
sound = {"bwagos": bwagos, "pf": cab, "holes": hole_marks, "shell": shell, "plates": plates, "panel": panel, "joiners": joiners,
         "speakers": cat([speaker(x) for x in SPK_XS]), "display": display,
         "brain": brain, "dfp": dfp, "wagos": wagos, "spkw": spk_wagos, "dfpower": df_power, "dfdata": df_data, "dfspk": df_spk,
         "spkleads": spk_leads, "jump": jump, "dwires": disp_wires, "dpwr": disp_pwr}
V_FRONT = {"p": [60, 520, 560], "t": [0, 370, 0]}
V_BACK = {"p": [-260, 330, -620], "t": [-110, 230, 0]}
V_CAB = {"p": [-40, 330, 420], "t": [-110, 40, 60]}
V_ALL = {"p": [420, 560, 760], "t": [-60, 200, 40]}
GUIDES["sound"] = dict(
  title="Sound and Display", h1="Sound, display and backbox",
  intro="The 2 sound boards come out of the cabinet and get all their soldering at the bench, then go back in and only screw or push in. The backbox goes on the machine, then one front panel (printed in 2 halves) carries the 4 speakers and the display and screws on from the front. In the cabinet: 0 solder joints. Drag to orbit, scroll or pinch to zoom.",
  meshes=sound, ctr=[203, -100],
  colors=dict(bwagos="white", pf="red", holes="dark", shell="red", plates="dark", panel="dark", joiners="gold", speakers="steel", display="green",
              brain="white", dfp="blue", wagos="white", spkw="white", dfpower="gold", dfdata="blue", dfspk="green", spkleads="green", jump="copper",
              dwires="blue", dpwr="gold"),
  pre=[], labels=[["E hole", [E_HOLE[0], 0, ], E_HOLE[1]], ["J hole", [J_HOLE[0], 0], J_HOLE[1]], ["MUSIC", [DF[0][0], DF[0][1]], BT + 40],
                  ["EFFECTS", [DF[1][0], DF[1][1]], BT + 60], ["Wagos M+ M- E+ E-", [133, -BT - 4], 90], ["display", [BXc, BYF], BZ0 + 60]],
  views=dict(top=V_ALL, front=V_FRONT, back=V_BACK, cab=V_CAB), bench={}, fire=[],
  steps=[
   dict(title="What you are building", view="top", show=["shell", "brain", "dfp", "wagos", "panel", "speakers", "display", "spkleads", "dwires", "dpwr", "dfspk"], hi=[], labels=True, tag="WHOLE MACHINE",
        t="Two sound boards on the brain plate: <b>MUSIC</b> (the fight song and modes) and <b>EFFECTS</b> (every hit), so both play at once. Each drives 2 speakers in the backbox, one at each end. The score display shows through a window in the middle of the front panel. All wires to the backbox go out the <b>E hole</b>, up the back and in the <b>J hole</b>."),
   dict(title="Pull the 2 sound boards", view="cab", show=["brain", "dfp", "wagos"], hi=["dfp"], labels=True, tag="IN THE CABINET (power off)",
        t="<b>Mains off.</b> The 2 small blue boards sit face down next to the ESP. Warm each one's glue with a hair dryer about 30 s, then lift it off. Tape-label one <b>MUSIC</b> and the other <b>EFFECTS</b> (they're identical; the label decides)."),
   dict(title="Bench: 5 leads on each board", view="cab", show=["brain", "dfp", "wagos", "dfpower", "dfdata", "dfspk"], hi=["dfpower", "dfdata", "dfspk"], tag="AT THE BENCH",
        t="The pins are NOT labelled. Hold the board <b>pins up</b> (chips down), microSD slot opening toward you. The <b>right</b> row, far end to near end: <b>VCC</b>, RX, TX, DAC_R, DAC_L, <b>SPK1</b>, <b>GND</b>, <b>SPK2</b>. You use 5 of the 16: <b>VCC, RX, SPK1, GND, SPK2</b> (all on the same row). Solder a Cat6 single wire on 5 of them (cut lengths in the table): <b>VCC</b> orange 8\", <b>GND</b> brown 8\", <b>RX</b> blue 7\" with the <b>1k resistor</b> spliced in its middle (heat shrink), <b>SPK1</b> green 10\", <b>SPK2</b> green-white 10\". Every other pin stays empty. Same on both boards: 12 joints each with the resistor."),
   dict(title="Boards back in, land the ends", view="cab", show=["brain", "dfp", "wagos", "dfpower", "dfdata", "dfspk", "spkw"], hi=["dfp", "spkw"], labels=True, tag="IN THE CABINET (power off)",
        t="Each board back face down in its corner locators, slot facing out, a dab of hot glue. Land: both <b>orange</b> into <b>RED B</b>, both <b>brown</b> into <b>BLACK</b>, MUSIC <b>blue</b> into ESP screw <b>P0</b>, EFFECTS <b>blue</b> into <b>P15</b>. Hot glue <b>4 two-way Wagos</b> in a row on the inside of the back wall, just right of the E hole, labelled <b>M+ M- E+ E-</b>: MUSIC green into M+, green-white into M-; EFFECTS green into E+, green-white into E-. Their other ports wait for the speakers. If RED B or BLACK has no free port, add a Wago before going on."),
   dict(title="Quick check: board LEDs", view="cab", show=["brain", "dfp", "wagos"], hi=["dfp"], labels=True, tag="POWER ON",
        t="Copy the <b>mp3</b> folder (built by <code>tools/build_sd.py</code>) onto <b>both</b> microSD cards, the folder itself at the top of each card. Cards into both boards (slot faces out), mains on. Send 2 sounds from the console (<b>s 5</b>, <b>s 16</b>): <b>EFFECTS</b> first, then <b>MUSIC</b>. Watch each board: its small LED lights only while it plays (no speakers yet, so it's silent). Both LEDs should light. A dark one: check the card first, then the pins."),
   dict(title="Boot pin fix", view="cab", show=["brain", "dfp", "wagos"], hi=["brain"], tag="ESP ON THE DESKTOP USB",
        t="The display's CS wire is taped off because GPIO 12 held high stops the ESP booting. The fix is one setting in the chip: pull the ESP module off its breakout and plug it into the desktop by USB. Check it has 3.3 V flash, then burn its flash voltage to 3.3 V for good (<code>espefuse.py set_flash_voltage 3.3V</code>; it can't be undone), so GPIO 12 no longer matters at boot. ESP back on the breakout, and the CS wire back into <b>P12</b>."),
   dict(title="Backbox on its hinges", view="back", show=["shell", "plates"], hi=["shell", "plates"], labels=True, tag="BEHIND THE MACHINE",
        t="Set the backbox on top of E, <b>flush at the back</b> and centred (1/4\" in from each end of E). <b>2 butt hinges</b> (2\", not the mending plates) go on the back face across the joint, about 4\" in from each end, the <b>knuckle right on the joint line</b> and sticking out the back. 7/64\" pilots through the hinge holes, the screws that came with them (#6 x 1/2\" flat heads if any feel loose). Then <b>2 barrel bolts</b> (2\"), standing upright on the back face, centre <b>6-1/2\" in from each end of the box</b> (just inboard of each hinge): body on the box, keeper on E, the bolt drops down into the keeper and its handle turns into its notch. Bolted, the box can't fold. To take the playfield out, the box <b>folds back 180°</b> and hangs against the back of E, wires and all (pull the machine 5\" off the wall)."),
   dict(title="Display wires up to the box", view="back", show=["shell", "plates", "dwires", "dpwr", "brain", "wagos"], hi=["dwires", "dpwr"], labels=True, tag="CABINET TO BACKBOX",
        t="The 4 display wires you coiled (CS, CLK, DIN, GND) plus a <b>new orange 28\"</b> for +5 V. Orange: one end into <b>RED B</b>. All 5 go out the <b>E hole</b>, up the back of E and in the <b>J hole</b>, and hang out the open front of the box. Land the GND wire's cabinet end before going on."),
   dict(title="Bench: join the panel", view="front", show=["panel", "joiners"], hi=["joiners"], tag="AT THE BENCH (panel face down)",
        t="Lay both halves <b>face down</b>, the split edges butted. The 2 <b>joiner plates</b> go across the split on the 4 round bosses (one above the display window, one below): <b>2 x #6 x 1/2\" pan heads</b> each, straight into the bosses. That's the panel in one piece."),
   dict(title="Speaker leads up to the box", view="back", show=["shell", "plates", "spkw", "spkleads", "brain", "wagos"], hi=["spkleads", "spkw"], labels=True, tag="CABINET TO BACKBOX (power off)",
        t="4 new wires, <b>30\" each</b>, any colour, tape-flagged at <b>both</b> ends: <b>M+</b>, <b>M-</b>, <b>E+</b>, <b>E-</b>. One end of each into the free port of the cabinet Wago with the same label (the 4 on the back wall, next to the E hole). Run all 4 out the <b>E hole</b>, up the back and in the <b>J hole</b>, next to the 5 display wires. That's <b>9 wires</b> into the box: 5 display + 4 speaker. Speaker wires never touch GND or +5."),
   dict(title="Bench: leads on the speakers and the display", view="front", show=["panel", "joiners", "speakers", "display"], hi=["speakers", "display"], tag="AT THE BENCH (panel face down)",
        t="<b>Speakers</b>: each one on its 2 pins, cone toward the slots, a dab of hot glue per pin. Solder a <b>14\"</b> lead on each of its 2 tabs and flag it by speaker + tab (the + tab has a red dot or a + mark): left end <b>OL+ OL-</b> (outer left), <b>IL+ IL-</b> (inner left), right end <b>IR+ IR-</b>, <b>OR+ OR-</b>. 8 leads. <b>Display</b>: solder a <b>10\"</b> lead into each of the 5 holes labelled <b>VCC GND DIN CS CLK</b> (the end NOT marked DOUT), from the back of the board, flag each with its hole name. Then the display on the panel's 4 pegs, digits into the window, a dab of hot glue per peg."),
   dict(title="Wagos in the box", view="front", show=["shell", "panel", "speakers", "display", "bwagos", "dwires", "dpwr"], hi=["bwagos"], labels=True, tag="AT THE BACKBOX (panel held in front)",
        t="Hot glue <b>11 two-way Wagos</b> in a row on the floor of the box, in the middle toward the back (glued, so they can't buzz against the speakers), each tape-labelled. Hold the panel in front of the box and fill them, <b>2 wires per Wago</b>:<br><b>Display</b>: +5 wire + VCC &middot; blue + GND &middot; orange + DIN &middot; green + CS &middot; green-white + CLK.<br><b>MUSIC</b> (outer pair, in series): M+ + OL+ &middot; OL- + OR+ &middot; M- + OR-.<br><b>EFFECTS</b> (inner pair, in series): E+ + IL+ &middot; IL- + IR+ &middot; E- + IR-.<br>Tug each wire after you push it in."),
   dict(title="Panel on", view="front", show=["shell", "plates", "panel", "joiners", "speakers", "display", "bwagos"], hi=["panel"], labels=True, tag="AT THE BACKBOX",
        t="Tuck the wires in over the Wagos (nothing pinched at the edges), hold the panel on the front of the box, edges even all round. <b>7/64\" pilots</b> through its 12 holes (10 in the top and bottom strips, 1 at each end), then <b>12 x #6 x 1/2\" pan heads</b>. To service later: 12 screws out and the panel comes forward on its leads."),
   dict(title="Test", view="front", show=["shell", "panel", "speakers", "display"], hi=["display", "speakers"], tag="POWER ON",
        t="Cards already in from the LED check. Mains on. The display should show <b>--------</b> in attract. Then play a sound on each board from the console (<b>s 16</b>, <b>s 5</b>): the outer speakers for MUSIC, the inner for EFFECTS."),
  ],
  parts="""<li>The 2 DFPlayer boards (already on the brain plate) + 2 microSD cards (32 GB or smaller, FAT32)</li>
<li>2 x 1k resistors (one per board, in the RX lead)</li>
<li>15 x two-way Wago: 4 in the cabinet (M+ M- E+ E-) + 11 in the box</li>
<li>Backbox, 4 speakers, the 8-digit display (on hand)</li>
<li><b>2 x 2" brass butt hinges</b> + <b>2 x 2" gold barrel bolts</b> + their screws (#6 x 1/2" flat heads if loose)</li>
<li>Printed (black): <code>backbox_panel_left</code> + <code>backbox_panel_right</code> (face down, no supports), <code>backbox_panel_joiner</code> x2 (flat)</li>
<li>16 x #6 x 1/2" pan heads (panel 12, joiners 4); 7/64" self-centering bit; hot glue; heat shrink</li>""",
  wires=[("MUSIC + EFFECTS: VCC orange (x2)", "board VCC → RED B", 8), ("GND brown (x2)", "board GND → BLACK", 8),
         ("RX blue + 1k (x2)", "MUSIC → P0, EFFECTS → P15", 7), ("SPK1 green (x2)", "→ Wago M+ / E+", 10), ("SPK2 green-white (x2)", "→ Wago M- / E-", 10),
         ("display +5 (not orange)", "RED B → box Wago +5", 28), ("speaker leads M+ M- E+ E- (x4)", "cabinet Wago → box Wago", 30),
         ("speaker tab leads (x8)", "each tab → box Wago", 14), ("display leads (x5)", "VCC GND DIN CS CLK → box Wago", 10)])

# ------------------------------------------------------------------ page assembly
pop = open(os.path.join(ROOT, "artifacts", "pop_install", "pop_src.html"), encoding="utf-8").read().split("\n")
i_style_end = next(i for i, l in enumerate(pop) if l.startswith("</style>"))
HEAD = "\n".join(pop[1:i_style_end]) + "\n.loading[hidden]{display:none}\n</style>"
ENGINE = open(os.path.join(HERE, "engine.js"), encoding="utf-8").read()

def page(key, g):
    stl = {k: b64(v) for k, v in g["meshes"].items()}
    parts = g["colors"]
    wcard = g.get("side_card") or ""
    rows = "\n".join('<tr><td class="l">%s</td><td>%s</td><td class="n">%d"</td></tr>' % (a, b, n) for a, b, n in g["wires"])
    if g["wires"]:
        wcard = f'''<section class="card"><h2>Wires (cut lengths)</h2><div class="tbl"><table><thead><tr><th>Wire</th><th>To</th><th style="text-align:right">Cut</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p style="margin:.6rem 0 0;color:var(--muted);font-size:.9rem">Hub ports: the port plan in the Hubs guide (claude.ai/artifact/5ge5op77pH4NCM44Qh7LaY). Routes: the harness map (claude.ai/artifact/VnjJHoTLjqo8p3y68Nvhb5).</p></section>'''
    mid = f"""<div class="wrap">
  <header><h1>{g['h1']}</h1><p>{g['intro']}</p></header>
  <section class="steps" aria-live="polite">
    <div class="stepnum" id="num"></div><h2 class="steptitle" id="title"></h2><p class="steptext" id="text"></p>
    <div class="stepnav"><button class="nav" id="prev">Back</button><button class="nav primary" id="next">Next</button><button class="nav" id="fire" hidden>Fire</button><div class="dots" id="dots" aria-label="Jump to step"></div></div>
  </section>
  <div class="viewer" id="viewer"><div class="loading" id="loading">Loading parts…</div><div class="side" id="sideTag"></div><div class="hint">drag to orbit · scroll / pinch to zoom</div></div>
  <div class="cols">
    <section class="card"><h2>You need</h2><ul>{g['parts']}</ul></section>
    {wcard}
  </div>
</div>"""
    cfg = dict(PARTS=parts, STEPS=g["steps"], PRE=g["pre"], LABELS=g["labels"], VIEWS=g["views"], BENCH=g["bench"], FIRE=g["fire"])
    js = ENGINE.replace("__STL_JSON__", json.dumps(stl)).replace("__CTR__", json.dumps(g["ctr"])).replace("__CFG__", json.dumps(cfg, ensure_ascii=False))
    html = f"<title>{g['title']}</title>\n" + HEAD + "\n" + mid + "\n" + js
    fn = os.path.join(HERE, g["title"].replace(" ", "_") + ".html")
    open(fn, "w", encoding="utf-8").write(html)
    print(key, fn, len(html) // 1024, "KB")

for k, g in GUIDES.items():
    if len(sys.argv) < 2 or k in sys.argv[1:]: page(k, g)
