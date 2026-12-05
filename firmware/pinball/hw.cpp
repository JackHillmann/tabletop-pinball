#include "hw.h"
#include <Wire.h>
#include "esp32-hal-rmt.h"

// =====================================================================================================================
//  COILS
// =====================================================================================================================
static const uint32_t PWM_MAX = (1u << PWM_BITS) - 1;
struct CoilState { uint32_t until = 0; bool kicking = false; bool queued = false; bool flipHeld = false; uint32_t holdStart = 0; uint32_t lastFire = 0; };
static CoilState cs[NUM_COILS];

#if ESP_ARDUINO_VERSION_MAJOR < 3
#error "This sketch needs the ESP32 Arduino core 3.x (Boards Manager: esp32 by Espressif, version 3.0 or newer)."
#endif
static void pwm(uint8_t pin, uint32_t duty) { ledcWrite(pin, duty); }

void coilsBegin() {
  for (uint8_t i = 0; i < NUM_COILS; i++) {
    pinMode(COIL_PIN[i], OUTPUT); digitalWrite(COIL_PIN[i], LOW);
    ledcAttach(COIL_PIN[i], PWM_FREQ, PWM_BITS);
    pwm(COIL_PIN[i], 0);
  }
}

// Kicking coils other than the flippers (the flippers never wait, so they're budgeted separately: see config.h)
static uint8_t kickingCount() {
  uint8_t n = 0;
  for (uint8_t i = 0; i < NUM_COILS; i++) if (i != C_FLIP_L && i != C_FLIP_R) n += cs[i].kicking;
  return n;
}

// Live kick settings: start at config.h, test mode can change them (p / t commands; lost at restart)
static float    kickDuty[NUM_COILS];
static uint16_t kickMs[NUM_COILS];
static bool     kickInit = false;
static void kickDefaults() { if (kickInit) return; for (uint8_t i = 0; i < NUM_COILS; i++) { kickDuty[i] = KICK_DUTY[i]; kickMs[i] = KICK_MS[i]; } kickInit = true; }
void coilTune(Coil c, float duty, int ms) {
  kickDefaults();
  if (duty >= 0) kickDuty[c] = duty > 1 ? 1 : duty;
  if (ms >= 0) kickMs[c] = ms > 60 ? 60 : ms;          // 12 V coils on 24 V: never longer than 60 ms in a kick
}
float coilDuty(Coil c) { kickDefaults(); return kickDuty[c]; }
int   coilMs(Coil c)   { kickDefaults(); return kickMs[c]; }

static void startKick(Coil c) {
  kickDefaults();
  cs[c].kicking = true; cs[c].queued = false;
  cs[c].until = millis() + kickMs[c];
  cs[c].lastFire = millis();
  pwm(COIL_PIN[c], (uint32_t)(kickDuty[c] * PWM_MAX));
}

void coilKick(Coil c) {
  if (c == C_DISC || cs[c].kicking) return;
  if (kickingCount() >= MAX_SIMULTANEOUS_KICKS) { cs[c].queued = true; return; }
  startKick(c);
}

void flipperSet(Coil c, bool held) {
  if (held && !cs[c].flipHeld) {              // pressed: kick, then hold
    cs[c].flipHeld = true; cs[c].holdStart = millis();
    startKick(c);                             // flippers never wait in the queue
  } else if (!held && cs[c].flipHeld) {       // released
    cs[c].flipHeld = false; cs[c].kicking = false; cs[c].queued = false;
    pwm(COIL_PIN[c], 0);
  }
}

void discSet(float duty) { pwm(COIL_PIN[C_DISC], (uint32_t)(constrain(duty, 0.f, DISC_DUTY_MAX) * PWM_MAX)); }

