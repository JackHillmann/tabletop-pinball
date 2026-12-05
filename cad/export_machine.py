# Export every part of the machine for the full-machine 3D colour planner (artifacts/machine).
# Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\export_machine.py", encoding="utf-8").read())
#
# Each part is exported ONCE, in the frame its CAD script builds it in (playfield mm for most, a local frame for parts
# that repeat or sit off the playfield). artifacts/machine/build_machine.py then places every copy from
# layout/layout_locked.json and packs the page. Low mesh quality keeps the page small.
#   world   : playfield mm, origin = bottom-left corner of the playfield top, x across, y up the table, z up
#   flipper : flipper_v2 frame (left flipper, pivot at origin, bat at rest along +x, playfield top z = 0)
#   pop     : bumper centre at origin;  saucer: saucer centre at origin;  ir_cup: cup centre, slot along +x
#   target  : face centre x = 0, face toward +x;  spinner flag: axle along x at the origin's x/y;  disc/insert/post: centre
#   plunger : front-panel hole centre, z out of the panel's outer face (panel = z -19..0)
#   trim    : cabinet_trim.py's own frames (corner: inner faces on x = 0 / y = 0; side rail along x, z = 0 at the side top)
import os, json, math
OUTDIR = r"C:\source\pinball\artifacts\machine\parts"
os.makedirs(OUTDIR, exist_ok=True)
for f in os.listdir(OUTDIR):
    if f.endswith(".stl"): os.remove(os.path.join(OUTDIR, f))
import shutil
for f in ("flipper_bat", "flipper_bushing"):                 # already in machine pose: copy as is
    shutil.copy(os.path.join(r"C:\source\pinball\stl", f + ".stl"), OUTDIR)

def load(script):
    src = open(r"C:\source\pinball\cad\%s.py" % script, encoding="utf-8").read()
    src = src[:src.rindex("build()")]                 # define everything, don't run the print build
    exec(src, globals())

