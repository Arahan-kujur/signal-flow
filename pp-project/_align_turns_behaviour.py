"""Align every planning document with the turning-movement + driver-behaviour features."""

import copy
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook

ROOT = Path(
    r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
    r"\ARAHAN KUJUR_Personal Project"
)

TURN_SENTENCE = (
    " Vehicles are given a left, straight, or right movement, and three driver behaviour modes "
    "(Rule-following, Free-left, Real-world) test what happens when drivers do not wait for green."
)

# file -> list of (old, new)
EDITS = {
    "Criterion A - Planning/Goals/Goal Planning Framework.docx": [
        (
            "to compare rule-based signal control strategies and analyse congestion.",
            "to compare rule-based signal control strategies and analyse congestion, including "
            "left/straight/right turning traffic and three driver behaviour modes.",
        ),
        (
            "throughput across Normal, Peak, and Uneven scenarios.",
            "throughput across Normal, Peak, and Uneven scenarios." + TURN_SENTENCE,
        ),
        (
            "comparing three controllers across Normal, Peak, and Uneven scenarios.",
            "comparing three controllers across Normal, Peak, and Uneven scenarios, with "
            "left/straight/right turning traffic and three driver behaviour modes.",
        ),
        (
            "three working controllers; three traffic scenarios; automatic calculation of average "
            "waiting time, average/maximum queue length, and throughput;",
            "three working controllers; three traffic scenarios; three driver behaviour modes; "
            "left, straight, and right turning movements; automatic calculation of average waiting "
            "time, average/maximum queue length, and throughput, with waiting time also reported "
            "separately for each turning movement;",
        ),
        (
            "The interface will label the active controller, traffic scenario, simulation time, "
            "queue lengths, average waiting time, and throughput",
            "The interface will label the active controller, traffic scenario, driver behaviour "
            "mode, simulation time, queue lengths, average waiting time, throughput, and each "
            "car's turning intention",
        ),
    ],
    "Criterion A - Planning/Goals/Learning and Product Goals.docx": [
        (
            "I will build a visual Python simulation in which vehicles arrive, queue, move through "
            "the junction, and leave the model.",
            "I will build a Python model and a Godot 4 visual demo in which vehicles arrive, queue, "
            "then turn left, go straight, or turn right through the junction before leaving the model.",
        ),
        (
            "The strategies will be compared under normal, peak, and uneven traffic using average "
            "waiting time, queue length, and throughput.",
            "The strategies will be compared under normal, peak, and uneven traffic using average "
            "waiting time, queue length, and throughput, and under three driver behaviour modes that "
            "change how closely drivers obey a red light.",
        ),
        (
            "can be used to model and compare traffic at a junction.",
            "can be used to model and compare traffic at a junction, including turning vehicles and "
            "different levels of driver rule-following.",
        ),
        (
            "throughput across Normal, Peak, and Uneven scenarios.",
            "throughput across Normal, Peak, and Uneven scenarios." + TURN_SENTENCE,
        ),
    ],
    "Criterion A - Planning/Goals/Personal Interest Statement.docx": [
        (
            "not a copy of one real signal.",
            "not a copy of one real signal. What I notice most on my own commute is that cars do not "
            "simply travel straight ahead and drivers do not always wait for green, so the product "
            "includes left and right turns as well as different levels of rule-following.",
        ),
    ],
    "Criterion A - Planning/Goals/Project Ideation.docx": [
        (
            "Current product compares fixed-time, queue-responsive, and vehicle-actuated controllers.",
            "Current product compares fixed-time, queue-responsive, and vehicle-actuated controllers, "
            "and models left/straight/right turning traffic plus three driver behaviour modes "
            "(Rule-following, Free-left, Real-world).",
        ),
    ],
    "Criterion A - Planning/Research/Research.docx": [
        (
            "throughput across Normal, Peak, and Uneven scenarios.",
            "throughput across Normal, Peak, and Uneven scenarios." + TURN_SENTENCE,
        ),
        ("How this changes my product (3 bullets):", "How this changes my product (4 bullets):"),
    ],
    "Criterion A - Planning/Research/Parent Sibling Driver Interview.docx": [
        ("How this changes my product (3 bullets):", "How this changes my product (4 bullets):"),
    ],
    "Criterion B - Applying Skills/02 Strand ii - ATL for Product Goal.docx": [
        (
            "using waiting time, queue length, and throughput.",
            "using waiting time, queue length, and throughput, with left/straight/right turning "
            "traffic and three driver behaviour modes.",
        ),
        (
            "Keyboard controls let a non-programmer switch strategies and scenarios without opening "
            "the code.",
            "Keyboard controls let a non-programmer switch strategies, scenarios, and driver "
            "behaviour modes without opening the code. Later I went back and gave every car a "
            "turning intention, drew curved paths through the junction, and put a coloured marker on "
            "each roof, because a junction where every car travels straight ahead is not a junction "
            "anyone here would recognise.",
        ),
        (
            "one generic four-approach junction, three strategies, three scenarios, three metrics, "
            "a visual demo, and comparison graphs — and explicitly not multi-junction networks, "
            "live traffic APIs, or learning controllers.",
            "one generic four-approach junction, three strategies, three scenarios, three driver "
            "behaviour modes, three metrics, a visual demo, and comparison graphs — and explicitly "
            "not separate turning lanes, multi-junction networks, live traffic APIs, or learning "
            "controllers.",
        ),
        (
            "Practically, I used my Product Plan as a checklist with dates through the end of October.",
            "Practically, I used my Product Plan as a checklist. My first version of that plan ran to "
            "the end of October, which did not match the school deadline of 25 September, so I "
            "compressed the remaining tasks instead of quietly running late.",
        ),
        (
            "three strategies, three scenarios, measurable metrics",
            "three strategies, three scenarios, three driver behaviour modes, measurable metrics",
        ),
    ],
    "Criterion B - Applying Skills/01 Strand i - ATL for Learning Goal.docx": [
        (
            "accepting that a neat graph is not proof unless the experiment behind it is honest.",
            "accepting that a neat graph is not proof unless the experiment behind it is honest. The "
            "same thinking came back later. When I added turning movements and driver behaviour "
            "modes, I gave arrivals, turning choices, and red-light decisions their own random "
            "streams, so one seed now produces identical traffic and identical turn intentions in "
            "every behaviour mode and only the drivers' obedience changes.",
        ),
    ],
    "Criterion A - Planning/Success Criteria/Success Criteria.docx": [
        (
            "The product compares fixed-time, queue-responsive, and vehicle-actuated signal control",
            "The product compares fixed-time, queue-responsive, and vehicle-actuated signal control",
        ),
        (
            "The visual display shows the junction and vehicles, traffic-light colours, the selected "
            "strategy and scenario, queue length for each approach, and live waiting-time and "
            "throughput values.",
            "The visual display shows the junction and vehicles, traffic-light colours, the selected "
            "strategy, scenario, and driver behaviour mode, queue length for each approach, live "
            "waiting-time and throughput values, and a roof marker on each car showing whether it "
            "will turn left, go straight, or turn right.",
        ),
        (
            "select a strategy and a scenario, and identify which metric is higher or lower",
            "select a strategy, a scenario, and a driver behaviour mode, and identify which metric "
            "is higher or lower",
        ),
        (
            "The product is limited to one four-approach junction with three signal strategies, "
            "three traffic scenarios, metrics, a visual demo, and comparison graphs. Multi-junction "
            "networks, live maps, and AI controllers are excluded.",
            "The product is limited to one four-approach junction with three signal strategies, "
            "three traffic scenarios, three driver behaviour modes, left/straight/right turning "
            "movements, metrics, a visual demo, and comparison graphs. Separate turning lanes and "
            "filter arrows, multi-junction networks, live maps, AI controllers, pedestrians, and "
            "buses are excluded.",
        ),
        (
            "Vehicles arrive on an approach, join the queue, remain stopped on red, move on green, "
            "and exit the junction. In a timed test, red-light crossings should equal zero.",
            "Vehicles arrive on an approach, join the queue, remain stopped on red, move on green, "
            "and exit by the correct side of the junction for their turning movement. In a timed "
            "test, no vehicle crosses on red unless the selected driver behaviour mode permits it.",
        ),
        (
            "The product includes three scenarios with written arrival rates: Normal, Peak, and "
            "Uneven.",
            "The product includes three scenarios with written arrival rates: Normal, Peak, and "
            "Uneven. The scenario controls how many vehicles arrive; driver behaviour is a separate "
            "setting.",
        ),
        (
            "For each scenario, all three strategies are tested using the same set of random seeds "
            "(paired seeds), with repeated runs so that a single result cannot decide the comparison.",
            "For each scenario, all three strategies are tested using the same set of random seeds "
            "(paired seeds), with repeated runs so that a single result cannot decide the "
            "comparison. The same seed also produces identical turning choices in every driver "
            "behaviour mode.",
        ),
    ],
}

