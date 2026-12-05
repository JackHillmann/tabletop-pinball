"""Insert map for the wall parts: one card per part = its flat underside as you see it flipped over
(mirrored), with every hole classed as M3 insert / wood screw / screw from the top / leave empty, plus a small board
map showing where the part goes.  python artifacts/mech_install/wall_inserts.py -> Wall_Inserts.html (this folder)
Holes come from cad/holes.py (the drilled board holes), assigned to a part by an upward ray from under the board."""
import math, os, sys, html
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "cad"))
from holes import holes
P = os.path.join(ROOT, "artifacts", "machine", "parts")
def L(n, dx=0.0, dy=0.0):
    m = trimesh.load(os.path.join(P, n + ".stl")); m.apply_translation([dx, dy, 0]); return m

# name shown, file, qty, colour, meshes (placed), note
POSTS = [(29, 290), (348, 290), (250, 550), (297, 550), (110, 650), (150, 650), (190, 650), (230, 650), (203, 455)]
CARDS = [
 ("Post", "post.stl", 9, "cardinal", [L("post", x, y) for x, y in POSTS[:1]], "Short round post with a groove. All 9 are identical."),
 ("Top-lane guide", "toplane_guide.stl", 4, "cardinal", [L("toplane_guide")], "Short straight wall, one round end. All 4 are identical."),
 ("Left inlane", "inlane_left.stl", 1, "gold", [L("inlane_left")], "Long straight divider with an angled piece at the bottom."),
 ("Right inlane", "inlane_right.stl", 1, "gold", [L("inlane_right")], "Mirror image of the left one."),
 ("Outlane deflector", "outlane_deflector.stl", 1, "gold", [L("outlane_deflector")], "Short angled wall; both screws at one end."),
 ("Left arc", "arc_left.stl", 1, "cardinal", [L("arc_left")], "Quarter-circle wall, 30 mm tall."),
 ("Right arc 1", "arc_right_1.stl", 1, "cardinal", [L("arc_right_1")], "The longer, flatter right arc piece (along the top edge)."),
 ("Right arc 2", "arc_right_2.stl", 1, "cardinal", [L("arc_right_2")], "The right arc piece that runs down the right side."),
 ("Lane wall 1", "lane_wall_1.stl", 1, "gold", [L("lane_wall_1")], "Bottom lane-wall segment: one end cut at an angle (that end goes at the trough)."),
 ("Lane wall 2", "lane_wall_2.stl", 1, "gold", [L("lane_wall_2")], "Plain middle segment. No inserts."),
 ("Lane wall 3", "lane_wall_3.stl", 1, "gold", [L("lane_wall_3")], "Top segment with the overhead arm the gate hangs from."),
]
GUIDE_RAMP = [(110, 682)]          # toplane guide full-height hole (ramp leg) - leave empty
holes_all = [h for h in holes() if h["group"] in ("wall", "post")]
def kind(h):
    w = h["what"]
    if "TOP" in w: return "top"
    if "M3" in w: return "insert"
    return "wood"
board_meshes = {"Post": [L("post", x, y) for x, y in POSTS], "Top-lane guide": [L("toplane_guide", dx) for dx in (0, 40, 80, 120)]}

def owner(x, y, meshes):
    for m in meshes:
        loc, _, _ = m.ray.intersects_location([[x, y, -1.0]], [[0, 0, 1.0]])
        if len(loc) and min(l[2] for l in loc) < 6: return True
        # through-holes: the ray goes up the hole; check a ring around it instead
        for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
            loc, _, _ = m.ray.intersects_location([[x + 3.2 * math.cos(a), y + 3.2 * math.sin(a), -1.0]], [[0, 0, 1.0]])
            if len(loc) and min(l[2] for l in loc) < 1.0: return True
    return False

