"""Playfield art template: a full-size (1:1, 16 x 30 in) SVG to design the playfield artwork on.

    python tools/art_template.py     -> layout/art_template.svg

Open it in Inkscape, Illustrator, Affinity, Photopea or Canva (as a background) and draw the art on a layer
UNDER the guide layers. Then hide the guide layers before printing. Everything comes from layout/layout_locked.json
and cad/holes.py, so it always matches the drill template.

Guide layers (each is an SVG <g> with an id, so editors show them as layers):
  holes         red     every hole that goes through the playfield (keep logos clear of these)
  inserts       gold    light inserts (3/4"); light shines up through the art here, so use lighter colours
  covered       grey    areas hidden under parts (apron, slingshot bodies, pop bumper skirts, walls): don't put
                        anything important here
  ball_paths    blue    lanes and walls, so art can follow the shots
  ramp          purple  the ramp's shadow (it's above the art, but casts a shadow and hides some of it)
  bleed               3 mm past every edge so the print can be trimmed exactly to the board
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import holes as HL
LAY = HL.LAY
W, H = LAY["playfield"]["w"], LAY["playfield"]["h"]
BLEED = 3.0

def Y(y): return H - y            # SVG y runs down; layout y runs up the table

out = []
def add(s): out.append(s)
def circle(c, r, cls): add('<circle cx="%.2f" cy="%.2f" r="%.2f" class="%s"/>' % (c[0], Y(c[1]), r, cls))
def line(a, b, cls): add('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="%s"/>' % (a[0], Y(a[1]), b[0], Y(b[1]), cls))
def poly(pts, cls): add('<polygon points="%s" class="%s"/>' % (" ".join("%.2f,%.2f" % (p[0], Y(p[1])) for p in pts), cls))
def pline(pts, cls): add('<polyline points="%s" class="%s"/>' % (" ".join("%.2f,%.2f" % (p[0], Y(p[1])) for p in pts), cls))
def text(p, s, cls, size=6): add('<text x="%.2f" y="%.2f" class="%s" font-size="%.1f">%s</text>' % (p[0], Y(p[1]), cls, size, s))
def arcpts(c, r, a0, a1, n=40): return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

# playable outline: board minus the top corners outside the arcs
ta = LAY["top_arcs"]
outline = [(0, 0), (W, 0), (W, ta["right"]["c"][1])] + arcpts(ta["right"]["c"], ta["right"]["r"], 0, 90) + arcpts(ta["left"]["c"], ta["left"]["r"], 90, 180) + [(0, 0)]

add('<g id="art_goes_here" inkscape:groupmode="layer" inkscape:label="ART (draw here)"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fbf7ef"/></g>' % (-BLEED, -BLEED, W + 2 * BLEED, H + 2 * BLEED))

add('<g id="covered" inkscape:groupmode="layer" inkscape:label="covered by parts">')
ra, rb = LAY["ball_return"]["rail"]
poly([(0, 0), (rb[0], 0), (rb[0], rb[1]), (0, ra[1])], "cov")                    # apron
for side in ("left", "right"):
    s = LAY["slingshots"][side]; poly([s["top"], s["bottom"], s["corner"]], "cov")
for c in LAY["pop_bumpers"]["centers"]: circle(c, 30, "cov")                     # skirt
poly([(374, 40), (381, 40), (381, 580), (374, 580)], "cov")                      # plunger lane wall
for x in LAY["spinner"]["lane_walls_x"]: poly([(x - 3, LAY["spinner"]["lane_y"][0]), (x + 3, LAY["spinner"]["lane_y"][0]), (x + 3, LAY["spinner"]["lane_y"][1]), (x - 3, LAY["spinner"]["lane_y"][1])], "cov")
circle(LAY["cyclone_disc"]["c"], LAY["cyclone_disc"]["r"] + 1, "cov")
text((LAY["cyclone_disc"]["c"][0], LAY["cyclone_disc"]["c"][1] - 3), "disc (own art)", "lbl")
circle(LAY["saucer"]["c"], 16, "cov")
add('</g>')

add('<g id="ball_paths" inkscape:groupmode="layer" inkscape:label="walls and lanes">')
pline(outline, "path")
for side in ("left", "right"):
    for a, b in LAY["inlane_outlane_guides"][side]: line(a, b, "path")
for x in LAY["top_lanes"]["guides_x"]: line((x, LAY["top_lanes"]["guides_y"][0]), (x, LAY["top_lanes"]["guides_y"][1]), "path")
line(ra, rb, "path")
for p in LAY["posts_r5"]: circle(p, 4, "path")
for side, f in LAY["flippers"].items():
    if side not in ("left", "right"): continue
    a = math.radians(f["rest_deg"]); p = f["pivot"]; L = LAY["flippers"]["bat_len"]
    line(p, (p[0] + L * math.cos(a), p[1] + L * math.sin(a)), "flip")
text((LAY["plunger_lane"]["ball_rest_x"], 300), "plunger lane", "lbl vert")
add('</g>')

add('<g id="ramp" inkscape:groupmode="layer" inkscape:label="ramp shadow">')
pts = [(p[0], p[1]) for p in LAY["ramp"]["path_xyz"]]
add('<polyline points="%s" class="ramp" stroke-width="%.1f"/>' % (" ".join("%.2f,%.2f" % (p[0], Y(p[1])) for p in pts), LAY["ramp"]["inner_width"] + 5))
add('</g>')

add('<g id="inserts" inkscape:groupmode="layer" inkscape:label="light inserts">')
for name, p in LAY["inserts"].items():
    for q in (p if name == "lanes" else [p]):
        circle(q, 9.525, "ins")
    text((p[0][0] if name == "lanes" else p[0], (p[0][1] if name == "lanes" else p[1]) - 14), name.replace("_", " "), "lbl")
add('</g>')

add('<g id="holes" inkscape:groupmode="layer" inkscape:label="holes (keep clear)">')
for h in HL.holes():
    if h["group"] == "insert": continue
    if h["kind"] == "round": circle(h["c"], h["d"] / 2, "hole")
    else:
        d = h["dir"]; n = (-d[1], d[0]); hl, hw = h["len"] / 2, h["w"] / 2; c = h["c"]
        poly([(c[0] + d[0] * a + n[0] * b, c[1] + d[1] * a + n[1] * b) for a, b in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))], "hole")
add('</g>')

svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       'width="%.1fmm" height="%.1fmm" viewBox="%.1f %.1f %.1f %.1f">\n' % (W + 2 * BLEED, H + 2 * BLEED, -BLEED, -BLEED, W + 2 * BLEED, H + 2 * BLEED) +
       '<title>Playfield art template (1:1, 16 x 30 in + 3 mm bleed)</title>\n'
       '<style>.cov{fill:#9aa1a8;fill-opacity:.35;stroke:#6b7279;stroke-width:.4}'
       '.path{fill:none;stroke:#2f6fd1;stroke-width:.6}.flip{stroke:#2f6fd1;stroke-width:9;stroke-linecap:round;stroke-opacity:.35}'
       '.ramp{fill:none;stroke:#7d3cc8;stroke-opacity:.18;stroke-linejoin:round;stroke-linecap:round}'
       '.ins{fill:#e0a91c;fill-opacity:.35;stroke:#b98a0c;stroke-width:.5}.hole{fill:#ffffff;stroke:#c8102e;stroke-width:.5}'
       '.lbl{font-family:Arial,sans-serif;fill:#59636d;text-anchor:middle}.vert{writing-mode:tb}</style>\n' +
       "\n".join(out) + "\n</svg>\n")
path = os.path.join(ROOT, "layout", "art_template.svg")
open(path, "w", encoding="utf-8").write(svg)
print(path, len(svg))
