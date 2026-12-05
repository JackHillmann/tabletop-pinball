import pickle, math, html, os
S = os.path.dirname(os.path.abspath(__file__))
W, TR, HUBS, D, ST, DEV, T2, HM, HP = pickle.load(open(os.path.join(S, "harness.pkl"), "rb"))
obs = pickle.load(open(os.path.join(S, "obs.pkl"), "rb"))
def cut(mm): return int(math.ceil((mm * 1.1 + 100) / 50.0) * 50)
X = lambda x: 406 - x
Y = lambda y: 762 - y
svg = ['<svg viewBox="-75 -30 556 830" class="map" role="img" aria-label="Playfield underside wiring map">']
svg.append('<rect x="0" y="0" width="406" height="762" class="board"/>')
for n, h, z in obs:
    if h.geom_type != "Polygon" or n.startswith("F rail"): continue
    pts = " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in h.exterior.coords)
    svg.append('<polygon points="%s" class="obs"><title>%s</title></polygon>' % (pts, html.escape(n)))
svg.append('<rect x="%.1f" y="%d" width="17.5" height="724" class="rail"/>' % (X(17.5), Y(762)))
svg.append('<rect x="0" y="%d" width="17.5" height="724" class="rail"/>' % Y(762))
for k, pts in TR.items():
    svg.append('<polyline points="%s" class="trunk"/>' % " ".join("%d,%d" % (X(x), Y(y)) for x, y in pts))
for d, (p, wps, v) in DEV.items():
    pts = [p] + wps
    svg.append('<polyline points="%s" class="branch"/>' % " ".join("%d,%d" % (X(x), Y(y)) for x, y in pts))
    svg.append('<circle cx="%d" cy="%d" r="4.5" class="dev"><title>%s</title></circle>' % (X(p[0]), Y(p[1]), html.escape(d)))
lab = {"flipper L coil": (10, 14), "flipper R coil": (-10, 14), "sling L coil": (0, 16), "sling R coil": (0, 16), "pop A coil+switch": (0, 16),
       "pop B coil+switch": (0, 16), "pop C coil+switch": (-8, 4), "saucer coil": (8, -8), "disc motor": (-8, -8), "ramp IR": (8, 4),
       "lane U IR": (0, -9), "trough 2 IR": (0, -9), "release coil": (-8, -6), "spinner sensor": (0, -9), "target C switch": (-8, 4),
       "target Y switch": (-8, 4)}
for d, off in lab.items():
    p = DEV[d][0]; anchor = "start" if off[0] > 0 else ("end" if off[0] < 0 else "middle")
    t = d.replace(" coil+switch", "").replace(" coil", "").replace(" switch", "").replace("trough 2 IR", "trough IRs")
    svg.append('<text x="%d" y="%d" class="dl" text-anchor="%s">%s</text>' % (X(p[0]) + off[0], Y(p[1]) + off[1], anchor, html.escape(t)))
for t in T2:
    svg.append('<rect x="%d" y="%d" width="12" height="12" rx="2" class="tie"/>' % (X(t[0]) - 6, Y(t[1]) - 6))
# the 9 first-plan hub spots were never stuck (hubs are trays now); 4 extra mounts
hubnames = {(268, 345): "", (300, 345): "", (268, 298): "", (300, 298): "", (326, 345): "", (326, 298): "",
            (85, 470): "", (256, 700): "", (360, 125): ""}
for t in [(79, 524), (164, 534), (250, 12), (215, 100)]:   # NA, NB (pop coil Wagos), NC1, NC2 (trough branch)
    svg.append('<rect x="%d" y="%d" width="12" height="12" rx="2" class="tie"/>' % (X(t[0]) - 6, Y(t[1]) - 6))
# hub trays (Wago 221-415 x2 each), from trays.py
import sys; sys.path.insert(0, S)
from trays import TRAYS, foot
TL = {"A": "A A", "G": "G G", "PN": "P N", "VK": "V K", "pops": "pops", "lanes": "lanes", "trough": "trough"}
for k, t in TRAYS.items():
    x0, y0, x1, y1 = foot(t)[0].bounds
    svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" class="hub"/>' % (X(x1), Y(y1), x1 - x0, y1 - y0))
    cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
    rot = ' transform="rotate(-90 %.1f %.1f)"' % (cx, cy) if t["dir"] in ("-x", "+x") else ""
    svg.append('<text x="%.1f" y="%.1f" class="hl" text-anchor="middle"%s>%s</text>' % (cx, cy + 4, rot, TL[k]))
svg.append('<circle cx="%d" cy="%d" r="4.5" class="dev"><title>%s</title></circle>' % (X(p[0]), Y(p[1]), html.escape(d)))
lab = {"flipper L coil": (10, 14), "flipper R coil": (-10, 14), "sling L coil": (0, 16), "sling R coil": (0, 16), "pop A coil+switch": (0, 16),
       "pop B coil+switch": (0, 16), "pop C coil+switch": (-8, 4), "saucer coil": (8, -8), "disc motor": (-8, -8), "ramp IR": (8, 4),
       "lane U IR": (0, -9), "trough 2 IR": (0, -9), "release coil": (-8, -6), "spinner sensor": (0, -9), "target C switch": (-8, 4),
       "target Y switch": (-8, 4)}
