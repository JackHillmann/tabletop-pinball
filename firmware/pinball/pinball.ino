// =====================================================================================================================
//  TABLETOP PINBALL - game firmware for the ESP32
//
//  Rules (same as the playable demo):
//    * 3 balls. Ball save: drain in the first 10 s after launch and you get the ball back (once per ball).
//    * Roll through all three top lanes I-S-U (10,000) and hit both standup targets C-Y (5,000)
//      -> the saucer lights. Hit the lit saucer -> MULTIBALL: the saucer keeps your ball, a second ball is
//      fed to the plunger, and when you launch it the saucer lets go. For 30 s all scoring is doubled, spinner spins
//      count triple and every ramp is a 5,000 jackpot. Finish 3 modes for CHAMPION BONUS (100,000).
//    * Pops 100, slings 10, targets 250, lanes 500, spinner 25 / spin, saucer 750, ramp 1,000.
//
//  The coils for slings and pop bumpers fire straight from the switch scan, a few ms after the hit, like a real
//  machine. Flippers: kick, then 25% PWM hold.
//
//  TEST MODE: hold START while powering up (or while pressing the ESP32's EN/reset button). Open the Serial Monitor (or the
//  wireless console, see net.h) at
//  115200 baud. Every switch prints when it opens/closes, and you can type commands (send "?" for the list).
// =====================================================================================================================
#include "config.h"
#include "hw.h"
#include "net.h"
#include <Preferences.h>

// ---------------- boot history (kept in flash, survives power-off) ----------------
// Each boot stores why the ESP32 restarted; net.cpp marks it once Wi-Fi joins. Read it later over USB to find out
// what happened while running on cabinet power, where no serial cable can be attached (USB + mains = 5 V backfeed).
static const uint8_t BOOT_HIST = 16;
static uint32_t bootN = 0;
static char bootHistBuf[260] = "";      // 2026-12-02: same history as a short line for the Wi-Fi console's hello
const char *bootHistoryText() { return bootHistBuf; }
static char bootCode(uint8_t r) {
  switch (r) {
    case ESP_RST_POWERON: return 'P'; case ESP_RST_BROWNOUT: return 'B'; case ESP_RST_PANIC: return 'X';
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return 'W';
    case ESP_RST_SW: return 'S'; case ESP_RST_EXT: return 'E'; default: return '?';
  }
}
static void bootHistory() {
  Preferences p; p.begin("boot", false);
  bootN = p.getUInt("n", 0);
  uint8_t h[BOOT_HIST];
  if (p.getBytes("h", h, BOOT_HIST) != BOOT_HIST) memset(h, 0xFF, BOOT_HIST);
  Log.printf("Boot history, oldest first (P power-on, B brownout, E EN button, X crash, W watchdog, S software;"
             " +w = Wi-Fi joined). %lu boots before this one:", (unsigned long)bootN);
  uint8_t up[BOOT_HIST];                  // seconds each boot stayed running, /5, capped at 255 (= 21+ min)
  if (p.getBytes("u", up, BOOT_HIST) != BOOT_HIST) memset(up, 0, BOOT_HIST);
  for (uint8_t i = 0; i < BOOT_HIST; i++) {
    uint8_t k = (bootN + i) % BOOT_HIST, v = h[k];
    if (v != 0xFF) { Log.printf(" %c%s(%us)", bootCode(v & 0x7F), (v & 0x80) ? "+w" : "", up[k] * 5);
                     size_t L = strlen(bootHistBuf); snprintf(bootHistBuf + L, sizeof bootHistBuf - L, " %c%s(%us)", bootCode(v & 0x7F), (v & 0x80) ? "+w" : "", up[k] * 5); }
  }
  Log.println();
  h[bootN % BOOT_HIST] = (uint8_t)esp_reset_reason(); up[bootN % BOOT_HIST] = 0;
  p.putBytes("h", h, BOOT_HIST); p.putBytes("u", up, BOOT_HIST); p.putUInt("n", bootN + 1); p.end();
}
static void bootUptime() {                // every 5 s for the first 10 min: store how long this boot has run
  static uint32_t last = 0;
  uint32_t s = millis() / 1000;
  if (s > 600 || s - last < 5) return;
  last = s;
  Preferences p; p.begin("boot", false);
  uint8_t up[BOOT_HIST];
  if (p.getBytes("u", up, BOOT_HIST) == BOOT_HIST) { up[bootN % BOOT_HIST] = s / 5; p.putBytes("u", up, BOOT_HIST); }
  p.end();
}
uint32_t bootNumber() { return bootN; }
const char *bootReasonText() {            // for the console's hello line: spot restarts without opening the cabinet
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "POWER-ON"; case ESP_RST_BROWNOUT: return "BROWNOUT"; case ESP_RST_PANIC: return "CRASH";
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: return "WATCHDOG";
    case ESP_RST_SW: return "SOFTWARE"; case ESP_RST_EXT: return "EN BUTTON"; default: return "OTHER";
  }
}
void bootMarkWifi() {                     // called once by net.cpp when Wi-Fi joins
  Preferences p; p.begin("boot", false);
  uint8_t h[BOOT_HIST];
  if (p.getBytes("h", h, BOOT_HIST) == BOOT_HIST) { h[bootN % BOOT_HIST] |= 0x80; p.putBytes("h", h, BOOT_HIST); }
  p.end();
}

