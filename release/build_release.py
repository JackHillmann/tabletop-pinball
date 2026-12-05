"""Build the public release from release/parts_data.py + release/listings.py.

  python release/build_release.py

Writes:
  docs/bom.md                                   the full bill of materials (generated: edit parts_data.py, not this)
  release/makerworld/NN_<module>/listing.md     title, summary, tags and description to paste into MakerWorld
  release/makerworld/NN_<module>/files/         the STLs for that listing
  release/makerworld/NN_<module>/<module>.3mf   every part at its quantity, oriented, ready for Bambu Studio
  release/makerworld/01_full_machine/           the hero listing + tabletop_pinball_all_stl.zip
Checks every STL exists, is watertight and fits its bed; stops on a problem.
"""
import os, shutil, sys, zipfile, math
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import parts_data as PD, listings as LS, wire_count as WC

REPO_URL = "https://github.com/JackHillmann/tabletop-pinball"     # <- set this once the repo exists, then re-run
STL = os.path.join(ROOT, "stl"); OUT = os.path.join(HERE, "makerworld")
A1, P1S = 180.0, 256.0

CLEANED = set()
def load(f):
    m = trimesh.load(os.path.join(STL, f), force="mesh")
    if not m.is_watertight:   # drop zero-volume sliver shells (CAD export artefacts) if what's left is watertight
        keep = [c for c in m.split(only_watertight=False) if abs(c.volume) > 0.01]
        k = trimesh.util.concatenate(keep)
        if k.is_watertight: m = k; CLEANED.add(f)
    return m

# ---------------------------------------------------------------- checks
problems, info = [], {}
for key, mod in PD.MODULES.items():
    for p in mod["parts"]:
        path = os.path.join(STL, p["f"])
        if not os.path.exists(path): problems.append("missing: " + p["f"]); continue
        m = load(p["f"]); e = m.extents
        bed = "A1 mini" if max(e[0], e[1]) <= A1 - 4 and e[2] <= A1 else ("P1S" if max(e[0], e[1]) <= P1S - 4 else "TOO BIG")
        if bed == "TOO BIG": problems.append("too big for a 256 bed: %s %s" % (p["f"], e.round(1)))
        if not m.is_watertight: problems.append("not watertight: " + p["f"])
        info[p["f"]] = (e, bed)
for h in PD.HELD_BACK:
    for key, mod in PD.MODULES.items():
        if any(p["f"].startswith(h) for p in mod["parts"]): problems.append("held-back part in a listing: " + h)
if problems:
    print("\n".join(problems)); sys.exit(1)

# ---------------------------------------------------------------- 3MF per module
def make_3mf(parts, dest):
    sc = trimesh.Scene(); x = 0.0
    for p in parts:
        for i in range(p["q"]):
            m = load(p["f"]).copy()
            if p["flip"]: m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
            m.apply_translation(-m.bounds[0] + [x, 0, 0]); x += m.extents[0] + 5
            name = os.path.splitext(os.path.basename(p["f"]))[0] + ("_%d" % (i + 1) if p["q"] > 1 else "")
            sc.add_geometry(m, node_name=name, geom_name=name)
    sc.export(dest)

def part_table(parts):
    rows = ["| File | Qty | Material | Bed | Notes |", "|---|---|---|---|---|"]
    for p in parts:
        e, bed = info[p["f"]]
        rows.append("| `%s` | %d | %s | %s | %s%s |" % (os.path.basename(p["f"]), p["q"], p["mat"], bed,
                    "**tool/jig** " if p["tool"] else "", p["note"]))
    return "\n".join(rows)

def hw_list(hw): return "\n".join("- %d × %s" % (q, n) for n, q in hw) if hw else "- (see the full BOM: docs/bom.md)"

