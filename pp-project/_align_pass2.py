"""Second pass: Success Criteria safety/metrics rows + Product Plan cell formatting."""

import copy
from pathlib import Path

from docx import Document
from openpyxl import load_workbook

ROOT = Path(
    r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
    r"\ARAHAN KUJUR_Personal Project"
)

SC = ROOT / "Criterion A - Planning/Success Criteria/Success Criteria.docx"
PLAN = ROOT / "Criterion A - Planning/Product and Research Plan/Product and Research Plan.xlsx"

EDITS = [
    (
        "The README includes a limitations statement that the simulation is a simplified "
        "educational model and is not advice for real traffic control.",
        "The README includes a limitations statement that the simulation is a simplified "
        "educational model and is not advice for real traffic control, and states that a lower "
        "waiting time in the rule-breaking behaviour mode is not a recommendation, because the "
        "model cannot represent the danger of entering a junction on red.",
    ),
    (
        "Interviews and planning made it clear that a school simulation cannot replace real traffic "
        "engineering decisions.",
        "Interviews and planning made it clear that a school simulation cannot replace real traffic "
        "engineering decisions. The parent/sibling interview also listed turning vehicles, "
        "pedestrians, and buses as real factors, so the documentation states which of these are "
        "modelled and which are not.",
    ),
    (
        "Each completed experiment records average waiting time in seconds, average queue length, "
        "and throughput. Results are saved and presented in labelled graphs for all three metrics.",
        "Each completed experiment records average waiting time in seconds, average queue length, "
        "and throughput, and reports waiting time separately for left, straight, and right turns. "
        "Results are saved and presented in labelled graphs.",
    ),
    (
        "Measurable metrics are needed to compare strategies objectively rather than by visual "
        "impression alone.",
        "Measurable metrics are needed to compare strategies objectively rather than by visual "
        "impression alone. Waiting time is also split by turning movement so that a delay affecting "
        "only right-turners is visible in the results instead of being hidden inside one average.",
    ),
    (
        "Exported results file; three labelled graphs for waiting time, queue length, and throughput.",
        "Exported results file; labelled graphs for waiting time, queue length, throughput, driver "
        "behaviour comparison, and waiting time by turning movement.",
    ),
]


def all_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p


def sub_paragraph(par, old, new):
    if old not in par.text:
        return False
    for run in par.runs:
        if old in run.text:
            run.text = run.text.replace(old, new)
            return True
    replaced = par.text.replace(old, new)
    for run in par.runs[1:]:
        run.text = ""
    if par.runs:
        par.runs[0].text = replaced
    else:
        par.add_run(replaced)
    return True


def fix_sc():
    doc = Document(str(SC))
    for old, new in EDITS:
        hits = sum(1 for p in all_paragraphs(doc) if sub_paragraph(p, old, new))
        print(("  ok   " if hits else "  MISS ") + old[:70])
    doc.save(str(SC))
    print(f"Saved {SC.name}")


def fix_plan():
    wb = load_workbook(str(PLAN))
    ws = wb["Product Plan"]
    notes = {
        24: "Added after the parent interview flagged turning vehicles. Completed 10 Sept 2026.",
        25: "Driver behaviour kept separate from the traffic scenario. Completed 10 Sept 2026.",
    }
    for row in (24, 25):
        for col in range(1, 9):
            cell = ws.cell(row, col)
            template = ws.cell(23, col)
            cell._style = copy.copy(template._style)
            cell.number_format = template.number_format
        ws.cell(row, 7).value = "Done"
        ws.cell(row, 8).value = notes[row]
    wb.save(str(PLAN))
    print(f"Saved {PLAN.name}")
    for row in (23, 24, 25):
        print(
            row,
            [(c.coordinate, str(c.value)[:45], c.number_format) for c in ws[row] if c.value is not None],
        )


if __name__ == "__main__":
    fix_sc()
    fix_plan()
