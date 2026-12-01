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
    "cert", "interest", "traffic", "design", "sketch", "sc", "plan",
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
    "I have always been more interested in how a system works than in the answer it gives. "
    "This started in 2021, when I completed Harvard’s CS50 Introduction to Artificial "
    "Intelligence with Python, which included twelve projects and seven quizzes (Figure "
    "{cert}). Since then I have researched how AI agents learn by playing against themselves, "
    "with papers at an ICML workshop and EUMAS 2026, and I added a new environment to OpenSpiel, an open-source library of games for AI research. "
    "In school I also designed a fitness-tracking app, which taught me that how a system is "
    "designed changes how people use it.",

    "In my spare time I make YouTube videos that explain ideas from artificial intelligence in "
    "simple terms, such as Markov decision processes and Q-learning (Figure {interest}). Making "
    "these videos taught me that I only truly understand something when I can explain it to "
    "someone who has never seen it before. Through all of this, I noticed that I had only "
    "worked on the agent’s side. The worlds my agents lived in were turn-based games, where "
    "nothing happens until a player moves. I had never built a world that runs on a clock, "
    "moves many objects at the same time, uses randomness without making a comparison unfair, "
    "and produces numbers that can actually be trusted.",

    "That gap became real because of the traffic I see every day. My school bus "
    "used to take a direct route, but congestion pushed it onto a "
    "longer route with bad roads. Sitting in that traffic on the way to school (Figure "
    "{traffic}), I started to see a junction as exactly the kind of system from my videos. Cars "
    "arrive at random, a "
    "signal follows a rule every second, queues grow or shrink, and the result can be counted.",

    "I also noticed that the signals often did not seem to match how many cars were waiting on "
    "each road. Every road competes for a limited amount of green time, so a signal that suits "
    "its traffic might let the same junction move more cars without making the road bigger. I "
    "wanted to know whether a signal that reacts to traffic is always better than a fixed "
    "timer, or whether each road needs something different. The main question of my project "
    "is: **how can people find out which signal method their own road needs?**",
]

A1_LG = [
    "To answer this question, I needed a simulation that I could trust. I could already write "
    "Python for AI agents and turn-based games, but I had never programmed a discrete-time simulation, where time moves forward in fixed steps of one second. Every part of "
    "my learning goal comes from the junction: the vehicles are the entities, each simulated "
    "second is a state update, the traffic is the random arrivals, the signal methods are the "
    "rule-based decisions, and waiting time, queue length and throughput (how many cars get through) are the performance metrics. My learning goal is: **{LG}**",
]

A2_PRODUCT = [
    "My product lets people find out which signal method suits a road they know. My audience "
    "is anyone who does not program, for example my "
    "classmates, drivers who deal with the traffic on their road, and the viewers of my YouTube "
    "videos.",

    "The experiences in my personal interest shaped my product. My videos showed me that an idea only lands when the viewer can see it happen, and in my fitness-tracking app I left out adverts and extra features so that users could focus on their workout (Figure {design}). A program that only "
    "printed numbers would be hard for my audience to follow, so my junction is shown in 3D. The "
    "experiments and graphs are created in Python, and the 3D view lets my audience watch the "
    "queues build up and the signals change. In my sketch of the screen, the junction is in the "
    "middle and the results, a graph and a table of the three methods are on the right (Figure "
    "{sketch}). Beside the junction, the program asks three "
    "questions about a road the user knows, changes the junction to match and then says which "
    "signal method works best there.",

    "Every road has different traffic, so the signal method that works best on one road may not "
    "be the best on another. My product is a generic junction with 4 approaches and left-hand "
    "traffic, as in India, which the user sets up to match a road they know. Its traffic levels "
    "reflect what I see on my route: heavy, and often uneven between roads. I used the SMART "
    "criteria to set boundaries. My product is specific as there is only one junction with 3 methods and 3 measurements. The methods are fixed-time (each road gets green for a set time), queue-responsive (the longest queue gets green) and vehicle-actuated (a road stays green while cars keep arriving). The last two react to traffic, so I call them adaptive. It is measurable as all measurements are recorded in every run. It is "
    "achievable as there is only one junction. It is realistic as it is broken down into small "
    "steps. It is timely as it must be completed by 25th September 2026. "
    "My product goal is: **{PG}**",
]

