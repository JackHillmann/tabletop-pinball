"""Single source for the public release: which printed parts and which bought hardware each module uses.

build_release.py turns this into docs/bom.md, the MakerWorld listing folders and their 3MF files.
Quantities are for ONE complete machine (both flippers, both slings, ...). Sources: docs/parts.md (hardware column),
docs/build-guide.md and the as-built notes. The pop bumpers are left out on purpose (switch redesign in progress).
"""

# ---------------------------------------------------------------- printed parts
# (stl path relative to stl/, qty, material, print note). flip=True: the STL must be printed upside down (the 3MF
# files below are written already flipped). tool=True: a jig/template, not part of the machine.
P = lambda f, q, mat, note="", flip=False, tool=False: dict(f=f, q=q, mat=mat, note=note, flip=flip, tool=tool)

MODULES = {
 "flipper": dict(
  title="Flipper assembly (pair)",
  parts=[P("flipper_bat.stl", 2, "PETG", "4 walls, 40% infill"),
         P("flipper_bushing.stl", 2, "PETG", "printed upside down (the 3MF is already flipped)", flip=True),
         P("flipper_crank_v2.stl", 2, "PETG"),
         P("flipper_link.stl", 2, "PETG"),
         P("solenoid_bracket_left.stl", 1, "PETG"),
         P("solenoid_bracket_right.stl", 1, "PETG"),
         P("flipper_bracket_shim.stl", 2, "PETG or PLA", "only if your board is 23/32\" (18.3 mm) rather than 3/4\"; flip it over for the right bracket"),
         P("flipper_band.stl", 2, "TPU 95A", "optional printed rubber instead of the O-ring; 100% infill"),
         P("placement_template_left.stl", 1, "PLA", tool=True),
         P("placement_template_right.stl", 1, "PLA", tool=True),
         P("jig_flipper_left.stl", 1, "PLA", "drill guide for a scrap-board test", tool=True),
         P("jig_flipper_right.stl", 1, "PLA", tool=True)],
  hw=[("1039B-12V push-pull solenoid (12 mm stroke)", 2), ("F686ZZ flanged bearing (6 × 13 × 5)", 4),
      ("6 mm steel rod, cut to 46.5 mm (flat filed at each end)", 2), ("M3 heat-set insert", 4), ("M3 × 6 set screw", 4),
      ("Flipper rubber: 40 mm ID × 3 mm nitrile O-ring (or the printed TPU band)", 2),
      ("M3 × 16 screw + M3 nylon lock nut", 4), ("M4 × 8 pan-head screw", 4), ("#6 × 1/2\" flat-head wood screw", 6),
      ("1N5408 diode", 2)]),
 "slingshot": dict(
  title="Slingshot (pair)",
  parts=[P("sling_body_left.stl", 1, "PETG", "100% infill"), P("sling_body_right.stl", 1, "PETG", "100% infill"),
         P("sling_leaf_mount.stl", 4, "PETG", "flange on the bed, no supports"),
         P("sling_cover_left.stl", 1, "PETG or PLA"), P("sling_cover_right.stl", 1, "PETG or PLA"),
         P("sling_slider_left.stl", 1, "PETG", "supports under the tongue"),
         P("sling_slider_right.stl", 1, "PETG", "supports under the tongue"),
         P("sling_bracket_left.stl", 1, "PETG"), P("sling_bracket_right.stl", 1, "PETG"),
         P("jig_under_sling_L.stl", 1, "PLA", tool=True), P("jig_under_sling_R.stl", 1, "PLA", tool=True),
         P("jig_sling_left.stl", 1, "PLA", "top drill jig for a scrap-board test", tool=True),
         P("jig_sling_right.stl", 1, "PLA", tool=True)],
  hw=[("1039B-12V push-pull solenoid", 2), ("Pinball leaf switch, normally open (Marco Specialties PFLD-SWITCH)", 4),
      ("3\" ID × 1/8\" rubber O-ring (sling rubber)", 2), ("#4 × 1/2\" brass flat-head wood screw", 6),
      ("M3 heat-set insert", 14), ("M3 × 16 screw", 10), ("M3 nylon lock nut", 2), ("M3 × 6 screw", 6),
      ("#6 × 1/2\" pan-head sheet-metal screw", 14), ("M4 × 8 pan-head screw", 4), ("1N5408 diode", 2)]),
 "saucer": dict(
  title="Kickout saucer with direct kicker",
  parts=[P("saucer_cup.stl", 1, "PETG", "rim up, no supports"),
         P("saucer_fork.stl", 1, "PETG", "stands on its round end, brim on. PAUSE at 12.3 mm and drop the solenoid's acorn nut in"),
         P("saucer_bracket.stl", 1, "PETG", "flange on the bed, no supports"),
         P("jig_under_saucer.stl", 1, "PLA", tool=True)],
  hw=[("1039B-12V push-pull solenoid (its own acorn nut is trapped in the fork)", 1),
      ("TCRT5000 IR sensor module (HiLetgo)", 1), ("#6 × 3/4\" pan-head screw", 2),
      ("#6 × 1/2\" pan-head sheet-metal screw", 3), ("M4 × 8 pan-head screw", 2), ("1N5408 diode", 1)]),
 "trough": dict(
  title="Ball trough + release (3-ball, with ball counting)",
  parts=[P("ball_release_cap.stl", 1, "PETG", "flat bottom down, brim on. PAUSE at 12.3 mm and drop the solenoid's acorn nut in"),
         P("ball_release_bracket.stl", 1, "PETG"),
         P("ball_release_sleeve.stl", 1, "PETG", "top face on the bed, no supports"),
         P("apron_right.stl", 1, "PETG or PLA", "P1S-size bed (189 mm long). Carries the return rail end, the release hood and the 3 trough sensor windows"),
         P("jig_under_trough.stl", 1, "PLA", tool=True)],
  hw=[("1039B-12V push-pull solenoid", 1), ("TCRT5000 IR sensor module (3 in the trough + 1 under the shooter lane)", 4),
      ("#6 × 1/2\" pan-head sheet-metal screw", 2), ("M4 × 8 pan-head screw", 2), ("1N5408 diode", 1)]),
 "spinner": dict(
  title="Spinner with hall-sensor counter",
  parts=[P("spinner_flag.stl", 1, "PETG", "stands on its end, supports OFF, brim on. PAUSE ~32.4 mm: magnet + ballast rod go in"),
         P("spinner_wall_left.stl", 1, "PETG or PLA"), P("spinner_wall_right.stl", 1, "PETG or PLA"),
         P("jig_spinner.stl", 1, "PLA", tool=True)],
  hw=[("693ZZ bearing (3 × 8 × 4)", 2), ("6 × 3 mm neodymium magnet", 1), ("15 mm piece of 8 mm steel rod (ballast)", 1),
      ("A3144 hall sensor", 1), ("10 kΩ resistor (pull-up)", 1), ("M3 heat-set insert", 4), ("M3 × 25 screw + M3 washer", 4),
      ("M3 × 60 countersunk screw (axle)", 1), ("M3 nylon lock nut", 1)]),
 "targets": dict(
  title="Standup targets (pair, leaf switch)",
  parts=[P("target_housing.stl", 1, "PLA or PETG", "base on the bed, no supports"),
         P("target_face_C.stl", 1, "PLA", "upside down as exported, no supports"),
         P("target_face_Y.stl", 1, "PLA", "upside down as exported, no supports"),
         P("target_clamp.stl", 2, "PLA"), P("target_sleeve.stl", 2, "PLA", "flange on the bed")],
  hw=[("Pinball leaf switch, normally open (Marco Specialties PFLD-SWITCH)", 2), ("Compression spring 0.4 × 5 × 15 mm", 2),
      ("#4 × 1/2\" brass flat-head wood screw", 4), ("M3 heat-set insert", 2), ("M3 × 16 screw", 2),
      ("#6 × 3/4\" pan-head screw", 4)]),
 "disc": dict(
  title="Motorised spinning disc (N20)",
  parts=[P("disc_cardinal.stl", 1, "PETG/PLA cardinal", "multicolour: import disc_cardinal + disc_gold as ONE object with 2 parts, face down"),
         P("disc_gold.stl", 1, "PETG/PLA gold", "second part of the disc"),
         P("disc_motor_mount.stl", 1, "PETG", "lip face down, no supports"),
         P("disc_motor_strap.stl", 1, "PETG", "flat face down"),
         P("jig_under_disc.stl", 1, "PLA", tool=True)],
  hw=[("N20 geared motor, 12 V, ~200 rpm (3 mm D shaft)", 1), ("#6 × 1/2\" pan-head sheet-metal screw", 2),
      ("M3 heat-set insert", 2), ("M3 × 8 screw", 2), ("1N5408 diode", 1)]),
 "plunger": dict(
  title="Ball shooter (spring plunger)",
  parts=[P("plunger_housing.stl", 1, "PETG", "plate down, no supports"), P("plunger_sleeve.stl", 1, "PETG"),
         P("plunger_collar.stl", 1, "PETG"), P("plunger_knob.stl", 1, "PETG"),
         P("plunger_spring_spacer.stl", 2, "PETG", "1 needed, the 2nd is for a stronger shot"),
         P("jig_plunger_housing.stl", 1, "PLA", tool=True)],
  hw=[("8 mm steel rod, cut to 147 mm", 1), ("Compression spring 14 mm OD × 1 mm wire × 50 mm (uxcell)", 1),
      ("AS568-202 O-ring (1/4\" ID × 1/2\" OD), the bumper", 1), ("M3 heat-set insert", 2), ("M3 × 6 set screw", 2),
      ("#6 × 3/4\" pan-head screw", 4)]),
 "lights": dict(
  title="Playfield insert lights + IR rollover cups",
  parts=[P("inserts/insert_%s_white.stl" % n, 1, "white PETG", "multicolour: white body + the matching _cardinal part as ONE object, face down")
         for n in ("C", "I", "S", "U", "Y", "ramp", "saucer", "shoot_again", "spinner")]
       + [P("inserts/insert_%s_cardinal.stl" % n, 1, "cardinal PETG", "second part of the insert above") for n in ("C", "I", "S", "U", "Y", "ramp", "saucer", "shoot_again", "spinner")]
       + [P("insert_led_holder.stl", 8, "any (white reflects best)", "flat face down"),
          P("insert_led_holder_saucer.stl", 1, "any", "saucer light only"),
          P("ir_cup.stl", 4, "black PETG")],
  hw=[("WS2812B LED strip, 5 V, 60/m (one piece per insert)", 9), ("#4 × 1/2\" brass flat-head wood screw", 18),
      ("TCRT5000 IR sensor module (lanes I, S, U)", 3)]),
 "walls": dict(
  title="Walls, posts, lanes and aprons",
  parts=[P("post.stl", 9, "PETG"), P("inlane_left.stl", 1, "PLA/PETG"), P("inlane_right.stl", 1, "PLA/PETG"),
         P("outlane_deflector.stl", 1, "PLA/PETG"), P("toplane_guide.stl", 4, "PLA/PETG"),
         P("arc_left.stl", 1, "PLA/PETG"), P("arc_right_1.stl", 1, "PLA/PETG"), P("arc_right_2.stl", 1, "PLA/PETG"),
         P("lane_wall_1.stl", 1, "PETG"), P("lane_wall_2.stl", 1, "PETG"), P("lane_wall_3.stl", 1, "PETG", "P1S-size bed"),
         P("lane_gate_flap.stl", 1, "PETG"), P("apron_left.stl", 1, "PLA/PETG", "P1S-size bed")],
  hw=[("M3 heat-set insert", 9 + 28), ("M3 × 25 screw + M3 washer", 9 + 27), ("AS568-202 O-ring (post rubbers)", 7),
      ("#4 × 1-1/4\" pan-head wood screw", 11), ("#6 × 1-1/2\" flat-head wood screw", 2), ("M3 × 30 pan-head screw (gate axle)", 1)]),
 "ramp": dict(
  title="U-turn ramp",
  parts=[P("ramp_1.stl", 1, "PETG or PLA", "P1S, tree supports under the floor"), P("ramp_2.stl", 1, "PETG or PLA", "P1S, tree supports"),
         P("ramp_3.stl", 1, "PETG or PLA", "P1S, tree supports"), P("ramp_4.stl", 1, "PETG or PLA", "P1S, tree supports; no support inside the sensor pocket"),
         P("ramp_underblock.stl", 1, "PETG or PLA", "flat, no supports")],
  hw=[("M3 heat-set insert", 4), ("M3 × 25 screw + M3 washer", 2), ("M3 × 50 screw", 2),
      ("TCRT5000 IR sensor module (ramp made)", 1)]),
 "electronics": dict(
  title="Electronics mounts (driver rack, brain plate, power hub, Wago trays)",
  parts=[P("driver_rack.stl", 1, "PLA or PETG", "flat, no supports"), P("brain_plate.stl", 1, "PLA or PETG", "flat, no supports"),
         P("power_hub.stl", 1, "black PETG", "plate down"), P("psu_plate.stl", 1, "PETG", "flat"),
         P("hub_tray_AA.stl", 1, "black PETG"), P("hub_tray_AG.stl", 1, "black PETG"), P("hub_tray_GG.stl", 1, "black PETG"),
         P("hub_tray_PN.stl", 3, "black PETG"), P("hub_tray_VK.stl", 1, "black PETG"),
         P("hct245_cradle.stl", 1, "black PETG", "base down"), P("plug_bracket.stl", 2, "black PETG", "front face down"),
         P("vent_grille.stl", 2, "black PETG", "flange down"), P("wire_tie_mount.stl", 20, "black PETG", "optional: stick-on zip-tie mounts work too"),
         P("template_inlet.stl", 1, "PLA", "cut-out template for the IEC inlet", tool=True)],
  hw=[]),
 "cabinet": dict(
  title="Cabinet trim, backbox front and levelling-foot jig",
  parts=[P("corner_front.stl", 2, "gold PETG", "4 walls, 30% infill"), P("corner_back.stl", 4, "gold PETG"),
         P("side_rail.stl", 8, "gold PETG", "printed upside down (the 3MF is already flipped)", flip=True),
         P("backbox_panel_left.stl", 1, "black PETG", "face down, no supports"), P("backbox_panel_right.stl", 1, "black PETG", "face down"),
         P("backbox_panel_joiner.stl", 2, "black PETG"), P("jig_foot.stl", 1, "PLA", tool=True)],
  hw=[("#4 × 1/2\" brass flat-head wood screw (trim)", 52), ("#6 × 1/2\" pan-head sheet-metal screw (backbox panel)", 16),
      ("2\" butt hinge (backbox)", 2), ("2\" barrel bolt (locks the backbox upright)", 2),
      ("Levelling foot, 1/4\"-20 swivel", 4), ("1/4\"-20 tee nut", 4)]),
 "jigs": dict(
  title="Leapfrog playfield drill jigs",
  parts=[P("jig_top_%s%d.stl" % (c, r), 1, "PLA", "P1S. 0.3 layers, 5 walls, 30% gyroid, X-Y hole compensation 0.2, scale 100.3%", tool=True)
         for r in range(1, 6) for c in ("L", "R")]
       + [P("jig_under_lanes.stl", 1, "PLA", tool=True)],
  hw=[]),
}

