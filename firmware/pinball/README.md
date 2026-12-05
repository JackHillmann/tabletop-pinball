# Tabletop pinball firmware

This is the game program for the ESP32 that runs the whole machine. It handles:
- the flippers
- the coils for the slingshots, pop bumpers, saucer and ball release
- the spinning disc motor
- the 16 playfield switches
- the score display, the insert lights and the sound

`config.h` holds every pin, timing and score rule. It's the only file you should need to edit.

## What you need

- **Arduino IDE 2** with **esp32 by Espressif, version 3.0 or newer** (Boards Manager). Built and tested with 3.3.12.
- **Board:** *ESP32 Dev Module*.
- **No extra libraries.** The MCP23017, the MAX7219 display, the WS2812 LEDs (via the ESP32's RMT peripheral) and the DFPlayer are all driven directly.
- **USB driver:** if the board doesn't show up as a COM port, install the CP210x driver from Silicon Labs.

Open `pinball.ino`, select the board and port, and upload.

## Pin map (ESP32 DevKitC, 38 pin)

| GPIO | Connects to | Notes |
|---|---|---|
| 25 | MOSFET board: left flipper | same pin as `firmware/flipper_test` |
| 26 | MOSFET board: right flipper | |
| 27 | MOSFET board: left slingshot | |
| 19 | MOSFET board: right slingshot | |
| 13 | MOSFET board: pop bumper A (left, 79,582) | |
| 4 | MOSFET board: pop bumper B (top, 164,592) | |
| 16 | MOSFET board: pop bumper C (bottom, 122,512) | |
| 17 | MOSFET board: saucer kicker | |
| 18 | MOSFET board: ball release (trough pocket) | |
| 14 | MOSFET board: spinning disc motor | PWM speed, capped at 50% (12 V average on the 24 V supply). In a game: attract = still with a slow 7% turn now and then, normal play = still, multiball = jumps between 30/40/50% (all in config.h). GPIO 14 puts out a short PWM burst at boot, so it drives the motor, not a coil |
| 32 | Left flipper button → GND | internal pull-up |
| 33 | Right flipper button → GND | internal pull-up |
| 34 | Start button → GND | **needs a 10k resistor from GPIO34 to 3.3V** (this pin has no internal pull-up) |
| 21 / 22 | MCP23017 SDA / SCL | |
| 23 | WS2812B data in: through the **74HCT245** level shifter (A1 → B1), then a 330 Ω resistor | the LEDs need a 5 V signal |
| 2 / 5 / 12 | MAX7219 DIN / CLK / CS: through 74HCT245 A2-A4 → B2-B4 | the MAX7219 needs a 5 V signal too |
| 15 | Effects DFPlayer RX (through a 1k resistor) | |
| 35 | Effects DFPlayer TX | optional |
| 0 | Music DFPlayer RX (through a 1k resistor) | boot pin: the DFPlayer's RX doesn't pull it low, so the ESP32 still boots and uploads with it connected |
| 36 | Spinner: A3144 hall sensor output | **needs a 10k resistor from GPIO36 to 3.3V** (input-only pin, no pull-up). Power the A3144 from 5 V. Counted by an interrupt, so fast spins aren't missed |
| 39 | Trough sensor 3 (IR module output) | input-only pin; the IR module's own output pull-up is enough. Power the module from the **3.3 V sensor regulator** |

**74HCT245 level shifter (DIP-20).** The ESP32's 3.3 V signals are too weak for the LEDs and the MAX7219, so 4 of them
pass through this chip, which outputs 5 V. Pins: **20** = +5 V, **10** = GND (same ground as the ESP32), **1** (DIR) = +5 V
(A side in, B side out), **19** (OE) = GND (always on). Inputs **2-5** (A1-A4) from GPIO 23, 2, 5, 12; outputs **18-15**
(B1-B4) to the LED data (through the 330 Ω), MAX7219 DIN, CLK, CS. Tie the unused inputs **6-9** (A5-A8) to GND. A
0.1 µF capacitor from pin 20 to pin 10, right at the chip (or pin 20 to pin 19, which is tied to GND: same circuit, and on a dead-bug chip 19 sits right beside 20, so the legs stay short).

Coils sit on pins that stay quiet while the ESP32 boots, so nothing fires at power-up (GPIO 14, which pulses at boot, runs the disc motor instead). Every coil has its own XY-MOS (D4184) board. The signal goes to the board's J1 solder pads, and a 1N5408 diode across each coil has its stripe toward +24V.

## Playfield switches: MCP23017 (any address 0x20–0x27: the firmware scans for it at boot)

Each switch connects between its MCP pin and GND. The firmware turns on the chip's internal pull-ups. The **IR sensors**
(lanes, shooter, saucer, ramp, trough) are TCRT5000 modules: VCC to the **3.3 V sensor regulator** (never 5 V: their
output would then be 5 V, too much for the MCP23017), GND, and DO to the MCP pin. DO goes low when a ball is there.

| MCP pin | Switch | MCP pin | Switch |
|---|---|---|---|
| A0 | left slingshot | B0 | top lane I |
| A1 | right slingshot | B1 | top lane S |
| A2 | pop bumper A | B2 | top lane U |
| A3 | pop bumper B | B3 | target C |
| A4 | pop bumper C | B4 | target Y |
| A5 | saucer (IR) | B5 | ramp made (IR) |
| A6 | trough 1 (IR: ball in the release pocket) | B6 | trough 2 (IR: 2nd ball spot) |
| A7 | shooter lane (IR, under the resting ball) | B7 | tilt (optional) |

Trough 3 (the 3rd ball spot) is the 17th input: GPIO 39 (above). Lanes I/S/U (B0-B2) are IR too.

## Lights: WS2812B chain order

Wired in this order, data starting at plug L pin 2 (the shortest route under the playfield; see the Insert Lights
guide). The pop lights have no holder yet, so they sit at the end of the chain and the 9 inserts work
without them:

| # | Light | # | Light |
|---|---|---|---|
| 0 | saucer | 6 | lane S |
| 1 | spinner | 7 | lane U |
| 2 | ramp | 8 | SHOOT AGAIN |
| 3 | target C | 9 | pop A (not wired yet) |
| 4 | target Y | 10 | pop B (not wired yet) |
| 5 | lane I | 11 | pop C (not wired yet) |

## Wi-Fi updates and the wireless console

After the first USB upload, the firmware can be updated over Wi-Fi, and test mode works without a cable.

1. Copy `secrets.example.h` to `secrets.h` (same folder) and fill in your Wi-Fi name, password, and an update password
   you make up. The ESP32 only sees **2.4 GHz** networks. `secrets.h` is in `.gitignore`: never publish it.
   With no `secrets.h` (or an empty `WIFI_SSID`), Wi-Fi stays off and everything works over USB as before.
2. Upload once over USB. At power-up the USB Serial Monitor prints `Wi-Fi connected: <IP> (pinball.local)`.
3. **Update over Wi-Fi:** in the Arduino IDE, Tools > Port shows a network port `pinball at <IP>`. Pick it and upload
   as normal; it asks for the update password. Or from a terminal (after compiling with `--output-dir build`):
   `"%LOCALAPPDATA%\Arduino15\packages\esp32\hardware\esp32\3.3.12\tools\espota.exe" -r -i pinball.local -a <update password> -f build\pinball.ino.bin`
4. **Wireless console:** `python tools/console.py` (or `python tools/console.py <IP>`). It shows the same messages as
   the Serial Monitor and takes the same test-mode commands.

Every coil turns off when an update starts, and the ESP32 restarts when it finishes. If an update fails, the old
firmware keeps running. If new firmware crashes before Wi-Fi comes up, upload over USB to recover.

## Sounds (two DFPlayers: music + effects)

Two DFPlayer Minis, so a long track (the fight song, the attract bells) keeps playing while short effects play over it.
- **Effects player:** GPIO 15 → its RX through 1k (GPIO 35 ← its TX, optional). Volume `SOUND_VOLUME`.
- **Music player:** GPIO 0 → its RX through 1k. Volume `MUSIC_VOLUME` (a bit lower, so call-outs cut through).
- Each player drives 2 of the 4 × 4 Ω 3 W speakers **in series** (SPK1 → speaker A + → A − → speaker B + → B − →
  SPK2), so it sees 8 Ω. Both players on +5 V and GND.
- **Both microSD cards get the same `mp3` folder.** Build it with `python tools/build_sd.py` (your own machine,
  copyrighted clips included: `sounds/sd_card/mp3`, never publish it) or `--public` (shareable `found/` sounds only).
  It picks each event's file from `sounds/` by event id (see `sounds/README.md`).

| File | When it plays | Player |
|---|---|---|
| 0001 | game start | music |
| 0002 | ball launched | effects |
| 0003 / 0004 | pop / sling: not played (they make their own noise) | |
| 0005 | standup target | effects |
| 0006 | top lane | effects |
| 0007 | spinner (every spin, keep it very short) | effects |
| 0008 | I-S-U complete | effects |
| 0009 | ball saved | effects |
| 0010 | ball drained | effects |
| 0011 | game over | music |
| 0012 | ball lands in the saucer | effects |
| 0013 | saucer kicks the ball out | effects |
| 0014 | ramp made | effects |
| 0015 | Multiball ready (saucer lit) | effects |
| 0016 | Multiball starts (the fight song) | music |
| 0017 | ramp jackpot | effects |
| 0018 | CHAMPION BONUS | music |
| 0019 | tilt warning | effects |
| 0020 | power on | music |
| 0021 | attract mode (every 2 min while waiting for a game) | music |
| 0022 | ball save running out (3 s left) | effects |
| 0023 | ball fed to the plunger | effects |
| 0024 | last ball starts | effects |
| 0025 | Multiball ends (stops the fight song) | music |
| 0026 | C-Y complete | effects |
| 0027 | saucer lets go in multiball (instead of 0013) | effects |
| 0028 | tilt | effects |
| 0029 | disc: numbered, not played (the disc runs all game) | |
| 0030 | new high score (at game over) | effects |

## Test mode (use this while wiring)

1. Hold **START** for a full second while you power up. Over Wi-Fi you don't need the button: type `test` in the
   wireless console while the machine is in attract mode (and `play` to leave test mode).
2. Open the Serial Monitor at **115200** baud (or the wireless console, below).

Each switch prints when it opens and closes, every spinner turn prints as `spinner +1 (total n)` and the hall sensor's level as `spinner sensor ON/off`, and the flipper buttons work. Type a command and press Enter:

| Command | What it does |
|---|---|
| `k 0` … `k 8` | Fire one coil once: 0 left flipper, 1 right flipper, 2 left sling, 3 right sling, 4–6 pops A–C, 7 saucer, 8 ball release. Prints the power and kick time it used. |
| `p 8 90` / `t 8 20` | Change a coil's kick **power %** (`p`) or **kick time in ms** (`t`, max 60) live, to tune it on the playfield. Lost at restart: copy the value you like into `KICK_DUTY` / `KICK_MS` in `config.h`. |
| `d 50` | Run the disc motor at 50% (`d 0` stops it; anything above 50 is capped at 50). |
| `x` | Power stress test: both flippers, both slings and a pop fire at the same instant. Pass = the ESP32 doesn't restart and the 24 V supply doesn't cut out. Run it once everything is wired. If it restarts, the boot message says why: `POWER-ON` = the 24 V supply cut out (stagger the flippers a few ms, shorter kicks, or more capacitance); `BROWNOUT` = the 5 V side sagged (cap at the buck output, check its wiring); `PANIC`/`WATCHDOG` = electrical noise (check every coil diode's direction and the single star ground). |
| `w` | Print every switch's state right now (handy for adjusting a sensor). |
| `l` | Light the LEDs red/green/blue for 1.5 s. |
| `s 16` | Play sound 16 (on its own player, music or effects). |
| `?` | Show the command list. |
| `play` | Leave test mode (back to attract). |

In **attract mode** the console also takes `test` (go to test mode), `hi` (print the saved high score) and
`hireset` (clear it).

## Rules

The rules are the same as the playable demo:
- **3 balls.** Ball save gives you the ball back if you drain in the first 10 s after launch, once per ball.
- **Light the saucer:** roll through all three top lanes **I-S-U** (10,000) and hit both standups **C-Y** (5,000).
- **Multiball:** hit the lit saucer (or make the ramp while the saucer is lit).
  - The saucer holds your ball and a second ball comes to the plunger. Launch it and the saucer lets go.
  - For **30 s**, scoring is doubled, spinner spins count triple, and every ramp is a 5,000 jackpot.
- **Champion bonus:** finish 3 multiballs for 100,000.
- **High score:** saved in the ESP32's flash, so it survives power-off. Beat it and the high-score sound plays at game
  over. In attract mode the display cycles through dashes, the last score and `H` + the high score, 2.5 s each.

**How the ball count works (the trough).** All 3 balls live on the return rail. The front one waits in a pocket, and the ball release coil pops it into the plunger lane.
- Three IR sensors in the rail see the pocket ball and the 2nd and 3rd balls behind it, so the game always knows how
  many balls are home, like a modern machine's trough. Once all three have been still for 0.5 s the count is
  "settled". A drain is the settled count going UP (two balls draining together count as two). Feeding a ball makes it
  go down by one, which is not a drain.
- The release only fires when the pocket sensor sees a ball. Trough empty → no kick; the game runs a ball search and
  waits for a ball to come home (in multiball, the saucer lets its ball go instead).
- START needs at least one ball home or on the plunger. If some are missing it says so on the console and starts anyway.
- Multiball needs a ball in the trough for the 2nd ball; with none, the mode runs single-ball.
- Safety net: if every ball is home but the game still counts one in play, the ball ends instead of hanging.
- The shooter-lane sensor (under the resting ball) confirms that a fed ball arrived.
  - No ball within 2.5 s → the kicker tries again (only if the pocket still has the ball), up to 3 times, each at a
    different power. After that it waits 3 s and starts a fresh round.
  - A ball that leaves the sensor and stays gone for 1.5 s counts as in play, so a weak plunge that rolls back doesn't count twice.

**Power limiter.** Besides the flippers, only 1 coil kicks at a time; another waits at most 35 ms. The flippers never wait. Worst case = both flippers + 1 other = 11.7 A, plus ~0.8 A for the 5 V side and the disc motor = 12.5 A, inside the 14.6 A Mean Well LRS-350-24 (each 6.2 ohm coil draws 3.9 A at 24 V). A single ball can't hit two pops or slings at the same instant, so the wait almost never happens. This keeps the supply from cutting out, which would reset the ESP32. Check it with the `x` test once the machine is wired.

**Ball search.** If no playfield switch sees the ball for 20 s while one should be in play (and no flipper button is held), the slings, pops and saucer fire one at a time to shake a stuck ball loose, then again every 10 s.

**Watchdog.** If the program ever hangs for 5 s, the ESP32 restarts, which turns every coil off (a 12 V coil held on at 24 V burns out). Wi-Fi updates switch the watchdog off while they run.

**Kick power.** `KICK_DUTY` in `config.h` sets each coil's strength. The ball release is 90% for 15 ms (if a fed ball doesn't arrive, the retries step through 95%, 85% and 100%) and the saucer 85% for 30 ms: both throw the ball up out of a hole with the glass 78 mm above, so tune them on the bench until the ball just comes out cleanly.