for d, off in lab.items():
    p = DEV[d][0]; anchor = "start" if off[0] > 0 else ("end" if off[0] < 0 else "middle")
    t = d.replace(" coil+switch", "").replace(" coil", "").replace(" switch", "").replace("trough 2 IR", "trough IRs")
    svg.append('<text x="%d" y="%d" class="dl" text-anchor="%s">%s</text>' % (X(p[0]) + off[0], Y(p[1]) + off[1], anchor, html.escape(t)))
for t in T2:
    svg.append('<rect x="%d" y="%d" width="12" height="12" rx="2" class="tie"/>' % (X(t[0]) - 6, Y(t[1]) - 6))
hubnames = {(268, 345): "A", (300, 345): "G", (268, 298): "P", (300, 298): "N", (326, 345): "V", (326, 298): "K",
            (85, 470): "pops", (256, 700): "lanes", (360, 125): "trough"}
for t, n in hubnames.items():
    w = 30 if len(n) > 1 else 22
    svg.append('<rect x="%d" y="%d" width="%d" height="16" rx="2" class="hub"/>' % (X(t[0]) - w / 2, Y(t[1]) - 8, w))
    svg.append('<text x="%d" y="%d" class="hl" text-anchor="middle">%s</text>' % (X(t[0]), Y(t[1]) + 4, n))
svg.append('<circle cx="%d" cy="%d" r="9" class="drop"/><text x="%d" y="%d" class="dropl" text-anchor="end">DROP to plugs</text>' % (X(D[0]), Y(D[1]), X(D[0]) - 13, Y(D[1]) + 4))
svg.append('<text x="203" y="790" class="edge" text-anchor="middle">FRONT EDGE (flippers)</text>')
svg.append('<text x="-14" y="380" class="edge" text-anchor="middle" transform="rotate(-90 -14 380)">RIGHT EDGE (shooter side)</text>')
svg.append('<text x="420" y="380" class="edge" text-anchor="middle" transform="rotate(90 420 380)">LEFT EDGE</text>')
svg.append('<text x="203" y="-12" class="edge" text-anchor="middle">BACK EDGE</text>')
svg.append("</svg>")
SVG = "\n".join(svg)
GROUPS = [("Left flipper", ["LF+", "LF-"]), ("Right flipper", ["RF+", "RF-"]),
          ("Pop bumpers", ["PA+", "PA-", "PB+", "PB-", "PC+", "PC-", "swPA", "swPA gnd", "swPB", "swPB gnd", "swPC", "swPC gnd", "A>pops", "G>pops"]),
          ("Slingshots", ["SL+", "SL-", "SR+", "SR-", "swSL", "swSL gnd", "swSR", "swSR gnd", "SL jumper sig", "SL jumper gnd", "SR jumper sig", "SR jumper gnd"]),
          ("Saucer", ["SA+", "SA-", "irSA", "irSA 3.3V", "irSA gnd"]),
          ("Ball release, trough and shooter sensors", ["RL+", "RL-", "irT1", "irT1 3.3V", "irT1 gnd", "irT2", "irT2 3.3V", "irT2 gnd", "irT3", "irT3 3.3V", "irT3 gnd", "irSH", "irSH 3.3V", "irSH gnd", "P>trough", "N>trough"]),
          ("Top lanes I S U", ["irI", "irI 3.3V", "irI gnd", "irS", "irS 3.3V", "irS gnd", "irU", "irU 3.3V", "irU gnd", "P>lanes", "N>lanes"]),
          ("C and Y targets", ["swC", "swC gnd", "swY", "swY gnd"]),
          ("Ramp sensor", ["irR", "irR 3.3V", "irR gnd"]),
          ("Spinner sensor", ["spin", "spin +5", "spin gnd"]),
          ("Disc motor", ["DM+", "DM-"]),
          ("Hub feeds to the plugs", ["A feed", "G feed", "P feed", "N feed", "V feed", "K feed"])]
byl = {w[0]: w for w in W}
allg = sum([g[1] for g in GROUPS], [])
assert sorted(allg) == sorted(byl), set(byl) ^ set(allg)
COL = {"red 16": ("Red 16 AWG", "#c8102e"), "black 16": ("Black 16 AWG", "#2a2a2a"), "blue": ("Cat6 blue", "#1f5fbf"), "brown": ("Cat6 brown", "#7a4a1e"),
       "orange": ("Cat6 orange", "#e07b00"), "orange-white": ("Cat6 orange-white", "#f0b060"), "brown-white": ("Cat6 brown-white", "#b08860")}
