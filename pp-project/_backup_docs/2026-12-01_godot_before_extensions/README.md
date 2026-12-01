# PP Traffic Junction Sim — Godot MVP

Educational **3D** discrete-time traffic junction simulation for the IB MYP Personal Project.

This is a **generic four-approach signalised junction**, not a replica of a specific real-world signal. You set it up to match the traffic on a road you know, and it shows which of the three signal-timing methods gives the shortest wait for that traffic.

## Just want to run it? Use the standalone build
`../build/PP Traffic Junction Sim.exe` — double-click it. Nothing to install: no
Godot, no Python, no internet. The whole engine is inside the one file, which is
why it is 104 MB when the source is only about 140 KB.

Windows shows a "Windows protected your PC" box the first time, because the file
is not signed with a paid certificate. **More info → Run anyway.** See
`../build/HOW TO RUN.txt`.

## Requirements (only to open the source)
- [Godot 4.2+](https://godotengine.org/download) (Godot 4.x, Forward+)

## Open & run from source
1. Install Godot 4.
2. In Godot: **Import** → select this folder (`godot_traffic_sim/project.godot`).
3. Press **F5** (Run Project).

## Rebuilding the standalone .exe
The export settings are committed in `export_presets.cfg`, so the build is one
command once Godot's export templates are installed (Editor → Manage Export
Templates, about 1.2 GB):

```
godot --headless --path . --export-release "Windows Desktop"
```

That writes a single file to `../build/`. `binary_format/embed_pck` is on, so the
game data is inside the .exe rather than sitting beside it as a loose `.pck` that
someone could lose — the whole point was that it has to work as one file.

## Controls
| Input | Action |
|---|---|
| Right-mouse drag | Orbit camera around the junction |
| Scroll wheel | Zoom in / out |
| `1` / `2` / `3` | Strategy: fixed-time / queue-responsive / vehicle-actuated |
| `N` / `P` / `U` / `C` | Traffic: Normal / Peak / Uneven / Chaos |
| `B` | Cycle driver behaviour: Rule-following → Free-left → Realistic |
| `Space` | Pause / resume |
| `R` | Restart (new random seed) |
| Compare all (Compare card) | Same-seed 180-tick table of all three strategies |
| Your junction (SHOW row) | Show or hide the Your junction card |

Every one of those is also a button along the bottom of the screen, and the button
for the current setting stays held down — so nobody watching a demo has to be told
which keys to press, or guess what is currently selected.

## What’s included
- A **Your junction** card beside the 3D junction with three questions about a junction you know: how busy the busiest road gets, what drivers do at a red light, and how many trucks and buses there are. The answers set the same Traffic, Drivers and Fleet options as the controls bar, so the junction on screen changes as soon as an answer is picked. "Which signal works best here?" then runs all three methods on the same 10 seeds of 600 simulated seconds (the same test as the Python experiments), gives the result in a sentence, with average wait, cars per hour and time lost per hour for each method, and puts the best method on the junction. Time lost per hour is the average number of cars waiting, which by Little's law equals the car-hours of waiting per hour. **Watch** puts any of the three methods on the junction, and **Save picture** saves the screen with the answer to the Pictures folder. Changing the traffic, drivers or fleet afterwards takes the card back to the questions, because the answer was about a different junction.
- Cars that **spawn, queue up one behind the other, and drive through** on green (smooth motion — not teleporting)
- **Left, straight and right turns** on curved paths, so cars steer through the junction instead of only going straight on
- Arrow on each car's roof showing which way it intends to go — **left, straight or right** — so you do not have to remember a colour key
- **Driver behaviour modes**, so you can watch Rule-following (green-go / red-stop), Free-left (lefts on red with give-way), and Realistic (free left plus a few long-wait right jumps)
- **Cars never drive through each other** — they keep a gap in the queue, give way before entering the junction, and stop short of anything in the way
- Marked road layout: two-way carriageways wide enough to turn in, centre lines, stop lines, kerbs and three-aspect signal heads
- Realistic pacing (~0.45 real seconds per simulated second), with cars slowing for the turn and picking up speed on the way out
- Three signal strategies + **four** traffic levels, including a **Chaos** setting that puts more cars on the road than the junction can ever clear
- A readout built to be read: the two headline numbers are large, each approach gets a colour-coded queue bar next to its signal, and a live graph shows the average wait rising or falling as you change strategy mid-run. Every card is optional — use the SHOW buttons at the top (Your junction, Info, Queues, Results, Compare, Graph, Controls) so the junction itself stays visible. The camera moves so that the junction stays centred in the space between the cards. Wait is shown in simulated seconds. The live wait includes cars still in the queue, not only the ones that have already left. Compare all — same seed runs the three methods for 180 ticks on the same arrivals.
- Orbit camera so you can pan around the environment

## Turning and driver behaviour
India drives on the left, so every approach keeps to the left-hand lane. That is
what makes a left turn the easy one — it hugs the near corner and never crosses
oncoming traffic — while a right turn has to cut right across the opposing lane.
Right-turners therefore take an extra second to clear the stop line, and because
each approach is a single shared lane, they hold up the cars behind them.

Behaviour modes are separate from the traffic scenario: the scenario decides how
many cars arrive, the behaviour mode decides what they do on red. Press `B` while
watching the same scenario to see the difference.

