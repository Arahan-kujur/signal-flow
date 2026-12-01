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
    "godot_first", "wait", "drift",
    "engine", "final", "heavy", "compare", "start", "layout", "tester", "eval",
]
F = {key: n for n, key in enumerate(FIGURES, start=1)}


def fill(text: str) -> str:
    return text.format(LG=LG, PG=PG, **F)


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------

A1_INTEREST = [
    "I have always been interested in how things work, which led me to complete Harvard’s CS50 Introduction to Artificial Intelligence with Python (Figure {cert}) in 2021. Since then I have researched how AI agents learn to make decisions by playing against themselves, publishing at an ICML workshop and EUMAS 2026, and added a turn-based game environment to OpenSpiel. I also produced YouTube videos to illustrate concepts such as Q-learning (Figure {interest}). I also designed a fitness app.",

    "All of this focused on how an agent chooses a move in a turn-based game, where the rules are already fixed. I had never built the world itself. That changed on my school bus. One afternoon we were stuck near a junction for so long that I finished an entire YouTube video, started another, and realised we had barely moved, while the perpendicular road was almost empty but kept receiving green (Figure {traffic}). I started counting the wasted green time; it felt like watching a computer repeat an inefficient algorithm without noticing that its inputs had changed. When I suggested that a light could simply count the waiting cars, a friend asked why governments had not already done that if it was so simple. The question stayed with me, so I wanted to find out how people could work out which traffic light system suited their road.",
]

A1_LG = [
    "To answer this, I needed a reliable simulation: one that runs on a clock, moves many vehicles at once, uses random arrivals and gives results fair enough to compare. Although I was familiar with Python, I had never programmed a discrete-time simulation (time advances in 1 second increments), or had to prove that a simulation’s results could be trusted. My learning goal is: **{LG}**",
]

A2_PRODUCT = [
    "My product enables non-programmers (for instance, local motorists) to identify which traffic light system is most appropriate for a road that they are familiar with. It analyses 3 types: fixed-time (all roads have a pre-determined duration of green light); queue-responsive (the road with the largest queue has green light) and vehicle-actuated (green light continues for a road whilst cars continue to arrive). The latter 2 are adaptive. My videos and app design (Figure {design}) showed me that people understand what they can see. The junction is displayed in 3D (Figure {sketch}). My SMART goal limited my product to 1 junction and set 25th September 2026 as my completion date (Figure {smart}). My product goal is: **{PG}**",
]

A2_SC = [
    "I developed 8 success criteria, relating to ACCESS FM (Figure {sc}). Each says what my product should do, why, and how I would check it. Quantifiable data, for example traffic as a percentage of capacity, was used where possible. These were informed by my research. Computer science professor Expert 1 emphasised the importance of all methods having the same random seeds, so that no method benefits from a lucky, low-traffic set of arrivals (Figure {expert}, Criterion B). According to the Federal Highway Administration, fundamental performance indicators for a junction are delay, queuing and throughput (“6.0 Recommended MOEs”). These are displayed and logged for each simulation. Two studies compared methods side by side on the same traffic (Syla and Lala; Muraleedharan), so my Compare all feature does the same.",
]

A3_PLAN = [
    "I divided my product into 11 main tasks, from July (verifying my success criteria) until 25th September (product packaging). I later added 2 more (Figure {plan}). In the long term, I aimed to program my model in Python in August and build the 3D display, run experiments and plot graphs in September. In the short term, each task was small enough to test on its own. For example, I prioritised developing my fixed-time controller initially as both adaptive methods were analysed in relation to this. Each task is related to at least one success criterion and has a target completion date (SC focused). I planned audience feedback for 18–22 September so I could act on it before my deadline.",
]

A3_CHANGES = [
    "The Reason for edits column summarises my alterations. Because Ursina only showed a blank white screen, I transferred my 3D display to Godot, a week ahead of schedule. I also introduced turning movements and driver modes as further tasks (8 and 9) on 10th September, without altering my completion date.",
]

