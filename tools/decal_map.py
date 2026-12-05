"""Top-down map of the playfield for decal planning.

    python tools/decal_map.py   -> artifacts/decals/topview.png, bareboard.png, mask.json

Places every printed part and hardware piece exactly like the Machine Color Planner (artifacts/machine/build_machine.py),
projects everything that stands on or above the playfield straight down, and paints it over a birch background.
Also writes a coarse 2 mm grid of what is under each spot (free wood / part / hole / insert / under the ramp), used by
the decal planner page to warn when a decal sits on something.
"""
import json, os, sys, math
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MACH = os.path.join(ROOT, "artifacts", "machine")
src = open(os.path.join(MACH, "build_machine.py"), encoding="utf-8").read().split("# ---------------- cabinet")[0]
g = {"__file__": os.path.join(MACH, "build_machine.py")}
exec(compile(src, "build_machine", "exec"), g)
sys.path.insert(0, os.path.join(ROOT, "cad"))
import holes as HL
LAY = g["LAY"]
W, H = LAY["playfield"]["w"], LAY["playfield"]["h"]
S = 2.0                                       # px per mm
img = Image.new("RGB", (int(W * S), int(H * S)), (226, 200, 160))
# soft wood grain along y
import random
random.seed(3)
d = ImageDraw.Draw(img)
for i in range(0, int(W * S), 3):
    t = random.random()
    c = (int(222 + 10 * t), int(196 + 8 * t), int(156 + 8 * t))
    d.line([(i, 0), (i + random.randint(-6, 6), img.height)], fill=c, width=2)

bare = img.copy(); bd = ImageDraw.Draw(bare)
COL = {"white": (240, 240, 236), "black": (40, 40, 44), "cardinal": (160, 30, 45), "gold": (241, 190, 72)}
HWC = {"coil": (180, 110, 50), "rubber": (25, 25, 25), "steel": (170, 175, 180), "ball": (200, 204, 210)}
defcol = {f: (g["LOCKED"][f][0] if f in g["LOCKED"] else g["DEF_FILE"].get(f, g["DEFAULT"][g["INFO"][f][2]])) for f in g["INFO"]}
SKIP = {"target_standup"}                      # stale in build_machine; the real target housing is drawn below

def xf(m, p):
    return (m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3], m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7],
            m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11])

cache = {}
def mesh(name):
    if name not in cache: cache[name] = g["read_stl"](os.path.join(MACH, "parts", name + ".stl"))
    return cache[name]

tris = []          # (zmean, colour, pts, kind)
def addmesh(name, m, col, kind):
    v = mesh(name)
    for i in range(0, len(v), 3):
        a, b, c = (xf(m, v[i]), xf(m, v[i + 1]), xf(m, v[i + 2]))
        zmax = max(a[2], b[2], c[2])
        if zmax < 0.2: continue                     # under the playfield top
        tris.append(((a[2] + b[2] + c[2]) / 3, col, [(a[0], a[1]), (b[0], b[1]), (c[0], c[1])], kind, zmax))

for it in g["inst"]:
    if it["f"] != "pf" or it["file"] in SKIP: continue
    where = g["INFO"][it["file"]][2]
    if where != "top": continue
    kind = "ramp" if it["file"].startswith("ramp_") else ("insert" if it["file"] == "insert" else
            "flush" if it["file"] in ("ir_cup", "saucer_cup") else "disc" if it["file"] == "disc" else "part")
    addmesh(it["mesh"], it["m"], COL[defcol[it["file"]]], kind)
for h in g["hw"]:
    if h["f"] != "pf" or h["mesh"] is None: continue
    addmesh(h["mesh"], h["m"], HWC[h["kind"]], "part")

def P(x, y): return (x * S, (H - y) * S)
tris.sort(key=lambda t: t[0])

mask = Image.new("L", img.size, 0)            # 0 free, 1 part, 2 hole, 3 insert, 4 ramp overhead, 5 disc, 6 flush cup
md = ImageDraw.Draw(mask)
over = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(over)
for z, col, pts, kind, zmax in tris:
    q = [P(*p) for p in pts]
    if kind == "ramp":
        od.polygon(q, fill=col + (255,))
    else:
        d.polygon(q, fill=tuple(max(0, min(255, int(c * (0.75 + 0.25 * min(z, 30) / 30)))) for c in col))
    code = {"ramp": 4, "insert": 3, "flush": 6, "disc": 5}.get(kind, 1)
    md.polygon(q, fill=code if code != 4 else None)
# ramp mask only where nothing else is
ramp_l = Image.new("L", img.size, 0); rd = ImageDraw.Draw(ramp_l)
for z, col, pts, kind, zmax in tris:
    if kind == "ramp": rd.polygon([P(*p) for p in pts], fill=255)

