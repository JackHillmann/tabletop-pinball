# Wiring

How the machine is wired, as built. The game pin map is in [firmware/pinball/README.md](../firmware/pinball/README.md);
the interactive step-by-step pages used during the build are in `artifacts/floor_electronics/`,
`artifacts/hub_pop_wiring/` and `artifacts/mech_install/`.

About **254 wires, ~390 ft** in all. Every wire, with its length and where the length came from, is in
`release/wire_count.py`.

## The ideas that keep it sane

- **The playfield unplugs.** Every playfield wire ends at one of **four 10-pin pluggable terminal blocks** (5.08 mm,
  through-panel pairs) in two printed `plug_bracket`s on the cabinet floor: **S1**, **S2**, **C** and **L**, left to
  right facing the front. Pin 1 is the end nearest the left side wall. Unplug 4 connectors and the playfield lifts out.
- **Each coil needs one wire back.** +24 V goes to every coil right at the coil. Only the coil's return travels back to
  its MOSFET board, which switches it to ground (on these boards VIN+ and OUT+ are joined; check with a meter). A 1N5408
  goes across every coil and the disc motor, stripe toward +24 V.
- **Two +24 V feeds onto the playfield:**
  - **Feed A** (plug C pin 1) for the slings, saucer, ball release, pops and disc;
  - **Feed B** (plug L pins 5 + 6) for the two flippers only, since one terminal pin can't carry every coil at once.
  Keep them as separate red lines under the playfield.
- **One ground point.** The 24 V return, the 5 V converter's ground and the ESP32's ground meet at the power hub on
  the floor.
- **Wire:** 16 AWG stranded (marine 16/2, split, ends taped red or black) for power and coils. Solid pure-copper Cat6
  conductors, used one at a time, for everything else. Never use the Cat6 pairs doubled up in one screw terminal.

## Floor layout

![The cabinet floor: brain plate (left), driver rack (middle), supply (right), power hub and the 4 plugs (front)](../img/floor_electronics.jpg)

Seen from above with the playfield out, back panel at the top:
- **Back-left:** the brain plate (ESP32 on its screw-terminal breakout, MCP23017, 2 DFPlayers, AMS1117 3.3 V
  regulator, the 74HCT245 in its cradle).
- **Back-middle:** the driver rack (10 MOSFET boards + the 4700 µF cap). In front of it, the 24→5 V converter.
- **Back-right:** the Mean Well LRS-350-24 on its plate, terminal end toward the back panel.
- **Front of the electronics:** the power hub, then the two plug brackets.

