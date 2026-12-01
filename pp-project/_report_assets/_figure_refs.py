"""Print every sentence that cites a figure next to that figure's caption, to check references by eye."""
import re

import fitz

PDF = (r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
       r"\ARAHAN KUJUR_Personal Project\Criterion C - Reflecting\AK_PP Report.pdf")

text = " ".join(page.get_text() for page in fitz.open(PDF))
text = re.sub(r"\s+", " ", text)
captions = dict(re.findall(r"Figure (\d+): (.{0,70}?)(?= Figure \d+:|  |\. |$)", text))
for sentence in re.split(r"(?<=[.;:])\s+", text):
    if sentence.startswith("Figure") and re.match(r"Figure \d+:", sentence):
        continue
    for group in re.findall(r"Figures? ((?:\d+[a-z]?(?:, | and )?)+)", sentence):
        for n in re.findall(r"\d+", group):
            print(f"[{n:>2}] {captions.get(n, '???')[:55]:<55} <- {sentence[:110]}")
