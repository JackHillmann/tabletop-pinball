# Build guide

Work through the stages in order. Each one ends with a test, so a problem shows up while it's still cheap to fix.
Positions are (x, y) in mm from the playfield's bottom-left corner. The parts are listed in [parts.md](parts.md), the
things to buy in [bom.md](bom.md).

The `artifacts/` folder has an interactive 3D step-by-step page for most mechanisms (open the `.html` files in a
browser). They're named in each section below.

## Stage 0: go/no-go flipper test (~$45)

1. Print the three `*_bolt_test.stl` parts.
2. Build the test rig: a 1/4-20 bolt as the pivot, a rubber band as the return, one solenoid, and a 1N5408 diode across
   the coil with its stripe toward +.
3. Tilt a 28" board to 6.5° and tap the coil wires to 24 V. **Only tap them, never hold them.**

**Pass:** the bat flips a ¾" ball to the top of the board. If it can't, find a stronger coil before you buy anything
else.

## Stage 1: bench flipper with the ESP32

Wire one coil, one MOSFET board and one button to the ESP32 (`artifacts/wiring_guide/Flipper Bench Wiring.html`),
upload `firmware/flipper_test` and press the button.

**Pass:** the coil snaps in, holds and releases, and after three 3-second holds it is still cool (the 25% hold is
working).

## Stage 2: cabinet

Follow [cabinet.md](cabinet.md): cut list, joinery, holes, backbox.

**Test:** the bare playfield drops onto its rails and lifts back out without binding.

## Stage 3: drill the playfield

Check the board and the first jigs with [playfield-audit.md](playfield-audit.md), then drill every top hole with the 10
leapfrog jigs and every blind pilot with the under-jigs: [drilling.md](drilling.md).

Want to try a flipper first? Build one on a scrap of the same birch (at least 9" × 7", square bottom-left corner) with
`jig_flipper_left`. Raise it on two 2×2 blocks to fire it: the bracket hangs about 7/8" below the board.

### Inch bits for the metric holes

The jigs' guide tubes are 0.3 mm over the hole size, so each inch bit fits its tube.

| Hole | Bit | Used for |
|---|---|---|
| 3.5 mm | 9/64" | Screw holes straight through: M3 into an insert, or #4 into a pilot |
| 1.6 mm | 1/16" | Pilots for flat heads driven from the top (flipper brackets, sling bodies) |
| 2.4 mm | 3/32" | Every blind pilot from underneath (tape flag 3/4" from the tip) |
| 5 mm | 3/16" | Pop rod holes |
| 6.35 mm | 1/4" | Trough sensor wire hole, the 45° target wire holes |
| 8 mm | 5/16" | Pop light holes |
| 9.5 mm | 3/8" | Sling slot corners (jigsaw start holes) |
| 11 mm | 7/16" | Pop switch holes |
| 12.7 mm | 1/2" | Sling switch blade holes |
| 15.9 mm | 5/8" Forstner | The 4 IR sensor cups |
| 19 mm | 3/4" Forstner | Flipper bushings, the 9 light inserts |
| 25.4 mm | 1" Forstner | Trough pocket |
| 35 mm | 1-3/8" hole saw | Saucer |
| 63.5 mm | 2-1/2" hole saw | Spinning disc |

### Heat-set inserts

Set the part on a flat surface, hole up. Put an M3 insert on the hole, small end down, touch the soldering iron into it
(about 220 °C for PLA, 250 °C for PETG) and let it sink with a light push until it's flush. Hold something flat and
metal on it for a few seconds while it cools. Holes that open on the face the part printed on have a small lead-in so
the insert's lip seats.

The part then takes an **M3 × 25** up through its 9/64" hole in the playfield, with an **M3 washer** under the head (the
insert hole is 7 mm deep, so on a thin board the washer stops the screw bottoming out).

## Stage 4: finish the playfield

Follow [finishing.md](finishing.md). In short: glue in the 9 light inserts, 4 IR cups and the saucer cup first (printed
0.1 mm proud, sanded flush), mask the sensor slots, the saucer bowl and the underside pockets, coat the underside, then
the top, with any decals under the top coats. Everything else (flipper bushings, the release sleeve, the disc, every
mechanism) goes on after the finish has cured. Do the scrap-board rehearsal first.

## Stage 5: floor electronics

Mount the supply, driver rack, brain plate, 5 V converter, power hub and plug brackets, and wire the cabinet side of
everything: [wiring.md](wiring.md).

