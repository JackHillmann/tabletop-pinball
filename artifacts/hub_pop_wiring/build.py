"""Builds the 'Hubs + Pop Wiring' click-through guide: step images (img/*.png) + steps.json for page_src.html.
python artifacts/hub_pop_wiring/build.py
Inputs: artifacts/harness/{harness.pkl, obs.pkl, trays.py} (run harness.py first), stl/hub_tray_*.stl.
All maps are drawn as seen UNDER the flipped playfield: u = 406 - x (left edge on the viewer's right), v = y (front at the bottom).
"""
import json, math, os, pickle, sys
from fractions import Fraction
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon as MPoly
from matplotlib import patheffects as pe
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
HARN = os.path.join(ROOT, "artifacts", "harness"); sys.path.insert(0, HARN)
from trays import TRAYS, foot, TW
IMG = os.path.join(HERE, "img"); os.makedirs(IMG, exist_ok=True)
W, TR, HUBS, D, ST, DEV, T2, HM, HP = pickle.load(open(os.path.join(HARN, "harness.pkl"), "rb"))
OBS = pickle.load(open(os.path.join(HARN, "obs.pkl"), "rb"))
BYL = {w[0]: w for w in W}
def cut(mm): return int(math.ceil((mm * 1.1 + 100) / 50.0) * 50)
def cin(label): return round(cut(BYL[label][4]) / 25.4)
def inch(mm):
    f = Fraction(round(mm / 25.4 * 8), 8); w = int(f); r = f - w
    return ("%d" % w if w else "") + ((" " if w else "") + "%d/%d" % (r.numerator, r.denominator) if r else "") + '"'
U = lambda x: 406 - x

# ---------------- colours
C = dict(board="#ead9b8", boardedge="#8a6d45", obs="#c9bfb0", obstext="#6b5f50", trunk="#d9a0a0", mount="#9db7d8",
         tray="#3a3d42", trayhi="#f28c28", wago="#f4f4f4", lever="#e07b00", red="#c8102e", black="#222222", blue="#2f6fd0",
         brown="#8b5a2b", orange="#e07b00", orw="#f0b060", brw="#b08860", ink="#1d1f22", muted="#6b6f76", drop="#222")
WC = {"red 16": C["red"], "black 16": C["black"], "blue": C["blue"], "brown": C["brown"], "orange": C["orange"],
      "orange-white": C["orw"], "brown-white": C["brw"]}

def WN(k):  # display name: 16 AWG = red/black only; everything else = one single Cat6 wire
    return k.replace(" 16", " 16 AWG") if " 16" in k else "Cat6 " + k

# ---------------- mounts (numbering = harness mount map: T2 + 9 first-plan hub spots, sorted by (y, -x))
HUBSPOTS = [(268, 345), (300, 345), (268, 298), (300, 298), (326, 345), (326, 298), (85, 470), (256, 700), (360, 125)]
MPTS = sorted(list(T2) + HUBSPOTS, key=lambda p: (p[1], -p[0]))
MNUM = {p: i for i, p in enumerate(MPTS, 1)}
MISSING = {28}                 # 11-23 photo: #28 (saucer branch) not stuck yet
REALPOS = {30: (207, 560)}     # 11-23 photo: old #30 spot used
NEWM = {"NA": (79, 524), "NB": (164, 534), "NC1": (250, 12), "NC2": (215, 100)}
PHOTO = plt.imread(os.path.join(HERE, "underside_photo_rectified.jpg"))   # 2 px/mm, viewer frame, from the photo (4-corner homography)

# ---------------- tray geometry (viewer frame)
THETA = {"-y": 180, "+y": 0, "-x": -90, "+x": 90}       # global face dir -> rotation of tray local frame in the viewer frame
def tray_xf(k):
    t = TRAYS[k]; th = math.radians(THETA[t["dir"]]); c, s = math.cos(th), math.sin(th)
    corners = [(0, -30), (TW, -30), (TW, 2.5), (0, 2.5)]
    rc = [(x * c - y * s, x * s + y * c) for x, y in corners]
    x0, y0, x1, y1 = foot(t)[0].bounds
    umin, vmin = U(x1), y0
    du = umin - min(p[0] for p in rc); dv = vmin - min(p[1] for p in rc)
    return lambda lx, ly: (lx * c - ly * s + du, lx * s + ly * c + dv), THETA[t["dir"]]
POCK = [2.4, 36.3]; PKW, PKD = 30.3, 18.8
HOLES = [(4.6, -25.4), (34.5, -25.4), (64.4, -25.4)]
LETTERS = {"A": "AA", "G": "GG", "PN": "PN", "VK": "VK", "pops": "AG", "lanes": "PN", "trough": "PN"}
FLIP = {"A", "G", "VK"}
def tray_hole_global(k):
    f, _ = tray_xf(k); u, v = f(*HOLES[1]); return (406 - u, v)
def port_xy(k, pocket, port, ly=0.0):
    """viewer coords of a Wago port entry (pocket 0/1, port 0..4 across local x)."""
    f, _ = tray_xf(k); lx = POCK[pocket] + 0.4 + 2.95 + port * 5.9; return f(lx, ly)

def draw_tray(ax, k, hi=False, wagos=False, lw=1.0, label=True, fs=9):
    f, th = tray_xf(k)
    poly = [f(*p) for p in [(0, -30), (TW, -30), (TW, 2.5), (0, 2.5)]]
    ax.add_patch(MPoly(poly, closed=True, fc=C["trayhi"] if hi else "#55595f", ec="k", lw=lw, zorder=6, alpha=1))
    for x0 in POCK:
        pk = [f(*p) for p in [(x0, -PKD), (x0 + PKW, -PKD), (x0 + PKW, 0), (x0, 0)]]
        ax.add_patch(MPoly(pk, closed=True, fc="#2b2d31" if not hi else "#c86a12", ec="none", zorder=7))
        if wagos:
            wb = [f(*p) for p in [(x0 + 0.4, -18.4), (x0 + 29.9, -18.4), (x0 + 29.9, -0.4), (x0 + 0.4, -0.4)]]
            ax.add_patch(MPoly(wb, closed=True, fc=C["wago"], ec="#999", lw=0.6, zorder=8))
            for j in range(5):
                lv = [f(*p) for p in [(x0 + 1.6 + j * 5.9, -16), (x0 + 5.6 + j * 5.9, -16), (x0 + 5.6 + j * 5.9, -4), (x0 + 1.6 + j * 5.9, -4)]]
                ax.add_patch(MPoly(lv, closed=True, fc=C["lever"], ec="none", zorder=9))
    for h in HOLES:
        u, v = f(*h); ax.add_patch(Circle((u, v), 1.7, fc="white", ec="k", lw=0.5, zorder=8))
    if label:
        rot = th + (180 if k in FLIP else 0)
        for i, ch in enumerate(LETTERS[k]):
            u, v = f(POCK[i] + PKW / 2, -25.4)
            ax.text(u, v, ch, ha="center", va="center", rotation=rot, fontsize=fs, weight="bold", color="white", zorder=9)
    # wire-side arrow
    a0 = f(TW / 2, 2.5); a1 = f(TW / 2, 9)
    ax.annotate("", a1, a0, arrowprops=dict(arrowstyle="-|>", color=C["trayhi"] if hi else "#55595f", lw=1.6), zorder=9)