A2_SC = [
    "I wrote my success criteria under the ACCESS FM headings. To make "
    "sure each criterion could be tested and was based on more than my own opinion, I used two "
    "kinds of research. I emailed Expert 1, a professor of computer science who researches "
    "artificial intelligence, to ask how I could compare the signal methods fairly (Figure {expert}, in Criterion B). I also read traffic engineering manuals and 2 studies that compared signal "
    "methods.",

    "Most of my criteria came from this research. To compare the signal methods fairly "
    "(Function), all 3 methods use the same random seeds. A seed is a number that fixes the "
    "random arrivals so the same traffic can be recreated. Expert 1 suggested using 10-20 "
    "seeds, because if one method gets “a lucky low-traffic draw” the comparison is pointless. "
    "The Federal Highway Administration states that delay, queues and throughput are basic measurements of how well a junction performs (“6.0 Recommended MOEs”), so these three numbers are always on screen "
    "(Aesthetics) and recorded in every run (Function). Both studies I read showed their "
    "methods side by side on the same traffic, so Compare all shows all 3 methods together "
    "(Customer).",

    "My success criteria are shown in Figure {sc}. There are 8 criteria, one for each "
    "ACCESS FM heading. Everything the simulation must do is combined into one "
    "Function criterion with 8 parts, from the order of each one-second step to how the 3 "
    "methods are compared fairly. I used numbers wherever I could, such as each traffic level "
    "as a percentage of the junction’s capacity, so that every criterion can be checked as met "
    "or not met. Each row states what the product must do, why, and how I will check it.",
]

A3_PLAN = [
    "I broke my product down into 11 main tasks and later added 2 more (Figure {plan}). Before "
    "starting on my product I researched discrete-time simulation and signal timing, and "
    "emailed Expert 1, who replied on 12th July. I planned to build the Python model in August "
    "and the 3D view, experiments and graphs in September. In the short term each "
    "sub-task was small enough to test on its own. For example, in task 4 I completed the "
    "fixed-time controller before starting the queue-responsive controller, because both "
    "adaptive methods are compared to fixed-time. The SC focused column links every task to "
    "the success criteria it works towards, and each of my 8 criteria is covered by at least "
    "one task.",
]

A3_CHANGES = [
    "The Reason for edits column records the changes I made while working. When my first 3D "
    "library (Ursina) only showed a white screen, I moved the 3D view to Godot and started it a "
    "week earlier than planned. On 10th September I added turning movements and driver modes "
    "as tasks 12 and 13, and fitted them into the same weeks as debugging and experiments so "
    "the end date did not change.",
]

B1_INTRO = (
    "For my learning goal I used three thinking skills: critical thinking to decide which results "
    "from my Python model I could trust, creative thinking to turn my guesses into experiments, "
    "and transfer to build the model from what I already knew. Arrivals, queues, signal timings, "
    "turns and driver behaviour all affect each other, so changing one part could change "
    "several others, and each skill helped me design and test the simulation with that in mind."
)

B1_CRITICAL = [
    "__Revise understanding based on new information and evidence:__ At the start I thought "
    "testing a signal method meant running it and checking whether the average wait was lower. "
    "Before emailing Expert 1 I had not considered that random arrivals could make this unfair. "
    "After his reply on 12th July (Figure {expert}) I realised that all methods must have "
    "“identical arrival sequences”, which means the same cars arrive at the same seconds. This "
    "changed how I saw my own results. A lower average meant nothing if one method had been "
    "given quieter traffic, because it could have been luck. I changed my testing so that all 3 "
    "methods use the same 10 seeds. In my research, randomness was part of how agents learned, but I had never used it to compare methods fairly in a real-life system, so this was one of the things I understood least at the start. I learnt that the results can only be as fair as the experiment.",

    "__Troubleshoot systems and applications:__ At one point the results from my model did not "
    "match what I expected, because vehicles seemed to be handled differently when they moved "
    "between queues. Instead of looking at the whole program at once, I split the 1 second step "
    "into smaller parts and checked how vehicles entered, waited in and left each queue. I "
    "counted the vehicles before and after each part. This showed me where a vehicle’s state "
    "was not being updated. I learnt that a simulation is not correct just because it runs "
    "without errors, and that each part has to be tested on its own.",

    "A strength of this was that I learnt to question what a number means before I trust it. A weakness was "
    "that I did not follow all of Expert 1’s advice. He also suggested including a warm up "
    "period at the start of each run and stating how spread out the results are. I did not "
    "include these so next time I will include them.",
]

