"""Small wording fixes in the success criteria document, then copy it into the Criterion A folder.

Only the listed words change; every run keeps its formatting.
"""
import shutil
from pathlib import Path

from docx import Document

HERE = Path(__file__).parent
ROOT_DOC = Path(r"C:\Users\Noah\Projects\pp\Success Criteria.docx")
CRIT_A_DOC = Path(r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
                  r"\ARAHAN KUJUR_Personal Project\Criterion A - Planning\Success Criteria\Success Criteria.docx")

# (row label, column, old words, new words)
FIXES = [
    ("C — Customer", 1, "seconds, and Compare all", "seconds, and use Compare all"),
    ("E — Environment", 1, "(on windows)", "(on Windows)"),
    ("E — Environment", 2, "out of the scope, a demonstration can not rely",
     "out of the scope; a demonstration cannot rely"),
    ("S — Size", 2, "The road network, and live maps and AI", "The road network, live maps and AI"),
    ("F — Function (tick order)", 2, "is changed, comparing two runs", "is changed, two runs"),
    ("F — Function (vehicles)", 1, "to proceed from the correct exit", "to proceed to the correct exit"),
    ("F — Function (vehicles)", 1, "In a time test", "In a timed test"),
    ("F — Function (vehicles)", 1, "driver-behavior mode", "driver-behaviour mode"),
    ("F — Function (vehicles)", 2, "signalized", "signalised"),
    ("F — Function (turns)", 1, "leave the roundabout on that exit", "leave the junction by that exit"),
    ("F — Function (driver modes)", 2, "compared against with and without", "compared with and without"),
    ("F — Function (strategies)", 2, "a common safety, embedded", "a common safety feature, embedded"),
    ("F — Function (strategies)", 3, "3 strategies options", "3 strategy options"),
    ("F — Function (traffic levels)", 2, "not only when junction is", "not only when the junction is"),
    ("F — Function (fair comparison)", 1, "a single successful run", "a single lucky run"),
    ("Time / Quality", 1, "with crash-free demonstration, all working",
     "with a crash-free demonstration, Compare all working"),
]


def replace_in_paragraph(paragraph, old, new):
    """Replace old with new even if old spans several runs; the new words take the first run's format."""
    runs = paragraph.runs
    full = "".join(r.text for r in runs)
    i = full.find(old)
    if i < 0:
        return False
    j = i + len(old)
    pos, inserted = 0, False
    for run in runs:
        text = run.text
        start, end = pos, pos + len(text)
        pos = end
        if end <= i or start >= j:
            continue
        before = text[:max(0, i - start)]
        after = text[j - start:] if j < end else ""
        run.text = (before + new + after) if not inserted else (before + after)
        inserted = True
    return True


def main():
    backups = [(ROOT_DOC, HERE / "_sc_backup_root.docx"), (CRIT_A_DOC, HERE / "_sc_backup_criterion_a.docx")]
    for src, dst in backups:
        if not dst.exists():
            shutil.copy2(src, dst)

    doc = Document(str(ROOT_DOC))
    rows = {row.cells[0].text.strip(): row for row in doc.tables[0].rows}
    for label, col, old, new in FIXES:
        cell = rows[label].cells[col]
        found = [p for p in cell.paragraphs if old in "".join(r.text for r in p.runs)]
        if len(found) != 1 or cell.text.count(old) != 1:
            raise SystemExit(f"{label} [{col}]: expected one '{old}', found {cell.text.count(old)}")
        replace_in_paragraph(found[0], old, new)
        print(f"{label} [{col}]: '{old}' -> '{new}'")
    doc.save(str(ROOT_DOC))

    check = {row.cells[0].text.strip(): row for row in Document(str(ROOT_DOC)).tables[0].rows}
    for label, col, old, new in FIXES:
        text = check[label].cells[col].text
        assert new in text and (old in new or old not in text), (label, col)
    shutil.copy2(ROOT_DOC, CRIT_A_DOC)
    print("saved", ROOT_DOC.name, "and copied it to", CRIT_A_DOC.parent.name)


main()
