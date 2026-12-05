// Tabletop pinball: flipper bench test.
// Two flipper buttons fire two 12V solenoids running on 24V through D4184 MOSFET modules.
//
// How a flipper is driven:
//   1. Button pressed -> coil gets full power for FIRE_MS (the hard "kick").
//   2. Button still held -> coil drops to HOLD_DUTY (PWM), enough to keep the bat up without cooking the coil.
//   3. Button released -> coil off, the solenoid's spring returns the bat.
//   A safety timer drops the coil after MAX_HOLD_MS even if the button stays down.
//
// Wiring (see the wiring guide artifact):
//   Left button  : GPIO 32 <-> GND        Right button : GPIO 33 <-> GND
//   Left MOSFET  : PWM pin <- GPIO 25     Right MOSFET : PWM pin <- GPIO 26
//   ESP32 GND, MOSFET module GNDs, buck converter GND and the 24V supply's minus are all tied together.
//
// Board: "ESP32 Dev Module". Works with the Arduino-ESP32 core 2.x and 3.x.

const int BTN_PIN[2]  = {32, 33};
const int COIL_PIN[2] = {25, 26};

const uint32_t FIRE_MS     = 35;     // full-power kick. Raise in 5 ms steps if the flip is weak; don't go past ~60.
const float    HOLD_DUTY   = 0.25;   // 25% of 24V ~ 6V average while held. Lower if the coil gets warm.
const uint32_t MAX_HOLD_MS = 10000;  // safety: release after 10 s of holding
const uint32_t PWM_FREQ    = 1000;   // Hz. A faint hum while holding is normal.
const uint8_t  PWM_BITS    = 10;     // duty range 0..1023
const uint32_t PWM_MAX     = (1u << PWM_BITS) - 1;
const uint32_t RELEASE_DEBOUNCE_MS = 8;

enum State { IDLE, FIRING, HOLDING, LOCKED_OUT };
State state[2] = {IDLE, IDLE};
uint32_t since[2] = {0, 0};        // when the current state started
uint32_t releasedAt[2] = {0, 0};   // when the button was last seen up (for release debounce)

void coilWrite(int i, uint32_t duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(COIL_PIN[i], duty);
#else
  ledcWrite(i, duty);              // core 2.x: channel i is attached to COIL_PIN[i]
#endif
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 2; i++) {
    pinMode(BTN_PIN[i], INPUT_PULLUP);
#if ESP_ARDUINO_VERSION_MAJOR >= 3
    ledcAttach(COIL_PIN[i], PWM_FREQ, PWM_BITS);
#else
    ledcSetup(i, PWM_FREQ, PWM_BITS);
    ledcAttachPin(COIL_PIN[i], i);
#endif
    coilWrite(i, 0);
  }
  Serial.println("Flipper test ready. Press a flipper button.");
}

void loop() {
  const uint32_t now = millis();
  for (int i = 0; i < 2; i++) {
    const bool pressed = digitalRead(BTN_PIN[i]) == LOW;   // button pulls the pin to GND
    if (pressed) releasedAt[i] = 0;
    else if (releasedAt[i] == 0) releasedAt[i] = now ? now : 1;
    const bool released = !pressed && releasedAt[i] && now - releasedAt[i] >= RELEASE_DEBOUNCE_MS;

    switch (state[i]) {
      case IDLE:
        if (pressed) {                       // fire instantly: no press debounce, flippers must feel immediate
          coilWrite(i, PWM_MAX);
          state[i] = FIRING; since[i] = now;
          Serial.printf("%s flip\n", i ? "Right" : "Left");
        }
        break;
      case FIRING:
        if (now - since[i] >= FIRE_MS) {
          if (released) { coilWrite(i, 0); state[i] = IDLE; }
          else { coilWrite(i, (uint32_t)(PWM_MAX * HOLD_DUTY)); state[i] = HOLDING; since[i] = now; }
        }
        break;
      case HOLDING:
        if (released) { coilWrite(i, 0); state[i] = IDLE; }
        else if (now - since[i] >= MAX_HOLD_MS) {
          coilWrite(i, 0); state[i] = LOCKED_OUT;
          Serial.printf("%s held too long: coil released for safety\n", i ? "Right" : "Left");
        }
        break;
      case LOCKED_OUT:                       // wait for the button to come back up before allowing another flip
        if (released) state[i] = IDLE;
        break;
    }
  }
}
