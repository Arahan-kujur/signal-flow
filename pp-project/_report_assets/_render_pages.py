"""Render selected PDF pages side by side into one PNG for a quick layout look.

Usage: python _render_pages.py out.png file.pdf:3 file.pdf:7 other.pdf:2 ...
"""
import sys

import fitz
from PIL import Image

out = sys.argv[1]
images = []
for spec in sys.argv[2:]:
    path, page = spec.rsplit(":", 1)
    doc = fitz.open(path)
    pix = doc[int(page) - 1].get_pixmap(dpi=60)
    images.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))

height = max(im.height for im in images)
sheet = Image.new("RGB", (sum(im.width for im in images) + 10 * (len(images) - 1), height), "white")
x = 0
for im in images:
    sheet.paste(im, (x, 0))
    x += im.width + 10
sheet.save(out)
print(out, sheet.size)
