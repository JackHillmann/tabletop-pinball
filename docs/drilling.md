# Drilling

Every hole in the machine, and what puts it in the right place. Nothing is drilled by eye: each hole is located by one
of these.

| Method | What it means |
|---|---|
| **Leapfrog jig** | One of the 10 printed top jigs `jig_top_L1` … `jig_top_R5`. Each one hooks a board edge and pegs into a hole an earlier jig drilled |
| **Under jig** | A printed guide for the blind screw pilots under the playfield. It pegs into holes already drilled from the top and fits one way only |
| **Part** | The part is the guide: it's held in a known spot and you drill through its own screw holes |
| **Measured** | A tape measurement from two cabinet walls, given below |

The hole list is generated from the CAD, not typed in: `cad/holes.py` lists every through-hole in the playfield, and
`cad/drill_audit.py` places every under-playfield part and lists every screw hole that meets the underside
(`cad/drill_audit_result.json`). The jigs are built from those lists.

## Before you start

- **Check the board and the jigs:** [playfield-audit.md](playfield-audit.md) (board thickness, width, and a caliper
  check of the first jigs).
- **Pilots for #4 and #6 screws: 3/32"**, with a tape flag on the bit so a pilot from below can never come out the top
  (the board is 18.3 mm):
  - **3/4" from the tip** through an under jig (the jig is 10 mm thick, so 3/8" goes into the wood);
  - **1/2" from the tip** through a part's own screw hole (flanges are about 4 mm).
- **Through a part's own #6 hole,** use a **#6 self-centering (Vix) bit**. A plain bit can wander ~0.7 mm in the
  3.8 mm hole; the Vix bit's sleeve centres it and sets the depth. Use the #4 Vix bit for #4 screws through parts.
- **Order for each mechanism:** its top holes first, then flip the board and use its under jig, then mount the parts.

## The leapfrog jigs (top holes)

Drill them in order: **L1, R1, L2, R2, L3, R3, L4, R4, L5, R5.** (`cad/chain_plan.py` plans them, `cad/chain_jigs.py`
builds them.) For each one:

1. Push its **fence** against the board edge it hooks: L jigs on the left edge, R jigs on the right edge, row 1 also on
   the front edge.