enum Mode : uint8_t { ATTRACT, PLAYING, TEST };
static Mode mode = ATTRACT;

// ---------------- game state ----------------
static uint32_t score = 0, lastScore = 0;
static uint32_t highScore = 0;                 // saved in flash (Preferences "game"/"hi"); console 'hireset' clears it
static uint8_t  ball = 1;
static int8_t   ballsInPlay = 0;          // on the playfield (including one held in the saucer)
static bool     laneBall = false;         // a ball is sitting on the shooter switch
static uint8_t  feedPending = 0;          // balls still to be delivered to the shooter lane
static bool     feedInFlight = false;     // a ball was kicked out of the pocket and hasn't reached the shooter switch yet
static uint32_t feedKickAt = 0, lastFeedAt = 0; static uint8_t feedTries = 0;
static uint32_t lastActivity = 0;         // last playfield switch (for ball search)
static uint32_t searchNextAt = 0; static uint8_t searchStep = 0;
static uint32_t tiltIgnoreUntil = 0;
static uint32_t launchAt = 0;             // shooter switch opened at; the launch counts if it stays open 1.5 s
static uint32_t saveUntil = 0; static bool saveUsed = false;
static bool     lit[3] = {false, false, false};   // I S U
static bool     tgt[2] = {false, false};          // C Y
static bool     isuDone = false, cyDone = false, modeReady = false;
static uint32_t modeUntil = 0; static uint8_t modesDone = 0;
static bool     mbWait = false; static uint32_t mbReleaseAt = 0;
// saucer
enum SaucerSt : uint8_t { S_EMPTY, S_SETTLE, S_HOLD, S_KICKED, S_STUCK };
static SaucerSt saucer = S_EMPTY; static uint32_t saucerT = 0; static bool saucerLocked = false; static uint8_t saucerTries = 0;
// effects
static uint32_t popFlash[3] = {0, 0, 0}, spinFlash = 0, lanesClearAt = 0, tgtsClearAt = 0, msgUntil = 0;
static uint32_t autoLast[NUM_SW];
static uint8_t  tiltWarnings = 0; static bool tilted = false;

static bool modeOn() { return modeUntil && (int32_t)(millis() - modeUntil) < 0; }
static void add(uint32_t pts, bool raw = false) { if (!tilted) score += raw ? pts : pts * (modeOn() ? 2 : 1); }
static uint32_t lastAttractSound = 0;
static void flashBall() { char t[9]; snprintf(t, sizeof t, "   -%u-  ", ball); displayText(t); msgUntil = millis() + 1500; }

// ---------------- trough / ball flow ----------------
static bool searching = false;
static uint32_t searchKickAt = 0;          // 2026-12-02: a search kick bumps its own switch (sling rubber, pop skirt):
                                          // that isn't the ball, so it must not restart the search (it only ever got to the slings)
// The trough's 3 IR sensors say how many balls are home, like a modern machine's trough. A drain is the home count
// going UP once the balls have settled (two balls draining together count as two). A feed takes the pocket ball, the
// next one rolls into the pocket, and the count goes down by one: not a drain.
static int8_t   troughHome = -1;          // settled count, -1 until the first settle after power-up
static uint32_t troughChangedAt = 0;
static uint8_t  troughRaw = 0xFF;
static uint8_t troughNow() { return swClosed(SW_TROUGH_1) + swClosed(SW_TROUGH_2) + swClosed(SW_TROUGH_3); }
static bool pocketBall() { return swClosed(SW_TROUGH_1); }

static void onDrain();
static void serviceTrough() {
  uint32_t now = millis();
  uint8_t bits = swClosed(SW_TROUGH_1) | swClosed(SW_TROUGH_2) << 1 | swClosed(SW_TROUGH_3) << 2;
  if (bits != troughRaw) { troughRaw = bits; troughChangedAt = now; return; }
  if (now - troughChangedAt < TROUGH_SETTLE_MS) return;
  int8_t n = troughNow();
  if (n == troughHome) return;
  if (troughHome >= 0 && n > troughHome && mode == PLAYING)
    for (int8_t k = troughHome; k < n; k++) onDrain();
  troughHome = n;
  // Safety net, like a real machine: every ball is home but the game still thinks one is in play (a count went
  // wrong somewhere): end the ball now instead of waiting forever.
  if (mode == PLAYING && troughHome >= BALLS_INSTALLED && ballsInPlay > 0 && !laneBall && !feedInFlight && !feedPending) {
    Log.println(F("Trough full but a ball was still counted in play: ending the ball."));
    ballsInPlay = 1; onDrain();
  }
}

