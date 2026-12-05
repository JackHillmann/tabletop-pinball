# Builds release_test.html: page head + body with the release parts embedded (exported from Fusion in the release's
# local frame: x downstream, y away from the rail, z up, pocket centre at the origin; see).
import base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
names = ["cap", "cap_f", "acorn", "acorn_f", "bracket", "sol", "sol_f"]
blob = ",".join('%s:"%s"' % (n, base64.b64encode(open(os.path.join(HERE, n + ".stl"), "rb").read()).decode()) for n in names)
src = open(os.path.join(HERE, "head.html"), encoding="utf-8").read() + open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
src = src.replace("Saucer kicker <span>build", "Ball release <span>build")
open(os.path.join(HERE, "release_test.html"), "w", encoding="utf-8").write(src.replace("/*STLS*/", blob))
print("ok", os.path.getsize(os.path.join(HERE, "release_test.html")))
