# Builds page.html (the glass rail + lockdown bar preview) with the two renders inlined.
# Renders come from cad/check_glass_rails.py (GR_RENDER_DIR) + scratchpad rv.py (pyvista).
import base64
img = {k: base64.b64encode(open(f"v_{k}.png", "rb").read()).decode() for k in ("all", "front")}
html = open("page_src.html", encoding="utf-8").read()
for k, v in img.items(): html = html.replace("{{%s}}" % k, "data:image/png;base64," + v)
open("page.html", "w", encoding="utf-8").write(html)