B1_CREATIVE = [
    "__Make guesses, ask “what if” questions and generate testable hypotheses:__ While reading "
    "the studies I saw that actuated signals (signals that respond to traffic) performed better "
    "than fixed-time signals, but not by as much at a milder junction (Syla and Lala; "
    "Muraleedharan). From this I guessed that the adaptive methods would perform best when "
    "there was the most traffic. To test my guess I asked myself what if more cars arrived than "
    "could be cleared? This became my Chaos scenario. My guess was incorrect. "
    "Queue-responsive had an average waiting time of 72.6 seconds and fixed-time "
    "had 47.5 seconds (Figure {graph}a). Instead of ignoring the result, I wanted to know why. "
    "In Chaos, queue-responsive changed which road had green much more often than fixed-time. "
    "Every change adds a few seconds of amber and red light where no cars can move, so "
    "when all queues are long the method keeps changing and wastes green light. Being wrong was "
    "useful, because explaining it showed me how the methods actually behave. I also asked "
    "myself what if drivers do not wait for the green light? This became my 3 driver modes. "
    "Both adaptive methods still outperformed fixed-time in all 3 modes during Peak traffic "
    "(Figure {graph}b).",

    "A strength of this was that all my guesses became settings I could test. A weakness is "
    "that Chaos causes all 4 approaches to be overloaded so I never tested a junction with "
    "only 1 overloaded approach. Next time I will include this.",
]

B1_TRANSFER = [
    "__Transfer current knowledge to learning of new technologies:__ From school and CS50 I "
    "already knew Python, including classes. At first I wrote each signal method on its own, but I "
    "realised that this could make the methods treat vehicles differently, so the comparison "
    "would not be fair. I used what I knew about classes to make one shared Controller class "
    "(Python Software Foundation, “Classes”). The vehicles, queues and the 1 second step are "
    "the same for every method, and only the rule that chooses the next green is different. I "
    "learnt the parts that were new to me from the Python documentation, YouTube tutorials and "
    "trying things out. I used random seeds so that a run can be repeated with the same "
    "arrivals (Python Software Foundation, “random”), and Matplotlib to turn my results into "
    "graphs (“Grouped Bar Chart with Labels”).",

    "__Apply skills and knowledge in unfamiliar situations:__ To describe my traffic levels with "
    "numbers instead of words, I needed to know how many cars one road can clear under fixed-time control, "
    "so I used rates and percentages from maths. I then worked out what share of that each "
    "traffic level uses: Normal = 33%, Peak = 56%, Uneven (busiest road) = 78% and Chaos = "
    "111%. This meant I could say exactly how busy each level was instead of guessing.",

    "A strength of this was that when I added turning movements and driver modes on 10th "
    "September, I could change how vehicles behave without rewriting the whole simulation. A "
    "weakness was that the classes did not do all of the work. I still had to go back to the "
    "movement and queue code so that turning vehicles behaved the same under all 3 methods. "
    "Next time I will test each part of the 1 second step on its own as I write it.",
]

B2_INTRO = (
    "For my product goal I used self-management skills, which developed throughout the project. "
    "I also used thinking skills: critical thinking to check what my 3D view showed, and transfer "
    "to learn Godot."
)

B2_ORGANIZATION = [
    "__Plan short- and long-term assignments; meet deadlines:__ My long term plan was to create "
    "the Python model in August and the 3D view, experiments and graphs in September (Figure "
    "{plan}). Initially I was just following my plan. I completed the classes and 1 second "
    "loop of my model before doing any graphics. However, I used my plan to fit in changes. On "
    "10th September I decided to add turning movements 15 days before my deadline. I added 2 "
    "tasks but kept the end date the same. In the short term I dedicated some days to just "
    "doing experiments and some to just doing the 3D view. This meant that I did not get held up by a slow issue in Godot, and I had a working program by 20th September, 5 "
    "days before my deadline. My supervisor reviewed this plan on 26 August and agreed that it was "
    "realistic within the school timeline and had clear stages and milestones (Figure {checklist}).",

    "__Set goals that are challenging and realistic:__ Real traffic can be complex, "
    "and I could have added more "
    "junctions, live maps, pedestrians or AI controllers. However, this would have made my "
    "project larger without improving the comparison. My Size criterion helped me keep my "
    "project to one junction, 3 methods, 4 traffic levels, 3 driver modes and 3 measurements. "
    "I also listed what was out of scope (Figure {sc}). I chose to keep turning movements as it "
    "was challenging and I did not want to model a junction where all cars go straight. "
    "However, near the end I added trucks and buses which were not in my list. I did not note "
    "this as a change to my plan.",

    "A strength of this was that I was able to fit in 2 new tasks without changing my "
    "deadline. A weakness is that I let the audience trial slip to 30th September, after my "
    "deadline, so its feedback came too late to change the product. Next time I will plan it "
    "earlier.",
]

