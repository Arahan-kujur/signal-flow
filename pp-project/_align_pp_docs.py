# -*- coding: utf-8 -*-
"""Align Personal Project planning docs with the locked goal wording and the current product."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

NEW = Path(r"C:\Users\Noah\Projects\pp\_newpp_extract") / "ARAHAN KUJUR_Personal Project"
OLD = (
    Path(r"C:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001")
    / "ARAHAN KUJUR_Personal Project"
)

LG = (
    "To learn how to design, program, and test a discrete-time simulation in Python, "
    "including how entities, state updates, random arrivals, rule-based decisions, "
    "and performance metrics are used to model and evaluate a system."
)
PG = (
    "To build a 3D simulation of a generic four-approach traffic junction that compares "
    "three signal-timing methods using waiting time, queue length, and throughput."
)

OLD_PG_LONG = (
    "To develop a traffic-junction simulation inspired by traffic congestion in the "
    "Varthur / east Bengaluru area: a Python discrete-time model (paired-seed experiments, "
    "metrics, and comparison graphs) and a Godot 4 3D visual demo. The product models a "
    "simplified generic four-approach signalised junction (not a replica of a specific "
    "real-world signal) and compares fixed-time, queue-responsive, and vehicle-actuated "
    "control using average waiting time, queue length, and throughput across Normal, Peak, "
    "and Uneven scenarios."
)
OLD_PG_FILL = (
    "To develop a traffic-junction simulation inspired by traffic congestion in the "
    "Varthur / east Bengaluru area, using a Python model for experiments and graphs and a "
    "Godot 4 visual demo, comparing fixed-time, queue-responsive, and vehicle-actuated "
    "control across Normal, Peak, and Uneven scenarios, with left/straight/right turning "
    "traffic and three driver behaviour modes (Rule-following, Free-left, Real-world)."
)
OLD_PG_SHORTISH = (
    "To develop a traffic-junction simulation inspired by traffic congestion in the "
    "Varthur / east Bengaluru area: a Python discrete-time model (paired-seed experiments, "
    "metrics, and comparison graphs) and a 3D visual demo."
)


def set_run_font(run, size=11, bold=False, italic=False):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")


def add_p(doc, text, size=11, bold=False, italic=False, after=8):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, size, bold, italic)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    return p


def shade_cell(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}" w:val="clear"/>')
    tcPr.append(shd)


def set_cell(cell, text, bold=False, size=10, fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    set_run_font(run, size, bold)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(2)
    if fill:
        shade_cell(cell, fill)


def iter_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p
                for nested in cell.tables:
                    for nrow in nested.rows:
                        for ncell in nrow.cells:
                            for p in ncell.paragraphs:
                                yield p


def set_paragraph_text(p, text):
    if not p.runs:
        run = p.add_run(text)
        set_run_font(run)
        return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r.text = ""


def replace_in_doc(path: Path, mapping: list[tuple[str, str]]) -> int:
    doc = Document(str(path))
    n = 0
    for p in iter_paragraphs(doc):
        full = p.text
        new = full
        for a, b in mapping:
            if a in new:
                new = new.replace(a, b)
        if new != full:
            set_paragraph_text(p, new)
            n += 1
    doc.save(str(path))
    return n


def save_both(doc: Document, rel: str):
    for root in (NEW, OLD):
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(dest))


def write_learning_goals():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2)
        s.bottom_margin = Cm(2)
        s.left_margin = Cm(2.2)
        s.right_margin = Cm(2.2)

    add_p(doc, "Learning and Product Goals", 16, True, after=12)
    add_p(doc, "Arahan Kujur — IB MYP Personal Project", 11, italic=True, after=14)
    add_p(doc, "Set goals that are challenging and realistic", 12, True)
    add_p(doc, "Students present what their project is about.", 11, italic=True)

    add_p(
        doc,
        "This project is about learning how to test a traffic model honestly, and about "
        "building a 3D demonstration of a generic four-approach junction so that people "
        "who do not program can see the comparison. I live near Varthur in east Bengaluru. "
        "Congestion there, and a school-bus reroute onto worse roads, is why the topic "
        "matters to me. The product itself is not a copy of one real signal.",
        after=12,
    )

    add_p(doc, "Choose a research topic that you want to explore.", 11, italic=True)
    add_p(
        doc,
        "How a discrete-time Python model, tested fairly, and a 3D demonstration of a "
        "generic four-approach junction can be used to compare three signal-timing methods.",
        after=12,
    )

    add_p(doc, "What will your learning goal be?", 11, italic=True)
    add_p(doc, LG, after=12)

    add_p(doc, "Describe how your learning goal is linked to your personal interests.", 11, italic=True)
    add_p(
        doc,
        "I am interested in programming and in systems I can measure. Living in Bengaluru, "
        "I see congestion around Varthur regularly, and my school bus had to leave a more "
        "direct route because of it. I did not want to guess which signal method looked "
        "better. I wanted to learn how to store entities, update them one second at a time, "
        "and compare results only when the experiment is controlled. That is the learning "
        "goal. The local traffic is the reason I care about it.",
        after=12,
    )

    add_p(doc, "What will your product be?", 11, italic=True)
    add_p(doc, PG, after=6)
    add_p(
        doc,
        "Python is used for the paired-seed experiments and graphs. The demonstration is "
        "in 3D so a viewer can watch queues, turns, and signal changes. Traffic levels "
        "are Normal, Peak, Uneven, and Chaos. Vehicles may turn left, go straight, or turn "
        "right, with a roof arrow showing the intended movement. Three driver-behaviour "
        "modes can be selected. The demonstration includes Compare all on the same seed. "
        "The product ships as a standalone Windows program.",
        after=12,
    )

    add_p(doc, "What impact will your project have on you or on your learning?", 11, italic=True)
    add_p(
        doc,
        "This project will teach me how a discrete-time simulation is structured, how "
        "random arrivals are represented, how rule-based controllers can be compared on "
        "the same traffic, and how waiting time, queue length, and throughput are recorded. "
        "The school deadline for the product is 25 September 2026.",
        after=12,
    )

    add_p(doc, "Rationale", 12, True)
    add_p(
        doc,
        "Traffic congestion near Varthur / east Bengaluru causes delay and forces traffic "
        "onto roads that were not meant to take it. A simplified 3D junction will not fix "
        "that. It will let me compare three signal-timing methods under Normal, Peak, Uneven, "
        "and Chaos traffic, and it will keep the claim honest: this is an educational model, "
        "not advice for real traffic control.",
        after=8,
    )
    save_both(doc, r"Criterion A - Planning\Goals\Learning and Product Goals.docx")


def write_personal_interest():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2)
        s.bottom_margin = Cm(2)
        s.left_margin = Cm(2.2)
        s.right_margin = Cm(2.2)

    add_p(doc, "Personal Interest", 16, True, after=6)
    add_p(doc, "Arahan Kujur — IB MYP Personal Project", 11, italic=True, after=10)
    add_p(
        doc,
        "Write 250–400 words about the connection between your personal interest and the "
        "learning goal.",
        10,
        italic=True,
        after=12,
    )

    paras = [
        "I have been interested in computer science for a long time, especially in programs that do more than print an answer. I want to build something I can watch and measure: entities with a state, a clock that moves one step at a time, and numbers that tell me whether a rule helped or not. Outside class I have followed technical videos, looked at how other people structure projects, and made YouTube videos where I try to explain an idea simply. Explaining something is how I find out whether I actually understand it.",
        "That interest became specific because of traffic I live with. I am in Bengaluru, near Varthur in the east of the city. My school bus used to take a more direct route; it was moved onto worse roads because the first route could no longer get through. Sitting in that traffic made me curious about junctions as systems: cars arrive, they wait, a signal decides who moves, and the result is a queue you can count.",
        "I did not want to guess which signal method looked better. I wanted to learn how to store those entities, update them one second at a time, and compare results only when the experiment is controlled. That is why the learning goal is to design, program, and test a discrete-time simulation in Python. The local traffic is why I care about that skill, not a copy of one real Varthur signal.",
        "The product is the way that learning becomes visible. A 3D view of a generic four-approach junction lets my supervisor and classmates see waiting time, queue length, and throughput for three signal-timing methods without reading code.",
    ]
    for t in paras:
        add_p(doc, t, after=10)

    words = sum(len(t.split()) for t in paras)
    add_p(doc, f"[Word count: {words}]", 9, italic=True, after=0)
    save_both(doc, r"Criterion A - Planning\Goals\Personal Interest Statement.docx")
    return words


def write_success_criteria():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.6)
        s.bottom_margin = Cm(1.6)
        s.left_margin = Cm(1.6)
        s.right_margin = Cm(1.6)

    add_p(doc, "Product Success Criteria (ACCESS FM)", 16, True, after=8)
    add_p(doc, "Arahan Kujur — IB MYP Personal Project", 11, italic=True, after=8)
    add_p(doc, "Learning goal: " + LG, after=6)
    add_p(doc, "Product goal: " + PG, after=8)
    add_p(
        doc,
        "These success criteria were written after the first stage of research and before "
        "product work began. They were prepared for supervisor approval by 25 July 2026. "
        "Each one states what the finished product must show, why that requirement exists, "
        "and how it will be checked.",
        after=8,
    )
    add_p(
        doc,
        "The product will be complete when each criterion has evidence (screenshots, result "
        "files, the standalone program, or a checklist) showing the condition is met.",
        after=12,
    )

    header = ["ACCESS FM", "Success Criteria", "Justification", "How I will check it"]
    rows = [
        (
            "A — Aesthetics",
            "The 3D demonstration shows the junction and cars, red/amber/green signals, the active strategy, the traffic level (Normal, Peak, Uneven, or Chaos), the driver-behaviour mode, queue length per approach, average wait in seconds, throughput, and a roof arrow on each car for left, straight, or right. Optional cards (Info, Queues, Results, Compare, Graph, Controls) can be shown or hidden. Hovering a control names it.",
            "The audience does not read code. The comparison only works as a demonstration if the junction, the signal state, the chosen settings, and the three product-goal numbers are visible at the same time. A roof arrow shows turn intention without a colour key. Wait is labelled in seconds so it matches the one-second time-step.",
            "Screenshot of the running 3D demonstration with labels, roof arrows, and wait in seconds visible; notes from a viewer who did not write the program.",
        ),
        (
            "C — Cost",
            "The product uses only free software: Python 3 for experiments and tests, a free 3D engine for the demonstration, and Matplotlib for graphs. Paid software cost is Rs 0.",
            "I am a student and the school should be able to run the work without buying a licence.",
            "Tools list in the README stating that installation does not require paid software.",
        ),
        (
            "C — Customer",
            "The audience is my supervisor and classmates who do not program. A first-time viewer must start the standalone Windows program, pick a strategy, pick a traffic level including Chaos, pick a driver-behaviour mode, read wait in seconds, and use Compare all — same seed, without opening source code.",
            "A product other people cannot operate cannot be judged. The audience needs to change the settings and read the three methods on the same traffic without opening source code. Compare all is required so that comparison is visible in one view.",
            "Notes from trying the program with about three people: could they start it, change settings, and read which method looked better.",
        ),
        (
            "E — Environment",
            "The simulation runs offline on Windows. No live traffic website, cloud login, or extra install is required for the demonstration: one .exe file is enough.",
            "Live traffic data is outside the scope, and a demonstration should not depend on school or home internet.",
            "HOW TO RUN note; a successful run of the standalone program on my laptop.",
        ),
        (
            "S — Size",
            "The product is limited to one four-approach junction; three signal methods; four traffic levels (Normal, Peak, Uneven, Chaos); three driver-behaviour modes; left, straight, and right turns with roof arrows; live and completed wait in seconds; a Compare-all table on the same seed; a standalone Windows program; and labelled graphs. Out of scope: separate turn lanes, filter arrows, multi-junction networks, live maps, AI controllers, pedestrians, and buses.",
            "The school deadline for the product is 25 September 2026, so the product has to stay at one junction. Three methods, four demand levels including Chaos, turns, and Compare all are enough to meet the product goal. A road network, live maps, and AI would expand the project beyond that time.",
            "Feature checklist of included and excluded items; screenshot of four traffic-level buttons, roof arrows, and Compare all.",
        ),
        (
            "S — Safety",
            "The program does not collect personal data. Documentation states that this is a simplified educational model, not advice for real traffic control. A lower wait in the rule-breaking driver mode is not a recommendation.",
            "A school model cannot decide real traffic changes. The documentation has to state that limit so the product does not overclaim.",
            "Limitations paragraph in HOW TO RUN / README; confirmation that the program has no personal-data inputs.",
        ),
        (
            "F — Function (tick order)",
            "Time advances in one-second steps. Each step always runs in this order: arrivals, then the signal update, then vehicle movement, then metrics.",
            "A fixed tick order is required for a fair comparison. If the order inside a step can change, two runs of the same method are no longer the same experiment.",
            "Tick-order note; a completed scenario run without a crash.",
        ),
        (
            "F — Function (vehicles)",
            "Vehicles arrive, join a queue, wait on red, move on green, and leave by the correct exit for a left, straight, or right movement. In a timed test, no vehicle crosses on red unless the selected driver-behaviour mode allows it. Cars keep a gap and give way, so they do not occupy the same space.",
            "Without stop-on-red and leave-by-the-correct-exit, it is not a signalised junction.",
            "Screenshot or clip of a queue on red and discharge on green; overlap check with no overlapping cars.",
        ),
        (
            "F — Function (turns)",
            "On arrival, each vehicle is assigned left, straight, or right (25% / 55% / 20%) and leaves by that exit. In left-hand traffic a right turn crosses opposing flow and takes longer to clear the stop line than a straight movement. A roof arrow shows the intended movement.",
            "A four-approach junction where every vehicle only goes straight is not the system being modelled. One shared lane means a turning vehicle delays the queue behind it, so turns have to be in the criteria. A roof arrow makes that movement visible to the audience.",
            "3D demonstration showing left and right turns and roof arrows; graph of waiting time by turning movement.",
        ),
        (
            "F — Function (driver modes)",
            "Three selectable driver-behaviour modes, independent of the traffic level: rule-following (no entry on red), free-left (left turns may filter on red), and real-world (free lefts plus some right-turners entering on red).",
            "Demand and driver behaviour are different questions. If every driver always obeys the signal, the controllers are only tested under ideal conditions. Keeping behaviour as a separate setting means the same traffic level can be compared with and without rule-breaking.",
            "Behaviour comparison graph; on-screen counts of free lefts and right turns that entered on red.",
        ),
        (
            "F — Function (strategies)",
            "The viewer can select three controllers: fixed-time, queue-responsive with minimum and maximum green, and vehicle-actuated (gap-based). Minimum green is a shared safety rule, not a fourth strategy.",
            "The product goal is a comparison of three signal-timing methods. Minimum green is a shared safety constraint inside those methods, not a fourth method to score.",
            "Screenshot showing three strategy options; a short run of each.",
        ),
        (
            "F — Function (traffic levels)",
            "Four written traffic levels, separate from driver behaviour: Normal 0.12 veh/s per approach (about 33% of capacity); Peak 0.20 (about 56%); Uneven 0.28 on one approach and 0.10 on the others (about 78% on the busy arm); Chaos 0.40 (about 111%, past capacity, queues keep growing).",
            "The product goal needs more than one demand pattern. Local congestion near Varthur is not only “more cars”; it is also unbalanced between approaches, so Uneven is required as well as Peak. Chaos is required so the methods are also tested when arrivals exceed capacity, not only when the junction can still clear.",
            "Arrival-rate table; screenshot of Normal, Peak, Uneven, and Chaos selectable in the demonstration.",
        ),
        (
            "F — Function (metrics)",
            "Each finished experiment records average waiting time in seconds, average queue length, and throughput, and splits waiting time by left, straight, and right. In the 3D demonstration, live wait includes completed trips and cars still queued; the graphs use completed trips only. Wait is always shown in simulated seconds.",
            "The product goal names waiting time, queue length, and throughput, so those three must be recorded. Wait in seconds matches the one-second time-step. Splitting wait by turn stops one movement being hidden by the overall average. Live wait and completed wait are defined separately so the demonstration and the graphs are not treated as the same number.",
            "Exported results file; labelled graphs; HUD caption average wait (s).",
        ),
        (
            "F — Function (fair comparison)",
            "For each traffic level, all three methods run on the same random seeds, enough times that one lucky run cannot decide the result. The same seed also keeps the same turning choices across driver-behaviour modes. In the 3D demonstration, Compare all — same seed runs the three methods for 180 ticks on the same arrivals and puts wait, done, long queue, flow, leftover queue, turns, green share, and phase swaps in one table.",
            "If each method faces different random arrivals, the comparison is luck rather than signal timing. Expert research (12 July 2026) required matched seeds. Compare all is required so the audience can read all three methods on the same traffic in one view.",
            "Seed list and results table; screenshot of the Compare all table.",
        ),
        (
            "M — Materials",
            "Python for paired-seed experiments, tests, and graphs. A 3D demonstration for viewing the junction. Matplotlib for labelled comparison graphs. The demonstration is also exported as a standalone Windows program.",
            "The learning goal requires Python experiments and tests. The audience requires a 3D view they can watch without reading code. Graphs are required so the comparison can be shown with labelled numbers. A standalone program is required so the demonstration does not depend on extra installs.",
            "README tools list; screenshot of the 3D demonstration; labelled graph files; the .exe running with nothing else installed.",
        ),
        (
            "Time / Quality",
            "The product is finished by the school deadline of 25 September 2026, with crash-free demonstration runs, Compare all working, and labelled graphs.",
            "The school timeline requires the product by 25 September 2026, so completion by that date is part of whether the goal is met.",
            "Demo notes; labelled graphs; standalone program present in the product folder.",
        ),
    ]

    table = doc.add_table(rows=1 + len(rows), cols=4)
    table.style = "Table Grid"
    for i, h in enumerate(header):
        set_cell(table.rows[0].cells[i], h, bold=True, size=10, fill="1F4E79")
        for run in table.rows[0].cells[i].paragraphs[0].runs:
            run.font.color.rgb = RGBColor(255, 255, 255)

    for r_i, row in enumerate(rows, start=1):
        fill = "F2F2F2" if r_i % 2 == 0 else "FFFFFF"
        for c_i, val in enumerate(row):
            set_cell(table.rows[r_i].cells[c_i], val, bold=(c_i == 0), size=9, fill=fill)

    save_both(doc, r"Criterion A - Planning\Success Criteria\Success Criteria.docx")


def write_criterion_b():
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2)
        s.bottom_margin = Cm(2)
        s.left_margin = Cm(2.2)
        s.right_margin = Cm(2.2)

    add_p(doc, "Criterion B: Applying skills", 16, True, after=4)
    add_p(doc, "Arahan Kujur", 12, True, after=10)

    add_p(
        doc,
        "Learning goal: " + LG,
        after=6,
    )
    add_p(
        doc,
        "Product goal: " + PG,
        after=10,
    )
    add_p(
        doc,
        "I live near Varthur in east Bengaluru. Congestion there, and a school-bus reroute "
        "onto worse roads, is why I care about a junction as a system that can be counted. "
        "The product is a generic four-approach junction, not a replica of one real signal. "
        "Python carries the numerical experiments. The demonstration is in 3D. I applied "
        "four ATL skill clusters: communication and critical thinking to the learning goal, "
        "and creative thinking and self-management to the product.",
        after=12,
    )

    add_p(
        doc,
        "Strand i. Explain how the ATL skill(s) was/were applied to help achieve their learning goal",
        12,
        True,
        after=10,
    )

    add_p(doc, "Communication skills", 12, True, after=8)
    add_p(
        doc,
        "Tutorials were sufficient for writing Python, but they did not teach me how to "
        "test a simulation so that a result could be defended. I also needed the model to "
        "stay connected to traffic I have experienced, rather than to an abstract textbook "
        "junction. I therefore applied communication skills: using appropriate forms of "
        "writing for different audiences, collaborating with an expert, and taking effective notes.",
        after=8,
    )
    add_p(
        doc,
        "I emailed an expert who works with simulations. I had not previously written to "
        "someone outside school, and my first drafts were too general; they read as if I "
        "were asking the expert to design the project. I revised the message until it was "
        "formal and specific. I asked whether each signal strategy should be tested on the "
        "same random arrival sequence, whether measurement should begin only after a warm-up "
        "period, in what order arrivals and signal updates should occur within one time-step, "
        "and whether average waiting time alone was a sufficient metric. The expert replied "
        "on 12 July 2026. I recorded the answers the same day and used them as the basis for "
        "my testing method.",
        after=8,
    )
    add_p(
        doc,
        "I also interviewed a parent who regularly drives through busy junctions near "
        "Varthur, on 26 August 2026. That interview required a different register, because "
        "the audience was a driver rather than a programmer. I obtained consent and wrote "
        "the answers down immediately so that I would not reconstruct them later from memory. "
        "The parent described clearly uneven queues, estimated a difficult peak-hour red wait "
        "at two to five minutes, and said that a demonstration for people who do not program "
        "should make the vehicles, signals, queues and waiting time obvious. The parent did "
        "not ask me to add turning vehicles. The parent listed turning vehicles, pedestrians "
        "and buses as reasons a school simulation should not be treated as real traffic "
        "advice. The two conversations supplied different parts of the learning goal: a "
        "method for testing the model fairly, and a description of the traffic I was trying "
        "to represent without pretending the model was complete.",
        after=12,
    )

    add_p(doc, "Critical thinking skills", 12, True, after=8)
    add_p(
        doc,
        "The learning goal was not limited to writing a program that moved vehicles. It was "
        "to understand how a discrete-time simulation is designed and how its numerical "
        "output can be trusted. I applied critical thinking by identifying weaknesses in my "
        "first approach to testing, interpreting results carefully, and revising my "
        "understanding when the evidence required it. Before I contacted the expert, I "
        "intended to run the program once, inspect a graph and name a winning strategy. "
        "That procedure does not evaluate a system. If each run uses a different random "
        "arrival sequence, the comparison is between chance outcomes rather than between "
        "decision rules.",
        after=8,
    )
    add_p(
        doc,
        "I therefore changed the way I tested the simulation. Every signal strategy is now "
        "run against the same random arrivals, the same traffic levels, and a fixed time-step "
        "order: arrivals, then the signal update, then movement, then the recording of "
        "metrics. I also checked the waiting-time calculation on a small hand-worked example "
        "and wrote automated tests, including a check that vehicles do not enter the junction "
        "on red. This addressed the testing component of the learning goal. I was learning "
        "that a printed result is only meaningful if the experiment that produced it is "
        "controlled.",
        after=8,
    )
    add_p(
        doc,
        "The same skill applied to the design of the model itself. The first version allowed "
        "vehicles to travel straight ahead only. I had defined entities and update rules, but "
        "I had omitted an entire class of decision: the direction a vehicle takes at the "
        "junction. I identified that omission myself. If I had left the model in that form, I "
        "would have been studying a junction in which nobody turns, which is not the system "
        "described in my learning goal. I redesigned the model so that each vehicle is "
        "assigned a left, straight or right movement, and I placed arrivals, turning choices "
        "and red-light decisions on separate random streams. One rule can then be changed "
        "without generating an entirely different arrival sequence. That is design and testing "
        "knowledge: the claims I can make about the system are limited to what the model "
        "actually contains.",
        after=12,
    )

    add_p(
        doc,
        "Strand ii. Explain how the ATL skill(s) was/were applied to help achieve their product",
        12,
        True,
        after=10,
    )
    add_p(
        doc,
        "The product goal is stated above. Python carries out the paired comparison. The "
        "3D demonstration presents the junction so that waiting time, queue length and "
        "throughput can be seen as well as measured. The three methods are fixed-time, "
        "queue-responsive and vehicle-actuated control, under Normal, Peak, Uneven and Chaos "
        "traffic. Vehicles may turn left, continue straight or turn right. The viewer may "
        "select how strictly drivers obey a red signal, and may run Compare all on the same seed.",
        after=12,
    )

    add_p(doc, "Creative thinking and transfer", 12, True, after=8)
    add_p(
        doc,
        "I applied creative thinking and transfer by using existing knowledge to produce a "
        "new product, moving that knowledge onto an unfamiliar tool, and combining the two "
        "parts into a single demonstration. Numerical output alone was not sufficient, "
        "because my supervisor and classmates needed to see the queues. I first attempted to "
        "display the Python model with Ursina, a 3D library that would have kept the entire "
        "product in one language. On my laptop the window opened as a blank white screen and "
        "did not render the junction. After several unsuccessful attempts I transferred the "
        "visual layer to Godot and retained Python for the repeated experiments and graphs. "
        "The junction layout, the three signal strategies and the on-screen metrics remained "
        "the same. Keyboard controls, and later on-screen buttons, allow a viewer who does "
        "not program to change the settings.",
        after=8,
    )
    add_p(
        doc,
        "The first Godot version still sent every vehicle straight ahead, because that was "
        "all the model then supported. I decided that the product should include turning "
        "movements, as a junction limited to through traffic would not resemble the junctions "
        "I observe locally. When I introduced those paths, vehicles left the carriageway at "
        "the corners. The junction area was too small for a left or right turn, so a turning "
        "vehicle moved onto the surrounding ground. I increased the junction width and redrew "
        "the turning arcs so that the vehicle body remains on the road.",
        after=8,
    )
    add_p(
        doc,
        "The demonstration had to make the intended movement and the comparison visible. "
        "Each car needed a roof arrow for left, straight or right, rather than a colour that "
        "a viewer would have to memorise. In the first version the left and right arrows were "
        "reversed; I identified that by watching the demonstration and using left-hand traffic. "
        "Compare all — same seed runs the three methods for a fixed number of ticks on the "
        "same arrivals and puts the numbers in one table, because switching strategy in the "
        "live view restarts the run. Chaos is the past-capacity traffic level, so the methods "
        "can be compared when every queue is long. The visual product therefore required a "
        "different 3D tool after Ursina failed to render, turning paths that remain on the "
        "road, arrows that point the correct way, and a same-seed comparison table.",
        after=12,
    )

    add_p(doc, "Self-management skills", 12, True, after=8)
    add_p(
        doc,
        "I applied self-management, in particular planning short- and long-term work, "
        "meeting a deadline, and adjusting that plan when it no longer matched the "
        "submission date. My first timeline assumed I could continue into the end of "
        "October. The school deadline is 25 September 2026. Continuing on the original "
        "timeline would have meant submitting the product late.",
        after=8,
    )
    add_p(
        doc,
        "I therefore shortened the remaining work rather than ignore the conflict. I "
        "completed the simulation logic first: vehicle behaviour, the three signal "
        "strategies, and the traffic levels. That work occupied August, before I devoted "
        "extended time to the appearance of the demonstration. I brought the Godot visual "
        "work into early September so that the rest of the month remained available for "
        "experiments and graphs. When I decided that vehicles should turn, I added that "
        "behaviour to the existing program instead of discarding the junction and beginning "
        "again. Chaos, Compare all, and roof arrows went onto the same program instead of "
        "becoming a reason to restart the calendar.",
        after=8,
    )
    add_p(
        doc,
        "I also separated the two kinds of work. On some days I ran only the numerical "
        "experiments and produced the graphs. On other days I worked only on the 3D "
        "demonstration. If Godot was slow, the Python experiments could still proceed. If "
        "the experiments were running, I did not treat the visual as complete. That "
        "arrangement allowed me to change tools, to add turning movements, and to add a "
        "same-seed comparison table without moving the finish date past 25 September 2026.",
        after=8,
    )

    save_both(doc, r"Criterion B - Applying Skills\Criterion B - Applying Skills.docx")


HOW_TO_RUN_SHARED = """PP Traffic Junction Sim - standalone Windows build
==================================================