_app = adsk.core.Application.get()
_doc = _app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
_des = adsk.fusion.Design.cast(_app.activeProduct)
_des.designType = adsk.fusion.DesignTypes.DirectDesignType
_done = []
def dump(name, body):
    occ = _des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(adsk.fusion.TemporaryBRepManager.get().copy(body))
    o = _des.exportManager.createSTLExportOptions(tmp, os.path.join(OUTDIR, name + ".stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementLow
    _des.exportManager.execute(o); occ.deleteMe(); _done.append(name)

# ---------------- flippers (flipper_v2 frame, left) ----------------
load("flipper_v2")
dump("flipper_crank_v2", make_crank())
dump("flipper_link", make_link())
A_EDGE_TO_BOARD = False
dump("solenoid_bracket_left", make_bracket()[0]); dump("hw_flip_sol_left", make_solenoid_ref())
A_EDGE_TO_BOARD = True                                    # mirrored in x by the page -> the right flipper
dump("solenoid_bracket_right_src", make_bracket()[0]); dump("hw_flip_sol_right_src", make_solenoid_ref())
A_EDGE_TO_BOARD = False

# ---------------- everything built on pf_common ----------------
load("pop_bumper")
dump("pop_body", make_body()); dump("pop_skirt", make_skirt()); dump("pop_ring", make_ring()); dump("pop_yoke", make_yoke())
dump("pop_bracket", make_bracket()); dump("pop_collar", make_collar())
dump("pop_contact_top", make_contact_top()); dump("pop_contact_base", make_contact_base()); dump("hw_pop_sol", xf(sol_model(), S2B))
rods = rods_with_nuts()                      # 3 nuts per rod: under the ring, above + below the yoke
dump("hw_pop_rods", rods)

load("slingshot")
for side in ("left", "right"):
    T_, B_, C_, d_, n_, L_ = frame(side)
    dump("sling_body_" + side, make_body(side)); dump("sling_cover_" + side, make_cover(side))
    dump("sling_slider_" + side, make_slider(side)); dump("sling_bracket_" + side, make_bracket(side))
    m, _ = sol_matrix(side); dump("hw_sling_sol_" + side, xf(sol_model(), m))
    band = band_model(side)                      # rubber ring round all three posts
    dump("hw_sling_switch_" + side, switch_model(side))          # the 2 leaf switches (2026-10-29)
    T_, B_, C_, d_, n_, L_ = frame(side)
    for i_, s_sw in enumerate(leaf_s(L_)):                    # one solid each (printed part x4)
        dump("sling_leaf_mount_%s_%d" % (side, i_), xf(mount_local(), mount_matrix(side, s_sw)))
    dump("hw_sling_band_" + side, band)

load("saucer")
dump("saucer_cup", make_cup()); dump("saucer_fork", make_kfork())          # direct kicker (2026-10-29)
dump("saucer_bracket", make_kbracket()); dump("hw_saucer_ir", make_ir_board()); dump("hw_saucer_sol", xf(sol_model(), s2c()))   # 2026-12-03 turned kick: s2c = solenoid -> cup frame

load("small_parts")
dump("ball_release_cap", make_release_cap()); dump("ball_release_bracket", make_release_bracket()); dump("ball_release_sleeve", make_release_sleeve())
m, _ = release_matrix(); dump("hw_release_sol", xf(sol_model(), m))
dump("ir_cup", make_ir_cup())
dump("target_standup", make_target()); dump("spinner_flag", make_spinner_flag())
dump("spinner_wall_left", make_spinner_wall("left")); dump("spinner_wall_right", make_spinner_wall("right"))
dump("disc", make_disc()); dump("disc_motor_mount", make_disc_mount())
dump("insert", make_insert()); dump("post", make_post())
dump("hw_post_ring", ring(13.0, 8.4, 9.2, 11.8))

load("walls")
G = LAY["inlane_outlane_guides"]
out = {}
for side in ("left", "right"):
    (a, b), (b2, c) = G[side]
    out["inlane_" + side] = u(seg(a, b, dead=inlane_dead(a, b)), seg(b2, c))     # same calls as walls.py build() (fixed 2026-11-08)
out["outlane_deflector"] = deflector()
x0 = LAY["top_lanes"]["guides_x"][0]; y0, y1 = LAY["top_lanes"]["guides_y"]
out["toplane_guide"] = seg((x0, y0), (x0, y1), wt=GUIDE_T, centred_m3=True)
cut(out["toplane_guide"], zcyl(3.4, -1, GUIDE_H + 1, x0, LAY["ramp"]["legs_on_guides"][0][1]))
ta = LAY["top_arcs"]
out["arc_left"] = arc_wall(ta["left"]["c"], ta["left"]["r"], 180, 90)
out["arc_right_1"] = arc_wall(ta["right"]["c"], ta["right"]["r"], 90, 45, cap_ends=(True, False))
out["arc_right_2"] = arc_wall(ta["right"]["c"], ta["right"]["r"], 45, 0, cap_ends=(False, True))
W_, H_ = LAY["playfield"]["w"], LAY["playfield"]["h"]
for n_ in out:
    cut(out[n_], rect(-50, 0, -50, H_ + 50, -5, 60), rect(W_, W_ + 50, -50, H_ + 50, -5, 60), rect(-50, W_ + 50, H_, H_ + 50, -5, 60))
    dump(n_, out[n_])

load("lane_parts")
for i in range(3): dump("lane_wall_%d" % (i + 1), make_lane_wall(i))
dump("lane_gate_flap", place_flap(make_flap()))
dump("apron_left", make_apron(0, 189)); dump("apron_right", make_apron(189, 378))

load("ramp")
for k, b in enumerate(make_pieces()): dump("ramp_%d" % (k + 1), b)

load("plunger")
dump("plunger_sleeve", move(make_sleeve(), 0, 0, -PANEL_T))
dump("plunger_housing", make_housing())
dump("plunger_collar", make_collar())                         # at rest against the panel (2026-10-23)
rod_out = PLATE_T + TUBE_L + CAP_T + PULL + 3
dump("plunger_knob", move(make_knob(), 0, 0, rod_out))
rod_len = TIP_INSIDE + PANEL_T + rod_out + KNOB_BORE
dump("hw_plunger_rod", zcyl(ROD, -PANEL_T - TIP_INSIDE, -PANEL_T - TIP_INSIDE + rod_len))

load("cabinet_trim")
dump("corner_front", corner(FRONT_H - RAIL_OUT - 1)); dump("corner_back", corner((BACK_H - RAIL_OUT - CORNER_GAP) / 2 - 0.5))
dump("side_rail", side_rail((SIDE_LEN - LOCKDOWN_W) / RAIL_SEGS))

_doc.close(False)
print(len(_done), "parts ->", OUTDIR)
print(json.dumps({"pop_ring_rest": RING_REST if "RING_REST" in globals() else None}))