B2_AFFECTIVE = [
    "__Practise dealing with disappointment and unmet expectations:__ My first 3D library, "
    "Ursina, did not work. All I got was a blank white screen with a few dots. I was expecting "
    "to be able to create a scene with cars that I could move. Instead of changing my project, "
    "I kept my Python model, which already worked without any graphics, and only changed the "
    "library I was using. The next day I started again using Godot. Two days later I had cars "
    "which were colour blocks, working lights and a text panel (Figure {godot_first}).",

    "__Demonstrate persistence and perseverance:__ After this the issues were smaller but more "
    "frequent. Cars drove through each other and turned from anywhere, cutting across the "
    "grass. Once, two turning cars got stuck in the middle of the junction and the rest of the "
    "junction jammed behind them. Later, some cars were moving on a red light. I wanted the "
    "junction to behave like a real one, so I kept going until each issue was fixed. Instead "
    "of changing many things at once, I fixed one rule at a time and checked it worked before "
    "moving on. For example, cars cut across the grass because the junction box was too small, "
    "so I made the junction bigger and redesigned the turning paths (Figure {layout}, in Criterion C).",

    "A positive thing about this was that I only replaced the part that failed, so the rest of "
    "my project was not held up. A negative thing was that I was only checking that an issue was fixed by watching it, so next time I will write a test for each fix.",
]

B2_CRITICAL = [
    "__Recognize unstated assumptions and bias:__ Later, while watching Chaos in the 3D view, I "
    "saw cars waiting for what felt like minutes, but the average waiting time on screen stayed "
    "at 12.7 seconds (Figure {wait}). Making my videos taught me that I only understand "
    "something if I can explain it, and I could not explain this number. I looked into how it "
    "was calculated and found that it only counted cars that had left the junction. It assumed "
    "that every car had finished its journey, so the cars stuck in the longest queues, the ones "
    "I was watching, were not counted. I changed the live average to include cars still in the "
    "queues and kept the old average with a note stating it only counts completed journeys. The "
    "graphs in my experiment only show completed journeys, so I included both definitions in my "
    "Function criterion.",

    "A strength of this was that the live number on screen now matches what a viewer can see. "
    "A weakness was that I only found this during my final checks, so next time I will hand-check "
    "the live numbers in Chaos earlier.",
]

B2_REFLECTION = [
    "__Identify strengths and weaknesses of personal learning strategies (self-assessment):__ "
    "My strategy for the 3D view was to build something, watch it run and fix what I saw. A "
    "strength of this was that I noticed issues that a test would not have looked for. For "
    "example, I saw that the arrows on the roofs were switched between left and right for "
    "left-hand traffic. A weakness was that watching could not prove an issue was gone, as it "
    "might only show up in some modes or runs. One overlap in Free-left mode only showed up in "
    "about 1 in 3 runs. I realised I needed a test, not just a run that looked right. I created "
    "an automatic test that runs all signal methods and driver modes in both Peak and Chaos "
    "traffic and fails if two cars overlap. I fixed the seed so that the issue showed up every "
    "time. The test runs 54 cases: every signal method and driver mode, in Peak and Chaos, on 3 "
    "seeds each. During my final run there were no overlaps in those 54 cases, while 1,749 cars drove "
    "through the junction (Figure {overlap}). A negative thing is that it uses car-sized boxes, "
    "so trucks and buses are not being checked. Next time I would test all vehicle sizes.",
]

B2_TRANSFER = [
    "__Transfer current knowledge to learning of new technologies:__ Godot uses its own "
    "language, GDScript. I learnt it mainly from the Godot documentation (“Documentation”) and "
    "by trying things in the engine. Because I already knew Python, variables, functions, "
    "conditions and objects were easy to follow. The harder part was the ideas that only exist "
    "in Godot, such as nodes and scenes, the building blocks of a Godot project. I learnt these by building one part at a time and then "
    "adding it to the junction. I also started by recreating the 1 second step I already "
    "understood in Python, so I was only learning the language and not the logic at the same "
    "time. However, as there was no shared code between the 2 halves of my product, they "
    "drifted apart without me noticing. In Normal traffic, the 3D view was showing about 20% "
    "fewer cars than my experiments were testing. I used my knowledge of testing in Python to "
    "create a test that fails if the rates in the Godot script do not match the Python model "
    "(Figure {drift}).",

    "A strength of this was that I knew one language so I learnt the second quicker. A "
    "weakness is that the traffic rules are still duplicated in both Python and GDScript. Next "
    "time I will keep them in one file that both halves can read.",
]

