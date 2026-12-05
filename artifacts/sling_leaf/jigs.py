# Copies the left sling's two drill jigs into this page's frame (x along the kick rubber from its middle, y out toward
# the ball, z up). stl/jig_sling_left.stl is exported relative to the rubber's middle (world axes), and
# stl/jig_under_sling_L.stl in playfield coordinates, so both just get turned (and the under jig moved) into the sling frame.
import json, math, os, struct
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
L = json.load(open(os.path.join(ROOT, "layout", "layout_locked.json")))["slingshots"]["left"]
T, C = L["top"], L["corner"]
mid = ((T[0] + C[0]) / 2, (T[1] + C[1]) / 2); ln = math.dist(T, C)
d = ((C[0] - T[0]) / ln, (C[1] - T[1]) / ln); n = (-d[1], d[0])

def conv(src, dst, off):
    b = bytearray(open(os.path.join(ROOT, "stl", src), "rb").read()); cnt = struct.unpack_from("<I", b, 80)[0]
    for i in range(cnt):
        o = 84 + i * 50
        for k in range(4):                                   # normal + 3 vertices
            x, y, z = struct.unpack_from("<3f", b, o + k * 12)
            if k: x, y = x - off[0], y - off[1]
            struct.pack_into("<3f", b, o + k * 12, x * d[0] + y * d[1], x * n[0] + y * n[1], z)
    open(os.path.join(HERE, dst), "wb").write(b)

conv("jig_sling_left.stl", "jig_top.stl", (0, 0))
conv("jig_under_sling_L.stl", "jig_under.stl", mid)
print("ok")