static void feedBall() { feedPending++; }

// 2026-12-02: the release hood leaves only ~2 mm above the lifted ball, so one kick strength doesn't work every time
// (too weak = rolls back, too strong = hits the hood and drops back). Until the apron is reworked, each retry uses the
// next power from this list, and a failed round of 4 waits FEED_RETRY_PAUSE_MS and starts over instead of giving up
// (before, feedPending went to 0 and the game never fed again: stuck in ball search forever).
static const float FEED_DUTIES[] = {0.90f, 0.95f, 0.85f, 1.0f};
static const uint32_t FEED_RETRY_PAUSE_MS = 3000;
static void kickRelease(uint8_t attempt) {
  float d = FEED_DUTIES[attempt % (sizeof FEED_DUTIES / sizeof FEED_DUTIES[0])];
  coilTune(C_RELEASE, d, -1); coilKick(C_RELEASE);
  Log.printf("Ball release: kick %u at %d%%\n", attempt + 1, (int)(d * 100 + 0.5f));
}

static void feedFailed(const __FlashStringHelper *why) {
  feedInFlight = false; feedTries = 0;
  Log.print(F("Ball release: ")); Log.println(why);
  if (mbWait) { mbWait = false; mbReleaseAt = millis(); feedPending = 0; }   // multiball can't start: let the saucer's ball go
  lastFeedAt = millis() + FEED_RETRY_PAUSE_MS;              // feedPending stays: try a fresh round after the pause
  lastActivity = 0;                                         // a ball may be stuck somewhere: start a ball search now
}

static void serviceFeed() {
  uint32_t now = millis();
  if (feedInFlight && laneBall) { feedInFlight = false; feedTries = 0; if (feedPending) feedPending--; Log.println(F("Ball release: ball in the shooter lane.")); }   // it arrived
  if (feedInFlight && now - feedKickAt > FEED_VERIFY_MS) {                       // didn't arrive (fell back in the pocket?)
    if (++feedTries <= 3 && pocketBall()) { kickRelease(feedTries); feedKickAt = lastFeedAt = now; }  // kick again, up to 3 more
    else feedFailed(F("no ball reached the shooter sensor after 4 kicks: trying again in 3 s."));
  }
  if (feedPending && !feedInFlight && !laneBall && (int32_t)(now - lastFeedAt) > 1000) {
    if (pocketBall()) {
      kickRelease(0); play(S_FEED);
      feedInFlight = true; feedKickAt = lastFeedAt = now;
    } else if (troughHome == 0 && now - troughChangedAt > TROUGH_SETTLE_MS) {
      if (mbWait) feedFailed(F("trough empty, so no 2nd ball for multiball: the saucer lets its ball go."));
      else if (!searching && now - lastActivity > 3000) {   // a ball is stuck out there: search, keep waiting for it
        Log.println(F("Ball release: trough empty, waiting for a ball (ball search)."));
        lastActivity = 0;
      }
    }                                                       // else a ball is still rolling down to the pocket: wait
  }
}

// Ball search, like a real machine: nothing has touched a playfield switch for BALL_SEARCH_MS while a ball should be
// in play -> pulse the slings, pops and saucer one at a time. Not the release (that would feed an extra ball) and not
// while a flipper is held (the player may be cradling the ball).
static void serviceBallSearch() {
  uint32_t now = millis();
  bool waiting = mode == PLAYING && !laneBall && !feedInFlight && !btnLeft() && !btnRight();
  if (!waiting) { lastActivity = now; searching = false; return; }
  if (!searching) {
    if (now - lastActivity < BALL_SEARCH_MS) return;
    searching = true; searchStep = 0; searchNextAt = now; Log.println(F("Ball search"));
  }
  if ((int32_t)(now - searchNextAt) < 0) return;
  static const Coil order[] = {C_SLING_L, C_SLING_R, C_POP_A, C_POP_B, C_POP_C, C_SAUCER};
  if (searchStep < sizeof order / sizeof order[0]) {
    Coil c = order[searchStep++];
    if (!(c == C_SAUCER && saucerLocked)) { coilKick(c); searchKickAt = now; }   // never throw out the multiball lock
    searchNextAt = now + BALL_SEARCH_STEP_MS;
  } else { searchStep = 0; searchNextAt = now + BALL_SEARCH_REPEAT_MS; }
}

