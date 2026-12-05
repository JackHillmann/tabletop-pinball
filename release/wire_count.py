"""Count every wire in the machine and its cut length (2026-12-04).

Lengths come from, in order of trust:
  guide = the cut length written in an install guide / the floor power-hub table / the sound + display guide
  harness = artifacts/harness/harness.py cut list (flipper + sling wires)
  model = routed on the floor map in artifacts/floor_electronics/make_job2.py (Manhattan + 60 mm, harness slack rule)
  est = estimate (buttons, mains leads, the MCP board's own cable)
Run: python release/wire_count.py
"""
import math, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
IN = 25.4
def cut(mm): return int(math.ceil((mm * 1.1 + 100) / 50.0) * 50)

def rows():
    W = pickle.load(open(os.path.join(HERE, "..", "artifacts", "harness", "harness.pkl"), "rb"))[0]
    hv = {w[0]: cut(w[4]) for w in W}
    R = []   # (area, label, count, mm, source, gauge)
    def add(a, l, n, mm, src, g="cat6"): R.append((a, l, n, mm, src, g))
    P = "Playfield"
    for l, i in [("LF+", 52), ("LF-", 50), ("RF+", 50), ("RF-", 48)]: add(P, "flipper " + l, 1, i * IN, "guide", "16")
    for l in ["SL+", "SL-", "SR+", "SR-"]: add(P, "sling " + l, 1, hv[l], "harness", "16")
    for l in ["swSL", "swSL gnd", "swSR", "swSR gnd"]: add(P, "sling " + l, 1, hv[l], "harness")
    add(P, "sling leaf jumpers", 4, 7 * IN, "guide")
    for l, i, g in [("SA+", 26, "16"), ("SA-", 30, "16"), ("irSA", 26, "cat6"), ("irSA 3.3V", 20, "cat6"), ("irSA gnd", 20, "cat6"),
                    ("RL+", 28, "16"), ("RL-", 44, "16")]: add(P, l, 1, i * IN, "guide", g)
    add(P, "trough/shooter signal", 4, 60 * IN, "guide"); add(P, "trough 3.3V", 4, 12 * IN, "guide"); add(P, "trough gnd", 4, 12 * IN, "guide")
    add(P, "trough head leads", 12, 20 * IN, "guide")
    for l, i in [("irI", 44), ("irS", 42), ("irU", 38)]: add(P, l, 1, i * IN, "guide")
    add(P, "lane 3.3V", 3, 18 * IN, "guide"); add(P, "lane gnd", 3, 18 * IN, "guide")
    for l, i in [("swC", 38), ("swC gnd", 18), ("swY", 38), ("swY gnd", 16), ("spin", 24), ("spin +5", 22), ("spin gnd", 22)]: add(P, l, 1, i * IN, "guide")
    add(P, "DM+", 1, 14 * IN, "guide", "16"); add(P, "DM-", 1, 24 * IN, "guide", "16"); add(P, "motor leads", 2, 6 * IN, "guide")
    for l, i in [("irR", 38), ("irR 3.3V", 18), ("irR gnd", 18)]: add(P, l, 1, i * IN, "guide")
    add(P, "ramp head lead", 4, 12 * IN, "guide")
    for l, i in [("LED feed data", 26), ("LED feed +5", 16), ("LED feed gnd", 16)]: add(P, l, 1, i * IN, "guide")
    for h in [9, 8, 12, 9, 17, 7, 7, 12]: add(P, "LED hop %d\"" % h, 3, h * IN, "guide")
    for l, i in [("PA+", 20), ("PA-", 33), ("PB+", 16), ("PB-", 31), ("PC+", 14), ("PC-", 30)]: add(P, "pop " + l, 1, i * IN, "guide", "16")
    for l, i in [("swPA", 41), ("swPB", 37), ("swPC", 35), ("swPA gnd", 20), ("swPB gnd", 16), ("swPC gnd", 14)]: add(P, "pop " + l, 1, i * IN, "guide")
    add(P, "hub feed A", 1, 28 * IN, "guide", "16"); add(P, "A>pops", 1, 24 * IN, "guide", "16")
    for l, i in [("feed G", 39), ("feed P", 31), ("feed N", 31), ("feed V", 31), ("feed K", 31), ("G>pops", 26), ("P>lanes", 31),
                 ("N>lanes", 31), ("P>trough", 43), ("N>trough", 43)]: add(P, "hub " + l, 1, i * IN, "guide")
    add(P, "tray jumper (red)", 1, 3 * IN, "guide", "16"); add(P, "tray jumper (Cat6)", 1, 3 * IN, "guide")
    C = "Cabinet floor"
    for mm, g in [(340, "16"), (460, "16"), (40, "16"), (80, "16"), (70, "16"), (110, "16"), (170, "16"), (240, "16"), (210, "16"),
                  (350, "16"), (60, "16"), (170, "cat6"), (170, "16"), (260, "16"), (280, "16")]: add(C, "power hub wire", 1, mm, "guide", g)
    add(C, "rack ground jumpers", 8, 45, "guide"); add(C, "flipper feed split", 2, 50, "guide", "16")
    def route(a, b, extra=60): return cut(abs(a[0] - b[0]) + abs(a[1] - b[1]) + extra)
    ESP, MCP, AMS, ESPG, RA = (100, 120), (110, 70), (60, 180), (60, 172), (155, 225)
    def pin(c, n): return ({"S1": 85, "S2": 161, "C": 247, "L": 323}[c] - 22.86 + 5.08 * (n - 1), 310)
    ry = [29, 51, 73, 95, 117]
    for x in (189, 239):
        for y in ry: add(C, "signal ESP32 -> driver board", 1, route(ESP, (x, y)), "model")
    cp = {("L", i): ("C", i + 2) for i in range(5)}; cp.update({("R", 0): ("C", 7), ("R", 1): ("C", 8), ("R", 2): ("C", 9), ("R", 3): ("C", 10), ("R", 4): ("L", 4)})
    for (col, i), (pl, n) in cp.items(): add(C, "coil return", 1, route((172 if col == "L" else 256, ry[i]), pin(pl, n)), "model", "16")
    add(C, "S1 pin 1", 1, route(ESPG, pin("S1", 1)), "model")
    for n in range(2, 11): add(C, "S1 pin %d" % n, 1, route(MCP, pin("S1", n)), "model")
    add(C, "S2 pin 1", 1, route(AMS, pin("S2", 1)), "model")
    for n in range(2, 9): add(C, "S2 pin %d" % n, 1, route(MCP, pin("S2", n)), "model")
    for n in (9, 10): add(C, "S2 pin %d" % n, 1, route(ESP, pin("S2", n)), "model")
    add(C, "L pin 1 +5", 1, route(RA, pin("L", 1)), "model", "16")
    add(C, "L pin 2 LED data", 1, route((84, 185), pin("L", 2)), "model"); add(C, "330R tail", 1, cut(50), "model")
    for l, a, b, g in [("converter OUT+", (214, 250), RA, "16"), ("converter OUT-", (214, 250), RA, "16"), ("5 V -> ESP32", RA, ESP, "cat6"),
                       ("5 V -> AMS1117", RA, AMS, "cat6"), ("AMS1117 GND", AMS, RA, "cat6")]: add(C, l, 1, route(a, b), "model", g)
    add(C, "5 V Wago link", 1, cut(60), "model")
    add(C, "MCP23017 PH2.0 cable", 6, 200, "est")
    add(C, "74HCT245 leads", 6, 300, "guide")
    add(C, "DFPlayer VCC/GND", 4, 8 * IN, "guide"); add(C, "DFPlayer RX", 2, 7 * IN, "guide"); add(C, "DFPlayer speaker", 4, 10 * IN, "guide")
    add(C, "button signal", 3, 950, "est"); add(C, "button ground chain", 3, 600, "est")
    add(C, "mains IEC -> supply", 3, 350, "est", "mains")
    B = "Display + backbox"
    add(B, "display run", 4, 1200, "guide"); add(B, "display +5", 1, 28 * IN, "guide")
    add(B, "speaker leads", 4, 30 * IN, "guide"); add(B, "speaker tab leads", 8, 14 * IN, "guide"); add(B, "display leads", 5, 10 * IN, "guide")
    return R

def totals():
    R = rows(); out = {"areas": {}, "gauge": {}, "source": {}}
    for a, l, n, mm, s, g in R:
        t = out["areas"].setdefault(a, [0, 0]); t[0] += n; t[1] += n * mm
        out["gauge"][g] = out["gauge"].get(g, 0) + n * mm
        out["source"][s] = out["source"].get(s, 0) + n * mm
    out["n"] = sum(v[0] for v in out["areas"].values()); out["mm"] = sum(v[1] for v in out["areas"].values())
    return out

if __name__ == "__main__":
    t = totals(); ft = lambda mm: mm / 304.8
    for a, (n, mm) in t["areas"].items(): print("%-18s %4d wires %6.0f ft" % (a, n, ft(mm)))
    print("TOTAL %d wires %.0f ft" % (t["n"], ft(t["mm"])))
    print("by gauge:", {k: round(ft(v)) for k, v in t["gauge"].items()}, " by source:", {k: round(ft(v)) for k, v in t["source"].items()})
