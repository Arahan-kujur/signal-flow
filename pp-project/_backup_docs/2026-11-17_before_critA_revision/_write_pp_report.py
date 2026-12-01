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
    "interest", "design", "proposal", "smart", "checklist", "sc", "plan",
    "expert", "wait", "graph", "drift",
    "godot_first", "overlap",
    "engine", "final", "heavy", "layout", "compare", "eval",
]
F = {key: n for n, key in enumerate(FIGURES, start=1)}


def fill(text: str) -> str:
    return text.format(LG=LG, PG=PG, **F)


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------

A1_LG = [
    "I have always enjoyed Computer Science. I enjoy learning how real life systems are created "
    "and why they work in the way that they do. In my spare time I watch videos on programming "
    "and look at open source projects to see how other people structure their code. I also "
    "create YouTube videos explaining technical concepts in simple terms (Figure {interest}). I "
    "learnt through creating these videos that I can only truly understand something if I can "
    "explain it to somebody who does not know it.",

    "The second link was a design project I completed in school. I designed an app to track "
    "fitness with no adverts or extra features so users could focus on their workout (Figure "
    "{design}). This showed me that how I design a system will affect how it will be used. I "
    "had basic knowledge of Python from school, such as loops, lists, functions and simple "
    "classes. However, I had not created a program to run a clock, track many objects and "
    "output data that I would need to justify.",

    "My topic came from the traffic I experience. I live near Varthur in East Bengaluru and my "
    "school bus used to take a direct route but due to congestion it now takes a longer route "
    "with bad roads. I was thinking about how a junction is a system. Cars arrive, the signal "
    "decides who can go and there is a queue which can be measured. My initial idea was to "
    "reduce the congestion using Q-learning (a type of reinforcement learning - my video topic "
    "in Figure {interest}). An agent would control the signal and learn when to change it by "
    "updating a Q-table of states, actions and rewards. I sent three versions of my Personal "
    "Project proposal to the coordinator between 23-30 April. However, my coordinator rejected "
    "all three. She commented on my Q-learning version: “Very complex topic. Too much to "
    "learn.” She listed what I would need to understand, such as Q-table updates and "
    "exploration vs exploitation, and said there was “no clarity how simulation will be made” "
    "(Figure {proposal}). In my first meeting with my supervisor I discussed my learning goal "
    "and product goal. My learning goal still included AI, making it too complex for the time "
    "I had. I realised I was trying to create something that can learn without knowing how to "
    "create a simulation. I simplified my learning goal to focus on the simulation. My "
    "learning goal is: **{LG}**",
]

A2_PRODUCT = [
    "After deciding on my learning goal, I considered whether I would create a simple programme "
    "to output results and graphs using Python, or a more complex programme with a 3D view of "
    "the junction. My audience is my supervisor and classmates. Most of them cannot read code "
    "so a simple programme with only numerical outputs would be difficult to follow. I decided "
    "to create the more complex option. The experiments and graphs are created using Python. "
    "The 3D view allows my audience to visually see how the queues build up and the signals "
    "change.",

    "Initially I wanted to create a model of the junction near Varthur that my bus passes. "
    "However, on 25th August I realised that there is no signal at this junction so I could not "
    "compare different signal timing methods. I created a generic junction with 4 approaches "
    "and left-hand traffic as in India. I still included Varthur as the reason for my project. "
    "I used the SMART criteria to create boundaries (Figure {smart}). My product is specific "
    "as there is only one junction with 3 methods and 3 measurements. It is measurable as all "
    "measurements are recorded each run. It is achievable as there is only one junction. It is "
    "realistic as it is broken down into small steps. It is timely as it needed to be completed "
    "by the school deadline of 25th September 2026. My product goal is: **{PG}**",
]

A2_SC = [
    "I created success criteria using the ACCESS FM headings from the samples provided by the "
    "school. To ensure my criteria are testable, I researched using two methods. To test my "
    "simulation I emailed Expert 1 (a professor of computer science researching artificial "
    "intelligence) asking how I could fairly compare the signal methods (Figure {expert}). I "
    "also researched traffic engineering manuals and 2 studies comparing signal methods.",

    "Most of my criteria came from my research. To fairly compare the signal methods (Function "
    "criterion), all 3 methods will use the same random seeds. A seed is a number used to fix "
    "the random arrivals so the same traffic can be recreated. Expert 1 suggested using 10-20 "
    "seeds. If one method has “a lucky low-traffic draw” the comparison will be pointless. To "
    "keep the simulation looking good (Aesthetics criterion) the waiting time, queue length and "
    "throughput will be displayed. The Federal Highway Administration state that delay, queues "
    "and throughput are basic measurements of how well a junction performs. To ensure all "
    "methods are compared (Customer criterion), Compare all will show all 3 methods side by "
    "side on the same traffic. Both studies I read displayed their results this way.",

    "My criteria changed throughout the project. My initial draft was returned on 29th July as "
    "it was not in the correct format for a Personal Project. I added justifications and ways "
    "to test each criterion. However, my supervisor still marked them as Revise on 26th August "
    "(Figure {checklist}). I changed vague wording to numbers, such as the percentage capacity "
    "of each traffic level. In my second meeting with my supervisor I had too many individual "
    "Function criteria so I combined them into one criterion with sub-criteria. On 10th "
    "September I added 2 more sub-criteria for turning movements and driver modes. My final "
    "criteria are shown in Figure {sc}. There are 9 ACCESS FM criteria and 16 rows as there "
    "are 8 sub-criteria in the Function criterion. Each row states what the product must do, "
    "why and how I will test it.",
]

