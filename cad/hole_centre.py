"""Find where a part's hole really is, near a playfield hole (2026-11-08 audit). Grid of vertical probes at height z:
void cells within r_max of the nominal centre -> centroid + equivalent diameter."""
import numpy as np, math
from stl_probe import probe
def solid_at(T, x, y, z): return any(a <= z <= b for a, b in probe(T, x, y))
def hole_at(T, x, y, z=1.0, r_max=4.0, step=0.2):
    pts = []
    n = int(r_max / step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            px, py = x + i * step, y + j * step
            if math.hypot(px - x, py - y) > r_max: continue
            if not solid_at(T, px, py, z): pts.append((px, py))
    if not pts: return None
    a = np.array(pts); c = a.mean(0)
    return (round(float(c[0] - x), 2), round(float(c[1] - y), 2), round(2 * math.sqrt(len(pts) * step * step / math.pi), 2))
