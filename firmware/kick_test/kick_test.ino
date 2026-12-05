// Tabletop pinball: kick-power bench test (ball release, saucer, slings, any one-shot coil).
// Runs on the flipper bench rig with no changes to its wiring. No computer needed after upload.
//
//   LEFT button  (GPIO 32): one kick on the LEFT MOSFET (GPIO 25) at the current power for the kick time. Never holds,
//                           however long the button is down.
//   RIGHT button (GPIO 33): power up one step (10%). After 100% it wraps back to 30%.
//                           The ESP32's blue LED then blinks the power in tens: 4 blinks = 40%, 10 blinks = 100%.
//
// Starts at 80% (the ball release, bench-tested 2026-11-02; firmware/pinball/config.h). Write down the power where the
// ball comes out every time, and put it in KICK_DUTY there.
//
// Board: "ESP32 Dev Module". Works with the Arduino-ESP32 core 2.x and 3.x.
//
// Optional Wi-Fi (2026-11-02): copy firmware/pinball/secrets.h into this folder (it holds your Wi-Fi password: never
// publish it). Then, after one USB upload:
//   - later uploads can go over Wi-Fi (Arduino IDE: Tools > Port > kicktest; or arduino-cli upload -p <its IP>).
//     The coil is off for the whole update.
//   - a console on port 23 (any telnet client) takes the same commands as the USB Serial Monitor:
//       ms 25   kick time in ms (5..40)      p 8   power in tens of percent (1..10)      ?   show the settings
//     Changes last until the next restart.
// Without secrets.h it works exactly as before, USB only.

const int BTN_L = 32, BTN_R = 33, COIL = 25, LED = 2;

const uint32_t KICK_MS      = 15;    // the ball release's kick time (config.h). The saucer uses 30, the slings 20.
const int      START_TENTHS = 8;     // 80% = the ball release (bench B2). Slings: 10 (full power).
const uint32_t KICK_MS_MAX  = 40;    // 12 V coils on 24 V: the console never allows a longer kick than this
const uint32_t PWM_FREQ    = 1000;
const uint8_t  PWM_BITS    = 10;
const uint32_t PWM_MAX     = (1u << PWM_BITS) - 1;
const uint32_t DEBOUNCE_MS = 30;
const uint32_t COOLDOWN_MS = 300;    // one kick per press, and at most ~3 a second
const uint32_t REARM_OPEN_MS = 50;   // after a kick, the switch must read OPEN this long (past the cooldown) before it can
                                     // fire again. A sling's rubber rebounds onto its own switch; without this it refires
                                     // itself in a loop (bench test 2026-10-31). Real machines do the same.

int tenths = START_TENTHS;
uint32_t kickMs = KICK_MS;

#if __has_include("secrets.h")
#include "secrets.h"
#include <WiFi.h>
#include <ArduinoOTA.h>
#define HAVE_WIFI 1
static WiFiServer telnet(23);
static WiFiClient client;
#endif

// prints to USB and, when one is connected, the Wi-Fi console
void say(const char *fmt, ...) {
  char buf[160];
  va_list a; va_start(a, fmt); vsnprintf(buf, sizeof buf, fmt, a); va_end(a);
  Serial.print(buf);
#ifdef HAVE_WIFI
  if (client && client.connected()) client.print(buf);
#endif
}

void coil(uint32_t duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(COIL, duty);
#else
  ledcWrite(0, duty);
#endif
}

void blinkPower() {
  for (int i = 0; i < tenths; i++) { digitalWrite(LED, HIGH); delay(180); digitalWrite(LED, LOW); delay(220); }
}

// true once per press (after the button has been up)
bool pressedOnce(int pin, bool &wasDown, uint32_t &changedAt) {
  const bool down = digitalRead(pin) == LOW;
  const uint32_t now = millis();
  if (down != wasDown && now - changedAt >= DEBOUNCE_MS) {
    wasDown = down; changedAt = now;
    return down;
  }
  return false;
}

void showSettings() { say("Now %d%% for %u ms.\n", tenths * 10, (unsigned)kickMs); }