C1_IMPACT = [
    "In my research, the game my agents played was given to me, and I trusted it. This project "
    "showed me how many ways a simulated world can be wrong while still looking right, and I now "
    "check the environment before I trust any result from it. "
    "Before doing this project I thought simulating a real-life system would mean creating a scene with cars "
    "appearing on the screen and being able to move them around. This is why the white screen "
    "in Ursina felt like such a setback. However, as I designed and tested my own model I "
    "realised that a simulation is applying rules in a certain order. It is only useful if you "
    "can justify the numbers. The 3D view (Figure {final}) is just a way to show these rules. Figure {engine} "
    "shows the four steps that my simulation goes through every second. This is now the part "
    "of my project that I understand best. Chaos helped me to realise the difference. When my "
    "hypothesis did not work I initially thought my code was incorrect. However I counted how often the green light switched between roads and saw where the time was being spent.",

    "This also changed how I test my own work. I used to trust that if something looked right "
    "on screen then it was correct. However now I create a test for anything that I would "
    "have to remember to test. For example, I test for the Godot rates drifting from the "
    "Python rates and cars overlapping. At the end of my project I had 46 automatic tests in "
    "my Python model and they all passed. I learnt this from my own mistakes and not from a "
    "tutorial so I will continue to do this.",

    "The project has also changed how I see the traffic on my way to school. Before, I saw "
    "congestion as one general problem. Now I notice how long one road stays queued, whether "
    "cars are waiting while another road is almost empty, and how the way people drive changes "
    "the flow. I now see that managing traffic is not about making every light change faster. "
    "It is about sharing the green time a junction has between its roads, while allowing for "
    "drivers who do not always do what you expect. I have also explained the difference "
    "between fixed-time and queue-responsive signals to people around me.",
]

C1_LEARNER = [
    "**Learner Profile:** At the start of my project I was a thinker and wanted to become a "
    "risk-taker. Adding turning movements 15 days before my deadline was the biggest risk in "
    "my project. This changed the paths, give way rules and all tests. I took this risk "
    "because a junction with no turning would not be the system I see on my way to school. I "
    "planned well so I could take this risk without changing my deadline. I also became a "
    "better communicator. Emailing Expert 1 was the first time I had asked an expert for advice on modelling a real-life system. I had to write the email several times to make my questions specific.",

    "**Global context:** My project relates to scientific and technical innovation. It cannot "
    "fix a real junction, but it lets people who know a road, such as the drivers who use it, "
    "find out which signal method suits the traffic there. It shows that if the "
    "longest queue is being reacted to, the waiting time can be worse once all queues are long, "
    "so one method does not suit every road. A parent I interviewed, who drives "
    "during peak hours, said they would trust a model like this “as a useful demonstration or "
    "starting point” but would not expect it to make real decisions about changing traffic. To "
    "me technical innovation on a small scale means that you can test your idea in a model, as "
    "long as you specify the limitations.",

    "**Future:** I will create automatic tests next time I program. I will also test earlier "
    "with my audience.",
]

C2_MADE = [
    "My product is a standalone Windows application. It is 104 MB in size and shows a generic 4 "
    "approach junction with left-hand traffic (Figure {final}). The user can select one of "
    "three signal methods. Fixed-time means each road will have green for a set period of "
    "time. Queue-responsive means whichever road has the longest queue will be given green. It "
    "has a minimum and maximum time. Vehicle-actuated means the road will stay green while "
    "cars arrive and will stop after a gap. The user can select one of four traffic levels and "
    "one of three driver modes. The user can also change the minimum green time and the "
    "proportion of cars, trucks and buses (Figure {heavy}). The screen shows the average "
    "waiting time in seconds, throughput, a bar showing the queue for each approach and an "
    "arrow on the roof of each vehicle showing where it is going. The Compare all button runs "
    "all three methods using the same seed and puts the results in a table (Figure {compare}). "
    "A card beside the junction asks three questions about a junction the user knows: how "
    "busy the busiest road gets, what drivers do at a red light and how many trucks and buses "
    "there are. Each answer changes the junction on the screen straight away. A button on the "
    "card then runs all three methods on the same 10 seeds of 600 simulated seconds. The card "
    "says in one sentence which method gives the shortest average wait and puts that method on "
    "the junction (Figure {start}). It also shows the throughput and the time lost per hour, which is the total number "
    "of hours that all vehicles together spend waiting in one hour. The answer can be saved as a picture. The camera keeps the junction in the middle of "
    "the space between the cards. "
    "A separate Python application runs all 360 experiments and creates graphs.",

    "I created this product step by step. First I created the Python model. This includes "
    "creating classes for vehicles, queues, signals and controllers. There is a 1 second loop, "
    "three measures and unit tests. Next I attempted to create the 3D view using Ursina. This "
    "didn’t work so I created a new 3D view using Godot. At first the cars were colour blocks "
    "with a text panel (Figure {godot_first}). I then made the cars move smoothly and keep a "
    "gap. Next I added turning paths. I made the junction larger so cars stay on the road when "
    "turning. I added give way rules (Figure {layout}). I then added Chaos, Compare all and a "
    "cleaner screen with large numbers and buttons. I made the lights and cars match. I made "
    "each driver mode follow its own rules. Then I added trucks and buses. These turn wider "
    "and slower. Finally I added the card with the three questions beside the junction and "
    "scaled the screen to fit a 1280 × 800 window. I exported the application as one file.",
]

