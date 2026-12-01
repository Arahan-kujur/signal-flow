"""Add turning-movement + driver-behaviour prompts to the fill-in Success Criteria.

Rules:
  * Never touch a cell Arahan has already written in (append a short extra note instead).
  * Only replace cells that still contain nothing but the original WRITE prompt.
"""

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

SC = Path(
    r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
    r"\ARAHAN KUJUR_Personal Project\Criterion A - Planning\Success Criteria"
    r"\Success Criteria - FILL IN.docx"
)

PROMPT_COLOUR = RGBColor(0x99, 0x33, 0x00)
NOTE_COLOUR = RGBColor(0x00, 0x55, 0x99)

PG = (
    "Product goal: To develop a traffic-junction simulation inspired by traffic congestion in "
    "the Varthur / east Bengaluru area, using a Python model for experiments and graphs and a "
    "Godot 4 visual demo, comparing fixed-time, queue-responsive, and vehicle-actuated control "
    "across Normal, Peak, and Uneven scenarios, with left/straight/right turning traffic and "
    "three driver behaviour modes (Rule-following, Free-left, Real-world)."
)

EXTRA_PERSONAL = [
    "At first every car went straight on, which is not how any junction near me works, so I added left and right turns.",
    "Because India drives on the left, a right turn has to cross oncoming traffic, so I made right turns take longer.",
    "I added a Real-world driver mode after realising people take free lefts and jump reds here.",
    "Rule-breaking made my average waiting time look better, which I had to explain rather than celebrate.",
]

# Cells that are still pure prompts get replaced with an updated prompt.
REPLACEMENTS = {
    (5, 1): (
        "WRITE: The exact limits — one four-approach junction, three strategies, three scenarios, "
        "three driver behaviour modes, left/straight/right turns, metrics, visual demo, graphs. "
        "Then list what you deliberately excluded (separate turn lanes and filter arrows, "
        "multi-junction networks, live maps, AI controllers, pedestrians and buses)."
    ),
    (5, 2): (
        "WRITE YOUR REASON: Say honestly that you had limited weeks and had to cut ideas so you "
        "could finish something complete instead of half-building something huge. Turns were worth "
        "adding because every real junction has them; separate turn lanes were not, because that "
        "would have meant redesigning the signal phases and all three strategies."
    ),
    (6, 1): (
        "WRITE: No personal data is collected, and the README must include a limitations note "
        "saying this is a simplified school model, not advice for real traffic control. Add that a "
        "lower waiting time in the rule-breaking mode is not a recommendation, because the model "
        "cannot see the danger of driving through a red light."
    ),
    (6, 2): (
        "WRITE YOUR REASON: Mention that both your interviews (the expert and the parent driver) "
        "pushed you not to overclaim — a student sim cannot decide real Bengaluru signals. Your "
        "parent specifically listed turning vehicles and pedestrians as things a simple model "
        "misses, so say which of those you added and which you still leave out."
    ),
    (8, 1): (
        "WRITE: Cars must arrive, join a queue, wait on red, move on green, and leave by the "
        "correct side of the junction depending on whether they turn left, go straight, or turn "
        "right. In a timed test, no car may cross on red unless the driver behaviour mode allows it."
    ),
    (8, 3): (
        "WRITE: Evidence — screenshot or short clip showing a queue building on red and clearing "
        "on green, and a car visibly turning instead of only going straight; note confirming there "
        "were no unexplained red-light crossings."
    ),
    (10, 1): (
        "WRITE: Three scenarios with written arrival rates — Normal, Peak (clearly busier), Uneven "
        "(one road much heavier than the others). Say that the scenario only controls how many cars "
        "arrive, and that driver behaviour is a separate setting."
    ),
    (10, 3): (
        "WRITE: Evidence — the arrival-rate table and a screenshot of the three scenarios "
        "selectable in the demo."
    ),
    (11, 1): (
        "WRITE: Every experiment records average waiting time (seconds), average queue length, and "
        "throughput, plus waiting time separately for left, straight and right turns, and these get "
        "saved and turned into labelled graphs."
    ),
    (11, 2): (
        "WRITE YOUR REASON: Explain that without numbers, saying one strategy is better is just an "
        "opinion. Mention why these metrics (waiting and queues are what drivers feel; throughput "
        "shows how much cleared) and why you split waiting time by turn — you suspected right-turners "
        "were being punished and wanted to prove it instead of guessing."
    ),
    (11, 3): (
        "WRITE: Evidence — the results file and the labelled graphs (waiting time, queue length, "
        "throughput, behaviour comparison, and waiting time by turning movement)."
    ),
    (12, 1): (
        "WRITE: For each scenario, all three strategies run on the same random seeds, repeated "
        "enough times that one lucky run cannot decide the result. Add that the same seed also "
        "gives the same turning choices in every behaviour mode, so only obedience changes."
    ),
    (12, 2): (
        "WRITE YOUR REASON: Credit the expert interview — if the traffic pattern is different every "
        "run, you are comparing luck instead of strategies. This was a turning point in your "
        "learning. Say that you applied the same rule again when you added behaviour modes."
    ),
}

# Notes appended under work Arahan has already written (his own text is untouched).
APPEND_NOTES = {
    (1, 1): (
        "ALSO ADD (new features): the screen now also shows the driver behaviour mode, and each car "
        "carries a roof marker showing whether it is turning left, going straight, or turning right "
        "(green / blue / orange). Add these to your list and mention the colour key on screen."
    ),
    (1, 2): (
        "ALSO ADD: one sentence on why the turn markers matter — without them a viewer cannot tell "
        "why one queue is moving slower than another."
    ),
    (3, 1): (
        "ALSO ADD: the user must also be able to switch the driver behaviour mode (one key press) "
        "and see the waiting time change, without editing any code."
    ),
}

