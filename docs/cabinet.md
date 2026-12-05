# Cabinet

A tabletop box with the playfield's 6.5° tilt built into the sides, so it sits flat on any table. All the birch comes
out of one 4 × 4 ft half sheet. The interactive 3D model and sheet layout are in `artifacts/cabinet/` (`cabinet.html`,
`cutting.html`). That page shows the original plan; where it differs from this file, this file is the as-built truth.

**Plywood is 23/32" (18.26 mm)**, which is what "3/4" birch" really measures. Every printed part is drawn for 18.26 mm.
If your board is a true 3/4", see the flipper shim note in [parts.md](parts.md).

## Cut list

| Part | Qty | Size (inches) | Material | Notes |
|---|---|---|---|---|
| A Playfield | 1 | 15-15/16 × 29-15/16 | birch | Leaves ~1/16" of paint clearance in the 16-1/16" opening |
| B Bottom | 1 | 17-1/2 × 31-1/2 | birch | This build's came out 31-1/4 and works (flush at the front, 1/8" short at the back) |
| C Sides | 2 | 31-1/2 long, 7-1/2 tall at the front → 11 at the back | birch | Cut one 31-1/2 × 18-1/2 strip and saw it corner to corner. The slanted playfield needs ~758 mm inside; 31-3/8" sides (760 mm inside) still fit |
| D Front | 1 | 16 × 7-1/4 | birch | Between the sides, on the bottom |
| E Back | 1 | 16 × 11 | birch | Between the sides, on the bottom |
| F Playfield rails | 2 | ~3/4 × 11/16 × 28-3/8 | 1×2 ripped in half | Start behind the front corner block, butt against E |
| H Lockdown bar | 1 | 1×2 × 17-1/2 | poplar/oak | Not fitted yet (see parts.md, glass rails) |
| J Backbox back | 1 | 15-1/4 × 5-1/4 | birch | |
| K Backbox top + bottom | 2 | 15-1/4 × 2-3/4 | birch | The bottom K sits 1/2" up from J's lower edge |
| L Backbox sides | 2 | 2-3/4 × 3-5/16 | birch | Fit between the two Ks |
| Corner blocks | 4 | 2×2 × 3" | pine | Glued upright in the inside corners; the levelling feet thread into them |
| Clear top | 1 | 15-15/16 × 30-11/16 × 1/8" | acrylic | Measure your built cabinet first. Not fitted yet |

The glass rails (G in the 3D model) are printed now: `glass_rail_g` × 10, hung on keyhole screws so they come off
before the playfield lifts out (parts.md).

## Joinery and assembly

1. **Pocket holes** (3/4" jig setting) on inside faces only:
   - sides: 4 along the bottom edge;
   - front and back: 2 at each end + 3 along the bottom edge;
   - each backbox K: 3 along its back edge into J.
   The L blocks are too small for pocket holes: glue them, then drive countersunk screws through J and the Ks.
2. **Edge banding** on every plywood edge that will show (bottom's 4 edges, E's top, the backbox's front and outside
   edges). The tops of the sides are covered by the printed side rails and the corners by the corner trims.
3. Glue and screw the sides onto the bottom, flush at the outside. Fit the front and back between the sides, on the
   bottom. Check square by the diagonals. Glue the 4 corner blocks in.
4. **Playfield rails F:** inside each side, top edge 3-31/32" below the side's top edge (measured square to the slope,
   which is 4" straight down).
5. **Holes** (below), then fill, sand to 220, prime and paint. This one is satin cardinal outside with gold printed
   trim.
6. **Trim:** `corner_front` × 2, `corner_back` × 4 (two stacked per back corner) and `side_rail` × 8 along the side tops,
   #4 × 1/2" brass flat heads. Before fitting the rails, lay a straightedge along each side top onto the back panel. The
   back panel's top edge can stand ~2 mm proud at the front: sand it flush or the last rail rocks.

## Holes in the cabinet

Positions are to hole centres. "Seam" = the line where the side meets the bottom.

| Hole | Where | Size |
|---|---|---|
| Flipper buttons (each side) | 5" back from the front, 1-1/2" up from the seam | your buttons (usually 1-1/8") |
| Start button (front D) | 3" in from the left end (facing the front), 1-1/2" up | same |
| Plunger (front D) | 9/16" in from the right seam (15-1/2" from the left), 4-11/16" up | 1/2" |
| Power inlet (back E) | `template_inlet.stl`: its lip on the player's-right side panel, its bottom edge on the table. Trace, drill the corners 3/8" and the ears 9/64", jigsaw | cut-out |
| Exhaust vent (back E) | 7-1/4" in from the right outside corner, 4-1/2" up from the table | 2-1/2" hole saw |
| Intake vent (bottom B) | 3-1/2" in from the right outside edge, 13" back from the front | 2-1/2" hole saw |
| Backbox wire hole (back E) | 3-1/4" from the player's-left outside edge, 2" up from the table | 1/2" |
| Backbox wire hole (backbox back J) | 2-1/8" from the same end, 1-3/4" up from J's bottom edge | 1/2" |
| Levelling feet (bottom, from below) | 1-1/2" in from both outside faces at each corner, under the corner blocks | 5/16" × 20 mm deep, tee nut from below |

Floor positions for the supply plate, driver rack, brain plate, converter, power hub and plug brackets are in
[drilling.md](drilling.md#cabinet) (and [wiring.md](wiring.md)).

## Backbox

The backbox is an open-front box (J, K, L) closed by the printed front panel (`backbox_panel_left/right` + 2 joiners).
The panel carries the 4 speakers and the score display and screws on from the front with 12 × #6 × 1/2" pan heads.

It is **hinged**: 2 × 2" butt hinges on the back face across the J/E joint, so it folds back 180° and hangs on the back
panel. Two 2" barrel bolts lock it upright (body on J, keeper on E), centred about 6-1/2" in from each end of the box.
The playfield can't go in or out with the box upright: it goes in front-first under the plunger tip, then the back
drops straight down.

## Playfield in and out

To lift the playfield out:
1. Take off the clear top and the glass rails.
2. Fold the backbox back.
3. Unplug the 4 green plugs (C, S1, S2, L).
4. Lift the back of the playfield straight up, then draw the front end out from under the plunger tip.

Rest it on supports at least 5" tall: the saucer coil hangs about 4" below the board.
