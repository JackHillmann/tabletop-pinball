"""Builds 'Pop Bumper Install.html': step-by-step 3D guide for the 3 pop bumpers on the real playfield.
python artifacts/pop_install/build_pop_install.py
Meshes: artifacts/machine/parts (machine pose, pop centre at the origin) placed at layout pop centres;
board + every holes.py hole from cad/holes.py.
"""
import base64, json, os, sys, struct
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "cad"))
from holes import holes
LAY = json.load(open(os.path.join(ROOT, "layout", "layout_locked.json"), encoding="utf-8"))
P = os.path.join(ROOT, "artifacts", "machine", "parts")
PT = 18.26
CENTERS = LAY["pop_bumpers"]["centers"]          # A, B, C

def b64(m):
    m = m.copy(); tris = m.triangles.astype(np.float32)
    out = bytearray(80) + struct.pack("<I", len(tris))
    for t in tris:
        out += struct.pack("<3f", 0, 0, 0) + t.tobytes() + b"\x00\x00"
    return base64.b64encode(bytes(out)).decode()

def three(name, lo=None, hi=None):
    base = trimesh.load(os.path.join(P, name + ".stl"))
    if lo is not None: base = base.slice_plane([0, 0, lo], [0, 0, 1], cap=False)
    if hi is not None: base = base.slice_plane([0, 0, hi], [0, 0, -1], cap=False)
    ms = []
    for c in CENTERS:
        m = base.copy(); m.apply_translation([c[0], c[1], 0]); ms.append(m)
    return trimesh.util.concatenate(ms)

def screws(offsets, z_head, length, head_down=True, r=1.5, hr=2.75):
    ms = []
    for c in CENTERS:
        for dx, dy in offsets:
            s = trimesh.creation.cylinder(radius=r, height=length, sections=16); s.apply_translation([c[0] + dx, c[1] + dy, z_head + length / 2])
            h = trimesh.creation.cylinder(radius=hr, height=3, sections=20); h.apply_translation([c[0] + dx, c[1] + dy, z_head - 1.5])
            ms += [s, h]
    return trimesh.util.concatenate(ms)

M = {}
M["pf"] = trimesh.creation.box(bounds=[[0, 0, -PT], [406, 762, 0]])
discs = []
for h in holes():
    if h["kind"] != "round": continue
    for z, flip in ((0.08, False), (-PT - 0.08, True)):
        d = trimesh.creation.cylinder(radius=h["d"] / 2, height=0.05, sections=32); d.apply_translation([h["c"][0], h["c"][1], z]); discs.append(d)
M["holes"] = trimesh.util.concatenate(discs)
for n in ("pop_collar", "pop_skirt", "pop_ring", "pop_body", "pop_bracket", "pop_yoke", "pop_contact_top", "pop_contact_base"):
    M[n] = three(n)
M["sol"] = three("hw_pop_sol")
M["rods"] = three("hw_pop_rods", lo=-21.0)
M["rodnuts"] = three("hw_pop_rods", hi=-21.0)
M["bodyscrews"] = screws([(-8, 0), (8, 0)], -PT, 25)                 # M3 x 25 up into the body's inserts
M["swscrew"] = screws([(0, 20)], -PT - 12.7, 20)                     # M3 x 20 up through the washers into the skirt boss
stl = {k: b64(v) for k, v in M.items()}
cx = float(np.mean([c[0] for c in CENTERS])); cy = float(np.mean([c[1] for c in CENTERS]))
src = open(os.path.join(HERE, "pop_src.html"), encoding="utf-8").read()
src = src.replace("__STL_JSON__", json.dumps(stl)).replace("__CTR__", json.dumps([cx, cy]))
open(os.path.join(HERE, "Pop Bumper Install.html"), "w", encoding="utf-8").write(src)
print("ok", len(src) // 1024, "KB")
