"""MakerWorld listing text. {REPO} is replaced by REPO_URL in build_release.py."""

HERO = dict(
 folder="01_full_machine",
 title="Tabletop Pinball: a fully playable 3D-printed pinball machine (ESP32, 9 coils, multiball)",
 summary="A real pinball machine at 0.7 scale: flippers, slings, pops, spinner, ramp, kickout saucer, ball trough, multiball, lights, sound and a score display. About 150 printed parts, a birch cabinet and one ESP32.",
 tags=["pinball", "arcade", "game", "esp32", "solenoid", "flipper", "tabletop", "electronics", "functional", "toy"],
 body="""\
**Tabletop Pinball** is a homemade pinball machine that plays real games. Everything that moves the ball is
3D-printed and driven by nine cheap 12 V push-pull solenoids run at 24 V. One ESP32 runs the rules, lights, sound and
score.

**Any theme you like.** Mine is themed for the Iowa State Cyclones (cardinal and gold, I·S·U lanes, C·Y targets, a
spinning "cyclone" disc). Change the filament, paint, insert letters, decals and sounds, and it's yours.

### What's on the playfield
- 2 flippers and 2 slingshots (two leaf switches per sling)
- 3 pop bumpers *(the switch is being upgraded: pop bumper files come later)*
- 3 rollover lanes (IR sensors, no moving parts) and 2 standup targets
- a spinner with a hall-effect counter
- a motorised spinning disc
- a kickout saucer that starts multiball
- a U-turn ramp back to the left flipper
- a real 3-ball trough: IR sensors count the balls and a coil feeds the plunger lane
- 9 lit inserts, an 8-digit score display, and two sound players (music and effects at once)

### Rules
3 balls, ball save. Complete the top lanes and the standups to light the saucer, then hit it for **Multiball**: 2 balls,
30 s of double scoring and ramp jackpots. Every third multiball earns a champion bonus. The high score is saved.

### Size
Playfield about 16 × 30" (406 × 762 mm) at 6.5°, ¾" steel ball. The cabinet comes out of one 4 × 4 ft half sheet of birch
plywood.

### What's in this upload
Every printed part for the machine (except the pop bumpers for now), plus the drill jigs. Most parts fit an A1 mini /
180 mm bed. The ramp pieces, aprons, lane wall 3 and the leapfrog drill jigs need a 256 mm bed (P1S/X1/A1).
- **Materials:** PETG for anything a coil moves or a ball hits, PLA for jigs and covers, TPU for the optional printed
  flipper rubbers.
- **Colours:** your choice. Mine are cardinal, gold, white and black (multicolour for the lit inserts and the disc).

### This is a big build
Expect a cabinet, ~250 wires and a lot of evenings. Everything you need is documented, nothing placed by eye:
- a printable drill-jig system that locates every hole in the playfield
- a full bill of materials
- wiring tables
- step-by-step build guides
- the complete firmware

**Watch a full game:** https://youtube.com/shorts/Dp2Dv_tyVps

**Full build docs, firmware and CAD scripts:** {REPO}

Each mechanism is also posted on its own (coming over the next few days) if you only want the flipper, slingshot, plunger, saucer, spinner or disc.

### Print notes
- Default: 0.2 mm layers, 4 walls and 40% infill for mechanism parts; 3 walls and 15% infill for jigs and walls.
- Files are already oriented. Exceptions: `flipper_bushing` and `side_rail` print upside down (already flipped in the
  3MF).
- Three parts need a **pause** to trap a nut or magnet: `saucer_fork` and `ball_release_cap` (12.3 mm), `spinner_flag`
  (~32.4 mm).
- Full per-part table: docs/parts.md in the repo.
""")