A2_PLAN = [
    "I broke my product down into 11 main tasks. Later, I added 2 more (Figure {plan}). Before "
    "starting on my product I researched. I looked up discrete-time simulation and signal "
    "timing. I emailed Expert 1 and received a response on 12th July. Overall my product would "
    "be created in August (Python model) and September (3D view, experiments and graphs). "
    "However, my initial plan took me into October so I condensed my plan to fit within the "
    "school timeline. In the short term each sub-task was small enough to test individually. "
    "For example, in task 4 I completed the fixed time controller before starting on the queue "
    "responsive controller. This is because both adaptive methods are compared to the fixed "
    "time controller. Each task has success criteria it is working towards.",

    "There were 4 changes to my plan. On 25th August my first 3D library (Ursina) was just a "
    "white screen. The next day I started on the 3D view using a different engine (Godot). "
    "This meant I started a week earlier than planned. Also on 25th August I realised there is "
    "no signal at the Varthur junction so task 3 finished with a generic junction. On 10th "
    "September I added turning movements and driver modes (tasks 12 & 13). I fitted these in "
    "during the same weeks as debugging and experiments so the end date did not change. "
    "Finally, my audience trial was not completed during 18-22 September so my Customer "
    "criterion was only tested later using comments from people trying my programme.",
]

B1_INTRO = (
    "In my third supervisor meeting I discussed ATL skills. I had mentioned 4 skills in my 2 "
    "goals. I narrowed it down to 1 category per goal. My learning goal is best suited to "
    "thinking skills as most of designing and testing the simulation was deciding what "
    "results to trust. I used all 3 thinking clusters."
)

B1_CRITICAL = [
    "__Revise understanding based on new information and evidence:__ Before emailing Expert 1 I "
    "had not considered that using random arrivals could make the comparison unfair. However, "
    "after receiving his response on 12th July (Figure {expert}) I realised that all methods "
    "must have “identical arrival sequences”. This means the same cars arrive at the same "
    "seconds. Each step of the simulation must have the arrivals first, then the signal "
    "update, then measurement. I realised that if the average was lower it meant nothing "
    "unless they were using the same traffic. This could have been due to luck. I adapted my "
    "testing to use the same 10 seeds for all 3 methods. I also made sure the 4 parts of each "
    "1 second step were in the correct order. This was part of my learning goal (testing). I "
    "learnt that the results can only be as fair as the experiment.",

    "__Recognize unstated assumptions and bias:__ Later on whilst creating the 3D view I "
    "realised there was a problem with my numbers. In Chaos (more cars arrive than can be "
    "cleared) the queues kept increasing but the average waiting time on screen remained at "
    "12.7 seconds (Figure {wait}). I looked into how the number was calculated and realised it "
    "only counted cars that had left the junction. It assumed that all cars had completed "
    "their journey so cars stuck in the longest queues were not counted. I adapted my live "
    "average to include cars in the queues. I also included the old average with a note "
    "stating it was only for completed journeys. The graphs in my experiment only show "
    "completed journeys so I included both definitions in my Function criterion.",

    "A strength of this was that I learnt to question what the numbers mean. A weakness was "
    "that I did not follow all of Expert 1’s advice. He also suggested including a warm up "
    "period at the start of each run and stating how spread out the results are. I did not "
    "include these so next time I will include them.",
]