C2_EVAL_INTRO = [
    "I evaluated my product against all rows of my success criteria (Figure {sc}). Firstly I "
    "tested it myself. Most criteria have quantitative evidence. I ran 360 paired-seed "
    "experiments, 46 automatic tests and a test to check for overlaps.",

    "Secondly I got feedback. "
    "Family members and people from my school commented on the product, and a friend who had "
    "never seen it tried the questions "
    "(Figure {tester}). I also "
    "interviewed a parent who drives in peak traffic. This told me what a non-programmer should see on the screen. On 30th "
    "September, after my deadline, two adults and one student who had never seen it tested the "
    "final version. Figure "
    "{eval} shows the result and reason for each criterion. The strongest evidence is "
    "from the experiments. I ran 360 experiments and no vehicles entered on a red light unless "
    "they were in a driver mode that allowed them to. Adaptive methods reduced the average "
    "waiting time by about 20-34% in Normal, Peak and Uneven traffic. In Chaos fixed-time was "
    "the best (Figure {graph}).",
]

C2_EVAL_OVERALL = (
    "Overall my product met 6 of my 8 success criteria fully, including all 8 parts of Function, "
    "and 2 partially (Customer and Size). My learning goal was achieved as I designed, programmed "
    "and tested a discrete-time simulation in Python. This includes entities for vehicles, updating states "
    "every second, random arrivals with fixed seeds, three rule-based controllers and three "
    "measures. All were tested using 46 automatic tests. My product goal was also achieved as "
    "the 3D application compares the three signal timing methods. It shows how much the "
    "waiting time, queue and throughput change. This can be viewed live, in Compare all or in "
    "the Your junction card. This answers the main question of my project: people can describe "
    "a road they know, watch the junction change to match it and see which method gives the "
    "shortest wait there. My "
    "results show why this is needed, as a signal that reacts to traffic does not always work "
    "better than a fixed timer. In Chaos, fixed-time gave the shortest wait. "
    "The main thing I would improve is how clearly the product explains itself. "
    "I create videos to explain my ideas, and the Your junction card is meant to do the same job so "
    "that I do not have to be there to explain. My three testers showed that it does not yet do "
    "this for adults, who found the terms, the capacity percentages and the Chaos result "
    "confusing. The first thing I would do is rewrite these in everyday words and add one "
    "sentence explaining why fixed-time can win in Chaos. After that, I would let the user enter how many "
    "vehicles arrive on each "
    "road instead of choosing one of four traffic levels, so that the answer fits one road more "
    "closely."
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
    ["8. Paired-seed experiments", "Ten seeds for every method, traffic level and driver mode", "Function", "12 Sep", "16 Sep", "Completed", "Grew to 360 runs after driver modes were added"],
    ["9. Comparison graphs", "Labelled Matplotlib graphs", "Function, Materials", "16 Sep", "18 Sep", "Completed", "-"],
    ["10. Start screen and audience feedback", "Start screen with three questions and the limits; three viewers try the program; README limits", "Customer, Safety", "18 Sep", "22 Sep", "Delayed", "Not done in this week; three first-time users tested the final version on 30 Sep"],
    ["11. Final polish and package", "Export the .exe; HOW TO RUN note; README tools list", "Environment, Cost", "22 Sep", "25 Sep", "Completed", "The .exe was first exported on 20 Sep"],
    ["12. Turning movements (added 10 Sep)", "Left, straight and right paths; longer service for right turns; roof arrows", "Function", "10 Sep", "12 Sep", "Completed", "Added because a junction where every car goes straight is not the system I wanted to model"],
    ["13. Driver modes (added 10 Sep)", "Rule-following, Free-left and Realistic on a separate random stream", "Function, Safety", "10 Sep", "12 Sep", "Completed", "Added with turns and kept separate from traffic levels"],
]

EVAL_HEADERS = ["Success criterion", "Result and reason", "What could have been done differently",
                "Evidence in this report"]
