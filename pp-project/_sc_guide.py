"""Rebuild Success Criteria.docx as a fill-in guide (prompts, not finished text)."""
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SC = Path(
    r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
    r"\ARAHAN KUJUR_Personal Project\Criterion A - Planning\Success Criteria\Success Criteria.docx"
)
FLAT = Path(r"C:\Users\Noah\Projects\pp\PDFS\Success Criteria.docx")

LG = (
    "To learn how to design, program, and test a discrete-time simulation in Python, "
    "including how entities, state updates, random arrivals, rule-based decisions, and "
    "performance metrics are used to model and evaluate a system."
)
PG = (
    "To develop a traffic-junction simulation inspired by traffic congestion in the "
    "Varthur / east Bengaluru area, using a Python model for experiments and graphs and a "
    "Godot 4 visual demo, comparing fixed-time, queue-responsive, and vehicle-actuated control "
    "across Normal, Peak, and Uneven scenarios."
)

# category, WHAT TO WRITE (criterion), WHAT TO WRITE (justification), WHAT TO WRITE (check)
ROWS = [
    (
        "A - Aesthetics",
        "WRITE: List everything that must be visible on screen at the same time (junction + cars, red/amber/green lights, strategy name, scenario name, queue length per road, waiting time / throughput). Then say what a weak version looks like vs a good version.",
        "WRITE YOUR REASON: Why did you decide the screen needs all that? Mention that your supervisor/classmates should follow it without you talking over it. You can admit you are not a designer, so you chose clear labels over fancy graphics.",
        "WRITE: What evidence proves it? (e.g. screenshot of the running demo with those labels; asking a few classmates if they could read it.)",
    ),
    (
        "C - Cost",
        "WRITE: State that the product uses only free software (Python, Godot, Matplotlib) and that your paid-software cost is Rs 0.",
        "WRITE YOUR REASON: Why free tools? You are a student, no budget, and the school should be able to run it without buying anything.",
        "WRITE: Evidence — tools list in your README; anyone can download and run it for free.",
    ),
    (
        "C - Customer",
        "WRITE: Who is it for (supervisor, classmates, non-programmers) and what they must be able to do: open it, pick a strategy, pick a scenario, and say which metric looks better — without reading your code.",
        "WRITE YOUR REASON: Why does this matter? If only you can operate it, it fails as a product other people can judge. Link it to your product goal being a demo, not just code.",
        "WRITE: Evidence — notes from testing with about 3 people (did they manage it, roughly how long did it take, what confused them).",
    ),
    (
        "E - Environment",
        "WRITE: It must run offline on your Windows laptop by following your README steps. No live traffic website, no online login.",
        "WRITE YOUR REASON: Live traffic data is outside your scope, and school/home internet is not something you want the demo to depend on.",
        "WRITE: Evidence — README install/run steps and a note or screenshot showing it ran successfully.",
    ),
    (
        "S - Size",
        "WRITE: The exact limits — one four-approach junction, three strategies, three scenarios, metrics, visual demo, graphs. Then list what you deliberately excluded (multi-junction networks, live maps, AI controllers).",
        "WRITE YOUR REASON: Say honestly that you had limited weeks and had to cut ideas so you could finish something complete instead of half-building something huge.",
        "WRITE: Evidence — a feature checklist showing what is in and what is out.",
    ),
    (
        "S - Safety",
        "WRITE: No personal data is collected, and the README must include a limitations note saying this is a simplified school model, not advice for real traffic control.",
        "WRITE YOUR REASON: Mention that both your interviews (the expert and the parent driver) pushed you not to overclaim — a student sim cannot decide real Bengaluru signals.",
        "WRITE: Evidence — the limitations paragraph in the README; no name/login fields anywhere in the program.",
    ),
    (
        "F - Function (core simulation)",
        "WRITE: Time moves in 1-second steps, and each step always runs in the same order: arrivals, then signal update, then vehicle movement, then metrics.",
        "WRITE YOUR REASON: Explain what you learned — if the order changes, results shift and older runs stop being comparable. This links straight to your learning goal.",
        "WRITE: Evidence — your tick-order note or diagram, plus a full run that completes without crashing.",
    ),
    (
        "F - Function (vehicle behaviour)",
        "WRITE: Cars must arrive, join a queue, wait on red, move on green, and leave. In a timed test, red-light crossings must be zero.",
        "WRITE YOUR REASON: Without this, it is not a traffic-signal model at all — it is just shapes moving. This is the minimum for the product to mean anything.",
        "WRITE: Evidence — screenshot or short clip showing a queue building on red and clearing on green; note confirming zero red crossings.",
    ),
    (
        "F - Function (three strategies)",
        "WRITE: The three selectable controllers (fixed-time, queue-responsive with min/max green, vehicle-actuated gap-based) and that minimum green is a shared rule inside them, not a fourth strategy.",
        "WRITE YOUR REASON: Be honest that you first treated minimum green as its own strategy and corrected it after feedback and research. Say why fixed vs adaptive is the comparison you actually care about.",
        "WRITE: Evidence — screenshot showing the three options; a short demo of each running.",
    ),
    (
        "F - Function (scenarios)",
        "WRITE: Three scenarios with written arrival rates — Normal, Peak (clearly busier), Uneven (one road much heavier than the others).",
        "WRITE YOUR REASON: Use your own experience and the parent interview — traffic near Varthur at peak does not build up equally on every side, so Uneven had to exist as a separate scenario.",
        "WRITE: Evidence — the arrival-rate table and a screenshot of the three scenarios selectable in the demo.",
    ),
    (
        "F - Function (metrics)",
        "WRITE: Every experiment records average waiting time (seconds), average queue length, and throughput, and these get saved and turned into labelled graphs.",
        "WRITE YOUR REASON: Explain that without numbers, saying one strategy is better is just an opinion. Mention why these three metrics (waiting and queues are what drivers feel; throughput shows how much cleared).",
        "WRITE: Evidence — the results file and three labelled graphs.",
    ),
    (
        "F - Function (fair comparison)",
        "WRITE: For each scenario, all three strategies run on the same random seeds, repeated enough times that one lucky run cannot decide the result.",
        "WRITE YOUR REASON: Credit the expert interview — if the traffic pattern is different every run, you are comparing luck instead of strategies. This was a turning point in your learning.",
        "WRITE: Evidence — seed list and a results table showing the same seeds used across strategies.",
    ),
    (
        "M - Materials",
        "WRITE: Python for experiments and testing, Godot for the visual demo, Matplotlib for graphs.",
        "WRITE YOUR REASON: Tell the real story — your first plan used Ursina but it opened as a white screen on your laptop, so you moved the visual layer to Godot and kept Python for experiments.",
        "WRITE: Evidence — README tools list, one Godot screenshot, three graph images.",
    ),
    (
        "Time / Quality",
        "WRITE: Product finished by the school deadline of 25 September 2026, with a few crash-free demo runs and properly labelled graphs.",
        "WRITE YOUR REASON: Say that your earlier plan ran into October, which did not match the school timeline, so you compressed the tasks to finish by 25 September.",
        "WRITE: Evidence — updated Product Plan dates, demo notes, and the labelled graphs.",
    ),
]

