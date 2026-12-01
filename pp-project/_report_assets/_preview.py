"""Render report pages to PNG contact sheets: python _preview.py [dpi] [pages per sheet]"""
import sys
from pathlib import Path

import fitz
from PIL import Image

PDF = Path(r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
           r"\ARAHAN KUJUR_Personal Project\Criterion C - Reflecting\AK_PP Report.pdf")
OUT = Path(__file__).resolve().parent

dpi = int(sys.argv[1]) if len(sys.argv) > 1 else 60
per_sheet = int(sys.argv[2]) if len(sys.argv) > 2 else 4
doc = fitz.open(PDF)
pages = []
for page in doc:
    pix = page.get_pixmap(dpi=dpi)
    pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))

for s in range(0, len(pages), per_sheet):
    group = pages[s:s + per_sheet]
    w = sum(p.width for p in group) + 12 * (len(group) - 1)
    sheet = Image.new("RGB", (w, max(p.height for p in group)), (120, 120, 120))
    x = 0
    for p in group:
        sheet.paste(p, (x, 0))
        x += p.width + 12
    name = OUT / f"_preview_{s // per_sheet + 1}.png"
    sheet.save(name)
    print(name.name, f"pages {s + 1}-{s + len(group)}")
