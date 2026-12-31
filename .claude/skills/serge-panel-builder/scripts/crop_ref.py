"""Zoom into part of a reference photo so small details can be read.
usage: python3 crop_ref.py IMAGE OUT.png X0 Y0 X1 Y1 [SCALE=3]
(pixel coordinates in the original image; webp/jpg/png all work with Pillow)"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
x0, y0, x1, y1 = [int(v) for v in sys.argv[3:7]]
s = float(sys.argv[7]) if len(sys.argv) > 7 else 3.0
r = im.crop((x0, y0, x1, y1))
r.resize((int(r.width * s), int(r.height * s)), Image.LANCZOS).save(sys.argv[2])
print("wrote", sys.argv[2], "from image of size", im.size)
