"""Word-level differences between two success criteria documents: python _sc_diff.py OLD.docx NEW.docx"""
import difflib
import sys

from docx import Document


def cells(path):
    doc = Document(path)
    table = doc.tables[0]
    rows = [["\n".join(p.text for p in c.paragraphs) for c in row.cells] for row in table.rows]
    paras = [p.text for p in doc.paragraphs if p.text.strip()]
    return rows, paras


old_rows, old_paras = cells(sys.argv[1])
new_rows, new_paras = cells(sys.argv[2])
print(f"rows: old {len(old_rows)}, new {len(new_rows)}; columns: old {len(old_rows[0])}, new {len(new_rows[0])}")
print("paragraphs outside the table changed:", old_paras != new_paras)

old_labels = [r[0] for r in old_rows]
new_labels = [r[0] for r in new_rows]
if old_labels != new_labels:
    print("row labels differ:")
    print("  old:", old_labels)
    print("  new:", new_labels)

for r in range(max(len(old_rows), len(new_rows))):
    for c in range(max(len(old_rows[0]), len(new_rows[0]))):
        a = old_rows[r][c] if r < len(old_rows) and c < len(old_rows[r]) else ""
        b = new_rows[r][c] if r < len(new_rows) and c < len(new_rows[r]) else ""
        if a == b:
            continue
        label = new_rows[r][0] if r < len(new_rows) else old_rows[r][0]
        print(f"\n== row {r} ({label}), column {c} ({new_rows[0][c] if c < len(new_rows[0]) else '?'})")
        sm = difflib.SequenceMatcher(None, a.split(), b.split())
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            print(f"  {op:7} old: {' '.join(a.split()[i1:i2])!r}")
            print(f"          new: {' '.join(b.split()[j1:j2])!r}")
