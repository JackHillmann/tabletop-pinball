// Wi-Fi updates (ArduinoOTA) + wireless console (telnet). See net.h.
#include "net.h"
#include "hw.h"
void printSwitchState();
void bootMarkWifi();
uint32_t bootNumber();
const char *bootReasonText();
const char *bootHistoryText();

#if __has_include("secrets.h")
#include "secrets.h"
#include <WiFi.h>
#include <ArduinoOTA.h>
#define HAVE_WIFI 1
static WiFiServer telnet(23);
static WiFiClient client;
static bool started = false;
#endif

// ---- Log: everything printed goes to USB serial and, when connected, the wireless console ----
class DualLog : public Print {
public:
  size_t write(uint8_t b) override { return write(&b, 1); }
  size_t write(const uint8_t *buf, size_t n) override {
    Serial.write(buf, n);
#ifdef HAVE_WIFI
    if (client && client.connected()) client.write(buf, n);
#endif
    return n;
  }
};
static DualLog dualLog;
Print &Log = dualLog;

void netBegin() {
#ifdef HAVE_WIFI
  if (!WIFI_SSID[0]) { Serial.println(F("Wi-Fi off (WIFI_SSID is empty in secrets.h).")); return; }
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);                 // no modem sleep: each radio wake-up glitches GPIO36/39 low (ESP32 errata 3.11) and
                                        // gave ~10 phantom spinner turns a second (2026-12-01)
  WiFi.setHostname(NET_HOSTNAME);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);     // connects in the background; netLoop() finishes the setup
#else
  Serial.println(F("Wi-Fi off (no secrets.h)."));
#endif
}

void netLoop() {
#ifdef HAVE_WIFI
  if (!WIFI_SSID[0] || WiFi.status() != WL_CONNECTED) return;
  if (!started) {
    started = true;
    ArduinoOTA.setHostname(NET_HOSTNAME);
    ArduinoOTA.setPassword(OTA_PASSWORD);
    // the update runs inside ArduinoOTA.handle() for many seconds: switch the loop watchdog off or it reboots mid-update
    ArduinoOTA.onStart([]() { coilsAllOff(); disableLoopWDT(); Log.println(F("Wi-Fi update starting: coils off.")); });
    ArduinoOTA.onError([](ota_error_t e) { enableLoopWDT(); Log.printf("Wi-Fi update failed (error %u). The old firmware keeps running.\n", e); });
    ArduinoOTA.onEnd([]() { Log.println(F("Wi-Fi update done, restarting.")); });
    ArduinoOTA.begin();
    telnet.begin(); telnet.setNoDelay(true);
    bootMarkWifi();
    Log.printf("Wi-Fi connected: %s (%s.local). Console: port 23.\n", WiFi.localIP().toString().c_str(), NET_HOSTNAME);
  }
  ArduinoOTA.handle();                  // an update runs inside this call; coils are off for its whole length
  if (telnet.hasClient()) {
    WiFiClient next = telnet.accept();
    if (client) {                       // one console at a time: the newest wins; tell the old one who took over
      client.printf("Console taken over by %s.\n", next.remoteIP().toString().c_str());
      client.stop();
    }
    client = next; client.setNoDelay(true);
    Serial.printf("Console client: %s\n", client.remoteIP().toString().c_str());
    Log.printf("Pinball console connected. Firmware built %s %s. Up %lu s, boot #%lu, this boot started by: %s\n",
               __DATE__, __TIME__, (unsigned long)(millis() / 1000), (unsigned long)bootNumber(), bootReasonText());
    Log.printf("Last 16 boots before this one, oldest first (P power-on, B brownout, W watchdog, X crash, S software, +w = Wi-Fi joined, (s) = seconds it ran):%s\n", bootHistoryText());
    printSwitchState();                 // live state on every connect (events only print on change)
  }
#endif
}

// ---- every switch's live (debounced) state in one line: on each console connect and test-mode "w" ----
void printSwitchState() {
  Log.print(F("Switches now:"));
  for (uint8_t i = 0; i < NUM_SW; i++) Log.printf(" %s=%s", SW_NAME[i], swClosed((Sw)i) ? "CLOSED" : "open");
  Log.println();
}

// ---- command lines from either USB or the wireless console (never blocks) ----
static String pending;
static bool takeChar(int ch, String &line) {
  if (ch == '\n') { line = pending; line.trim(); pending = ""; return true; }
  if (ch >= 32 && ch < 127 && pending.length() < 80) pending += (char)ch;   // drops '\r' and telnet control bytes
  return false;
}
bool netReadLine(String &line) {
  while (Serial.available()) if (takeChar(Serial.read(), line)) return true;
#ifdef HAVE_WIFI
  while (client && client.available()) if (takeChar(client.read(), line)) return true;
#endif
  return false;
}