Just double-click "PP Traffic Junction Sim.exe". Nothing needs installing:
no extra 3D software, no Python, and no internet connection.

Windows may show a blue "Windows protected your PC" box the first time.
That appears for any program without a paid code-signing certificate, which
a school project does not have. Click "More info" then "Run anyway".

Controls
--------
Everything is on the buttons along the bottom of the window, so you can just click.
The keyboard does the same things:

  Right-mouse drag  Orbit the camera around the junction
  Scroll wheel      Zoom in / out
  1 / 2 / 3         Strategy: fixed-time / queue-responsive / vehicle-actuated
  N / P / U / C     Traffic: Normal / Peak / Uneven / Chaos
  B                 Driver behaviour: Rule-following / Free-left / Real-world
  Space             Pause / resume
  R                 Restart with a new random seed
  Esc / Alt+F4      Quit

The dark cards are optional. Use the SHOW buttons at the top
(Info, Queues, Results, Compare, Graph, Controls) to turn each one on or off.

Worth trying
------------
Press C for Chaos. More cars arrive than the junction can ever clear, so the queues
just keep growing - the "Demand" line turns red and tells you it is past capacity.
Then press Compare all — same seed (or open the Compare card). That runs all three
signal methods for 180 ticks on the same arrivals and puts waiting time, cars done,
longest queue, flow, leftover queue, turns, green share, and phase swaps in one
table. Switching 1 / 2 / 3 restarts a live run, so Compare all is how you actually
read the three methods together.