STARTERS = [
    "My simulation must…",
    "When it is finished, the user should be able to…",
    "I will not include… because…",
    "I chose this because…",
    "While researching / interviewing…, I realised…",
    "At first I planned…, but after… I changed it to…",
    "Since I only have until 25 September, I decided…",
]

PERSONAL = [
    "Ursina opened as a white screen on my laptop, so I switched the visual demo to Godot.",
    "My parent said one road can be jammed while another is almost empty near Varthur at peak.",
    "Expert 1 told me every strategy has to face the same arrival sequence.",
    "I originally treated minimum green as a third strategy and had to correct that.",
    "I cut features (multi-junction, live maps, AI) to finish before 25 September.",
    "Cars first jumped/teleported in Godot, so I slowed the pacing to make it readable.",
]


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell(cell, text, bold=False, white=False, size=9, italic=False, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if white:
        run.font.color.rgb = RGBColor(255, 255, 255)
    elif color:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")


def para(doc, text, size=11, bold=False, italic=False, color=None, space=8):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(space)
    return p


def build():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.4)
        s.bottom_margin = Cm(1.4)
        s.left_margin = Cm(1.4)
        s.right_margin = Cm(1.4)

    para(doc, "Product Success Criteria — MY FILL-IN VERSION", size=16, bold=True,
         color=RGBColor(0x1A, 0x3A, 0x5C))
    para(doc,
         "Every cell below tells me WHAT to write. I replace the prompt text with my own sentences, "
         "in my own words, then delete this instruction box.",
         size=10, italic=True, color=RGBColor(0x99, 0x33, 0x00))

    para(doc, f"Learning goal: {LG}")
    para(doc, f"Product goal: {PG}")

    para(doc, "How to write it so it sounds like me (not AI):", size=12, bold=True,
         color=RGBColor(0x1A, 0x3A, 0x5C))
    for s in [
        "Write in first person — I decided, I chose, I changed.",
        "Give a reason a student would give (time limits, my laptop, my commute, my interviews).",
        "Mention at least one thing that went wrong or that I changed my mind about.",
        "Keep sentences uneven in length; do not make every row the same shape.",
        "Link back to my learning goal (learning Python simulation) or my interest (Bengaluru traffic).",
    ]:
        p = doc.add_paragraph(s, style="List Bullet")
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)

    para(doc, "Sentence starters I can use:", size=12, bold=True, color=RGBColor(0x1A, 0x3A, 0x5C))
    for s in STARTERS:
        p = doc.add_paragraph(s, style="List Bullet")
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.italic = True

    para(doc, "Personal details to work in (AI cannot know these):", size=12, bold=True,
         color=RGBColor(0x1A, 0x3A, 0x5C))
    for s in PERSONAL:
        p = doc.add_paragraph(s, style="List Bullet")
        for r in p.runs:
            r.font.name = "Calibri"
            r.font.size = Pt(10)

    doc.add_page_break()
    para(doc, "Success criteria table — replace each prompt with my own writing", size=13,
         bold=True, color=RGBColor(0x1A, 0x3A, 0x5C))

    table = doc.add_table(rows=1 + len(ROWS), cols=4)
    table.style = "Table Grid"
    headers = ["ACCESS FM", "Success Criteria", "Justification", "How I will check it"]
    for i, h in enumerate(headers):
        set_cell(table.rows[0].cells[i], h, bold=True, white=True, size=10)
        shade(table.rows[0].cells[i], "1A3A5C")

    for ri, row in enumerate(ROWS):
        for ci, val in enumerate(row):
            if ci == 0:
                set_cell(table.rows[ri + 1].cells[ci], val, size=9, bold=True)
                shade(table.rows[ri + 1].cells[ci], "E8EEF4")
            else:
                set_cell(table.rows[ri + 1].cells[ci], val, size=9, italic=True,
                         color=RGBColor(0x99, 0x33, 0x00))

    doc.add_paragraph()
    para(doc,
         "Checklist before I submit: every prompt replaced with my own words; no orange italic text left; "
         "deadline says 25 September 2026; at least three rows mention something I changed or got wrong.",
         size=10, italic=True, color=RGBColor(0x55, 0x55, 0x55))

    try:
        doc.save(str(SC))
        print("Wrote", SC.name)
    except PermissionError:
        alt = SC.with_name("Success Criteria - FILL IN.docx")
        doc.save(str(alt))
        print("LOCKED — wrote", alt.name)
    FLAT.parent.mkdir(exist_ok=True)
    doc.save(str(FLAT))
    print("Copy in PDFS")


if __name__ == "__main__":
    build()