def tube_xy(ax, pts, col, lw=3.2, z=5, alpha=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=z, alpha=alpha,
            path_effects=[pe.Stroke(linewidth=lw + 1.6, foreground="white"), pe.Normal()] if lw > 2 else None)

OBSLAB = {"disc_motor_mount": "disc motor", "pop_bracket#A": "pop A", "pop_bracket#B": "pop B", "pop_bracket#C": "pop C",
          "sling_bracket_right": "right sling", "sling_bracket_left": "left sling", "saucer_cup": "saucer", "ledholder spinner": "spinner LED",
          "ball_release_bracket": "ball release", "IR lane S": "lane S", "IR lane U": "lane U", "IR ramp": "ramp sensor",
          "solenoid_bracket_right": "R flipper coil", "solenoid_bracket_left": "L flipper coil", "ledholder C": "C target LED", "ledholder Y": "Y target LED"}
def base(ax, region, trays_hi=(), trays_wagos=False, show_trays=True, mounts=True, mnums=(), newm=False, labels=True, title=None, tray_fs=9):
    u0, u1, v0, v1 = region
    ax.imshow(PHOTO, extent=(0, 406, 0, 762), origin="upper", zorder=0, interpolation="bilinear")
    ax.add_patch(Rectangle((0, 0), 406, 762, fc="white", ec="none", alpha=0.12, zorder=0.5))
    seen = set()
    for n, h, z in OBS:
        if h.geom_type != "Polygon" or n.startswith("F rail"): continue
        if labels and n in OBSLAB and n not in seen and False:
            seen.add(n); c = h.centroid
            if u0 < U(c.x) < u1 and v0 < c.y < v1:
                ax.text(U(c.x), c.y, OBSLAB[n], ha="center", va="center", fontsize=7.5, color=C["obstext"], zorder=2, style="italic", clip_on=True)
    for p in TR.values():
        ax.plot([U(a) for a, b in p], [b for a, b in p], color=C["trunk"], lw=7, alpha=0.45, solid_capstyle="round", zorder=2)
    if mounts:
        for p, i in MNUM.items():
            if p in HUBSPOTS or i in MISSING: continue
            p = REALPOS.get(i, p)
            if mnums == "all" or i in mnums:
                ax.text(U(p[0]) + 11, p[1] + 11, str(i), ha="center", va="center", fontsize=7.5, weight="bold", zorder=4, clip_on=True, color="#123",
                        bbox=dict(boxstyle="round,pad=0.15", fc="#cfe0f5", ec="#6d87a8", lw=0.6))
    if newm:
        for k, p in NEWM.items():
            if newm != True and k not in newm: continue
            ax.add_patch(Rectangle((U(p[0]) - 9.5, p[1] - 9.5), 19, 19, fc="#4caf50", ec="k", lw=0.8, zorder=3))
            ax.text(U(p[0]), p[1], k, ha="center", va="center", fontsize=7, weight="bold", color="white", zorder=4)
    ax.add_patch(Circle((U(D[0]), D[1]), 6, fc="none", ec="white", lw=2, zorder=6)); ax.add_patch(Circle((U(D[0]), D[1]), 6, fc="none", ec="k", lw=1, zorder=6))
    if show_trays:
        for k in TRAYS: draw_tray(ax, k, hi=k in trays_hi, wagos=trays_wagos, fs=tray_fs)
    ax.set_xlim(u0, u1); ax.set_ylim(v0, v1); ax.set_aspect("equal"); ax.axis("off")
    if title: ax.set_title(title, fontsize=12, weight="bold", loc="left", color=C["ink"])

def edges_note(ax, region):
    u0, u1, v0, v1 = region
    ax.text((u0 + u1) / 2, v0 + 4, "FRONT edge (flippers) is down here", ha="center", va="bottom", fontsize=8, color=C["muted"], zorder=10)

def inset_overview(fig, rect, box, hi_trays=()):
    ia = fig.add_axes(rect)
    ia.add_patch(Rectangle((0, 0), 406, 762, fc=C["board"], ec=C["boardedge"], lw=1))
    for k in TRAYS:
        x0, y0, x1, y1 = foot(TRAYS[k])[0].bounds
        ia.add_patch(Rectangle((U(x1), y0), x1 - x0, y1 - y0, fc=C["trayhi"] if k in hi_trays else "#55595f", ec="none"))
    u0, u1, v0, v1 = box
    ia.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fc="none", ec=C["red"], lw=1.4))
    ia.text(203, -40, "front", ha="center", fontsize=6, color=C["muted"]); ia.text(420, 381, "left\nedge", fontsize=6, color=C["muted"], va="center")
    ia.set_xlim(-10, 470); ia.set_ylim(-60, 770); ia.set_aspect("equal"); ia.axis("off")

def save(fig, name):
    fig.savefig(os.path.join(IMG, name + ".png"), dpi=110, facecolor="white"); plt.close(fig)
    return "img/%s.png" % name

STEPS = []
def step(part, title, img, body, cuts=None, check=None):
    STEPS.append(dict(part=part, title=title, img=img, body=body, cuts=cuts or [], check=check))

# ======================================================================= PART 1: HUBS
# 1. overview
fig = plt.figure(figsize=(10, 14)); ax = fig.add_axes([0.02, 0.02, 0.96, 0.93])
base(ax, (-10, 416, -10, 772), trays_hi=list(TRAYS), title="All 7 hub trays, under the flipped playfield", mnums=())
names = {"A": "A  (coil +24 V)", "G": "G  (switch ground)", "PN": "P N  (sensor 3.3 V | ground)", "VK": "V K  (+5 V | ground)",
         "pops": "pops hub", "lanes": "lanes hub", "trough": "trough hub"}
offs = {"A": (0, 60), "G": (60, 70), "PN": (-30, -55), "VK": (-40, 55), "pops": (-70, 40), "lanes": (-85, 30), "trough": (-80, -20)}
for k in TRAYS:
    x0, y0, x1, y1 = foot(TRAYS[k])[0].bounds; cu, cv = U((x0 + x1) / 2), (y0 + y1) / 2
    ox, oy = offs[k]
    ax.annotate(names[k], (cu, cv), (cu + ox, cv + oy), fontsize=10, weight="bold", ha="center", zorder=12,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=C["trayhi"]), arrowprops=dict(arrowstyle="-", color=C["trayhi"], lw=1.4))
