# Bench tests and build log

Every bench test and in-machine check from the example build, in the order they were done, with what failed and how
it was fixed. Some of the early tests are for designs that were later replaced (the roller-switch rollover in test 1,
the first target and kicker designs): [parts.md](parts.md) and the [build guide](build-guide.md) have the current
design. The early tests ran on a scrap of the same 23/32" birch before the real playfield was drilled.

All of them use the flipper bench rig: ESP32 running `firmware/flipper_test`, **USB power only** (no 24V needed).
The switch goes where the left flipper button goes: **COM → GND, NO → GPIO 32** (same as the pop bumper test,
wiring diagram: `artifacts/wiring_guide/wiring_src.html`). Each click prints `Left flip` on the serial
monitor and lights the left MOSFET board's LED.

KW12-3 switch tabs are numbered: **1 = COM, 3 = NO** (2 = NC, leave it empty).

---

## 1. Rollover switch

> **On hold (2026-10-23):** the KW12-3 needs over 100 g to click and a ball weighs 28 g, so the rollovers are moving to IR sensors. Don't print this version. An IR sensor test will replace this section.

**Parts:** `rollover_flap.stl` + `rollover_holder.stl` (redrawn 2026-10-23; reprint if yours is older),
`jig_rollover.stl`, one KW12-3, 1 × M3×16 + nylon lock nut, 2 × M2×16 + 2 × M2 nuts, 2 × #6 × 1/2" pan-head,
one 3/4" ball. Scrap board at least 4" × 6".

### Build
1. **Slot:** put the jig on the scrap, drill both holes 5/32" straight through, then file out the wood between them
   so you get a 5/32" × 3/4" slot with clean sides.
2. **Hinge:** sit the flap's round end between the holder's two hinge cheeks. Push the M3×16 through, add the lock
   nut, and snug it only until there's no wobble. The flap must still swing down under its own weight.
3. **Switch:** lay the KW12-3 against the holder's tall wall, lever side up, **roller end toward the hinge**, so the
   roller sits under the flap's arm. Put the two M2×16 through the wall slots and the switch, nuts on the far side.
   Leave them loose for now.
4. **Mount:** from below, poke the fin up through the slot and screw the holder to the scrap with the two #6 × 1/2"
   (3/32" pilots, about 3/8" deep).

