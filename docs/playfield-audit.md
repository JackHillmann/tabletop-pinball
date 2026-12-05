# Before you drill the playfield

The playfield is the one part you can't reprint. Do these checks before any jig touches it.

## How the design was checked

Everything below was checked in CAD before the example board was drilled. Re-run these if you change a part.

| Check | Tool |
|---|---|
| Every hole lands centred on its part's insert bore or screw hole | `cad/stl_probe.py`, `cad/hole_centre.py` (vertical rays through the real STLs) |
| What fills, covers, sits in the screw path of, and hangs below every hole | `cad/hole_audit.py` → `cad/hole_audit_result.txt` |
| Whole-machine collisions | `cad/audit_machine.py` → `cad/audit_machine_result.txt` (the remaining overlaps are intended: plungers inside coils, rods through rings, rubber pressing switches) |
| Wood left between holes and to the board edge | `cad/holes.py` (overlap check) |
| Every hole has exactly one jig, and every jig is located from holes an earlier jig drilled | `cad/chain_plan.py` (asserts) |
| The player can see every light from the playing position | `cad/_probe_task.py` (sight lines) |

## Measure the board first

1. **Thickness**, with calipers, at 4 spots. Design: 18.26 mm (23/32"); the example board measured 17.8–18.0 mm.
   An M3 × 25 has very little spare in its 7 mm insert bore, so put an **M3 flat washer** under every M3 × 25 head:
   then the screws clamp on any board from 17.8 to 18.7 mm.
2. **Length**, left and right edges. Design: 760.4 mm. Within ±1 mm is fine: no jig hooks the back edge.
3. **Width: measure it off the first holes, not across.** The right-column jigs R2–R5 hook the right edge and are
   drawn for 404.8 mm. L1, R1 and L2 don't depend on the width, so print and drill those first. Then drop a 9/64" bit,
   shank down, into R1's hole at (287.2, 133.4) and measure with calipers from the board's right edge to the far side
   of the shank: **119.4 mm**. Within ±0.3: print R2–R5 as they are. Otherwise set `BOARD_W` in `cad/chain_plan.py`
   and regenerate the R jigs.
4. **Front-left corner square** (L1 hooks it). If it's out, true the front edge first.
5. **Playfield rail width** on the left side, from the side panel's inside face to the rail's inner edge. Design worst
   case 19.05 mm. The three 45° wire holes come out under the board at x 18.8–28.7, so a much wider rail is in the way.
6. **Pick the good face** for the top and mark it.

## Print and check the jigs

- **PLA** (it shrinks less than PETG), all 10 on the P1S (every one is wider than 180 mm), one per plate.
- **Settings that held tolerance** (0.6 mm nozzle): 0.3 mm layers, 5 walls, 30% gyroid, 4 top and 4 bottom layers, no
  supports, no brim, **X-Y hole compensation 0.2** and **scale 100.3%**. Print all 10 the same way.
- **Caliper check each jig** before it touches the board. Measure inside-to-inside between the two tubes below with the
  caliper's inside jaws. Within ±0.3 mm of the target is good. If every jig reads long or short by the same
  percentage, change the slicer scale and reprint. Never measure to the peg (square tube): its bore is a slot.

| Jig | Tube | Tube | Inside-to-inside |
|---|---|---|---|
| L1 | wall screw (49, 157) | rail screw (120, 45) | 129.0 |
| R1 | wall screw (328, 157) | rail screw (298, 21) | 135.4 |
| L2 | wall screw (29, 188.5) | post screw (29, 290): first and last tubes along the fence | 97.7 |
| R2 | wall screw (348, 262.5) | check tube (287, 133) | 138.8 |
| L3 | 3/4" insert (80, 370): the lower big tube | post screw (203, 455): the lone small tube at the far end (near wall to near wall) | 137.9 |
| R3 | lane wall screw (378, 379) | check tube (348, 262.5) | 116.4 |
| L4 | pop switch hole (164, 612): big tube, top right | pop switch hole (122, 532): big tube, middle (near wall to near wall) | 79.1 |
| R4 | spinner screw (251, 445) | check tube (378, 379) | 138.9 |
| L5 | post screw (190, 650) | check tube (71, 582) | 133.3 |
| R5 | wall screw (303, 753) | wall screw (374, 698) | 86.5 |

Each tube should also be 3.8 mm inside, and a 9/64" bit should drop through it by hand.

## Drilling practice

- Good face up, with a scrap board clamped under the area you're drilling so the underside doesn't tear out.
- **Hole saws** (saucer 1-3/8", disc 2-1/2"): saw from the top until the pilot pokes through, then finish from the
  underside on the same pilot hole for clean edges on both faces.
- **45° wire holes** (L3, L4): start the bit slowly in its angled guide; the drill leans out over the left edge.
- **Sling plate screws** are brass #4 × 1/2": once the body is in place, open each 1/16" pilot with the #4
  self-centering bit (5/64") through the body's own hole. A 1/16" pilot is too small for brass in birch.

## Assembly order that matters

- The C target's clamp sits under the ramp: install the targets before the ramp.
- The pop body screws go in before the pop coil brackets (the coil hangs under the screw heads).
- Fit the spinner before the ramp: the ramp's outer wall sits beside it.
- The sling cover goes over the 3 body screws: screw the body down first.