ax.text(U(250) - 10, 420, "drop to the plugs", fontsize=9, ha="left", va="center", zorder=12, weight="bold")
ax.text(203, -6, "FRONT edge (flippers)", ha="center", va="top", fontsize=10, color=C["muted"])
ax.text(412, 381, "LEFT edge", rotation=90, ha="left", va="center", fontsize=10, color=C["muted"])
ax.text(-6, 381, "right edge (shooter)", rotation=90, ha="right", va="center", fontsize=10, color=C["muted"])
img = save(fig, "h01_overview")
step("Hubs", "The plan: 7 hub trays", img,
     ["Every shared wire (coil +24 V, switch ground, sensor 3.3 V and ground, +5 V and ground) joins the others in a <b>5-way Wago</b> sitting in a <b>printed tray</b> screwed to the underside. The tray holds the Wagos still and keeps every lever free.",
      "4 trays sit together near the middle (the <b>hub station</b>: A, G, P N, V K). 3 more sit next to the parts they serve: <b>pops</b>, <b>lanes</b>, <b>trough</b>.",
      "Each tray has its letters raised on it, and a wire side (the arrow) that faces the nearest wire run.",
      "<b>You need:</b> the 7 printed trays, 14 five-way Wagos (221-415), 21 × #4 × 1/2\" pan head screws, a tape measure, and scraps for 2 short jumpers (red 16 AWG + Cat6 brown).",
      "<b>Wire key:</b> <b>16 AWG red / black</b> is ONLY for coil power (red = +24 V in, black = coil return to plug C). <b>Everything else is one single Cat6 wire</b> pulled out of the cable (never a twisted pair): <b>brown</b> = ground, <b>blue</b> = switch/sensor signal, <b>orange</b> = 3.3 V, <b>orange-white</b> = +5 V, <b>brown-white</b> = +5 V ground. Cat6 goes into the 5-way Wagos the same way: strip 7/16\", push in, lever down."])

# 2. print
import trimesh, pyvista as pv
pl = pv.Plotter(off_screen=True, window_size=(1500, 820), shape=(2, 3)); pl.set_background("white")
for i, (n, cnt) in enumerate([("AA", 1), ("GG", 1), ("PN", 3), ("VK", 1), ("AG", 1)]):
    pl.subplot(i // 3, i % 3)
    m = trimesh.load(os.path.join(ROOT, "stl", "hub_tray_%s.stl" % n))
    pl.add_mesh(pv.wrap(m), color="#3b3e44", specular=0.35, smooth_shading=False)
    pl.add_text("hub_tray_%s.stl   x %d" % (n, cnt), font_size=13, color="black", position="upper_left")
    pl.camera_position = [(34.5, -95, 95), (34.5, -12, 3), (0, 0, 1)]
pl.subplot(1, 2); pl.add_text("7 trays, one A1 mini plate\nblack, plate side down,\nno supports", font_size=14, color="black", position="upper_left")
pl.screenshot(os.path.join(IMG, "h02_print.png")); pl.close()
step("Hubs", "Print the trays (tonight)", "img/h02_print.png",
     ["Print from <code>stl/</code>: <b>hub_tray_AA</b> ×1, <b>hub_tray_GG</b> ×1, <b>hub_tray_PN</b> ×3, <b>hub_tray_VK</b> ×1, <b>hub_tray_AG</b> ×1.",
      "All 7 fit on one A1 mini plate. Black PETG or PLA, flat plate side down, <b>no supports</b> (the hooks only overhang 0.9 mm).",
      "Each tray is the same Wago pocket as your cabinet power hub: a springy finger at each end clicks over the Wago, and the levers stay free.",
      "When they're done, push one Wago into one pocket to feel the click before you screw anything down."])

# 3-9. place each tray
REG_ST = (U(395), U(40), 255, 420)
PLACE = [
 ("G", "Tray G at the hub station", "station", "Wire side faces the FRONT edge (down to the cross run). Long edge parallel to the front edge. It sits on the left-edge side of the big disc hole (on your right), just above the cross run."),
 ("A", "Tray A at the hub station", "station", "Wire side faces the FRONT edge (down to the cross run). Long edge parallel to the front edge. It sits just on the right-edge side of the spine, above the cross run."),
 ("PN", "Tray P N at the hub station", "station", "Wire side faces the BACK (up toward the cross run). Long edge parallel to the front edge. It sits below the cross run, between the two slings."),
 ("VK", "Tray V K at the hub station", "station", "Long edge parallel to the SIDE edges. Wire side faces the LEFT edge (toward tray A). It sits near the right edge, above the cross run."),
 ("pops", "Pops tray", (U(300), U(40), 380, 600), "Wire side faces the BACK (up toward the upper cross run). Long edge parallel to the front edge. It sits between the big disc hole and the upper cross run."),
 ("lanes", "Lanes tray", (U(340), U(180), 610, 762), "Wire side faces the LEFT edge (on your right), toward the lane run. Long edge parallel to the side edges."),
 ("trough", "Trough tray (+ 2 new mounts)", (U(330), U(130), 0, 230), "Wire side faces the FRONT edge. Long edge parallel to the front edge. It sits in the open area behind the drain, between the flippers, clear of the right flipper crank's swing. Also stick 2 new tie mounts for its wire branch: <b>NC1</b> at UP 1/2\", IN 9 7/8\" and <b>NC2</b> at UP 3 7/8\", IN 8 1/2\"."),
]
for i, (k, title, reg, orient) in enumerate(PLACE):
    region = REG_ST if reg == "station" else reg
    fig = plt.figure(figsize=(13, 7.6)); ax = fig.add_axes([0.01, 0.02, 0.8, 0.9])
    base(ax, region, trays_hi=[k], mnums="all", title=title, tray_fs=11, newm=["NC1", "NC2"] if k == "trough" else False)
    gx, gy = tray_hole_global(k)
    ax.add_patch(Circle((U(gx), gy), 4.5, fc="none", ec=C["red"], lw=2.2, zorder=12))
    u0, u1, v0, v1 = region
    tx = U(gx) + (75 if U(gx) < (u0 + u1) / 2 else -75); ty = gy + (48 if gy < (v0 + v1) / 2 else -48)
    ax.annotate("MIDDLE screw hole\nUP %s from the front edge\nIN %s from the left edge" % (inch(gy), inch(gx)), (U(gx), gy), (tx, ty),
                fontsize=11, weight="bold", ha="center", va="center", zorder=13,
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=C["red"], lw=1.4), arrowprops=dict(arrowstyle="->", color=C["red"], lw=1.6))
    edges_note(ax, region)
    inset_overview(fig, [0.82, 0.3, 0.17, 0.6], region, hi_trays=[k])
    img = save(fig, "h%02d_place_%s" % (3 + i, k))
    others = ""
    step("Hubs", title, img,
         ["Measure to the spot and mark it: <b>UP %s</b> from the front edge, <b>IN %s</b> from the left edge (the left edge is on your right with the board flipped)." % (inch(gy), inch(gx)),
          orient + others,
          "Hold the tray with its middle hole on the mark, then drive a <b>#4 × 1/2\" pan head</b> through each of the 3 holes. If a tie mount is in the way, slide the tray a few mm clear; nothing here needs better than 1/8\".",
          {"A": "The A A letters read upright from the front edge.", "G": "The G G letters read upright from the front edge.", "PN": "The P N letters read upright from the front edge.",
           "VK": "The letters run along the tray (V toward the back, K toward the front).", "pops": "The A G letters read upright from the front edge: A on your left, G on your right.",
           "lanes": "The letters run along the tray (P toward the back, N toward the front).", "trough": "This is a P N tray turned around, so its letters read upside down from the front: P is on your right, N on your left."}[k]])

