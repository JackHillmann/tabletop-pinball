# Sounds

| Folder | What goes in it |
|---|---|
| `found/` | Sounds you downloaded or made that are free to use (CC0, Pixabay, Mixkit, your own recordings, AI voice lines you generated). **Not in the public repo:** Pixabay's licence doesn't allow sharing the files on their own, so `SOURCES.md` lists where each came from and you download your own. |
| `private/` | Sounds you **can't share**: trademarked or copyrighted clips (real announcer catchphrases, the real fight song recording). Use them in your own machine, but keep this folder out of anything you publish. |
| `mp3/` | The finished SD-card folder the DFPlayer reads (`0001.mp3`...). Built from the two folders above. Don't hand-edit. |

## Naming
Start each file name with the event's id from the table, then anything you like:

    found/pop_bubble-pop.mp3
    found/multiball_crowd-roar.wav
    private/power_on_rumble.mp3

Any format is fine (MP3, WAV, OGG...). Don't convert. Record where each one came from in `SOURCES.md`, so the license can be checked before publishing.
A file ending in `_trimmed` is cut from the file of the same name, and it's the one the machine uses.

If both `private/` and `found/` have a file for the same event, your own machine uses the `private/` one and the
published pack uses the `found/` one.

## Event ids
Same list and order as the Sound Plan page (`artifacts/sound_planner/sound_planner.html`). "File" is the
DFPlayer number (every event has its own). `python tools/build_sd.py` builds the SD folder from here.

| id | Event | File |
|---|---|---|
| `power_on` | Power on | 0020 |
| `attract` | Attract mode | 0021 |
| `game_start` | Game start | 0001 |
| `ball_feed` | Ball fed to the plunger | 0023 |
| `launch` | Ball launched | 0002 |
| `save_ending` | Ball save running out | 0022 |
| `ball_saved` | Ball saved | 0009 |
| `drain` | Ball drained | 0010 |
| `last_ball` | Last ball starts | 0024 |
| `game_over` | Game over | 0011 |
| `high_score` | New high score | 0030 (not played yet) |
| `flipper` | Flipper | not played |
| `sling_l` | Left slingshot | not played |
| `sling_r` | Right slingshot | not played |
| `pop` | Pop bumper | not played |
| `lane` | Top lane I / S / U | 0006 |
| `target` | Standup target C / Y | 0005 |
| `spinner` | Spinner | 0007 |
| `ramp` | Ramp made | 0014 |
| `saucer_in` | Ball lands in the saucer | 0012 |
| `saucer_out` | Saucer kicks the ball out | 0013 |
| `disc` | Spinning disc spinning | 0029 (not played yet) |
| `isu_done` | I-S-U complete | 0008 |
| `cy_done` | C-Y complete | 0026 |
| `mode_ready` | Multiball ready | 0015 |
| `multiball` | Multiball starts | 0016 |
| `mb_release` | Saucer lets go (multiball) | 0027 |
| `jackpot` | Ramp jackpot | 0017 |
| `mode_end` | Multiball ends | 0025 |
| `champions` | CHAMPION BONUS | 0018 |
| `tilt_warn` | Tilt warning | 0019 |
| `tilt` | Tilt | 0028 |
