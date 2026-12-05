"""Multicolour light inserts: white PETG disc with a cardinal letter or icon through the 1.2 mm top skin.

    python cad/insert_letters.py "C:/path/to/BerkeleyStd-Bold.otf"

Writes, in PRINT orientation (visible face down on the plate, so the artwork is mirrored in the file):
    stl/inserts/insert_<name>_white.stl + insert_<name>_cardinal.stl   one pair per insert
    stl/inserts_plate_white.stl + inserts_plate_cardinal.stl           all 9 laid out on one plate

In Bambu Studio: import the white + cardinal files TOGETHER and answer "Yes" to loading them as one object with
multiple parts, then set the cardinal part's filament. 0.4 mm nozzle (the serifs are fine detail).

Geometry matches cad/small_parts.py make_insert(): 18.8 mm OD in the 3/4" hole, 14 mm bore from below, 1.2 mm top
skin. Height 18.0 = the measured 17.9 board + 0.1 proud, sanded flush before the finish (docs/finishing.md).

The font is NOT in this repo (ITC Berkeley Oldstyle is a commercial Adobe/ITC font): pass your own copy's path.
Letter style: "coloured letter" = cardinal letter on a white disc, which passes the most light.
"""
import os, sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity
from shapely.ops import unary_union
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OD, BORE, SKIN, H = 18.8, 14.0, 1.2, 18.0
CAP_H = 10.0          # letter cap height, mm (fits inside the 14 mm bore, so the light is behind all of it)
MAX_W = 11.0          # widest letter allowed, mm
ICON_SCALE = 17.0 / 100.0   # the icon drawings use a 100-unit circle = the 17 mm decal they replace

class FlatPen(BasePen):
    """Flattens glyph outlines into polylines (cubic and quadratic curves -> 16 segments each)."""
    def __init__(self, gs):
        super().__init__(gs); self.contours = []; self.cur = []
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, 17):
            t = i / 16; a = (1 - t) ** 3; b = 3 * t * (1 - t) ** 2; c = 3 * t * t * (1 - t); d = t ** 3
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, 17):
            t = i / 16; a = (1 - t) ** 2; b = 2 * t * (1 - t); c = t * t
            self.cur.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    def _closePath(self):
        if len(self.cur) > 2: self.contours.append(self.cur)
        self.cur = []
    _endPath = _closePath

def glyph_shape(font, ch):
    gs = font.getGlyphSet(); name = font.getBestCmap()[ord(ch)]
    pen = FlatPen(gs); gs[name].draw(pen)
    shape = Polygon()
    for c in pen.contours:                       # even-odd: counters (the hole in a letter) cancel out
        shape = shape.symmetric_difference(Polygon(c).buffer(0))
    return shape