**Tests**, in this order, all described in [wiring.md](wiring.md):
1. **Power hub:** first power-up with nothing plugged in: 24 V at the plugs, 5.0 V at the converter.
2. **Driver signals:** `firmware/driver_walk` (mains off, USB only) lights each MOSFET board in turn.
3. **Switch chip:** `firmware/mcp_check` finds the MCP23017.
4. **Plugs:** `firmware/input_check` checks plugs S1 and S2.

## Stage 6: mechanisms, one at a time

Then upload `firmware/pinball`. For each mechanism below:
1. Assemble it.
2. Mount it.
3. Wire it to its plug pins and hubs ([wiring.md](wiring.md)).
4. Check it in **test mode**: every switch prints when it opens and closes, and `k n` fires coil n once. To enter
   test mode, hold START for a second at power-up, or type `test` in the wireless console. Use the Serial Monitor at
   115200 ([firmware README](../firmware/pinball/README.md)).

### Flippers

3D guide: `artifacts/install_guide/Flipper Drive Install.html`.

1. Under the playfield: put `placement_template_left/right` in the 3/4" hole with its arm slot on the 1/16" pilot.
   Lay `flipper_bracket_shim` in the window (on 23/32" ply) and screw the bare solenoid bracket on through the window:
   3 × #6 × 1/2" flat heads into 3/32" pilots.
2. Press in the bushing with its 2 bearings (a drop of CA from the top).
3. Fit the shaft, bat, crank, link and solenoid. Put the nut on the crank's pivot screw **before** the crank goes on
   the shaft: once it's in, the screw head is trapped against the board.
4. 1N5408 across the coil, stripe toward +24 V.
5. **If a bat creeps** (slowly turns on its shaft), don't tighten the set screw harder, or the hub splits. Drill a
   shallow dimple in the shaft's flat under each set screw and snug the screw with blue threadlocker.

**Test:** both flippers from the cabinet buttons: a snap up, a firm hold, a clean drop.

### Slingshots

3D guide: `artifacts/sling_install/Slingshot Install.html`.

Each sling has **two leaf switches** hanging under the playfield, their blades up through 1/2" holes just behind the
rubber, so a hit anywhere along the rubber closes one.

1. **Underneath:** put the slider in the rails of `sling_bracket_*`, set the bracket on with the slider's finger up
   through the slot, and screw it on (3 × #6 × 1/2" pan heads). Bolt the solenoid to the bracket's end wall
   (2 × M4 × 8). The slider's tongue goes in the plunger's slot on an M3 × 16 and lock nut.
2. **Body:** press an M3 insert into the top of each post. Set the body with its 3 countersunk holes over the pilots
   and the finger up through the notch. Open each pilot with the #4 self-centering bit through the body's own hole,
   then drive 3 × #4 × 1/2" brass flat heads down. Nothing screws up into the posts: a screw from below tears a post off.
3. **Rubber:** stretch a 3" ID × 1/8" O-ring round all 3 posts, in their grooves, after the body is screwed down.
4. **Switches:** press 2 inserts into each `sling_leaf_mount` and screw a leaf switch to it (2 × M3 × 16 through the
   eyelets, long blade on the outside). From underneath, feed the blades up through their hole and screw the flange on
   (2 × #6 × 1/2" pan heads, snug). Slide each mount toward the rubber until the blade closes, back it off just past
   open (a paper's thickness), and hold it away from the rubber while you tighten: tightening tends to pull it closed.
   The blade must not touch the sides of its hole.
5. **Wire:** one wire on each switch's 2 back tabs (the side tab isn't connected). A sling's two switches go in
   parallel.
6. Put the cover on (3 × M3 × 6) once it passes.

**Test:** nothing prints at rest; a poke anywhere along the rubber prints the switch; `k 2` / `k 3` fire hard.

### Pop bumpers

> **The pop switch is being redesigned.** The switch in steps 5–6 (a screw hanging from the skirt that swings into a
> washer) gives phantom hits in real games: the hanging screw is a pendulum, and one pop firing shakes the others
> closed. It is being replaced with Gottlieb-style pop bumper leaf switches. Build the rest of the pop as below, but
> wait for the updated switch before you wire one.

3D guide: `artifacts/pop_install/Pop Bumper Install.html`.

Order matters, because the body's cap is wider than the holes in the collar, skirt and ring: collar, skirt, ring,
body, then everything underneath.

1. **Collar + skirt:** centre `pop_collar` on the light hole, then lay the skirt on it with its boss down the 7/16"
   hole. Thread the contact screw into the boss once to cut the thread, then take it out (too tight: open it with a
   7/64" bit, taped at 3/8").
2. **Ring:** push the two M3 × 60 countersunk rods down through the ring and spin a plain M3 nut up each one, tight under
   the ring, with threadlocker. Lay the ring on the skirt with the rods down through the skirt and the 3/16" holes.
3. **Body:** press 2 inserts into its base. Lower its post through the ring, skirt and collar; 2 × M3 × 25 from below.
4. **Underneath:** bolt the solenoid to `pop_bracket` (2 × M4 × 8) and screw the bracket on. Pin the yoke into the
   plunger (M3 × 16 + lock nut), put the rods through its ends and clamp each rod with a nylon lock nut above and below
   the yoke, set so the ring rests 13/16" above the playfield.
5. **Switch:** put an M6 washer with the signal wire's ring terminal in one contact plate's pocket; the other plate is
   a spacer. Screw the plates on loosely under the 7/16" hole (2 × #6 × 1/2" pan heads). The contact screw is a silver
   M3 flat head cut to 20 mm, with a stranded ground wire soldered on just above the head. Push it up through the
   washer into the skirt's boss until its head is about 3/8" below the board.
6. **Centre:** with the cabinet at its playing slope, slide the plates until the screw hangs in the middle of the
   washer, touching nothing, and tighten.
7. **Check at rest:** the solenoid's plunger is pushed all the way up with the ring 13/16" up.

**Test:** tap the skirt on every side: the switch prints each time. `k 4`–`k 6`: the ring slams down 1/2".

### Saucer

3D guide: `artifacts/mech_install/Saucer_Install.html` (and `artifacts/kicker_direct/` for the kicker on its own).

The solenoid hangs tilted 65° under the back of the cup, and the fork on its tail rod comes up through the cup's two
slots to kick the ball out.

1. **Cup:** push it up into its hole and screw the flange to the 2 pilots nearest the hole (#6 × 3/4"). The IR
   module's head goes up into the pocket under the cup's floor; its board lies flat under the flange, held by its clip
   and a dab of hot glue. **Never put a metal screw through a sensor board:** it can short it.
2. **Coil:** bolt it to `saucer_bracket` (2 × M4 × 8 from outside), rod end toward the notched end. Screw
   `saucer_fork` onto the tail rod by its trapped nut, then back it off up to half a turn so the fingers point straight
   out from the wall.
3. **Bracket:** fingers up into the cup's slots, flange on the other 3 pilots (#6 × 1/2" pan heads). Keep the coil
   leads clear of the supply's fan below.

**Test:** a ball in the cup prints the saucer switch; `k 7` throws it out toward the right inlane.

### Ball trough and release

3D guides: `artifacts/mech_install/Ball_Release_Install.html`, `artifacts/mech_install/Trough_Sensors_Install.html`.

Drained balls roll down the return rail in the right apron to a pocket at its end. Three IR sensors in the rail see
the pocket ball and the 2nd and 3rd balls behind it, so the game always knows how many balls are home. The release coil
under the pocket pops the front ball up, and the apron's hood turns it into the plunger lane.

1. **Sleeve:** push `ball_release_sleeve` up into the 1" pocket hole from below: top a hair under flush, key slot on the
   side away from the rail.
2. **Cap and coil:** screw `ball_release_cap` onto the release coil's tail rod by its trapped nut, then back it off (up
   to a turn) until its key rib points toward the bracket wall. Bolt the coil to `ball_release_bracket` (2 × M4 × 8,
   rod end up). From below, push the cap up into the sleeve with the rib in its slot and the sleeve's lug in the
   plate's notch, and screw the bracket on (2 × #6 × 1/2"). The sloped top is high on the side away from the plunger.
   Slide the coil in its slots until the cap moves freely, then tighten.
3. **Trough sensors:** from the back of `apron_right`, push a TCRT5000 head on its 4-wire lead into each of the 3 rail
   pockets, lenses toward the window, with a dab of hot glue. Run the leads under the cover to the 1/4" wire hole.
4. **Sensor boards** (trough 1–3 and the shooter): hot-glue each one flat under the playfield, pot facing down. Check
   each board's power LED lights.
5. **Level:** the return rail only drops about 1.5%. A lone ball rolls to the pocket, but a queued ball can stop on the
   rail unless the cabinet leans very slightly to the right (under 1°, set with the levelling feet).

**Test:** test mode shows trough 1, 2 and 3 closed with balls in front of them. With three balls queued, `k 8` pops
exactly one onto the plunger and the next rolls into the pocket.

### IR sensors: lanes and shooter

3D guide: `artifacts/mech_install/Lane_Sensors_Install.html`.

A TCRT5000 sees the ball by bouncing infrared off it from 1–5 mm away. Each looks up through the slot of a printed
`ir_cup`, flush with the playfield.

1. **Lanes:** push each module's head up into its cup, board pointing toward the back of the playfield, pot facing
   down, and hold the board with 2 dabs of hot glue on its edges (off the IR parts and the pot).
2. **Shooter lane:** the head sits on a 4-wire lead (there's no room for a whole module there), pushed up into its cup
   with a dab of hot glue. Its board goes with the trough boards.
3. Set each module's sensitivity screw on the finished, lit playfield (room light and art change the reading). A head
   pushed too close to the ball can read open again: set the depth by testing with a ball, then glue.

**Test:** each lane prints when a ball sits on it and when one rolls over fast. A ball resting against the plunger tip
reads the shooter switch closed.

### Standup targets

3D guide: `artifacts/mech_install/Targets_Install.html`.

One housing holds both targets along the left wall. Each face is on a pivot arm. A hit swings it back onto a hard
stop, and a nub on its back presses a leaf switch lying in the housing. The wires go down 1/4" holes drilled at 45°,
because the playfield rail is under this edge.

1. **Switches:** solder 2 wires to each switch's 2 back tabs. Its side tab must point up when the switch lies with its
   long blade toward the playfield; if yours points down, snip it off.
2. Press an M3 insert into each pivot boss. Screw the housing down (4 × #4 × 1/2" flat heads).
3. Feed each switch's wires down its 45° hole, lay the switch in its pocket (stack against the back wall, blades through
   the end slot) and screw its clamp on (2 × #6 × 3/4" pan heads). The clamp's sloped rib pushes the stack back.
4. **Faces:** drop each arm's ring over its boss with a `target_sleeve` inside the ring and the return spring behind
   the face, and an M3 × 16 down through the sleeve. The sleeve is a little taller than the arm, so the arm swings free
   with the screw tight.

**Test:** a light push on each face prints the target and it springs back. A hard push stops on the housing, not on the
switch. If a face doesn't trigger, bend that switch's long blade a hair toward it.

### Spinner

3D guide: `artifacts/mech_install/Spinner_Install.html`.

1. **Find the magnet's south face first:** the A3144 only switches on a south face. Power the sensor (5 V + ground,
   10 kΩ from 5 V to its output) and watch the output on a meter: it drops from ~5 V to ~0 V when the south face is held
   to the sensor's printed face. Mark that face.
2. **Print the flag with a pause** on the last layer where the round magnet pocket is still open in the preview
   (~32.4 mm), supports off, brim on. At the pause: a drop of CA in the pocket, the magnet in, marked face up, pressed
   down (unglued, it jumps up to the nozzle). In the same pause, a 15 mm piece of 8 mm steel rod goes into the long
   ballast pocket with CA; it makes the flag always swing back to hanging straight down.
3. Tap a 693ZZ bearing into each end of the hub.
4. Solder 3 wires to the A3144, heat shrink each joint, seat it in the left wall's pocket (printed face toward the
   lane) with a dab of hot glue.
5. Press 2 inserts into each wall, feed the sensor wires down the hole as the left wall goes on, and fit both walls
   (M3 × 25 from below).
6. **Axle:** an M3 × 60 countersunk from the left through the left wall, both bearings and the right wall, magnet end of
   the flag toward the left wall, nylon lock nut on the right, snug. The cones on the walls bear only on the bearings'
   inner rings, so the flag spins free. Fit the spinner before the ramp: the ramp's outer wall sits beside it.

**Test:** flick the flag: one count per full turn, none for a swing that falls back, several turns of coasting, and it
always comes to rest hanging straight down.

### Spinning disc

3D guide: `artifacts/mech_install/Disc_Install.html`.

1. Push the N20 motor up into `disc_motor_mount` until its gearbox face stops on the lip, and screw `disc_motor_strap`
   across its end cap (2 × M3 × 8). Screw the mount under the disc hole.
2. **Direction:** the disc should spin counter-clockwise seen from above (the spiral arms trail behind that spin). The
   firmware can't reverse it, so wire the motor through a pair of Wagos with its diode (1N5408, stripe to +), run
   `d 30`, and swap the two motor leads if it turns the wrong way.
3. Press the disc onto the shaft, flush with the finished playfield.

**Test:** `d 7` turns it slowly, `d 50` spins it fast.

### Insert lights

3D guide: `artifacts/mech_install/Insert_Lights_Install.html`.

1. Cut one piece per insert from the WS2812B strip (across the copper pads) and solder the chain wires to it.
2. Stick it LED-up in an `insert_led_holder` (the saucer light uses `insert_led_holder_saucer`, trimmed edge toward the
   saucer cup). Push the holder's tabs up into the insert's bore, drill 2 pilots through its holes and screw it on
   (2 × #4 × 1/2" flat heads).
3. Chain them in the order listed in the firmware README, following the strip's arrows (DOUT of one to DIN of the
   next).

**Test:** `l` in test mode lights them red, green, blue; in attract they chase in order.

### Walls, posts, ramp, lanes

3D guides: `artifacts/mech_install/Walls_Install.html`, `artifacts/mech_install/Ramp_Install.html`.

- **Inserts first:** an M3 insert in every 4 mm hole in the parts' undersides.
- **Walls, posts, aprons:** set each part on its holes and drive M3 × 25 up from under the playfield. The two inlane
  dividers and the plunger-lane wall take #4 × 1-1/4" pan heads instead (balls hit both faces, so there's no room for
  an insert boss). Where the top arcs sit over the side rails, a #6 × 1-1/2" flat head goes down through the arc's
  boss.
- **Posts:** O-rings on 7 posts. The two at the tops of the inlane guides stay bare.
- **One-way gate:** hang the flap at the top of the lane on an M3 × 30 axle into the insert in `lane_wall_3`. Hold
  the gate arm while you tighten it.
- **Ramp:** glue the 4 pieces on their lap plates. Press 2 inserts into the entrance bosses and 1 into each leg's foot.
  The entrance takes 2 × M3 × 25 from below; each leg stands on a top-lane guide and takes an M3 × 50 up through the
  playfield and the guide. The arm tabs reach the cabinet side; screwing them in is optional (a short driver fits),
  and a screwed arm must come out before the playfield lifts. Slide `ramp_underblock` in under ramp piece 1.
- **Ramp sensor:** a TCRT5000 head on a 4-wire lead pushes into the pocket in the front of the drop tube under the cup,
  with hot glue. Its lead runs down the cabinet's left side and down the target housing's front 45° hole.

**Test:** roll balls through every lane and round every wall; a made ramp prints once, a ramp that rolls back doesn't.

### Plunger

3D guide: `artifacts/mech_install/Plunger_Install.html`.

1. Glue `plunger_sleeve` into the 1/2" hole in the front panel, flush with the outside.
2. Press an insert into `plunger_collar` and `plunger_knob` (M3 × 6 set screws).
3. On the bench, slide onto the 8 mm rod (147 mm) from the inside end: the O-ring bumper, the collar (set screw loose),
   the spring, one `plunger_spring_spacer`. Push that bundle into the housing's open back so the rod comes out through
   the end cap.
4. Feed the rod's inside end through the sleeve and screw the housing to the panel (4 × #6 × 3/4" pan heads; pilots in
   [drilling.md](drilling.md)).
