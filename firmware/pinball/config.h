// =====================================================================================================================
//  Tabletop pinball - hardware map and tuning. Everything you might need to change lives in this file.
//  Board: ESP32 DevKitC (ESP32-WROOM-32, 38 pin), Arduino core for ESP32 3.x.
// =====================================================================================================================
#pragma once
#include <Arduino.h>

// ---------------- coils: one GPIO -> one XY-MOS (D4184) board each ----------------
// Pins chosen to avoid ESP32 strapping pins that wiggle at boot (0, 2, 5, 12, 15), so no coil can fire on power-up.
// GPIO 14 also puts out a short PWM burst while the ESP32 boots, so it drives the disc motor (a twitch there is
// harmless) instead of a coil. (Until 2026-10-23 the right sling was on 14 and the disc on 19.)
enum Coil : uint8_t { C_FLIP_L, C_FLIP_R, C_SLING_L, C_SLING_R, C_POP_A, C_POP_B, C_POP_C, C_SAUCER, C_RELEASE, C_DISC, NUM_COILS };
static const uint8_t COIL_PIN[NUM_COILS] = {
  25,   // left flipper        (same as the bench test)
  26,   // right flipper       (same as the bench test)
  27,   // left slingshot
  19,   // right slingshot
  13,   // pop bumper A  (79,582)
  4,    // pop bumper B  (164,592)
  16,   // pop bumper C  (122,512)
  17,   // saucer kicker
  18,   // ball release (trough pocket)
  14,   // spinning disc motor (N20, PWM speed)
};
static const char *COIL_NAME[NUM_COILS] = {"flip L", "flip R", "sling L", "sling R", "pop A", "pop B", "pop C", "saucer", "release", "disc"};

// Kick = KICK_DUTY power for KICK_MS. Hold = PWM duty after the kick (flippers only). All coils are 12 V parts run at
// 24 V, so kicks are short and nothing but the flippers is ever held.
static const uint16_t KICK_MS[NUM_COILS] = {35, 35, 20, 20, 25, 25, 25, 30, 15, 0};
// Kick power (PWM duty during the kick). The ball release and the saucer both throw the ball UP out of a hole, with
// the glass 78 mm above the playfield: full power can hit it. Release: it only has to lift the ball over the 4 mm
// pocket lip. Bench B2 (2026-11-02, tilted scrap board + rail strip, 15 ms): 0.40-0.50 the cap didn't move, 0.60 the
// ball rocked, 0.70 almost, 0.80 out every time -> 0.80. Saucer (direct kicker,
// bench 2026-10-29): 35 ms at full power kicked it out every time with a light hop. Here 30 ms at 0.85: a bit softer.
// Final tune on the playfield: lower it until a kick fails, then go back up 0.10 for margin.
// 2026-11-29 release on the real playfield: 0.80 x 15 ms barely moved the cap (no ball) -> 1.0 (user)
static const float    KICK_DUTY[NUM_COILS] = {1, 1, 1, 1, 1, 1, 1, 0.85f, 0.90f, 0};
static const float    HOLD_DUTY_FLIP     = 0.25f;     // proven on the bench: coil stays cold
static const uint32_t FLIP_MAX_HOLD_MS   = 10000;     // safety: release a flipper held this long
static const uint16_t AUTO_COOLDOWN_MS   = 120;       // sling/pop can't re-fire faster than this
static const uint16_t AUTO_REARM_OPEN_MS = 50;        // ...and only after its switch has read open this long since the
                                                      // kick (a sling's rubber rebounds onto its own switch; bench 10-31)
// Power limiter: how many coils OTHER than the flippers may kick at once; more wait in a queue (max 35 ms). Coils
// measure 6.2 ohm = 3.9 A per kick at 24 V (audit E8); the supply is a 14.6 A Mean Well LRS-350-24. The flippers never
// wait, so the worst case is both flippers + 1 other = 11.7 A, + ~0.8 A for the 5 V side and the disc motor = 12.5 A.
// A 2nd other coil would make 16.4 A: over the supply. One ball can't hit two pops/slings at once, so a wait is rare.
static const uint8_t  MAX_SIMULTANEOUS_KICKS = 1;
// The N20 is a 12 V motor on the 24 V supply: duty 0.5 = 12 V average. Never go above DISC_DUTY_MAX.
// Disc behaviour (user, 2026-12-01, after watching 1-50% on the playfield: 1-5% hums without turning, 7% turns
// slowly, 50% flies): attract = off, with a slow 7% turn now and then; normal play = still; multiball = jumps
// between 30/40/50% for the whole mode. "Subject to change": tune here.
static const float    DISC_DUTY_ATTRACT      = 0.07f;
static const uint32_t DISC_ATTRACT_ON_MS[2]  = {3000, 6000};     // random on time
static const uint32_t DISC_ATTRACT_OFF_MS[2] = {8000, 20000};    // random still time between turns
static const float    DISC_MODE_STEPS[3]     = {0.30f, 0.40f, 0.50f};
static const uint32_t DISC_MODE_HOLD_MS[2]   = {1500, 3000};     // each speed lasts this long (random)
static const float    DISC_DUTY_MAX      = 0.50f;
static const uint32_t PWM_FREQ = 1000;
static const uint8_t  PWM_BITS = 10;