static void newGame() {
  score = 0; ball = 1; ballsInPlay = 0; saveUsed = false; saveUntil = 0;
  memset(lit, 0, sizeof lit); memset(tgt, 0, sizeof tgt); isuDone = cyDone = modeReady = false;
  modeUntil = 0; modesDone = 0; mbWait = false; saucerLocked = false; tiltWarnings = 0; tilted = false;
  feedPending = 0; feedInFlight = false; feedTries = 0; lastActivity = millis();
  mode = PLAYING; play(S_START); flashBall();
  if (!laneBall) feedBall();                           // a ball may already be sitting on the plunger
}

static void endBall() {
  saveUsed = false; saveUntil = 0; modeUntil = 0; tilted = false; tiltWarnings = 0;
  if (ball >= BALLS_PER_GAME) {
    mode = ATTRACT; lastScore = score; play(S_GAME_OVER);
    if (score > highScore) {                           // new high score: save it, play its sound (effects player)
      highScore = score;
      Preferences p; p.begin("game", false); p.putUInt("hi", highScore); p.end();
      play(S_HIGH_SCORE); Log.printf("NEW HIGH SCORE: %lu\n",(unsigned long)highScore);
    }
    flipperSet(C_FLIP_L, false); flipperSet(C_FLIP_R, false);
    return;
  }
  ball++; play(S_DRAIN); if (ball == BALLS_PER_GAME) play(S_LAST_BALL); flashBall(); feedBall();
}

static void onDrain() {
  if (ballsInPlay > 0) ballsInPlay--;
  if (ballsInPlay > 0 || laneBall || feedPending || mbWait) return;       // multiball / another ball still coming
  if (millis() < saveUntil && !saveUsed) { saveUsed = true; saveUntil = 0; play(S_SAVE); feedBall(); return; }
  endBall();
}

// ---------------- scoring ----------------
static void checkReady() { if (isuDone && cyDone && !modeReady && !modeOn()) { modeReady = true; play(S_READY); Log.println(F("MULTIBALL READY: hit the saucer or the ramp for multiball")); } }

// fromRamp: the ball that made the ramp stays in play, so nothing is held in the saucer; the 2nd ball is just fed
// to the plunger. From the saucer: hold that ball until the 2nd one is plunged (the original lock).
static void startMultiball(bool fromRamp = false) {
  modeReady = false; isuDone = cyDone = false; modeUntil = millis() + MODE_MS;
  play(S_MODE); Log.println(fromRamp ? F("MULTIBALL started (ramp)") : F("MULTIBALL started (saucer)"));
  if (troughHome <= 0) { Log.println(F("Multiball: no ball in the trough, so the mode runs single-ball.")); return; }
  if (fromRamp) { feedBall(); return; }
  saucerLocked = true; mbWait = true; feedBall();
}

static void finishModeIfDone() {
  if (modeUntil && !modeOn()) {
    modeUntil = 0; modesDone++;
    if (modesDone % 3 == 0) { add(100000, true); play(S_CHAMPIONS); } else play(S_MODE_END);   // ends the fight song
  }
}

// ---------------- switch handling (fast: called every loop) ----------------
static void activity() { if (searching && millis() - searchKickAt < 500) return; lastActivity = millis(); searching = false; }

// Slings and pops make their own noise: no sound file for them (decided 2026-10-22).
// Fires on a debounced close, but after each kick the switch has to read OPEN for AUTO_REARM_OPEN_MS (past the
// cooldown) before it's armed again: a sling's rubber snaps back onto its own leaf switch and would refire forever.
static uint32_t autoOpenSince[NUM_SW];
static bool autoDisarmed[NUM_SW];
static void autoFire(Sw s, Coil c, uint32_t pts) {
  const uint32_t now = millis();
  const bool pressed = swPressed(s);
  if (autoDisarmed[s]) {
    if (swClosed(s)) autoOpenSince[s] = now;
    else if (now - autoLast[s] >= AUTO_COOLDOWN_MS && now - autoOpenSince[s] >= AUTO_REARM_OPEN_MS) autoDisarmed[s] = false;
  }
  if (!pressed) return;
  activity();
  if (mode != PLAYING || tilted) return;
  if (autoDisarmed[s]) { Log.printf("%s hit, not fired (re-arming)\n", SW_NAME[s]); return; }
  autoLast[s] = autoOpenSince[s] = now; autoDisarmed[s] = true; coilKick(c); add(pts); Log.printf("%s fired\n", SW_NAME[s]);
}

