# Builds spinner_test.html: page head + body with the spinner bench parts embedded (exported from Fusion in playfield mm,
# assembled, by export_parts.py). See.
import base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
names = ["wall_l", "wall_r", "flag", "jig"]
blob = ",".join('%s:"%s"' % (n, base64.b64encode(open(os.path.join(HERE, n + ".stl"), "rb").read()).decode()) for n in names)
src = open(os.path.join(HERE, "head.html"), encoding="utf-8").read() + open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
open(os.path.join(HERE, "spinner_test.html"), "w", encoding="utf-8").write(src.replace("/*STLS*/", blob))
print("ok", os.path.getsize(os.path.join(HERE, "spinner_test.html")))