REN = {"hub popA24": "pops hub (+24)", "hub popG": "pops hub (gnd)", "hub laneP": "lanes hub (3.3 V)", "hub laneN": "lanes hub (gnd)",
       "hub trP": "trough hub (3.3 V)", "hub trN": "trough hub (gnd)"}
def short(s):
    s = REN.get(s, s)
    return s.replace(" coil+switch", "").replace(" IR", " sensor").replace(" switches", " switch").replace("pin ", "")
rows = []
for gi, (g, labs) in enumerate(GROUPS):
    rows.append('<tbody><tr class="gh"><th colspan="5">%s <span class="cnt">%d wires</span></th></tr>' % (html.escape(g), len(labs)))
    for l in labs:
        lab_, a, b, kind, L, path = byl[l]
        cname, chex = COL[kind]
        rid = "w-" + "".join(c if c.isalnum() else "-" for c in l)
        rows.append('<tr><td><input type="checkbox" id="%s" aria-label="%s done"></td><td class="lab">%s</td><td>%s &rarr; %s</td><td class="nw"><span class="sw" style="--c:%s"></span>%s</td><td class="len">%d"</td></tr>'
                    % (rid, html.escape(l), html.escape(l), html.escape(short(a)), html.escape(short(b)), chex, cname, math.ceil(cut(L) / 25.4)))
    rows.append("</tbody>")
ROWS = "\n".join(rows)
totals = {}
for w in W: totals[w[3]] = totals.get(w[3], 0) + cut(w[4])
TOT = "".join('<li><span class="sw" style="--c:%s"></span>%s <b>%d ft</b></li>' % (COL[k][1], COL[k][0], math.ceil(v / 304.8)) for k, v in sorted(totals.items(), key=lambda kv: -kv[1]))
HUBTAB = [
 ("A", "Coil +24 V", "tray A A: two 5-way, red jumper", "C1 feed, sling L, sling R, saucer, release, disc motor, link to pops hub (1 spare)"),
 ("G", "Switch ground", "tray G G: two 5-way, brown jumper", "S1-1 feed, sling L, sling R, target C, target Y, link to pops hub (2 spare)"),
 ("P", "Sensor 3.3 V", "tray P N, left 5-way", "S2-1 feed, saucer sensor, ramp sensor, link to lanes hub, link to trough hub"),
 ("N", "Sensor ground", "tray P N, right 5-way", "S2-2 feed, saucer sensor, ramp sensor, link to lanes hub, link to trough hub"),
 ("V", "+5 V", "tray V K, left 5-way", "L1 feed, spinner sensor, spares for the lights"),
 ("K", "Ground for +5 V parts", "tray V K, right 5-way", "L3 feed, spinner sensor, spares for the lights"),
 ("pops", "Just in front of the upper cross run, below pop C", "tray pops: two 5-way", "+24 V: link from A, pops A, B, C. Ground: link from G, pop switches A, B, C"),
 ("lanes", "Top lanes", "tray lanes: two 5-way", "3.3 V and ground: link from P / N, lanes I, S, U"),
 ("trough", "Centre, behind the drain (own branch from the front-right run)", "tray trough: two 5-way", "3.3 V and ground: link from P / N, trough 1, 2, 3, shooter"),
]
HUBROWS = "".join("<tr><td class='lab'>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % h for h in HUBTAB)
PLUGS = [("S1", "1 switch gnd (hub G) · 2 sling L · 3 sling R · 4 pop A · 5 pop B · 6 pop C · 7 target C · 8 target Y · 9 lane I · 10 lane S"),
         ("S2", "1 3.3 V (hub P) · 2 sensor gnd (hub N) · 3 lane U · 4 shooter · 5 saucer · 6 ramp · 7 trough 1 · 8 trough 2 · 9 trough 3 · 10 spinner"),
         ("C", "1 +24 V (hub A) · 2 flipper L · 3 flipper R · 4 sling L · 5 sling R · 6 pop A · 7 pop B · 8 pop C · 9 saucer · 10 release"),
         ("L", "1 +5 V (hub V) · 2 LED data (later) · 3 gnd (hub K) · 4 disc motor · 5 flipper L +24 V · 6 flipper R +24 V · 7-10 spare")]
PLUGROWS = "".join("<tr><td class='lab'>%s</td><td>%s</td></tr>" % p for p in PLUGS)
page = open(os.path.join(S, "page_src.html"), encoding="utf-8").read()
for k, v in {"%%SVG%%": SVG, "%%ROWS%%": ROWS, "%%TOT%%": TOT, "%%HUBROWS%%": HUBROWS, "%%PLUGROWS%%": PLUGROWS,
             "%%NWIRES%%": str(len(W)), "%%NTIES%%": str(len(T2) + 4), "%%NTRUNK%%": str(len(T2)), "%%NHUB%%": str(len(TRAYS))}.items():
    page = page.replace(k, v)
os.makedirs(r"C:\source\pinball\artifacts\harness", exist_ok=True)
open(r"C:\source\pinball\artifacts\harness\harness.html", "w", encoding="utf-8").write(page)
print("ok", len(page))
