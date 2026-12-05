# Export assembled-position STLs for the 3D assembly guide (artifacts/assembly_guide).
# Run inside Fusion 360:  exec(open(r"C:\source\pinball\cad\export_assembly.py").read())
# Unlike the print STLs (which are laid out for the bed), these keep every part where it sits in the machine, so the
# guide can show them together. Medium mesh quality keeps the page small.
import os
OUTDIR = r"C:\source\pinball\artifacts\assembly_guide\asm"
os.makedirs(OUTDIR, exist_ok=True)

def load(script):
    src = open(r"C:\source\pinball\cad\%s.py" % script, encoding="utf-8").read()
    src = src[:src.rindex("build()")]                 # define everything, don't run the print build
    g = globals(); exec(src, g)

def dump(des, body, name):
    occ = des.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    tmp = occ.component.bRepBodies.add(tbm.copy(body))
    o = des.exportManager.createSTLExportOptions(tmp, os.path.join(OUTDIR, name + ".stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementLow
    des.exportManager.execute(o); occ.deleteMe()

# ---- pop bumper (bumper-local frame) ----
load("pop_bumper")
app, des, root = new_doc()
pf = cut(rect(-55, 55, -55, 55, UNDER, 0), zcyl(LIGHT_D, -30, 1), zcyl(STEM_HOLE, -30, 1, 0, STEM_R),
         zcyl(ROD_HOLE_PF, -30, 1, -ROD_R), zcyl(ROD_HOLE_PF, -30, 1, ROD_R),
         zcyl(WOOD4 + 1, -30, 1, -BODY_PILOT_R), zcyl(WOOD4 + 1, -30, 1, BODY_PILOT_R))
parts = {"pop_pf": pf, "pop_body": make_body(), "pop_collar": make_collar(), "pop_skirt": make_skirt(), "pop_ring": make_ring(),
         "pop_yoke": make_yoke(), "pop_bracket": make_bracket(), "pop_sol": xf(sol_model(), S2B),
         "pop_contact_top": make_contact_top(), "pop_contact_base": make_contact_base()}
rods = rods_with_nuts()                      # 3 nuts per rod: under the ring, above + below the yoke
parts["pop_rods"] = rods
# contact hardware: M6 washers, 1/4" ring terminals on top of them (tongue bent down past the plate edge), M3 x 20 screw
parts["pop_washers"] = u(ring(12.0, 6.4, UNDER - 2.0, UNDER - 0.4, 0, STEM_R), ring(12.0, 6.4, UNDER - 5.2, UNDER - 3.6, 0, STEM_R))
def term(z, d):
    t = u(ring(12.4, 6.6, z, z + 0.4, 0, STEM_R), obox((d[0] * 9, STEM_R + d[1] * 9), d, 8, 6, z, z + 0.4))
    return u(t, cyl((d[0] * 15, STEM_R + d[1] * 15, z - 2.5), (d[0] * 26, STEM_R + d[1] * 26, z - 2.5), 4.5),
             obox((d[0] * 13.5, STEM_R + d[1] * 13.5, 0), d, 3, 5, z - 2.5, z + 0.4))
parts["pop_terms"] = u(term(UNDER - 0.4, (0, 1)), term(UNDER - 3.6, (1, 0)))
parts["pop_screw"] = u(zcyl(3.0, BOSS_BOT - 12, BOSS_BOT + 8, 0, STEM_R), zcyl(5.5, BOSS_BOT - 15, BOSS_BOT - 12, 0, STEM_R))
for n, b in parts.items(): dump(des, b, n)
app.activeDocument.close(False)

# ---- left slingshot (world frame) ----
load("slingshot")
app, des, root = new_doc()
T_, B_, C_, d_, n_, L_ = frame("left")
cx, cy = (T_[0] + C_[0]) / 2, (T_[1] + C_[1]) / 2
pf = cut(rect(cx - 90, cx + 90, cy - 110, cy + 110, UNDER, 0), slot_cut("left"))
m, _ = sol_matrix("left")
band = band_model("left")
parts = {"sling_pf": pf, "sling_body": make_body("left"), "sling_cover": make_cover("left"), "sling_slider": make_slider("left"),
         "sling_bracket": make_bracket("left"), "sling_sol": xf(sol_model(), m), "sling_band": band}
parts["sling_switch"] = switch_model("left")
for n, b in parts.items(): dump(des, b, n)
app.activeDocument.close(False)
print("exported to", OUTDIR, sorted(os.listdir(OUTDIR)))
print("sling frame: T", T_, "C", C_, "n", n_, "mid", (cx, cy))
