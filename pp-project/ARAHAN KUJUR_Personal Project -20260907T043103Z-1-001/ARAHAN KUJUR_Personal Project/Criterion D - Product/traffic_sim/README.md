# Traffic Junction Simulation (IB MYP Personal Project)

Educational discrete-time simulation of a **generic four-approach signalised junction**, used to find which of three signal-timing methods suits each level of traffic. It is **not** a replica of any specific real-world signal.

## Tools used (Cost = Rs 0)
- **Godot 4** — 3D visual simulation (orbit camera, spawning cars, signal lights)
- **Python 3** — paired-seed experiments + unit tests
- **Matplotlib** — labelled comparison graphs

All are free/open-source.

## What it compares
**Strategies:** `fixed-time`, `queue-responsive`, `vehicle-actuated`  
**Scenarios:** Normal, Peak (≥1.5× Normal), Uneven (one approach ≥2× lightest), Chaos (past capacity)  
**Driver behaviour:** Rule-following, Free-left, Real-world  
**Metrics:** average waiting time (s), average queue length, throughput (veh/hour), plus waiting time split by turning movement

## How much traffic the junction can actually take
Under fixed-time signals the cycle is 58 s and the average vehicle needs 1.2 s to
clear the stop line, so one approach can discharge roughly **0.36 vehicles per
second**. Every scenario is set relative to that number, which is what makes them
mean something rather than just being "a bit busier":

| Scenario | Arrivals per approach | Busiest approach | What it shows |
|---|---|---|---|
| Normal | 0.12 | 33% of capacity | Free-flowing |
| Peak | 0.20 | 56% | Busy but coping |
| Uneven | 0.28 on one arm | 78% | One arm overloaded, three quiet |
| Chaos | 0.40 | 111% | **Past capacity** — queues grow all run |

Chaos is deliberately oversaturated: more cars arrive than the junction can ever
release, so the queues grow for as long as the run lasts and the average wait
depends on how long you run for. That is the point of it, but it means Chaos
numbers should be compared with each other, not with the other three scenarios.

### The finding that surprised me
In Normal, Peak and Uneven the adaptive strategies beat fixed-time, which is what
I expected. **In Chaos they lose.** Queue-responsive averages about 73 s of waiting
against fixed-time's 47 s, and pushes 11% fewer cars through.

The reason is in the controller: it switches phase when the opposing queue is longer
than the current one, once minimum green has passed. When every queue is permanently
long that condition is true almost immediately, so it switches at the 12 s minimum
instead of running a full green. Its cycle collapses to 32 s, of which 8 s is amber
and all-red — 25% of the time wasted on changeovers, against 14% for fixed-time.
Chasing the longest queue stops working when every queue is the longest.

## Turning movements and driver behaviour
Cars do not all go straight on. Each arrival is given a movement — **left**,
**straight** or **right** (25 / 55 / 20 by default). India drives on the left, so
a right turn has to cut across oncoming traffic and takes an extra second to
clear the stop line. There are no separate turning lanes, so a right-turner at
the front of the queue holds up the cars behind it.

Driver behaviour is a separate setting from the traffic scenario:

| Mode | What drivers do on red |
|---|---|
| Rule-following | Green goes, red waits. Left turns still happen, but only on green. Nobody enters on red. |
| Free-left | Left turns may filter on red if the box is clear. They give way; they do not go after a timeout. Straight and right wait for green. |
| Real-world (Realistic in the 3D demo) | Free lefts as above, plus about 35% of right-turners who have already waited 25 seconds on red may jump once. Straight never on red. |

The same seed gives the same arrivals and the same turn intentions in all three
modes, so the only thing that changes is how closely drivers obey the signal.
See `docs/tick_order.md`.

The same seed gives the same arrivals and the same turn intentions in all three
modes, so the only thing that changes is how closely drivers obey the signal.
See `docs/tick_order.md`.

## Visual product (Godot) — use this for demos
The quickest route is the standalone build: double-click
`../build/PP Traffic Junction Sim.exe`. It needs nothing installed — not even
Godot — because the engine is packed inside the one file.

To open the source instead:
```bash
# Install Godot 4 from https://godotengine.org/download
# Open folder: ../godot_traffic_sim/
# Press F5 to run
```
See [`../godot_traffic_sim/README.md`](../godot_traffic_sim/README.md).

Controls: right-drag orbit, scroll zoom, `1/2/3` strategy, `N/P/U/C` traffic level, `B` driver behaviour, Space pause, R restart, Compare all — same seed. Everything is also on clickable buttons. Wait is in simulated seconds. SHOW cards include Compare.

## Optional 2D fallback (no install beyond Python)
```bash
python view_tk.py
```

## Experiments + graphs (Python)
```bash
python -m pip install -r requirements.txt
python run_experiments.py
python plot_results.py
python plot_layout.py
python -m unittest discover -s tests -v
```
Outputs: `evidence/results.csv`, labelled PNGs, seed list.

## Junction layout
The Python model has no coordinates — it only counts queues. The lane geometry
belongs to the Godot demo, but a copy of it lives in `sim/junction_layout.py` so
it can be tested: `tests/test_junction_geometry.py` checks that every approach
really does keep to the left, that a movement called "left" really turns left,
that going straight on does not change lane, that a right turn crosses the
opposing lane while a left turn does not, and that the whole body of a turning
car — not just the line it drives along — stays on the tarmac. Some of those
tests read the constants straight out of `main.gd`, so the diagram and the demo
cannot drift apart. `python plot_layout.py` draws all twelve movements to
`evidence/junction_layout.png`.

The collision avoidance itself is checked on the Godot side, because that is
where the cars actually move: see `evidence/overlap_check.txt`.

## Keeping the demo and the experiments honest
The arrival rates exist twice — in `sim/scenarios.py` for the experiments and in
`godot_traffic_sim/scripts/traffic_sim.gd` for the 3D demo — because the two halves
do not share code. They had quietly drifted apart: the demo was running Normal at
0.10 while the graphs used 0.12, so the thing being shown was about 20% quieter
than the thing being measured. `tests/test_scenario_rates.py` now reads the
GDScript and compares every number, and also checks that the 0.36 capacity figure
really does follow from the signal timings in `sim/config.py`.

## Arrival-rate table
`evidence/arrival_rates.txt`, regenerated by `run_experiments.py` — it used to be
written by hand, which is how it ended up describing three scenarios after a
fourth had been added.

## Limitations (Safety / ethics)
- Simplified educational model only — **not advice for real traffic control**.
- Generic junction geometry; not calibrated to a named real signal.
- One shared lane per approach: turning movements are modelled, but separate turn
  pockets, filter arrows and protected turn phases are not.
- The rule-breaking modes only include free lefts and right-turners jumping after
  a long red wait. They ignore the safety risk of doing this, so a lower waiting
  time in Realistic / "Real-world" mode is **not** a recommendation to break
  traffic rules.
- Pedestrians, buses, two-wheelers filtering through gaps, and road conditions
  are not modelled.
- Cars giving way to each other in the Godot demo is part of the picture only.
  The waiting times and throughput come from this model, which counts a car as
  gone the moment the signal releases it.
- No personal data is collected.

## Tick order / controller rules
See `docs/tick_order.md` and `docs/controller_rules.md`.