# target housing (cad/targets.py): x 0..30, y 314..519, standing on the board
for dd, val in ((d, None), (md, 1)):
    if val is None: dd.rectangle([P(0, 519), P(31, 314)], fill=(241, 190, 72), outline=(150, 110, 30))
    else: dd.rectangle([P(0, 519), P(31, 314)], fill=1)
# flush parts (their tops sit level with the board, so the mesh pass skips them): drawn as circles
def disk(c, r, fill, outline, code):
    box = [P(c[0] - r, c[1] + r), P(c[0] + r, c[1] - r)]
    d.ellipse(box, fill=fill, outline=outline, width=3); md.ellipse(box, fill=code)
disk(LAY["cyclone_disc"]["c"], LAY["cyclone_disc"]["r"], (160, 30, 45), (241, 190, 72), 5)
disk(LAY["saucer"]["c"], 16, (40, 40, 44), (90, 90, 95), 6)
for k, c in LAY["ir_spots"].items(): disk(c, 9, (40, 40, 44), (90, 90, 95), 6)
for name, pp in LAY["inserts"].items():
    for c in (pp if name == "lanes" else [pp]): disk(c, 9.525, (250, 246, 232), (200, 160, 60), 3)
for h in HL.holes():                          # bare board: the wood with every hole, as it looks when the decals go on
    if h["kind"] != "round": continue
    r = h["d"] / 2; c = h["c"]; bd.ellipse([P(c[0] - r, c[1] + r), P(c[0] + r, c[1] - r)], fill=(70, 50, 35))
# holes (all, incl. hidden ones) on the mask + drawn where wood is visible
for h in HL.holes():
    if h["group"] == "insert": continue
    if h["kind"] == "round":
        r = h["d"] / 2; c = h["c"]; box = [P(c[0] - r, c[1] + r), P(c[0] + r, c[1] - r)]
        if mask.getpixel(P(*c)) in (0,): d.ellipse(box, fill=(70, 50, 35))
        md.ellipse(box, fill=2)
    else:
        dv = h["dir"]; n = (-dv[1], dv[0]); hl, hw_ = h["len"] / 2, h["w"] / 2; c = h["c"]
        q = [P(c[0] + dv[0] * a + n[0] * b, c[1] + dv[1] * a + n[1] * b) for a, b in ((-hl, -hw_), (hl, -hw_), (hl, hw_), (-hl, hw_))]
        md.polygon(q, fill=2)

# ramp drawn semi-opaque on top (it hides the art below from straight above; from the player's eye it hides a bit less)
import numpy as np
ov = np.array(over); ov[..., 3] = (ov[..., 3] > 0) * 215
img = Image.alpha_composite(img.convert("RGBA"), Image.fromarray(ov)).convert("RGB")
m = np.array(mask); r = np.array(ramp_l) > 0
m[(m == 0) & r] = 4
# outside the top arcs = not playfield
ta = LAY["top_arcs"]
yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
X, Y = xx / S, H - yy / S
outL = (X < ta["left"]["c"][0]) & (Y > ta["left"]["c"][1]) & (np.hypot(X - ta["left"]["c"][0], Y - ta["left"]["c"][1]) > ta["left"]["r"])
outR = (X > ta["right"]["c"][0]) & (Y > ta["right"]["c"][1]) & (np.hypot(X - ta["right"]["c"][0], Y - ta["right"]["c"][1]) > ta["right"]["r"])
m[outL | outR] = 7
a = np.array(img); a[outL | outR] = (a[outL | outR] * 0.45).astype(np.uint8)
img = Image.fromarray(a)

out = os.path.join(ROOT, "artifacts", "decals"); os.makedirs(out, exist_ok=True)
img.save(os.path.join(out, "topview.png"), optimize=True)
ab = np.array(bare); ab[outL | outR] = (ab[outL | outR] * 0.45).astype(np.uint8)
Image.fromarray(ab).save(os.path.join(out, "bareboard.png"), optimize=True)
# 2 mm grid (max code wins except free) for the page
G = 2.0; gw, gh = int(W / G), int(H / G)
grid = []
for j in range(gh):
    row = []
    for i in range(gw):
        blk = m[int(j * G * S):int((j + 1) * G * S), int(i * G * S):int((i + 1) * G * S)]
        vals = set(np.unique(blk).tolist())
        row.append(max(vals) if vals - {0} else 0)
    grid.append("".join(str(v) for v in row))
json.dump({"mm_per_cell": G, "w": W, "h": H, "rows_from_top": grid,
           "codes": {"0": "free wood", "1": "part", "2": "hole", "3": "light insert", "4": "under the ramp",
                     "5": "spinning disc", "6": "flush sensor cup", "7": "outside the playfield"}},
          open(os.path.join(out, "mask.json"), "w"))
print("ok", img.size, len(tris), "triangles")
