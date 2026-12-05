# Builds kicker_direct.html: page head + body with the assembled saucer STLs embedded.
# The STLs are exported from Fusion in the saucer frame (cad/saucer.py; export snippet in).
import base64, os
HERE = os.path.dirname(os.path.abspath(__file__))
names = ["cup", "fork", "fork_f", "bracket", "sol", "sol_f", "board", "acorn", "acorn_f"]
blob = ",".join('%s:"%s"' % (n, base64.b64encode(open(os.path.join(HERE, n + ".stl"), "rb").read()).decode()) for n in names)
src = open(os.path.join(HERE, "head.html"), encoding="utf-8").read() + open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
open(os.path.join(HERE, "kicker_direct.html"), "w", encoding="utf-8").write(src.replace("/*STLS*/", blob))
print("ok", os.path.getsize(os.path.join(HERE, "kicker_direct.html")))