# 10. snap wagos + jumpers (3D)
pl = pv.Plotter(off_screen=True, window_size=(1500, 900)); pl.set_background("white")
m = trimesh.load(os.path.join(ROOT, "stl", "hub_tray_AA.stl")); pl.add_mesh(pv.wrap(m), color="#3b3e44", specular=0.3)
for x0 in POCK:
    pl.add_mesh(pv.Box(bounds=(x0 + 0.4, x0 + 29.9, -18.4, -0.4, 3.0, 11.1)), color="#f2f2f2", specular=0.2)
    for j in range(5):
        pl.add_mesh(pv.Box(bounds=(x0 + 1.6 + j * 5.9, x0 + 5.6 + j * 5.9, -16, -4, 11.1, 12.4)), color="#e07b00")
        pl.add_mesh(pv.Cylinder(center=(x0 + 3.35 + j * 5.9, -0.2, 6.2), direction=(0, 1, 0), radius=1.6, height=0.6), color="#222222")
# jumper: pocket 1 port 5 -> pocket 2 port 1
pa = (POCK[0] + 3.35 + 4 * 5.9, 0, 6.2); pb = (POCK[1] + 3.35, 0, 6.2)
jp = np.array([pa, (pa[0], 8, 6.2), ((pa[0] + pb[0]) / 2, 14, 6.5), (pb[0], 8, 6.2), pb])
pl.add_mesh(pv.Spline(jp, 60).tube(radius=1.5), color="#c8102e")
fp = (POCK[0] + 3.35, 0, 6.2)
pl.add_mesh(pv.Spline(np.array([fp, (fp[0], 12, 6.2), (fp[0] - 3, 30, 5.5)]), 40).tube(radius=1.5), color="#c8102e")
pl.add_point_labels([[52, 22, 12], [6, 30, 10], [17, -30, 14], [51, -30, 14]],
                    ["3\" jumper: inner ports", "feed (next steps)", "Wago 1", "Wago 2"], font_size=20, text_color="black",
                    shape_opacity=0.8, point_size=1, always_visible=True)
pl.camera_position = [(34.5, 75, 95), (34.5, -6, 4), (0, 0, 1)]
pl.screenshot(os.path.join(IMG, "h10_wagos.png")); pl.close()
step("Hubs", "Snap in all 14 Wagos, then 2 jumpers", "img/h10_wagos.png",
     ["Push a 5-way Wago into every pocket, <b>wire openings facing AWAY from the letters</b> (toward the open lip edge = the arrow side), until both end fingers click over it. 14 Wagos: 2 per tray.",
      "<b>Tray A:</b> cut a 3\" piece of <b>red 16</b>, strip 7/16\" (11 mm) at both ends, and join the two Wagos through their <b>inner</b> ports (the two ports nearest each other). <b>Tray G:</b> same with a 3\" piece of <b>Cat6 brown</b>.",
      "Those jumpers make each pair one big hub: tray A is 8 free ports of +24 V, tray G is 8 free ports of switch ground.",
      "No jumper on P N, V K, pops, lanes or trough: their two Wagos carry different things."])

# 11. port plan
PORTS = {
 "A": (["A feed", "A>pops", "DM+", "SA+", "jumper"], ["jumper", "SL+", "SR+", "RL+", "spare"]),
 "G": (["G feed", "G>pops", "swC gnd", "swY gnd", "jumper"], ["jumper", "swSL gnd", "swSR gnd", "spare", "spare"]),
 "PN": (["P feed", "P>lanes", "P>trough", "irSA 3.3V", "irR 3.3V"], ["N feed", "N>lanes", "N>trough", "irSA gnd", "irR gnd"]),
 "VK": (["V feed", "spin +5", "spare", "spare", "spare"], ["K feed", "spin gnd", "spare", "spare", "spare"]),
 "pops": (["A>pops", "PA+", "PB+", "PC+", "spare"], ["G>pops", "swPA gnd", "swPB gnd", "swPC gnd", "spare"]),
 "lanes": (["P>lanes", "irI 3.3V", "irS 3.3V", "irU 3.3V", "spare"], ["N>lanes", "irI gnd", "irS gnd", "irU gnd", "spare"]),
 "trough": (["P>trough", "irT1 3.3V", "irT2 3.3V", "irT3 3.3V", "irSH 3.3V"], ["N>trough", "irT1 gnd", "irT2 gnd", "irT3 gnd", "irSH gnd"]),
}
NOW = {"A feed", "A>pops", "G feed", "G>pops", "P feed", "N feed", "V feed", "K feed", "P>lanes", "N>lanes", "P>trough", "N>trough",
       "PA+", "PB+", "PC+", "swPA gnd", "swPB gnd", "swPC gnd", "jumper"}
def portcol(lbl):
    if lbl == "spare": return "#d8d8d8"
    if lbl == "jumper": return "#888888"
    if lbl in ("spin gnd", "K feed"): return C["brw"]
    if lbl in ("spin +5", "V feed"): return C["orw"]
    if "gnd" in lbl or lbl.startswith(("G", "N")): return C["brown"]
    if "3.3V" in lbl or lbl.startswith("P"): return C["orange"] if not lbl.startswith(("PA", "PB", "PC")) else C["red"]
    return C["red"]
fig = plt.figure(figsize=(12, 11)); ax = fig.add_axes([0.01, 0.01, 0.98, 0.95]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 100)
ax.set_title("What goes in every port (dark = this guide, grey = later mechanisms)", fontsize=13, weight="bold", loc="left")
TT = {"A": "Tray A (+24 V)", "G": "Tray G (switch ground)", "PN": "Tray P N (station)", "VK": "Tray V K", "pops": "Pops tray: A side | G side",
      "lanes": "Lanes tray: P | N", "trough": "Trough tray: P | N"}