MODULES = {
 "flipper": dict(folder="02_flipper",
  title="Solenoid pinball flipper assembly (pair, 12 V coil at 24 V)",
  summary="A complete printed flipper mechanism: bat on a 6 mm shaft in flanged bearings, crank and link to a cheap 1039B solenoid. Proven in a working machine.",
  tags=["pinball", "flipper", "solenoid", "arcade", "mechanism", "esp32", "functional"],
  how="""\
The bat sits on a 6 mm steel shaft that turns in two F686ZZ flanged bearings, pressed into a printed bushing in a 3/4" hole.
Under the board, a crank on the shaft is pulled by a link from the solenoid's plunger. The 1039B is a 12 V coil: at
24 V it kicks hard, and the firmware drops it to a 25% PWM hold so it stays cool while you hold the button.

- **Shaft:** both ends have a small flat filed on opposite sides. The set screws in the bat and crank bear on the flats
  (add a small dimple if the bat creeps).
- **Fit:** put the crank's nut on its pivot screw before the crank goes on the shaft (the screw head is trapped against
  the board).
- **Rubber:** a 40 mm ID × 3 mm nitrile O-ring, or print `flipper_band` in TPU 95A.
- **Driver:** any logic-level MOSFET board (XY-MOS / D4184) and a 1N5408 diode across the coil.
""",
  doc="docs/build-guide.md (Stage 3, Flippers) and firmware/flipper_test for a bench test"),
 "slingshot": dict(folder="03_slingshot",
  title="Pinball slingshot kicker with leaf switches (pair)",
  summary="Printed slingshot: a rubber stretched round 3 posts, two leaf switches behind it and a solenoid-driven kicker finger. Fires on any hit along the rubber.",
  tags=["pinball", "slingshot", "solenoid", "arcade", "mechanism", "functional"],
  how="""\
A 3" ID rubber ring stretches round the 3 posts of the printed body. Two pinball leaf switches hang under the playfield
with their blades up through 1/2" holes, just behind the rubber, so a hit anywhere along it closes one of them. The
solenoid pulls a slider whose finger pokes up through a slot and kicks the rubber out about 3/8".

- **Wiring:** both switches go in parallel.
- **Firmware:** it ignores the switch after a kick until it has opened again, so the rubber snapping back can't refire
  it.
- **Fit:** the under-jig locates the bracket and switch mounts from holes drilled from the top. The mounts' slotted
  holes let you set each blade a paper's thickness from closing.
""",
  doc="docs/build-guide.md (Slingshots)"),
 "saucer": dict(folder="04_saucer",
  title="Pinball kickout saucer with direct solenoid kicker and IR sensor",
  summary="A saucer cup that sees the ball with an IR sensor and throws it back out with a forked kicker straight off the solenoid's tail.",
  tags=["pinball", "saucer", "kickout", "solenoid", "ir sensor", "arcade", "functional"],
  how="""\
The cup drops into a 1-3/8" hole. A TCRT5000 IR sensor lies dead centre under its floor and sees the resting ball. The
solenoid hangs tilted 65° under the back of the cup. Its tail rod carries a printed fork whose two fingers ride up
through slots in the cup and punch the ball up and out along the kick line.

- **Fork:** print it with a pause at 12.3 mm and drop the solenoid's own acorn nut in. The nut is trapped for good and
  holds the fork on the rod.
- **Fit:** the under-jig sets the cup's aim, so no straightedge is needed.
- **Power:** in the machine it kicks at 85% for 30 ms.
""",
  doc="docs/build-guide.md (Saucer)"),
 "trough": dict(folder="05_trough",
  title="Pinball ball trough and release with IR ball counting (3 balls)",
  summary="A modern-style trough for a small machine: 3 IR sensors count the balls on the return rail and a solenoid pops one at a time into the plunger lane.",
  tags=["pinball", "trough", "ball release", "multiball", "ir sensor", "solenoid", "arcade"],
  how="""\
Drained balls roll down the return rail in the right apron to a pocket. Three TCRT5000 heads, pushed into windows in
the rail, see the pocket ball and the 2nd and 3rd balls. So the game always knows how many balls are home, and a
2-ball drain counts as 2. A stepped-bore sleeve in a 1" hole guides the release cap. The release solenoid under the
pocket pops the front ball up; the apron's hood turns it toward the plunger lane.

- **Cap:** printed with a pause to trap the solenoid's acorn nut, with a key rib so it can't turn.
- **Firmware:** retries at different powers if a fed ball doesn't reach the shooter-lane sensor.
- **Grade:** the rail only drops ~1.5%. Lean the cabinet very slightly to the right with the levelling feet so the
  queue rolls into the pocket.
""",
  doc="docs/build-guide.md (Ball trough / release)"),
 "spinner": dict(folder="06_spinner",
  title="Pinball spinner with bearings and hall-effect counter",
  summary="A weighted spinner flag on two 693ZZ bearings with a sealed-in magnet. An A3144 hall sensor counts every full turn.",
  tags=["pinball", "spinner", "hall sensor", "magnet", "arcade", "functional"],
  how="""\
The flag prints standing on its end with a pause:
- **Magnet:** a 6 × 3 mm magnet, south face up, goes in a closed pocket above the axle.
- **Ballast:** a 15 mm piece of 8 mm steel rod goes along the bottom edge, so the flag always swings back to hanging
  straight.

It spins on two 693ZZ bearings on an M3 × 60 axle. The walls have small cones that bear only on the bearings' inner
rings. An A3144 hall sensor in the left wall sees the magnet once per full turn. A swing that falls back doesn't count.

- **Magnet:** find its south face before printing (the A3144 only sees south).
- **Wiring:** the sensor goes to an interrupt pin (GPIO 36 here, with a 10 kΩ pull-up) so fast spins aren't missed.
""",
  doc="docs/build-guide.md (Spinner)"),
 "targets": dict(folder="07_targets",
  title="Pinball standup targets on pivot arms (pair, leaf switch)",
  summary="Two standup targets in one housing along a side wall: each face pivots back onto a hard stop and presses a leaf switch.",
  tags=["pinball", "standup target", "leaf switch", "arcade", "mechanism"],
  how="""\
Each target face sits on a pivot arm, turning on an M3 screw through a printed sleeve. A hit swings it back. A nub on
its back presses a pinball leaf switch lying in the housing, and the face stops on the housing, never on the switch. A
small compression spring returns it.

- **Fit:** the housing is drawn for this machine's left wall. The face, arm and switch pocket are easy to reuse.
""",
  doc="docs/build-guide.md (Standup targets C and Y)"),
 "disc": dict(folder="08_disc",
  title="Motorised spinning playfield disc (N20 motor)",
  summary="A two-colour spinning disc set flush in the playfield, driven by an N20 gear motor in a clamp mount. PWM speed from the game.",
  tags=["pinball", "spinning disc", "n20 motor", "arcade", "multicolor"],
  how="""\
A 62.5 mm disc with a spiral printed through its top skin (two colours, AMS) press-fits on an N20 gear motor's 3 mm
D-shaft. It sits flush in a 2-1/2" hole-saw hole. The motor pushes up against a lip in the printed mount and is held by
a strap across its end cap: clamped, no glue.

- **Speed:** a 12 V N20 on 24 V, PWM'd by a MOSFET board and capped at 50%.
- **In the game:** a slow turn now and then in attract, still in normal play, and jumping between 30/40/50% during
  multiball.
""",
  doc="docs/build-guide.md (Cyclone disc)"),
 "plunger": dict(folder="09_plunger",
  title="Pinball ball shooter / plunger (8 mm rod, printed housing)",
  summary="A spring plunger for a small pinball cabinet: printed housing, collar, knob and sleeve on an 8 mm steel rod.",
  tags=["pinball", "plunger", "ball shooter", "arcade", "functional"],
  how="""\
- **Mounting:** the sleeve glues into a 1/2" hole in the front panel. The housing screws to the inside of the panel with
  4 screws (a jig drills the pilots).
- **Inside the housing:** an 8 mm rod carries a set-screwed collar and a 14 mm OD × 50 mm spring.
- **Bumper:** an O-ring on the rod stops the collar against the panel.
- **Shot strength:** a printed spacer gives the spring about 5 mm preload. Add the second spacer for a stronger shot.
- **Rest point:** set it with the collar so a resting ball sits over the shooter-lane sensor.
""",
  doc="docs/build-guide.md (Plunger)"),
 "lights": dict(folder="10_lights",
  title="Pinball insert lights (WS2812B) and IR rollover cups",
  summary="Two-colour playfield inserts with an LED holder for a WS2812B strip piece under each, plus flush IR cups that see a rolling ball with no moving parts.",
  tags=["pinball", "insert", "ws2812b", "led", "ir sensor", "multicolor"],
  how="""\
- **Inserts:** white with a cardinal letter or icon printed through the top skin. They glue into 3/4" holes before the
  playfield finish, printed 0.1 mm proud and sanded flush.
- **Light:** under each, a holder carries one WS2812B strip piece LED-up and screws to the underside, all on one data
  chain.
- **IR cups:** they fill 5/8" holes flush. A TCRT5000 looks up through a 3.5 × 10 mm slot, and the ball sags only
  0.16 mm into it.
""",
  doc="docs/build-guide.md (Inserts, IR ball sensors) and docs/finishing.md"),
 "electronics": dict(folder="11_electronics",
  title="Pinball electronics mounts: MOSFET rack, ESP32 plate, Wago power hub",
  summary="Printed mounts that keep a pinball machine's wiring tidy: a rack for 10 MOSFET boards, an ESP32/MCP23017/DFPlayer plate, a snap-in Wago power hub and Wago trays.",
  tags=["electronics", "wago", "esp32", "mosfet", "cable management", "pinball"],
  how="""\
- **driver_rack:** 10 XY-MOS (D4184) boards in two columns with the signal pads facing a middle channel, and a ring for
  the 4700 µF cap.
- **brain_plate:** an ESP32 breakout on inserts, plus locators for the MCP23017, 2 DFPlayers and the 3.3 V regulator.
- **power_hub:** three Wago 221-415s snap into springy pockets, plus a cradle for the inline fuse holder.
- **hub_tray_*:** the same snap pocket, 2 Wagos each, for the playfield wiring hubs (raised letters).
- **Also:** a dead-bug cradle for a 74HCT245, panel brackets for 10-pin pluggable terminals, vent grilles and wire-tie
  mounts.
""",
  doc="docs/wiring.md"),
}