void command(String line) {
  line.trim();
  if (!line.length()) return;
  if (line.startsWith("ms ")) {
    const long v = line.substring(3).toInt();
    if (v >= 5 && v <= (long)KICK_MS_MAX) kickMs = v;
    else { say("ms must be 5..%u\n", (unsigned)KICK_MS_MAX); return; }
  } else if (line.startsWith("p ")) {
    const long v = line.substring(2).toInt();
    if (v >= 1 && v <= 10) tenths = v;
    else { say("p must be 1..10\n"); return; }
  } else if (line != "?") {
    say("Commands: ms <5..%u>, p <1..10>, ?\n", (unsigned)KICK_MS_MAX);
    return;
  }
  showSettings();
}

// one command line at a time from USB and the Wi-Fi console (never blocks)
void takeChar(char c, String &buf) {
  if (c == '\n') { command(buf); buf = ""; }
  else if (c >= 32 && c < 127 && buf.length() < 40) buf += c;     // drops '\r' and telnet control bytes
}
void readLines() {
  static String usbLine, netLine;
  while (Serial.available()) takeChar((char)Serial.read(), usbLine);
#ifdef HAVE_WIFI
  while (client && client.available()) takeChar((char)client.read(), netLine);
#endif
}

void netLoop() {
#ifdef HAVE_WIFI
  static bool started = false;
  if (!WIFI_SSID[0] || WiFi.status() != WL_CONNECTED) return;
  if (!started) {
    started = true;
    ArduinoOTA.setHostname("kicktest");
    ArduinoOTA.setPassword(OTA_PASSWORD);
    ArduinoOTA.onStart([]() { coil(0); say("Wi-Fi update starting: coil off.\n"); });
    ArduinoOTA.onError([](ota_error_t e) { say("Wi-Fi update failed (error %u). The old program keeps running.\n", e); });
    ArduinoOTA.begin();
    telnet.begin(); telnet.setNoDelay(true);
    say("Wi-Fi: %s (kicktest). Console on port 23.\n", WiFi.localIP().toString().c_str());
  }
  ArduinoOTA.handle();                  // an update runs inside this call; the coil is off for its whole length
  if (telnet.hasClient()) {
    if (client) client.stop();          // one console at a time: the newest wins
    client = telnet.accept(); client.setNoDelay(true);
    say("Kick test console. Commands: ms <5..%u>, p <1..10>, ?\n", (unsigned)KICK_MS_MAX);
    showSettings();
  }
#endif
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_L, INPUT_PULLUP);
  pinMode(BTN_R, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(COIL, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(0, PWM_FREQ, PWM_BITS);
  ledcAttachPin(COIL, 0);
#endif
  coil(0);
#ifdef HAVE_WIFI
  if (WIFI_SSID[0]) {                   // connects in the background; netLoop() finishes the setup
    WiFi.mode(WIFI_STA); WiFi.setHostname("kicktest"); WiFi.setAutoReconnect(true);
    WiFi.begin(WIFI_SSID, WIFI_PASS);
  }
#endif
  say("Kick test ready: %d%% for %u ms. Left = kick, right = more power.\n", tenths * 10, (unsigned)kickMs);
  blinkPower();
}

void loop() {
  static bool lDown = false, rDown = false;
  static uint32_t lAt = 0, rAt = 0, lastKick = 0, openSince = 0;
  static bool armed = true;

  netLoop();
  readLines();

  const bool lPress = pressedOnce(BTN_L, lDown, lAt);
  if (!armed) {                         // re-arm only once the switch has stayed open, after the cooldown
    if (lDown) openSince = millis();
    else if (millis() - lastKick >= COOLDOWN_MS && millis() - openSince >= REARM_OPEN_MS) armed = true;
  }
  if (lPress && armed) {
    coil((uint32_t)(PWM_MAX * tenths / 10));
    delay(kickMs);                      // the kick is the only thing happening: a plain delay is exact enough
    coil(0);
    lastKick = openSince = millis();
    armed = false;
    say("Kick at %d%% for %u ms\n", tenths * 10, (unsigned)kickMs);
  }
  if (pressedOnce(BTN_R, rDown, rAt)) {
    tenths = tenths >= 10 ? 3 : tenths + 1;
    say("Power now %d%%\n", tenths * 10);
    blinkPower();
  }
}