for r, k in enumerate(["A", "G", "PN", "VK", "pops", "lanes", "trough"]):
    y = 92 - r * 13.2
    ax.text(0.5, y + 4.6, TT[k], fontsize=11, weight="bold")
    for wi, plist in enumerate(PORTS[k]):
        x0 = 1 + wi * 49.5
        ax.add_patch(FancyBboxPatch((x0, y - 3.4), 47.5, 6.8, boxstyle="round,pad=0.25", fc="#f6f6f6", ec=C["lever"], lw=1.6))
        ax.text(x0 + 0.6, y + 2.6, LETTERS[k][wi], fontsize=8, weight="bold", color=C["lever"])
        for j, lbl in enumerate(plist):
            px = x0 + 1.6 + j * 9.2
            col = portcol(lbl); now = lbl in NOW
            ax.add_patch(Rectangle((px, y - 2.6), 8.6, 5.2, fc=col, ec="none", alpha=1.0 if now or lbl in ("spare",) else 0.35))
            ax.text(px + 4.3, y, lbl, ha="center", va="center", fontsize=7.2, weight="bold", color="white" if lbl not in ("spare",) else "#666")
img = save(fig, "h11_ports")
step("Hubs", "Port plan (keep this open)", img,
     ["This is the whole system: every port on every tray and what lands in it. Dark ports get a wire in this guide. Faded ports are for the slings, saucer, release, disc motor, targets, lanes and trough later.",
      "<b>Port order doesn't change how it works</b> (every port of a Wago is the same joint), but keeping to this plan makes later steps and fault-finding easy.",
      "The labels are the harness names, the same ones on the harness map and cut list."])

# 12-17. feeds
def path_view(label):
    return [(U(x), y) for x, y in BYL[label][5]]
def hub_face_point(k):
    t = TRAYS[k]; x0, y0, x1, y1 = foot(t)[0].bounds
    if t["dir"] == "-y": return ((x0 + x1) / 2, y0)
    if t["dir"] == "+y": return ((x0 + x1) / 2, y1)
    if t["dir"] == "-x": return (x0, (y0 + y1) / 2)
    return (x1, (y0 + y1) / 2)
HUBTRAY = {"A": ("A", 0), "G": ("G", 0), "P": ("PN", 0), "N": ("PN", 1), "V": ("VK", 0), "K": ("VK", 1),
           "popA24": ("pops", 0), "popG": ("pops", 1), "laneP": ("lanes", 0), "laneN": ("lanes", 1), "trP": ("trough", 0), "trN": ("trough", 1)}
def hub_leg(hub, label):
    """viewer points from a Wago port, straight out of the tray's wire side, round to the hub's trunk point."""
    k, pk = HUBTRAY[hub]; plist = PORTS[k][pk]; port = plist.index(label) if label in plist else 0
    p0 = port_xy(k, pk, port, 0.0); p1 = port_xy(k, pk, port, 9.0); hn = (U(HUBS[hub][0]), HUBS[hub][1])
    corner = (p1[0], hn[1]) if TRAYS[k]["dir"] in ("-x", "+x") else (hn[0], p1[1])
    return [p0, p1, corner, hn]
def wire_route(ax, label, col, start_hub=None, end_hub=None, lw=3.4, off=0.0):
    pts = path_view(label)
    if start_hub: pts = hub_leg(start_hub, label) + pts[1:]
    if end_hub: pts = pts[:-1] + hub_leg(end_hub, label)[::-1]
    pts = [(a + off, b + off) for a, b in pts]
    tube_xy(ax, pts, col, lw=lw, z=10)
    return pts
PLUGS = ["S1", "S2", "C", "L"]
def plug_inset(fig, rect, hi):
    """hi: list of (plug, pin, colour)."""
    ia = fig.add_axes(rect); ia.axis("off"); ia.set_xlim(0, 100); ia.set_ylim(0, 30)
    ia.text(50, 28, "Plugs on the floor bracket (left wall on the left)", ha="center", va="top", fontsize=8, weight="bold")
    for i, p in enumerate(PLUGS):
        x0 = 2 + i * 24.5
        ia.add_patch(Rectangle((x0, 4), 22.5, 13, fc="#2e7d32", ec="k", lw=0.8))
        ia.text(x0 + 11.25, 20, p, ha="center", fontsize=9, weight="bold")
        for n in range(1, 11):
            px = x0 + 1.4 + (n - 1) * 2.1
            h = [c for (pp, nn, c) in hi if pp == p and nn == n]
            ia.add_patch(Rectangle((px, 6), 1.5, 9, fc=h[0] if h else "#cfd8cf", ec="none"))
            if h: ia.text(px + 0.75, 1.5, str(n), ha="center", fontsize=7, weight="bold", color=h[0])
FEEDS = [("A feed", "A", "C", 1, "red 16", "Tray A, Wago with the jumper", "+24 V for every coil except the flippers"),
         ("G feed", "G", "S1", 1, "brown", "Tray G", "ground for all the contact switches"),
         ("P feed", "P", "S2", 1, "orange", "Tray P N, the P Wago", "3.3 V for all the IR sensors"),
         ("N feed", "N", "S2", 2, "brown", "Tray P N, the N Wago", "ground for all the IR sensors"),
         ("V feed", "V", "L", 1, "orange-white", "Tray V K, the V Wago", "+5 V for the spinner sensor (and the lights later)"),
         ("K feed", "K", "L", 3, "brown-white", "Tray V K, the K Wago", "ground for the +5 V parts")]