B1_CREATIVE = [
    "__Make guesses, ask “what if” questions and generate testable hypotheses:__ Whilst reading "
    "the studies I realised that actuated signals (signals that respond to traffic) performed "
    "better than fixed time signals however not by as much in a milder junction (Syla and "
    "Lala; Muraleedharan). I guessed that the adaptive methods would perform best when there "
    "was the most traffic. I asked myself what if there were more cars arriving than could be "
    "cleared? This became my Chaos scenario with 111% capacity. My guess was incorrect. Over "
    "10 seeds, queue responsive had an average waiting time of 72.6 seconds and fixed time had "
    "an average of 47.5 seconds (Figure {graph}a). I looked into why by counting how many times "
    "the phase changed. The phase changes every time the green light changes to the other "
    "road. In one run of Chaos queue responsive changed 34 times whereas fixed time only "
    "changed 20 times. Every time the phase changes there is 4 seconds of amber and red light "
    "where no cars can move. When all queues are long the method constantly changes wasting "
    "green light. I also asked myself what if drivers do not wait for the green light? This "
    "became my 3 driver modes. Both adaptive methods still outperformed fixed time in all 3 "
    "modes during Peak traffic (Figure {graph}b).",

    "A strength of this was that all my guesses became settings I could test. A weakness is "
    "that Chaos causes all 4 approaches to be overloaded so I never tested a junction with "
    "only 1 overloaded approach. Next time I will include this.",
]

B1_TRANSFER = [
    "__Transfer current knowledge to learning of new technologies:__ I used classes from school "
    "to model each vehicle as an object. Each vehicle has an approach, movement and waiting "
    "time. Each controller is also a class with the same update method. This means the engine "
    "can run any method. When I changed to using Godot for my 3D view I learnt the language "
    "(GDScript) by recreating the 1 second step. As there was no shared code between the 2 "
    "halves of my product they became disconnected. The 3D view was running at 0.10 vehicles "
    "per second for Normal traffic whilst my experiments were using 0.12. This meant what I was "
    "showing was approximately 20% quieter. I used my knowledge of testing in Python to create "
    "a test that will read the rates from the Godot script. If they do not match the Python "
    "model it will fail (Figure {drift}).",

    "__Apply skills and knowledge in unfamiliar situations:__ To create the 4 traffic levels I "
    "needed to know how many cars can be cleared per approach. I used maths to calculate this "
    "using rates and percentages. In fixed time each road has 26 seconds of green light in a "
    "60 second cycle. Cars take on average 1.2 seconds to cross as right turns take 2 seconds "
    "instead of 1. This means 26 / 1.2 / 60 ≈ 0.36 cars per second per approach. I divided "
    "each arrival rate by 0.36 to find out what percentage of capacity each level was. Normal "
    "= 33%, Peak = 56%, Uneven (busiest approach) = 78% and Chaos = 111%. I have another test "
    "to ensure this number still comes from the signal timings.",

    "A strength of this was that I knew one language so I learnt the second quicker. A "
    "weakness is that the traffic rules are still duplicated in both Python and GDScript. Next "
    "time I will keep them in one file that both halves can read.",
]

B2_INTRO = (
    "For my product goal I used self-management skills. I used all 3 clusters and these "
    "developed throughout the project. Initially I was mainly following my plan. However, by "
    "the end I was using my plan to fit in changes."
)

B2_ORGANIZATION = [
    "__Plan short- and long-term assignments; meet deadlines:__ My long term plan was to create "
    "the Python model in August and the 3D view, experiments and graphs in September (Figure "
    "{plan}). Initially I was just following my plan. I completed the classes and 1 second "
    "loop of my model before doing any graphics. However, I used my plan to fit in changes. On "
    "10th September I decided to add turning movements 15 days before my deadline. I added 2 "
    "tasks but kept the end date the same. In the short term I dedicated some days to just "
    "doing experiments and some to just doing the 3D view. This meant that I did not get held "
    "up by a slow issue in Godot. This meant I had a working programme by 20th September, 5 "
    "days before my deadline.",

    "__Set goals that are challenging and realistic:__ The traffic in Bengaluru can be complex. "
    "I could have added more junctions, live maps, pedestrians or AI controllers. However, this "
    "would have made my project larger without improving the comparison. My Size criterion "
    "helped me keep my project to one junction, 3 methods, 4 traffic levels, 3 driver modes "
    "and 3 measurements. I also listed what was out of scope (Figure {sc}). I chose to keep "
    "turning movements as it was challenging. I did not want to model a junction where all "
    "cars go straight. However, near the end I added trucks and buses which were not in my "
    "list. I did not note this as a change to my plan.",

    "A strength of this was that I was able to fit in 2 new tasks without changing my "
    "deadline. A weakness is that I let the audience trial slip. This would have tested my "
    "Customer criterion. Next time I will plan this earlier.",
]

