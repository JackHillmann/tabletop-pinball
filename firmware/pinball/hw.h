// Hardware layer: coils (with a power limiter), switches (direct + MCP23017), score display, LEDs, sound.
#pragma once
#include "config.h"

// ---- coils ----
void coilsBegin();
void coilKick(Coil c);                 // short pulse at KICK_DUTY (queued if too many coils are kicking right now)
void coilTune(Coil c, float duty, int ms);   // test mode: change a coil's kick power (0..1) / time (ms); -1 = keep
float coilDuty(Coil c); int coilMs(Coil c);
void flipperSet(Coil c, bool held);    // flipper: kick, then PWM hold while held
void discSet(float duty);              // 0..1
void coilsUpdate();                    // call every loop: ends kicks, starts queued kicks, flipper hold timing
void coilsAllOff();

// ---- switches ----
void switchesBegin();
void switchesScan();                   // call as often as possible (reads the MCP23017 over I2C, ~0.1 ms)
bool swClosed(Sw s);                   // debounced state
bool swPressed(Sw s);                  // true once per closure (edge), cleared when read
bool swReleased(Sw s);                 // true once per opening (edge)
bool btnLeft();  bool btnRight();  bool btnStartPressed();  bool btnStartHeld();
void spinnerService();                 // every loop: re-arms the spinner input after a noise storm (2026-12-02)
uint32_t spinnerStorms();               // how many noise storms muted the spinner input since boot
uint16_t spinnerTake();                // spinner turns counted since the last call (interrupt on PIN_SPINNER)
bool mcpOk();

// ---- display ----
void displayBegin();
void displayNumber(uint32_t n);
void displayText(const char *eightChars);   // digits, space, '-', 'E','H','L','P' (7-seg alphabet is limited)

// ---- lights ----
void ledsBegin();
void ledSet(Led i, uint8_t r, uint8_t g, uint8_t b);
void ledsShow();

// ---- sound ----
void soundBegin();
void soundTick();                     // call every loop: sends the volumes + held sounds once the players are up
void play(Snd s);                     // on the effects or the music player (config.h SND_MUSIC)
void musicStop();