static void handleSwitches() {
  uint32_t now = millis();
  autoFire(SW_SLING_L, C_SLING_L, 10);
  autoFire(SW_SLING_R, C_SLING_R, 10);
  if (swClosed(SW_POP_A)) popFlash[0] = now; autoFire(SW_POP_A, C_POP_A, 100);
  if (swClosed(SW_POP_B)) popFlash[1] = now; autoFire(SW_POP_B, C_POP_B, 100);
  if (swClosed(SW_POP_C)) popFlash[2] = now; autoFire(SW_POP_C, C_POP_C, 100);

  // shooter lane
  if (swPressed(SW_SHOOTER)) {
    laneBall = true; launchAt = 0;
    // A ball turned up that we didn't feed: it's one that was already counted in play and rolled back down the lane
    // (a plunge too weak to reach the gate, slower than 1.5 s). Un-count it, or the game waits forever for a ball
    // that doesn't exist.
    if (mode == PLAYING && !feedInFlight && ballsInPlay > 0) ballsInPlay--;
  }
  if (swReleased(SW_SHOOTER)) { laneBall = false; launchAt = now; }
  if (launchAt && now - launchAt > 1500) {                     // stayed out of the lane: it's in play
    launchAt = 0;
    if (mode == PLAYING) {
      ballsInPlay++; play(S_LAUNCH);
      if (ballsInPlay == 1 && !saveUsed && !mbWait) saveUntil = now + BALL_SAVE_MS;
      if (mbWait) { mbWait = false; mbReleaseAt = now + MB_RELEASE_MS; }
    }
  }

  uint16_t spins = spinnerTake();
  if (mode != PLAYING) { for (uint8_t i = 0; i < NUM_SW; i++) { swPressed((Sw)i); } return; }   // ignore the rest in attract

  // top lanes I S U
  const Sw lanes[3] = {SW_LANE_I, SW_LANE_S, SW_LANE_U};
  for (uint8_t i = 0; i < 3; i++) if (swPressed(lanes[i])) {
    activity(); add(500); play(S_LANE); lit[i] = true; Log.printf("%s (lanes done: %s%s%s)\n", SW_NAME[lanes[i]], lit[0] ? "I" : "-", lit[1] ? "S" : "-", lit[2] ? "U" : "-");
    if (lit[0] && lit[1] && lit[2] && !lanesClearAt) { add(10000); play(S_BONUS); isuDone = true; lanesClearAt = now + 1300; checkReady(); }
  }
  // C Y targets
  const Sw tg[2] = {SW_TARGET_C, SW_TARGET_Y};
  for (uint8_t i = 0; i < 2; i++) if (swPressed(tg[i])) {
    activity(); add(250); play(S_TARGET); tgt[i] = true; Log.printf("%s (targets done: %s%s)\n", SW_NAME[tg[i]], tgt[0] ? "C" : "-", tgt[1] ? "Y" : "-");
    if (tgt[0] && tgt[1] && !tgtsClearAt) { add(5000); play(S_CY_DONE); cyDone = true; tgtsClearAt = now + 1200; checkReady(); }
  }
  if (spins) { activity(); add((modeOn() ? 75 : 25) * spins, true); spinFlash = now; play(S_SPIN); }
  if (swPressed(SW_RAMP)) { activity(); Log.println(F("ramp made")); if (mode == PLAYING && modeReady && !tilted) { add(1000); startMultiball(true); }
                              else if (modeOn()) { add(2500); play(S_JACKPOT); } else { add(1000); play(S_RAMP); } }
  if (swPressed(SW_TILT) && (int32_t)(now - tiltIgnoreUntil) >= 0) {   // one warning per nudge, however much the bob swings
    tiltIgnoreUntil = now + TILT_IGNORE_MS; play(S_TILT);
    Log.printf("Tilt warning %u\n", tiltWarnings + 1);
    if (++tiltWarnings >= 2) { tilted = true; Log.println(F("TILTED: flippers and coils off until the ball drains.")); play(S_TILTED); flipperSet(C_FLIP_L, false); flipperSet(C_FLIP_R, false); }
  }
}