B2_AFFECTIVE = [
    "__Practise dealing with disappointment and unmet expectations:__ On 25th August I had a "
    "very bad day. I discovered that there was no traffic light at the Varthur junction. This "
    "made me feel like the whole project was pointless. My first 3D library, Ursina, did not "
    "work. All I got was a blank white screen with a few dots. I was expecting to be able to "
    "create a scene with cars that I could move. I considered changing the project. Instead, I "
    "broke down the issues into two parts. I kept the idea of comparing the different signal "
    "methods as it still makes sense to do this at a generic junction. I changed the library I "
    "was using. The next day I started again using Godot. Two days later I had cars which were "
    "colour blocks, working lights and a text panel (Figure {godot_first}).",

    "__Demonstrate persistence and perseverance:__ After this the issues were smaller but more "
    "frequent. The cars were jumping between positions instead of moving. They were also "
    "driving off the road when turning. Later, some cars were moving on a red light. The issue "
    "with cars turning was because the junction box was too small so they were cutting across "
    "the grass. I made the junction bigger and redesigned the turning paths (Figure {layout}). "
    "I was now fixing one rule at a time and checking it worked.",

    "A positive thing about this was that I did not restart my project on my worst day. A "
    "negative thing was that I was only checking that the issue was fixed by watching it, "
    "which leads onto my next skill.",
]

B2_REFLECTION = [
    "__Identify strengths and weaknesses of personal learning strategies (self-assessment):__ "
    "My strategy for the 3D view was to create something and watch it run. This meant that I "
    "could see any issues. A positive thing about this was that I could see any issues that I "
    "would not have seen during testing. For example, I saw that the arrows on the roof were "
    "switched between left and right when watching cars in a left-hand traffic junction. A "
    "negative thing is that I cannot be sure that the issue has been fixed. The issue may not "
    "have shown up in all modes or runs. To overcome this I created an automatic test. This "
    "runs all signal methods and driver modes in both Peak and Chaos traffic. If two cars "
    "overlap then it will fail. In my first version the traffic was random and the issue with "
    "Free-left mode was only showing up in about 1 in 3 runs. I fixed this by setting the seed "
    "so that the issue would show up every time. During my final run there were no overlaps in "
    "54 cases, while 2,499 cars drove through the junction (Figure {overlap}). A negative thing "
    "is that it uses car-sized boxes, so trucks and buses are not being checked. Next time I "
    "would test all vehicle sizes.",
]

C1_IMPACT = [
    "Before doing this project I thought a simulation would mean creating a scene with cars "
    "appearing on the screen and being able to move them around. This is why the white screen "
    "in Ursina felt like such a setback. However, as I designed and tested my own model I "
    "realised that a simulation is applying rules in a certain order. It is only useful if you "
    "can justify the numbers. The 3D view is just a way to show these rules. Figure {engine} "
    "shows the four steps that my simulation goes through every second. This is now the part "
    "of my project that I understand best. Chaos helped me to realise the difference. When my "
    "hypothesis did not work I initially thought my code was incorrect. However I counted the "
    "number of phase changes and saw where the time was being spent.",

    "This also changed how I test my own work. I used to trust that if something looked right "
    "on screen then it was correct. However now I create a test for anything that I would "
    "have to remember to test. For example, I test for the Godot rates drifting from the "
    "Python rates and cars overlapping. At the end of my project I had 46 automatic tests in "
    "my Python model and they all passed. I learnt this from my own mistakes and not from a "
    "tutorial so I will continue to do this.",
]

C1_LEARNER = [
    "**Learner Profile:** In my ideation I said I am a thinker and want to become a "
    "risk-taker. Adding turning movements 15 days before my deadline was the biggest risk in "
    "my project. This changed the paths, give way rules and all tests. I took this risk "
    "because a junction with no turning would not be the system I see on my way to school. I "
    "planned well so I could take this risk without changing my deadline. I also became a "
    "better communicator. Emailing Expert 1 was the first time I had emailed an expert outside "
    "school. I had to write the email several times to make my questions specific.",

    "**Global context:** My project relates to scientific and technical innovation. When I "
    "showed my product to the Personal Project coordinator she asked how it helps anybody. I "
    "couldn’t think of a good answer. However, I now know it does not solve the traffic issues "
    "at Varthur. It shows that if the longest queue is being reacted to, the waiting time can "
    "be worse once all queues are long. Expert 2 (a parent who drives through east Bengaluru "
    "during peak hours) said they would trust a model like this “as a useful demonstration or "
    "starting point” but would not expect it to make real decisions about changing traffic. To "
    "me technical innovation on a small scale means that you can test your idea in a model, as "
    "long as you specify the limitations.",

    "**Future:** I will create automatic tests next time I programme. I will also test earlier "
    "with my audience. I would also like to go back to my original idea of having a learning "
    "signal. I now have a reasonable way to test if it really is better.",
]