if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
allparts = []
for key, mod in PD.MODULES.items():
    allparts += mod["parts"]
    lst = LS.MODULES.get(key)
    if not lst: continue
    d = os.path.join(OUT, lst["folder"]); fd = os.path.join(d, "files"); os.makedirs(fd)
    for p in mod["parts"]:
        if p["f"] in CLEANED: load(p["f"]).export(os.path.join(fd, os.path.basename(p["f"])))
        else: shutil.copy(os.path.join(STL, p["f"]), fd)
    multi = [p for p in mod["parts"] if "multicolour" in p["note"] or "second part" in p["note"]]
    main = [p for p in mod["parts"] if p not in multi and not p["tool"] and "TPU" not in p["mat"]]
    tools = [p for p in mod["parts"] if p["tool"]]
    if main: make_3mf(main, os.path.join(d, key + ".3mf"))
    if tools: make_3mf(tools, os.path.join(d, key + "_jigs.3mf"))
    files3 = ", ".join(x for x in ["`%s.3mf` = the machine parts at their quantities" % key if main else "",
                                   "`%s_jigs.3mf` = the jigs" % key if tools else ""] if x)
    n_print = sum(p["q"] for p in mod["parts"] if not p["tool"])
    body = lst["how"].strip() + "\n\n### Print\n" + part_table(mod["parts"]) + \
        "\n\nDefaults: 0.2 mm layers, 4 walls, 40% infill for mechanism parts; 3 walls, 15% for jigs. Parts are already " \
        "oriented. " + (files3 + " (flipped parts already flipped): open in Bambu Studio and Arrange. " if files3 else "") + \
        "TPU and multicolour parts are STL only." + \
        ("\nMulticolour parts: import their two STLs together as one object with 2 parts." if multi else "") + \
        "\n\n### Hardware\n" + hw_list(mod["hw"]) + \
        "\n\n### Full instructions\nStep-by-step: %s\nin the build repo: %s\n\nPart of **Tabletop Pinball**, a fully playable 3D-printed tabletop pinball machine: https://makerworld.com/en/models/3752769-tabletop-pinball-playable-3d-printed-machine" % (lst["doc"], REPO_URL)
    txt = "# %s\n\n**Summary (one line):** %s\n\n**Tags:** %s\n\n**Category:** Toys & Games > Other (or Hobby & DIY > Electronics)\n\n---\n\n%s\n" % (
        lst["title"], lst["summary"], ", ".join(lst["tags"]), body)
    open(os.path.join(d, "listing.md"), "w", encoding="utf-8").write(txt)
    print("%-14s %2d printed parts -> %s" % (key, n_print, lst["folder"]))

