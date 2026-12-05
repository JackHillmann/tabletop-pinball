"""Writes stl/flipper_bracket_shim.stl without Fusion (same part as cad/bracket_shim.py).
The shim goes between the flipper solenoid bracket's flange and the board: flipper_v2.py assumes 19.05 mm (3/4")
ply, but the birch is 23/32" (18.26 mm). Plate split into 3 cells, one screw hole each; every cell's outer boundary
uses the same sample points on shared edges so the mesh is watertight."""
import math, struct, os, sys

T = 0.8                                   # 19.05 - 18.26
W = 20.0                                  # wall top (6) + flange (14): both touch the board
HY = 13.0                                 # hole line, from the wall-side edge (flange centre)
L = 55.6                                  # flange length (-8 .. 47.6 in bracket coords)
HOLES = [4.7, 25.3, 48.4]                 # wood-screw spots (-3.3, 17.3, 40.4) + 8
R = 1.9                                   # #6 clearance (3.8 mm)
CUTS = [0.0, 15.0, 36.0, L]
STEP = 0.35

def samples(a, b):
    n = max(1, math.ceil(abs(b - a) / STEP))
    return [a + (b - a) * i / n for i in range(n)]   # excludes b

tris = []
def tri(a, b, c): tris.append((a, b, c))

for k, hx in enumerate(HOLES):
    x0, x1 = CUTS[k], CUTS[k + 1]
    # boundary counter-clockwise: bottom (x0->x1), right (y 0->W), top (x1->x0), left (W->0)
    B = [(x, 0.0) for x in samples(x0, x1)] + [(x1, y) for y in samples(0, W)] + \
        [(x, W) for x in samples(x1, x0)] + [(x0, y) for y in samples(W, 0)]
    C = []
    for (bx, by) in B:
        a = math.atan2(by - HY, bx - hx)
        C.append((hx + R * math.cos(a), HY + R * math.sin(a)))
    n = len(B)
    for i in range(n):
        j = (i + 1) % n
        b0, b1, c0, c1 = B[i], B[j], C[i], C[j]
        # top (z=T, normal up, CCW seen from above), bottom reversed
        tri((*b0, T), (*b1, T), (*c1, T)); tri((*b0, T), (*c1, T), (*c0, T))
        tri((*b0, 0), (*c1, 0), (*b1, 0)); tri((*b0, 0), (*c0, 0), (*c1, 0))
        # hole wall (faces the hole centre)
        tri((*c0, 0), (*c1, T), (*c1, 0)); tri((*c0, 0), (*c0, T), (*c1, T))
        # outer wall only where this boundary edge is on the plate's outside
        shared = (b0[0] == b1[0]) and ((b0[0] == x0 and x0 != 0) or (b0[0] == x1 and x1 != L))
        if not shared:
            tri((*b0, 0), (*b1, 0), (*b1, T)); tri((*b0, 0), (*b1, T), (*b0, T))

def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
    n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); m = math.sqrt(sum(x*x for x in n)) or 1
    return tuple(x / m for x in n)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'stl', 'flipper_bracket_shim.stl')
with open(out, 'wb') as f:
    f.write(b'flipper_bracket_shim'.ljust(80, b' ')); f.write(struct.pack('<I', len(tris)))
    for t in tris:
        f.write(struct.pack('<3f', *normal(*t)))
        for p in t: f.write(struct.pack('<3f', *p))
        f.write(b'\0\0')
# watertight check: every edge used exactly twice, in opposite directions
from collections import Counter
key = lambda p: tuple(round(x, 5) for x in p)
E = Counter()
for a, b, c in tris:
    for p, q in ((a, b), (b, c), (c, a)): E[(key(p), key(q))] += 1
bad = sum(1 for (p, q), n in E.items() if n != 1 or E.get((q, p), 0) != 1)
print(len(tris), 'triangles, bad edges:', bad, '->', os.path.abspath(out))