Exact spots: [drilling.md](drilling.md#cabinet).

## Mains

IEC C14 inlet (switch + 5×20 mm fuse, T8A slow-blow) in the back panel → the supply's L, N and earth terminals.
**Set the supply's input switch to 115 V** (or your mains) before the first power-up. Find the inlet leads' hot,
neutral and earth with the meter's continuity beep: their colours aren't standard.

## Power hub (24 V)

`power_hub.stl` holds three Wago 221-415s and the inline blade fuse holder (7.5 A). Left to right: **GND B, GND A,
+24 V, fuse.**

| # | From | To | Cut length | Wire |
|---|---|---|---|---|
| 1 | Supply +V | inline splice (2-way Wago on a tie mount at the supply's front-left corner) | 340 mm | 16 red |
| 2 | Supply −V | GND A | 460 mm | 16 black |
| 3 | Fuse holder lead | +24 V | ~40 mm | (fuse lead) |
| 4 | Fuse holder lead | inline splice | ~80 mm | (fuse lead) |
| 5 | Converter IN+ | +24 V | 70 mm | 16 red |
| 6 | Converter IN− | GND A | 110 mm | 16 black |
| 7 | 4700 µF cap + | +24 V | 170 mm | 16 red, soldered to the leg |
| 8 | 4700 µF cap − | GND B | 240 mm | 16 black, soldered to the leg |
| 9 | GND B | left column front board VIN− | 210 mm | 16 black |
| 10 | GND B | right column front board VIN− | ~350 mm | 16 black |
| 11 | VIN− to VIN− up each column | 8 jumpers | 45 mm each | single Cat6 |
| 12 | GND A | GND B | 60 mm | 16 black |
| 13 | ESP32 GND | GND A | 170 mm | Cat6 |
| 14 | +24 V | plug C pin 1 (feed A) | 170 mm | 16 red |
| 15 | +24 V | a 3-way Wago, then 2 short leads to plug L pins 5 and 6 (feed B) | 260 mm + 2 × ~50 mm | 16 red |
| 16 | GND A | plug L pin 3 | 280 mm | 16 black |

A board's screw terminal takes one 16 AWG plus one Cat6 conductor, or two Cat6; never two 16s.

## Driver rack (coils)

10 XY-MOS (D4184) boards, two columns of five, row 1 nearest the back panel.

| Board | Drives | ESP32 GPIO | OUT− goes to |
|---|---|---|---|
| L1 | left flipper | 25 | C pin 2 |
| L2 | right flipper | 26 | C pin 3 |
| L3 | left sling | 27 | C pin 4 |
| L4 | right sling | 19 | C pin 5 |
| L5 | pop A | 13 | C pin 6 |
| R1 | pop B | 4 | C pin 7 |
| R2 | pop C | 16 | C pin 8 |
| R3 | saucer | 17 | C pin 9 |
| R4 | ball release | 18 | C pin 10 |
| R5 | disc motor | 14 | L pin 4 |

- **Signal:** one Cat6 wire from the GPIO screw to the board's J1 **round** pad (soldered). The square J1 pad is joined
  to VIN− on the board, so the ground chain grounds it; leave it empty.
- **Return:** OUT− → its plug pin, 16 AWG.
- **Empty:** VIN+ and OUT+ stay empty on every board.
- **Check:** `firmware/driver_walk` (mains off, USB only) lights each board's LED in order L1…R5.

## 5 V and 3.3 V

The converter's 5 V output feeds 3 Wago 221-415s on tie mounts just in front of the brain plate.

| Wago | Connections |
|---|---|
| **Red A** | converter OUT+ (16), plug L pin 1 (16), ESP32 5V, AMS1117 VIN, link to Red B |
| **Red B** | link from Red A, 74HCT245 pin 20, effects DFPlayer VCC, music DFPlayer VCC, display +5 |
| **Black** | converter OUT− (16), AMS1117 GND, 74HCT245 ground bridge, both DFPlayer GNDs, the button ground chain |

The AMS1117-3.3's output goes to **plug S2 pin 1** and powers only the IR sensors. It must be 3.3 V, never 5 V: at 5 V
their outputs would be 5 V, too much for the MCP23017.

## Brain plate

- **MCP23017** (Waveshare board, PH2.0 cable): VCC → ESP32 3V3, GND, SDA → GPIO 21, SCL → GPIO 22. The firmware scans
  0x20–0x27 at boot (this board defaults to 0x27). `firmware/mcp_check` confirms it.
- **74HCT245** (dead-bug in `hct245_cradle`):
  - power: pins 20 and 1 → +5 V (Red B); pins 10, 19 and 6–9 → ground; a 0.1 µF cap from 20 to 19;
  - inputs: A1–A4 (pins 2–5) ← GPIO 23, 2, 5, 12;
  - outputs: pin 18 → 330 Ω (spliced inline near the plug) → plug L pin 2 (LED data); pins 17, 16, 15 → display DIN,
    CLK, CS.
  - Upside down the pin numbers run the other way round: mark pin 1's leg before you flip it.
- **DFPlayers:** VCC → Red B, GND → Black, RX through a 1 kΩ from GPIO 15 (effects) or GPIO 0 (music). SPK1/SPK2 → the
  speaker Wagos.
- **Buttons:** each microswitch's NO tab → GPIO 32 (left flipper), 33 (right flipper), 34 (start). Ground chain: left
  COM → start COM → right COM → one lead to the Black Wago. A 10 kΩ from GPIO 34 to 3V3 (34 has no internal pull-up).
- **Spinner pull-up:** 10 kΩ from GPIO 36 to 3V3 (sharing the screws).

## The 4 plugs

Pin 1 = nearest the left side wall. The cabinet side (back blocks) is listed; the playfield harness uses the same pins.

**C · coils**

| Pin | Signal | Cabinet side |
|---|---|---|
| 1 | +24 V feed A | +24 V Wago (hub wire 14) |
| 2–10 | coil returns: L flipper, R flipper, L sling, R sling, pop A, pop B, pop C, saucer, ball release | OUT− of L1, L2, L3, L4, L5, R1, R2, R3, R4 |

**L · lights, disc, flipper power**

| Pin | Signal | Cabinet side |
|---|---|---|
| 1 | +5 V (LEDs, spinner) | Red A |
| 2 | LED data | 74HCT245 pin 18 via 330 Ω |
| 3 | LED + spinner ground | GND A (hub wire 16) |
| 4 | disc motor return | R5 OUT− |
| 5, 6 | +24 V feed B (left / right flipper) | hub wire 15 |
| 7–10 | spare | |

**S1 · contact switches** (each closes to the ground on pin 1)

| Pin | Signal | Cabinet side |
|---|---|---|
| 1 | switch ground | ESP32 GND |
| 2 | left sling | MCP A0 |
| 3 | right sling | MCP A1 |
| 4 | pop A | MCP A2 |
| 5 | pop B | MCP A3 |
| 6 | pop C | MCP A4 |
| 7 | target C | MCP B3 |
| 8 | target Y | MCP B4 |
| 9 | lane I (IR) | MCP B0 |
| 10 | lane S (IR) | MCP B1 |

**S2 · IR sensors** (3.3 V only)

| Pin | Signal | Cabinet side |
|---|---|---|
| 1 | +3.3 V | AMS1117 out |
| 2 | sensor ground | ESP32 / MCP GND |
| 3 | lane U | MCP B2 |
| 4 | shooter lane | MCP A7 |
| 5 | saucer | MCP A5 |
| 6 | ramp made | MCP B5 |
| 7 | trough 1 | MCP A6 |
| 8 | trough 2 | MCP B6 |
| 9 | trough 3 | ESP32 GPIO 39 |
| 10 | spinner | ESP32 GPIO 36 (+ 10 kΩ to 3V3) |

`firmware/input_check` checks S1/S2 with no meter: touch pin 1 to pin N and driver board LED N lights. **Never touch S2
pin 1 (+3.3 V) to ground.**

## Under the playfield

![The playfield underside, fully wired](../img/underside_wiring.jpg)

The feeds from the plugs go to printed Wago trays (`hub_tray_*`, two Wago 221-415s each) screwed to the underside, and
each device picks up its power and ground from the nearest tray.

| Hub | Carries | Fed from |
|---|---|---|
| A | +24 V feed A | plug C pin 1 |
| G | switch ground | plug S1 pin 1 |
| P / N | +3.3 V / sensor ground | plug S2 pins 1 / 2 |
| V / K | +5 V / 5 V ground (spinner sensor, LED chain) | plug L pins 1 / 3 |
| pops (A + G) | local +24 V and switch ground for the 3 pops | linked from A and G |
| lanes (P + N) | local 3.3 V and ground for lanes I/S/U | linked from P and N |
| trough (P + N) | local 3.3 V and ground for trough 1–3 + shooter | linked from P and N |

- **Coils:** + to hub A (pops: the pops tray; flippers: straight to plug L pins 5/6). − to the coil's plug C pin. Each
  coil's two leads meet its plug wires in a pair of 3-way Wagos, with the diode across them.
- **Contact switches** (slings, pops, targets): one wire to its S1 pin, the other to hub G (pops: the pops tray). Each
  sling's two leaf switches are in parallel.
- **IR sensors:** DO to the S1/S2 pin, VCC to a P hub, GND to an N hub. The trough, shooter and ramp heads sit on 4-wire
  Cat6 leads to their boards. Every board is hot-glued under the playfield: never a metal screw through it (one shorted
  and burned out).
- **Spinner:** A3144 output → S2 pin 10, + → hub V, − → hub K.
- **Insert lights:** one WS2812B chain. Data from plug L pin 2 → saucer → spinner → ramp → C → Y → lane I → S → U →
  shoot again; +5 V and ground from hubs V and K, 3 wires hopping light to light. Mind the strip's arrows (DIN → DOUT).
- **Disc motor:** + to hub A, − to plug L pin 4, through a Wago pair with its diode, so you can swap the 2 motor leads
  if it spins the wrong way (it should turn counter-clockwise seen from above).

The cut length of every playfield wire is in each mechanism's step-by-step page and in `release/wire_count.py`.

## Backbox

Two 1/2" holes (back panel E and backbox back J) carry the sound and display wires up. Eleven 2-way Wagos glued to the
backbox floor join the cabinet leads to short leads soldered on the speakers and display.

- **Speakers:** each DFPlayer drives 2 of the 4 × 4 Ω speakers **in series** (8 Ω): SPK1 → speaker A+ → A− → speaker
  B+ → B− → SPK2. Cabinet leads 30", speaker tab leads 14".
- **Display (MAX7219):**
  - four 1.2 m Cat6 leads from the 74HCT245: DIN (orange), CLK (green-white), CS (green), GND (blue);
  - a separate +5 V lead from Red B;
  - 10" leads to the display's input header.
  On a run this long the firmware bit-bangs slowly and refreshes the display every second; it runs at brightness 1 to
  keep the current pulses down. A 0.1 µF cap soldered across VCC/GND on the display's DOUT-end header helps.
- **GPIO 12 (display CS)** is a strapping pin: high at reset makes the ESP32 run its flash at 1.8 V and it loops in a
  reset ("csum err"). This machine fixed it for good by burning the flash-voltage eFuse to 3.3 V once
  (`espefuse.py set_flash_voltage 3.3V`). Only do that on a module with 3.3 V flash (ESP32-WROOM-32 / D0WD); it can't
  be undone. Moving CS to a non-strapping pin is the other way.
