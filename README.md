# Tabletop Pinball

A homemade, fully playable tabletop pinball machine. It's built from 23/32" birch plywood, about 150 3D-printed
parts, nine cheap 12 V solenoids run at 24 V, and one ESP32. It is finished and plays full games.

**Make it your theme.** The example build is themed for the Iowa State Cyclones: cardinal and gold filament and paint,
I·S·U rollover lanes, C·Y standup targets, a spinning "cyclone" disc and the fight song for multiball. Change the
filament colours, paint, insert letters (`stl/inserts/`), decals and sound files and it can be anything.

![The machine](img/hero.jpg)

[![Watch a full game (YouTube Short)](https://img.youtube.com/vi/Dp2Dv_tyVps/hqdefault.jpg)](https://youtube.com/shorts/Dp2Dv_tyVps)

**[Watch a full game on YouTube](https://youtube.com/shorts/Dp2Dv_tyVps)** · **[Print files on MakerWorld](https://makerworld.com/en/models/3752769-tabletop-pinball-playable-3d-printed-machine)**

- **Playfield:** 15-15/16 × 29-15/16" (about 16 × 30"), tilted 6.5°. It uses a ¾" steel ball and 2" flippers, about
  0.7 scale.
- **Toys:**
  - 2 flippers and 2 slingshots (two leaf switches per sling)
  - 3 pop bumpers (switch upgrade in progress, see Status)
  - I·S·U rollover lanes and C·Y standup targets
  - a spinner with a hall-effect counter
  - a motorised spinning disc
  - a kickout saucer that starts multiball
  - a U-turn ramp back to the left flipper
  - a real ball trough: 3 IR sensors count the balls and a coil feeds the plunger lane
  - a spring plunger
- **Rules:** 3 balls with ball save. Complete the 3 top lanes and the 2 standups to light the saucer, then hit it for
  **Multiball**: 2 balls, 30 s of double scoring and ramp jackpots. Every third multiball earns a champion bonus. The
  high score is saved.
- **Electronics:**
  - an ESP32 DevKitC runs everything
  - 10 XY-MOS (D4184) MOSFET boards drive the 9 coils and the disc motor
  - an MCP23017 reads 16 switches
  - 9 TCRT5000 IR sensors and an A3144 hall sensor (spinner)
  - 9 WS2812B insert lights
  - an 8-digit MAX7219 score display
  - two DFPlayer Minis (music and effects at the same time) into 4 speakers
  - Wi-Fi firmware updates and a wireless test console
- **Power:** an IEC inlet (switch + fuse) feeds a Mean Well LRS-350-24 on the cabinet floor. A 24→5 V converter powers
  the logic and lights.
- **Wiring:** about 250 wires, roughly 390 ft. The playfield side ends in four 10-pin pluggable terminals, so the
  playfield unplugs and lifts out.

## Status (December 2026)

- **Built and working:** cabinet, finished playfield, every mechanism, all sensors, lights, display, sound and the full
  game rules.
- **In progress:** the pop bumper switches. The current design (a screw hanging from the skirt that swings into a
  washer) gives phantom hits. They are being replaced with Gottlieb-style pop bumper leaf switches. The pop bumper
  files will be updated when that's proven; until then treat `pop_*` as experimental.
- **Not fitted yet:** the clear top, the glass rails and the lockdown bar. They are designed and checked in CAD
  ([parts.md](docs/parts.md#glass-rails-lockdown-bar-acrylic-top)).
- **Known quirk:** the ball return rail has only a ~1.5% grade. The queued balls only roll into the release pocket when
  the cabinet leans very slightly to the right (under 1°). The levelling feet set it.

## Under the hood

[![The playfield underside, fully wired](img/underside_wiring.jpg)](docs/wiring.md)

About 250 wires: every one is listed in [docs/wiring.md](docs/wiring.md), with a photo of the cabinet floor.

## Where to start

| You want to… | Read |
|---|---|
| Know what it takes | [docs/bom.md](docs/bom.md): every part to buy, with quantities |
| Print the parts | [docs/parts.md](docs/parts.md): every STL, how many, material, orientation, hardware |
| Build the cabinet | [docs/cabinet.md](docs/cabinet.md) |
| Drill the playfield | [docs/drilling.md](docs/drilling.md): 10 printed "leapfrog" jigs locate every hole, nothing by eye |
| Finish the playfield | [docs/finishing.md](docs/finishing.md) |
| Build each mechanism | [docs/build-guide.md](docs/build-guide.md) |
| Wire it | [docs/wiring.md](docs/wiring.md) |
| Load the game | [firmware/pinball/README.md](firmware/pinball/README.md): pin map, sounds, test mode, rules |
| See what was tested, what failed and how it was fixed | [docs/bench-tests.md](docs/bench-tests.md) |

## Build order

1. **Go/no-go (~$45):** one solenoid flips a ball up a 28" board tilted 6.5°. If it can't, stop here.
2. **Bench flipper:** ESP32 + MOSFET board + button + coil on the desk (`firmware/flipper_test`).
3. **Cabinet:** one 4 × 4 half sheet of birch ([docs/cabinet.md](docs/cabinet.md)).
4. **Playfield holes:** the 10 leapfrog jigs `jig_top_L1` … `R5`, then the under-jigs for the blind pilots
   ([docs/drilling.md](docs/drilling.md)).
5. **Finish the playfield** (inserts, IR cups and the saucer cup go in before the first coat).
6. **Floor electronics:** power hub, driver rack, brain plate ([docs/wiring.md](docs/wiring.md)).
7. **Mechanisms, one at a time:** install it, wire it to its plug pins, then check it in test mode (`k n` fires coil
   n; every switch prints).
8. **Sound, display, backbox, play.**

## Repository map

| Path | What's in it |
|---|---|
| `stl/` | Ready-to-print parts (catalogue: [docs/parts.md](docs/parts.md)). `stl/old_*` holds superseded versions, kept for reference. Don't print them. |
| `cad/` | The scripts that generate every part. Most are Fusion 360 Python scripts. `cad/ramp_underblock.py`, `cad/pop_leaf.py` and the `tools/` scripts are plain Python. `pf_common.py` holds the shared solenoid dimensions; `holes.py` is the master hole list (with an overlap check); `audit_machine.py` places every part in the cabinet and checks for collisions. |
| `layout/layout_locked.json` | **The single source of truth**: every position on the playfield, in mm (origin = bottom-left, y up the table). |
| `firmware/pinball/` | The game (Arduino / ESP32). Everything you'd change is in `config.h`. |
| `firmware/flipper_test`, `kick_test`, `driver_walk`, `mcp_check`, `input_check` | Bench and wiring checks, each described at the top of its `.ino`. |
| `tools/` | `build_sd.py` (builds the microSD sound folder, loudness-normalised), `console.py` (wireless console), art helpers. |
| `sounds/` | Sound sources and credits ([sounds/README.md](sounds/README.md)). Copyrighted clips are not in the repo. |
| `artifacts/` | The interactive 3D step-by-step guides used during the build (open the `.html` files in a browser). |
| `docs/` | Everything above. |

## Units and conventions

- Millimetres unless written in inches (wood sizes are given in inches).
- (x, y) in mm from the playfield's bottom-left corner, y up the table.
- "#4" / "#6" = wood or sheet-metal screws. "M3" / "M4" = metric machine screws. "Insert" = an M3 brass heat-set insert
  (4.0 mm hole, 5.6 mm long) pressed in with a soldering iron.

## Safety

- Mains voltage comes into the cabinet. Wire the IEC inlet and the supply with the cord unplugged, check earth
  continuity, and keep the mains side covered.
- Each coil draws 3.9 A while it kicks (6.2 Ω at 24 V). The firmware lets at most 3 kick at once: both flippers plus
  one other, 12.5 A worst case with the electronics, inside the supply's 14.6 A. A 7.5 A blade fuse sits in the 24 V
  line.
- These are 12 V coils: never hold one on with a bare wire at 24 V. The firmware's short kicks and the flippers' 25%
  hold keep them cool, and a watchdog turns every coil off if the program hangs.

## Licence

- 3D models, CAD and docs: [CC BY-NC-SA 4.0](LICENSE-models.md).
- Firmware and tools code: [MIT](LICENSE).
- The example build's theme (the Iowa State Cyclones) belongs to Iowa State University. No logo artwork, team sounds or
  other marks are included here.