B1_INTRO = (
    "For my learning goal I used thinking skills, with all three clusters: critical thinking, "
    "creative thinking and transfer. Each helped me build and test a Python model whose results "
    "I could trust."
)

B1_CRITICAL = [
    "__Revise understanding based on new information and evidence:__ Writing to a researcher was intimidating, and I rewrote my email several times. Initially, I believed that evaluating a method simply involved assessing if it reduced a person’s average waiting time. However, following Expert 1’s comment (Figure {expert}), I recognised that all methods must have the same vehicle arrival randomisation. Thus, I analysed all 3 methods using the identical 10 random seeds. __Troubleshoot systems and applications:__ I noticed that vehicles seemed to be treated differently in different queues. So I split each one-second step into smaller parts and counted the vehicles before and after each part. This highlighted where a vehicle’s status was not being updated. Another time, one direction behaved differently from the others. I suspected the controller, the spawning probabilities and even the coordinate system, but two directional references had simply been assigned the wrong way round: the algorithm was correct, but I had given it incorrect information. An advantage of this was that I learnt to question data, and to check basic assumptions before more complicated explanations. Unfortunately, I neglected Expert 1’s guidance on including an initial ‘warm up’ period and analysing results for variance.",
]

B1_CREATIVE = [
    "__Make guesses, ask “what if” questions and generate testable hypotheses:__ Whilst 2 studies show vehicle-actuated systems outperform fixed-time ones, this is to a lesser extent at a less busy junction (Syla and Lala; Muraleedharan). I theorised that the adaptive methods would perform best at the busiest times. To investigate this I posed the ‘what if’ question – what if more cars arrive than can be processed? This became my Chaos scenario. My theory was incorrect, and I was so convinced that I first read the Chaos results as a programming error. Queue-responsive had an average waiting time of 72.6 seconds compared to 47.5 seconds for fixed-time (Figure {graph}a). Queue-responsive continually altered the green light, with a small time loss incurred each time. I also asked what would happen if drivers did not wait for the green light, and this led to my 3 driver modes (Figure {graph}b). This became the most rewarding result, because it challenged the assumption my project began with: understanding when and why a method fails was more valuable than confirming my prediction. An advantage was that every theory became a test. However, I never analysed a single over-burdened road.",
]

B1_TRANSFER = [
    "__Transfer current knowledge to learning of new technologies:__ Using my Python class knowledge, I produced a generic Controller class so that all methods manage vehicles equally. Only the mechanism determining the next green light differs (Python Software Foundation, “Classes”). __Apply skills and knowledge in unfamiliar situations:__ Mathematical ideas around rate and percentage were used to quantify traffic as proportions of capacity: Normal=33%, Peak=56%, Uneven=78% and Chaos=111%. When two cars making conflicting turns each waited for the other and the whole junction stopped, I recognised a deadlock, a problem I knew from operating systems and concurrent programming, which told me to look at the give-way rules rather than the movement code. An advantage was that I was able to subsequently incorporate turning movements, without reprogramming. Nevertheless, I still had to amend my queuing code to ensure vehicles turned in a similar fashion for all 3 methods.",
]

B2_INTRO = (
    "For my product goal I used self-management skills, with all three clusters: organization, "
    "affective skills and reflection."
)

B2_ORGANIZATION = [
    "__Plan short- and long-term assignments; meet deadlines:__ In the long term I programmed my Python model in August, before any graphics, and built the 3D display, ran experiments and plotted graphs in September (Figure {plan}). For the short term I allocated specific days to concentrate on either my 3D display or experiments. Consequently, even though there were initial difficulties with Godot, my project was never significantly delayed. At one point my list of unresolved problems grew faster than my list of finished features, and I considered reducing the project to a 2D animation. Instead, I separated the simulation into smaller systems and solved them independently. After one late-night session where each fix exposed another problem and my debugging became less systematic, I began writing unresolved issues down and returning to them with a clearer mind. Furthermore, despite introducing turning movements 15 days prior to my deadline, I maintained my deadline and had a functioning program by 20th September. __Set goals that are challenging and realistic:__ My Size goal restricted my product to 1 junction. However, I failed to note when I introduced trucks and buses into my product. Also, my audience evaluation was delayed.",
]