# Pop bumpers: not released yet (switch redesign). Listed so the hero listing can say what is missing.
HELD_BACK = ["pop_body", "pop_collar", "pop_skirt", "pop_ring", "pop_yoke", "pop_bracket", "pop_contact_top",
             "pop_contact_base", "jig_pop", "jig_under_pop"]

# ---------------------------------------------------------------- machine-level hardware (not tied to one module)
ELECTRONICS = [
 ("ESP32 DevKitC (ESP32-WROOM-32, 38 pin) + matching 38-pin screw-terminal breakout", 1),
 ("XY-MOS D4184 MOSFET driver board (9 coils + the disc motor)", 10),
 ("MCP23017 I/O expander board (Waveshare)", 1),
 ("SN74HCT245N level shifter (DIP-20)", 1),
 ("AMS1117-3.3 regulator board (powers the IR sensors)", 1),
 ("24 V → 5 V 5 A buck converter (TOBSUN)", 1),
 ("Mean Well LRS-350-24 power supply (24 V 14.6 A)", 1),
 ("IEC C14 inlet with switch + 5×20 mm fuse holder", 1),
 ("5×20 mm T8A 250 V slow-blow fuse (for the inlet)", 1),
 ("Inline blade fuse holder + 7.5 A blade fuse (24 V line)", 1),
 ("4700 µF 35 V electrolytic capacitor", 1),
 ("0.1 µF ceramic capacitor", 1),
 ("10 kΩ resistor (start button + spinner pull-ups)", 2),
 ("330 Ω resistor (LED data)", 1),
 ("1 kΩ resistor (DFPlayer RX)", 2),
 ("MAX7219 8-digit 7-segment display module", 1),
 ("DFPlayer Mini MP3 module", 2),
 ("microSD card, 32 GB or smaller (FAT32)", 2),
 ("Speaker, 4 Ω 3 W, 28 × 31 mm (two in series per DFPlayer)", 4),
 ("Arcade button with microswitch (2 flipper + 1 start)", 3),
 ("10-pin 5.08 mm pluggable through-panel terminal block, pair", 4),
 ("Wago 221-415 lever nut (5-way): power hub 3, 5 V cluster 3, playfield trays 14", 20),
 ("Wago 221-413 lever nut (3-way): a pair at each coil and the motor, + the flipper feed split", 21),
 ("Wago 221-412 lever nut (2-way): supply splice + backbox speaker/display joints", 12),
 ("IEC power cord (C13)", 1),
]
WIRE = [  # filled in by build_release.py from the wire count
]
CABINET = [
 ("4 × 4 ft half sheet of 3/4\" (23/32\") birch plywood", 1),
 ("1×2 pine, 8 ft (ripped into the playfield + glass rails) and 4 ft (lockdown bar)", 1),
 ("2×2, 3 ft (four 3\" corner blocks)", 1),
 ("1-1/4\" coarse-thread pocket screws, wood glue, filler, primer, paint", 1),
 ("1/8\" clear acrylic, 15-15/16 × 30-11/16\" (not fitted yet)", 1),
]
FLOOR_HW = [  # screws for the floor electronics + cabinet extras
 ("#6 × 1/2\" pan-head sheet-metal screw (driver rack 4, brain plate 4, power hub 4, buck converter 2, supply plate 4, plug brackets 4)", 22),
 ("M2 × 8 self-tapping screw (MOSFET boards on the rack)", 20),
 ("M3 heat-set insert + M3 × 6 screw (ESP32 breakout on the brain plate)", 4),
 ("M4 × 8 screw (supply onto its plate)", 4),
 ("M2 × 16 screw + nut (plug halves into the plug brackets)", 8),
 ("#4 × 1/2\" pan-head screw (hub trays)", 21),
 ("#4 × 1/2\" flat-head screw (vent grilles)", 4),
 ("M3 × 25 screw + M3 nylon lock nut (IEC inlet)", 2),
]
TOOLS = [
 "Soldering iron (also presses the heat-set inserts) + solder + heat shrink",
 "Drill, 3/32\", 1/16\", 9/64\", 3/16\", 5/16\", 3/8\", 7/16\", 1/2\" bits",
 "Forstner bits 5/8\", 3/4\", 1\"; hole saws 1-3/8\" and 2-1/2\"",
 "#6 self-centering (Vix) bit",
 "Multimeter with continuity beep",
 "Hot glue gun, CA glue",
 "Jigsaw (sling slots, inlet cut-out), saw for the plywood (a track saw or table saw makes it easy)",
 "Pocket-hole jig",
]