5. Push the knob onto the outside end and lock its set screw.
6. **Rest point:** slide the collar on the rod so that at rest the rod tip is about 3/8" inside the panel and a ball
   resting against it sits over the shooter IR cup. Tighten the collar through the housing's slot (1.5 mm hex key).

**Test:** pull and let go: the collar stops on the O-ring and a ball reaches the top of the lane. Too weak: add the
second spacer, as long as the spring's coils don't touch at full pull. Too strong: no spacer.

## Stage 7: sound, display, backbox

3D guide: `artifacts/mech_install/Sound_and_Display.html`. Wiring: [wiring.md](wiring.md#backbox).

1. Build the sound folder with `python tools/build_sd.py` and copy the same `mp3` folder onto both microSD cards.
2. Mount the speakers and the score display on the printed backbox panel and land their leads on the Wagos in the
   backbox.
3. Fit the backbox on its hinges and barrel bolts.

**Test:** the siren at power-up, the display showing dashes in attract, `s 5` and `s 16` in test mode play on the two
players.

## Stage 8: play

- Run `x` in test mode once everything is wired: both flippers, both slings and a pop fire at the same instant. Pass =
  the ESP32 doesn't restart and the 24 V supply doesn't cut out.
- Tune kick strengths live in test mode (`p` and `t`) and copy the values you like into `config.h`.
- Art: waterslide decals under the playfield's clear coats ([finishing.md](finishing.md), [art.md](art.md)).
- Clear top and lockdown bar: [parts.md](parts.md) (glass rails section).

## Open items on the example build

- **Pop bumper switches:** being replaced (see Pop bumpers).
- **Pop lights:** the 3 pop lights are at the end of the firmware's LED chain but have no holder yet.
- **Tilt:** none fitted. The firmware reads MCP pin B7 if you add one.
- **Clear top, glass rails, lockdown bar:** designed, not fitted.
