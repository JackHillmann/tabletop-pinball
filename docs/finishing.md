# Finishing the playfield

The playfield top gets a clear, water-based floor finish (Varathane Crystal Clear Floor Finish, gloss), brushed on with a
3" synthetic brush. This page covers which parts go in **before** the first coat, which go in **after**, and how to deal
with the holes, so the finish doesn't end up somewhere it causes trouble.

All fits below come from the CAD (`cad/holes.py`, `cad/small_parts.py`, `cad/saucer.py`, `cad/flipper_rig.py`) and the
measured board thickness (17.9 mm). "Gap a side" = (hole − part) / 2.

## Why it matters

A brushed finish builds up on every surface it touches, including the inside walls of holes, and it leaves a raised
bead at hole edges. Total build for 5–6 coats is roughly 0.2–0.3 mm (the scrap test measures the real number). That's
nothing on a flat board, but a lot for a part that fits its hole with 0.05–0.15 mm to spare.

## The audit: every part that sits in a playfield hole

| Part | Hole | Part size | Gap a side | Moves? | When | Why |
|---|---|---|---|---|---|---|
| Light insert × 9 | 3/4" (19.05) | 18.8 | 0.13 | no | **Before** | Real-machine practice: the finish runs over the insert and the wood in one surface and seals the seam. Permanent part; the LED is glued underneath later, reached from below. |
| IR cup × 4 (lanes I/S/U, shooter) | 5/8" (15.88) | 15.68 | 0.10 | no | **Before** | Tightest fit on the board: wall build-up could stop it going in afterwards. Permanent part; the sensor head pushes in from below. |
| Saucer cup | 1-3/8" (34.93) | 34.63 | 0.15 | no | **Before** | Tight fit and flush with no lip to hide a ragged edge. Held by 2 screws from below; the kicker and sensor are serviced from below. |
| Flipper bushing × 2 | 3/4" (19.05) | 18.95 | 0.05 | no | **After** | The flange on top sets the bat height, so it must stay free of finish. After the last coat cures, re-run the 3/4" Forstner through each hole by hand; the 24 mm flange hides the hole edge. Then CA glue as planned. |
| Ball release sleeve | 1" (25.4) | 24.6 | 0.40 | no | After | Plenty of gap. It's part of the release mechanism. |
| Spinning disc | 2-1/2" (63.5) | 62.5 | 0.50 | **spins** | After | Must spin free. Break the hole's top edge with 220 paper before coat 1 so no bead forms, and set the disc flush with the *finished* surface when you mount it (it slides on the motor's D-shaft). |
| Pop rods (M3 × 60) × 6 | 5 mm | 3.0 | 1.0 | slides | After | Big gap: just keep drips out (see below). |
| Pop switch stems × 3 | 11 mm | 6.0 | 2.5 | tilts | After | Big gap. |
| Sling switch blades × 4 | 1/2" | thin blade | large | flexes | After | Big gap. |
| Sling kickers × 2 | 19 × 32 slot | key | ~2 mm play | slides | After | Big gap. Jigsawed walls soak up finish; wipe drips. |

Everything that stands on top of the board (walls, posts, guides, slings, targets, spinner, ramp, aprons, lane walls)
and everything under it goes on **after** the finish has cured.

## Printed heights for the "before" parts

These parts get finished along with the board, so they need to be flush with the **bare wood**, not the finished top.

- The light inserts, IR cups and saucer cup are exported **18.0 mm** tall (board 17.9 + 0.1). Each one stands 0.1 mm proud,
  then gets sanded flush with a block during the bare-wood sanding (150 → 220), together with the board.
  - The insert letters go through the whole 1.2 mm top skin, so sanding can't remove them.
  - The IR cup's 1.2 mm skin loses 0.1 mm, which is fine.
- The ball release sleeve is drawn for a 17.9 mm board. It sits 0.15 mm under the wood by design, and ends up about
  0.4 mm under the finished top. The ball sits in its 16 mm pocket there anyway.

