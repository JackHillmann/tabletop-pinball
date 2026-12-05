# Builds sling_leaf.html: page head + body with the left slingshot's parts embedded (exported from Fusion in the sling's
# local frame: x along the kick rubber, y outward, z up; see).
import base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
names = ["body", "cover", "band", "switches", "mounts", "bracket", "slider", "slider_f", "coil", "coil_f", "jig_top", "jig_under"]   # jig_*: run jigs.py first
blob = ",".join('%s:"%s"' % (n, base64.b64encode(open(os.path.join(HERE, n + ".stl"), "rb").read()).decode()) for n in names)
src = open(os.path.join(HERE, "head.html"), encoding="utf-8").read() + open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
open(os.path.join(HERE, "sling_leaf.html"), "w", encoding="utf-8").write(src.replace("/*STLS*/", blob))
print("ok", os.path.getsize(os.path.join(HERE, "sling_leaf.html")))