EVALUATION = {
    "A — Aesthetics": [
        "Met. The junction, the signal colours, the chosen strategy, traffic level and driver mode, a queue bar for each approach, the average wait in seconds, the throughput and the roof arrows are visible at the same time, each card can be hidden, and hovering a control names it. The screen follows the layout of my sketch (Figure {sketch}), except that the questions are in a card beside the junction instead of a pop-up. The camera keeps the junction in the space between the cards, and the screen is scaled so that all of it fits in a 1280 × 800 window.",
        "Test it on a screen smaller than 1280 × 800."],
    "C — Cost": [
        "Met. Python, Matplotlib and Godot are free, so the product cost Rs 0 to build and costs nothing to run.",
        "Nothing; free tools were enough for every part."],
    "C — Customer": [
        "Partly met. The Your junction card beside the junction asks three questions in everyday words, changes the junction to match and says which method works best. However, the people who commented before this card was added could only use the settings and Compare all after I explained the screen, and said nothing told them where to start or what makes each method different. Hovering over a method’s button now says how it decides, and hovering over a word in a card says what it means. A friend tried the questions while they were still a pop-up (Figure {tester}) and reached the answer without help. The trial planned for 18 to 22 September only happened on 25 November, with two adults and one student using the final version. All three found where to start, but both adults were confused by queue-responsive and throughput, could not relate 56% of capacity to real traffic and thought fixed-time winning in Chaos was an error, and one assumed Realistic was the recommended mode. The student understood most of it.",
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
        "7. Metrics: Every run stores the average wait, queue length and throughput, with the wait split by turn. In the final version the live wait includes queued cars and the graphs use finished trips. Until my final checks the live wait left out queued cars (Figure {wait}), so this part was only met at the end.\n"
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
EVIDENCE = {
    "A — Aesthetics": "Figures {sketch}, {final}, {heavy} and {compare}:",
    "C — Cost": "Figures {engine} (Python), {graph} (Matplotlib) and {godot_first} (Godot)",
    "C — Customer": "Figures {tester} and {start}; the 25 November results in this row",
    "E — Environment": "Figure {final}: the exported program running",
    "S — Size": "Figure {sc} (scope list); Figures {heavy} and {layout}",
    "S — Safety": "Figure {start} (the card’s limit statement); the quotes in this row",
    "F — Function": "Figures {expert}, {wait}, {graph}, {drift}, {engine}, {layout} and {compare}",
    "M — Materials": "Figures {engine}, {graph} and {final}",
}
EVAL_ROWS = [[name, *cells, EVIDENCE[name]] for name, cells in EVALUATION.items()]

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
        style_run(lab.add_run(text), 10, bold=True)
        pic = layout(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=0, keep_next=True)
        pic.add_run().add_picture(str(path), width=Cm(width_cm))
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
    float_figure(doc, "cert", "My CS50 AI certificate (name hidden)", 5.2,
                 path=ASSETS / "report_cs50_certificate.png")
    body(doc, A1_INTEREST[0])
    float_figure(doc, "interest", "My YouTube video explaining reinforcement learning", 5.2,
                 path=ASSETS / "report_youtube_frame.png", side="left", drop_pt=58)
    for text in A1_INTEREST[1:3]:
        body(doc, text)
    figure_strip(doc, "traffic", "Traffic seen from my school bus (number plates blurred)",
                 [ASSETS / f"photo_traffic_{i}.jpg" for i in (1, 2, 3)], height_cm=2.8)
    for text in A1_INTEREST[3:]:
        body(doc, text)
    heading(doc, "My Learning Goal", before=4)
    for text in A1_LG:
        body(doc, text)

    heading(doc, "ii) State an intended product and develop appropriate success criteria for the product")
    heading(doc, "My Product", before=4)
    body(doc, A2_PRODUCT[0])
    float_figure(doc, "design", "Three screens from my fitness-tracking app design project", 6.0,
                 path=ASSETS / "report_fitness_collage.png", side="left")
    body(doc, A2_PRODUCT[1])
    float_figure(doc, "sketch", "My sketch of the screen", 9.0, path=ASSETS / "photo_sketch.jpg", drop_pt=28)
    body(doc, A2_PRODUCT[2])

    heading(doc, "My Success Criteria", before=4)
    for text in A2_SC:
        body(doc, text)
    data_table(doc, SC_HEADERS, SC_ROWS, [2.2, 6.0, 5.7, 3.1], split_rows=("F — Function",), size=9)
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
    caption(doc, "expert", "Expert 1's reply of 12 July 2026, points 1 and 3 (names blurred)")
    body(doc, B1_CRITICAL[1])
    body(doc, B1_CRITICAL[2])

    heading(doc, "Creative Thinking", before=4)
    body(doc, B1_CREATIVE[0])
    picture(doc, ASSETS / "report_graph_waiting.png", 15.5)
    caption(doc, "graph", "Average waiting time for each signal method (mean of ten seeds of 600 simulated seconds)")
    body(doc, B1_CREATIVE[1])

    heading(doc, "Transfer", before=4)
    for text in B1_TRANSFER:
        body(doc, text)

    heading(doc, "ii) Explain how the ATL skill(s) was/were applied to help achieve their product")
    body(doc, B2_INTRO)
    heading(doc, "Self-management Skills", before=4)
    heading(doc, "Organization", before=4)
    float_figure(doc, "checklist", "My supervisor's check of my plan, 26 August 2026", 6.4,
                 path=ASSETS / "report_supervisor_plan_check.png")
    for text in B2_ORGANIZATION:
        body(doc, text)
    heading(doc, "Affective", before=4)
    float_figure(doc, "godot_first", "My first Godot version on 28 August: coloured blocks and a text panel", 7.4,
                 path=EVIDENCE_B / "B13_Godot_HUD.png")
    body(doc, B2_AFFECTIVE[0])
    body(doc, B2_AFFECTIVE[1])
    body(doc, B2_AFFECTIVE[2])
    heading(doc, "Thinking Skills", before=4)
    heading(doc, "Critical Thinking", before=4)
    body(doc, B2_CRITICAL[0])
    labelled_pair(doc, [
        ("Before: average of cars that had already left", ASSETS / "report_wait_before.png"),
        ("After: live average including cars still queued", ASSETS / "report_wait_after.png"),
    ], width_cm=8.0)
    caption(doc, "wait", "The live waiting time in Chaos before and after I changed what it counts")
    body(doc, B2_CRITICAL[1])
    heading(doc, "Transfer", before=4)
    body(doc, B2_TRANSFER[0])
    picture(doc, ASSETS / "report_drift_test_photo.png", 12.5)
    caption(doc, "drift", "The test that fails if the 3D view and the Python model use different arrival rates")
    body(doc, B2_TRANSFER[1])

    # Criterion C -----------------------------------------------------------
    heading(doc, "Criterion C: Reflecting")
    heading(doc, "i) Explain the impact of the project on themselves or their learning", before=4)
    float_figure(doc, "engine", "The four steps of every simulated second in my Python engine (engine.py)", 7.8,
                 path=ASSETS / "report_engine_step.png")
    body(doc, C1_IMPACT[0])
    body(doc, C1_IMPACT[1])
    float_figure(doc, "final", "The final product: Peak traffic, fixed-time signals, Rule-following drivers",
                 8.0, path=ASSETS / "final_overview_peak.png", side="left")
    body(doc, C1_IMPACT[2])
    for text in C1_LEARNER:
        body(doc, text)

    heading(doc, "ii) Evaluate the product based on the success criteria")
    heading(doc, "My Product and How I Created It", before=4)
    float_figure(doc, "heavy", "Trucks and buses at the junction; the roof arrows show where each vehicle is going", 7.4,
                 path=ASSETS / "final_close_heavy.png")
    body(doc, C2_MADE[0])
    figure_pair(doc, [
        ("compare", "Compare all in Chaos: the three methods on the same seed for 180 simulated seconds",
         ASSETS / "report_compare_chaos_card.png", 10.2),
        ("start", "The Your junction card’s answer for Peak traffic, Rule-following drivers and almost all cars",
         ASSETS / "report_junction_answer.png", 6.8),
    ], height_cm=6.8)
    float_figure(doc, "layout", "The twelve turning paths in the 3D view", 4.2,
                 path=ASSETS / "report_junction_layout.png")
    body(doc, C2_MADE[1])

    heading(doc, "Evaluating My Product", before=4)
    body(doc, C2_EVAL_INTRO[0])
    float_figure(doc, "tester", "A friend trying the questions for the first time", 5.6,
                 path=ASSETS / "photo_tester.jpg")
    body(doc, C2_EVAL_INTRO[1])
    eval_table = data_table(doc, EVAL_HEADERS, EVAL_ROWS, [2.25, 8.15, 3.6, 3.0], split_rows=("F — Function",), size=10)
    for row in eval_table.rows[1:]:
        if row.cells[0].text.startswith("A —"):
            pic = layout(row.cells[3].add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=3, after=0)
            pic.add_run().add_picture(str(ASSETS / "report_aesthetics_collage.png"), width=Cm(2.3))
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
        "B(ii) product goal ATL": [B2_INTRO, *B2_ORGANIZATION, *B2_AFFECTIVE, *B2_CRITICAL, *B2_TRANSFER],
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