void coilsUpdate() {
  uint32_t now = millis();
  for (uint8_t i = 0; i < NUM_COILS; i++) {
    CoilState &c = cs[i];
    if (c.kicking && (int32_t)(now - c.until) >= 0) {
      c.kicking = false;
      bool flip = (i == C_FLIP_L || i == C_FLIP_R);
      pwm(COIL_PIN[i], (flip && c.flipHeld) ? (uint32_t)(HOLD_DUTY_FLIP * PWM_MAX) : 0);
    }
    if ((i == C_FLIP_L || i == C_FLIP_R) && c.flipHeld && now - c.holdStart > FLIP_MAX_HOLD_MS) {
      c.flipHeld = false; pwm(COIL_PIN[i], 0);   // safety cut-off; player must release and press again
    }
  }
  for (uint8_t i = 0; i < NUM_COILS; i++)
    if (cs[i].queued && kickingCount() < MAX_SIMULTANEOUS_KICKS) startKick((Coil)i);
}

void coilsAllOff() { for (uint8_t i = 0; i < NUM_COILS; i++) { cs[i] = CoilState(); pwm(COIL_PIN[i], 0); } }

// =====================================================================================================================
//  SWITCHES
// =====================================================================================================================
static bool mcpFound = false;
static uint8_t raw[NUM_SW], stable[NUM_SW], pressed[NUM_SW], released[NUM_SW];
static uint32_t changedAt[NUM_SW];
static bool startPrev = false, startEdge = false;

static uint8_t mcpAddr = MCP_ADDR;               // found at boot: any of 0x20..0x27 (the board's A0-A2 jumpers)
static void mcpWrite(uint8_t reg, uint8_t v) { Wire.beginTransmission(mcpAddr); Wire.write(reg); Wire.write(v); Wire.endTransmission(); }

// spinner: counted in an interrupt (see PIN_SPINNER in config.h)
#include "soc/gpio_struct.h"
#include "rom/ets_sys.h"
#define SPIN_HIGH() ((GPIO.in1.val >> (PIN_SPINNER - 32)) & 1)
static volatile uint16_t spinCount = 0;
static volatile uint32_t spinHighSinceUs = 0;
static volatile bool spinWasHigh = true;
static volatile uint32_t spinLowSinceUs = 0;
static volatile bool spinLowArmed = false;
// 2026-12-02 STORM GUARD: the serial boot log showed loopTask stuck inside gpio_isr_loop for 10 s (task watchdog ->
// restart loop) with mains on: the spinner line (GPIO 36) oscillating fast enough that the CPU never left the
// interrupt. A real spinner gives a few edges per magnet pass. More than SPIN_STORM_EDGES edges inside 2 ms = noise:
// the pin's interrupt is switched off right here (direct register write, IRAM-safe) and spinnerService() switches it
// back on 100 ms later. Nothing can starve the CPU any more; spinStorms counts how often it happened.
static const uint16_t SPIN_STORM_EDGES = 40;
static volatile uint32_t stormWinUs = 0;
static volatile uint16_t stormEdges = 0;
static volatile bool spinMuted = false;
static volatile uint32_t spinStorms = 0;
static uint32_t spinIntEna = 0;
static void IRAM_ATTR spinIsr() {             // on every CHANGE of the pin
  // The level is read here, not taken from the edge (direct register read: IRAM-safe), which also drops the ESP32
  // errata 3.11 glitches (~80 ns false lows on GPIO36/39 when the radio/ADC powers up).
  // 2026-12-01 (installed spinner): the A3144 output chatters for <1 ms as it switches ON and again as it switches
  // OFF, so one magnet pass gave 2-3 counts (entry + exit ~40 ms apart). Now a turn counts only on a low that follows
  // SPIN_ARM_US of steady high: chatter re-arms nothing, and the magnet is away ~300 deg of every turn.
  // 2026-12-01 (disc test): the N20 disc motor's brush noise made ~7 fake counts/s at d 50. Its spikes last a few us;
  // the A3144's low lasts ms. So a low must hold for SPIN_CONFIRM_US (sampled every 5 us) or it is ignored and
  // changes nothing (a spike neither counts nor disarms).
  // 2026-12-02: NO busy-wait in here any more. The old version waited up to SPIN_CONFIRM_US inside the ISR on every
  // edge; a burst of noise edges (the disc motor running at boot from GPIO 14's boot pulse, radio start-up glitches)
  // then ate the CPU -> WATCHDOG restart -> GPIO 14 pulses again -> the motor runs again: a restart loop (12-02, ~50
  // failed boots, disc "spinning nonstop"). Now each edge only stores a time: a low counts when it ENDS, if it lasted
  // SPIN_CONFIRM_US (spikes are shorter) and began after SPIN_ARM_US of steady high (chatter doesn't re-arm).
  uint32_t t = micros();
  if (t - stormWinUs > 2000) { stormWinUs = t; stormEdges = 0; }
  if (++stormEdges > SPIN_STORM_EDGES) {
    spinIntEna = GPIO.pin[PIN_SPINNER].int_ena; GPIO.pin[PIN_SPINNER].int_ena = 0;
    spinMuted = true; spinStorms++; return;
  }
  if (!SPIN_HIGH()) {                          // went low: remember when, and whether it began armed
    if (!spinWasHigh) return;
    spinWasHigh = false; spinLowSinceUs = t; spinLowArmed = (t - spinHighSinceUs >= SPIN_ARM_US);
    return;
  }
  if (spinWasHigh) return;                     // high again
  spinWasHigh = true;
  if (t - spinLowSinceUs < SPIN_CONFIRM_US) return;   // a spike: ignore it, the earlier steady high still stands
  if (spinLowArmed) spinCount++;               // a real magnet pass just ended
  spinHighSinceUs = t;                         // the next count needs a fresh steady high
}
uint32_t spinnerStorms() { return spinStorms; }
void spinnerService() {                        // call every loop: un-mutes the spinner 100 ms after a noise storm
  static uint32_t mutedSeenAt = 0;
  if (!spinMuted) { mutedSeenAt = 0; return; }
  uint32_t now = millis();
  if (!mutedSeenAt) { mutedSeenAt = now ? now : 1; return; }
  if (now - mutedSeenAt < 100) return;
  noInterrupts(); stormEdges = 0; stormWinUs = micros(); spinWasHigh = SPIN_HIGH(); spinHighSinceUs = micros();
  spinMuted = false; GPIO.pin[PIN_SPINNER].int_ena = spinIntEna; interrupts();
}
uint16_t spinnerTake() { noInterrupts(); uint16_t n = spinCount; spinCount = 0; interrupts(); return n; }