COL = {"insert": "var(--ins)", "wood": "var(--wood)", "top": "var(--top)", "empty": "var(--empty)"}
def underside_svg(meshes, marks, extra=None):
    m = trimesh.util.concatenate(meshes)
    b = m.bounds; pad = 6
    x0, y0, x1, y1 = b[0][0] - pad, b[0][1] - pad, b[1][0] + pad, b[1][1] + pad
    W, H = x1 - x0, y1 - y0
    def tx(x): return x1 - x + 0  # mirror: underside view
    def ty(y): return y1 - y + 0
    t = m.triangles; n = m.face_normals
    body = []; face = []
    for tri, nn in zip(t, n):
        pts = " ".join(f"{tx(p[0]) :.1f},{ty(p[1]) :.1f}" for p in tri)
        if nn[2] < -0.9 and tri[:, 2].max() < 0.3: face.append(pts)
        elif abs(nn[2]) > 0.05: body.append(pts)
    s = [f'<svg viewBox="0 0 {W:.1f} {H:.1f}" class="part" role="img">']
    s.append('<g class="body">' + "".join(f'<polygon points="{p}"/>' for p in body) + "</g>")
    s.append('<g class="face">' + "".join(f'<polygon points="{p}"/>' for p in face) + "</g>")
    r = max(2.2, min(W, H) * 0.06)
    for x, y, k in marks:
        cx, cy = tx(x), ty(y)
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.9:.1f}" class="ring" style="stroke:{COL[k]}"/>')
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="fill:{COL[k]}"/>')
    s.append("</svg>")
    return "".join(s), W

def board_svg(meshes):
    s = ['<svg viewBox="-4 -4 414 770" class="board" role="img"><rect x="0" y="0" width="406" height="762" class="pf"/>']
    for m in meshes:
        b = m.bounds
        s.append(f'<rect x="{b[0][0]:.1f}" y="{762 - b[1][1]:.1f}" width="{max(6, b[1][0] - b[0][0]):.1f}" height="{max(6, b[1][1] - b[0][1]):.1f}" class="spot"/>')
    s.append("</svg>")
    return "".join(s)

cards = []
for name, fn, qty, colour, meshes, note in CARDS:
    marks = []
    for h in holes_all:
        x, y = h["c"]
        if owner(x, y, meshes): marks.append((x, y, kind(h)))
    if name == "Top-lane guide": marks += [(x, y, "empty") for x, y in GUIDE_RAMP]
    if name == "Post": marks = [(29, 290, "insert")]
    svg, W = underside_svg(meshes, marks)
    n_ins = sum(1 for *_, k in marks if k == "insert")
    extra = ""
    if name == "Lane wall 3":
        n_ins += 1
        extra = ('<p class="side"><b>+1 sideways insert:</b> on the <b>overhead arm</b> at the top end, in the round hole on the arm\'s face '
                 'that looks <b>across the lane</b> (toward the cabinet wall). It runs in at a slant. The gate flap\'s M3×30 screws into it.</p>')
    counts = {k: sum(1 for *_, kk in marks if kk == k) for k in COL}
    legend = []
    if counts["insert"]: legend.append(f'<span class="k" style="--c:{COL["insert"]}"></span>{counts["insert"]} insert{"s" if counts["insert"] > 1 else ""}')
    if counts["wood"]: legend.append(f'<span class="k" style="--c:{COL["wood"]}"></span>{counts["wood"]} wood screw (no insert)')
    if counts["top"]: legend.append(f'<span class="k" style="--c:{COL["top"]}"></span>{counts["top"]} screw from the top (no insert)')
    if counts["empty"]: legend.append(f'<span class="k" style="--c:{COL["empty"]}"></span>{counts["empty"]} leave empty (ramp leg)')
    if not legend: legend.append("no holes")
    per = f"{n_ins} per part" + (f" × {qty} = <b>{n_ins * qty}</b>" if qty > 1 else "")
    cards.append(f'''<article class="card">
  <header><h2>{html.escape(name)}</h2><span class="qty">×{qty}</span><span class="tag {colour}">{colour}</span></header>
  <p class="fn"><code>{fn}</code> · {html.escape(note)}</p>
  <div class="views"><figure class="under">{svg}<figcaption>Underside, flipped over</figcaption></figure>
  <figure class="map">{board_svg(board_meshes.get(name, meshes))}<figcaption>Where it goes</figcaption></figure></div>
  <p class="legend">{" ".join(f"<span>{l}</span>" for l in legend)}</p>{extra}
  <p class="count">Inserts: {per}</p>
</article>''')
    print(name, marks, "inserts", n_ins)