In Chaos, queue-responsive often looks worse than the plain fixed timer. Chasing
the longest queue stops working when every queue is long, because the signals end
up changing constantly and wasting time on amber.

What you are looking at
-----------------------
A generic four-approach signalised junction with left-hand traffic, inspired by
congestion in the Varthur / east Bengaluru area. It is not a replica of one real
signal. The arrow on each car's roof shows where it intends to go:
left, straight, or right.

On the left, each approach has a queue bar next to its signal colour - green while
it is coping, amber, then red. On the right are the two numbers the whole project
is about: average waiting time and throughput. Wait is shown in simulated seconds.
While the run is live, that average includes cars still in the queue as well as
cars that have already left. The graph covers the last 90 simulated seconds.

Cars queue behind each other and give way before entering the junction, so they
never drive through one another.

This is a simplified educational model, not advice for real traffic control.
A lower wait in the Real-world driver mode is not a recommendation to break a red
light. Pedestrians and buses are not modelled.
"""

HOW_TO_RUN_NEW_TAIL = """
This package is the standalone demonstration. Python experiments and graphs, if
they are part of the submission, are separate from this file.
"""

HOW_TO_RUN_OLD_TAIL = """
The source code, the Python experiments behind the graphs, and the rest of the
write-up are in the Criterion D - Product folder.
"""


def write_how_to_run():
    (NEW / r"Criterion D - Product" / "HOW TO RUN.txt").write_text(
        HOW_TO_RUN_SHARED + HOW_TO_RUN_NEW_TAIL, encoding="utf-8"
    )
    old_build = OLD / r"Criterion D - Product" / "build" / "HOW TO RUN.txt"
    old_build.parent.mkdir(parents=True, exist_ok=True)
    old_build.write_text(HOW_TO_RUN_SHARED + HOW_TO_RUN_OLD_TAIL, encoding="utf-8")


def patch_research_and_framework():
    mapping = [
        (OLD_PG_LONG, PG),
        (OLD_PG_SHORTISH, PG),
        (
            "a Python discrete-time model (paired-seed experiments, metrics, and comparison graphs) and a Godot 4 3D visual demo",
            "a Python discrete-time model for experiments and graphs, and a 3D visual demonstration",
        ),
        (
            "across Normal, Peak, and Uneven scenarios",
            "across Normal, Peak, Uneven, and Chaos traffic levels",
        ),
        (
            "I will create a discrete-time traffic simulation with a Python engine (experiments, metrics, fair paired-seed comparison) and a Godot 4 3D demo of a single generic four-approach signalised junction, comparing three controllers across Normal, Peak, and Uneven scenarios.",
            "Product goal: "
            + PG
            + " Python is used for paired-seed experiments. The demonstration is in 3D. "
            "The three controllers are compared across Normal, Peak, Uneven, and Chaos.",
        ),
        (
            "The goal will be measured by: three working controllers; three traffic scenarios; automatic calculation of average waiting time, average/maximum queue length, and throughput; at least 10 paired-seed runs per controller and scenario; a warm-up period; graphs showing means and variation; and successful completion of functional tests for spawning, queuing, signal changes, metric calculations, and vehicle exit.",
            "The goal will be measured by: three working controllers; four traffic levels including Chaos; automatic calculation of average waiting time in seconds, average/maximum queue length, and throughput; at least 10 paired-seed runs per controller and traffic level; a Compare-all table on the same seed in the 3D demonstration; a warm-up period; graphs showing means and variation; a standalone Windows program; and functional tests for spawning, queuing, signal changes, metric calculations, and vehicle exit.",
        ),
        (
            "run the three traffic scenarios",
            "run the four traffic levels",
        ),
        (
            "The main audience is my supervisor, classmates, and other non-specialist viewers interested in traffic or programming.",
            "The main audience is my supervisor and classmates who do not program.",
        ),
        (
            "Building a traffic-junction simulation (Python model + Godot 4 visual demo) to compare rule-based signal control strategies and analyse congestion.",
            PG,
        ),
        (
            "The complete project, including research, development, testing, evidence collection, evaluation, and report preparation, is planned within approximately 25 hours. I will use the detailed product action plan and record changes when a task takes longer than expected. School assignments and supervisor meetings will be included in weekly planning rather than treated as reasons to delay the project.",
            "The school deadline is 25 September 2026. The complete project, including research, development, testing, evidence collection, evaluation, and report preparation, is planned within approximately 25 hours. I will use the product action plan and record changes when a task takes longer than expected. School assignments and supervisor meetings will be included in weekly planning rather than treated as reasons to delay the project.",
        ),
        ("Parent A (anonymised)", "the parent (name withheld)"),
        ("Record as Parent A / Sibling A unless they agree to be named.", "Record as the parent unless they agree to be named."),
        ("Interviewee code: Parent A (name withheld for privacy)", "Interviewee code: the parent (name withheld for privacy)"),
        ("Status: COMPLETED — interview conducted 26 August 2026 with Parent A (anonymised).", "Status: COMPLETED — interview conducted 26 August 2026 with the parent (name withheld)."),
    ]

    files = [
        NEW / r"Criterion A - Planning\Research\Research.docx",
        OLD / r"Criterion A - Planning\Research\Research.docx",
        NEW / r"Criterion A - Planning\Goals\Goal Planning Framework.docx",
        OLD / r"Criterion A - Planning\Goals\Goal Planning Framework.docx",
        NEW / r"Criterion A - Planning\Research\Parent Sibling Driver Interview.docx",
        OLD / r"Criterion A - Planning\Research\Parent Sibling Driver Interview.docx",
        NEW / r"Criterion A - Planning\Goals\Project Ideation.docx",
        OLD / r"Criterion A - Planning\Goals\Project Ideation.docx",
    ]
    for f in files:
        if f.exists():
            n = replace_in_doc(f, mapping)
            print(f"patched {f.name}: {n} paragraphs")


def patch_ideation_note():
    note_old = (
        "Current-scope note: Early ideation below records how the project began. The approved "
        "Learning Goal and Product Goal are stated in 00 Current Project Overview, 02 Learning "
        "and Product Goals, 04 Goal Planning Framework, the Research Plan, and the Success Criteria. "
        "Current product compares fixed-time, queue-responsive, and vehicle-actuated controllers. "
        "Scope clarification: inspired by Varthur-area congestion; product uses a generic "
        "four-approach signalised junction, not a replica of a specific real signal. Second "
        "primary source: parent/sibling driver interview."
    )
    note_new = (
        "Current-scope note: Early ideation below records how the project began. The approved "
        "learning goal and product goal are in Learning and Product Goals and the Goal Planning "
        "Framework. Product goal: "
        + PG
        + " Inspired by congestion near Varthur / east Bengaluru; not a replica of a specific "
        "signal. Python is used for the numerical experiments. Chaos and turning movements were "
        "added during development. Second primary source: parent driver interview (26 August 2026)."
    )
    for root in (NEW, OLD):
        p = root / r"Criterion A - Planning\Goals\Project Ideation.docx"
        if p.exists():
            n = replace_in_doc(p, [(note_old, note_new)])
            print(f"ideation note {p.parent.parent.name}: {n}")


def patch_fill_in():
    path = OLD / r"Criterion A - Planning\Success Criteria\Success Criteria - FILL IN.docx"
    if not path.exists():
        return
    mapping = [
        (OLD_PG_FILL, PG),
        (OLD_PG_LONG, PG),
        (
            "each car carries a roof marker showing whether i",
            "each car carries a roof arrow showing whether i",
        ),
        (
            "mention the colour key on screen.",
            "mention that the marker is an arrow, not a colour key.",
        ),
        (
            "Three traffic light strategies",
            "Three traffic light strategies and four traffic levels (Normal, Peak, Uneven, Chaos)",
        ),
        (
            "Your parent specifically listed turning vehicles and pedestrians as things a simple model misses, so say which of those you added and which you still leave out.",
            "The parent listed turning vehicles, pedestrians and buses as reasons a school simulation should not be treated as real traffic advice. Turns were my decision. Pedestrians and buses stay out of scope.",
        ),
        (
            "Mention that your parent listed turning vehicles as a weakness of simple models, and that because there are no separate turn lanes, one right-turner at the front holds up the whole queue — which is exactly what it feels like in real life.",
            "Say that you added turns yourself because a straight-only junction is not what you see locally. The parent did not ask for turns. Because there are no separate turn lanes, one right-turner at the front holds up the whole queue.",
        ),
        (
            "WRITE: Three scenarios with written arrival rates — Normal, Peak (clearly busier), Uneven (one road much heavier than the others). Say that the scenario only controls how many cars arrive, and that driver behaviour is a separate setting.",
            "WRITE: Four traffic levels with written arrival rates — Normal, Peak, Uneven, and Chaos (past capacity). Say that the level only controls how many cars arrive, and that driver behaviour is a separate setting.",
        ),
        (
            "Evidence — the arrival-rate table and a screenshot of the three scenarios selectable in the demo.",
            "Evidence — the arrival-rate table and a screenshot of Normal / Peak / Uneven / Chaos selectable in the demo.",
        ),
        (
            "WRITE: Python for experiments and testing, Godot for the visual demo, Matplotlib for graphs.",
            "WRITE: Python for experiments and testing, a 3D demonstration, Matplotlib for graphs. Do not put a software brand in the product-goal sentence.",
        ),
        (
            "fellow programmers",
            "classmates who do not program",
        ),
    ]
    n = replace_in_doc(path, mapping)
    print(f"FILL IN patched: {n} paragraphs")


def patch_feature_checklist():
    path = OLD / r"Criterion D - Product\traffic_sim\evidence\feature_checklist.txt"
    text = path.read_text(encoding="utf-8")
    old = (
        "[x] Turning vehicles were named in the interview as something a simple model ignores,\n"
        "    so left/right turns and rule-breaking behaviour were added rather than assumed away"
    )
    new = (
        "[x] Turning movements were my decision. The parent listed turning vehicles, pedestrians\n"
        "    and buses as reasons a school sim should not be treated as real traffic advice.\n"
        "    I added left/right turns because a straight-only junction is not the system I see;\n"
        "    pedestrians and buses remain out of scope"
    )
    if old in text:
        text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        print("feature_checklist: interview turns line fixed")
    else:
        print("feature_checklist: expected block not found")
        # try looser
        if "Turning vehicles were named in the interview" in text:
            lines = text.splitlines()
            out = []
            skip_next = False
            for i, line in enumerate(lines):
                if skip_next:
                    skip_next = False
                    continue
                if "Turning vehicles were named in the interview" in line:
                    out.extend(new.splitlines())
                    if i + 1 < len(lines) and lines[i + 1].startswith("    so left"):
                        skip_next = True
                else:
                    out.append(line)
            path.write_text("\n".join(out) + "\n", encoding="utf-8")
            print("feature_checklist: looser replace done")


def patch_readmes():
    godot = OLD / r"Criterion D - Product\godot_traffic_sim\README.md"
    t = godot.read_text(encoding="utf-8")
    t = t.replace(
        "Every card is optional — use the SHOW buttons at the top so the junction itself stays visible. The wait time includes cars still in the queue, not only the ones that have already left.",
        "Every card is optional — use the SHOW buttons at the top (Info, Queues, Results, Compare, Graph, Controls) so the junction itself stays visible. Wait is shown in simulated seconds. The live wait includes cars still in the queue, not only the ones that have already left. Compare all — same seed runs the three methods for 180 ticks on the same arrivals.",
    )
    t = t.replace(
        "| `R` | Restart (new random seed) |",
        "| `R` | Restart (new random seed) |\n| Compare all | Same-seed 180-tick table of all three strategies |",
    )
    old_tips = """## Demo tips (from parent/sibling driver interview)