# hero
h = LS.HERO; d = os.path.join(OUT, h["folder"]); os.makedirs(d)
n_machine = sum(p["q"] for p in allparts if not p["tool"] and "second part" not in p["note"])
n_tools = sum(p["q"] for p in allparts if p["tool"])
with zipfile.ZipFile(os.path.join(d, "tabletop_pinball_all_stl.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for key, mod in PD.MODULES.items():
        for p in mod["parts"]:
            if p["f"] in CLEANED: z.writestr("%s/%s" % (key, os.path.basename(p["f"])), load(p["f"]).export(file_type="stl"))
            else: z.write(os.path.join(STL, p["f"]), "%s/%s" % (key, os.path.basename(p["f"])))
hero = "# %s\n\n**Summary (one line):** %s\n\n**Tags:** %s\n\n**Category:** Toys & Games > Other\n\n---\n\n%s\n\n### Part count\n%d printed parts for the machine (multicolour inserts counted once) + %d jigs and templates, in %d files.\n" % (
    h["title"], h["summary"], ", ".join(h["tags"]), h["body"].replace("{REPO}", REPO_URL).strip(), n_machine, n_tools,
    len({p["f"] for p in allparts}))
open(os.path.join(d, "listing.md"), "w", encoding="utf-8").write(hero)
print("hero: %d machine parts + %d tools" % (n_machine, n_tools))

# ---------------------------------------------------------------- docs/bom.md
CANON = [("TCRT5000", "TCRT5000 IR sensor module (HiLetgo)"), ("Pinball leaf switch", "Pinball leaf switch, normally open (Marco Specialties PFLD-SWITCH)"),
         ("#4 × 1/2\" brass", "#4 × 1/2\" brass flat-head wood screw"), ("#6 × 1/2\" pan", "#6 × 1/2\" pan-head sheet-metal screw"),
         ("1039B", "1039B-12V push-pull solenoid (12 mm stroke)"), ("10 kΩ", "10 kΩ resistor"), ("AS568-202", "AS568-202 nitrile O-ring (1/4\" ID × 1/2\" OD × 1/8\")"),
         ("M3 × 30", "M3 × 30 pan-head screw"), ("M3 × 60", "M3 × 60 countersunk screw"), ("M3 washer", "M3 flat washer (under each M3 × 25 from below)"),
         ("WS2812B", "WS2812B LED strip piece, 5 V, 60/m (1 m strip is plenty)"), ("3\" ID", "3\" ID × 1/8\" rubber O-ring (sling rubber)"),
         ("M3 × 16", "M3 × 16 screw"), ("M3 × 25", "M3 × 25 screw"), ("M3 nylon", "M3 nylon lock nut"), ("M3 heat-set", "M3 heat-set insert (4.0 mm hole, 5.6 mm long)")]
agg = {}
for key, mod in PD.MODULES.items():
    for n, q in mod["hw"]:
        for part in (n.split(" + ") if n.startswith("M3 × ") else [n]):
            base = part
            for pre, canon in CANON:
                if part.startswith(pre): base = canon; break
            agg[base] = agg.get(base, 0) + q
t = WC.totals(); ft = lambda mm: mm / 304.8
cat6_ft = ft(t["gauge"]["cat6"]); g16_ft = ft(t["gauge"]["16"])
L = ["# Bill of materials", "",
     "Generated by `release/build_release.py` from `release/parts_data.py`. Edit those, not this file.",
     "Quantities are for one complete machine. **The pop bumpers are not included yet** (their switch is being redesigned;",
     "they add 3 more 1039B solenoids, 3 diodes, 6 M3 inserts, 6 M3 × 25, 6 M3 × 60 countersunk rods and the switch parts).", "",
     "Brands are what this machine was built with; any part with the same spec works.", "",
     "## Mechanisms (all modules added up)", "", "| Qty | Part |", "|---|---|"]
for n, q in sorted(agg.items(), key=lambda kv: kv[0].lower()): L.append("| %d | %s |" % (q, n))
L += ["", "## Electronics", "", "| Qty | Part |", "|---|---|"] + ["| %d | %s |" % (q, n) for n, q in PD.ELECTRONICS]
L += ["", "## Wire", "",
      "About **%d wires, %.0f ft** in all (cut lengths with slack; method and every wire in `release/wire_count.py`)." % (t["n"], ft(t["mm"])),
      "", "| Amount | Wire | Used for |", "|---|---|---|",
      "| ~%.0f ft of 2-conductor cable (= %.0f ft of single wire) | 16 AWG stranded (marine 16/2, split; tape the ends red/black) | 24 V, coils, grounds, 5 V feeds |" % (math.ceil(g16_ft / 2 / 5) * 5, g16_ft),
      "| ~%.0f ft of cable (= %.0f ft of single wire) | Cat6, **pure copper** (not CCA), solid, one conductor at a time | every signal, sensor lead, 3.3 V / 5 V logic, speakers, display |" % (math.ceil(cat6_ft / 8 / 5) * 5, cat6_ft),
      "| 3 short leads | the IEC inlet's own leads | mains to the supply |", ""]
L += ["## Cabinet and playfield wood", "", "| Qty | Part |", "|---|---|"] + ["| %d | %s |" % (q, n) for n, q in PD.CABINET]
L += ["", "## Floor electronics screws", "", "| Qty | Part |", "|---|---|"] + ["| %d | %s |" % (q, n) for n, q in PD.FLOOR_HW]
L += ["", "## Filament", "", "Machine parts: 1,855 cm³ of solid plastic, so **about 1.5 kg of PETG** at the default walls/infill (2.4 kg if printed solid), in cardinal, gold, white and black.",
      "Jigs and templates: 1,313 cm³ solid, **about 0.8–1 kg of PLA**. Plus a little TPU 95A if you print the flipper rubbers.",
      "",
      "## Tools", ""] + ["- " + x for x in PD.TOOLS] + [""]
open(os.path.join(ROOT, "docs", "bom.md"), "w", encoding="utf-8").write("\n".join(L))
print("docs/bom.md written;", len(agg), "mechanism lines")