def fit_letter(shape, cap_units):
    s = CAP_H / cap_units
    shape = affinity.scale(shape, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = shape.bounds
    if maxx - minx > MAX_W:
        k = MAX_W / (maxx - minx); shape = affinity.scale(shape, k, k, origin=(0, 0)); minx, miny, maxx, maxy = shape.bounds
    return affinity.translate(shape, -(minx + maxx) / 2, -(miny + maxy) / 2)

def svgish(points):  # icon drawing units (0..100, y down) -> mm, centred, y up
    return [((u - 50) * ICON_SCALE, (50 - v) * ICON_SCALE) for u, v in points]
def rect(x0, y0, x1, y1): return Polygon(svgish([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))

def icons():
    arrow = Polygon(svgish([(50, 16), (80, 48), (62, 48), (62, 84), (38, 84), (38, 48), (20, 48)]))
    tornado = unary_union([rect(*r) for r in [(16, 19, 84, 27), (26, 32, 80, 40), (36, 45, 76, 53), (42, 58, 70, 65),
                                              (46, 70, 64, 76), (48, 81, 58, 86)]])
    dome_pts = [(50 + 30 * math.cos(math.radians(a)), 60 - 30 * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    dome = unary_union([Polygon(svgish(dome_pts)), rect(14, 65, 86, 73), rect(24, 77, 76, 82)])
    # shoot again: a clockwise "again" arrow (like U+21BB), ring 1.8 mm wide, head at the top pointing clockwise
    ro, ri, a0, a1 = 5.4, 3.6, 60.0, -250.0                  # sweep from 60 deg clockwise round to 110 deg
    arc = [(ro * math.cos(math.radians(a0 + (a1 - a0) * i / 60)), ro * math.sin(math.radians(a0 + (a1 - a0) * i / 60))) for i in range(61)]
    arc += [(ri * math.cos(math.radians(a1 + (a0 - a1) * i / 60)), ri * math.sin(math.radians(a1 + (a0 - a1) * i / 60))) for i in range(61)]
    t = math.radians(110.0)
    head = Polygon([(6.6 * math.cos(t), 6.6 * math.sin(t)), (2.4 * math.cos(t), 2.4 * math.sin(t)),
                    (4.5 * math.cos(math.radians(72.0)), 4.5 * math.sin(math.radians(72.0)))])
    again = unary_union([Polygon(arc).buffer(0), head])
    return {"ramp": arrow, "spinner": tornado, "saucer": dome, "shoot_again": again}

def solid(poly, z0, z1):
    parts = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
    meshes = [trimesh.creation.extrude_polygon(p, z1 - z0) for p in parts if p.area > 1e-4]
    m = trimesh.util.concatenate(meshes); m.apply_translation((0, 0, z0)); return m

def insert_pair(art):
    """Print frame: visible face on the plate at z = 0, so the art is mirrored left-right."""
    body = trimesh.creation.cylinder(radius=OD / 2, height=H, sections=128); body.apply_translation((0, 0, H / 2))
    bore = trimesh.creation.cylinder(radius=BORE / 2, height=H, sections=128); bore.apply_translation((0, 0, SKIN + H / 2))
    white = body.difference(bore, engine="manifold")
    if art is None: return white, None
    art = affinity.scale(art, -1, 1, origin=(0, 0))                    # mirror for face-down printing
    letter = solid(art, 0.0, SKIN)
    white = white.difference(letter, engine="manifold")
    return white, letter

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    font = TTFont(sys.argv[1])
    cap_units = glyph_shape(font, "H").bounds[3]               # cap height from the H
    arts = {ch: fit_letter(glyph_shape(font, ch), cap_units) for ch in "CYISU"}
    arts.update(icons())
    order = ["C", "Y", "I", "S", "U", "ramp", "spinner", "saucer", "shoot_again"]
    out = os.path.join(ROOT, "stl", "inserts"); os.makedirs(out, exist_ok=True)
    plate_w, plate_c = [], []
    for k, name in enumerate(order):
        art = arts[name]
        if art is not None:
            thin = art.area - art.buffer(-0.2).buffer(0.2).area     # area in strokes thinner than 0.4 mm
            w = art.bounds[2] - art.bounds[0]; h = art.bounds[3] - art.bounds[1]
            print("%-11s %.1f x %.1f mm, %.2f mm^2 thinner than 0.4 mm" % (name, w, h, thin))
        white, letter = insert_pair(art)
        white.export(os.path.join(out, "insert_%s_white.stl" % name))
        if letter is not None: letter.export(os.path.join(out, "insert_%s_cardinal.stl" % name))
        dx, dy = (k % 3) * 25.0, (k // 3) * 25.0
        plate_w.append(white.copy().apply_translation((dx, dy, 0)))
        if letter is not None: plate_c.append(letter.copy().apply_translation((dx, dy, 0)))
    trimesh.util.concatenate(plate_w).export(os.path.join(ROOT, "stl", "inserts_plate_white.stl"))
    trimesh.util.concatenate(plate_c).export(os.path.join(ROOT, "stl", "inserts_plate_cardinal.stl"))
    print("watertight:", all(m.is_watertight for m in plate_w + plate_c))

if __name__ == "__main__":
    main()