# file -> (anchor paragraph startswith, new paragraph text)
INSERTS = {
    "Criterion A - Planning/Research/Parent Sibling Driver Interview.docx": [
        (
            "3. Compare fixed-time vs queue-responsive strategies in the demo",
            "4. Model turning vehicles and imperfect rule-following: the driver named turning "
            "vehicles as one of the things a simplified simulation ignores, so every car is now "
            "given a left / straight / right movement, and Free-left and Real-world driver modes "
            "were added instead of assuming everybody waits for green.",
        ),
    ],
    "Criterion A - Planning/Research/Research.docx": [
        (
            "3. Compare fixed-time vs queue-responsive strategies in the demo",
            "4. Model turning vehicles and imperfect rule-following: the driver named turning "
            "vehicles as one of the things a simplified simulation ignores, so every car is now "
            "given a left / straight / right movement, and Free-left and Real-world driver modes "
            "were added instead of assuming everybody waits for green.",
        ),
    ],
}

SC_NEW_ROWS = [
    (
        "F - Function (turning movements)",
        "Each vehicle is given a turning movement when it arrives — left, straight, or right "
        "(25% / 55% / 20%) — and leaves by the matching side of the junction. Because traffic "
        "drives on the left, a right turn crosses oncoming traffic and takes longer to clear the "
        "stop line than a straight-through vehicle.",
        "A junction where every vehicle travels straight ahead does not represent the junctions I "
        "use, and the parent/sibling interview named turning vehicles as a weakness of simplified "
        "models. Since the model has one shared lane per approach, a right-turner at the front "
        "delays the vehicles behind it, which matches what queueing feels like in practice.",
        "Godot demo showing vehicles turning left and right; graph of waiting time by turning "
        "movement.",
    ),
    (
        "F - Function (driver behaviour)",
        "Three driver behaviour modes can be selected: Rule-following (no vehicle enters on red), "
        "Free-left (left turns may filter on red), and Real-world (free left turns plus some "
        "right-turners entering on red). Behaviour is separate from the traffic scenario.",
        "Free left turns are signposted at some junctions and simply taken at others, so testing "
        "only fully obedient drivers would not have been realistic. Separating behaviour from "
        "demand also answers a more useful question: whether adaptive control still reduces "
        "waiting time when drivers do not obey the signal.",
        "Behaviour comparison graph; on-screen counts of free left turns and right turns that "
        "entered on red.",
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


def insert_after(par, text):
    element = copy.deepcopy(par._p)
    par._p.addnext(element)
    new_par = Paragraph(element, par._parent)
    for run in new_par.runs[1:]:
        run.text = ""
    if new_par.runs:
        new_par.runs[0].text = text
    else:
        new_par.add_run(text)
    return new_par


def shade(cell, fill):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def add_sc_rows(doc):
    from docx.shared import Pt

    table = doc.tables[0]
    labels = [r.cells[0].text.strip() for r in table.rows]
    if SC_NEW_ROWS[0][0] in labels:
        return "already present"
    anchor = "F - Function (vehicle behaviour)"
    if anchor not in labels:
        return f"anchor row '{anchor}' not found"
    ref_tr = table.rows[labels.index(anchor)]._tr
    for spec in SC_NEW_ROWS:
        row = table.add_row()
        tr = row._tr
        table._tbl.remove(tr)
        ref_tr.addnext(tr)
        ref_tr = tr
        for i, text in enumerate(spec):
            cell = row.cells[i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(text)
            run.font.name = "Calibri"
            run.font.size = Pt(9)
            run.bold = i == 0
        shade(row.cells[0], "E8EEF4")
    return "added 2 rows"


def process_docx(rel, edits, inserts):
    path = ROOT / rel
    doc = Document(str(path))
    applied, missed = [], []
    for old, new in edits:
        if old == new:
            continue
        count = 0
        for par in all_paragraphs(doc):
            if sub_paragraph(par, old, new):
                count += 1
        (applied if count else missed).append((old[:60], count))
    for anchor_prefix, text in inserts:
        already = any(par.text.strip().startswith(text[:40]) for par in doc.paragraphs)
        if already:
            applied.append(("INSERT (already there)", 0))
            continue
        hits = [p for p in doc.paragraphs if p.text.strip().startswith(anchor_prefix)]
        if not hits:
            missed.append((f"INSERT anchor {anchor_prefix[:40]}", 0))
        for par in hits:
            insert_after(par, text)
            applied.append((f"INSERT after {anchor_prefix[:40]}", 1))
    note = ""
    if rel.endswith("Success Criteria.docx"):
        note = add_sc_rows(doc)
    try:
        doc.save(str(path))
        status = "saved"
    except PermissionError:
        alt = path.with_name(path.stem + " (updated).docx")
        doc.save(str(alt))
        status = f"LOCKED -> {alt.name}"
    print(f"\n### {rel}  [{status}] {note}")
    for text, count in applied:
        print(f"    ok  x{count}  {text}")
    for text, _ in missed:
        print(f"    MISS      {text}")


def process_xlsx():
    path = ROOT / "Criterion A - Planning/Product and Research Plan/Product and Research Plan.xlsx"
    wb = load_workbook(str(path))
    plan = wb["Product Plan"]
    research = wb["Research Plan"]

    extra = (
        " SCOPE UPDATE (10 Sept 2026): vehicles are now given left / straight / right movements, "
        "and three driver behaviour modes (Rule-following, Free-left, Real-world) were added."
    )
    if "SCOPE UPDATE (10 Sept 2026)" not in str(plan["A2"].value):
        plan["A2"] = str(plan["A2"].value) + extra
    research["B3"] = (
        str(research["B3"].value)
        .replace(
            "a visual Python traffic-junction simulation",
            "a traffic-junction simulation (Python model plus Godot 4 visual demo)",
        )
        .replace(
            "across normal, peak, and uneven traffic scenarios.",
            "across normal, peak, and uneven traffic scenarios. Vehicles are given left, straight, "
            "or right movements, and three driver behaviour modes test what happens when drivers do "
            "not wait for green.",
        )
    )

    new_tasks = [
        (
            "12. (Added 10 Sept 2026) Add turning movements: left / straight / right, with longer "
            "service time for right turns",
            "Function (turning movements); Function (metrics)",
            "Core model and three controllers already working",
            datetime(2026, 9, 10),
            datetime(2026, 9, 12),
            datetime(2026, 9, 10),
        ),
        (
            "13. (Added 10 Sept 2026) Add three driver behaviour modes: Rule-following / Free-left "
            "/ Real-world",
            "Function (driver behaviour); Safety",
            "Turning movements implemented; separate random streams per decision",
            datetime(2026, 9, 10),
            datetime(2026, 9, 12),
            datetime(2026, 9, 10),
        ),
    ]
    existing = {str(plan.cell(r, 1).value) for r in range(1, plan.max_row + 1)}
    target_row = 24
    for task in new_tasks:
        if any(str(task[0])[:20] in cell for cell in existing if cell):
            continue
        for col, value in enumerate(task, start=1):
            cell = plan.cell(target_row, col)
            template = plan.cell(22, col)
            cell.value = value
            cell._style = copy.copy(template._style)
        target_row += 1

    try:
        wb.save(str(path))
        print("\n### Product and Research Plan.xlsx  [saved]")
    except PermissionError:
        alt = path.with_name(path.stem + " (updated).xlsx")
        wb.save(str(alt))
        print(f"\n### Product and Research Plan.xlsx  [LOCKED -> {alt.name}]")


def main():
    for rel in EDITS:
        process_docx(rel, EDITS.get(rel, []), INSERTS.get(rel, []))
    for rel in INSERTS:
        if rel not in EDITS:
            process_docx(rel, [], INSERTS[rel])
    process_xlsx()


if __name__ == "__main__":
    main()
