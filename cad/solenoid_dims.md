# Flipper solenoid — 12V open-frame push-pull 

From the seller's dimension drawing (inches → mm). Plunger end with the spring is the pull end.

| What | in | mm |
|---|---|---|
| Frame length (without plunger) | 1.56 | 39.6 |
| Frame height (mounting face, the one with 2 holes) | 0.78 | 19.8 |
| Frame depth (open sides, coil visible) | 1.03 | 26.2 |
| Mounting holes: horizontal spacing | 0.80 | 20.3 |
| Mounting holes: vertical spacing (diagonal pattern) | 0.54 | 13.7 |
| Plunger diameter | 0.37 | 9.4 |
| Plunger tip cross hole | 0.12 | 3.0 |
| Plunger tip slot width (clevis) | 0.10 | 2.5 |
| Plunger out past frame at rest | 0.99 | 25.1 |
| Tail (acorn nut) out past back of frame | 0.50 | 12.7 |
| Tail nut diameter | 0.34 | 8.6 |
| Plunger axis from mounting face (derived: depth / 2) | ~0.52 | ~13.1 |
| **Stroke (measured)** | 0.47 | **12** |
| **Mounting hole thread (measured)** | — | **M4** |

## Working geometry on the test rig (from photo, scaled off the 7/16" nut)
- Link hooks the crank at the **outer end of the slot, ~17-18 mm from the bolt center**.
- Link: short wire loop, plunger tip sits ~10 mm from the crank arm.
- Pull line is roughly 20° off perpendicular to the crank arm at rest. Fine for now; the real design should make it perpendicular.
- 12 mm stroke at ~17.5 mm radius ≈ 40° of bat swing. This passed the 6.5° / 28" ball test.
- Solenoid held by one M4 socket-head screw plus a zip tie.

## Still needed for flipper_v2.py (currently ESTIMATES in the script)
- Each M4 hole centre: distance to the nearest short (end) edge and nearest long edge of the mounting face
  -> HOLE_A_FROM_FRONT / HOLE_A_FROM_TOP, HOLE_B_FROM_BACK / HOLE_B_FROM_BOTTOM
- Plunger centre to the long edge of the mounting face -> PLUNGER_FROM_TOP
- Tip cross-hole centre to the end of the plunger tip -> TIP_HOLE