// ---------------- buttons (direct to the ESP32, closed = LOW) ----------------
static const uint8_t PIN_BTN_L = 32;     // internal pull-up
static const uint8_t PIN_BTN_R = 33;     // internal pull-up
static const uint8_t PIN_START = 34;     // input-only pin: needs a 10k pull-up resistor to 3.3 V

// ---------------- playfield switches: MCP23017 (hw.cpp scans 0x20..0x27 at boot; MCP_ADDR = first guess) ----------------
static const uint8_t PIN_SDA = 21, PIN_SCL = 22, MCP_ADDR = 0x27;   // measured 2026-11-20 (Waveshare board default)
// Ball trough (decision Q1, 2026-10-23): 3 IR sensors in the return rail at the pocket (TROUGH_1) and the 2nd and 3rd
// ball spots. They replace the drain switch (was A6) and the right-outlane switch that was wired in parallel with it.
// TROUGH_3 is the 17th input: the MCP23017 is full, so it goes straight to GPIO 39 (input-only; the IR module's own
// output pull-up is enough).
enum Sw : uint8_t {
  SW_SLING_L, SW_SLING_R, SW_POP_A, SW_POP_B, SW_POP_C, SW_SAUCER, SW_TROUGH_1, SW_SHOOTER,   // MCP port A, bits 0-7
  SW_LANE_I, SW_LANE_S, SW_LANE_U, SW_TARGET_C, SW_TARGET_Y, SW_RAMP, SW_TROUGH_2, SW_TILT,  // MCP port B, bits 0-7
  SW_TROUGH_3,                                                                               // GPIO 39
  NUM_SW
};
static const uint8_t MCP_SW = 16;             // inputs 0..15 come from the MCP23017, the rest from ESP32 pins
static const uint8_t PIN_TROUGH_3 = 39;
static const char *SW_NAME[NUM_SW] = {"sling L", "sling R", "pop A", "pop B", "pop C", "saucer", "trough 1", "shooter",
                                      "lane I", "lane S", "lane U", "target C", "target Y", "ramp", "trough 2", "tilt",
                                      "trough 3"};
// Must read closed this long (ms) before a closure counts. 1 ms for the fast, brief ones (IR sensors on a fast ball,
// the pop contact screw), 2 ms for the rest, longer for the tilt bob and the trough (balls there sit still).
static const uint8_t DEBOUNCE_ON_MS[NUM_SW] = {1, 1, 1, 1, 1, 1, 5, 1,     // slings, pops, saucer, trough 1, shooter
                                               1, 1, 1, 2, 2, 1, 5, 5,     // lanes, targets, ramp, trough 2, tilt
                                               5};                         // trough 3
// The trough count only counts once all 3 sensors have been still this long (balls roll past the 2nd/3rd sensors
// on their way to the pocket).
static const uint32_t TROUGH_SETTLE_MS = 500;
static const uint8_t DEBOUNCE_OFF_MS = 6;     // must read open this long

// Spinner: the A3144 hall sensor goes straight to an ESP32 pin with an interrupt, not through the MCP23017, so a fast
// spin (a pulse of 2-3 ms per turn) is never missed. GPIO 36 is input-only with no pull-up: fit a 10k resistor from
// GPIO 36 to 3.3 V. The A3144 needs 4.5 V or more: power it from the 5 V line. (MCP B6 is trough 2 now.)
static const uint8_t  PIN_SPINNER = 36;
static const uint32_t SPIN_CONFIRM_US = 30;   // a sensor low must hold this long (disc motor spikes are a few us)
static const uint32_t SPIN_ARM_US = 5000;     // a turn counts only after the sensor was steadily OFF this long
                                              // (kills switching chatter; a 25 turn/s spin is still off ~28 ms a turn)

// Tilt: a swinging plumb bob touches several times per nudge. After a warning, ignore it for this long.
static const uint32_t TILT_IGNORE_MS = 1000;

// ---------------- score display: MAX7219 8-digit module (bit-banged) ----------------
// GPIO 2 / 5 / 12 are strapping pins; that's fine here because the MAX7219's inputs don't pull them either way at boot.
static const uint8_t PIN_MAX_DIN = 2, PIN_MAX_CLK = 5, PIN_MAX_CS = 12;
static const uint8_t DISPLAY_BRIGHTNESS = 1;  // 0..15

// ---------------- lights: WS2812B chain (one data wire) ----------------
static const uint8_t PIN_LEDS = 23;
// Chain order = the order the LEDs are wired in (2026-12-03 insert lights guide, artifacts/mech_install "lights"): data
// from plug L pin 2 -> saucer, spinner, ramp, C, Y, lane I, S, U, shoot again. The 3 pop lights have no holder yet (the
// pop centre underside has the body screws and the yoke): they sit at the END, so the 9 inserts work without them.
enum Led : uint8_t { L_SAUCER, L_SPINNER, L_RAMP, L_C, L_Y, L_LANE_I, L_LANE_S, L_LANE_U, L_SHOOT_AGAIN,
                     L_POP_A, L_POP_B, L_POP_C, NUM_LEDS };