B2_AFFECTIVE = [
    "__Practise dealing with disappointment and unmet expectations:__ My initial 3D library, Ursina, only produced a blank white display with almost no information about what had gone wrong. I kept moving the camera, removing objects and simplifying the scene, expecting the next run to work, until I realised I was fighting the rendering tool instead of building my simulation. Moving to Godot felt like admitting defeat, but it taught me that abandoning an unsuitable tool can be a better decision than defending it. I kept my functioning Python model, and 2 days later I had cars, lights and a text box (Figure {godot_first}). I spent several minutes just watching them move; it was the first moment the project felt like a product rather than a collection of Python files. __Demonstrate persistence and perseverance:__ Vehicles were initially driving through each other and straying onto the grass. I therefore incrementally resolved issues such as enlarging my junction and re-designing turning routes (Figure {layout}, Criterion C). An advantage was that I only replaced malfunctioning aspects. However, I only checked fixes by watching them.",
]

B2_CRITICAL = []

B2_REFLECTION = [
    "__Identify strengths and weaknesses of personal learning strategies (self-assessment):__ For my 3D display I adopted a build, view and amend approach. Viewing was effective in some instances, because the statistics could look reasonable even while cars drove through each other onto the grass. For example, I recognised that arrows on my vehicles’ roofs were reversed for left-hand traffic. Moreover, I saw that although cars were queuing for several minutes, my live average remained constantly at 12.7 seconds. This was because my live average was based only on cars that had departed (Figure {wait}). However, viewing could not conclusively verify that an issue had been resolved. For example, one overlap only showed up in about 1 in 3 runs. To overcome this, I modified my approach and developed automated tests. One test fails if 2 cars occupy the same space (this occurred 0 times in 54 runs) and another fails if the arrival rates in Python and the 3D display differ (Figure {drift}). Next time I will set up the experimental method and validation tests before the visuals, because developing both together meant an unexpected result could come from several systems at once.",
]

B2_TRANSFER = []

C1_IMPACT = [
    "My research experience made me overconfident: I assumed traffic control would be a straightforward use of familiar ideas. In my research, the games my agents played were given to me, and I trusted them. This project enabled me to recognise the various ways in which a simulation can be inaccurate despite appearing correct. Whereas previously I viewed simulations as merely animated car displays, I now recognise that they are in fact based on a sequence of applied rules (Figure {engine}). My 3D display (Figure {final}) only reflects these rules. Initially I presumed my code was flawed when my hypothesis was invalidated by Chaos. However, analysing the frequency of green light changes enabled me to determine where time was being lost.",

    "This influenced my approach. Whereas previously I would have put faith in something simply because it appeared correct, I now write a test for anything I would otherwise check by hand. My Python model passed all 46 tests. The part I am most proud of is one nobody notices: the shared random seeds and consistent measurements that make the comparison fair. I have also learnt more about myself. I can only properly comprehend outcomes if I can articulate them. Because I could not explain where my 12.7-second average came from, I realised it was wrong.",

    "Showing my product also changed how I see design. My family cared about why the cars were waiting, not which algorithm was cleverer, and watching a tester hesitate while I stayed silent showed me that if a product needs its developer beside every user, it has not achieved its purpose. My perception of traffic has altered too: instead of just being frustrated at a red light, I now notice queues building, unused green time and turning conflicts, and I ask whether a decision that looks inefficient might serve a purpose I cannot see.",

    "**Learner profile: Risk-taker.** I demonstrated the Risk-taker learner profile by deliberately challenging my own assumptions throughout the development of the project. One particularly significant example was testing whether queue-responsive traffic control would consistently outperform fixed-time signals. I initially expected the more advanced system to produce better results, but I allowed the simulation to test this assumption under extreme traffic conditions. When fixed-time control performed better in Chaos mode, I resisted the temptation to adjust the experiment to support my original expectations. Instead, I investigated the unexpected result and recognised that more sophisticated technology is not necessarily the best solution in every situation. I also took the risk of demonstrating my application to individuals without programming experience, allowing them to interact with an unfinished product and identify weaknesses I had overlooked. These experiences taught me to accept uncertainty, expose my work to criticism and remain open to outcomes that challenge my expectations.",
]