// ---------------- saucer ----------------
static bool mbReleased = false;
static void serviceSaucer() {
  uint32_t now = millis();
  switch (saucer) {
    case S_EMPTY: if (swClosed(SW_SAUCER)) { saucer = S_SETTLE; saucerT = now; } break;
    case S_SETTLE:
      if (!swClosed(SW_SAUCER)) { saucer = S_EMPTY; break; }
      if (now - saucerT >= SAUCER_SETTLE_MS) {
        activity(); saucerTries = 0; play(S_SAUCER); Log.println(F("saucer: ball in"));
        if (mode == PLAYING && modeReady && !tilted) startMultiball(); else add(750);
        saucer = S_HOLD; saucerT = now + SAUCER_HOLD_MS;
      }
      break;
    case S_HOLD:
      if (saucerLocked) {                                   // multiball: wait for the 2nd ball to be plunged
        if (mbReleaseAt && (int32_t)(now - mbReleaseAt) >= 0) { saucerLocked = false; mbReleaseAt = 0; saucerT = now; play(S_MB_RELEASE); mbReleased = true; }
        break;
      }
      if ((int32_t)(now - saucerT) >= 0) { coilKick(C_SAUCER); if (!mbReleased) play(S_KICK); mbReleased = false; saucer = S_KICKED; saucerT = now; }   // the release line plays instead of the kick
      break;
    case S_KICKED:
      if (now - saucerT > 600) {
        if (!swClosed(SW_SAUCER)) saucer = S_EMPTY;
        else if (++saucerTries <= SAUCER_MAX_RETRIES) { coilKick(C_SAUCER); saucerT = now; }   // didn't come out: kick again, no score
        else { saucer = S_STUCK; Log.println(F("Saucer: still closed after 5 kicks. Ball stuck or sensor dirty/misaligned?")); }
      }
      break;
    case S_STUCK:                                           // stop hammering the coil; ball search still tries now and then
      if (!swClosed(SW_SAUCER)) saucer = S_EMPTY;
      break;
  }
}

// ---------------- lights + display ----------------
static void lights() {
  uint32_t now = millis(); bool blink = (now / 180) % 2, fast = (now / 90) % 2;
  const uint8_t GOLD[3] = {255, 170, 0}, RED[3] = {200, 10, 30};
  auto setc = [](Led l, const uint8_t *c, bool on) { if (on) ledSet(l, c[0], c[1], c[2]); else ledSet(l, 0, 0, 0); };
  bool save = mode == PLAYING && now < saveUntil;
  setc(L_SHOOT_AGAIN, GOLD, save && ((saveUntil - now) < 3000 ? fast : blink));
  setc(L_LANE_I, GOLD, lit[0]); setc(L_LANE_S, GOLD, lit[1]); setc(L_LANE_U, GOLD, lit[2]);
  setc(L_C, GOLD, tgt[0]); setc(L_Y, GOLD, tgt[1]);
  setc(L_SAUCER, RED, modeReady && blink);
  setc(L_RAMP, RED, (modeReady || modeOn()) && blink);   // ready: saucer OR ramp starts it
  setc(L_SPINNER, GOLD, now - spinFlash < 250);
  static const Led POPS[3] = {L_POP_A, L_POP_B, L_POP_C};
  for (uint8_t i = 0; i < 3; i++) setc(POPS[i], now - popFlash[i] < 120 ? GOLD : RED, true);
  if (mode == ATTRACT) {                                    // slow chase
    uint8_t k = (now / 120) % NUM_LEDS;
    for (uint8_t i = 0; i < NUM_LEDS; i++) {
      bool pop = i == L_POP_A || i == L_POP_B || i == L_POP_C;    // the pops stay lit red
      setc((Led)i, (i == k) ? GOLD : RED, i == k || pop);
    }
  }
  ledsShow();
  if (now > msgUntil) {
    if (mode == PLAYING) displayNumber(score);
    else {                                             // attract: dashes -> last score -> H + high score, 2.5 s each
      uint8_t ph = (now / 2500) % 3;
      if (ph == 1 && lastScore) displayNumber(lastScore);
      else if (ph == 2 && highScore) { char t[9]; snprintf(t, sizeof t, "H%7lu", (unsigned long)(highScore % 10000000UL)); displayText(t); }
      else displayText("--------");
    }
  }
  static bool saveEndPlayed = false;                        // "ball save running out" sound, once per save
  if (save && saveUntil - now < 3000) { if (!saveEndPlayed) { saveEndPlayed = true; play(S_SAVE_END); } }
  else if (!save) saveEndPlayed = false;
  if (mode == ATTRACT && now - lastAttractSound > ATTRACT_SOUND_MS) { lastAttractSound = now; play(S_ATTRACT); }
  if (lanesClearAt && now > lanesClearAt) { memset(lit, 0, sizeof lit); lanesClearAt = 0; }
  if (tgtsClearAt && now > tgtsClearAt) { memset(tgt, 0, sizeof tgt); tgtsClearAt = 0; }
}

// ---------------- disc (user's plan, 2026-12-01) ----------------
// Attract: mostly still, now and then a slow 7% turn for a few seconds. Normal play: still. multiball: jumps
// between 30/40/50% every couple of seconds for the whole mode. Tilted: still.
static float discDuty() {
  static uint32_t nextChange = 0; static float duty = 0;
  uint32_t now = millis();
  if (mode == PLAYING && modeOn() && !tilted) {
    if ((int32_t)(now - nextChange) >= 0 || duty < DISC_MODE_STEPS[0]) {
      float d; do d = DISC_MODE_STEPS[random(3)]; while (d == duty);            // never the same speed twice
      duty = d; nextChange = now + random(DISC_MODE_HOLD_MS[0], DISC_MODE_HOLD_MS[1]);
    }
    return duty;
  }
  if (mode == ATTRACT) {
    if ((int32_t)(now - nextChange) >= 0) {
      bool on = duty == 0;
      duty = on ? DISC_DUTY_ATTRACT : 0;
      nextChange = now + (on ? random(DISC_ATTRACT_ON_MS[0], DISC_ATTRACT_ON_MS[1])
                             : random(DISC_ATTRACT_OFF_MS[0], DISC_ATTRACT_OFF_MS[1]));
    }
    return duty;
  }
  duty = 0; nextChange = now + random(DISC_ATTRACT_OFF_MS[0], DISC_ATTRACT_OFF_MS[1]);   // playing (or game over): still
  return 0;
}