C2_MADE = [
    "My product is a standalone Windows application. It is 104MB in size and shows a generic 4 "
    "approach junction with left-hand traffic (Figure {final}). The user can select one of "
    "three signal methods. Fixed time means each road will have green for a set period of "
    "time. Queue responsive means whichever road has the longest queue will be given green. It "
    "has a minimum and maximum time. Vehicle actuated means the road will stay green whilst "
    "cars arrive and will stop after a gap. The user can select one of four traffic levels and "
    "one of three driver modes. The user can also change the minimum green time and the "
    "proportion of cars, trucks and buses (Figure {heavy}). The screen shows the average "
    "waiting time in seconds, throughput, a bar showing the queue for each approach and an "
    "arrow on the roof of each vehicle showing where it is going. The Compare all button runs "
    "all three methods using the same seed and puts the results in a table (Figure {compare}). "
    "A separate Python application runs all 360 experiments and creates graphs.",

    "I created this product in seven steps. First I created the Python model. This includes "
    "creating classes for vehicles, queues, signals and controllers. There is a 1 second loop, "
    "three measures and unit tests. Next I attempted to create the 3D view using Ursina. This "
    "didn’t work so I created a new 3D view using Godot. At first the cars were colour blocks "
    "with a text panel (Figure {godot_first}). I then made the cars move smoothly and keep a "
    "gap. Next I added turning paths. I made the junction larger so cars stay on the road when "
    "turning. I added give way rules (Figure {layout}). I then added Chaos, Compare all and a "
    "cleaner screen with large numbers and buttons. I made the lights and cars match. I made "
    "each driver mode follow its own rules. Finally I added trucks and buses. These turn wider "
    "and slower. I exported the application as one file.",
]

C2_EVAL_INTRO = (
    "I evaluated my product against all rows of my success criteria (Figure {sc}). Firstly I "
    "tested it myself. Most criteria have quantitative evidence. I ran 360 paired seed "
    "experiments, 46 automatic tests and a test to check for overlaps. Secondly I got feedback. "
    "People commented on the product and the coordinator asked how it helps. I also "
    "interviewed Expert 2. This told me what a non-programmer should see on the screen. Figure "
    "{eval} shows the result, reason and evidence for each criterion. The strongest evidence is "
    "from the experiments. I ran 360 experiments and no vehicles entered on a red light unless "
    "they were in a driver mode that allowed them to. Adaptive methods reduced the average "
    "waiting time by about 20-34% in Normal, Peak and Uneven traffic. In Chaos fixed time was "
    "the best (Figure {graph})."
)

C2_EVAL_OVERALL = (
    "Overall my product met 14 out of 16 rows of my success criteria fully and 2 partially "
    "(Customer and Size). My learning goal was achieved as I designed, programmed and tested a "
    "discrete-time simulation in Python. This includes entities for vehicles, updating states "
    "every second, random arrivals with fixed seeds, three rule based controllers and three "
    "measures. All were tested using 46 automatic tests. My product goal was also achieved as "
    "the 3D application compares the three signal timing methods. It shows how much the "
    "waiting time, queue and throughput change. This can be viewed live or in Compare all. The "
    "main thing I would improve is the first minute of use. I create videos to explain my "
    "ideas but my product requires me to be there to explain. This could be fixed by adding a "
    "start screen explaining the junction. This would take the user straight to Compare all. "
    "This is the first thing I would change."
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
    ["1. Confirm scope and success criteria", "1.1 Fix the three methods and the out-of-scope list", "Size, Safety", "28 Jul", "31 Jul", "Completed", "Criteria returned on 29 Jul; revised again after the 26 Aug checklist"],
    ["2. Design the simulation", "2.1 Fix the order of one time step; 2.2 Define vehicle, queue, signal and controller classes", "Function, Materials", "4 Aug", "12 Aug", "Completed", "-"],
    ["3. Build the core model (no graphics)", "3.1 Arrivals, queue on red, move on green, exit", "Function", "13 Aug", "25 Aug", "Completed", "25 Aug: no signal at the Varthur junction, so the junction became generic"],
    ["4. Three signal controllers", "4.1 Fixed-time; 4.2 Queue-responsive; 4.3 Vehicle-actuated", "Function", "26 Aug", "2 Sep", "Completed", "-"],
    ["5. Traffic levels", "Normal, Peak, Uneven and Chaos as shares of capacity", "Function, Size", "2 Sep", "4 Sep", "Completed", "-"],
    ["6. 3D view and controls", "6.1 Labels for method, traffic level, queues and measures; pause and restart", "Aesthetics, Customer, Materials", "4 Sep", "10 Sep", "Completed", "Started early in Godot on 26 Aug after Ursina failed on 25 Aug"],
    ["7. Check measures and debug", "Hand-check wait, queue and throughput", "Function, Time", "10 Sep", "14 Sep", "Completed", "-"],
    ["8. Paired-seed experiments", "Ten seeds for every method, traffic level and driver mode", "Function", "12 Sep", "16 Sep", "Completed", "Grew to 360 runs after driver modes were added"],
    ["9. Comparison graphs", "Labelled Matplotlib graphs", "Function, Materials", "16 Sep", "18 Sep", "Completed", "-"],
    ["10. Audience feedback", "Three viewers try the program; README limits", "Customer, Safety", "18 Sep", "22 Sep", "Delayed", "Not done in this week; viewer comments came later"],
    ["11. Final polish and package", "Export the .exe; HOW TO RUN note", "Environment, Time", "22 Sep", "25 Sep", "Completed", "The .exe was first exported on 20 Sep"],
    ["12. Turning movements (added 10 Sep)", "Left, straight and right paths; longer service for right turns; roof arrows", "Function", "10 Sep", "12 Sep", "Completed", "Added because a junction where every car goes straight is not the system I wanted to model"],
    ["13. Driver modes (added 10 Sep)", "Rule-following, Free-left and Realistic on a separate random stream", "Function, Safety", "10 Sep", "12 Sep", "Completed", "Added with turns and kept separate from traffic levels"],
]

