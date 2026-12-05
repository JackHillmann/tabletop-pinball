// mcp_check: is the MCP23017 (playfield switch chip) wired right, and what I2C address does it answer on?
//
// RUN IT WITH THE MACHINE'S MAINS OFF, ESP32 powered from USB only (same as driver_walk).
// Result shows on the driver boards' LEDs (no Serial Monitor needed; it also prints at 115200):
//   * ONE board lit steady = found. Which board = the address: L1 0x20, L2 0x21, L3 0x22, L4 0x23, L5 0x24,
//     R1 0x25, R2 0x26, R3 0x27. (firmware/pinball finds the address by itself, so any of these is fine.)
//   * ALL 10 boards blinking together = not found: SDA/SCL swapped (swap the blue + yellow wires) or VCC/GND loose.
// Wiring it checks: MCP VCC -> ESP 3V3, GND -> ESP GND, SDA -> GPIO 21, SCL -> GPIO 22.

#include <Wire.h>

static const uint8_t PINS[10] = {25, 26, 27, 19, 13, 4, 16, 17, 18, 14};   // L1..L5, R1..R5 (driver_walk order)

void allLeds(bool on) { for (int i = 0; i < 10; i++) digitalWrite(PINS[i], on ? HIGH : LOW); }

int findMcp() {
  for (uint8_t a = 0x20; a <= 0x27; a++) { Wire.beginTransmission(a); if (Wire.endTransmission() == 0) return a; }
  return -1;
}

void setup() {
  for (int i = 0; i < 10; i++) { digitalWrite(PINS[i], LOW); pinMode(PINS[i], OUTPUT); }
  Serial.begin(115200);
  Wire.begin(21, 22, 100000);
}

void loop() {
  int a = findMcp();
  if (a >= 0) {
    Serial.printf("MCP23017 found at 0x%02X -> board %s%d lit\n", a, (a - 0x20) < 5 ? "L" : "R", (a - 0x20) < 5 ? a - 0x20 + 1 : a - 0x20 - 4);
    allLeds(false); digitalWrite(PINS[a - 0x20], HIGH);
    delay(1000);
  } else {
    Serial.println("MCP23017 NOT found (swap SDA/SCL, check VCC/GND)");
    allLeds(true); delay(400); allLeds(false); delay(400);
  }
}