// ---------------- test mode ----------------
static void testHelp() {
  Log.println(F("TEST MODE commands:\n  k <0-9>   kick a coil (0 flip L, 1 flip R, 2 sling L, 3 sling R, 4-6 pops A-C, 7 saucer, 8 release)\n"
                   "  p <coil> <0-100>  set that coil's kick power %   t <coil> <ms>  set its kick time (max 60; both reset at restart)\n"
                   "  d <0-100> disc motor speed % (capped at DISC_DUTY_MAX)\n  l         LED colour test\n  s <n>     play sound n\n"
                   "  x         power stress: both flippers + both slings + a pop at the same instant (the worst case the\n"
                   "            limiter allows). Pass = the ESP32 does NOT restart and the 24 V supply doesn't click off\n  ?         this list\n  play      leave test mode (back to normal: press START for a game)\n"
                   "Flipper buttons work normally. Switches print as they change."));
}
static void testLoop() {
  static uint8_t prev[NUM_SW];
  for (uint8_t i = 0; i < NUM_SW; i++) {
    bool c = swClosed((Sw)i);
    if (c != prev[i]) { prev[i] = c; Log.printf("switch %-9s %s\n", SW_NAME[i], c ? "CLOSED" : "open"); }
    swPressed((Sw)i); swReleased((Sw)i);
  }
  static uint32_t spinTotal = 0;                                // spinner turns aren't a switch: print them too (2026-12-01)
  if (uint16_t sp = spinnerTake()) { spinTotal += sp; Log.printf("spinner +%u (total %lu)\n", sp, (unsigned long)spinTotal); }
  static bool spinPinPrev = true;                               // live hall level, to see WHERE the flag triggers it
  bool spinPin = digitalRead(PIN_SPINNER);                       // (2026-12-01: magnet polarity check)
  if (spinPin != spinPinPrev) { spinPinPrev = spinPin; Log.println(spinPin ? "spinner sensor off" : "spinner sensor ON"); }
  String line;
  if (netReadLine(line)) {
    char cmd = line.length() ? line[0] : '?'; int arg = line.length() > 2 ? line.substring(2).toInt() : 0;
    if (line == "play") { coilsAllOff(); discSet(0); mode = ATTRACT; Log.println(F("Left test mode: press START to play.")); return; }
    else if (cmd == 'k' && arg >= 0 && arg < C_DISC) { coilKick((Coil)arg); Log.printf("kick %s (%d%%, %d ms)\n", COIL_NAME[arg], (int)(coilDuty((Coil)arg) * 100 + 0.5f), coilMs((Coil)arg)); }
    else if ((cmd == 'p' || cmd == 't') && arg >= 0 && arg < C_DISC) {
      int sp = line.indexOf(' ', 2); int v = sp > 0 ? line.substring(sp + 1).toInt() : -1;
      if (v < 0) Log.println(F("usage: p <coil> <0-100>  or  t <coil> <ms>"));
      else { if (cmd == 'p') coilTune((Coil)arg, v / 100.f, -1); else coilTune((Coil)arg, -1, v);
             Log.printf("%s now %d%%, %d ms (until restart)\n", COIL_NAME[arg], (int)(coilDuty((Coil)arg) * 100 + 0.5f), coilMs((Coil)arg)); }
    }
    else if (cmd == 'w') printSwitchState();
    else if (cmd == 'd') { discSet(arg / 100.f); Log.printf("disc %d%%\n", arg); }
    else if (cmd == 'x') {
      coilKick(C_SLING_L); coilKick(C_SLING_R); coilKick(C_POP_A);
      flipperSet(C_FLIP_L, true); flipperSet(C_FLIP_R, true);
      for (uint32_t t0 = millis(); millis() - t0 < 60;) coilsUpdate();     // kicks still end on time
      flipperSet(C_FLIP_L, false); flipperSet(C_FLIP_R, false);
      Log.println(F("power stress fired: if you can read this, the ESP32 survived"));
    }
    else if (cmd == 'l') { for (uint8_t i = 0; i < NUM_LEDS; i++) ledSet((Led)i, i % 3 == 0 ? 255 : 0, i % 3 == 1 ? 255 : 0, i % 3 == 2 ? 255 : 0); ledsShow(); delay(1500); }
    else if (cmd == 's') { play((Snd)arg); Log.printf("sound %d\n", arg); }
    else testHelp();
  }
  flipperSet(C_FLIP_L, btnLeft()); flipperSet(C_FLIP_R, btnRight());
  displayText("88888888");
}