NEW_ROWS = [
    (
        "F - Function (turning movements)",
        "WRITE: Every car is given a movement when it arrives — left, straight or right — and it "
        "must leave by the correct side of the junction. State the split you used (25% left, 55% "
        "straight, 20% right) and that a right turn takes longer to clear the stop line than a "
        "straight-through car.",
        "WRITE YOUR REASON: Say why you refused to leave turns out. Use your own knowledge: India "
        "drives on the left, so a right turn has to cut across oncoming traffic while a left turn "
        "does not. Mention that your parent listed turning vehicles as a weakness of simple models, "
        "and that because there are no separate turn lanes, one right-turner at the front holds up "
        "the whole queue — which is exactly what it feels like in real life.",
        "WRITE: Evidence — a screenshot or clip of cars turning left and right in the Godot demo, "
        "and the graph showing right turns wait longest under all three strategies.",
    ),
    (
        "F - Function (driver behaviour)",
        "WRITE: Three selectable driver behaviour modes — Rule-following (nobody moves on red), "
        "Free-left (left turns filter on red), and Real-world (free lefts plus some right-turners "
        "jumping the red). State that this is a separate setting from the traffic scenario.",
        "WRITE YOUR REASON: This is your own observation, so write it as such — at some junctions "
        "here the free left is signposted and at others people simply go, so testing only perfectly "
        "obedient drivers would have been unrealistic. Say what you wanted to find out: whether "
        "adaptive signals still help when drivers do not follow the rules.",
        "WRITE: Evidence — the behaviour comparison graph, and the HUD counts of free lefts and "
        "right turns that entered on red.",
    ),
]

INSERT_AFTER_LABEL = "F - Function (vehicle behaviour)"


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def style_run(run, size=9, bold=False, italic=False, colour=None):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if colour is not None:
        run.font.color.rgb = colour
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")


def set_cell(cell, text, **kw):
    cell.text = ""
    style_run(cell.paragraphs[0].add_run(text), **kw)


def filled_paragraphs(cell):
    return [p for p in cell.paragraphs if p.text.strip()]


def is_untouched_prompt(cell):
    paras = filled_paragraphs(cell)
    return len(paras) == 1 and paras[0].text.strip().startswith("WRITE")


def append_note(cell, text):
    if "ALSO ADD" in cell.text:
        return False
    cell.add_paragraph()
    p = cell.add_paragraph()
    style_run(p.add_run(text), size=9, italic=True, colour=NOTE_COLOUR)
    return True


def main() -> None:
    doc = Document(str(SC))
    table = doc.tables[0]
    report = {"replaced": [], "skipped_because_written": [], "notes_added": [], "new_rows": []}

    # 1) refresh the product goal line
    for p in doc.paragraphs:
        if p.text.strip().startswith("Product goal:"):
            for run in p.runs[1:]:
                run.text = ""
            if p.runs:
                p.runs[0].text = PG
            break

    # 2) extra personal details, appended to the existing bullet list
    anchor = None
    for p in doc.paragraphs:
        if p.text.strip().startswith("Cars first jumped/teleported"):
            anchor = p
            break
    if anchor is not None and "right turn has to cross oncoming" not in "\n".join(
        x.text for x in doc.paragraphs
    ):
        for line in reversed(EXTRA_PERSONAL):
            new_p = anchor.insert_paragraph_before(line, style="List Bullet")
            for run in new_p.runs:
                style_run(run, size=10)
            # keep the added bullets after the anchor, not before it
            anchor._p.addnext(new_p._p)

    # 3) update prompts / append notes
    for (ri, ci), text in REPLACEMENTS.items():
        cell = table.rows[ri].cells[ci]
        if is_untouched_prompt(cell):
            set_cell(cell, text, size=9, italic=True, colour=PROMPT_COLOUR)
            report["replaced"].append(f"[{ri},{ci}]")
        else:
            report["skipped_because_written"].append(f"[{ri},{ci}]")

    for (ri, ci), text in APPEND_NOTES.items():
        if append_note(table.rows[ri].cells[ci], text):
            report["notes_added"].append(f"[{ri},{ci}]")

    # 4) insert the two new function rows straight after "vehicle behaviour"
    labels = [r.cells[0].text.strip() for r in table.rows]
    if NEW_ROWS[0][0] not in labels:
        ref_tr = table.rows[labels.index(INSERT_AFTER_LABEL)]._tr
        for spec in NEW_ROWS:
            row = table.add_row()
            tr = row._tr
            table._tbl.remove(tr)
            ref_tr.addnext(tr)
            ref_tr = tr
            cells = row.cells
            set_cell(cells[0], spec[0], size=9, bold=True)
            shade(cells[0], "E8EEF4")
            for i in (1, 2, 3):
                set_cell(cells[i], spec[i], size=9, italic=True, colour=PROMPT_COLOUR)
            report["new_rows"].append(spec[0])

    try:
        doc.save(str(SC))
        print(f"Saved {SC.name}")
    except PermissionError:
        alt = SC.with_name("Success Criteria - FILL IN (updated).docx")
        doc.save(str(alt))
        print(f"LOCKED — saved {alt.name} instead")

    for key, value in report.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