- **Rule-following** — green goes, red waits. A left roof-arrow is a left turn on green, not a free left.
- **Free-left** — left turns may filter on red if the junction is clear. They give way to cars already in the box and wait for a gap (they are not sent after a timeout). Straight and right wait.
- **Realistic** — Free-left, plus about a third of right-turners who have already waited 25 seconds on red may jump once. Straight never on red. Not a recommendation.

## Chaos traffic
`C` sets arrivals to 0.40 vehicles per second per approach. One approach can only
discharge about 0.36, so **more cars arrive than can ever leave** and the queues
grow for as long as you leave it running. The "Demand" line in the corner turns red
and says so, rather than letting it look like an ordinary busy period.

Two things follow from that, both visible on screen:

- The roads are 400 m long so the queues have somewhere to go. Even so, a long
  Chaos run will outgrow them, and any car too far back to draw is reported as
  "+N off road" next to that approach's queue bar. It is still counted in every
  number — it just has nowhere to stand.
- Watch what queue-responsive does here. It switches as soon as the opposing queue
  is longer, and in Chaos that is immediately, so it flips at minimum green and
  wastes a quarter of its time on amber and all-red. It does **worse** than the
  dumb fixed timer. The graphs in `../traffic_sim/evidence/` show the same thing.

## Junction size
The junction box is 10.4 m across with lane centres 2.6 m either side of the
centreline. That is wider than it started out. Two movements count as crossing if
their paths pass within 3.4 m, so with the narrower lanes there was only 0.4 m
between "opposing cars passing normally" and "opposing cars giving way to each
other for no reason", and the turns were tight enough to look wrong.

## How cars avoid each other
Four rules, all in `scripts/main.gd`:

1. **Queueing.** Cars are not parked in fixed slots. Each one follows the car in
   front and stops 3.4 m behind it, braking as the gap closes.
2. **Giving way.** Before a car is let into the junction, its path is checked
   against the paths of every car that already has a claim on the box. The twelve
   possible paths are sampled once at startup and any two that pass within 3.4 m
   of each other are recorded as conflicting, so this works for free lefts and
   red-light jumpers too, not just for the signal phases.
3. **Holding the claim.** A car keeps its claim from the moment it is released
   until it is out the far side, not just while it is inside the box. This is the
   rule that took the longest to get right: the model can release a car while its
   picture is still well back up the road, and counting only the cars inside the
   junction let two cars on crossing paths both set off, meet in the middle, and
   stop dead for each other.
4. **Bodies never touch.** As a backstop, every car checks the spot it is about to
   move into against every other car body, using the same rectangle test the
   headless check uses. If the spot is taken, the car eases to a stop instead.

`scenes/overlap_check.tscn` proves it rather than assuming it: run

```
godot --headless --path . res://scenes/overlap_check.tscn
```

It steps every strategy x behaviour x seed combination at a fixed 60 frames a
second, under both Peak and Chaos traffic, does a rotated-rectangle overlap test on
every pair of cars every frame, and fails if any two cars touch, if a car leaves the
road, or if traffic stops moving. The seeds are fixed so a failure can be reproduced
— an earlier version picked its own traffic each run and a fault only showed up
every third run. Chaos is included because that is the hard case: it puts well over
a hundred cars on screen at once, which is when a weak rule would show.

Last run (see `../traffic_sim/evidence/overlap_check.txt`): 54 cases, 153 million
pairwise checks, **0 overlaps**, 0 cars off the road, closest approach 3.3 m between
cars 2.9 m long, 1749 cars driven right through, 203 of them having given way at the
stop line first, and no car stopped mid-crossing for longer than 0.3 s. Trucks and
buses are in the traffic, but the check still uses the car body size for them.

`scenes/screenshot.tscn` (run it **without** `--headless`) saves the pictures in
`../traffic_sim/evidence/`.

## Related Python tools (experiments / graphs)
Batch paired-seed experiments and Matplotlib graphs still live in:

`../traffic_sim/` (`run_experiments.py`, `plot_results.py`)

Use Godot for the visual product demo; use Python for fair comparison CSV/graphs.


## Demo tips (from parent driver interview, plus later product work)
- Switch **Normal / Peak / Uneven / Chaos** (`N` / `P` / `U` / `C`) so differences in queue balance and overload are obvious.
- Use **Compare all — same seed** rather than only tapping `1` / `2` / `3` (those keys restart the live run). The parent asked to see fixed-time against an adaptive signal.
- Watch the HUD for **queue length**, **wait time in seconds**, and **throughput** when the signal changes phase.
- Press `B` for **Realistic** driving (free lefts, plus a few right-turners who jump after a long red). I added turns myself; the parent listed turning vehicles as a reason not to treat a school sim as real traffic advice.
- Point out the **roof arrow** on a right-turning car at the front of a queue: it needs an extra second, and everyone behind it waits.

## Limitations
- Simplified educational model — not advice for real traffic control.
- Box cars / simple roads on purpose (MVP clarity).
- One shared lane per approach — no turn pockets, filter arrows or protected turn phases.
- Giving way is part of the picture, not the maths: the waiting times and throughput come from the model, which counts a car as gone the moment it is released, so a car giving way on screen is not charged for that time in the numbers. The Python experiments are the fair comparison; the 3D view is there to show what the numbers mean.
- The rule-breaking modes ignore the safety risk involved, so a lower waiting time in **Realistic** mode is not a reason to break traffic rules.
- No pedestrians or two-wheelers filtering through gaps.
- No AI, live maps, or multi-junction networks.