page = f'''<title>Wall Insert Map</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* layout: a grid of part cards; each card = underside drawing + board map, insert holes in brass */
:root{{--bg:#f6f4f0;--fg:#1f1d1a;--muted:#6b665e;--card:#fffdf9;--line:#ddd7cc;--ins:#c08a12;--wood:#8a8378;--top:#2f6db3;--empty:#c9c3b8;
  --body:#d9d3c8;--face:#efe9de;--pf:#e8d8b8;--spot:#a3192e;--card-r:10px;color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16171a;--fg:#ecebe8;--muted:#a19d95;--card:#1f2024;--line:#33353b;--ins:#e3b23c;--wood:#8f8a82;--top:#6ea8ef;--empty:#4b4d53;--body:#3a3c42;--face:#55585f;--pf:#5b4c33;--spot:#e0505f;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#16171a;--fg:#ecebe8;--muted:#a19d95;--card:#1f2024;--line:#33353b;--ins:#e3b23c;--wood:#8f8a82;--top:#6ea8ef;--empty:#4b4d53;--body:#3a3c42;--face:#55585f;--pf:#5b4c33;--spot:#e0505f;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font:15px/1.5 Inter,system-ui,sans-serif;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 40px}}
.wrap{{max-width:1180px;margin:0 auto;display:grid;gap:18px}}
h1{{font:600 1.6rem/1.2 "Space Grotesk",Inter,sans-serif;margin:0;text-wrap:balance}}
.intro{{color:var(--muted);max-width:70ch;margin:.3rem 0 0}}
.key{{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.92rem}}
.k{{display:inline-block;width:12px;height:12px;border-radius:50%;background:var(--c);margin-right:6px;vertical-align:-1px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:var(--card-r);padding:14px;display:grid;gap:8px;min-width:0}}
.card header{{display:flex;align-items:baseline;gap:10px}}
.card h2{{font:600 1.1rem/1.2 "Space Grotesk",Inter,sans-serif;margin:0}}
.qty{{font-variant-numeric:tabular-nums;color:var(--muted)}}
.tag{{margin-left:auto;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:99px;border:1px solid var(--line)}}
.tag.cardinal{{color:#fff;background:#a3192e;border-color:#a3192e}} .tag.gold{{color:#2a2000;background:#d4a017;border-color:#d4a017}}
.fn{{margin:0;color:var(--muted);font-size:.88rem}} code{{font-size:.85em}}
.views{{display:grid;grid-template-columns:1fr 64px;gap:12px;align-items:center}}
figure{{margin:0;display:grid;gap:4px;justify-items:center;min-width:0}}
figcaption{{font-size:.72rem;color:var(--muted);letter-spacing:.04em;text-transform:uppercase;text-align:center}}
svg.part{{width:100%;max-height:300px}} svg.board{{width:60px}}
.body polygon{{fill:var(--body);stroke:var(--body);stroke-width:.3}} .face polygon{{fill:var(--face);stroke:var(--face);stroke-width:.3}}
.ring{{fill:none;stroke-width:1.1}} .pf{{fill:var(--pf)}} .spot{{fill:var(--spot)}}
.legend{{margin:0;display:flex;flex-wrap:wrap;gap:4px 14px;font-size:.88rem}}
.count{{margin:0;font-weight:600}} .side{{margin:0;font-size:.9rem;padding:8px 10px;border-radius:8px;background:var(--bg)}}
.total{{font-weight:600}}
</style>
<div class="wrap">
<header><h1>Wall insert map</h1>
<p class="intro">Each part as you'll see it <b>flipped over</b> on the bench, so it's mirror-imaged from how it sits on the board. Brass dots are where an M3 insert goes: they're the round bosses on the flat face. Grey holes take a wood screw from below and get <b>no insert</b>, blue ones get a screw <b>from the top</b>. The little board on the right of each card shows where the part goes (front edge at the bottom).</p></header>
<div class="key"><span><span class="k" style="--c:var(--ins)"></span>M3 insert</span><span><span class="k" style="--c:var(--wood)"></span>wood screw, no insert</span><span><span class="k" style="--c:var(--top)"></span>screw from the top, no insert</span><span><span class="k" style="--c:var(--empty)"></span>leave empty</span></div>
<div class="grid">{"".join(cards)}</div>
<p class="total">Total: 29 inserts (posts 9 · guides 8 · inlanes 4 · deflector 2 · arcs 4 · lane wall 1: 1 · lane wall 3: 1 sideways).</p>
</div>'''
open(os.path.join(HERE, "Wall_Inserts.html"), "w", encoding="utf-8").write(page)
print("wrote", os.path.join(HERE, "Wall_Inserts.html"))