static const uint8_t LED_BRIGHTNESS = 255;    // 0..255. Full: 12 LEDs x 60 mA = 0.72 A at full white, fine on the 5 A supply (2026-11-16: user wants max brightness)

// ---------------- sound: TWO DFPlayer Minis, so music and effects play at the same time ----------------
// EFFECTS player on UART1, MUSIC player on UART2 (TX only). Each has its own microSD card with the SAME "mp3" folder;
// the firmware picks the player per sound (SND_MUSIC below). Each player drives 2 of the 4 x 4-ohm 3 W speakers wired
// in series (8 ohm). A new sound on a player cuts off whatever that player was playing.
static const uint8_t PIN_DF_TX = 15;          // ESP TX -> effects DFPlayer RX (through a 1k resistor). GPIO15 idles high
static const uint8_t PIN_DF_RX = 35;          // effects DFPlayer TX -> ESP (optional)
static const uint8_t PIN_DF2_TX = 0;          // ESP TX -> music DFPlayer RX (through a 1k resistor). GPIO 0 is the boot
                                              // pin: the DFPlayer's RX doesn't pull it low, so the ESP32 still boots
                                              // (check it once: docs/audit.md E13)
static const char *const NET_HOSTNAME = "pinball";   // Wi-Fi name of the machine (pinball.local)
static const uint8_t SOUND_VOLUME = 28;       // effects, 0..30
static const uint8_t MUSIC_VOLUME = 25;       // music, 0..30 (under the effects, so call-outs cut through)
static const uint32_t ATTRACT_SOUND_MS = 120000;   // attract mode: play the attract sound this often
// microSD: folder "mp3", files 0001.mp3 ... (see firmware/pinball/README.md for the list)
enum Snd : uint8_t { S_NONE, S_START, S_LAUNCH, S_POP, S_SLING, S_TARGET, S_LANE, S_SPIN, S_BONUS, S_SAVE, S_DRAIN,
                     S_GAME_OVER, S_SAUCER, S_KICK, S_RAMP, S_READY, S_MODE, S_JACKPOT, S_CHAMPIONS, S_TILT,
                     S_POWER_ON, S_ATTRACT, S_SAVE_END, S_FEED, S_LAST_BALL, S_MODE_END, S_CY_DONE, S_MB_RELEASE,
                     S_TILTED, S_DISC, S_HIGH_SCORE, NUM_SND };
// File numbers 0001-0030 = the order above (S_BONUS 0008 is I-S-U done, S_TILT 0019 is the tilt WARNING, S_KICK 0013
// is the saucer kick). tools/build_sd.py builds the folder from sounds/ by event id. S_DISC and S_HIGH_SCORE have
// numbers; S_DISC isn't played (the disc runs all game), S_HIGH_SCORE plays at game over when the saved high score is beaten.
// true = plays on the MUSIC player (long tracks, may run under the effects); false = EFFECTS player
static const bool SND_MUSIC[NUM_SND] = {
  false,                                                       // none
  true, false, false, false, false, false, false, false,      // start, launch, pop, sling, target, lane, spin, bonus
  false, false, true, false, false, false, false, true,       // save, drain, game over, saucer, kick, ramp, ready, MODE
  false, true, false,                                          // jackpot, champions, tilt warning
  true, true, false, false, false, true, false, false,        // power on, attract, save end, feed, last ball, mode end, cy, mb release
  false, false, false};                                        // tilted, disc, high score

// ---------------- game rules ----------------
static const uint8_t  BALLS_PER_GAME   = 3;
static const uint8_t  BALLS_INSTALLED  = 3;     // balls in the machine (all start in the trough)
static const uint32_t BALL_SAVE_MS     = 10000;
static const uint32_t MODE_MS          = 30000;
static const uint32_t SAUCER_HOLD_MS   = 1400;
static const uint32_t SAUCER_SETTLE_MS = 150;   // switch must stay closed this long before it counts
static const uint32_t FEED_VERIFY_MS   = 2500;  // a fed ball must reach the shooter switch within this, else re-kick
static const uint32_t MB_RELEASE_MS    = 800;   // after the 2nd ball is plunged, the saucer lets go
static const uint8_t  SAUCER_MAX_RETRIES = 5;   // ball (or the sensor) stuck in the saucer: stop re-kicking after this
// Ball search, like a real machine: no playfield switch for this long while a ball is in play -> pulse the slings,
// pops and saucer one at a time to shake a stuck ball loose. Repeats every BALL_SEARCH_REPEAT_MS.
static const uint32_t BALL_SEARCH_MS        = 20000;
static const uint32_t BALL_SEARCH_REPEAT_MS = 10000;
static const uint32_t BALL_SEARCH_STEP_MS   = 300;
