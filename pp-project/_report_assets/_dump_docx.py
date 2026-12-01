import sys
from docx import Document

for path in sys.argv[1:]:
    doc = Document(path)
    print("=" * 100)
    print(path)
    for p in doc.paragraphs:
        if p.text.strip():
            print("P:", p.text)
    for ti, table in enumerate(doc.tables):
        print(f"--- table {ti}: {len(table.rows)} rows x {len(table.columns)} cols")
        for row in table.rows:
            cells = []
            for c in row.cells:
                t = " / ".join(x for x in c.text.split("\n") if x.strip())
                if not cells or cells[-1] != t:
                    cells.append(t)
            print(" | ".join(cells))
