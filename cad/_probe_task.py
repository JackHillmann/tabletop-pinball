import geom_rules as GR
a, b, rr, rn = GR.rail_frame(LAY); off = GR.insert_off(GR.RAIL_T)
for x in range(35, 196, 5):
    p = (x - rn[0] * off, GR.rail_y(LAY, x) - rn[1] * off)
    h = hits(to_cab(zcyl(6.0, UNDER - 32, UNDER - 0.05, *p)))
    top = hits(to_cab(zcyl(9.0, 0.05, 20, *p)), skip=("cabinet", "sweep"))
    print(x, [round(v, 1) for v in p], "under:", h or "-", " top:", [n for n, v in top])
