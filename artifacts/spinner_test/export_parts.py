# Run in Fusion: exec(open(r"C:\source\pinball\artifacts\spinner_test\export_parts.py").read())
# Exports the spinner bench parts in the PLAYFIELD frame (assembled) for the 3D guide, and prints the numbers it uses.
src = open(r"C:\source\pinball\cad\small_parts.py", encoding="utf-8").read()
exec(src[:src.rindex("build()")])
app, des, root = new_doc()
STL_DIR = r"C:\source\pinball\artifacts\spinner_test"
xl = spinner_wall_x0(LAY, "left") + SPIN_WALL_T; xr = spinner_wall_x0(LAY, "right")
cx, ay = (xl + xr) / 2, SP["axle_y"]
export(des, make_spinner_wall("left"), "wall_l.stl")
export(des, make_spinner_wall("right"), "wall_r.stl")
export(des, move(make_spinner_flag(), cx, ay, 0), "flag.stl")
jsrc = open(r"C:\source\pinball\cad\mech_jigs.py", encoding="utf-8").read()
exec(jsrc[:jsrc.rindex("build()")])
H = HL.holes(); o = ((SP["lane_walls_x"][0] + SP["lane_walls_x"][1]) / 2, ay)
export(des, move(jig(rel([h for h in H if h["group"] == "spinner"], o), o), o[0], o[1], 0), "jig.stl")
print("cx", cx, "axle_y", ay, "AXLE_Z", AXLE_Z, "MAG_R", MAG_R, "SP_W", SP_W, "xl", xl, "xr", xr,
      "wall_l_x0", spinner_wall_x0(LAY, "left"), "wall_r_x0", xr, "T", SPIN_WALL_T, "lane_y", SP["lane_y"], "jig_o", o)
print("fasteners", [p for p, _ in spinner_fasteners(LAY)], "hall", spinner_hall_wire(LAY), "FLAG_H", FLAG_H)
