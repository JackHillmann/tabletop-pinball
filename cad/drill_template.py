"""Cyclones playfield 1:1 drill template -> tiled PDF (no external libraries).

Reads ../layout/layout_locked.json (mm, origin = bottom-left of the playfield, y up the table)
and writes ../layout/drill_template_letter.pdf (8 landscape Letter pages) and
../layout/drill_template_13x19.pdf (4 pages for the Epson's 13 x 19 paper) and
../layout/drill_template_24x36.pdf (ONE sheet: get it printed at a print shop; use this one for the real playfield).
Print at 100% / "Actual size". Every page has a 4-inch check bar.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = json.load(open(os.path.join(HERE, '..', 'layout', 'layout_locked.json')))
PT = 72 / 25.4                       # mm -> points
PFW, PFH = LAY['playfield']['w'], LAY['playfield']['h']

# ---------------- drawing primitives (in playfield mm) ----------------
prims = []   # (kind, data, style)  style: 'cut' solid dark, 'drill' red solid, 'ghost' grey dashed, 'thin' grey solid
def line(a, b, st='thin'): prims.append(('line', (a, b), st))
def poly(pts, st='thin', closed=False): prims.append(('poly', (pts, closed), st))
def circ(c, r, st='ghost'): prims.append(('circ', (c, r), st))
def cross(c, s=4, st='drill'): line((c[0]-s, c[1]), (c[0]+s, c[1]), st); line((c[0], c[1]-s), (c[0], c[1]+s), st)
def text(p, s, size=7, st='label'): prims.append(('text', (p, s, size), st))
def arc(c, r, a0, a1, st='thin', n=24):
    poly([(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)), c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)], st)

# playfield edge
poly([(0, 0), (PFW, 0), (PFW, PFH), (0, PFH)], 'cut', closed=True)
ta = LAY['top_arcs']
arc(ta['left']['c'], ta['left']['r'], 180, 90); arc(ta['right']['c'], ta['right']['r'], 90, 0)
text((PFW/2, 10), 'FRONT (flipper end)  -  bottom edge of the playfield', 8)
pl = LAY['plunger_lane']; line((pl['wall_x'], pl['wall_y'][0]), (pl['wall_x'], pl['wall_y'][1]))
text((pl['ball_rest_x'], 60), 'plunger', 6)
circ((pl['ball_rest_x'], pl['ball_rest_y']), 9.5, 'ghost'); text((pl['ball_rest_x'] - 2, pl['ball_rest_y'] + 13), 'ball at rest', 4.5)
br = LAY['ball_return']; line(*br['rail']); text((120, 28), 'ball return rail (apron covers below)', 5.5)
text((330, 4), 'trough IR sensors are in the apron rail (no drain switch)', 4.5)

# flippers: 3/4" holes to drill now + 1/16" pilot on the bat-rest line (for the placement template)
for side, f in LAY['flippers'].items():
    if side not in ('left', 'right'): continue
    c = f['pivot']; circ(c, f['hole_dia']/2, 'drill'); cross(c, 6)
    a = math.radians(f['rest_deg']); bat = LAY['flippers']['bat_len']
    poly([c, (c[0]+bat*math.cos(a), c[1]+bat*math.sin(a))], 'ghost')
    pin = (c[0]+45*math.cos(a), c[1]+45*math.sin(a)); circ(pin, 1.2, 'drill'); cross(pin, 3)
    text((c[0], c[1]+18), 'DRILL 3/4"', 7, 'drill')
    text((pin[0], pin[1]-7), '1/16" pilot', 5.5, 'drill')

for side in ('left', 'right'):
    for a, b in LAY['inlane_outlane_guides'][side]: line(a, b)
    s = LAY['slingshots'][side]; poly([s['top'], s['bottom'], s['corner']], 'thin', closed=True)
for p in LAY['posts_r5']: circ(p, 5); cross(p, 2.5, 'thin')

pb = LAY['pop_bumpers']
for i, c in enumerate(pb['centers']): circ(c, pb['r']); cross(c); text((c[0], c[1]-pb['r']-6), 'pop bumper', 6)
sp = LAY['spinner']
for x in sp['lane_walls_x']: line((x, sp['lane_y'][0]), (x, sp['lane_y'][1]))
line((sp['lane_walls_x'][0], sp['axle_y']), (sp['lane_walls_x'][1], sp['axle_y']), 'ghost'); text(((sp['lane_walls_x'][0]+sp['lane_walls_x'][1])/2, sp['axle_y']+5), 'spinner axle', 5.5)
tl = LAY['top_lanes']
for x in tl['guides_x']: line((x, tl['guides_y'][0]), (x, tl['guides_y'][1]))
for i, ch in enumerate(tl['letters']):
    x = (tl['guides_x'][i]+tl['guides_x'][i+1])/2; text((x, tl['guides_y'][1]-12), ch, 9)
tg = LAY['targets']
for ch in ('C', 'Y'):
    y = tg[ch]['y']; poly([(0, y-tg['width']/2), (tg['x_face'], y-tg['width']/2), (tg['x_face'], y+tg['width']/2), (0, y+tg['width']/2)], 'thin', True)
    text((tg['x_face']+8, y), ch + ' target', 6)
d = LAY['cyclone_disc']; circ(d['c'], d['r']); cross(d['c']); text((d['c'][0], d['c'][1]-d['r']-6), 'spinning disc', 6)
sc = LAY['saucer']; circ(sc['c'], sc['r']); cross(sc['c']); text((sc['c'][0], sc['c'][1]+sc['r']+5), 'saucer', 6)
rp = LAY['ramp']
line((rp['entrance_x'][0]-3, 455), (rp['entrance_x'][0]-3, 522)); line((rp['entrance_x'][0]-3, 522), (rp['entrance_x'][1]+3, 522), 'ghost')
line((rp['entrance_x'][0], rp['entrance_y']), (rp['entrance_x'][1], rp['entrance_y']), 'ghost')
text(((rp['entrance_x'][0]+rp['entrance_x'][1])/2, rp['entrance_y']+20), 'ramp entrance', 6)
poly([(q[0], q[1]) for q in rp['path_xyz']], 'ghost')
for name, p in LAY['inserts'].items():
    if name == 'lanes':
        for q in p: circ(q, 9.5, 'ghost')
    else: circ(p, 9.5, 'ghost')
text((LAY['inserts']['shoot_again'][0], LAY['inserts']['shoot_again'][1]+15), 'shoot again light', 5.5)

# every other hole, from cad/holes.py: blue = drill after that part has been printed and test-fitted
import sys; sys.path.insert(0, HERE)
import holes as _holes
for h in _holes.holes():
    if h['group'] == 'flipper': continue          # already drawn above in red
    if h['kind'] == 'round':
        circ(h['c'], h['d'] / 2, 'later'); cross(h['c'], min(3, h['d'] / 2 + 1.5), 'later')
        if h['d'] >= 6: text((h['c'][0], h['c'][1] - h['d'] / 2 - 4), h['what'], 4.5, 'later')
        elif 'TOP' in h['what']: text((h['c'][0] - 14, h['c'][1] - 6), '1/16" pilot from TOP, 1/2" deep', 4.0, 'later')
    else:
        d = h['dir']; nrm = (-d[1], d[0]); hl, hw = h['len'] / 2, h['w'] / 2; c = h['c']
        pts = [(c[0] + d[0] * a + nrm[0] * b, c[1] + d[1] * a + nrm[1] * b) for a, b in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))]
        poly(pts, 'later', closed=True); cross(c, 2.5, 'later')
        text((c[0] + nrm[0] * (hw + 5), c[1] + nrm[1] * (hw + 5)), h['what'], 4.5, 'later')

# routed in the UNDERSIDE (not through): dashed outline, labelled. Flip the template over the board's edge to mark it
for a, b, w, dep, what in _holes.underside_grooves():
    d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L); nrm = (-d[1], d[0])
    pts = [(a[0] + nrm[0] * w / 2, a[1] + nrm[1] * w / 2), (b[0] + nrm[0] * w / 2, b[1] + nrm[1] * w / 2),
           (b[0] - nrm[0] * w / 2, b[1] - nrm[1] * w / 2), (a[0] - nrm[0] * w / 2, a[1] - nrm[1] * w / 2)]
    poly(pts, 'ghost', closed=True); text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 9), 'UNDERSIDE groove: ' + what, 4.0, 'later')

# ---------------- PDF writer ----------------
STYLE = {'cut': ('0 0 0', 1.1, None), 'drill': ('0.75 0.05 0.1', 1.0, None), 'thin': ('0.35 0.35 0.35', 0.6, None),
         'ghost': ('0.45 0.45 0.45', 0.5, '[3 2] 0'), 'grid': ('0.82 0.82 0.82', 0.35, None), 'later': ('0.1 0.3 0.8', 0.7, None)}

def esc(t): return t.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

def page_stream(ox, oy, cw, ch, mx, my, pw, ph, label, cols, rows, col, row):
    """ox,oy: tile origin in playfield inches; cw,ch: content size in inches; mx,my: page margins in points."""
    s = []
    def P(x_mm, y_mm): return (mx + (x_mm/25.4 - ox)*72, my + (y_mm/25.4 - oy)*72)
    s.append('q')
    s.append(f'{mx:.2f} {my:.2f} {cw*72:.2f} {ch*72:.2f} re W n')
    # 1-inch grid with labels, aligned to the playfield origin, so tiles line up when taped
    s.append(f'{STYLE["grid"][0]} RG {STYLE["grid"][1]} w')
    for i in range(int(math.floor(ox)), int(math.ceil(ox+cw))+1):
        x = mx + (i-ox)*72; s.append(f'{x:.2f} {my:.2f} m {x:.2f} {my+ch*72:.2f} l S')
    for j in range(int(math.floor(oy)), int(math.ceil(oy+ch))+1):
        y = my + (j-oy)*72; s.append(f'{mx:.2f} {y:.2f} m {mx+cw*72:.2f} {y:.2f} l S')
    for kind, dat, st in prims:
        if kind == 'text':
            (p, txt, size) = dat; x, y = P(*p)
            col_ = '0.75 0.05 0.1' if st == 'drill' else ('0.1 0.3 0.8' if st == 'later' else '0.15 0.15 0.15')
            wdt = len(txt)*size*0.5
            s.append(f'BT /F1 {size} Tf {col_} rg {x-wdt/2:.2f} {y-size*0.35:.2f} Td ({esc(txt)}) Tj ET')
            continue
        c, w, dash = STYLE[st]
        s.append(f'{c} RG {w} w ' + (f'{dash} d' if dash else '[] 0 d'))
        if kind == 'line':
            (a, b) = dat; x0, y0 = P(*a); x1, y1 = P(*b); s.append(f'{x0:.2f} {y0:.2f} m {x1:.2f} {y1:.2f} l S')
        elif kind == 'poly':
            pts, closed = dat; q = [P(*p) for p in pts]
            s.append(f'{q[0][0]:.2f} {q[0][1]:.2f} m ' + ' '.join(f'{x:.2f} {y:.2f} l' for x, y in q[1:]) + (' h S' if closed else ' S'))
        elif kind == 'circ':
            (cc, r) = dat; x, y = P(*cc); R = r*PT; k = 0.5523*R
            s.append(f'{x+R:.2f} {y:.2f} m {x+R:.2f} {y+k:.2f} {x+k:.2f} {y+R:.2f} {x:.2f} {y+R:.2f} c '
                     f'{x-k:.2f} {y+R:.2f} {x-R:.2f} {y+k:.2f} {x-R:.2f} {y:.2f} c '
                     f'{x-R:.2f} {y-k:.2f} {x-k:.2f} {y-R:.2f} {x:.2f} {y-R:.2f} c '
                     f'{x+k:.2f} {y-R:.2f} {x+R:.2f} {y-k:.2f} {x+R:.2f} {y:.2f} c S')
    s.append('Q')
    # tile frame, trim marks, page info and the 4" scale check
    s.append(f'0 0 0 RG 0.4 w [2 2] 0 d {mx:.2f} {my:.2f} {cw*72:.2f} {ch*72:.2f} re S [] 0 d')
    info = f'Drill template - {label} - row {row+1} of {rows}, column {col+1} of {cols} (row 1 = front)'
    s.append(f'BT /F1 8 Tf 0 0 0 rg {mx:.2f} {my-14:.2f} Td ({esc(info)}) Tj ET')
    s.append(f'BT /F1 7 Tf 0 0 0 rg {mx:.2f} {my+ch*72+6:.2f} Td (Print at 100% \\(Actual size\\). Trim on the dashed frame; butt tiles so the 1-inch grid continues. Red = drill now. Blue = drill after that part is test-fitted \\(hole size in mm\\).) Tj ET')
    bx, by = pw - mx - 4*72, my - 14
    s.append(f'0 0 0 RG 1.2 w {bx:.2f} {by:.2f} m {bx+288:.2f} {by:.2f} l S {bx:.2f} {by-4:.2f} m {bx:.2f} {by+4:.2f} l S {bx+288:.2f} {by-4:.2f} m {bx+288:.2f} {by+4:.2f} l S')
    s.append(f'BT /F1 7 Tf {bx+70:.2f} {by+5:.2f} Td (this bar must measure exactly 4 inches) Tj ET')
    return '\n'.join(s)

def write_pdf(path, pw, ph, mx, my, cw, ch, label):
    cols, rows = math.ceil(PFW/25.4/cw - 1e-9), math.ceil(PFH/25.4/ch - 1e-9)
    streams = []
    for r in range(rows):
        for c in range(cols):
            streams.append(page_stream(c*cw, r*ch, cw, ch, mx, my, pw, ph, label, cols, rows, c, r))
    objs = ['<< /Type /Catalog /Pages 2 0 R >>', None, '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>']
    kids = []
    for st in streams:
        data = st.encode('latin-1')
        objs.append(f'<< /Length {len(data)} >>\nstream\n'.encode('latin-1') + data + b'\nendstream')
        objs.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw} {ph}] /Resources << /Font << /F1 3 0 R >> >> /Contents {len(objs)} 0 R >>')
        kids.append(len(objs))
    objs[1] = f'<< /Type /Pages /Kids [{" ".join(f"{k} 0 R" for k in kids)}] /Count {len(kids)} >>'
    out = bytearray(b'%PDF-1.4\n'); offs = []
    for i, o in enumerate(objs):
        offs.append(len(out)); body = o if isinstance(o, bytes) else o.encode('latin-1')
        out += f'{i+1} 0 obj\n'.encode() + body + b'\nendobj\n'
    x = len(out)
    out += f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode() + b''.join(f'{o:010d} 00000 n \n'.encode() for o in offs)
    out += f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n'.encode()
    open(path, 'wb').write(out)
    return cols*rows

outdir = os.path.join(HERE, '..', 'layout')
n1 = write_pdf(os.path.join(outdir, 'drill_template_letter.pdf'), 792, 612, 36, 36, 10, 7.5, 'Letter landscape')
n2 = write_pdf(os.path.join(outdir, 'drill_template_13x19.pdf'), 936, 1368, 36, 36, 12, 18, '13 x 19 paper')
# one sheet, no tiling (2026-10-29): a 24 x 36 engineering print from a print shop. Taped tiles add up small errors
# over 30"; the single sheet doesn't. Still check the 4" bar and the 1" grid with a ruler before drilling.
n3 = write_pdf(os.path.join(outdir, 'drill_template_24x36.pdf'), 24 * 72, 36 * 72, 72, 108, 16.5, 30.5, '24 x 36 single sheet')
print('letter pages', n1, ' 13x19 pages', n2, ' 24x36 pages', n3)