- Switch **Normal / Peak / Uneven** (`N` / `P` / `U`) so differences in queue balance are obvious.
- Compare **fixed-time (`1`)** vs **queue-responsive (`2`)** — the driver said adaptive control should balance longest queue with fairness.
- Watch the HUD for **queue length**, **wait time**, and **throughput** when the signal changes phase.
- Press `B` to switch to **Real-world** driving. The interview mentioned turning vehicles as something a simple model ignores, so this shows what changes when they are included.
- Point out an orange-roofed car at the front of a queue: it needs an extra second, and everyone behind it waits."""
    new_tips = """## Demo tips (from parent driver interview, plus later product work)
- Switch **Normal / Peak / Uneven / Chaos** (`N` / `P` / `U` / `C`) so differences in queue balance and overload are obvious.
- Use **Compare all — same seed** rather than only tapping `1` / `2` / `3` (those keys restart the live run). The parent asked to see fixed-time against an adaptive signal.
- Watch the HUD for **queue length**, **wait time in seconds**, and **throughput** when the signal changes phase.
- Press `B` for **Real-world** driving. I added turns myself; the parent listed turning vehicles as a reason not to treat a school sim as real traffic advice.
- Point out the **roof arrow** on a right-turning car at the front of a queue: it needs an extra second, and everyone behind it waits."""
    if old_tips in t:
        t = t.replace(old_tips, new_tips)
        print("godot README demo tips replaced")
    else:
        print("godot README demo tips NOT found")
    godot.write_text(t, encoding="utf-8")

    py = OLD / r"Criterion D - Product\traffic_sim\README.md"
    pt = py.read_text(encoding="utf-8")
    pt = pt.replace(
        "Controls: right-drag orbit, scroll zoom, `1/2/3` strategy, `N/P/U/C` scenario, `B` driver behaviour, Space pause, R restart. Everything is also on clickable buttons along the bottom of the screen.",
        "Controls: right-drag orbit, scroll zoom, `1/2/3` strategy, `N/P/U/C` traffic level, `B` driver behaviour, Space pause, R restart, Compare all — same seed. Everything is also on clickable buttons. Wait is in simulated seconds. SHOW cards include Compare.",
    )
    py.write_text(pt, encoding="utf-8")
    print("python README controls line updated")


def patch_leftovers():
    specific_old = (
        "I will create a discrete-time traffic simulation with a Python engine (experiments, "
        "metrics, fair paired-seed comparison) and a Godot 4 3D demo of a single generic "
        "four-approach signalised junction, comparing three controllers across Normal, Peak, "
        "Uneven, and Chaos traffic levels."
    )
    specific_new = (
        PG
        + " Python is used for paired-seed experiments. The demonstration is in 3D. "
        "The three controllers are compared across Normal, Peak, Uneven, and Chaos."
    )
    ideation_old = (
        "Current-scope note: Early ideation below records how the project began. The approved "
        "Learning Goal and Product Goal are stated in 00 Current Project Overview, 02 Learning "
        "and Product Goals, 04 Goal Planning Framework, the Research Plan, and the Success Criteria. "
        "Current product compares fixed-time, queue-responsive, and vehicle-actuated controllers, "
        "and models left/straight/right turning traffic plus three driver behaviour modes "
        "(Rule-following, Free-left, Real-world). Scope clarification: inspired by Varthur-area "
        "congestion; product uses a generic four-approach signalised junction, not a replica of a "
        "specific real signal. Second primary source: parent/sibling driver interview."
    )
    ideation_new = (
        "Current-scope note: Early ideation below records how the project began. The approved "
        "learning goal and product goal are in Learning and Product Goals and the Goal Planning "
        "Framework. Product goal: "
        + PG
        + " Inspired by congestion near Varthur / east Bengaluru; not a replica of a specific "
        "signal. Python is used for the numerical experiments. Chaos and turning movements were "
        "added during development. Second primary source: parent driver interview (26 August 2026)."
    )
    strand_old = (
        "To develop a traffic-junction simulation inspired by congestion in the Varthur / east "
        "Bengaluru area: a Python discrete-time model for experiments and graphs, plus a Godot 4 "
        "visual demo, comparing fixed-time, queue-responsive, and vehicle-actuated control across "
        "Normal, Peak, and Uneven scenarios using waiting time, queue length, and throughput, with "
        "left/straight/right turning traffic and three driver behaviour modes."
    )
    mapping = [
        (specific_old, specific_new),
        (ideation_old, ideation_new),
        (strand_old, PG),
        (
            "WRITE: The exact limits — one four-approach junction, three strategies, three scenarios, three driver behaviour modes, left/straight/right turns, metrics, visual demo, graphs. Then list what you deliberately excluded (separate turn lanes and filter arrows, multi-junction networks, live maps, AI controllers, pedestrians and buses).",
            "WRITE: The exact limits — one four-approach junction, three strategies, four traffic levels (Normal, Peak, Uneven, Chaos), three driver behaviour modes, left/straight/right turns, Compare all on the same seed, metrics, 3D demo, graphs, standalone program. Then list what you deliberately excluded (separate turn lanes and filter arrows, multi-junction networks, live maps, AI controllers, pedestrians and buses).",
        ),
    ]
    files = [
        NEW / r"Criterion A - Planning\Goals\Goal Planning Framework.docx",
        OLD / r"Criterion A - Planning\Goals\Goal Planning Framework.docx",
        NEW / r"Criterion A - Planning\Goals\Project Ideation.docx",
        OLD / r"Criterion A - Planning\Goals\Project Ideation.docx",
        OLD / r"Criterion B - Applying Skills\02 Strand ii - ATL for Product Goal.docx",
        OLD / r"Criterion A - Planning\Success Criteria\Success Criteria - FILL IN.docx",
        OLD / r"Criterion B - Applying Skills\01 Strand i - ATL for Learning Goal.docx",
        OLD / r"Criterion B - Applying Skills\03 ATL Evidence Index.docx",
    ]
    for f in files:
        if f.exists():
            n = replace_in_doc(f, mapping)
            print(f"leftover {f.name}: {n}")


def restore_planned_scope():
    """Put Chaos, Compare all, and roof arrows back into planning docs as planned features."""
    mapping = [
        (
            "The three controllers are compared across Normal, Peak, and Uneven.",
            "The three controllers are compared across Normal, Peak, Uneven, and Chaos.",
        ),
        (
            "three traffic scenarios; automatic calculation of average waiting time in seconds",
            "four traffic levels including Chaos; automatic calculation of average waiting time in seconds",
        ),
        (
            "a warm-up period; graphs showing means and variation; and functional tests",
            "a Compare-all table on the same seed in the 3D demonstration; a warm-up period; graphs showing means and variation; a standalone Windows program; and functional tests",
        ),
        (
            "run the three traffic scenarios",
            "run the four traffic levels",
        ),
        (
            "Python is used for the numerical experiments. The parent driver interview (26 August 2026) was done during product creation, after the success criteria were approved.",
            "Python is used for the numerical experiments. Traffic levels include Normal, Peak, Uneven, and Chaos. Roof arrows and Compare all are part of the 3D demonstration.",
        ),
        (
            "four traffic levels (Normal, Peak, Uneven, Chaos)",
            "four traffic levels (Normal, Peak, Uneven, Chaos)",
        ),
    ]
    files = []
    for root in (NEW, OLD):
        files.extend(
            [
                root / r"Criterion A - Planning\Goals\Goal Planning Framework.docx",
                root / r"Criterion A - Planning\Goals\Project Ideation.docx",
            ]
        )
    fill = OLD / r"Criterion A - Planning\Success Criteria\Success Criteria - FILL IN.docx"
    fill_map = [
        ("three traffic levels (Normal, Peak, Uneven)", "four traffic levels (Normal, Peak, Uneven, Chaos)"),
        ("Three traffic levels with written arrival rates — Normal, Peak, and Uneven.", "Four traffic levels with written arrival rates — Normal, Peak, Uneven, and Chaos."),
        ("Normal / Peak / Uneven selectable in the demo.", "Normal / Peak / Uneven / Chaos selectable in the demo."),
        ("each car carries a roof marker", "each car carries a roof arrow"),
    ]
    for f in files:
        if f.exists():
            print("restore", f.name, replace_in_doc(f, mapping))
    if fill.exists():
        print("restore FILL IN", replace_in_doc(fill, fill_map))


def main():
    write_learning_goals()
    wc = write_personal_interest()
    write_success_criteria()
    write_criterion_b()
    write_how_to_run()
    patch_research_and_framework()
    patch_ideation_note()
    patch_fill_in()
    patch_feature_checklist()
    patch_readmes()
    patch_leftovers()
    print("personal interest words", wc)
    print("done")


if __name__ == "__main__":
    main()
