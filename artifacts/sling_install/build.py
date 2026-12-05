"""Builds 'Slingshot Install.html': step-by-step 3D guide for both slingshots on the real playfield.
python artifacts/sling_install/build.py
Meshes: artifacts/machine/parts (playfield frame, z 0 = top surface); board + every holes.py hole.
Page = pop_install/pop_src.html head + engine, middle.html (cards) + steps.js (PARTS/STEPS) from this folder.
"""
import base64, json, os, sys, struct
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "cad"))
from holes import holes
P = os.path.join(ROOT, "artifacts", "machine", "parts")
PT = 18.26

def b64(m):
    tris = m.triangles.astype(np.float32)
    out = bytearray(80) + struct.pack("<I", len(tris))
    for t in tris:
        out += struct.pack("<3f", 0, 0, 0) + t.tobytes() + b"\x00\x00"
    return base64.b64encode(bytes(out)).decode()

def load(*names):
    return trimesh.util.concatenate([trimesh.load(os.path.join(P, n + ".stl")) for n in names])

M = {"pf": trimesh.creation.box(bounds=[[0, 0, -PT], [406, 762, 0]])}
discs = []
for h in holes():
    if h["kind"] != "round": continue
    for z in (0.08, -PT - 0.08):
        d = trimesh.creation.cylinder(radius=h["d"] / 2, height=0.05, sections=32); d.apply_translation([h["c"][0], h["c"][1], z]); discs.append(d)
M["holes"] = trimesh.util.concatenate(discs)
for k, n in [("sling_body", "sling_body"), ("sling_cover", "sling_cover"), ("sling_bracket", "sling_bracket"),
             ("rubber", "hw_sling_band"), ("sol", "hw_sling_sol"), ("switches", "hw_sling_switch")]:
    M[k] = load(n + "_left", n + "_right")
M["sling_leaf_mount"] = load("sling_leaf_mount_left_0", "sling_leaf_mount_left_1", "sling_leaf_mount_right_0", "sling_leaf_mount_right_1")
M["sling_slider_L"] = load("sling_slider_left"); M["sling_slider_R"] = load("sling_slider_right")
stl = {k: b64(v) for k, v in M.items()}

pop = open(os.path.join(ROOT, "artifacts", "pop_install", "pop_src.html"), encoding="utf-8").read().split("\n")
head = "\n".join(pop[:54]).replace("<title>Pop Bumper Install</title>", "<meta charset=\"utf-8\">\n<title>Slingshot Install</title>").replace("</style>", ".loading[hidden]{display:none}\n</style>")
i0 = next(i for i, l in enumerate(pop) if l.startswith("<script src"))
i1 = next(i for i, l in enumerate(pop) if l.startswith("const PARTS"))
i2 = next(i for i, l in enumerate(pop) if l.startswith("const view="))
eng_top = "\n".join(pop[i0:i1])
engine = "\n".join(pop[i2:])
# ---- engine changes for the slings
rep = [
 ("const POPS=[['A',[79,582]],['B',[164,592]],['C',[122,512]]], lbls=[];\nPOPS.forEach(([t,p])=>{const d=document.createElement('div');d.className='lbl';d.textContent='Pop '+t;view.appendChild(d);lbls.push([d,p]);});",
  "const POPS=[['Left sling',[80,236]],['Right sling',[297,236]]], lbls=[];\nPOPS.forEach(([t,p])=>{const d=document.createElement('div');d.className='lbl';d.textContent=t;view.appendChild(d);lbls.push([d,p]);});"),
 ("const VIEWS={top:{p:[40,330,300],t:[0,0,0]}, under:{p:[40,330,300],t:[0,-20,0]}, side:{p:[300,120,260],t:[0,20,0]}};",
  "const VIEWS={top:{p:[0,300,330],t:[0,0,0]}, under:{p:[0,300,330],t:[0,-25,0]}, side:{p:[300,120,260],t:[0,20,0]}};"),
 ("if(step===0) s.show.forEach(n=>seen.add(n)); else STEPS.slice(1,step+1).forEach(x=>(x.show||[]).forEach(n=>seen.add(n)));\n  if(s.bench){seen.clear();['pf','holes'].concat(s.show).forEach(n=>seen.add(n));}",
  "if(step===0) s.show.forEach(n=>seen.add(n)); else STEPS.slice(2,step+1).forEach(x=>(x.show||[]).forEach(n=>seen.add(n)));\n  if(s.bench){seen.clear();['pf','holes'].concat(s.show).forEach(n=>seen.add(n));}\n  for(const n of [...seen]) if(n==='sling_slider'){seen.add('sling_slider_L');seen.add('sling_slider_R');}\n  const HI=(s.hi||[]).flatMap(n=>n==='sling_slider'?['sling_slider_L','sling_slider_R']:[n]);"),
 ("m.material.emissiveIntensity=(s.hi||[]).includes(n)?.35:0;", "m.material.emissiveIntensity=HI.includes(n)?.35:0;"),
 ("if(s.bench){meshes.pop_skirt.position.z=10;meshes.pop_ring.position.z=40;meshes.rods.position.z=40;meshes.pop_body.position.z=75;}",
  "if(s.bench){meshes.sling_body.position.z=75;meshes.sling_leaf_mount.position.z=58;meshes.switches.position.z=58;}"),
 ("const z=60*(1-Math.min(1,dropT*1.3));s.drop.forEach(n=>meshes[n].position.z=z);",
  "const z=60*(1-Math.min(1,dropT*1.3));s.drop.forEach(n=>meshes[n].position.z=z);"),
 ("['pop_ring','rods','pop_yoke','rodnuts'].forEach(n=>meshes[n].position.z=-12*k); if(fireT>.9)fireT=0;",
  "meshes.sling_slider_L.position.set(8*.958*k,8*.287*k,0);meshes.sling_slider_R.position.set(-8*.958*k,8*.287*k,0); if(fireT>.9)fireT=0;"),
 ("camera.position.set(...VIEWS.top.p); show();", "camera.position.set(...VIEWS.top.p); step=Math.max(0,Math.min(STEPS.length-1,(parseInt(location.hash.slice(1))||1)-1)); show();"),
 ("v=root.localToWorld(new THREE.Vector3(p[0],p[1],45))", "v=root.localToWorld(new THREE.Vector3(p[0],p[1],40))"),
 ("$('sideTag').textContent=s.flip?'UNDERSIDE (board flipped, left edge on your right)':'TOP OF THE PLAYFIELD';",
  "$('sideTag').textContent=s.flip?'UNDERSIDE (board flipped, left edge on your right)':(s.bench?'AT THE BENCH':'TOP OF THE PLAYFIELD');"),
]
for a, b in rep:
    assert a in engine, a[:60]
    engine = engine.replace(a, b)
ctr = [188.5, 236.0]
steps = open(os.path.join(HERE, "steps.js"), encoding="utf-8").read()
mid = open(os.path.join(HERE, "middle.html"), encoding="utf-8").read()
eng_top = eng_top.replace("__STL_JSON__", json.dumps(stl)).replace("__CTR__", json.dumps(ctr))
# eng_top ends with the C colour table line; PARTS in the pop page sits between it and STEPS -> replaced by steps.js
page = head + "\n" + mid + "\n" + eng_top + "\n" + steps + "\n" + engine
open(os.path.join(HERE, "Slingshot Install.html"), "w", encoding="utf-8").write(page)
print("ok", len(page) // 1024, "KB")
