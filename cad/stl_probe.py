"""Vertical-ray probe of printed STLs (plain Python + numpy), for the 2026-11-08 playfield hole audit.
probe(tris, x, y) -> list of (z_in, z_out) solid intervals of the mesh along a vertical line at (x, y)."""
import numpy as np, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name, flip=False):
    f = os.path.join(ROOT, "stl", name + ".stl")
    d = np.fromfile(f, dtype=np.uint8); n = int(np.frombuffer(d[80:84].tobytes(), np.uint32)[0])
    rec = np.frombuffer(d[84:84 + n * 50].tobytes(), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    T = rec['v'].reshape(-1, 3, 3).astype(float)
    if flip: T[:, :, 1] *= -1; T[:, :, 2] *= -1           # 180 deg about x (printed upside down)
    return T
def probe(T, x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    v0 = b[:, :2] - a[:, :2]; v1 = c[:, :2] - a[:, :2]; v2 = np.array([x, y]) - a[:, :2]
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    ok = np.abs(den) > 1e-12
    with np.errstate(divide='ignore', invalid='ignore'):
        u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
        v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
    m = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
    z = a[m, 2] + u[m] * (b[m, 2] - a[m, 2]) + v[m] * (c[m, 2] - a[m, 2])
    z = np.unique(np.round(np.sort(z), 3))
    return [(float(z[i]), float(z[i + 1])) for i in range(0, len(z) - 1, 2)]
def ring(T, x, y, r, n=12):
    import math
    return [probe(T, x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
