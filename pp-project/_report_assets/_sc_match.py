"""Check that the report's success criteria table is word for word the table in the success criteria document.

Empty paragraphs at the end of a cell are ignored, because the report drops them.
"""
from docx import Document

SRC = r"C:\Users\Noah\Projects\pp\Success Criteria.docx"
REPORT = (r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
          r"\ARAHAN KUJUR_Personal Project\Criterion C - Reflecting\AK_PP Report.docx")


def cells(table):
    out = []
    for row in table.rows:
        texts = []
        for c in row.cells:
            paras = [p.text for p in c.paragraphs]
            while len(paras) > 1 and not paras[-1].strip():
                paras.pop()
            texts.append("\n".join(paras))
        out.append(texts)
    return out


source = cells(Document(SRC).tables[0])
report_doc = Document(REPORT)
matches = [t for t in report_doc.tables if t.rows[0].cells[0].text.strip() == source[0][0]]
print("tables in report starting with", repr(source[0][0]) + ":", len(matches))
copy = cells(matches[0])
print("rows:", len(source), "in the document,", len(copy), "in report")
diffs = [(r, c) for r in range(max(len(source), len(copy))) for c in range(4)
         if r >= len(source) or r >= len(copy) or source[r][c] != copy[r][c]]
print("cells that differ:", diffs or "none")
for r, c in diffs[:5]:
    print("  doc:   ", repr(source[r][c][:120]) if r < len(source) else None)
    print("  report:", repr(copy[r][c][:120]) if r < len(copy) else None)
sizes = {run.font.size.pt for row in matches[0].rows for cell in row.cells for p in cell.paragraphs for run in p.runs}
print("font sizes in the report copy:", sizes)