// =====================================================================================================================
void setup() {
  coilsBegin();                       // first: make sure every coil pin is LOW
  enableLoopWDT();                    // if loop() ever hangs for 5 s, reboot (all coil pins go LOW) instead of cooking a coil
  Serial.begin(115200);
  bootHistory();                      // before Wi-Fi starts: records this boot even if the Wi-Fi start-up kills it
  switchesBegin(); displayBegin(); ledsBegin(); soundBegin();
  netBegin();                         // Wi-Fi updates + wireless console (only if secrets.h is filled in)
  delay(50);
  Log.printf("\nTabletop pinball. MCP23017 %s.\n", mcpOk() ? "found" : "NOT FOUND - check SDA 21 / SCL 22 / power");
  // Why the last restart happened (power check, audit E8): BROWNOUT = the 5 V/3.3 V side sagged; POWER-ON = all power
  // was lost (the 24 V supply cut out, or the switch); WATCHDOG/PANIC = a software or electrical-noise crash.
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON:  Log.println("Last restart: POWER-ON"); break;
    case ESP_RST_BROWNOUT: Log.println("Last restart: BROWNOUT (5 V side sagged)"); break;
    case ESP_RST_PANIC:    Log.println("Last restart: PANIC (crash)"); break;
    case ESP_RST_INT_WDT: case ESP_RST_TASK_WDT: case ESP_RST_WDT: Log.println("Last restart: WATCHDOG"); break;
    case ESP_RST_SW:       Log.println("Last restart: software (update or command)"); break;
    default:               Log.printf("Last restart: other (%d)\n", (int)esp_reset_reason()); break;
  }
  { Preferences p; p.begin("game", true); highScore = p.getUInt("hi", 0); p.end(); }
  Log.printf("High score: %lu\n", (unsigned long)highScore);
  lastAttractSound = millis();
  // 2026-12-02: test mode needs START held for a full 0.6 s here, not one read: after the start-up fixes the machine
  // came up in test mode by itself (START pin read low once while the 3.3 V side settled), and START then did nothing.
  bool held = true;
  for (uint8_t i = 0; i < 12 && held; i++) { delay(50); held = btnStartHeld(); }
  if (held) { mode = TEST; testHelp(); }
  else { play(S_POWER_ON); Log.println(F("Press START to play. (Hold START at power-up for test mode.)")); }
}

void loop() {
  bootUptime();
  soundTick();
  spinnerService();
  { static uint32_t lastStorms = 0; uint32_t s = spinnerStorms(); if (s != lastStorms && millis() > 2000) { Log.printf("Spinner input noise: muted %lu times so far\n", (unsigned long)s); lastStorms = s; } }
  netLoop();
  switchesScan();
  coilsUpdate();
  if (mode == TEST) { testLoop(); return; }
  if (mode == ATTRACT) {               // the console can switch to test mode too (no power cycle holding START)
    String l;
    if (netReadLine(l)) {
      if (l == "test") { mode = TEST; discSet(0); testHelp(); return; }   // disc off: an attract turn may be running
      if (l == "hireset") { highScore = 0; Preferences p; p.begin("game", false); p.putUInt("hi", 0); p.end(); Log.println(F("High score cleared.")); }
      if (l == "hi") Log.printf("High score: %lu\n", (unsigned long)highScore);
    }   // disc off: an attract turn may be running
  }

  if (mode == ATTRACT && btnStartPressed()) {
    int8_t have = (troughHome > 0 ? troughHome : 0) + (laneBall ? 1 : 0);
    if (have == 0) Log.println(F("START: no ball in the trough or on the plunger. Find the missing balls first."));
    else {
      if (have < BALLS_INSTALLED) Log.printf("START: %d of %d balls are home; the others are stuck on the playfield.\n", have, BALLS_INSTALLED);
      newGame();
    }
  }
  else btnStartPressed();
  serviceTrough();
  handleSwitches();
  serviceSaucer();
  serviceFeed();
  serviceBallSearch();
  finishModeIfDone();

  bool live = mode == PLAYING && !tilted;
  flipperSet(C_FLIP_L, live && btnLeft());
  flipperSet(C_FLIP_R, live && btnRight());
  discSet(discDuty());

  static uint32_t lastLights = 0;
  if (millis() - lastLights >= 20) { lastLights = millis(); lights(); }
}
