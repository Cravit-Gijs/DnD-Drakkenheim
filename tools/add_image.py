"""Zet een plaatje klaar voor de app: verkleint tot max 1600 px, slaat op als jpg in img/.
Gebruik: python3 tools/add_image.py <bestand> <node-id>
Voeg daarna in data.js bij IMG toe:  <node-id>:[["img/<node-id>.jpg","bijschrift"]]"""
import sys
from pathlib import Path
from PIL import Image, ImageOps
src, nid = sys.argv[1], sys.argv[2]
im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
im.thumbnail((1600, 1600))
out = Path(__file__).resolve().parent.parent / "img" / f"{nid}.jpg"
n = 1
while out.exists():
    n += 1; out = out.with_name(f"{nid}-{n}.jpg")
im.save(out, quality=82, progressive=True)
print(out.relative_to(out.parent.parent), im.size, out.stat().st_size // 1024, "KB")
