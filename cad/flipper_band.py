# Tabletop pinball - printed TPU flipper rubber (replaces the 40/42 mm ID O-rings).
# Plain Python (trimesh). Run: python cad/flipper_band.py  ->  stl/flipper_band.stl
#
# The band follows the bat outline (pivot circle R9, tip circle R4.5, 52 mm apart).
# Its tongue sits in the bat's groove (z 7.9-11.1 above the playfield, 1.5 deep, bottom
# perimeter 137.35 mm measured from stl/flipper_bat.stl). Cross-section = a 3 mm O-ring.
#
# It is printed SMALLER than the groove (every outline pulled in by D) so it stretches
# STRETCH onto the bat and grips it. Pulling a convex loop in by D shortens it by 2*pi*D.
#
# Print: TPU 95A, flat on the plate as it comes out, no supports. Either way up on the bat.
import math, os
import numpy as np
import trimesh

R, r, L = 9.0, 4.5, 52.0          # bat pivot radius, tip radius, pivot-to-tip
GROOVE_BOTTOM_PERIM = 137.35      # measured
STRETCH = 0.06                    # 6 % on the groove bottom
D = STRETCH * GROOVE_BOTTOM_PERIM / (2 * math.pi)   # ~1.31 mm

# Profile in the stretched state: (x = mm outward from the bat's side, z = mm above the playfield).
# Same size as the 3 mm O-ring the bat was designed for: 3 x 3 mm, half in the groove
# (groove z 7.9-11.1, 1.5 deep), 1.5 mm proud, outer face rounded. Flat bottom = prints
# with no overhang (only a 45 deg chamfer on the bottom outer corner).
_arc = [(1.5 * math.cos(t), 9.5 + 1.5 * math.sin(t)) for t in [math.radians(a) for a in (0, 20, 40, 60, 80, 90)]]
PROFILE = [(-1.5, 8.0), (0.9, 8.0), (1.5, 8.6)] + _arc + [(-1.5, 11.0)]

def spine(n_arc=96, n_line=24):
    """Bat side outline pulled in by D: list of (point, outward normal), CCW."""
    Rs, rs = R - D, r - D
    phi = math.acos((R - r) / L)
    pts = []
    def arc(cx, rad, a0, a1, n):
        for k in range(n):
            a = a0 + (a1 - a0) * k / n
            nn = np.array([math.cos(a), math.sin(a)])
            pts.append((np.array([cx, 0.0]) + rad * nn, nn))
    def line(p0, p1, nn, n):
        for k in range(n):
            pts.append((p0 + (p1 - p0) * k / n, nn))
    arc(L, rs, -phi, phi, n_arc // 2)                                    # tip end
    nt = np.array([math.cos(phi), math.sin(phi)])
    line(np.array([L, 0]) + rs * nt, Rs * nt, nt, n_line)               # top side, tip -> pivot
    arc(0.0, Rs, phi, 2 * math.pi - phi, n_arc)                         # pivot end
    nb = np.array([math.cos(phi), -math.sin(phi)])
    line(Rs * nb, np.array([L, 0]) + rs * nb, nb, n_line)               # bottom side, pivot -> tip
    return pts

def build():
    sp = spine()
    k = len(PROFILE)
    verts = []
    for p, nn in sp:
        for x, z in PROFILE:
            q = p + x * nn
            verts.append((q[0], q[1], z))
    n = len(sp)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        for a in range(k):
            b = (a + 1) % k
            faces.append((i * k + a, j * k + a, j * k + b))
            faces.append((i * k + a, j * k + b, i * k + b))
    m = trimesh.Trimesh(np.array(verts), np.array(faces), process=True)
    trimesh.repair.fix_normals(m)
    m.apply_translation((0, 0, -m.bounds[0, 2]))
    return m

if __name__ == "__main__":
    m = build()
    out = os.path.join(os.path.dirname(__file__), "..", "stl", "flipper_band.stl")
    m.export(out)
    print("D = %.2f mm, watertight %s, volume %.0f mm3, bounds %s" % (D, m.is_watertight, m.volume, m.bounds.round(2).tolist()))
