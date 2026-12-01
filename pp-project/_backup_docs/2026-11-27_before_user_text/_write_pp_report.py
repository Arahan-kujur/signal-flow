# -*- coding: utf-8 -*-
"""Build the Personal Project report (AK_PP Report) and the separate bibliography (AK Bibliography)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = (
    Path(r"C:\Users\Noah\Projects\pp")
    / "ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001"
    / "ARAHAN KUJUR_Personal Project"
)
ASSETS = Path(r"C:\Users\Noah\Projects\pp\_report_assets")
EVIDENCE_B = ROOT / "Criterion B - Applying Skills" / "Evidence"
SC_DOC = Path(r"C:\Users\Noah\Projects\pp\Success Criteria.docx")
OUT_DIR = ROOT / "Criterion C - Reflecting"
REPORT = OUT_DIR / "AK_PP Report.docx"
BIBLIO = OUT_DIR / "AK Bibliography.docx"

TITLE = "MYP Personal Project: Comparing Different Signal Timing Methods in a 3D Traffic Junction"

LG = (
    "To learn how to design, program, and test a discrete-time simulation in Python, "
    "including how entities, state updates, random arrivals, rule-based decisions, "
    "and performance metrics are used to model and evaluate a system."
)
PG = (
    "To build a 3D simulation of a generic four-approach traffic junction that compares "
    "three signal-timing methods using waiting time, queue length, and throughput."
)

FIGURES = [
    "cert", "interest", "traffic", "design", "sketch", "smart", "sc", "plan",
    "expert", "graph",
    "checklist", "godot_first", "wait", "drift",
    "engine", "final", "heavy", "compare", "start", "layout", "tester", "eval",
]
F = {key: n for n, key in enumerate(FIGURES, start=1)}


def fill(text: str) -> str:
    return text.format(LG=LG, PG=PG, **F)


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------

A1_INTEREST = [
    "I have always been more interested in how a system works than in the answer it gives. In "
    "2021 I completed Harvard’s CS50 Introduction to Artificial Intelligence with Python "
    "(Figure {cert}). Since then I have researched how AI agents learn by playing against "
    "themselves, with papers at an ICML workshop and EUMAS 2026, added a new environment to "
    "OpenSpiel, and made YouTube videos that explain ideas such as Q-learning (Figure "
    "{interest}). In school I also designed a fitness-tracking app.",

    "All of this was on the agent’s side, in turn-based games. I had never built a model of a "
    "real-life system that runs on a clock. That became personal on my school bus, which "
    "congestion had pushed onto a longer route (Figure {traffic}). The signals did not seem to "
    "match how many cars were waiting, so I wanted to know: **how can people find out which "
    "signal method their own road needs?**",
]

A1_LG = [
    "This links to the global context of scientific and technical innovation, because a model "
    "lets people test an idea about their road before anything real is changed. To answer my "
    "question I needed a simulation I could trust. I already knew Python, but I had never "
    "programmed a discrete-time simulation, where time moves in steps of one second. My "
    "learning goal is: **{LG}**",
]

A2_PRODUCT = [
    "My product lets people who do not program, such as local drivers, find out which signal "
    "method suits a road they know. It compares fixed-time (each road gets green for a set "
    "time), queue-responsive (the longest queue gets green) and vehicle-actuated (a road stays "
    "green while cars keep arriving) signals; the last two are adaptive. My videos and app "
    "design (Figure {design}) showed me that people understand what they can see, so the "
    "junction is in 3D (Figure {sketch}). My SMART goal kept it to one junction, due 25th "
    "September 2026 (Figure {smart}). My product goal is: **{PG}**",
]

A2_SC = [
    "I wrote 8 success criteria under the ACCESS FM headings (Figure {sc}). Each states what "
    "the product must do, why, and how I will check it, using numbers wherever possible, such "
    "as each traffic level as a percentage of capacity. They come from research. Expert 1, a "
    "computer science professor, told me all methods must use the same random seeds, because "
    "otherwise one method could get “a lucky low-traffic draw” (Figure {expert}, in Criterion "
    "B). The Federal Highway Administration names delay, queues and throughput as the basic "
    "measures of a junction (“6.0 Recommended MOEs”), so these are on screen and recorded in "
    "every run. Two studies compared methods side by side on the same traffic (Syla and Lala; "
    "Muraleedharan), so Compare all does the same.",
]

A3_PLAN = [
    "I broke my product into 11 main tasks, from confirming my criteria in July to packaging "
    "the program by 25th September, and later added 2 more (Figure {plan}). Long term, I "
    "planned the Python model for August and the 3D view, experiments and graphs for "
    "September. Short term, each sub-task was small enough to test on its own; for example, I "
    "finished the fixed-time controller first because both adaptive methods are compared to "
    "it. The SC focused column links every task to at least one criterion, with target dates. Audience feedback was planned for 18 to 22 September, so that I could act on it before the deadline.",
]

A3_CHANGES = [
    "The Reason for edits column records my changes. When Ursina only showed a white screen, I "
    "moved the 3D view to Godot a week early. On 10th September I added turning movements and "
    "driver modes as tasks 8 and 9 without moving the end date.",
]

B1_INTRO = (
    "For my learning goal I used thinking skills, with all three clusters: critical thinking, "
    "creative thinking and transfer. Each helped me build and test a Python model whose results "
    "I could trust."
)

B1_CRITICAL = [
    "__Revise understanding based on new information and evidence:__ I first thought testing a "
    "method meant checking whether its average wait was lower. After Expert 1’s reply (Figure "
    "{expert}) I realised all methods need “identical arrival sequences”, so I ran all 3 "
    "methods on the same 10 seeds (Python Software Foundation, “random”). __Troubleshoot "
    "systems and applications:__ when vehicles seemed to be handled differently between "
    "queues, I split the one-second step into parts and counted the vehicles before and after "
    "each part, which showed where a vehicle’s state was not updated. A strength was that I "
    "learnt to question a number before trusting it. A limitation was that I did not follow "
    "Expert 1’s advice on a warm-up period and the spread of results.",
]

B1_CREATIVE = [
    "__Make guesses, ask “what if” questions and generate testable hypotheses:__ Two studies "
    "found that actuated signals beat fixed-time, but by less at a milder junction (Syla and "
    "Lala; Muraleedharan), so I guessed the adaptive methods would do best in the heaviest "
    "traffic and asked: what if more cars arrive than can be cleared? This became Chaos. My "
    "guess was wrong: queue-responsive averaged 72.6 seconds of waiting and fixed-time 47.5 "
    "(Figure {graph}a), because queue-responsive kept switching green and every switch wastes "
    "a few seconds. I also asked what if drivers do not wait for green, which became my 3 "
    "driver modes (Figure {graph}b). A strength was that every guess became a test. A "
    "limitation is that I never tested a junction with only one overloaded road.",
]

B1_TRANSFER = [
    "__Transfer current knowledge to learning of new technologies:__ I used what I knew about "
    "Python classes to make one shared Controller class, so every method treats vehicles the "
    "same and only the rule that chooses the next green differs (Python Software Foundation, "
    "“Classes”). __Apply skills and knowledge in unfamiliar situations:__ I used rates and "
    "percentages from maths to describe traffic levels as shares of capacity: Normal 33%, "
    "Peak 56%, Uneven 78% and Chaos 111%. A strength was that I could add turning movements "
    "later without rewriting the model. A limitation was that I still had to fix the queue "
    "code so turning vehicles behaved the same under all 3 methods.",
]

B2_INTRO = (
    "For my product goal I used self-management skills, with all three clusters: organization, "
    "affective skills and reflection."
)

B2_ORGANIZATION = [
    "__Plan short- and long-term assignments; meet deadlines:__ Long term, I finished the "
    "Python model in August before any graphics, and built the 3D view in September (Figure "
    "{plan}). Short term, I gave some days only to experiments and others only to the 3D view, "
    "so a slow Godot problem never held everything up. When I added turning movements 15 days "
    "before my deadline, I kept the end date and had a working program by 20th September. My "
    "supervisor agreed on 26 August that my plan was realistic within the school timeline "
    "(Figure {checklist}). __Set goals that are challenging and realistic:__ my Size criterion "
    "kept the product to one junction. A limitation is that I added trucks and buses without "
    "recording it as a change, and my audience trial slipped.",
]

B2_AFFECTIVE = [
    "__Practise dealing with disappointment and unmet expectations:__ My first 3D library, "
    "Ursina, only showed a blank white screen. Instead of changing my project, I kept my "
    "working Python model and switched to Godot; two days later I had cars, lights and a text "
    "panel (Figure {godot_first}). __Demonstrate persistence and perseverance:__ cars drove "
    "through each other and cut across the grass, so I fixed one rule at a time, for example "
    "making the junction bigger and redesigning the turning paths (Figure {layout}, in "
    "Criterion C). A strength was that I only replaced the part that failed. A limitation was "
    "that I checked each fix only by watching it.",
]

B2_CRITICAL = []

B2_REFLECTION = [
    "__Identify strengths and weaknesses of personal learning strategies (self-assessment):__ "
    "My strategy for the 3D view was to build, watch and fix. Watching worked for some "
    "problems: I noticed the roof arrows were switched for left-hand traffic, and that the "
    "live average stayed at 12.7 seconds while cars waited for minutes, because it only "
    "counted cars that had left (Figure {wait}). But watching could not prove a problem was "
    "gone, because one overlap appeared in only 1 in 3 runs. So I changed my strategy and "
    "wrote automatic tests: one fails if two cars overlap (0 overlaps in 54 cases), and one "
    "fails if the 3D view’s arrival rates drift from the Python model (Figure {drift}). Next "
    "time I will write the test as I fix each problem.",
]

B2_TRANSFER = []

C1_IMPACT = [
    "In my research, the games my agents played were given to me, and I trusted them. This "
    "project showed me how many ways a simulated world can be wrong while still looking right. "
    "I used to think a simulation was cars moving on a screen; now I see it as rules applied "
    "in a set order (Figure {engine}), and the 3D view (Figure {final}) only shows those "
    "rules. When Chaos disproved my hypothesis, I first assumed my code was wrong, but "
    "counting how often the green light switched showed me where the time went.",

    "This changed how I work. I used to trust anything that looked right on screen; now I "
    "write a test for anything I would otherwise have to remember to check, and my Python "
    "model ended with 46 passing tests. I also learnt something about myself: I only understand a result when I can explain it, and not being able to explain a 12.7-second average is how I found it was wrong.",

    "It also changed how I see traffic. I now notice when one road stays queued while another "
    "is almost empty, and I see that managing traffic is about sharing green time between "
    "roads, not making every light change faster.",

    "**Learner profile:** I became more of a risk-taker. Adding turning movements 15 days "
    "before my deadline was my biggest risk, and my plan let me take it without moving the "
    "deadline. Next time I will test with my audience earlier.",
]

C1_LEARNER = []

C2_MADE = [
    "My product is a 104 MB standalone Windows program showing a four-approach junction with "
    "left-hand traffic (Figure {final}). The user chooses a signal method, one of four traffic "
    "levels (Normal, Peak, Uneven or Chaos), one of three driver modes, the minimum green time "
    "and the mix of cars, trucks and buses (Figure {heavy}). The screen shows the average "
    "wait, throughput, a queue bar for each road and a roof arrow on each vehicle. Compare all "
    "runs the three methods on the same traffic (Figure {compare}). The Your junction card "
    "asks three questions about a road the user knows, then runs all three methods on 10 "
    "seeds and says which gives the shortest wait (Figure {start}). Separate Python code runs "
    "the 360 experiments and draws the graphs.",

    "I built it step by step. First I wrote the Python model: classes for vehicles, queues, "
    "signals and controllers, a one-second loop, three measures and tests. My Ursina 3D view "
    "failed, so I rebuilt it in Godot, starting with coloured blocks (Figure {godot_first}). I "
    "then made the cars move smoothly, added turning paths on a larger junction with give-way "
    "rules (Figure {layout}), and added Chaos, Compare all, the driver modes, trucks and "
    "buses, and finally the Your junction card, and scaled the screen to fit a 1280 × 800 window. I exported it as one file and tested it outside the Godot editor, because a project that works in the editor does not always work once exported.",
]

C2_EVAL_INTRO = [
    "I evaluated my product against every success criterion (Figure {eval}). I tested it "
    "myself with 360 paired-seed experiments, 46 automatic tests and an overlap check, and got "
    "feedback from family, people at school, a parent who drives in peak traffic, and three "
    "first-time users (Figure {tester}).",

    "The strongest evidence is from the experiments: no vehicle entered on red unless its "
    "driver mode allowed it, and the adaptive methods cut the average wait by about 20-34% in "
    "Normal, Peak and Uneven traffic, while fixed-time was best in Chaos (Figure {graph}).",
]

C2_EVAL_OVERALL = (
    "Overall my product fully met 6 of my 8 criteria and partly met Customer and Size: my adult testers needed help with some terms, and I added trucks and buses, which were out of scope. My "
    "learning goal was met: I designed, programmed and tested a discrete-time simulation with "
    "entities, one-second state updates, seeded random arrivals, three rule-based controllers "
    "and three measures. My product goal was also met, and the product answers my main "
    "question: people can describe their road and see which method gives the shortest wait "
    "there. The main improvement would be to explain the terms, the capacity percentages and "
    "the Chaos result in everyday words, because my adult testers found these confusing. "
    "After that, I would let users enter how many vehicles arrive on each road."
)

# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

def load_sc_table(path: Path = SC_DOC):
    """The success criteria table from the success criteria document, word for word: (headers, rows).

    Empty paragraphs at the end of a cell are dropped; they only add blank lines.
    """
    table = Document(str(path)).tables[0]
    rows = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            paras = [p.text for p in cell.paragraphs]
            while len(paras) > 1 and not paras[-1].strip():
                paras.pop()
            cells.append("\n".join(paras).replace("{", "{{").replace("}", "}}"))
        rows.append(cells)
    return rows[0], rows[1:]


SC_HEADERS, SC_ROWS = load_sc_table()

PLAN_HEADERS = ["Main task", "Sub-tasks", "SC focused", "Start", "End", "Status", "Reason for edits"]
PLAN_ROWS = [
    ["1. Confirm scope and success criteria", "1.1 Fix the three methods and the out-of-scope list", "Size, Safety", "28 Jul", "31 Jul", "Completed", "Customer reason added 26 Aug; turns and driver modes added 10 Sep"],
    ["2. Design the simulation", "2.1 Fix the order of one time step; 2.2 Define vehicle, queue, signal and controller classes", "Function, Materials", "4 Aug", "12 Aug", "Completed", "-"],
    ["3. Build the core model (no graphics)", "3.1 Arrivals, queue on red, move on green, exit", "Function", "13 Aug", "25 Aug", "Completed", "-"],
    ["4. Three signal controllers", "4.1 Fixed-time; 4.2 Queue-responsive; 4.3 Vehicle-actuated", "Function", "26 Aug", "2 Sep", "Completed", "-"],
    ["5. Traffic levels", "Normal, Peak, Uneven and Chaos as shares of capacity", "Function, Size", "2 Sep", "4 Sep", "Completed", "-"],
    ["6. 3D view and controls", "6.1 Labels for method, traffic level, queues and measures; pause and restart", "Aesthetics, Customer, Materials", "4 Sep", "10 Sep", "Completed", "Started early in Godot on 26 Aug after Ursina failed on 25 Aug"],
    ["7. Check measures and debug", "Hand-check wait, queue and throughput", "Function", "10 Sep", "14 Sep", "Completed", "-"],
    ["8. Turning movements (added 10 Sep)", "Left, straight and right paths; longer service for right turns; roof arrows", "Function", "10 Sep", "12 Sep", "Completed", "Added because a junction where every car goes straight is not the system I wanted to model"],
    ["9. Driver modes (added 10 Sep)", "Rule-following, Free-left and Realistic on a separate random stream", "Function, Safety", "10 Sep", "12 Sep", "Completed", "Added with turns and kept separate from traffic levels"],
    ["10. Paired-seed experiments", "Ten seeds for every method, traffic level and driver mode", "Function", "12 Sep", "16 Sep", "Completed", "Grew to 360 runs after driver modes were added"],
    ["11. Comparison graphs", "Labelled Matplotlib graphs", "Function, Materials", "16 Sep", "18 Sep", "Completed", "-"],
    ["12. Start screen and audience feedback", "Start screen with three questions and the limits; three viewers try the program; README limits", "Customer, Safety", "18 Sep", "22 Sep", "Delayed", "Not done in this week; three first-time users tested the final version on 30 Sep"],
    ["13. Final polish and package", "Export the .exe; HOW TO RUN note; README tools list", "Environment, Cost", "22 Sep", "25 Sep", "Completed", "The .exe was first exported on 20 Sep"],
]

EVAL_HEADERS = ["Success criterion", "Result and reason", "What could have been done differently"]
EVALUATION = {
    "A — Aesthetics": [
        "Met. The junction, the signal colours, the chosen strategy, traffic level and driver mode, a queue bar for each approach, the average wait in seconds, the throughput and the roof arrows are visible at the same time, each card can be hidden, and hovering a control names it. The screen follows the layout of my sketch, except that the questions are in a card beside the junction instead of a pop-up. The camera keeps the junction in the space between the cards, and the screen is scaled so that all of it fits in a 1280 × 800 window.",
        "Test it on a screen smaller than 1280 × 800."],
    "C — Cost": [
        "Met. Python, Matplotlib and Godot are free, so the product cost Rs 0 to build and costs nothing to run.",
        "Nothing; free tools were enough for every part."],
    "C — Customer": [
        "Partly met. The Your junction card beside the junction asks three questions in everyday words, changes the junction to match and says which method works best. However, the people who commented before this card was added could only use the settings and Compare all after I explained the screen, and said nothing told them where to start or what makes each method different. Hovering over a method’s button now says how it decides, and hovering over a word in a card says what it means. A friend tried the questions while they were still a pop-up and reached the answer without help. The trial planned for 18 to 22 September only happened on 25 November, with two adults and one student using the final version. All three found where to start, but both adults were confused by queue-responsive and throughput, could not relate 56% of capacity to real traffic and thought fixed-time winning in Chaos was an error, and one assumed Realistic was the recommended mode. The student understood most of it.",
        "Run the trial in its planned week, and explain the terms, the percentages and the Chaos result in everyday words."],
    "E — Environment": [
        "Met. One 104 MB .exe runs offline on Windows with nothing installed: no Python, no Godot, no internet and no login. I tested the exported file outside the Godot editor, because a project that works in the editor does not always work once exported.",
        "Test it on a school computer as well as my own laptop."],
    "S — Size": [
        "Partly met. I ticked every in-scope feature and every out-of-scope item on my Size list against the finished program. Every in-scope feature is present and no excluded feature was built, except that near the end I added trucks and buses, although this criterion lists buses as out of scope.",
        "Record any addition as a plan deviation and update this criterion before starting it."],
    "S — Safety": [
        "Met. The program has no personal-data inputs, and the HOW TO RUN note that comes with it states that it is “a simplified educational model, not advice for real traffic control” and that a lower wait in the Realistic mode “is not a recommendation to break a red light”. The Your junction card also states that it is “not advice for real traffic control”, under its questions and in its answer, but it does not repeat the red-light warning.",
        "Make the limit more visible, because one tester asked for a disclaimer without noticing it, and add the red-light warning to the card."],
    "F — Function": [
        "Met. All 8 parts were met:\n"
        "1. Tick order: Every simulated second runs arrivals, the signal update, vehicle movement and then the measures, in that order, and all 360 experiment runs finished without a crash.\n"
        "2. Vehicles: Vehicles queue on red, move on green and leave by their exit. In 360 runs no vehicle entered on red unless its driver mode allowed it, and the overlap check found 0 overlaps in 54 cases (every method and driver mode, in Peak and Chaos, on 3 seeds).\n"
        "3. Turns: Turns are split 25/55/20, a right turn takes two seconds to clear the stop line instead of one, and every vehicle has a roof arrow. In Peak with fixed-time, right turns waited 13.8 s against 12.5 s for straight.\n"
        "4. Driver modes: The three modes are chosen separately from the traffic level, and the screen counts free lefts and right turns on red. Rule-following drivers made 0 free lefts and 0 red right turns in 120 runs.\n"
        "5. Strategies: The viewer can choose fixed-time, queue-responsive or vehicle-actuated control, and all three share one minimum green, which the viewer can change.\n"
        "6. Traffic levels: Normal, Peak, Uneven and Chaos use the written rates (33, 56, 78 and 111 percent of capacity), can all be selected, and a test checks that the 3D view uses the same rates.\n"
        "7. Metrics: Every run stores the average wait, queue length and throughput, with the wait split by turn. In the final version the live wait includes queued cars and the graphs use finished trips. Until my final checks the live wait left out queued cars, so this part was only met at the end.\n"
        "8. Fair comparison: Every method ran on the same ten seeds for each traffic level and driver mode (360 runs), and the same seed keeps the same turning choices in every mode. Compare all runs the three methods on one seed for 180 seconds. The Your junction card’s answer uses ten seeds of 600 seconds, so one lucky draw cannot decide it.",
        "1. Add a test that fails if the order of the four steps ever changes.\n"
        "2. Extend the overlap check to truck and bus sizes.\n"
        "3. Test turn splits other than 25/55/20.\n"
        "4. Use one name for the third mode: it is “real-world” in Python and “Realistic” in the 3D view.\n"
        "5. Test more than one fixed-time plan, because every fixed-time run used the same green time.\n"
        "6. Add a level where only one approach is overloaded.\n"
        "7. Hand-check the live numbers in Chaos earlier, not only in the final checks.\n"
        "8. Add the warm-up period and the spread of results that Expert 1 recommended."],
    "M — Materials": [
        "Met. Python runs the experiments and the 46 tests, Matplotlib draws the labelled graphs, and Godot shows the 3D view and exports the standalone program.",
        "Keep the traffic rules in one file shared by Python and Godot so they cannot drift apart."],
}


if list(EVALUATION) != [row[0] for row in SC_ROWS]:
    raise ValueError("the evaluation rows must match the success criteria rows in Criterion A")
EVAL_IMAGES = {
    "A — Aesthetics": "final_overview_peak.png",
    "C — Cost": "B13_Godot_HUD.png",
    "C — Customer": "photo_tester.jpg",
    "E — Environment": "final_chaos_live_wait.png",
    "S — Size": "final_close_heavy.png",
    "S — Safety": "report_junction_answer.png",
    "F — Function": "report_graph_waiting.png",
    "M — Materials": "report_engine_step.png",
}
EVAL_ROWS = [[name, *cells] for name, cells in EVALUATION.items()]

# ---------------------------------------------------------------------------
# Bibliography (separate file)
# ---------------------------------------------------------------------------

BIB_PRIMARY = [
    "Expert 1. Written interview by email about testing a traffic signal simulation. 12 July 2026.",
    "Parent interviewee. Personal interview about local traffic congestion. 26 Aug. 2026.",
]
BIB_SECONDARY = [
    '"6.0 Recommended MOEs." ~~Traffic Analysis Toolbox Volume VI: Definition, Interpretation, and Calculation of Traffic Analysis Tools Measures of Effectiveness~~, U.S. Department of Transportation, Federal Highway Administration, 2008, ops.fhwa.dot.gov/publications/fhwahop08054/sect6.htm. Accessed 6 July 2026.',
    'Buss, Arnold, and Ahmed Al Rowaei. "A Comparison of the Accuracy of Discrete Event and Discrete Time." ~~Proceedings of the 2010 Winter Simulation Conference~~, edited by B. Johansson et al., Institute of Electrical and Electronics Engineers, 2010, pp. 1468-75, informs-sim.org/wsc10papers/135.pdf. Accessed 6 July 2026.',
    '"Chapter 3: Operational and Safety Analysis." ~~Traffic Signal Timing Manual~~, U.S. Department of Transportation, Federal Highway Administration, 2008, ops.fhwa.dot.gov/publications/fhwahop08024/chapter3.htm. Accessed 6 July 2026.',
    '"Chapter 5: Basic Signal Timing Procedure and Controller Parameters." ~~Traffic Signal Timing Manual~~, U.S. Department of Transportation, Federal Highway Administration, 2008, ops.fhwa.dot.gov/publications/fhwahop08024/chapter5.htm. Accessed 6 July 2026.',
    '"Chapter 8: Statistical Simulation - Discrete-Time Simulation." ~~CDA6530: Performance Models of Computers and Networks~~, University of Central Florida, www.cs.ucf.edu/~czou/CDA6530-13/DiscreteTime-Simulation.pdf. Accessed 6 July 2026.',
    '"Chapter 16: Signalized Intersections." ~~Highway Capacity Manual 2000~~, Transportation Research Board, National Research Council, 2000. Accessed 6 July 2026.',
    '"Documentation." ~~Godot Engine Documentation~~, docs.godotengine.org/en/stable/index.html. Accessed 6 July 2026.',
    '"Grouped Bar Chart with Labels." ~~Matplotlib 3.11.0 Documentation~~, matplotlib.org/stable/gallery/lines_bars_and_markers/barchart.html. Accessed 6 July 2026.',
    'Henry, Richard D. "IV. Local Controller Parameters." ~~Signal Timing on a Shoestring~~, U.S. Department of Transportation, Federal Highway Administration, 2005, ops.fhwa.dot.gov/publications/signal_timing/04.htm. Accessed 6 July 2026.',
    'Mathew, Tom V. "Vehicle Actuated Signals." ~~Lecture Notes in Transportation Systems Engineering~~, Indian Institute of Technology Bombay / NPTEL, n.d., www.civil.iitb.ac.in/tvm/nptel/576_VAS/web/web.html. Accessed 6 July 2026.',
    '---. "Vehicle Arrival Models: Count." ~~NPTEL - Transportation Systems Engineering~~, Indian Institute of Technology Bombay, www.civil.iitb.ac.in/tvm/nptel/532_ArrModel/web/web.html. Accessed 6 July 2026.',
    "Muraleedharan, Arya. ~~Signalized Intersection Simulation and Traffic Signal Control for a Complex Intersection in Gothenburg~~. 2023. Chalmers University of Technology, Master's thesis. Accessed 6 July 2026.",
    'Python Software Foundation. "Classes." ~~The Python Tutorial~~, docs.python.org/3/tutorial/classes.html. Accessed 6 July 2026.',
    '---. "random - Generate Pseudo-random Numbers." ~~Python 3.14.6 Documentation~~, docs.python.org/3/library/random.html. Accessed 6 July 2026.',
    '---. "unittest - Unit Testing Framework." ~~Python 3.14.6 Documentation~~, docs.python.org/3/library/unittest.html. Accessed 6 July 2026.',
    'Sargent, Robert G. "Verification and Validation of Simulation Models." ~~Proceedings of the 2010 Winter Simulation Conference~~, IEEE, 2010, pp. 166-83, www.informs-sim.org/wsc10papers/016.pdf. Accessed 6 July 2026.',
    'Syla, Veranda, and Algenti Lala. "Microsimulation-Based Evaluation of Fixed-Time and Vehicle-Actuated Traffic Signal Control Strategies Using PTV Vissim in an Urban Corridor." ~~Informatica~~, vol. 50, no. 5, 2026. Accessed 6 July 2026.',
    'van Rossum, Guido, et al. "PEP 8 - Style Guide for Python Code." ~~Python Enhancement Proposals~~, peps.python.org/pep-0008/. Accessed 6 July 2026.',
]

# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

MARKUP = re.compile(r"(\*\*.+?\*\*|__.+?__|~~.+?~~)")


def style_run(run, size=11, bold=False, italic=False, underline=False, font="Calibri"):
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.underline = underline
    run.font.color.rgb = RGBColor(0, 0, 0)
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(attr), font)


def layout(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, keep_next=False):
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.0
    pf.keep_with_next = keep_next
    return p


def add_marked_runs(p, text, size=11):
    for part in MARKUP.split(text):
        if not part:
            continue
        if part.startswith("**"):
            style_run(p.add_run(part[2:-2]), size, bold=True)
        elif part.startswith("__"):
            style_run(p.add_run(part[2:-2]), size, underline=True)
        elif part.startswith("~~"):
            style_run(p.add_run(part[2:-2]), size, italic=True)
        else:
            style_run(p.add_run(part), size)


def body(doc, text, after=6):
    p = layout(doc.add_paragraph(), after=after)
    add_marked_runs(p, fill(text))
    return p


def heading(doc, text, before=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = layout(doc.add_paragraph(), align, before=before, after=6, keep_next=True)
    style_run(p.add_run(text), 12, bold=True, underline=True)
    return p


def caption(container, key, text):
    p = layout(container.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=3, after=10)
    style_run(p.add_run(f"Figure {F[key]}: {text}"), 11, italic=True)
    return p


def picture(container, path: Path, width_cm, before=4):
    if not path.exists():
        raise FileNotFoundError(path)
    p = layout(container.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=before, after=0, keep_next=True)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    return p


def label(container, text):
    p = layout(container.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=4, after=2, keep_next=True)
    style_run(p.add_run(text), 11, bold=True)
    return p


def shade(cell, fill_hex):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    cell._tc.get_or_add_tcPr().append(shd)


def borders(cell, colour="7F7F7F", size=8):
    tc_borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:color"), colour)
        tc_borders.append(el)
    cell._tc.get_or_add_tcPr().append(tc_borders)


def margins(cell, top=70, left=70, bottom=70, right=70):
    mar = OxmlElement("w:tcMar")
    for edge, twips in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(twips))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    cell._tc.get_or_add_tcPr().append(mar)


def row_flags(row, header=False, can_split=False):
    tr_pr = row._tr.get_or_add_trPr()
    if not can_split:
        tr_pr.append(OxmlElement("w:cantSplit"))
    if header:
        tr_pr.append(OxmlElement("w:tblHeader"))


def set_widths(table, widths_cm):
    table.autofit = False
    for i, w in enumerate(widths_cm):
        table.columns[i].width = Cm(w)
        for cell in table.columns[i].cells:
            cell.width = Cm(w)


def cell_text(cell, text, bold=False, center=False, size=11):
    align = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    for i, line in enumerate(text.split("\n")):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        layout(p, align, before=1, after=2)
        style_run(p.add_run(line), size, bold=bold)


def data_table(doc, headers, rows, widths_cm, split_rows=(), size=11, header_size=None):
    """split_rows: first-column names of rows long enough that they may break across pages.

    The first data row may always split: Word ignores keep-with-next on a repeating header row,
    so an unsplittable first row can leave the header alone at the bottom of a page. The last row
    keeps with the caption that follows the table.
    """
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, widths_cm)
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        shade(cell, "D9D9D9")
        margins(cell)
        cell_text(cell, h, bold=True, center=True, size=header_size or size)
        cell.paragraphs[0].paragraph_format.keep_with_next = True
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    row_flags(table.rows[0], header=True)
    for r, values in enumerate(rows, start=1):
        row = table.rows[r]
        row_flags(row, can_split=r == 1 or values[0] in split_rows)
        for c, value in enumerate(values):
            cell = row.cells[c]
            margins(cell)
            cell_text(cell, fill(value), bold=(c == 0), size=size)
    for cell in table.rows[-1].cells:
        for p in cell.paragraphs:
            p.paragraph_format.keep_with_next = True
    return table


def _make_floating(table, width_cm, side, drop_pt=0):
    """Turn a table into a floating box that the next paragraphs wrap around.

    drop_pt lowers the box. Word places a box before the text above it has finished wrapping, so a
    box that starts where one on the other side ends can squeeze or cover that text.
    """
    tbl_pr = table._tbl.tblPr
    tblp = OxmlElement("w:tblpPr")
    gap = "227"
    tblp.set(qn("w:leftFromText"), gap if side == "right" else "0")
    tblp.set(qn("w:rightFromText"), "0" if side == "right" else gap)
    tblp.set(qn("w:topFromText"), "28")
    tblp.set(qn("w:bottomFromText"), "113")
    tblp.set(qn("w:vertAnchor"), "text")
    tblp.set(qn("w:horzAnchor"), "margin")
    tblp.set(qn("w:tblpXSpec"), side)
    tblp.set(qn("w:tblpY"), str(max(1, round(drop_pt * 20))))
    overlap = OxmlElement("w:tblOverlap")
    overlap.set(qn("w:val"), "never")
    style = tbl_pr.find(qn("w:tblStyle"))
    index = list(tbl_pr).index(style) + 1 if style is not None else 0
    tbl_pr.insert(index, tblp)
    tbl_pr.insert(index + 1, overlap)
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is not None:
        tbl_w.set(qn("w:w"), str(round(width_cm * 567)))
        tbl_w.set(qn("w:type"), "dxa")


def float_figure(doc, key, cap, width_cm, path=None, instruction=None, box_height_cm=None, side="right",
                 drop_pt=0):
    """A picture (or a placeholder box) with its caption, floated beside the following text.

    A picture and its caption share one unsplittable cell so they always stay on the same page.
    """
    if path is not None:
        if not path.exists():
            raise FileNotFoundError(path)
        table = doc.add_table(rows=1, cols=1)
        set_widths(table, [width_cm])
        _make_floating(table, width_cm, side, drop_pt)
        cell = table.rows[0].cells[0]
        margins(cell, 0, 0, 0, 0)
        p = layout(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, after=0, keep_next=True)
        p.add_run().add_picture(str(path), width=Cm(width_cm - 0.05))
        cap_p = layout(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=3, after=0)
    else:
        table = doc.add_table(rows=2, cols=1)
        set_widths(table, [width_cm])
        _make_floating(table, width_cm, side, drop_pt)
        top = table.rows[0].cells[0]
        row = table.rows[0]
        row.height = Cm(box_height_cm)
        row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        borders(top)
        shade(top, "FFF2CC")
        margins(top, 100, 100, 100, 100)
        top.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = layout(top.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, after=0, keep_next=True)
        style_run(p.add_run(f"INSERT IMAGE: {instruction}"), 11, italic=True)
        cap_cell = table.rows[1].cells[0]
        margins(cap_cell, 50, 0, 0, 0)
        cap_p = layout(cap_cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, after=0)
    style_run(cap_p.add_run(f"Figure {F[key]}: {cap}"), 11, italic=True)
    for row in table.rows:
        row_flags(row)
    return table


def figure_strip(doc, key, cap, paths, height_cm, gap_cm=0.25):
    """Several photos side by side at the same height, sharing one caption."""
    widths = []
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)
        with Image.open(path) as im:
            widths.append(height_cm * im.width / im.height)
    table = doc.add_table(rows=1, cols=len(paths))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, [w + gap_cm for w in widths])
    for cell, path, width in zip(table.rows[0].cells, paths, widths):
        margins(cell, 0, 0, 0, 0)
        p = layout(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, before=4, after=0, keep_next=True)
        p.add_run().add_picture(str(path), height=Cm(height_cm))
    row_flags(table.rows[0])
    caption(doc, key, cap)
    return table


def figure_pair(doc, figures, height_cm):
    """Two pictures side by side at the same height, each with its own caption underneath.

    figures: two (key, caption, path, cell_width_cm) tuples. The cell is wider than a narrow
    picture so that its caption does not wrap onto many short lines.
    """
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, [w for _, _, _, w in figures])
    for cell, (key, cap, path, cell_cm) in zip(table.rows[0].cells, figures):
        if not path.exists():
            raise FileNotFoundError(path)
        margins(cell, 0, 85, 0, 85)
        p = layout(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, after=0)
        p.add_run().add_picture(str(path), height=Cm(height_cm))
        cap_p = layout(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=3, after=6)
        style_run(cap_p.add_run(f"Figure {F[key]}: {cap}"), 11, italic=True)
    row_flags(table.rows[0])
    return table


def labelled_pair(doc, items, width_cm, gap_cm=0.3):
    """Two pictures side by side at the same width, each with a bold label above it."""
    table = doc.add_table(rows=1, cols=len(items))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, [width_cm + gap_cm] * len(items))
    for cell, (text, path) in zip(table.rows[0].cells, items):
        if not path.exists():
            raise FileNotFoundError(path)
        margins(cell, 0, 0, 0, 0)
        lab = layout(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, before=4, after=2, keep_next=True)
        style_run(lab.add_run(text), 11, bold=True)
        pic = layout(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=0, keep_next=True)
        pic.add_run().add_picture(str(path), width=Cm(width_cm))
    row_flags(table.rows[0])
    return table


def figure_row(doc, figures, height_cm, gap_cm=0.3):
    """Pictures side by side at the same height, each with its own caption underneath."""
    table = doc.add_table(rows=1, cols=len(figures))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = []
    for _, _, path in figures:
        with Image.open(path) as im:
            widths.append(max(height_cm * im.width / im.height, 4.0) + gap_cm)
    set_widths(table, widths)
    for cell, (key, cap, path) in zip(table.rows[0].cells, figures):
        margins(cell, 0, 60, 0, 60)
        p = layout(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, before=4, after=0, keep_next=True)
        p.add_run().add_picture(str(path), height=Cm(height_cm))
        cap_p = layout(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=3, after=6)
        style_run(cap_p.add_run(f"Figure {F[key]}: {cap}"), 11, italic=True)
    row_flags(table.rows[0])
    return table


def keep_together(doc, words=("Q-learning",)):
    """Swap the hyphen in these words for Word's no-break hyphen so a line never splits them.

    Calibri has no U+2011 glyph, so the character itself would fall back to another font.
    """
    pattern = re.compile("(" + "|".join(map(re.escape, words)) + ")")

    def text_node(text):
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        return t

    for t in [t for t in doc.element.body.iter(qn("w:t")) if pattern.search(t.text or "")]:
        nodes = []
        for piece in pattern.split(t.text):
            if piece in words:
                left, right = piece.split("-", 1)
                nodes += [text_node(left), OxmlElement("w:noBreakHyphen"), text_node(right)]
            elif piece:
                nodes.append(text_node(piece))
        parent = t.getparent()
        index = parent.index(t)
        parent.remove(t)
        for offset, node in enumerate(nodes):
            parent.insert(index + offset, node)


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    style_run(run, 11)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def new_document(title_property):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Cm(2.0))
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.0
    # Word 2010 layout (python-docx's default) ignores keep-with-next on the last row of a table
    for setting in doc.settings.element.iter(qn("w:compatSetting")):
        if setting.get(qn("w:name")) == "compatibilityMode":
            setting.set(qn("w:val"), "15")
    page_number_footer(section)
    props = doc.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = title_property
    props.comments = ""
    return doc


def words(text: str) -> int:
    return len(re.sub(r"[*_~]{2}", "", fill(text)).split())


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build_report():
    doc = new_document(TITLE)

    heading(doc, TITLE, before=0, align=WD_ALIGN_PARAGRAPH.CENTER)

    # Criterion A -----------------------------------------------------------
    heading(doc, "Criterion A: Planning")
    heading(doc, "i) State a learning goal for the project and explain how a personal interest led to that goal",
            before=4)
    heading(doc, "My Personal Interest", before=4)
    body(doc, A1_INTEREST[0])
    figure_row(doc, [
        ("cert", "My CS50 AI certificate", ASSETS / "report_cs50_certificate.png"),
        ("interest", "My YouTube video explaining reinforcement learning", ASSETS / "report_youtube_frame.png"),
    ], height_cm=4.4)
    body(doc, A1_INTEREST[1])
    figure_strip(doc, "traffic", "Traffic seen from my school bus",
                 [ASSETS / f"photo_traffic_{i}.jpg" for i in (1, 2, 3)], height_cm=2.8)
    heading(doc, "My Learning Goal", before=4)
    for text in A1_LG:
        body(doc, text)

    heading(doc, "ii) State an intended product and develop appropriate success criteria for the product")
    heading(doc, "My Product", before=4)
    for text in A2_PRODUCT:
        body(doc, text)
    figure_row(doc, [
        ("design", "My fitness-tracking app design", ASSETS / "report_fitness_collage.png"),
        ("sketch", "My sketch of the screen", ASSETS / "photo_sketch.jpg"),
        ("smart", "Part of my SMART goal sheet", ASSETS / "report_smart_rows.png"),
    ], height_cm=4.6)

    heading(doc, "My Success Criteria", before=4)
    for text in A2_SC:
        body(doc, text)
    data_table(doc, SC_HEADERS, SC_ROWS, [2.2, 6.0, 5.7, 3.1], split_rows=("F — Function",), size=11)
    caption(doc, "sc", "My success criteria")

    heading(doc, "iii) Present a clear, detailed plan for achieving the product and its associated success criteria")
    heading(doc, "My Product Plan", before=4)
    for text in A3_PLAN:
        body(doc, text)
    data_table(doc, PLAN_HEADERS, PLAN_ROWS, [2.55, 3.45, 2.5, 1.4, 1.4, 2.15, 3.55])
    caption(doc, "plan", "My product plan")
    heading(doc, "Changes to My Plan", before=4)
    for text in A3_CHANGES:
        body(doc, text)

    # Criterion B -----------------------------------------------------------
    heading(doc, "Criterion B: Applying Skills")
    heading(doc, "i) Explain how the ATL skill(s) was/were applied to help achieve their learning goal", before=4)
    body(doc, B1_INTRO)

    heading(doc, "Thinking Skills", before=4)
    heading(doc, "Critical Thinking", before=4)
    body(doc, B1_CRITICAL[0])
    picture(doc, ASSETS / "report_expert_reply.png", 13.0)
    caption(doc, "expert", "Expert 1's reply of 12 July 2026, points 1 and 3")

    heading(doc, "Creative Thinking", before=4)
    body(doc, B1_CREATIVE[0])
    picture(doc, ASSETS / "report_graph_waiting.png", 15.5)
    caption(doc, "graph", "Average waiting time for each signal method (mean of ten seeds of 600 simulated seconds)")

    heading(doc, "Transfer", before=4)
    for text in B1_TRANSFER:
        body(doc, text)

    heading(doc, "ii) Explain how the ATL skill(s) was/were applied to help achieve their product")
    body(doc, B2_INTRO)
    heading(doc, "Self-management Skills", before=4)
    heading(doc, "Organization", before=4)
    float_figure(doc, "checklist", "My supervisor's check of my plan, 26 August 2026", 7.6,
                 path=ASSETS / "report_supervisor_plan_check.png")
    for text in B2_ORGANIZATION:
        body(doc, text)
    heading(doc, "Affective", before=4)
    float_figure(doc, "godot_first", "My first Godot version on 28 August: coloured blocks and a text panel", 7.4,
                 path=EVIDENCE_B / "B13_Godot_HUD.png")
    for text in B2_AFFECTIVE:
        body(doc, text)
    heading(doc, "Reflection", before=4)
    for text in B2_REFLECTION:
        body(doc, text)
    labelled_pair(doc, [
        ("Before: average of cars that had already left", ASSETS / "report_wait_before.png"),
        ("After: live average including cars still queued", ASSETS / "report_wait_after.png"),
    ], width_cm=8.0)
    caption(doc, "wait", "The live waiting time in Chaos before and after I changed what it counts")
    picture(doc, ASSETS / "report_drift_test_photo.png", 12.0)
    caption(doc, "drift", "The test that fails if the 3D view and the Python model use different arrival rates")

    # Criterion C -----------------------------------------------------------
    heading(doc, "Criterion C: Reflecting")
    heading(doc, "i) Explain the impact of the project on themselves or their learning", before=4)
    float_figure(doc, "engine", "The four steps of every simulated second in my Python engine (engine.py)", 9.2,
                 path=ASSETS / "report_engine_step.png")
    body(doc, C1_IMPACT[0])
    body(doc, C1_IMPACT[1])
    float_figure(doc, "final", "The final product: Peak traffic, fixed-time signals, Rule-following drivers",
                 8.0, path=ASSETS / "final_overview_peak.png", side="left")
    body(doc, C1_IMPACT[2])
    body(doc, C1_IMPACT[3])

    heading(doc, "ii) Evaluate the product based on the success criteria")
    heading(doc, "My Product and How I Created It", before=4)
    float_figure(doc, "heavy", "Trucks and buses at the junction; the roof arrows show where each vehicle is going", 7.4,
                 path=ASSETS / "final_close_heavy.png")
    body(doc, C2_MADE[0])
    figure_row(doc, [
        ("compare", "Compare all in Chaos, same seed", ASSETS / "report_compare_chaos_card.png"),
        ("start", "The Your junction card's answer", ASSETS / "report_junction_answer.png"),
        ("layout", "The twelve turning paths", ASSETS / "report_junction_layout.png"),
    ], height_cm=5.6)
    body(doc, C2_MADE[1])

    heading(doc, "Evaluating My Product", before=4)
    float_figure(doc, "tester", "A first-time user trying the questions", 5.6,
                 path=ASSETS / "photo_tester.jpg")
    for text in C2_EVAL_INTRO:
        body(doc, text)
    eval_table = data_table(doc, EVAL_HEADERS, EVAL_ROWS, [4.6, 8.2, 4.2], split_rows=("F — Function",), size=11)
    for row in eval_table.rows[1:]:
        name = row.cells[0].text.strip()
        img = ASSETS / EVAL_IMAGES[name]
        if not img.exists():
            img = EVIDENCE_B / EVAL_IMAGES[name]
        pic = layout(row.cells[0].add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=4, after=2)
        pic.add_run().add_picture(str(img), width=Cm(4.35))
    caption(doc, "eval", "Evaluation of my product against the success criteria")
    body(doc, C2_EVAL_OVERALL)

    keep_together(doc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(REPORT))
    print("wrote", REPORT)


def build_bibliography():
    doc = new_document("Bibliography")
    heading(doc, "Bibliography", before=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    heading(doc, "Primary sources", before=6)
    for entry in BIB_PRIMARY + [None] + BIB_SECONDARY:
        if entry is None:
            heading(doc, "Secondary sources", before=8)
            continue
        p = layout(doc.add_paragraph(), WD_ALIGN_PARAGRAPH.LEFT, after=8)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        add_marked_runs(p, entry)
    doc.save(str(BIBLIO))
    print("wrote", BIBLIO)


def word_report():
    sections = {
        "A(i) personal interest": A1_INTEREST,
        "A(i) learning goal": A1_LG,
        "A(ii) my product": A2_PRODUCT,
        "A(ii) success criteria": A2_SC,
        "A(iii) plan": A3_PLAN,
        "A(iii) changes to plan": A3_CHANGES,
        "B(i) learning goal ATL": [B1_INTRO, *B1_CRITICAL, *B1_CREATIVE, *B1_TRANSFER],
        "B(ii) product goal ATL": [B2_INTRO, *B2_ORGANIZATION, *B2_AFFECTIVE, *B2_REFLECTION],
        "C(i) impact": [*C1_IMPACT, *C1_LEARNER],
        "C(ii) product and how I made it": C2_MADE,
        "C(ii) evaluation text": [*C2_EVAL_INTRO, C2_EVAL_OVERALL],
        "C(ii) evaluation table": [" ".join(r) for r in EVAL_ROWS],
    }
    total = 0
    for name, parts in sections.items():
        n = sum(words(t) for t in parts)
        total += n
        print(f"{n:5d}  {name}")
    print(f"{total:5d}  total (without SC and plan tables)")


if __name__ == "__main__":
    word_report()
    if "--count" not in sys.argv:
        build_report()
        build_bibliography()
