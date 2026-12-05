// Copy this file to secrets.h (same folder) and fill it in to turn on Wi-Fi updates and the wireless console.
// secrets.h holds your Wi-Fi password: never publish or share it. Without secrets.h, Wi-Fi stays off.
#pragma once
#define WIFI_SSID    ""                // your Wi-Fi network name (2.4 GHz: the ESP32 can't see 5 GHz networks)
#define WIFI_PASS    ""                // your Wi-Fi password
#define OTA_PASSWORD "change-me"       // made up by you; asked for every time you upload over Wi-Fi