void switchesBegin() {
  pinMode(PIN_BTN_L, INPUT_PULLUP); pinMode(PIN_BTN_R, INPUT_PULLUP); pinMode(PIN_START, INPUT);
  pinMode(PIN_SPINNER, INPUT);                      // external 10k pull-up to 3.3 V; the A3144 pulls it low at the magnet
  pinMode(PIN_TROUGH_3, INPUT);                     // IR module output (it has its own pull-up); low = ball there
  attachInterrupt(digitalPinToInterrupt(PIN_SPINNER), spinIsr, CHANGE);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  mcpFound = false;
  for (uint8_t a = 0x20; a <= 0x27 && !mcpFound; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { mcpAddr = a; mcpFound = true; }
  }
  if (mcpFound) {
    mcpWrite(0x00, 0xFF); mcpWrite(0x01, 0xFF);    // IODIRA/B: all inputs
    mcpWrite(0x0C, 0xFF); mcpWrite(0x0D, 0xFF);    // GPPUA/B: internal pull-ups on
  }
  for (uint8_t i = 0; i < NUM_SW; i++) { raw[i] = stable[i] = pressed[i] = released[i] = 0; changedAt[i] = 0; }
}

bool mcpOk() { return mcpFound; }

static void debounce(uint8_t i, uint8_t closed, uint32_t now) {
  if (closed != raw[i]) { raw[i] = closed; changedAt[i] = now; }
  uint8_t need = closed ? DEBOUNCE_ON_MS[i] : DEBOUNCE_OFF_MS;
  if (raw[i] != stable[i] && now - changedAt[i] >= need) {
    stable[i] = raw[i];
    if (stable[i]) pressed[i] = 1; else released[i] = 1;
  }
}

