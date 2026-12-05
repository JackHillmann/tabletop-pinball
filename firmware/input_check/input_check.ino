// input_check: tests the switch wiring through plugs S1 + S2 to the MCP23017, with no meter.
//
// RUN IT WITH THE MACHINE'S MAINS OFF, ESP32 powered from USB only (same as driver_walk / mcp_check).
// How to use: touch a wire from S1 pin 1 (switch ground) to any other S1 or S2 pin.
//   Pin N touched -> the Nth driver-board LED lights (1..10 = L1 L2 L3 L4 L5 R1 R2 R3 R4 R5).
//   S1 pins 2-10 light LEDs 2-10. S2 pins 3-8 light LEDs 3-8.
//   Nothing lights = that wire is open. Two LEDs light = two pins bridged. All 10 blinking = MCP not found.
// S2 pins 9 + 10 go straight to ESP32 GPIO 39 + 36 (no internal pull-up), so they're not shown until their
// pull-ups / sensors are in: beep those two from the plug screw to the ESP terminal instead.
// Serial Monitor (115200) prints every change too.

#include <Wire.h>

static const uint8_t LED[10] = {25, 26, 27, 19, 13, 4, 16, 17, 18, 14};   // L1..L5, R1..R5

// MCP bit (0-7 = A0-A7, 8-15 = B0-B7) -> {plug, pin}
struct In { uint8_t bit; const char* plug; uint8_t pin; };
static const In INS[] = {
  {0, "S1", 2}, {1, "S1", 3}, {2, "S1", 4}, {3, "S1", 5}, {4, "S1", 6}, {11, "S1", 7}, {12, "S1", 8}, {8, "S1", 9}, {9, "S1", 10},
  {10, "S2", 3}, {7, "S2", 4}, {5, "S2", 5}, {13, "S2", 6}, {6, "S2", 7}, {14, "S2", 8},
};
static const int N = sizeof(INS) / sizeof(INS[0]);
static int addr = -1;
static uint16_t last = 0xFFFF;

void w(uint8_t reg, uint8_t v) { Wire.beginTransmission(addr); Wire.write(reg); Wire.write(v); Wire.endTransmission(); }

void setup() {
  for (int i = 0; i < 10; i++) { digitalWrite(LED[i], LOW); pinMode(LED[i], OUTPUT); }
  Serial.begin(115200);
  Wire.begin(21, 22, 100000);
}

void loop() {
  if (addr < 0) {
    for (uint8_t a = 0x20; a <= 0x27; a++) { Wire.beginTransmission(a); if (Wire.endTransmission() == 0) { addr = a; break; } }
    if (addr < 0) { for (int i = 0; i < 10; i++) digitalWrite(LED[i], HIGH); delay(400); for (int i = 0; i < 10; i++) digitalWrite(LED[i], LOW); delay(400); return; }
    w(0x00, 0xFF); w(0x01, 0xFF); w(0x0C, 0xFF); w(0x0D, 0xFF);   // all inputs, pull-ups on
    Serial.printf("MCP23017 at 0x%02X. Touch S1 pin 1 to a pin.\n", addr);
  }
  Wire.beginTransmission(addr); Wire.write(0x12);
  if (Wire.endTransmission(false) != 0 || Wire.requestFrom(addr, 2) != 2) { addr = -1; return; }
  uint16_t v = Wire.read() | (Wire.read() << 8);
  bool on[10] = {false};
  for (int i = 0; i < N; i++) if (!(v & (1u << INS[i].bit))) on[INS[i].pin - 1] = true;
  for (int i = 0; i < 10; i++) digitalWrite(LED[i], on[i] ? HIGH : LOW);
  if (v != last) {
    for (int i = 0; i < N; i++) if (!(v & (1u << INS[i].bit))) Serial.printf("%s pin %d closed  ", INS[i].plug, INS[i].pin);
    Serial.println(); last = v;
  }
  delay(20);
}
