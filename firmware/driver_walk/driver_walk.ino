// driver_walk: checks the 10 signal wires from the ESP32 to the driver boards (floor guide job 3).
//
// RUN IT WITH THE MACHINE'S MAINS SWITCH OFF, ESP32 powered from USB only. With 24 V off nothing can fire:
// each XY-MOS board's small LED lights from the signal alone (its ground comes through wire 13 + the rack chain).
//
// What it does: lights each board's LED in turn, 0.5 s each, in rack order L1..L5 then R1..R5, then pauses 2 s
// and repeats. The Serial Monitor (115200) prints which board should be lit right now.
// A board whose LED never lights = its signal wire or solder joint is bad. Two boards lighting together = a bridge.
//
// Pin map = firmware/pinball/config.h and the floor guide's rack map.

struct Board { const char* name; uint8_t pin; };
static const Board BOARDS[] = {
  {"L1 left flipper", 25}, {"L2 right flipper", 26}, {"L3 left sling", 27}, {"L4 right sling", 19}, {"L5 pop A", 13},
  {"R1 pop B", 4}, {"R2 pop C", 16}, {"R3 saucer", 17}, {"R4 ball release", 18}, {"R5 disc motor", 14},
};
static const int N = sizeof(BOARDS) / sizeof(BOARDS[0]);

void setup() {
  for (int i = 0; i < N; i++) { digitalWrite(BOARDS[i].pin, LOW); pinMode(BOARDS[i].pin, OUTPUT); }
  Serial.begin(115200);
  delay(500);
  Serial.println("driver_walk: mains OFF, USB only. Watch each board's LED.");
}

void loop() {
  for (int i = 0; i < N; i++) {
    Serial.printf("now: %s (GPIO %d)\n", BOARDS[i].name, BOARDS[i].pin);
    digitalWrite(BOARDS[i].pin, HIGH);
    delay(500);
    digitalWrite(BOARDS[i].pin, LOW);
    delay(150);
  }
  Serial.println("--- all 10 done, repeating ---");
  delay(2000);
}
