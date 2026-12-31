"""Put the reference photo and the rendered panel side by side (same height) so they can be compared by eye.
usage: python3 compare_ref.py REF_IMAGE RENDER.png OUT_PREFIX [PANEL.svg]
Writes OUT_PREFIX_full.png plus OUT_PREFIX_L.png and OUT_PREFIX_R.png (left / right halves, larger)."""
import sys
from PIL import Image
ref = Image.open(sys.argv[1]).convert("RGB")
mine = Image.open(sys.argv[2]).convert("RGB")
# Crop the render to the panel area. The page may be 8" (viewBox 0 0 768 672) or 7 7/8" (6 0 756 672):
# pass the SVG as a 4th argument to read its viewBox, else 8" is assumed.
vx, vw = 0.0, 768.0
if len(sys.argv) > 4:
    import re
    m = re.search(r'viewBox="\s*([-\d.]+)[\s,]+[-\d.]+[\s,]+([\d.]+)', open(sys.argv[4]).read(4000))
    if m:
        vx, vw = float(m.group(1)), float(m.group(2))
s = mine.width / vw
mine = mine.crop((int((30 - vx) * s), int(15 * s), int((738 - vx) * s), int(650 * s)))      # panel area only


def pair(a, b, h):
    a = a.resize((int(a.width * h / a.height), h), Image.LANCZOS)
    b = b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    o = Image.new("RGB", (a.width + b.width + 16, h), "white")
    o.paste(a, (0, 0)); o.paste(b, (a.width + 16, 0))
    return o


pair(ref, mine, 1300).save(sys.argv[3] + "_full.png")
for name, (x0, x1) in (("L", (0, 0.53)), ("R", (0.47, 1.0))):
    a = ref.crop((int(ref.width * x0), 0, int(ref.width * x1), ref.height))
    b = mine.crop((int(mine.width * x0), 0, int(mine.width * x1), mine.height))
    pair(a, b, 1300).save("%s_%s.png" % (sys.argv[3], name))
print("wrote", sys.argv[3] + "_full.png / _L.png / _R.png")