for i, (lab, hub, plug, pin, kind, where, what) in enumerate(FEEDS):
    fig = plt.figure(figsize=(12, 8.2)); ax = fig.add_axes([0.01, 0.13, 0.98, 0.8])
    region = (U(395), U(40), 255, 440)
    base(ax, region, trays_hi=[HUBTRAY[hub][0]], trays_wagos=True, mnums="all", title="%s  (%s)" % (lab, WN(kind)))
    pts = wire_route(ax, lab, WC[kind], start_hub=hub)
    ax.annotate("cut %d\"" % cin(lab), pts[len(pts) // 2], (pts[len(pts) // 2][0] - 40, pts[len(pts) // 2][1] + 25), fontsize=12, weight="bold",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=WC[kind], lw=1.6), arrowprops=dict(arrowstyle="-", color=WC[kind]), zorder=14)
    ax.text(U(250) - 10, 428, "DROP", fontsize=10, weight="bold", zorder=14)
    edges_note(ax, region)
    plug_inset(fig, [0.25, 0.0, 0.5, 0.13], [(plug, pin, WC[kind])])
    img = save(fig, "h%02d_feed_%s" % (12 + i, hub))
    step("Hubs", "Feed %s → plug %s pin %d" % (hub, plug, pin), img,
         ["Hub %s carries %s. This one wire brings it from the plug." % (hub, what),
          "Cut <b>%d\" of %s</b>. Strip 7/16\" (11 mm) at the hub end only. Tape-flag the far end <b>\"%s\"</b>." % (cin(lab), WN(kind), lab.split()[0] + " " + plug + "-" + str(pin)),
          "Push it into <b>%s</b> (port shown on the port plan), lever down." % where,
          "Run it to the nearest run, along it to the spine, and up the spine to the <b>drop</b>. Leave the rest hanging at the drop: it goes into <b>%s pin %d</b> later, when the plug end gets trimmed and stripped, like the flipper wires." % (plug, pin)],
         cuts=[(lab, cin(lab), kind)])

# 18-20. links
LINKS = [("Links to the pops tray", ["A>pops", "G>pops"], ["A", "G"], ["popA24", "popG"], (U(395), U(40), 255, 520)),
         ("Links to the lanes tray", ["P>lanes", "N>lanes"], ["P", "N"], ["laneP", "laneN"], (U(395), U(60), 255, 762)),
         ("Links to the trough tray", ["P>trough", "N>trough"], ["P", "N"], ["trP", "trN"], (U(400), U(60), 0, 400))]
for i, (title, labs, h1, h2, region) in enumerate(LINKS):
    fig = plt.figure(figsize=(12, 10)); ax = fig.add_axes([0.01, 0.02, 0.98, 0.92])
    his = list({HUBTRAY[h][0] for h in h1 + h2})
    base(ax, region, trays_hi=his, trays_wagos=True, mnums="all", title=title)
    for j, lab in enumerate(labs):
        kind = BYL[lab][3]; pts = wire_route(ax, lab, WC[kind], start_hub=h1[j], end_hub=h2[j], lw=3.0, off=3.2 * j)
        q = pts[len(pts) // 2 + j]
        ax.annotate("%s  %d\"" % (lab, cin(lab)), q, (q[0] + (-60 if j == 0 else 60), q[1] + 30), fontsize=11, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=WC[kind], lw=1.6), arrowprops=dict(arrowstyle="-", color=WC[kind]), zorder=14)
    edges_note(ax, region)
    img = save(fig, "h%02d_links_%d" % (18 + i, i))
    k1 = [BYL[l][3] for l in labs]
    step("Hubs", title, img,
         ["Cut <b>%s: %d\" %s</b> and <b>%s: %d\" %s</b>. Strip 7/16\" at both ends." % (labs[0], cin(labs[0]), WN(k1[0]), labs[1], cin(labs[1]), WN(k1[1])),
          "Each one goes from its station hub to the matching side of the far tray: %s → %s, %s → %s." % (h1[0], {"popA24": "pops A side", "laneP": "lanes P", "trP": "trough P"}[h2[0]], h1[1], {"popG": "pops G side", "laneN": "lanes N", "trN": "trough N"}[h2[1]]),
          "Run them together along the runs shown and zip-tie them at each tie mount you pass. Don't cinch hard yet: more wires join these runs later."],
         cuts=[(l, cin(l), BYL[l][3]) for l in labs])

# 21. beep check
step("Hubs", "Beep check (power off)", None,
     ["Machine unplugged. <b>Pull the 4 green plugs out of the floor bracket</b> (otherwise the cabinet electronics can make false beeps between hubs). Meter on continuity.",
      "<b>Make a test lead:</b> a 4\" scrap of Cat6, strip 7/16\" at one end and 1/2\" at the other. Push the 7/16\" end into a <b>free port</b> of the Wago you're checking, lever down. The meter probe goes on its bare far end (probe tips don't reach into a Wago). Move it Wago to Wago.",
      "<b>Other probe:</b> the screw of the plug pin the feed is wired to (C-1, S1-1, S2-1, S2-2, L-1, L-3).",
      "<table class='beep'><tr><th>Plug pin</th><th>Should beep at</th></tr>"
      "<tr><td>A feed (C-1)</td><td>both Wagos of tray A, and the pops tray A side</td></tr>"
      "<tr><td>G feed (S1-1)</td><td>both Wagos of tray G, and the pops tray G side</td></tr>"
      "<tr><td>P feed (S2-1)</td><td>P at the station, lanes P, trough P</td></tr>"
      "<tr><td>N feed (S2-2)</td><td>N at the station, lanes N, trough N</td></tr>"
      "<tr><td>V feed (L-1)</td><td>V only</td></tr><tr><td>K feed (L-3)</td><td>K only</td></tr></table>",
      "Then the opposite: A feed against G, P, N, V and K must <b>not</b> beep, and P against N must not beep. If anything beeps that shouldn't, stop and find the crossed wire in that tray.",
      "Take the test lead out when you're done: those ports are needed later."],
     check=True)

# ======================================================================= PART 2: POPS
REG_P = (U(300), U(20), 395, 640)
# 22. new mounts
fig = plt.figure(figsize=(12, 9)); ax = fig.add_axes([0.01, 0.02, 0.98, 0.92])
base(ax, REG_P, trays_hi=["pops"], mnums="all", newm=["NA", "NB"], title="2 new tie mounts for the pop coil Wagos")
for k, p in [(k, NEWM[k]) for k in ("NA", "NB")]:
    ax.annotate("%s\nUP %s\nIN %s" % (k, inch(p[1]), inch(p[0])), (U(p[0]), p[1]), (U(p[0]) + (-38 if k == "NA" else 38), p[1] + 35), fontsize=11, weight="bold",
                ha="center", bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#2e7d32", lw=1.4), arrowprops=dict(arrowstyle="->", color="#2e7d32", lw=1.5), zorder=14)
edges_note(ax, REG_P)
img = save(fig, "p01_mounts")
step("Pops", "Before the pop wiring: 2 new tie mounts", img,
     ["The pops must be built first (pop guide steps 2 to 12: everything except the wires).",
      "Stick 2 more 3/4\" mounts, each with a #4 × 1/2\" pan head through the centre: <b>NA</b> at UP %s, IN %s (just in front of pop A's coil bracket) and <b>NB</b> at UP %s, IN %s (in front of pop B's)." % (inch(524), inch(79), inch(534), inch(164)),
      "Pop C's Wagos use <b>mount 24</b>, which is already right in front of its bracket.",
      "The coil Wagos get zip-tied flat onto these. Never leave them hanging: the coil kicks every time the pop fires."])

# 23-25. coil splices
def splice_fig(pop, mount_name, mpos, plus, minus, pin):
    fig = plt.figure(figsize=(13, 7.4))
    ax = fig.add_axes([0.0, 0.02, 0.45, 0.88])
    base(ax, REG_P, trays_hi=["pops"], mnums=[24], newm=True, labels=True, title="Pop %s coil Wagos on %s" % (pop, mount_name))
    ax.add_patch(Circle((U(mpos[0]), mpos[1]), 14, fc="none", ec=C["red"], lw=2.2, zorder=14))
    b = fig.add_axes([0.47, 0.04, 0.52, 0.86]); b.set_xlim(0, 100); b.set_ylim(0, 100); b.axis("off")
    b.add_patch(Rectangle((4, 55), 20, 34, fc="#b87333", ec="k", lw=1.2)); b.text(14, 72, "POP %s\nCOIL" % pop, ha="center", va="center", color="white", weight="bold", fontsize=11)
    def wg(x, y):
        b.add_patch(FancyBboxPatch((x - 7, y - 5), 14, 10, boxstyle="round,pad=0.4", fc="#f4f4f4", ec=C["lever"], lw=2))
        for j in range(3): b.add_patch(Rectangle((x - 5.5 + j * 4, y + 1), 3, 2.6, fc=C["lever"]))
    W1, W2 = (38, 82), (38, 62)
    b.plot([24, 31], [82, 82], color="#d42020", lw=1.6); b.plot([24, 31], [62, 62], color="#d42020", lw=1.6)
    b.text(27.5, 86, "coil leads", fontsize=9, ha="center")
    wg(*W1); wg(*W2)
    b.add_patch(Rectangle((35.5, 69), 5, 6, fc="#222", ec="k")); b.add_patch(Rectangle((35.5, 74), 5, 1.1, fc="#ddd"))
    b.plot([38, 38], [75, 77], color="#aaa", lw=1.5); b.plot([38, 38], [69, 67], color="#aaa", lw=1.5)
    b.text(42, 72, "1N5408: STRIPE toward the red Wago", fontsize=10, va="center", weight="bold")
    b.plot([45, 96], [82, 82], color=C["red"], lw=3.4); b.text(70, 85.5, "%s  red 16 AWG  cut %d\"  -> pops tray, A side" % (plus, cin(plus)), ha="center", fontsize=10.5, weight="bold", color=C["red"])
    b.plot([45, 96], [62, 62], color=C["black"], lw=3.4); b.text(70, 56.5, "%s  black 16 AWG  cut %d\"  -> drop, plug C pin %d" % (minus, cin(minus), pin), ha="center", fontsize=10.5, weight="bold")
    b.text(2, 40, "Each Wago (3-way):", fontsize=11, weight="bold")
    b.text(2, 33, "red Wago:   coil lead  +  diode STRIPE leg  +  red %s" % plus, fontsize=10.5, color=C["red"])
    b.text(2, 27, "other Wago: coil lead  +  diode plain leg  +  black %s" % minus, fontsize=10.5)
    b.text(2, 17, "Then zip-tie both Wagos flat onto %s, wires pointing at the run." % mount_name, fontsize=10.5)
    b.text(2, 11, "Either coil lead can go in either Wago: the diode sets the direction.", fontsize=10, color=C["muted"])
    return fig
for i, (pop, mname, mpos, pin) in enumerate([("A", "new mount NA", NEWM["NA"], 6), ("B", "new mount NB", NEWM["NB"], 7), ("C", "mount 24", (114, 460), 8)]):
    plus, minus = "P%s+" % pop, "P%s-" % pop
    img = save(splice_fig(pop, mname, mpos, plus, minus, pin), "p%02d_coil_%s" % (2 + i, pop))
    step("Pops", "Pop %s coil: Wagos + diode" % pop, img,
         ["Cut <b>%s: %d\" red 16 AWG</b> and <b>%s: %d\" black 16 AWG</b>. Strip 7/16\" on one end of each." % (plus, cin(plus), minus, cin(minus)),
          "Two 3-way Wagos. <b>Red Wago:</b> one coil lead, the diode's <b>striped</b> leg, the red wire. <b>Other Wago:</b> the other coil lead, the diode's plain leg, the black wire. Same as the flippers.",
          "Zip-tie the pair flat onto <b>%s</b>." % mname,
          "<b>Where the far ends go:</b> the <b>red</b> runs to the <b>pops tray, A side</b> (the Wago at the A letter, with the A>pops link): any free port. The <b>black</b> runs to the drop and into <b>plug C pin %d</b>. Route both as shown on the next two steps' pictures." % pin],
         cuts=[(plus, cin(plus), "red 16"), (minus, cin(minus), "black 16")])

# 26. switch wires
fig = plt.figure(figsize=(12, 6.4)); b = fig.add_axes([0.02, 0.03, 0.96, 0.88]); b.set_xlim(0, 100); b.set_ylim(0, 60); b.axis("off")
b.set_title("Switch wires on each pop's contact plates", fontsize=13, weight="bold", loc="left")
b.add_patch(Rectangle((4, 30), 26, 3, fc="#3f9a5c", ec="k")); b.add_patch(Rectangle((4, 24), 26, 3, fc="#4f86c6", ec="k"))
b.add_patch(Rectangle((0, 17), 36, 4, fc="#d9b98a", ec="#8a6d45")); b.text(18, 13.5, "board (underside)", ha="center", fontsize=9)
b.plot([17, 17], [35, 21.5], color="#9aa0a6", lw=4); b.text(17, 39, "contact screw from the skirt", ha="center", fontsize=9)
b.text(17, 31.5, "thick plate (outer)", fontsize=8, ha="center", va="center", color="white"); b.text(17, 25.5, "thin plate (against the board)", fontsize=8, ha="center", va="center", color="white")
b.plot([30, 46], [31.5, 40], color=C["brown"], lw=3.2); b.plot([46, 62], [40, 40], color=C["brown"], lw=3.2)
b.plot([30, 46], [25.5, 22], color=C["blue"], lw=3.2); b.plot([46, 62], [22, 22], color=C["blue"], lw=3.2)
b.text(47, 43, "Cat6 brown = ground -> pops tray G side", fontsize=10.5, color=C["brown"], weight="bold")
b.text(47, 16.5, "Cat6 blue = signal -> drop -> plug S1", fontsize=10.5, color=C["blue"], weight="bold")
rows = [("Pop A", "swPA", 4), ("Pop B", "swPB", 5), ("Pop C", "swPC", 6)]
b.text(66, 52, "Cut lengths", fontsize=11, weight="bold")
for r, (nm, lab, pin) in enumerate(rows):
    y = 46 - r * 8
    b.text(66, y, nm, fontsize=10.5, weight="bold")
    b.text(74, y, "Cat6 blue %d\"  (S1-%d)" % (cin(lab), pin), fontsize=10.5, color=C["blue"])
    b.text(74, y - 3.5, "Cat6 brown %d\"" % cin(lab + " gnd"), fontsize=10.5, color=C["brown"])
b.text(0, 4, "Ring terminal on the plate end of each wire, under the plate screw (pop guide step 10). Plain stripped end at the other end.", fontsize=10)
img = save(fig, "p05_switch")
step("Pops", "Switch wires on the contact plates", img,
     ["If you haven't crimped the plate wires yet, use these lengths (they replace the ones in the pop guide's table): " +
      ", ".join("pop %s Cat6 blue <b>%d\"</b> + Cat6 brown <b>%d\"</b>" % (nm[-1], cin(lab), cin(lab + " gnd")) for nm, lab, pin in rows) + ".",
      "Both are single Cat6 wires. The plates are both black: the <b>thin</b> one goes against the board, the <b>thick</b> one (bigger centre hole, recessed screw holes) outside. <b>Either wire can go on either plate</b>: the contact screw touches both washers at once. Washer in the pocket, ring terminal on top, as in the pop guide.",
      "<b>Where the far ends go:</b> the 3 <b>short browns</b> (20\", 16\", 14\") are switch grounds: each goes to the <b>pops tray, G side</b> (the Wago at the G letter, with the G>pops link), any free port. The 3 <b>long blues</b> (41\", 37\", 35\") are the switch signals: down to the drop and into <b>plug S1 pin 4</b> (pop A), <b>pin 5</b> (pop B), <b>pin 6</b> (pop C).",
      "Next step's picture shows the brown route into the tray; the one after shows the blue route to the drop."],
     cuts=[(lab, cin(lab), "blue") for _, lab, _ in rows] + [(lab + " gnd", cin(lab + " gnd"), "brown") for _, lab, _ in rows])

# 27. into the pops tray
fig = plt.figure(figsize=(12, 9.2)); ax = fig.add_axes([0.01, 0.02, 0.98, 0.92])
base(ax, REG_P, trays_hi=["pops"], trays_wagos=True, mnums="all", newm=True, title="Reds and browns into the pops tray")
for pop, dev_lab in (("A", "PA"), ("B", "PB"), ("C", "PC")):
    for lab, col, pk in ((dev_lab + "+", C["red"], 0), ("sw%s gnd" % dev_lab, C["brown"], 1)):
        pts = path_view(lab)[:-1] + hub_leg("popA24" if pk == 0 else "popG", lab)[::-1]
        o = -2.2 if pk == 0 else 2.2
        pts = [pts[0]] + [(a + o, b + o) for a, b in pts[1:-2]] + pts[-2:]
        tube_xy(ax, pts, col, lw=2.4, z=10)
ax.text(U(205) + 40, 468, "A side: A>pops + PA+ PB+ PC+\nG side: G>pops + 3 browns", fontsize=10.5, weight="bold", zorder=14, ha="center",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=C["trayhi"]))
edges_note(ax, REG_P)
img = save(fig, "p06_tray")
step("Pops", "Reds and browns into the pops tray", img,
     ["Run each pop's <b>red</b> (PA+, PB+, PC+) and <b>brown</b> (swPA gnd, swPB gnd, swPC gnd) down its branch to the upper cross run, along it to the pops tray, and in at the tray's wire side.",
      "Strip 7/16\" to fit them as they reach the tray. <b>Reds into the A side</b> (where the A>pops link already is), <b>browns into the G side</b> (with G>pops).",
      "Ports per the port plan: A side = A>pops, PA+, PB+, PC+, spare. G side = G>pops, swPA gnd, swPB gnd, swPC gnd, spare."])

# 28. run to drop
fig = plt.figure(figsize=(12, 9.2)); ax = fig.add_axes([0.01, 0.02, 0.98, 0.92])
base(ax, (U(300), U(20), 380, 640), trays_hi=["pops"], mnums="all", newm=True, title="Blacks + blues along the upper cross run to the drop")
for dev_lab in ("PA", "PB", "PC"):
    tube_xy(ax, [(a - 2, b - 2) for a, b in path_view(dev_lab + "-")], C["black"], lw=2.4, z=10)
    tube_xy(ax, [(a + 2, b + 2) for a, b in path_view("sw" + dev_lab)], C["blue"], lw=2.4, z=11)
ax.text(U(250) - 10, 424, "DROP", fontsize=11, weight="bold", zorder=14)
edges_note(ax, (U(300), U(20), 380, 640))
img = save(fig, "p07_run")
step("Pops", "Blacks and blues to the drop", img,
     ["The 3 <b>blacks</b> (PA-, PB-, PC-) and 3 <b>blues</b> (swPA, swPB, swPC) run down each pop's branch to the upper cross run, along it toward the right edge to the spine, and down the spine to the drop.",
      "Zip-tie the bundle at <b>mounts 24, 23, 22</b> and the drop mount <b>21</b>, plus the branch mounts on the way (NA, NB, 29). Snug, not crushed: more wires join later.",
      "Leave the long tails at the drop. The far ends are already tape-flagged."])

# 29. plugs
fig = plt.figure(figsize=(12, 4.6))
plug_inset(fig, [0.03, 0.08, 0.94, 0.85], [("C", 6, C["black"]), ("C", 7, C["black"]), ("C", 8, C["black"]), ("S1", 4, C["blue"]), ("S1", 5, C["blue"]), ("S1", 6, C["blue"]),
                                          ("C", 1, C["red"]), ("S1", 1, C["brown"])])
img = save(fig, "p08_plugs")
step("Pops", "Into the plugs", img,
     ["Unplug the green plugs from the floor bracket so you can work on them at the board.",
      "<b>Plug C:</b> pin 6 = PA- (pop A black), pin 7 = PB-, pin 8 = PC-. <b>Plug S1:</b> pin 4 = swPA (pop A blue), pin 5 = swPB, pin 6 = swPC.",
      "(The 6 hub feeds are already in C-1, S1-1, S2-1, S2-2, L-1 and L-3: leave them.)",
      "For each wire: route it from the drop to its pin with a little slack, trim it there, strip 1/4\", screw it down, tug it. Pin 1 is the end nearest the left wall."])

# 30. test
step("Pops", "Test the pops", None,
     ["Plugs back in. USB <b>unplugged</b>. Hold START while you switch the machine on (test mode). Open the Serial Monitor or the wireless console.",
      "<b>Switches:</b> push each pop's skirt down by hand. the console should show pop A on S1-4, pop B on S1-5, pop C on S1-6.",
      "<b>Coils:</b> Fire each pop once (k 4, k 5, k 6). Each ring should snap down.",
      "If a pop doesn't fire: check its red reaches the pops tray A side and its black is in the right C pin. If a switch doesn't show: check its brown in the G side and its blue in S1."],
     check=True)

json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w", encoding="utf-8"), indent=1)
print(len(STEPS), "steps")
src = open(os.path.join(HERE, "page_src.html"), encoding="utf-8").read()
# Embed pictures as JPEG data URIs: relative img/ files don't load in the hosted artifact (blue "?")
import base64, io
from PIL import Image as _Im
def _uri(rel):
    im = _Im.open(os.path.join(HERE, rel)).convert("RGB")
    b = io.BytesIO(); im.save(b, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
EMB = [dict(s, img=_uri(s["img"]) if s["img"] else None) for s in STEPS]
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(src.replace("__STEPS__", json.dumps(EMB)))
print("index.html written")