2. **Square tube = peg.** Drop the shank of the bit that drilled the hole below it (9/64" for the screw holes) through
   the tube into that hole.
3. **Diamond tube = check.** Drop the same bit through it: it must fall freely into the hole below. If it doesn't, the
   jig is off: stop and find out why.
4. Clamp it, drill every round tube, take it off.

- **Hole saws** (1-3/8" saucer, 2-1/2" disc): the jig guides only the saw's 1/4" pilot. Drill the pilot, take the jig
  off, then run the hole saw with its pilot in that hole.
- **The 3 target wire holes** are drilled at 45° through angled guides in L3 and L4. They start beside the cabinet
  side and come out under the board past the playfield rail.
- **The R fences** are drawn for a board 404.8 mm wide (15-15/16"). The check holes catch it if yours differs.
- **Print every jig at the same slicer scale.** A design change that moves a hole only means reprinting the jig that
  drills it.

| Jig | Holes | Drills | Located by |
|---|---|---|---|
| L1 | 10 | 3/4" flipper, 1/16" pilot, 3/4" insert, 2 wall screws, 5 rail screws | left edge + front edge |
| R1 | 13 | 3/4" flipper, 1/16" pilot, 1" trough pocket, 5/8" shooter IR cup, 1/4" trough sensor wires, 4 wall screws, lane wall screw, 3 rail screws | front edge; peg: rail screw at (205, 33) |
| L2 | 15 | 4 × 3/8" sling slot corners, 3 × 1/16" pilots, 2 × 1/2" sling switch blade holes, 2 × 3/4" inserts, post screw, 3 wall screws (#4) | left edge; peg (49, 157), check (91, 133) |
| R2 | 16 | the same for the right sling, 3/4" insert, post screw, 3 wall screws (#4), 2 lane wall screws | right edge; peg (328, 157), check (287, 133) |
| L3 | 13 | 1/4" ramp IR lead hole (45°), 1/4" Y target wire hole (45°), 3 target housing pilots, 4 target clamp pilots, 2-1/2" disc (saw pilot), 2 × 3/4" inserts, post screw | left edge; peg (29, 290), check (29, 262) |
| R3 | 4 | 2 × 3/4" inserts, 2 lane wall screws | right edge; peg (348, 290), check (348, 262) |
| L4 | 20 | 3 pop light holes (8 mm), 6 pop rod holes (5 mm), 6 pop body screws, 3 pop switch holes (11 mm), 1/4" C target wire hole (45°), target housing pilot | left edge; peg (203, 455) |
| R4 | 12 | 1-3/8" saucer (saw pilot), 4 spinner screws, hall sensor wire hole, 2 ramp entrance screws, 3/4" insert, 2 post screws, lane wall screw | right edge; peg (378, 419), check (378, 379) |
| L5 | 19 | 3 × 5/8" lane IR cups, 2 ramp leg screws (M3 × 50), 4 post screws, 9 wall screws, 1 pilot for a #6 × 1-1/2" from the top | left edge; peg (156, 592), check (71, 582) |
| R5 | 4 | 3 wall screws, 1 pilot for a #6 × 1-1/2" from the top | right edge; peg (297, 550), check (250, 550) |

Screw holes are 9/64" straight through (M3 into an insert, or #4 into a pilot) unless the table says otherwise.
Positions are (x, y) in mm from the playfield's bottom-left corner.

## Blind pilots from underneath

The under jigs are built by `cad/under_jigs.py` from `drill_audit_result.json`. If a part changes, re-run
`drill_audit.py` then `under_jigs.py`.

| Part | Pilots | Method | Pegs into |
|---|---|---|---|
| Flipper coil brackets | 3 each | Part, held by `placement_template_left/right` | 3/4" hole + 1/16" pilot |
| Pop coil bracket + switch plates | 4 each | `jig_under_pop` (all 3 pops) | 2 rod holes + switch hole |
| Sling coil bracket + 2 switch mounts | 7 each | `jig_under_sling_L` / `_R` | 2 blade holes + a key in the kicker slot. If the slot is cut a little big it can go in turned round: the lone bracket guide must point to the middle of the playfield |
| Saucer cup flange + kicker bracket | 5 | `jig_under_saucer` | saucer hole + saucer light insert hole. The pilots also set the cup's aim, so no straightedge is needed |
| Ball release bracket | 2 | `jig_under_trough` | trough pocket + shooter cup + wire hole |
| Shooter sensor lead groove (optional) | — | `jig_under_trough`: pencil the slot's edges, cut between them | same jig |
| Disc motor mount | 2 | `jig_under_disc` | disc hole + nearest insert hole |

The IR sensor boards (lanes, saucer, trough, shooter, ramp) are hot-glued under the playfield, so they need no holes.
Never put a metal screw through a sensor board: it can short it.

The pop switch plates have oversize holes on purpose, so you can slide them to centre the switch; the jig drills the
pilots at the nominal centre.

## Cabinet

Distances are from inside faces unless they say "outside". The front is where you stand.

| What | Holes | Method |
|---|---|---|
| Flipper buttons, start button, plunger | 3 + 1 | Measured: [cabinet.md](cabinet.md#holes-in-the-cabinet) |
| Power inlet cutout | 1 | `template_inlet`: its lip on the player's-right side panel, bottom edge on the table |
| Exhaust vent (back panel) | 2-1/2" hole saw + 2 × #4 | Measured: centre 7-1/4" in from the right outside corner, 4-1/2" up from the table. The grille is the template for its 2 pilots |
| Intake vent (floor) | 2-1/2" hole saw + 2 × #4 | Measured: centre 3-1/2" in from the right outside edge, 13" back from the front outside edge (on the underside, the player's right is on your left). The levelling feet leave a 25 mm air gap |
| Levelling feet | 4 | Cabinet upside down: 1-1/2" in from both outside faces at each corner (under the corner blocks; `jig_foot` optional). 3/32" pilot, then 5/16" × 20 mm deep; tap the tee nut in from below |
| Supply plate (`psu_plate`) | 4 | Part: back-right corner, its foot against the right side wall, terminal-end tabs 1-1/2" from the back panel |
| `brain_plate` | 4 | Measured + part: left edge 8 mm from the left side, back edge 45 mm from the back panel |
| `driver_rack` | 4 | Measured + part: left edge 167 mm from the left side, back edge 12 mm from the back panel |
| 24→5 V converter (by its ears) | 2 | Measured + part: left edge 182 mm from the left side, back edge 175 mm from the back panel |
| `power_hub` | 4 | Measured + part: left end 80 mm from the left side, front edge just behind the plug brackets |
| Plug brackets | 4 | Measured + part: front face 340 mm from the back panel; the two brackets side by side with a 2 mm gap at the centre line (outer ends 43 mm from each side). ±15 mm either way still clears everything |
| Plunger housing | 4 | Before the sleeve is glued in: `jig_plunger_housing` (peg in the bare 1/2" hole, fence on the right side panel's outer face). After: the rod through the sleeve centres the housing; drill through its own holes with the #6 Vix bit |
| Ramp arms into the left side panel | 2 | Part (optional: the ramp is held by its playfield screws) |
| Corner trims + side rails | #4 flat heads | Part (each sits in its corner or butts the next piece) |
| Glass rail screws | 20 | `jig_g_screws` on the bare side tops, front ends on the marks 20.4 / 171.4 / 322.4 / 473.4 / 624.4 mm from the cabinet front; `g_feeler` sets each head 3.0 mm off the wall |
| Lockdown knob inserts (front panel) | 2 | `jig_apron` drills the apron; then the bar clamped in place, `transfer_bushing` in each apron hole marks the front panel |

The floor positions come from `cad/audit_machine.py` (`FLOOR_PARTS`), which checks them against everything hanging under
the playfield.

## Backbox

- Two 1/2" wire holes: one in the back panel, one in the backbox back ([cabinet.md](cabinet.md#holes-in-the-cabinet)).
- The printed front panel screws on from the front through its own holes (12 × #6 × 1/2" pan heads).
- The hinges and barrel bolts go on the back face ([cabinet.md](cabinet.md#backbox)).