EVAL_HEADERS = ["Success criterion", "Result and reason", "What could have been done differently", "Evidence"]
EVALUATION = {
    "A — Aesthetics": [
        "Met at full screen. The junction, the signal colours, the chosen strategy, traffic level and driver mode, a queue bar for each approach, the average wait in seconds, the throughput and the roof arrows are visible at the same time, each card can be hidden, and hovering a control names it. In the default 1280 × 800 window the right-hand cards run off the screen.",
        "Scale the cards to fit the default window, and test it on a smaller screen.",
        "Figures {final}, {heavy} and {compare}"],
    "C — Cost": [
        "Met. Python, Matplotlib and Godot are free, so the product cost Rs 0 to build and costs nothing to run.",
        "Nothing; free tools were enough for every part.",
        "README tools list"],
    "C — Customer": [
        "Partly met. Viewers could change the settings and use Compare all only after I explained the screen. They said it was confusing when it opened, because nothing tells a first-time viewer what the junction is or where to start. The audience trial planned for 18 to 22 September did not happen in that week.",
        "Add a start screen that explains the junction in two sentences and leads to Compare all, then test it with three first-time viewers.",
        "Viewer comments; Figure {plan}"],
    "E — Environment": [
        "Met. One 104 MB .exe runs offline on Windows with nothing installed: no Python, no Godot, no internet and no login.",
        "Test it on a school computer as well as my own laptop.",
        "HOW TO RUN.txt"],
    "S — Size": [
        "Partly met. The product stayed one four-approach junction and every listed feature was finished. However, near the end I added trucks and buses, although this criterion lists buses as out of scope.",
        "Record any addition as a plan deviation and update this criterion before starting it.",
        "feature_checklist.txt"],
    "S — Safety": [
        "Met. The program has no personal-data inputs, and HOW TO RUN states that it is “a simplified educational model, not advice for real traffic control” and that a lower wait in the Realistic mode “is not a recommendation to break a red light”.",
        "Show the same limits on a start screen inside the program, where every viewer sees them.",
        "HOW TO RUN.txt; README"],
    "F — Function (tick order)": [
        "Met. Every simulated second runs arrivals, the signal update, vehicle movement and then the measures, in that order, and all 360 experiment runs finished without a crash.",
        "Add a test that fails if the order of the four steps ever changes.",
        "Figure {engine}; results.csv"],
    "F — Function (vehicles)": [
        "Met. Vehicles queue on red, move on green and leave by their exit. In 360 runs no vehicle entered on red unless its driver mode allowed it, and the overlap check found 0 overlaps in 54 cases.",
        "Extend the overlap check to truck and bus sizes.",
        "Figure {overlap}; overlap_check.txt"],
    "F — Function (turns)": [
        "Met. Turns are split 25/55/20, a right turn takes two seconds to clear the stop line instead of one, and every vehicle has a roof arrow. In Peak with fixed-time, right turns waited 13.8 s against 12.5 s for straight.",
        "Test turn splits other than 25/55/20.",
        "Figure {heavy}; turning-movement graph"],
    "F — Function (driver modes)": [
        "Met. The three modes are chosen separately from the traffic level, and the screen counts free lefts and right turns on red. Rule-following drivers made 0 free lefts and 0 red right turns in 120 runs.",
        "Use one name for the third mode: it is “real-world” in Python and “Realistic” in the 3D view.",
        "Figure {graph}b; on-screen red-light counts"],
    "F — Function (strategies)": [
        "Met. The viewer can choose fixed-time, queue-responsive or vehicle-actuated control, and all three share one minimum green, which the viewer can change.",
        "Test more than one fixed-time plan, because every fixed-time run used the same green time.",
        "Figure {final}"],
    "F — Function (traffic levels)": [
        "Met. Normal, Peak, Uneven and Chaos use the written rates (33, 56, 78 and 111 percent of capacity), can all be selected, and a test checks that the 3D view uses the same rates.",
        "Add a level where only one approach is overloaded.",
        "arrival_rates.txt; Figure {drift}"],
    "F — Function (metrics)": [
        "Met. results.csv records the average wait, queue length and throughput of every run, with the wait split by turn. The live wait includes queued cars and the graphs use finished trips, but the live wait was only corrected in the final checks.",
        "Hand-check the live numbers in Chaos earlier, not only in the final checks.",
        "results.csv; Figures {wait} and {graph}"],
    "F — Function (fair comparison)": [
        "Met. Every method ran on the same ten seeds for each traffic level and driver mode (360 runs), and the same seed keeps the same turning choices in every mode. Compare all runs the three methods on one seed for 180 seconds.",
        "Add the warm-up period and the spread of results that Expert 1 recommended.",
        "seeds.txt; Figure {compare}"],
    "M — Materials": [
        "Met. Python runs the experiments and the 46 tests, Matplotlib draws the labelled graphs, and Godot shows the 3D view and exports the standalone program.",
        "Keep the traffic rules in one file shared by Python and Godot so they cannot drift apart.",
        "Figures {drift} and {engine}; README"],
    "Time / Quality": [
        "Met. The program, Compare all and the labelled graphs were working by 25 September 2026, with crash-free runs. One error was found in the final checks: the live average in Chaos did not count queued cars (Figure {wait}).",
        "Run the audience trial in its planned week, so problems like this appear earlier.",
        "Figure {plan}; build folder"],
}
if list(EVALUATION) != [row[0] for row in SC_ROWS]:
    raise ValueError("the evaluation rows must match the success criteria rows in Criterion A")