## Light inserts: multicolour

- White PETG disc with the **letter or icon in cardinal**, printed through the full 1.2 mm skin with the AMS. Face down on
  the plate, so the visible face is the plate side.
- Why a coloured letter on a white disc: most of the disc passes white light, so the insert looks brighter. The letter
  reads as a dark red shape on a bright disc. (The other option, a cardinal disc with a white letter, only passes bright
  light through the letter.)
- Letters: C, Y (targets), I, S, U (lane lights). Icons: ramp arrow, spinner tornado, saucer dome, shoot-again clockwise arrow.
- Font: ITC Berkeley Oldstyle Bold (Iowa State's traditional typeface). It's a commercial font, so it's not in this
  repo: `python cad/insert_letters.py <path to BerkeleyStd-Bold.otf>` makes `stl/inserts/` and the two plate files.
- In Bambu Studio, import the white and cardinal files together and load them as one object with multiple parts. Use a
  0.4 mm nozzle.
- The inserts are round, so turn each one until its letter is upright and square to the front edge before the glue sets.
  Line up I, S and U with each other.

## Holes during finishing

| Holes | What to do |
|---|---|
| Small screw holes and pilots (M3 9/64", 3/32", 1/16") | Leave open. Finish may skin across them. Screws push through from below under a part's foot, which hides it. If a screw binds, run the bit through by hand. |
| Big through-holes (disc, release pocket, flipper holes, sling slots, 1/2" blade holes, 11 mm stems, 5 mm rod holes, wire holes) | Don't load the brush at the edge. Lightly break each top edge with 220 before coat 1. After each coat, wipe the inside wall with a lint-free rag or swab, then look underneath for drips and wipe them while wet. |
| IR cup sensor slots (3.5 × 10 in the cup skin) | Mask on top with a piece of tape cut to the slot, kept on for all coats. After the last coat, cut along the edge with a sharp knife and peel it off while the finish is still soft. |
| Saucer cup bowl and kicker slots | Mask the whole cup top with tape trimmed at the rim, same as the slots. |
| Underside: insert bores, IR cup head pockets, saucer cup sensor pocket | Tape over them before the underside coats. Finish inside a sensor pocket would block the head. |

Lumps on the underside matter: flanges and brackets mount there (saucer flange, release plate, pop contact bases,
flipper and sling brackets, disc motor mount, IR boards). After each underside coat, and after each top coat (drips
come through holes), check the underside and knock down any drip once it's dry.

## Scrap test (dress rehearsal)

Do the whole process once on scrap before touching the playfield.

**Scrap:** about 8 × 12" of the same 23/32" birch ply (cabinet offcut). Measure its thickness in 4 marked spots and
write the numbers down.

**Prints and parts:**
- 1 insert, C: `stl/inserts/insert_C_white.stl` + `insert_C_cardinal.stl`
- 1 IR cup: `stl/ir_cup.stl`
- A test print of your decal at full size, twice (for example in two colour variants). Print at 100% and check the size
  with a ruler.

**Holes in the scrap:** a 3/4" (insert), a 5/8" (IR cup), a 9/64" (screw hole) and a 1" (stands in for the big holes).

**Steps:** the same order as the real board, below. If the scrap isn't 17.9 thick, push the insert and cup in flush at
the top and ignore the bottom.

| # | Check | Pass |
|---|---|---|
| 1 | CA ring from below on the insert and cup | No CA wicks up and stains the top face or the wood |
| 2 | Sand the insert flush (150 → 220) | The white face scuffs evenly; the red letter is still crisp |
| 3 | Decal: print, seal with 2X Clear Gloss, apply A and B | No ink bleed; the film edge is hard to see once it's under finish |
| 4 | Brush coats; wipe the 1" hole wall and the underside after each | No drips left underneath; no runs into the 1" hole |
| 5 | 9/64" hole after the coats | Note whether the film bridges it; an M3 screw pushes through cleanly |
| 6 | Tape on the IR cup slot, peeled after the last coat | Clean edge, nothing pulled up |
| 7 | Sand 320/400 between coats over the decal | Doesn't cut through to the decal at its edges |
| 8 | After full cure: fingernail and tape pull on the insert and the cup | The finish stays stuck to the PETG; no crack along the seam |
| 9 | LED (any WS2812 or a flashlight) under the insert, room lights on | The letter reads clearly; the white glows; no clouding |
| 10 | Measure the 4 spots again | Total finish build = after − before. This sets the disc height and confirms the 0.1 proud rule |
| 11 | Pick between the decal variants | Whichever reads better on the wood. Print the real one with a spare |

If anything fails, change the plan before the real board.

## Waterslide decals (clear inkjet waterslide paper)

From the paper's own insert:
1. Print on the **glossy side**, not mirrored. Epson ET-8550: rear (manual) feed slot, paper type = the thick-paper /
   cardstock / label setting (the insert says "label paper (175 g or more) / thick paper / decal paper"), quality High,
   100% / actual size. Turn on the printer's own **Settings → Printer Settings → Thick Paper**, or the exit wheels
   print lines of dots ('pizza-wheel marks') on the wet ink. Wipe the exit rollers with a damp cloth before the real print.
2. Seal it with **3 thin, even coats** of clear acrylic spray from 10–12" away, with the sheet lying flat. This build used
   Rust-Oleum Painter's Touch 2X Clear Gloss; Krylon Crystal Clear also works. A thick coat makes the ink
   run.
3. Let it dry completely (it looks and feels dry), then cut close around the logo, but ALWAYS leave a 1–2 mm clear
   border: never cut through the printed ink. Edges cut through the ink don't stick as well.
   Clear edges don't show.
4. Soak about 30 s in water (warm if the room is cold). Wet the surface first so the decal can slide into place.
5. Hold the wet backing paper right at the spot, film side up, and push the film off it with a fingertip while you
   pull the paper away. Don't peel the film off the paper and carry it over: it folds, stretches and grabs before
   it's in place. Then squeegee out the water and bubbles with a soft rubber squeegee or
   tissue. If the edges come up in little waves, re-wet the edge, wait 30 s, then press firmly
   with a damp folded paper towel from the middle of the logo out to the edge. That flattened them completely.
6. Let it dry 3–4 hours before the next finish coat.
7. Apply within a month of printing.

## Order of work

1. **Scrap test** (above).
2. Print the final inserts, IR cups and saucer cup at 18.0 mm.
3. Glue the inserts and IR cups in from below with a thin ring of CA around the rim (it also seals the seam so finish
   can't run through). Screw the saucer cup in. Dry-fit every part first. The saucer hole may have a ridge where
   the top and bottom hole-saw cuts met, so sand it out if the cup binds.
4. Sand the bare board and the proud parts flush: 150 then 220, with a block. Break the open holes' top edges.
   Vacuum, then tack cloth.
5. Masking: IR slots and the saucer top on top; insert bores, cup pockets and the saucer underside below.
6. **Underside (optional):** 1–2 balancing coats are woodworking insurance against cupping when only one face is
   sealed. Birch plywood is cross-laminated and much less prone to it than solid wood, and production pinball
   playfields are normally left bare underneath, so this build skipped it.
7. **Top:** 2 coats, wiping hole walls and underside drips after each. Light sand 320/400.
8. Decals (sealed prints), then 3–4 more coats with a light sand between.
9. Cut and peel the masking. Let it cure fully (see the can) before anything is screwed on.
10. Re-run the 3/4" Forstner through both flipper holes, then glue the bushings. Then mount everything else, one
    mechanism at a time. Set the disc flush with the finished top, and check the motor spins it counter-clockwise (seen from above) before soldering its wires (build guide).

Plan decal positions on the 1:1 art template, `layout/art_template.svg` ([art.md](art.md)).
