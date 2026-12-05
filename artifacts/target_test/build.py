# Builds target_test.html: page head + body with the C/Y target parts embedded (exported from Fusion in playfield mm,
# assembled, from cad/targets.py; *_f = the face hit to its stop and the switch blade pushed). See.
import base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
names = ["housing", "faceY", "faceY_f", "faceC", "faceC_f", "clampY", "clampC", "swY", "swY_f", "swC", "swC_f", "sleeveY", "sleeveC"]
blob = ",".join('%s:"%s"' % (n, base64.b64encode(open(os.path.join(HERE, n + ".stl"), "rb").read()).decode()) for n in names)
src = open(os.path.join(HERE, "head.html"), encoding="utf-8").read() + open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
open(os.path.join(HERE, "target_test.html"), "w", encoding="utf-8").write(src.replace("/*STLS*/", blob))
print("ok", os.path.getsize(os.path.join(HERE, "target_test.html")))