### Set the switch height (the one thing to get right)
5. Slide the switch **up** until you hear it click. The roller is now pushing the flap up against its stop.
6. Slide it back **down** until the click releases, then about **1 mm** more (a fingernail's width). Tighten both nuts.
7. Check from the top: the fin stands about **1/8"** above the wood and springs back up when you let go.

### Test
| # | Do this | Pass |
|---|---|---|
| a | Wire it to the rig, USB only. Leave it alone. | Nothing prints. No click at rest. |
| b | Press the fin down slowly with a fingertip. | It clicks about **halfway down**, prints `Left flip`. |
| c | Keep pressing until the fin is flush with the wood. | It goes all the way flush without catching, and pops back up. |
| d | Prop one end of the scrap up so it's about as steep as the playfield (6-7°). Roll the ball over the fin 10 times from each direction, some slow, some fast. | **Every** pass prints. The ball doesn't visibly slow down, jump or veer. |
| e | Let the ball go from just above the fin (the slowest possible roll). | It still rolls over and off; it never stops on the fin. |

### If it fails
- **Prints at rest (a):** the switch is too high. Lower it a little and redo step 6.
- **Doesn't click until flush, or misses slow balls (b, d):** the switch is too low. Raise it a hair.
- **Fin catches before flush (c):** note where it rubs (slot end, plate, or switch) and fix it in the CAD. Don't file the part.
- **Ball slows or jumps (d):** note which direction it was rolling; the fin's profile needs changing for that side.

---

## 2. Standup target (C, Y)

Step-by-step 3D guide: `artifacts/target_test/target_test.html`

**History:** the first printed target (2026-10-23 design check) couldn't hold a KW12-3 and its flex strip bent across
the print layers. Redesigned 2026-10-31 around the 2 spare leaf switches (`cad/targets.py`). The first print of that
design (2026-11-03) failed on the bench in three ways, all design errors:
1. The switches could not go in: a stop-box roof sat over the blades and the blade slot was a closed window.
2. The pocket was too tight: the eyelet heads stick out of BOTH faces of the switch stack, and only the back had a relief.
3. Nothing returned the face: the design used the leaf switch's long blade as the return spring, and it is far too weak.
   With the face pushed in, the blade just bent and the switch stayed closed.

v2 (2026-11-03): no front wall (clamp columns 1.2 mm off the stack, the clamp rib sets the stack against the back wall),
blade slot open to the top, stops braced in the layer plane with nothing over the blades, a 45 deg lead-in under each
nub so the face goes on last, a **return spring per face** (0.4 x 5 x 15 mm compression spring from the Dianrui
K-P-051-300 kit, on 2 printed pins), and the wire hole now actually goes through the base. `targets.py` checks the
assembly order: each part is lowered onto the ones before it and must touch nothing.

### Parts
- Printed (PETG, no supports): `target_housing.stl`, `target_face_Y.stl`, `target_face_C.stl`, `target_clamp.stl` x2,
  `target_sleeve.stl` x2. See [parts.md](parts.md).
- 2 leaf switches (the 2 spares), 2 compression springs 0.4 x 5 x 15 mm (spares: 0.3 x 4 x 15, 0.5 x 6 x 15 to tune),
  2 M3 heat-set inserts, 2 x M3x16, 4 x #4x1/2" flat heads, 4 x #6x3/4" pan heads.
- A scrap of 3/4" ply at least 10" x 6", with a scrap strip screwed along one long edge standing ~1" above the top
  (it plays the cabinet side wall). A multimeter with a continuity beep.

### Build
Inserts into the 2 pivot bosses, housing onto the board with its back against the strip (3/32" pilots through its
own holes). Switches: 2 wires soldered on the 2 back tabs, side tab snipped off, dropped straight into their pockets.
Clamps on. If an arm's pivot hole is rough, clean it with a 15/64" bit turned by hand first, and sand any blobs off the
sleeve: with the M3 tight, the arm must swing freely (the sleeve is 0.3 taller than the arm, so the screw clamps the sleeve). Faces lowered straight down onto their bosses (the nub ramp pushes the long blade aside), sleeve (flange
up) + M3x16. Spring onto the face's pin, squeezed, let go onto the short pin on the wall post. The guide shows each step.

### Test
1. Meter on beep, probes on one switch's wires. Nothing beeps at rest. Press each face slowly near both ends: beep
   after ~1 mm, a hard stop after ~2 mm. Let go: the face snaps back and the beep stops. Hold it in for a second and
   let go: it must still come back.
2. Tilt the board ~1" toward you. Roll the ball at each face from different angles, slow to as hard as you can throw.
   Count beeps vs hits.
3. Look at both stops afterwards for white stress marks or cracks.

**Pass:** every hit beeps, no beep at rest, the faces always come back, the stops are unmarked.

**Result (2026-11-04, v2 with the bridged housing):** built, hand check passed. The return springs turned out to be
**not needed**: with the open pockets, the leaf blade alone returns each face, and with the springs fitted the face
took too much force. Build without them (the spring pins can stay, unused). The contacts were checked by eye: the
gold contacts visibly close on every press. Meter test skipped. Ball roll from light to far harder than play: faces always return, still good. **PASSED.**

---

## 3. Saucer kicker (S)

Step-by-step 3D guide: `artifacts/kicker_direct/kicker_direct.html`

**History:** the first kicker (a fork arm on a pivot, driven through a link) failed this test on 2026-10-29: 0 of 10 balls
came out. Its tips swung forward and *down*, but the ball has to climb 8 mm out of the cup. The kicker is now **direct**:
the solenoid hangs tilted under the back of the cup and its tail end pushes a printed fork up through the cup's slots.

### Parts
- Printed (PETG): `saucer_cup.stl` (the 10-28 cup, unchanged), `saucer_fork.stl`, `saucer_bracket.stl`. See [parts.md](parts.md#saucer--cadsaucerpy).
- 1 × 12 V 1039B solenoid; 2 × M4×8 (solenoid to the bracket)
- 3 × #6×1/2" pan (bracket flange), 2 × #6×3/4" pan (cup flange; #6×1/2" is fine for the bench test)
- Scrap 3/4" plywood with a 1-3/8" hole, on blocks at least **4-1/2"** tall (the coil hangs ~4" under the board).
  Raise the back end (the bracket side) about 1" more so the board tilts toward the front like the playfield: the ball must
  rest against the front of the cup, where the kick is aimed.

### Build
1. Cup in its hole from below, flange screws in.
2. The acorn nut is already inside the fork (dropped in at the print pause). Screw the fork onto the solenoid's tail rod
   until it stops, then back it off to the nearest position where the fingers line up with the solenoid's flat sides.
   The fork must not touch the frame (about 1 mm gap).
3. Solenoid onto the bracket wall: 2 × M4×8, mounting face against the wall.
4. From below, feed the fingers up into the cup's two slots and slide the bracket up to the cup flange: its front almost
   touches the flange's back edge. The fingers must sit in the middle of their slots. Drive the 3 flange screws.
5. Push the fork up by hand: it must slide up the slots freely and drop back by itself.

### Test
Wire it as the kicker wiring page shows (`artifacts/kicker_wiring/kicker_wiring.html`). Ball in the cup, **tap** the
left button 10 times, reloading each time. Write down how many came out and how high the ball hopped.

### Result
**PASSED 2026-10-29** (direct kicker): the ball came out every time, with a light hop at full power, so
`KICK_DUTY[C_SAUCER]` was set to 0.85 (`KICK_MS` 30) in `firmware/pinball/config.h`. Final tune on the playfield.

---

## Ramp-made sensor (drop tube)

**Print:** `ramp_cup_test.stl` (2026-11-04): only the ramp's funnel cup + drop tube + head pocket, cut flat at the rim.
It prints rim-down, no supports, ~16 mm tall. Pocket, window and bore are the real `ramp_4` ones, so a pass here counts
for `ramp_4`.

**Setup:** the B1 head on its Cat6 lead, pushed into the pocket on the side of the tube (eyes facing in through the
window), module powered from the ESP32's 3V3 + GND like B1. Hold the piece over a towel, tube down.

**Test:** drop the ball into the funnel 10 times: dead centre, against the rim at different sides, and rolled in fast
along the rim. Watch the module's signal LED.

**Pass:** the LED blinks on every drop, and stays off with nothing in the tube.

**Result (2026-11-05, reprint with the pocket mouth fixed):** the head slides straight in (a little loose: hot glue it in
`ramp_4`, tape is enough for the bench). Signal LED off with the tube empty, on for every ball through the tube.
**PASSED.** `ramp_1`-`ramp_4` are cleared to print.

---

## 4. Spinner (B4)

> **Installed on the playfield 2026-12-01: PASS**, after 3 firmware fixes found there (all in `firmware/pinball`):
> (1) ~10 phantom counts/s from the ESP32 GPIO36/39 Wi-Fi glitch (errata 3.11) → `WiFi.setSleep(false)` + the ISR
> re-reads the pin; (2) the A3144 chatters as it switches, so one pass counted 2–3 → a turn counts only after
> `SPIN_ARM_US` (5 ms) of steady off; (3) the disc motor's brush noise gave ~7 fake counts/s at 50% → a low must hold
> `SPIN_CONFIRM_US` (30 µs). Test mode prints `spinner sensor ON/off` to see where the flag switches it.

**Parts:** `spinner_flag.stl` (with the magnet sealed in, south face up at the pause), `spinner_wall_left.stl`,
`spinner_wall_right.stl`, `jig_spinner.stl`, 15 mm of the 8 mm stainless rod (ballast, 2026-11-09) (reprint if older than 2026-10-23), 2 × 693ZZ, 1 × A3144, 4 M3 inserts,
4 × M3×25, 1 × M3×60 countersunk + nylon lock nut. Scrap 3/4" ply, at least 4" × 6", on 2 blocks (wires go under it).

**Indicator (no laptop):** the ramp-test setup. IR board VCC → 3V3, GND → GND. A3144 (printed face toward you, legs
down): left → 5V/VIN, middle → GND, right → the IR board's **DO** pin. The IR board's signal LED lights whenever the
magnet's south face is at the sensor.

### Build
1. **Holes:** jig on the scrap. 4 wall screw holes **9/64"**, hall wire hole **5/32"**, all straight through.
2. **Bearings:** tap a 693ZZ into each end of the flag's hub, flush, pushing on the outer ring only. Won't start with
   light taps: rolled fine sandpaper in the hole, never force it (the hub wall is 1.6 mm).
3. **Sensor:** cut all 3 legs so **8 mm** sticks out below the black body. Solder 3 wires, heat shrink each. Printed
   face toward the lane, seat it in the left wall's pocket, legs down the narrow slot, the 3 joints side by side in
   the wide bay under it.
   Dab of hot glue. (Left wall from 2026-11-05 or later: the older groove was too small for the joints.)
4. **Walls:** 2 M3 inserts in each wall's base. Feed the sensor wires down the 5/32" hole, lower the left wall, then
   M3×25 from below into both walls.
5. **Axle:** M3×60 from the LEFT through the left wall, the flag (magnet bump toward the LEFT wall, on top at rest) and
   the right wall. Lock nut on the right, snug, not tight.

### Test
| # | Do this | Pass |
|---|---|---|
| a | Let the flag hang. | It hangs straight down. LED off. |
| b | Turn it slowly by hand one full turn. | LED blinks once, as the bump passes the left wall's sensor. |
| c | Swing it about half way up and let it fall back. | LED never lights. |
| d | Flick it hard. | Spins several turns on the bearings, LED blinks every turn, stops hanging straight. |
| e | Prop the board ~6-7° and roll the ball through, slow to hard, 10 times. | The flag spins every time, ball goes through without bouncing back. |

**Result (2026-11-09):** sensor PASSED (one blink per turn, none on a fall-back swing). Flag FAILED to return:
after a ball hit it, or a flick, it stopped wherever it was, sometimes tilted far enough that a ball could pass under
it. Cause: the magnet above the axle nearly balanced the blade (~4.7 g·mm of righting torque, Fusion mass check), less
than the greased 693ZZs' drag (the flag stalls at any angle, so the drag is at least that). Lock nut was barely on, so
not preload. A taped-on M3 × 30 (~46 g·mm) helped but wasn't enough. Fix: 15 mm of the 8 mm stainless rod sealed in
the flag's bottom edge at the magnet pause, ~118 g·mm (~25×). Over-the-top needs ~0.45 m/s at the spinner; any ball
that would reach the top of the table passes it at ~0.65 m/s or more. Swing envelope (r 22) clear of every part. Second find: with the ballast taped on it could still stick, and pulling the walls apart freed it: the wall cones were rubbing the turning bearing shields (only 0.1 mm side play). Flag now 33.2 wide (1 mm total float). Pause ~32.4 mm. **B4 PASSED (2026-11-09):** the taped ballast + spread walls showed the fix; the final flag is printed with the rod at assembly. No mounting change: walls, holes and `jig_spinner` are the same.

### If it fails
- **Won't spin freely:** back the lock nut off a quarter turn. Still stiff: find where it rubs (usually the wall cones on the bearing shields).
- **LED never lights in (b):** the magnet went in upside down (south face away from the sensor), or the sensor is in
  backwards. Check the sensor first: printed face toward the lane.

## 5. Fit tests: LED holder + disc motor mount (2026-11-17)

Guide: `artifacts/fit_tests` (5 steps, real STLs). Measure page for the motor: `artifacts/measure_n20`.

| # | Test | Result |
|---|---|---|
| a | A strip LED piece drops into `insert_led_holder`'s pocket | PASS: square and level, pads toward the wire channels |
| b | `disc_motor_mount` holes line up with the drilled #6 pilots | PASS (x ±40 kept in later versions) |
| c | N20 held in the mount, disc top flush with the board | v1 FAIL: no vertical stop, the motor fell through. v2 (lip + zip tie) FAIL: the tie couldn't squeeze the 4 mm ears, so the motor pushed out by its shaft. **v3 PASS:** the gearbox face bears up on a 1.2 mm lip and `disc_motor_strap` (2 × M3×8 into inserts) clamps the end cap. |

Measured N20: gearbox 11.9 × 9.9, gearbox face to can back 24, shaft 10. Still to check at mounting: the motor turns
the disc counter-clockwise seen from above (before soldering).

## Floor electronics checks (2026-11-19) — all PASSED
- **Ground chain:** meter continuity from the 5 V converter's IN− screw (on GND A) to each of the 10 driver boards' VIN− screws: all 10 beep (proves GND A ↔ GND B link + wires 9/10 + the Cat6 jumpers).
- **J1 ground:** each XY-MOS board's square J1 pad beeps to its VIN− → no separate signal-ground wires needed.
- **Short check before power:** continuity across the converter's IN+ / IN−: no steady beep (a brief beep is just the 4700 µF capacitor charging).
- **First power-on (no playfield, converter output unconnected):** ~24 V at converter IN, plug C pin 1, plug L pins 5 and 6 (vs pin 3); ~5.0 V at the converter output.
- **Each signal wire:** beep from its ESP32 GPIO screw to the board's TRIG/PWM joint, and NO beep from that joint to the square GND pad. Then `firmware/driver_walk` (mains OFF, ESP32 on USB): every board's LED lights in turn, one at a time.

## Floor electronics checks (2026-11-20)
- **driver_walk: PASSED.** All 10 signal wires in (L1 25, L2 26, L3 27, L4 19, L5 13, R1 4, R2 16, R3 17, R4 18, R5 14); LEDs light alone, in order L1..L5 then R1..R5. Mains unplugged, ESP32 on a USB charger only.
- **Coil returns: PASSED (continuity).** Each board's OUT- (16 AWG) to its pin: plug C pins 2-10 = L1-L5, R1-R4; R5 (disc) to plug L pin 4. VIN+ and OUT+ stay empty (VIN+ beeps to OUT+ on the board).
- **5 V cluster:** converter OUT+ to Red A beeps to plug L pin 1; Black beeps to ESP32 GND; Red A to Black: no steady beep.
- **`firmware/mcp_check`: PASSED.** One LED steady = MCP23017 found; R3 = address 0x27 (Waveshare default). Proves VCC (3V3), GND, SDA 21, SCL 22. The game firmware scans 0x20-0x27 by itself.
- **`firmware/input_check`, plug S1: PASSED.** Touch S1 pin 1 (ground) to pin N and driver LED N lights (1-10 = L1..R5); pins 2-10 each lit their own LED, no bridges. Works through heat-shrunk joints where a meter can't reach. Never touch S2 pin 1 (+3.3 V) to ground.
- **Plug S2:** all 10 pins wired, plus a 10k resistor from ESP terminal 36 to 3V3 (either way round). Power-off check: pin 1 (+3.3 V) to pin 2 (GND) must NOT beep: PASSED. Pin 10 to 3V3 also does not beep (the 10k is in between); on the 20k Ω range it reads about 10k. Next: input_check with the jumper on S2 pin 2, touching pins 3-8 (should light L3 L4 L5 R1 R2 R3); pins 9/10 (GPIO 39/36) get a meter beep to the ESP terminal instead.
- **Plug S2 input_check: PASSED** (2026-11-21). Jumper on S2 pin 2, pins 3-8 each lit their own LED (L3 L4 L5 R1 R2 R3). Pin 9 -> ESP SVN (GPIO 39) and pin 10 -> SVP (GPIO 36) beep: PASSED. Note: on USB alone the Mean Well's green LED glows faintly (USB 5 V leaks back through the 5 V converter into the 24 V rail); normal, but unplug USB when done.
- **74HCT245 (dead bug), power-off checks: PASSED 2026-11-22.** Leads soldered at the bench (much easier than inside the cabinet), then legs covered in hot glue. Should beep: 19-10, 1-20. Must NOT beep (a tiny chirp from the capacitor charging is fine): leg 20 to leg 10 must NOT beep; each signal leg (2, 3, 4, 5, 18) to its neighbours must NOT beep. The 0.1 uF cap sits on legs 20 + 19 (19 is tied to GND).
- **First full power-up (job 5): PASSED 2026-11-22.** USB unplugged, playfield plugs not fitted. Red A to the 5 V black Wago 4.9-5.2 V; ESP32 LED on; S2 pin 1-2 = 3.3 V; L pin 1-3 = 5 V; C pin 1, L pins 5 and 6 to the supply's -V = 24 V; no driver LED lit on its own. A short blink of R5 (disc motor, GPIO 14) at power-on is normal: GPIO 14 pulses while the ESP32 boots (longer on a cold start).

## Flipper/start buttons (2026-11-23) PASSED
Power off, probe on the Black Wago: P32/P33/P34 silent with the button released, beep while held (L/R/start). Ohms P34 to 3V3 = ~10k.

## Flippers in the machine (2026-11-23) PASSED
Both flippers mounted on the real playfield (placement templates + shim), coil wires per the harness plan (artifacts/harness) with a 1N5408 in a pair of 3-way Wago 221s at each coil (stripe on the +24 V side), green plugs C2/C3 + L5/L6. firmware/pinball test mode (hold START at power-on, USB unplugged): both bats fire from the cabinet buttons.

## Pop bumpers in the machine (2026-11-24) PASSED
All 3 pops on the real playfield, wired per the harness plan (pops hub tray, coil returns on plug C 6/7/8, switch wires on plug S1 4/5/6). firmware/pinball test mode, switches watched over the Wi-Fi console (`tools/console.py`, telnet port 23):
- **Switches:** push each skirt ~10-20 times. Pass = one CLOSED/open per push, ends on open, and pushing one pop never shows another. Result: A 15+, B 10+, C 13, all clean, no crosstalk.
- **Coils:** `k 4`, `k 5`, `k 6`. Pass = the right ring snaps down once, and no switch closes from the fire itself. Result: all 3 good.
- Problems found on the way: pop A read CLOSED at rest and chattered (a lock nut + coiled ground wire on the contact screw; fixed by soldering the stranded ground straight to the screw, no nut). Pop C read nothing (the M6 washer sat too deep in its pocket so the ring terminal never touched it; fixed with a 2nd washer; the CAD pocket is now 1.3 mm deep so the washer sits proud).
- Not tested yet: a real ball setting the pops off in a game (test mode never auto-fires; needs the ball release + trough).

## Saucer + ball release in the machine (2026-11-25 / 2026-11-29) PASSED
- Saucer (11-25): IR sensor reads the ball both ways, `k 7` kicks it out clean. The first IR board was dead: a metal screw through its mounting hole shorted it (the screw got hot). Every IR board is now hot-glued, never screwed; check its power LED before any ball test.
- Ball release (11-29): two design fixes first. (1) 11-27: the cap could turn in the sleeve, so the sleeve got a stepped bore (13.8 mm guide that keeps the cap's rib in its slot). (2) 11-28: the coil held the cap off the pocket centre, so it rubbed and caught on the ring plate; the bracket's coil holes are now slots: screw the flange down, slide the coil until the cap runs free, then tighten the M4s.
- Hand check: the cap slides up its full travel with light friction and drops back on its own, and can't twist.
- `k 8` at 80% / 15 ms (the bench value): the cap barely moved. At **100% / 15 ms**: the ball hops out of the pocket gently, 4 of 4. Re-check with the apron + hood on.

## Trough + shooter IR sensors in the machine (2026-11-30) PASSED
- Live reads (console `w`, taken fresh after connect): T1-T3 CLOSED with 3 balls home, open when empty; shooter CLOSED with a ball at the cup, open without.
- T2 at first flickered: TCRT5000 heads have a near blind zone, so a head pushed too close to the ball reopens. Set each head's depth by the ball test, then glue.
- `k 8` (100% / 15 ms) pops the pocket ball out. The queue only advances with the cabinet tipped slightly right side down (<1°, set on the feet): the return rail's grade is only ~0.85°, so a ball at rest stays put. Fine-tune the feet later.
- Still open: ball resting against the plunger tip reads shooter CLOSED (waits on the plunger v2).

## Plunger (2026-11-30) v1 FAILED fit; v2 PASSED (2026-12-01)
- v1: M3 insert stuck half out of the 14 mm collar, so the collar wouldn't go into the housing; half-height inserts stripped. v2 collar/housing (docs/parts.md).
- v2 (2026-12-01): installed; a real shot reaches the top of the lane, and a ball resting against the tip reads shooter CLOSED. Rest point ended up with the tip ~3/8" inside the panel.

## Start-up loop (2026-12-02) FIXED
- Symptom: at mains power-on the ESP32 restarted endlessly (disc motor ran, no Wi-Fi, flippers dead), intermittently.
- Test: ESP32 on laptop USB with its 5 V wire pulled from the cabinet supply, mains on, 10 resets from the laptop: 10/10 failed (boot:0x3b, flash checksum errors) = GPIO 12 (a strapping pin) held HIGH at reset by the display line through the HCT245. Display wire unscrewed from P12: firmware loads, then a task-watchdog loop from a spinner (GPIO 36) interrupt storm. Firmware storm guard added: 10/10 clean, then 3/3 clean mains power-ons on cabinet power.
- Final fix (2026-12-04): the ESP32's flash-voltage eFuse burned to 3.3 V, so GPIO 12 is ignored at boot; the display CS went back on P12 and the machine boots every time (docs/wiring.md, Backbox).

## Shooter sensor (2026-12-02) PASS after repair
- The game fed ball after ball: the shooter IR head had lost a soldered wire (pinched when the playfield goes in/out). Resoldered, lead tied flat to the underside: ball against the plunger tip = CLOSED. First full game: 6/6 feeds on the first kick at 90%.

## Pops (2026-12-02) FAIL: switch too insensitive
- Test mode, ~20 hand-rolled hits on the three skirts: 0 closures. Full finger press, both sides x3: A 6/6, B 3/6, C all (with chatter). Contact gap 1.7 mm = ~4 deg skirt tilt.
- Fix to try: 5/32" brass tube over each hanging M3 screw (gap ~1.2 mm), re-centre pop B's plates. Retest the same way.

## Saucer aim (2026-12-02) FAIL
- Test mode kicks at 85% and 75%: both hit the inlane/outlane peg; in games most balls end in the outlane. Power doesn't move the line: aim to be turned ~5 deg toward the inlane (new cup + bracket).

## Flippers (2026-12-02) slipping
- Bats creep up: the bat turns on the shaft. Fix: dimple the shaft under each set screw (bat and crank): mark with the screw at rest angle, centre punch, 3/32" bit ~1 mm deep (full drill cone), blue threadlocker, snug.

## Insert lights (2026-12-03) PASSED
- 9 WS2812B pieces in one chain; `l` LED test over telnet and attract chase all correct after the LED order was reflashed; confirmed in a game.

## Saucer turned kick (2026-12-03) FAIL -> new bracket
- After the swap the ball kicked UP the playfield at an angle: fingers sat under the front of the ball. Cause: coil axis 2.1 mm off in CAD (plunger is centred on the coil face; calipers A 3.4 / B 3.4 / C 8.5 / rod 9.5). New `saucer_bracket.stl` printing. Re-test: test-mode kicks, then tune kick power (softer lands nearer the right flipper pivot); listen for the fork ticking the right cup screw head.

## Saucer new bracket (2026-12-03) PASSED
- With the axis-fix `saucer_bracket.stl` the kick line is right on; no power change needed.

## Sound + display (2026-12-04) PASSED
- 2026-12-03: both DFPlayers wired at the bench (pins are NOT labelled: pins up, microSD slot toward you, right row from the far end = VCC, RX, TX, DAC_R, DAC_L, SPK1, GND, SPK2; both top pads are square, so a square pad does not mark VCC) and landed through to the speaker Wagos.
- LED test (next): mp3 folder on both cards, mains on, Wi-Fi console `s 5` lights the EFFECTS board LED, `s 16` the MUSIC board LED. The LED only lights while a track plays; there is no power LED.
- Steps in the Sound and Display guide (artifacts/mech_install/build.py "sound"). Test = SD folder from `python tools/build_sd.py` on both cards, then music + effects + display check in a game.
- 2026-12-04: both players play on their real pins (`s 5` effects, `s 16` music). The siren didn't play after a cold
  power-up: DFPlayers ignore commands for ~1-3 s after power-on, so the firmware now waits 3 s, sets both volumes and
  then plays the held sounds (passed on a real power cycle). Volumes raised to 28 / 25 (of 30); the SD builder now
  loudness-normalises every clip (some were far quieter than others).
- Display: first lit, then went dark: signal integrity on the 1.2 m run. Slow bit-bang + only changed digits sent + a
  full re-init every second fixed it. Garbled digits during play (coil noise + the display's own current pulses):
  brightness 8 -> 1 made it "way, way better", plus a 0.1 uF cap across VCC/GND at the display's DOUT end.

## Pops in games (2026-12-03 / 2026-12-04) FAIL: phantom hits -> switch redesign
- With the brass sleeves (2026-12-03) C fired reliably and A/B mostly, sometimes late.
- 2026-12-04, after more games: many phantom pops from all 3, and one real pop often sets the other two off. Cause:
  the contact screw hangs free from the skirt like a pendulum, so vibration from any coil (or a nudge) swings it into
  its washer. No screw size or gap setting cures that.
- Redesign: Gottlieb-style pop bumper leaf switches (Marco B-8552) under each pop, worked by a rod down from the skirt
  into the switch's spoon, with the 2 existing wires moved to the switch's tabs. Parts ordered; design follows the
  measurements.
