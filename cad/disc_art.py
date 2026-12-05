"""Spinning disc as a multicolour print: cardinal disc with gold spiral arms through the top 1.2 mm (AMS), like the
light inserts. Replaces the "art glued on top" plan (2026-11-16).

    python cad/disc_art.py   -> stl/disc_cardinal.stl + stl/disc_gold.stl  (+ artifacts/decals/inserts/disc_art.svg)

Starts from stl/disc.stl (cad/small_parts.py make_disc, already in print orientation: visible top face on the plate),
so the shape, hub and D-bore stay exactly as designed. The art is mirrored because it prints face down.
In Bambu Studio: import both files together -> one object with multiple parts -> gold part = gold PETG/PLA.
"""
import os, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R, SKIN = 31.25, 1.2
ARMS = 3
TWIST = 8.0          # degrees of turn per mm of radius: ~240 deg from the hub to the rim
# The disc spins COUNTER-CLOCKWISE seen from above, like a real (northern hemisphere) cyclone, and the arms trail behind
# the spin: going outward each arm turns CLOCKWISE (angle decreases with radius). The motor's direction is set by which
# way its two leads are wired (one MOSFET, no reverse in code): check it before soldering (build-guide, spinning disc).
R0, R1 = 3.0, R + 1  # arms start near the hub and run off the edge (clipped to the disc)

def spiral(mirror=False):
    arms = []
    for k in range(ARMS):
        left, right = [], []
        for i in range(81):
            r = R0 + (R1 - R0) * i / 80
            w = 14 + 34 * (r - R0) / (R1 - R0)          # arm width grows from 14 to 48 degrees
            a = k * 360 / ARMS - TWIST * r
            left.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
            right.append((r * math.cos(math.radians(a - w)), r * math.sin(math.radians(a - w))))
        arms.append(Polygon(left + right[::-1]).buffer(0))
    eye = Point(0, 0).buffer(4.5, 64)                    # gold eye in the middle
    art = unary_union(arms + [eye]).intersection(Point(0, 0).buffer(R - 0.6, 128))   # 0.6 mm cardinal rim
    if mirror: art = affinity.scale(art, -1, 1, origin=(0, 0))
    return art

def main():
    disc = trimesh.load(os.path.join(ROOT, "stl", "disc.stl"))
    art = spiral(mirror=True)
    parts = list(art.geoms) if art.geom_type == "MultiPolygon" else [art]
    gold = trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, SKIN) for p in parts])
    gold = gold.intersection(disc, engine="manifold")
    card = disc.difference(gold, engine="manifold")
    card.export(os.path.join(ROOT, "stl", "disc_cardinal.stl")); gold.export(os.path.join(ROOT, "stl", "disc_gold.stl"))
    print("cardinal", card.is_watertight, "gold", gold.is_watertight, "gold area %.0f mm2" % art.area)
    # preview (as seen from above, not mirrored)
    a2 = spiral(False)
    def path(p):
        out = ""
        for poly in (p.geoms if p.geom_type == "MultiPolygon" else [p]):
            for ring in [poly.exterior, *poly.interiors]:
                out += "M" + "L".join("%.2f %.2f" % (x, -y) for x, y in ring.coords) + "Z"
        return out
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-31.25 -31.25 62.5 62.5" width="625" height="625">'
           '<circle r="31.25" fill="#a71930"/><path fill="#f1be48" fill-rule="evenodd" d="%s"/></svg>' % path(a2))
    open(os.path.join(ROOT, "artifacts", "decals", "inserts", "disc_art.svg"), "w").write(svg)

if __name__ == "__main__":
    main()