void switchesScan() {
  uint32_t now = millis();
  if (mcpFound) {
    Wire.beginTransmission(mcpAddr); Wire.write(0x12); Wire.endTransmission(false);   // GPIOA, then GPIOB
    if (Wire.requestFrom((int)mcpAddr, 2) == 2) {
      uint16_t v = Wire.read() | (Wire.read() << 8);
      for (uint8_t i = 0; i < MCP_SW; i++) debounce(i, !(v & (1u << i)), now);   // switch to GND closes = reads 0
    }
  }
  debounce(SW_TROUGH_3, digitalRead(PIN_TROUGH_3) == LOW, now);
  bool st = digitalRead(PIN_START) == LOW;
  if (st && !startPrev) startEdge = true;
  startPrev = st;
}

bool swClosed(Sw s) { return stable[s]; }
bool swPressed(Sw s) { bool p = pressed[s]; pressed[s] = 0; return p; }
bool swReleased(Sw s) { bool r = released[s]; released[s] = 0; return r; }
bool btnLeft() { return digitalRead(PIN_BTN_L) == LOW; }
bool btnRight() { return digitalRead(PIN_BTN_R) == LOW; }
bool btnStartPressed() { bool e = startEdge; startEdge = false; return e; }
bool btnStartHeld() { return digitalRead(PIN_START) == LOW; }

// =====================================================================================================================
//  MAX7219 SCORE DISPLAY (8 digits, digit 0 = rightmost)
// =====================================================================================================================
// Bit-banged slowly (~50 kHz) and re-sent in full every second: on the 1.2 m run to the backbox, fast HCT245 edges
// rang on CLK, the chip counted extra clocks and showed garbage (2026-12-04: all 8s / dark with the wiring verified
// correct by DC levels). Slow edges + a periodic full re-send means one glitch only lasts until the next refresh.
static void maxBit(bool b) {
  digitalWrite(PIN_MAX_DIN, b); delayMicroseconds(5);
  digitalWrite(PIN_MAX_CLK, HIGH); delayMicroseconds(5);
  digitalWrite(PIN_MAX_CLK, LOW);
}
static void maxSend(uint8_t reg, uint8_t val) {
  digitalWrite(PIN_MAX_CLK, LOW);
  digitalWrite(PIN_MAX_CS, LOW); delayMicroseconds(5);
  uint16_t w = ((uint16_t)reg << 8) | val;
  for (int8_t i = 15; i >= 0; i--) maxBit((w >> i) & 1);
  delayMicroseconds(5); digitalWrite(PIN_MAX_CS, HIGH); delayMicroseconds(5);
}
static uint8_t shown[9];                  // digit register -> code last sent (0xFF = unknown)
static uint32_t lastFull = 0;
static void maxSetup() {
  maxSend(0x0F, 0); maxSend(0x0B, 7); maxSend(0x0A, DISPLAY_BRIGHTNESS); maxSend(0x09, 0xFF); maxSend(0x0C, 1);
  memset(shown, 0xFF, sizeof shown);
  lastFull = millis();
}
static void maxDigit(uint8_t d, uint8_t code) {   // d = 1..8; sends only on change (+ the 1 s full refresh)
  if (millis() - lastFull >= 1000) maxSetup();
  if (shown[d] != code) { maxSend(d, code); shown[d] = code; }
}
void displayBegin() {
  pinMode(PIN_MAX_DIN, OUTPUT); pinMode(PIN_MAX_CLK, OUTPUT); pinMode(PIN_MAX_CS, OUTPUT);
  digitalWrite(PIN_MAX_CS, HIGH); digitalWrite(PIN_MAX_CLK, LOW);
  maxSetup();
  displayNumber(0);
}
void displayNumber(uint32_t n) {           // leading zeros blanked, 0 shows as a single 0
  for (uint8_t d = 0; d < 8; d++) {
    uint8_t code = (n == 0 && d > 0) ? 0x0F : (n % 10);  // 0x0F = blank in Code-B
    maxDigit(d + 1, code); n /= 10;
  }
}
void displayText(const char *t) {          // Code-B font: 0-9 - E H L P and blank
  for (uint8_t i = 0; i < 8; i++) {
    char ch = t[i] ? t[i] : ' '; uint8_t code = 0x0F;
    if (ch >= '0' && ch <= '9') code = ch - '0';
    else if (ch == '-') code = 0x0A; else if (ch == 'E') code = 0x0B; else if (ch == 'H') code = 0x0C;
    else if (ch == 'L') code = 0x0D; else if (ch == 'P') code = 0x0E;
    maxDigit(8 - i, code);
    if (!t[i]) { for (uint8_t j = i + 1; j < 8; j++) maxDigit(8 - j, 0x0F); break; }
  }
}