C1_LEARNER = []

C2_MADE = [
    "My product is a 104 MB Windows application that displays a junction with left-hand traffic (Figure {final}). The user can select a controlling strategy, traffic volume (Normal, Peak, Uneven and Chaos), driver type, a minimum green light time and car, truck and bus ratio (Figure {heavy}). The screen shows the average waiting time, throughput, the queue on each road and a roof arrow on each vehicle. Compare all applies each controlling strategy to the identical traffic (Figure {compare}). The Your junction card asks a user about a road that they know and then applies all 3 strategies to 10 seeds. It then states which produces the smallest waiting time (Figure {start}). Python code is used to conduct the 360 experiments and create the graphs.",

    "I developed my product incrementally. Initially I produced a Python application containing classes for vehicles, queues and signals, along with a 1 second timer. Unfortunately, my attempt to display a 3D view using Ursina was unsuccessful. Therefore I redeveloped my 3D view in Godot. I began by using coloured shapes (Figure {godot_first}). Then I animated cars and created routes and yield rules for a bigger junction (Figure {layout}). Finally I implemented the Chaos, Compare all and driver types, trucks, buses and Your junction card. I also adapted the screen to fit into a 1280 × 800 window. My product was exported and tested separately from Godot as sometimes projects function in Godot but not when exported.",
]

C2_EVAL_INTRO = [
    "I assessed my product against all my success criteria (Figure {eval}). Furthermore, I manually and automatically assessed my product (carrying out 360 paired-seed experiments and 46 automated tests) and received feedback from family, a friend (Figure {tester}), school members, a parent who drives in peak traffic and 3 first-time users.",

    "My experiments provided the most conclusive evaluation. Vehicles did not enter my junction on a red light, unless permitted by their driver type. Compared with fixed-time, the adaptive strategies improved average waiting times by approximately 20-34% in Normal, Peak and Uneven traffic. Fixed-time was most effective in Chaos (Figure {graph}).",
]

C2_EVAL_OVERALL = (
    "My product completely satisfied 6 of my 8 criteria and partially satisfied Customer and Size. Adult assessors needed clarification for some terminology. Although adding trucks and buses was beyond my original scope I included them. Overall, I achieved my learning objective by developing, coding and assessing a discrete-time simulation. It uses vehicle entities, a 1 second timer, seeded randomised vehicle entries and 3 control strategies based on rules. I also achieved my product goal and answered my key question. People can input details about a road and identify the most effective controlling strategy for it. Ideally, I would simplify the terminology, percentage capacities and also the outcomes for Chaos. Adults struggled to understand these aspects. Following this, I would allow users to input the number of vehicles arriving on each road."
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
    ["12. Start screen and audience feedback", "Start screen with three questions and the limits; three viewers try the program; README limits", "Customer, Safety", "18 Sep", "22 Sep", "Delayed", "Not done in this week; three first-time users tested the final version on 25 Nov"],
    ["13. Final polish and package", "Export the .exe; HOW TO RUN note; README tools list", "Environment, Cost", "22 Sep", "25 Sep", "Completed", "The .exe was first exported on 20 Sep"],
]

