"""Holder for one WS2812B strip piece under a light insert (2026-11-16).

    python cad/insert_led_holder.py   -> stl/insert_led_holder.stl (print 8) + stl/insert_led_holder_saucer.stl (print 1,
    saucer light only: back edge trimmed, it faces the saucer cup). Any colour; white reflects best.

The LED is a piece cut from the 60/m WS2812B strip (SEZO, 10 mm wide, 16.67 mm per LED, cut at the copper pads).
A strip piece can't go up into the insert's 14 mm bore (it's 16.7 long), so it sits right at the bottom of the bore:
the holder's pocket holds it with the LED facing up and its top level with the holder's top face, and two tabs reach
2.5 mm up into the bore to centre the LED on the insert. Two #4 x 1/2" flat-head screws hold it to the underside;
drill their 3/32" pilots THROUGH the holder's holes while its tabs sit in the bore (the holder is its own jig).

Frame: z = 0 is the holder's top face, which sits against the playfield underside; +z goes up into the insert.
Print orientation: as exported (flat face on the plate, tabs up). No supports.
Fit rules: +0.8 on drop-in pockets (feedback-fit-clearance), tabs 0.8 under the 14 mm bore.
Clearance checked 2026-11-16 against every under-board part in the machine model: only the saucer light has a
neighbour (the saucer cup flange, 14.7 mm away toward the cup); the 36 x 20 plate clears it.
"""
import os
import trimesh
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRIP_W, STRIP_L, STRIP_T = 10.0, 16.67, 2.2      # piece incl. LED + adhesive tape
POCKET_W, POCKET_L = STRIP_W + 0.8, STRIP_L + 0.8
PLATE_X, PLATE_Y, PLATE_T = 36.0, 20.0, 3.6
BORE = 14.0
TAB_R0, TAB_R1, TAB_H = 5.75, BORE / 2 - 0.4, 2.5  # tab ring band, 0.4 under the bore radius each side
WIRE_W = 6.0                                       # wire channels from the pads out to both plate ends
SCREWS = [(13.0, 6.5), (-13.0, -6.5)]               # #4 x 1/2" flat heads; 12.6+ mm from the insert centre = in wood
PILOT, HEAD_D, HEAD_DEPTH = 3.0, 5.8, 1.9          # 3/32" bit passes the 3.0 hole; 82 deg countersink approximated

def prism(poly, z0, z1):
    parts = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]
    m = trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, z1 - z0) for p in parts])
    m.apply_translation((0, 0, z0)); return m

# 2026-11-17 SAUCER VARIANT: under the saucer light insert (338, 438) the saucer cup's flange edge is 10.0-11.0 mm
# behind the insert centre (cup turned -1.6 deg, 6.5 deep under the board), so the 20-wide plate's back edge (10.0)
# touched it, and the tabs' 0.4 rattle pushes it further in. The saucer holder's back edge stops at +7.5 (2.1+ mm
# clear) and both screws move to the front (y -6.5). The trimmed edge faces the saucer cup.
VARIANTS = {"insert_led_holder": (PLATE_Y / 2, SCREWS),
            "insert_led_holder_saucer": (7.5, [(13.0, -6.5), (-13.0, -6.5)])}

def build(back_y, screws):
    plate = prism(box(-PLATE_X / 2, -PLATE_Y / 2, PLATE_X / 2, back_y), -PLATE_T, 0)
    pocket = prism(box(-POCKET_L / 2, -POCKET_W / 2, POCKET_L / 2, POCKET_W / 2), -STRIP_T, 0.01)
    wires = prism(box(-PLATE_X / 2 - 1, -WIRE_W / 2, PLATE_X / 2 + 1, WIRE_W / 2), -STRIP_T, 0.01)
    ring = Point(0, 0).buffer(TAB_R1, 96).difference(Point(0, 0).buffer(TAB_R0, 96))
    tabs = ring.intersection(unary_union([box(-3.4, POCKET_W / 2 + 0.3, 3.4, 10), box(-3.4, -10, 3.4, -POCKET_W / 2 - 0.3)]))
    body = trimesh.boolean.union([plate, prism(tabs, -0.01, TAB_H)], engine="manifold")
    body = body.difference(trimesh.boolean.union([pocket, wires], engine="manifold"), engine="manifold")
    for x, y in screws:
        hole = trimesh.creation.cylinder(radius=PILOT / 2, height=PLATE_T + 2, sections=48); hole.apply_translation((x, y, -PLATE_T / 2))
        cs = trimesh.creation.cone(radius=HEAD_D / 2, height=HEAD_D / 2 / 0.869, sections=48)   # 82 deg, wide end at the screw-head face, point up into the plate
        cs.apply_translation((x, y, -PLATE_T - 0.01))
        body = body.difference(trimesh.boolean.union([hole, cs], engine="manifold"), engine="manifold")
    body.apply_translation((0, 0, PLATE_T))          # print frame: bottom face on the plate at z = 0
    return body

def main():
    for name, (back_y, screws) in VARIANTS.items():
        body = build(back_y, screws)
        out = os.path.join(ROOT, "stl", name + ".stl"); body.export(out)
        print(out, [round(v, 2) for v in body.extents], body.bounds.round(2).tolist(), "watertight", body.is_watertight)

if __name__ == "__main__":
    main()
