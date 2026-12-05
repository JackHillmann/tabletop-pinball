import json, math, os, sys, numpy as np, trimesh
ROOT = r"C:\source\pinball"
src = open(ROOT + r"\artifacts\machine\build_machine.py", encoding="utf-8").read()
head = src[:src.index("# ---------------- meshes")]
mid = src[src.index("# ---------------- matrices"):src.index("# ---------------- cabinet")]
g = {"__file__": ROOT + r"\artifacts\machine\build_machine.py"}
exec(head, g); exec(mid, g)
inst, hw = g["inst"], g["hw"]
P = ROOT + r"\artifacts\machine\parts\\"
out = []
cache = {}
for it in inst + [dict(file=h["mesh"], mesh=h["mesh"], m=h["m"], f=h["f"], id="hw:" + h["kind"]) for h in hw]:
    if it["f"] != "pf": continue
    if not it.get("mesh"): continue
    mp = P + it["mesh"] + ".stl"
    if not os.path.exists(mp): continue
    if mp not in cache: cache[mp] = trimesh.load(mp)
    m = cache[mp].copy(); M = np.array(it["m"]).reshape(4, 4); m.apply_transform(M)
    if m.bounds[0][2] < -1:   # below the playfield top
        out.append((it["id"], m))
print(len(out))
import pickle
pickle.dump([(n, m.vertices, m.faces) for n, m in out], open(sys.argv[1], "wb"))
for n, m in out: print(n, m.bounds[0].round(0).tolist(), m.bounds[1].round(0).tolist())
