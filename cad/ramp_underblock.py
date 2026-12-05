# Ramp under-block (2026-12-02). Run with plain Python (numpy + trimesh):  python cad/ramp_underblock.py
#
# Problem (first full game, photo): a ball rolls in under the climbing part of ramp piece 1, rolls down the playfield
# slope underneath it and wedges where the ramp floor's underside comes down to ball height (19.05 mm, about y = 547).
#
# Fix: an 18 mm tall block that sits on the playfield under ramp piece 1, filling the space in front of a 45-degree back
# face. A ball that gets under the ramp from behind hits that face and rolls out of the LEFT side (toward pop B). The
# gap left above the block (13-14 mm at the back) is too small for a ball, and the block's sides close both side openings.
#
# Footprint (layout coordinates, mm): front-left (205,545), front-right (243,545), back-right (243,598), back-left
# (205,560). Right face x = 243: 0.5 mm from the rubber ring on the post at (250,550). A ball resting against that face
# has its centre at x = 252.5, right of the post's centre, so it rolls off the post to the right instead of jamming.
#
# FITTING: the ramp floor slopes up toward the back (~0.29 mm per mm). Slide the block in under the ramp from the pop side,
# a little behind its spot, then push it toward the front of the machine until its front top edge stops against the ramp
# floor (about y 543-545), with its right side against the post's rubber ring. Gravity holds it there and a ball hitting
# its back face pushes it tighter. A few dots of CA or epoxy underneath stop it sliding sideways.
#
# Checked against the placed meshes (artifacts/machine/parts): ramp_1 underside by ray cast 18.4-18.6 at y 545 (the stop),
# 30-34 at the back; nothing else in the footprint (no inserts, IR spots, bosses); spinner_wall_left starts at x 247.
import numpy as np, trimesh, os
from shapely.geometry import Polygon

H = 18.0
FOOT = [(205, 545), (243, 545), (243, 598), (205, 560)]
here = os.path.dirname(os.path.abspath(__file__))

poly = Polygon(FOOT)
blk = trimesh.creation.extrude_polygon(poly, H)
# print-friendly: printed as placed (flat on the bed), no supports. Keep layout position in the machine copy.
blk.export(os.path.join(here, "..", "artifacts", "machine", "parts", "ramp_underblock.stl"))
b = blk.copy(); b.apply_translation(-np.array([b.bounds[0][0], b.bounds[0][1], 0]))
b.export(os.path.join(here, "..", "stl", "ramp_underblock.stl"))
print("ramp_underblock:", b.extents.round(1), "watertight", b.is_watertight)
