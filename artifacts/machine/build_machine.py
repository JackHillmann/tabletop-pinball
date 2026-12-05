"""Builds 'Machine Color Planner.html' from machine_src.html + the part meshes in parts/.

1. In Fusion 360:  exec(open(r"C:\\source\\pinball\\cad\\export_machine.py", encoding="utf-8").read())
   (re-exports every part in its machine pose; flipper_bat / flipper_bushing are copied from stl/, already posed)
2. python artifacts/machine/build_machine.py

This file places every copy of every part: from layout/layout_locked.json for the playfield, and from the AS-BUILT
cabinet (NOTES.md 'CABINET AS-CUT') for the plunger and the trim. Frames are described in cad/export_machine.py.
"""
import base64, json, math, os, struct

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LAY = json.load(open(os.path.join(ROOT, "layout", "layout_locked.json"), encoding="utf-8"))
PARTS = os.path.join(HERE, "parts")

# ---------------- meshes ----------------
def read_stl(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:400]:
        import re
        v = [tuple(map(float, m.groups())) for m in re.finditer(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", d)]
    else:
        n = struct.unpack("<I", d[80:84])[0]; v = []
        for i in range(n):
            f = struct.unpack("<12f", d[84 + i * 50: 84 + i * 50 + 48]); v += [f[3:6], f[6:9], f[9:12]]
    return v

def pack(v):
    mn = [min(p[i] for p in v) for i in range(3)]; mx = [max(p[i] for p in v) for i in range(3)]
    sc = [max((mx[i] - mn[i]) / 65535.0, 1e-6) for i in range(3)]
    q = bytearray()
    for p in v:
        q += struct.pack("<3H", *[int(round((p[i] - mn[i]) / sc[i])) for i in range(3)])
    return {"o": [round(x, 4) for x in mn], "s": [x for x in sc], "d": base64.b64encode(bytes(q)).decode()}

meshes = {}
for f in sorted(os.listdir(PARTS)):
    if f.endswith(".stl"): meshes[f[:-4]] = pack(read_stl(os.path.join(PARTS, f)))

# ---------------- matrices (4x4, row-major, mm) ----------------
def I(): return [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
def mul(a, b): return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]
def T(x, y, z=0.0): m = I(); m[0][3], m[1][3], m[2][3] = x, y, z; return m
def Rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); m = I(); m[0][0], m[0][1], m[1][0], m[1][1] = c, -s, s, c; return m
MX = [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
def basis(o, ex, ey, ez):
    return [[ex[0], ey[0], ez[0], o[0]], [ex[1], ey[1], ez[1], o[1]], [ex[2], ey[2], ez[2], o[2]], [0, 0, 0, 1]]
def flat(m): return [round(m[r][c], 5) for r in range(4) for c in range(4)]

# ---------------- what's what ----------------
# file -> (label, section, where).  where: top = seen from above the playfield, under = below it, cab = on the cabinet
INFO = {
    "flipper_bat": ("Flipper bat", "Flippers", "top"),
    "flipper_bushing": ("Flipper bushing", "Flippers", "under"),
    "flipper_crank_v2": ("Flipper crank", "Flippers", "under"),
    "flipper_link": ("Flipper link", "Flippers", "under"),
    "solenoid_bracket_left": ("Flipper coil bracket, left", "Flippers", "under"),
    "solenoid_bracket_right": ("Flipper coil bracket, right", "Flippers", "under"),
    "pop_body": ("Pop bumper body", "Pop bumpers", "top"),
    "pop_skirt": ("Pop bumper skirt", "Pop bumpers", "top"),
    "pop_ring": ("Pop bumper ring", "Pop bumpers", "top"),
    "pop_yoke": ("Pop bumper yoke", "Pop bumpers", "under"),
    "pop_bracket": ("Pop coil bracket", "Pop bumpers", "under"),
    "pop_collar": ("Pop skirt collar", "Pop bumpers", "top"),
    "pop_contact_top": ("Pop switch plate, top", "Pop bumpers", "under"),
    "pop_contact_base": ("Pop switch plate, base", "Pop bumpers", "under"),
    "sling_body_left": ("Slingshot body, left", "Slingshots", "top"),
    "sling_body_right": ("Slingshot body, right", "Slingshots", "top"),
    "sling_cover_left": ("Slingshot cover, left", "Slingshots", "top"),
    "sling_cover_right": ("Slingshot cover, right", "Slingshots", "top"),
    "sling_slider_left": ("Slingshot kicker, left", "Slingshots", "under"),
    "sling_slider_right": ("Slingshot kicker, right", "Slingshots", "under"),
    "sling_bracket_left": ("Slingshot coil bracket, left", "Slingshots", "under"),
    "sling_bracket_right": ("Slingshot coil bracket, right", "Slingshots", "under"),
    "sling_leaf_mount_left_0": ("Slingshot switch mount, left top", "Slingshots", "under"),
    "sling_leaf_mount_left_1": ("Slingshot switch mount, left bottom", "Slingshots", "under"),
    "sling_leaf_mount_right_0": ("Slingshot switch mount, right top", "Slingshots", "under"),
    "sling_leaf_mount_right_1": ("Slingshot switch mount, right bottom", "Slingshots", "under"),
    "saucer_cup": ("Saucer cup", "Saucer", "top"),
    "saucer_fork": ("Saucer kicker fork", "Saucer", "under"),
    "saucer_bracket": ("Saucer coil bracket", "Saucer", "under"),
    "ball_release_cap": ("Ball release cap", "Ball trough", "under"),
    "ball_release_bracket": ("Ball release coil bracket", "Ball trough", "under"),
    "ball_release_sleeve": ("Ball release pocket sleeve", "Ball trough", "under"),
    "ir_cup": ("IR sensor cup", "Ball sensors", "top"),
    "target_face_C": ("Target face C", "Targets", "top"),
    "target_face_Y": ("Target face Y", "Targets", "top"),
    "target_housing": ("Target housing (both targets)", "Targets", "top"),
    "target_clamp": ("Target switch clamp", "Targets", "top"),
    "spinner_flag": ("Spinner flag", "Spinner", "top"),
    "spinner_wall_left": ("Spinner wall, left", "Spinner", "top"),
    "spinner_wall_right": ("Spinner wall, right", "Spinner", "top"),
    "disc": ("Spinning disc", "Spinning disc", "top"),
    "disc_motor_mount": ("Disc motor mount", "Spinning disc", "under"),
    "insert": ("Light insert", "Light inserts", "top"),
    "post": ("Post", "Posts", "top"),
    "inlane_left": ("Inlane guide, left", "Guide walls", "top"),
    "inlane_right": ("Inlane guide, right", "Guide walls", "top"),
    "toplane_guide": ("Top lane guide", "Guide walls", "top"),
    "outlane_deflector": ("Right outlane deflector", "Guide walls", "top"),
    "arc_left": ("Top arc, left", "Guide walls", "top"),
    "arc_right_1": ("Top arc, right (lower)", "Guide walls", "top"),
    "arc_right_2": ("Top arc, right (upper)", "Guide walls", "top"),
    "lane_wall_1": ("Plunger lane wall 1", "Plunger lane and apron", "top"),
    "lane_wall_2": ("Plunger lane wall 2", "Plunger lane and apron", "top"),
    "lane_wall_3": ("Plunger lane wall 3 (gate)", "Plunger lane and apron", "top"),
    "lane_gate_flap": ("Lane gate flap", "Plunger lane and apron", "top"),
    "apron_left": ("Apron, left", "Plunger lane and apron", "top"),
    "apron_right": ("Apron, right", "Plunger lane and apron", "top"),
    "ramp_1": ("Ramp piece 1 (entrance)", "Ramp", "top"),
    "ramp_2": ("Ramp piece 2 (U-turn)", "Ramp", "top"),
    "ramp_3": ("Ramp piece 3", "Ramp", "top"),
    "ramp_4": ("Ramp piece 4 (cup)", "Ramp", "top"),
    "plunger_knob": ("Plunger knob", "Plunger", "cab"),
    "plunger_housing": ("Plunger housing", "Plunger", "cab"),
    "plunger_collar": ("Plunger collar", "Plunger", "cab"),
    "plunger_sleeve": ("Plunger sleeve", "Plunger", "cab"),
    "corner_front": ("Front corner trim", "Cabinet trim", "cab"),
    "corner_back": ("Back corner trim", "Cabinet trim", "cab"),
    "side_rail": ("Side rail", "Cabinet trim", "cab"),
}
# Locked: the LED has to shine through these
LOCKED = {"pop_body": ("white", "White only: it's the light pipe for the LED inside."),
          "insert": ("white", "White disc with the cardinal letter or icon printed through its top (multicolour, cad/insert_letters.py). The letters show on the playfield art."),
          "disc": ("cardinal", "Cardinal with a gold spiral printed through its top (multicolour, cad/disc_art.py). The spiral shows on the playfield art."),
          "ir_cup": ("black", "Black only: white plastic lets infrared leak through and gives false ball readings."),
          "saucer_cup": ("black", "Black only: its ball sensor sits under the floor; white plastic leaks infrared.")}
NOTES = {"target_housing": "One long piece along the left wall that carries both target faces and their leaf switches.",
         "sling_cover_left": "The art sticker goes on top.", "sling_cover_right": "The art sticker goes on top.",
         "sling_slider_left": "Supports under the tongue.",
         "sling_slider_right": "Supports under the tongue."}
DEFAULT = {"top": "white", "under": "black", "cab": "gold"}
DEFAULT.update({})
DEF_FILE = {"pop_skirt": "cardinal", "pop_ring": "gold", "flipper_bat": "white", "apron_left": "cardinal",
            "apron_right": "cardinal", "sling_cover_left": "cardinal", "sling_cover_right": "cardinal",
            "ramp_1": "gold", "ramp_2": "gold", "ramp_3": "gold", "ramp_4": "gold", "plunger_housing": "black",
            "plunger_sleeve": "black", "plunger_collar": "black", "target_face_C": "gold", "target_face_Y": "gold", "spinner_flag": "gold",
            "post": "black", "ir_cup": "black"}

inst = []      # printed parts
hw = []        # hardware and bought parts (fixed colours)
def add(file, mesh, m, frame="pf", tag=""):
    inst.append({"id": file + ("#" + tag if tag else ""), "file": file, "mesh": mesh, "m": flat(m), "f": frame, "tag": tag})
def addhw(kind, mesh, m, frame="pf"):
    hw.append({"kind": kind, "mesh": mesh, "m": flat(m), "f": frame})

# flippers: flipper_v2 frame is the LEFT flipper; the right is its mirror image
FL = LAY["flippers"]
for side in ("left", "right"):
    f = FL[side]
    m = mul(T(*f["pivot"]), Rz(-30)) if side == "left" else mul(T(*f["pivot"]), mul(Rz(30), MX))
    for p in ("flipper_bat", "flipper_bushing", "flipper_crank_v2", "flipper_link"): add(p, p, m, tag=side)
    add("solenoid_bracket_" + side, "solenoid_bracket_left" if side == "left" else "solenoid_bracket_right_src", m)
    addhw("coil", "hw_flip_sol_left" if side == "left" else "hw_flip_sol_right_src", m)

for i, c in enumerate(LAY["pop_bumpers"]["centers"]):
    m = T(*c); tag = "ABC"[i]
    for p in ("pop_body", "pop_skirt", "pop_ring", "pop_yoke", "pop_bracket", "pop_collar", "pop_contact_top", "pop_contact_base"): add(p, p, m, tag=tag)
    addhw("coil", "hw_pop_sol", m); addhw("steel", "hw_pop_rods", m)

for side in ("left", "right"):
    for p in ("sling_body_", "sling_cover_", "sling_slider_", "sling_bracket_"): add(p + side, p + side, I())
    for i in (0, 1): add("sling_leaf_mount_%s_%d" % (side, i), "sling_leaf_mount_%s_%d" % (side, i), I())
    addhw("coil", "hw_sling_sol_" + side, I()); addhw("rubber", "hw_sling_band_" + side, I()); addhw("steel", "hw_sling_switch_" + side, I())

kd = LAY["saucer"]["kick_dir"]
m = mul(T(*LAY["saucer"]["c"]), Rz(math.degrees(math.atan2(-kd[0], -kd[1])) * -1))   # local -y -> kick_dir
for p in ("saucer_cup", "saucer_fork", "saucer_bracket"): add(p, p, m)
addhw("steel", "hw_saucer_ir", m)
addhw("coil", "hw_saucer_sol", m)

add("ball_release_cap", "ball_release_cap", I()); add("ball_release_bracket", "ball_release_bracket", I()); add("ball_release_sleeve", "ball_release_sleeve", I())
addhw("coil", "hw_release_sol", I())

tl = LAY["top_lanes"]; gx = tl["guides_x"]; ymid = sum(tl["guides_y"]) / 2
for tag, c in LAY["ir_spots"].items(): add("ir_cup", "ir_cup", T(*c), tag=tag)    # slot LEFT-RIGHT, across the lane (whole IR modules)

# C/Y targets (cad/targets.py): meshes exported in playfield mm by the script
# (same calls as audit_machine step 4a), so they go in with the identity matrix
add("target_housing", "target_housing", I())
for ch in ("C", "Y"):
    add("target_face_" + ch, "target_face_" + ch, I())
    add("target_clamp", "target_clamp_" + ch, I(), tag=ch)
    addhw("steel", "hw_target_leaf_" + ch, I())

SP = LAY["spinner"]
add("spinner_flag", "spinner_flag", T(sum(SP["lane_walls_x"]) / 2, SP["axle_y"]))
add("spinner_wall_left", "spinner_wall_left", I()); add("spinner_wall_right", "spinner_wall_right", I())

m = T(*LAY["cyclone_disc"]["c"]); add("disc", "disc", m); add("disc_motor_mount", "disc_motor_mount", m)

for name, p in LAY["inserts"].items():
    for k, q in enumerate(p if name == "lanes" else [p]):
        # 0.3 under the top so the printed letter drawn on the board art shows through
        add("insert", "insert", T(q[0], q[1], -0.3), tag=(name if name != "lanes" else "lane " + tl["letters"][k]).replace("_", " "))

sling_pts = {tuple(LAY["slingshots"][s][k]) for s in ("left", "right") for k in ("top", "corner")}
for p in LAY["posts_r5"]:
    if tuple(p) in sling_pts: continue
    add("post", "post", T(*p), tag="%d,%d" % tuple(p))
    if p not in LAY.get("posts_bare", []): addhw("rubber", "hw_post_ring", T(*p))      # inlane-guide tops are bare (Q3)

for p in ("inlane_left", "inlane_right", "outlane_deflector", "arc_left", "arc_right_1", "arc_right_2"): add(p, p, I())
for k, x in enumerate(gx): add("toplane_guide", "toplane_guide", T(x - gx[0], 0), tag=str(k + 1))
for p in ("lane_wall_1", "lane_wall_2", "lane_wall_3", "lane_gate_flap", "apron_left", "apron_right",
          "ramp_1", "ramp_2", "ramp_3", "ramp_4"): add(p, p, I())

# balls: 3 in the trough (the front one sits 4 mm down in the release pocket)
for k, q in enumerate(LAY["ball_trough"]["queue"]):
    addhw("ball", None, T(q[0], q[1], 9.525 - (4.0 if k == 0 else 0.0)))

# ---------------- cabinet (AS-BUILT, mm). Page frame: x = player's right, y up, z toward the player; front face z = 0
IN = 25.4
CAB = {"T": 23 / 32 * IN, "W": 17.5 * IN, "BL": 31.25 * IN, "CL": 31.375 * IN, "HF": 7.5 * IN, "HB": 11 * IN,
       "D_H": 7.25 * IN, "PF_W": (15 + 15 / 16) * IN, "PF_L": (29 + 15 / 16) * IN, "RAIL_DROP": 4 * IN}
Tc, W, CL, HF, HB = CAB["T"], CAB["W"], CAB["CL"], CAB["HF"], CAB["HB"]
phi = math.atan((HB - HF) / CL); s, c = math.sin(phi), math.cos(phi)
def side_top(z): return Tc + HF + (HB - HF) * (-z) / CL
# playfield: underside on the F rails (4" below the side top, measured plumb), front edge against D, centred across
zf = -Tc - 1.0
x0 = Tc + ((W - 2 * Tc) - CAB["PF_W"]) / 2
under = (x0, side_top(zf) - CAB["RAIL_DROP"], zf)
top0 = (under[0], under[1] + Tc * c, under[2] + Tc * s)
PF = basis(top0, (1, 0, 0), (0, s, -c), (0, c, s))
CAB.update({"phi": phi, "pf_x0": x0, "pf_zf": zf})

# plunger: 1/2" hole in D, 15-1/2" from D's left end (seen from the front), 4-11/16" up from D's bottom edge
px, py = Tc + 15.5 * IN, Tc + (4 + 11 / 16) * IN
for p in ("plunger_sleeve", "plunger_housing", "plunger_collar", "plunger_knob"): add(p, p, T(px, py, 0), frame="cab")
addhw("steel", "hw_plunger_rod", T(px, py, 0), frame="cab")

# corner trim (cabinet_trim.py frame: inner faces x = 0 / y = 0, height along z), standing on the table
corners = [("front L", (0, 0, 0), (1, 0, 0), (0, 0, -1)), ("front R", (W, 0, 0), (0, 0, -1), (-1, 0, 0)),
           ("back L", (0, 0, -CL), (0, 0, 1), (1, 0, 0)), ("back R", (W, 0, -CL), (-1, 0, 0), (0, 0, 1))]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
for tag, o, ex, ey in corners:
    ez = cross(ex, ey)
    if tag.startswith("front"): add("corner_front", "corner_front", basis(o, ex, ey, ez), "cab", tag)
    else:
        for k, dy in enumerate((0.0, (Tc + HB - 22.0 - 5.0) / 2 - 0.5 + 1.0)):   # cabinet_trim.corner_back height + 1
            add("corner_back", "corner_back", basis((o[0], o[1] + dy, o[2]), ex, ey, ez), "cab", "%s %s" % (tag, "low" if k == 0 else "high"))
# side rails: 4 per side along the sloped top edge, starting behind the 1-1/2" lockdown bar
SEG = (math.hypot(CL, HB - HF) - 38.1) / 4                  # cabinet_trim.side_rail length
for k in range(4):
    s0, s1 = 38.1 + k * SEG, 38.1 + (k + 1) * SEG
    add("side_rail", "side_rail", basis((Tc, Tc + HF + s0 * s, -s0 * c), (0, s, -c), (-1, 0, 0), (0, c, s)), "cab", "left %d" % (k + 1))
    add("side_rail", "side_rail", basis((W - Tc, Tc + HF + s1 * s, -s1 * c), (0, -s, c), (1, 0, 0), (0, c, s)), "cab", "right %d" % (k + 1))

# ---------------- parts table for the page ----------------
qty = {}
for i in inst: qty[i["file"]] = qty.get(i["file"], 0) + 1
files = []
order = list(INFO)
for f in order:
    if f not in qty: continue
    lab, sec, where = INFO[f]
    files.append({"file": f, "label": lab, "section": sec, "where": where, "qty": qty[f],
                  "def": LOCKED[f][0] if f in LOCKED else DEF_FILE.get(f, DEFAULT[where]),
                  "lock": LOCKED[f][1] if f in LOCKED else "", "note": NOTES.get(f, "")})
missing = sorted(set(qty) - set(INFO)); assert not missing, missing

# flush parts (top face = playfield top): lift 0.15 mm in the model so they don't flicker against the textured board top
for i in inst:
    if i["f"] == "pf" and i["file"] in ("saucer_cup", "ir_cup", "ball_release_sleeve"): i["m"][11] = round(i["m"][11] + 0.15, 5)
    if i["f"] == "pf" and i["file"] == "disc": i["m"][11] = round(i["m"][11] - 0.3, 5)     # under the art, like the inserts

# ---------------- playfield art: bare board + decals + printed insert faces (from the decal planner's db) ----------------
# pfart/plan/decals.json = ArtifactData get collection "plan" doc "decals" of https://claude.ai/artifact/AqbP4gAbmmUtpMVR2F2vs6
DEC = os.path.join(ROOT, "artifacts", "decals")
def datauri(path, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(open(path, "rb").read()).decode())
ASSET_FILES = {"75e5a28a7cc4c052a513395f8ca5150e": os.path.join(DEC, "print", "logo_center.svg")}
INSERT_ART = {"lC": "C", "lY": "Y", "lI": "I", "lS": "S", "lU": "U", "iR": "ramp", "iSp": "spinner", "iSa": "saucer", "iSh": "shoot_again"}
pfart = {"bare": datauri(os.path.join(DEC, "bareboard.png"), "image/png"), "items": []}
dc = LAY["cyclone_disc"]                                     # the printed spiral (cad/disc_art.py)
pfart["items"].append({"x": dc["c"][0], "y": dc["c"][1], "w": 2 * dc["r"], "h": 2 * dc["r"], "rot": 0,
                       "src": datauri(os.path.join(DEC, "inserts", "disc_art.svg"), "image/svg+xml"), "insert": True})
for d in json.load(open(os.path.join(HERE, "pfart", "plan", "decals.json"), encoding="utf-8"))["decals"]:
    if d["id"] in INSERT_ART: path = os.path.join(DEC, "inserts", "insert_%s.svg" % INSERT_ART[d["id"]])
    elif d.get("logo") and d["logo"].get("id") in ASSET_FILES: path = ASSET_FILES[d["logo"]["id"]]
    else: continue
    pfart["items"].append({"x": d["x"], "y": d["y"], "w": d["w"], "h": d["h"], "rot": d.get("rot", 0),
                           "src": datauri(path, "image/svg+xml"), "insert": d["id"] in INSERT_ART})

DATA = {"pfart": pfart, "meshes": meshes, "inst": inst, "hw": hw, "files": files, "PF": flat(PF), "cab": CAB,
        "pf": {"w": CAB["PF_W"], "l": CAB["PF_L"]}, "layout_inserts": LAY["inserts"]}
src = open(os.path.join(HERE, "machine_src.html"), encoding="utf-8").read()
out = os.path.join(HERE, "Machine Color Planner.html")
html = src.replace("__DATA__", json.dumps(DATA, separators=(",", ":")))
open(out, "w", encoding="utf-8").write(html)
print(out, "%.2f MB" % (len(html) / 1e6), len(inst), "printed parts,", len(files), "files,", len(hw), "hardware")