EVAL_HEADERS = ["Success criterion", "Result and reason", "What could have been done differently"]
EVALUATION = {
    "A — Aesthetics": [
        "Met. Information about the junction, signal colours, control strategy, traffic volume and driver types is all simultaneously shown. Cards can be closed and a cursor over buttons identifies them. Although my screen layout mirrors my sketch, the card containing the 3 questions is now next to the junction rather than popping up. The camera is positioned so that the junction remains between the cards. The screen has also been adapted to fit into a 1280 × 800 window.",
        "Assess on a screen smaller than 1280 × 800."],
    "C — Cost": [
        "Met. As Python, Matplotlib and Godot are all free, my product cost nothing to build or run.",
        "No changes required. Free resources were sufficient for all areas of my product."],
    "C — Customer": [
        "Partly met. The Your junction card next to the junction presents 3 questions in plain language, alters the junction accordingly and advises on the optimal control strategy. Before this card was incorporated, assessors could only access the controls and Compare all option after I had demonstrated my product. They also commented that there was no guidance on how to begin and did not understand the differences between the strategies. Now, a cursor over a control strategy button explains how it works. Similarly, a cursor over card text defines words. A friend successfully answered the 3 questions even before the card was developed, without assistance. My originally planned assessment (for 18–22 September) was performed later on 25 November. Two adults and 1 student assessed my final product. Whilst all 3 could work out how to start using my product, both adults were unsure about queue-responsive and throughput. They also struggled to connect the 56% capacity figure to actual traffic volumes. Both believed that fixed-time should not have won in Chaos. One person incorrectly thought that Realistic was the advised driver type. The student generally understood my product.",
        "Assess during the originally planned assessment week. Further, simplify the terminology, percentage capacities and Chaos outcome."],
    "E — Environment": [
        "Met. My 104 MB .exe product can be run off-line on Windows. No installation is necessary and there is no requirement for Python, Godot or internet connection or login details. As mentioned above, my exported product was separately tested since projects can function in Godot but not necessarily when exported.",
        "Assess my product on both my laptop and a school computer."],
    "S — Size": [
        "Partly met. I compared all items on my Size checklist (both within and beyond my scope) with my product. All in-scope features were included. None of the other out-of-scope features were developed. However, shortly before completion I decided to develop trucks and buses despite these being beyond my scope.",
        "Log any deviations from my plan and amend this criterion prior to development."],
    "S — Safety": [
        "Met. No personal information is entered. Accompanying my product is a HOW TO RUN document emphasising that my product is “a simplified educational model, not advice for real traffic control”. It also clarifies that although waiting times are reduced in Realistic mode, this is not advice to disobey red lights. The Your junction card similarly stresses that it is “not advice for real traffic control”. However, it does not repeat the red-light warning.",
        "Further highlight the safety note since one assessor requested it but had not seen it. Also include a note about ignoring red lights in the card."],
    "F — Function": [
        "Met. All 8 success sub-criteria were achieved:\n"
        "1. Process: In each simulated second, arrivals, signal updating, vehicle movements and measurement occur in this sequence. No crashes occurred in the 360 experiment runs.\n"
        "2. Vehicles: Vehicles queue for a red light, drive on a green one and then exit via their designated route. During the 360 experiments, no vehicle entered on a red light where this was not permitted by its driver type. An overlap investigation identified 0 overlaps in 54 instances (all control strategies and driver types in both Peak and Chaos traffic, for 3 seeds).\n"
        "3. Turning: Vehicles turn in a 25/55/20 ratio. Right turns take 2 seconds to vacate the stop line (straight takes 1 second). All vehicles have roof indicators. In fixed-time, Peak traffic, right-turning vehicles had to wait 13.8 seconds compared to 12.5 seconds for vehicles going straight.\n"
        "4. Driver types: These can be independently selected. The screen displays the number of free left turns and right turns on red. Drivers abiding by rules had 0 free left and 0 right turns on red in 120 experiment runs.\n"
        "5. Control strategies: Users can select between fixed-time, queue-responsive and vehicle-actuated strategies. All strategies share a common minimum green light duration which can be altered.\n"
        "6. Traffic volume: Normal, Peak, Uneven and Chaos traffic volumes all adhere to the stated percentages of capacity (33, 56, 78 and 111%) and can be selected. An investigation confirmed that the 3D view also follows these percentages.\n"
        "7. Measurement: Average waiting time, queue and throughput data is recorded for all runs. Waiting times are sub-divided for different turning directions. From the final product, the real-time waiting time includes queuing cars and the graphs are based on completed journeys. However, until my final investigations, my real-time waiting time did not factor in queuing cars. Thus, this success criterion was only achieved from the final product onwards.\n"
        "8. Equal comparison: For each traffic volume and driver type, all 3 control strategies were applied to the same 10 seeds (total 360 runs). The same seed ensures that turning decisions are consistent across all driver types. In Compare all, the 3 strategies are compared for one seed for 180 seconds. The 10 seeds (each for 600 seconds) used in the Your junction card’s response ensure that one lucky draw does not influence the outcome.",
        "1. Develop an investigation which identifies if the sequence of the 4 processes is ever altered.\n"
        "2. Investigate truck and bus dimensions for overlaps.\n"
        "3. Investigate different turn ratios.\n"
        "4. Ensure that the name given to the third driver type is the same in both the Python and 3D views (‘real-world’ and ‘Realistic’ respectively).\n"
        "5. Investigate further fixed-time strategies as, at present, all fixed-time runs adhere to the same green light duration.\n"
        "6. Include an over-loaded single approach traffic volume.\n"
        "7. Manually investigate real-time data in Chaos earlier, as well as at the final stage.\n"
        "8. Include information on the warm-up period and results variability, as Expert 1 suggested."],
    "M — Materials": [
        "Met. Python is used for experimentation and automated assessment. Matplotlib is used to produce annotated graphs. Godot is used for the 3D view and to export my stand-alone product.",
        "Ensure that traffic regulations are contained in one file so that Python and Godot versions remain synchronised."],
}


