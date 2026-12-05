// Wi-Fi: firmware updates over the air (OTA) and a wireless copy of the Serial Monitor (telnet, port 23).
// Turned on by filling in secrets.h (copy secrets.example.h). With no secrets.h, or an empty WIFI_SSID, Wi-Fi stays off
// and everything still works over USB.
#pragma once
#include <Arduino.h>

void printSwitchState();               // one line: every switch CLOSED/open right now
extern Print &Log;                     // use instead of Serial: prints to USB and to the wireless console
void netBegin();
void netLoop();                        // call every loop: connects, serves updates and the console
bool netReadLine(String &line);        // true when a full command line arrived from USB or the wireless console
