import glob
import os
import sys

import fitz

EXEMPLARS = r"C:\Users\Noah\Projects\pp\Examplar"


def scan(path):
    doc = fitz.open(path)
    total = 0
    images = 0
    sections = []
    current, count = "(start)", 0
    for pno, page in enumerate(doc):
        images += len(page.get_images())
        for block in page.get_text("dict")["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                spans = [s for s in line["spans"] if s["text"].strip()]
                if not spans:
                    continue
                text = "".join(s["text"] for s in spans).strip()
                bold = all(("Bold" in s["font"]) or (s["flags"] & 16) for s in spans)
                size = max(s["size"] for s in spans)
                n = len(text.split())
                total += n
                if (bold and n <= 18) or size >= 13:
                    sections.append((current, count))
                    flag = "B" if bold else ""
                    current = f"p{pno + 1} [{size:.0f}{flag}] {text[:95]}"
                    count = 0
                else:
                    count += n
    sections.append((current, count))
    print(f"##### {os.path.basename(path)}  pages={len(doc)}  words={total}  images={images}")
    for name, words in sections:
        print(f"   {words:4d}  {name}")


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(glob.glob(os.path.join(EXEMPLARS, "*.pdf")))
    for target in targets:
        scan(target)