if list(EVALUATION) != [row[0] for row in SC_ROWS]:
    raise ValueError("the evaluation rows must match the success criteria rows in Criterion A")
EVAL_IMAGES = {
    "A — Aesthetics": ["final_overview_peak.png", "final_close_heavy.png", "report_junction_answer.png"],
    "C — Cost": ["report_engine_step.png", "report_graph_waiting.png", "B13_Godot_HUD.png"],
    "C — Customer": ["photo_tester.jpg", "report_start_result.png", "report_junction_answer.png"],
    "E — Environment": ["final_chaos_live_wait.png", "final_compare_uneven.png"],
    "S — Size": ["final_close_heavy.png", "report_junction_layout.png"],
    "S — Safety": ["report_start_result.png", "report_junction_answer.png"],
    "F — Function": ["report_engine_step.png", "report_overlap_check.png", "report_graph_waiting.png"],
    "M — Materials": ["report_drift_test_photo.png", "B13_Godot_HUD.png"],
}
EVIDENCE_ROW = "~evidence~"
EVAL_ROWS = [row for name, cells in EVALUATION.items()
             for row in ([name, *cells], [EVIDENCE_ROW + name, "", ""])]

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


def body(doc, text, after=4):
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


def margins(cell, top=35, left=70, bottom=35, right=70):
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
    ], height_cm=3.8)
    body(doc, A1_INTEREST[1])
    figure_strip(doc, "traffic", "Traffic seen from my school bus",
                 [ASSETS / f"photo_traffic_{i}.jpg" for i in (1, 2, 3)], height_cm=2.4)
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
    ], height_cm=4.0)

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
    picture(doc, ASSETS / "report_expert_reply.png", 12.0)
    caption(doc, "expert", "Expert 1's reply of 12 July 2026, points 1 and 3")

    heading(doc, "Creative Thinking", before=4)
    body(doc, B1_CREATIVE[0])
    picture(doc, ASSETS / "report_graph_waiting.png", 14.0)
    caption(doc, "graph", "Average waiting time for each signal method (mean of ten seeds of 600 simulated seconds)")

    heading(doc, "Transfer", before=4)
    for text in B1_TRANSFER:
        body(doc, text)

    heading(doc, "ii) Explain how the ATL skill(s) was/were applied to help achieve their product")
    body(doc, B2_INTRO)
    heading(doc, "Self-management Skills", before=4)
    heading(doc, "Organization", before=4)
    for text in B2_ORGANIZATION:
        body(doc, text)
    heading(doc, "Affective", before=4)
    for text in B2_AFFECTIVE:
        body(doc, text)
    picture(doc, EVIDENCE_B / "B13_Godot_HUD.png", 8.5)
    caption(doc, "godot_first", "My first Godot version on 28 August: coloured blocks and a text panel")
    heading(doc, "Reflection", before=4)
    for text in B2_REFLECTION:
        body(doc, text)
    labelled_pair(doc, [
        ("Before: average of cars that had already left", ASSETS / "report_wait_before.png"),
        ("After: live average including cars still queued", ASSETS / "report_wait_after.png"),
    ], width_cm=8.0)
    caption(doc, "wait", "The live waiting time in Chaos before and after I changed what it counts")
    picture(doc, ASSETS / "report_drift_test_photo.png", 11.0)
    caption(doc, "drift", "The test that fails if the 3D view and the Python model use different arrival rates")

    # Criterion C -----------------------------------------------------------
    heading(doc, "Criterion C: Reflecting")
    heading(doc, "i) Explain the impact of the project on themselves or their learning", before=4)
    body(doc, C1_IMPACT[0])
    figure_row(doc, [
        ("engine", "The four steps of every simulated second (engine.py)", ASSETS / "report_engine_step.png"),
        ("final", "The final product: Peak traffic, fixed-time signals", ASSETS / "final_overview_peak.png"),
    ], height_cm=4.0)
    body(doc, C1_IMPACT[1])
    body(doc, C1_IMPACT[2])
    body(doc, C1_IMPACT[3])

    heading(doc, "ii) Evaluate the product based on the success criteria")
    heading(doc, "My Product and How I Created It", before=4)
    body(doc, C2_MADE[0])
    body(doc, C2_MADE[1])
    figure_row(doc, [
        ("heavy", "Trucks and buses", ASSETS / "final_close_heavy.png"),
        ("compare", "Compare all in Chaos", ASSETS / "report_compare_chaos_card.png"),
        ("start", "Your junction answer", ASSETS / "report_junction_answer.png"),
    ], height_cm=3.3)
    figure_row(doc, [
        ("layout", "The twelve turning paths", ASSETS / "report_junction_layout.png"),
        ("tester", "A friend trying the questions for the first time", ASSETS / "photo_tester.jpg"),
    ], height_cm=3.6)

    heading(doc, "Evaluating My Product", before=4)
    for text in C2_EVAL_INTRO:
        body(doc, text)
    eval_table = data_table(doc, EVAL_HEADERS, EVAL_ROWS, [3.0, 9.6, 4.4], split_rows=tuple(EVALUATION), size=11)
    for i, row in enumerate(eval_table.rows[1:], start=1):
        first = row.cells[0].text.strip()
        if not first.startswith(EVIDENCE_ROW):
            continue
        name = first[len(EVIDENCE_ROW):]
        merged = row.cells[0].merge(row.cells[2])
        for par in merged.paragraphs[1:]:
            par._p.getparent().remove(par._p)
        pic = merged.paragraphs[0]
        for r in list(pic.runs):
            r._r.getparent().remove(r._r)
        layout(pic, WD_ALIGN_PARAGRAPH.CENTER, before=3, after=3)
        for k, img_name in enumerate(EVAL_IMAGES[name]):
            img = ASSETS / img_name
            if not img.exists():
                img = EVIDENCE_B / img_name
            if k:
                pic.add_run("   ")
            pic.add_run().add_picture(str(img), height=Cm(3.2))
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
        "C(ii) evaluation table": [" ".join(r) for r in EVAL_ROWS if not r[0].startswith(EVIDENCE_ROW)],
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