EVAL_ROWS = [[name, *cells] for name, cells in EVALUATION.items()]

# ---------------------------------------------------------------------------
# Bibliography (separate file)
# ---------------------------------------------------------------------------

BIB_PRIMARY = [
    "Expert 1. Written interview by email about testing a traffic signal simulation. 12 July 2026.",
    "Expert 2. Personal interview about traffic congestion near Varthur, east Bengaluru. 26 Aug. 2026.",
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
    so an unsplittable first row can leave the header alone at the bottom of a page.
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
    heading(doc, "i) Declaration of Learning Goal and Link to Personal Interest", before=4)
    heading(doc, "My Learning Goal", before=4)
    float_figure(doc, "interest", "My YouTube video explaining reinforcement learning", 6.0,
                 path=ASSETS / "report_youtube_frame.png")
    body(doc, A1_LG[0])
    float_figure(doc, "design", "Three screens from my fitness-tracking app design project", 6.0,
                 path=ASSETS / "report_fitness_collage.png", side="left")
    body(doc, A1_LG[1])
    float_figure(doc, "proposal", "The coordinator's reply to my Q-learning proposal (names blurred)", 7.2,
                 path=ASSETS / "report_coordinator_reply.png", drop_pt=24)
    body(doc, A1_LG[2])

    heading(doc, "ii) Declaration of Product and Relevant Success Criteria")
    heading(doc, "My Product", before=4)
    body(doc, A2_PRODUCT[0])
    float_figure(doc, "smart", "The Specific and Measurable rows of my SMART goal sheet", 9.0,
                 path=ASSETS / "report_smart_rows.png")
    body(doc, A2_PRODUCT[1])

    heading(doc, "Success Criteria", before=4)
    body(doc, A2_SC[0])
    float_figure(doc, "checklist", "Extract from my supervisor's checklist of 26 August 2026 (name blurred)", 7.6,
                 path=ASSETS / "report_checklist_extract.png")
    body(doc, A2_SC[1])
    body(doc, A2_SC[2])
    data_table(doc, SC_HEADERS, SC_ROWS, [2.2, 6.0, 5.7, 3.1], size=9)
    caption(doc, "sc", "My success criteria")

    heading(doc, "Product Plan", before=4)
    for text in A2_PLAN:
        body(doc, text)
    data_table(doc, PLAN_HEADERS, PLAN_ROWS, [2.55, 3.45, 2.5, 1.4, 1.4, 2.15, 3.55])
    caption(doc, "plan", "My product plan")

    # Criterion B -----------------------------------------------------------
    heading(doc, "Criterion B: Applying Skills")
    heading(doc, "i) Explanation of how ATL Skills were used to help achieve the learning goal.", before=4)
    body(doc, B1_INTRO)

    heading(doc, "Thinking Skills", before=4)
    heading(doc, "Critical Thinking", before=4)
    body(doc, B1_CRITICAL[0])
    picture(doc, ASSETS / "report_expert_reply.png", 13.0)
    caption(doc, "expert", "Expert 1's reply of 12 July 2026, points 1 and 3 (names blurred)")
    body(doc, B1_CRITICAL[1])
    label(doc, "Before: average of cars that had already left")
    picture(doc, ASSETS / "report_wait_before.png", 14.0, before=0)
    label(doc, "After: live average including cars still queued")
    picture(doc, ASSETS / "report_wait_after.png", 14.0, before=0)
    caption(doc, "wait", "The live waiting time in Chaos before and after I changed what it counts")
    body(doc, B1_CRITICAL[2])

    heading(doc, "Creative Thinking", before=4)
    body(doc, B1_CREATIVE[0])
    picture(doc, ASSETS / "report_graph_waiting.png", 16.5)
    caption(doc, "graph", "Average waiting time for each signal method (mean of ten seeds of 600 simulated seconds)")
    body(doc, B1_CREATIVE[1])

    heading(doc, "Transfer", before=4)
    body(doc, B1_TRANSFER[0])
    picture(doc, ASSETS / "report_drift_test_photo.png", 15.0)
    caption(doc, "drift", "The test that fails if the 3D view and the Python model use different arrival rates")
    body(doc, B1_TRANSFER[1])
    body(doc, B1_TRANSFER[2])

    heading(doc, "ii) Explanation of how ATL Skills were used to help achieve the product goal.")
    body(doc, B2_INTRO)
    heading(doc, "Self-management Skills", before=4)
    heading(doc, "Organization", before=4)
    for text in B2_ORGANIZATION:
        body(doc, text)
    heading(doc, "Affective", before=4)
    float_figure(doc, "godot_first", "My first Godot version on 28 August: coloured blocks and a text panel", 7.4,
                 path=EVIDENCE_B / "B13_Godot_HUD.png")
    body(doc, B2_AFFECTIVE[0])
    body(doc, B2_AFFECTIVE[1])
    body(doc, B2_AFFECTIVE[2])
    heading(doc, "Reflection", before=4)
    float_figure(doc, "overlap", "Summary of the last automatic overlap check", 8.0,
                 path=ASSETS / "report_overlap_check.png")
    body(doc, B2_REFLECTION[0])

    # Criterion C -----------------------------------------------------------
    heading(doc, "Criterion C: Reflecting")
    heading(doc, "i) Explain the impact of the project on you/your learning", before=4)
    float_figure(doc, "engine", "The four steps of every simulated second in my Python engine (engine.py)", 7.8,
                 path=ASSETS / "report_engine_step.png")
    body(doc, C1_IMPACT[0])
    body(doc, C1_IMPACT[1])
    picture(doc, ASSETS / "final_overview_peak.png", 16.0)
    caption(doc, "final", "The final product running Peak traffic with fixed-time signals and Rule-following drivers")
    for text in C1_LEARNER:
        body(doc, text)

    heading(doc, "ii) Evaluate your product against the success criteria.")
    heading(doc, "My Product and How I Created It", before=4)
    float_figure(doc, "heavy", "A bus and two trucks at the junction; the roof arrows show where each vehicle is going", 7.4,
                 path=ASSETS / "final_close_heavy.png")
    body(doc, C2_MADE[0])
    float_figure(doc, "layout", "The twelve turning paths, drawn from the layout numbers the 3D view uses", 5.6,
                 path=ASSETS / "report_junction_layout.png")
    body(doc, C2_MADE[1])
    picture(doc, ASSETS / "report_compare_chaos_card.png", 12.5)
    caption(doc, "compare", "Compare all in Chaos: the three methods on the same seed for 180 simulated seconds")

    heading(doc, "Evaluating My Product", before=4)
    body(doc, C2_EVAL_INTRO)
    data_table(doc, EVAL_HEADERS, EVAL_ROWS, [2.55, 7.05, 3.8, 3.6])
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
        "A(i) learning goal": A1_LG,
        "A(ii) my product": A2_PRODUCT,
        "A(ii) success criteria": A2_SC,
        "A(ii) plan": A2_PLAN,
        "B(i) learning goal ATL": [B1_INTRO, *B1_CRITICAL, *B1_CREATIVE, *B1_TRANSFER],
        "B(ii) product goal ATL": [B2_INTRO, *B2_ORGANIZATION, *B2_AFFECTIVE, *B2_REFLECTION],
        "C(i) impact": [*C1_IMPACT, *C1_LEARNER],
        "C(ii) product and how I made it": C2_MADE,
        "C(ii) evaluation text": [C2_EVAL_INTRO, C2_EVAL_OVERALL],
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
