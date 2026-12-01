"""Format and honesty audit of the report and bibliography PDFs."""
import re
from collections import Counter
from pathlib import Path

import fitz
from docx import Document

DIR = Path(r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
           r"\ARAHAN KUJUR_Personal Project\Criterion C - Reflecting")
NAMES = ("arahan", "kujur", "expert-surname", "coordinator-name", "supervisor-name", "expert-firstname")

for stem in ("AK_PP Report", "AK Bibliography"):
    pdf = fitz.open(DIR / f"{stem}.pdf")
    fonts, colours, links = Counter(), Counter(), 0
    text = ""
    for page in pdf:
        links += len(page.get_links())
        text += page.get_text()
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if not span["text"].strip():
                        continue
                    fonts[(span["font"].split("+")[-1], round(span["size"], 1))] += len(span["text"])
                    colours[f"{span['color']:06x}"] += 1
    print(f"== {stem}: {pdf.page_count} pages, {links} links")
    for (font, size), n in sorted(fonts.items()):
        print(f"   {font:<22} {size:>5}  {n} chars")
    print("   colours:", dict(colours))
    found = [n for n in NAMES if n in text.lower()]
    print("   names found:", found or "none")
    meta = {k: v for k, v in pdf.metadata.items() if v}
    print("   pdf metadata:", meta)

    if stem.endswith("Report"):
        captions = [int(n) for n in re.findall(r"^Figure (\d+):", text, flags=re.M)]
        cited = set()
        for group in re.findall(r"Figures? ((?:\d+[a-z]?(?:, | and )?)+)", text):
            cited.update(int(n) for n in re.findall(r"\d+", group))
        print("   captions in order:", captions == sorted(captions) and captions == list(range(1, len(captions) + 1)),
              f"({len(captions)} figures)")
        print("   figures never cited in text:", sorted(set(captions) - cited) or "none")
        print("   citations with no figure:", sorted(cited - set(captions)) or "none")
        print("   placeholders left:", text.count("INSERT IMAGE"))

doc = Document(DIR / "AK_PP Report.docx")
props = doc.core_properties
print("docx author:", repr(props.author), "last modified by:", repr(props.last_modified_by))