// =====================================================================================================================
//  WS2812B LEDS through the ESP32 RMT peripheral (no extra library). 10 MHz ticks: 0 = 0.4 us high, 1 = 0.8 us high.
// =====================================================================================================================
static uint8_t px[NUM_LEDS][3];
static rmt_data_t rmtBuf[NUM_LEDS * 24];
static bool rmtReady = false;
void ledsBegin() { rmtReady = rmtInit(PIN_LEDS, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, 10000000); memset(px, 0, sizeof px); ledsShow(); }
void ledSet(Led i, uint8_t r, uint8_t g, uint8_t b) {
  px[i][0] = (uint16_t)g * LED_BRIGHTNESS / 255; px[i][1] = (uint16_t)r * LED_BRIGHTNESS / 255; px[i][2] = (uint16_t)b * LED_BRIGHTNESS / 255;   // GRB order
}
void ledsShow() {
  if (!rmtReady) return;
  size_t k = 0;
  for (uint8_t i = 0; i < NUM_LEDS; i++)
    for (uint8_t c = 0; c < 3; c++)
      for (int8_t bit = 7; bit >= 0; bit--) {
        bool one = px[i][c] & (1 << bit);
        rmtBuf[k].level0 = 1; rmtBuf[k].duration0 = one ? 8 : 4;
        rmtBuf[k].level1 = 0; rmtBuf[k].duration1 = one ? 4 : 8;
        k++;
      }
  rmtWrite(PIN_LEDS, rmtBuf, k, RMT_WAIT_FOR_EVER);
}

// =====================================================================================================================
//  DFPLAYER MINI (serial commands, no library)
// =====================================================================================================================
static void dfCmd(HardwareSerial &port, uint8_t cmd, uint16_t param) {
  uint8_t f[10] = {0x7E, 0xFF, 0x06, cmd, 0x00, (uint8_t)(param >> 8), (uint8_t)param, 0, 0, 0xEF};
  int16_t sum = 0; for (uint8_t i = 1; i < 7; i++) sum += f[i];
  sum = -sum; f[7] = (uint8_t)(sum >> 8); f[8] = (uint8_t)sum;
  port.write(f, 10);
}
// A DFPlayer ignores commands for ~1-3 s after power-up while it reads the card. On a cold power-on the ESP32 is ready
// first, so the volume and the power-on sound used to be lost (2026-12-04: no sound after a power cycle; an OTA restart
// was fine because the players stayed powered). Until DF_BOOT_MS the volume isn't sent and a played sound is held
// (last one per player), then soundTick() sends the volumes and the held sounds.
static const uint32_t DF_BOOT_MS = 3000;
static bool dfReady = false;
static Snd heldFx = S_NONE, heldMusic = S_NONE;
void soundBegin() {
  Serial1.begin(9600, SERIAL_8N1, PIN_DF_RX, PIN_DF_TX);          // effects
  Serial2.begin(9600, SERIAL_8N1, -1, PIN_DF2_TX);                // music (TX only)
}
void soundTick() {
  if (dfReady || millis() < DF_BOOT_MS) return;
  dfReady = true;
  dfCmd(Serial1, 0x06, SOUND_VOLUME); dfCmd(Serial2, 0x06, MUSIC_VOLUME);
  delay(50);
  if (heldFx != S_NONE) dfCmd(Serial1, 0x12, (uint16_t)heldFx);
  if (heldMusic != S_NONE) dfCmd(Serial2, 0x12, (uint16_t)heldMusic);
}
void play(Snd s) {                                                // plays /mp3/00NN.mp3 on that sound's player
  if (s == S_NONE || s >= NUM_SND) return;
  if (!dfReady) { (SND_MUSIC[s] ? heldMusic : heldFx) = s; return; }
  dfCmd(SND_MUSIC[s] ? Serial2 : Serial1, 0x12, (uint16_t)s);
}
void musicStop() { dfCmd(Serial2, 0x16, 0); }
