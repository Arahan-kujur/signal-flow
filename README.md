# Signal Flow

**Which traffic light suits your road?** A 3D simulation of a four-approach junction (left-hand traffic) that compares three signal-timing methods on waiting time, queue length and throughput.

- **Fixed-time:** each road gets green for a set time
- **Queue-responsive:** the longest queue gets green, within a minimum and maximum
- **Vehicle-actuated:** a road stays green while cars keep arriving

Made as an MYP Personal Project.

## Download

Get the Windows app from the [Releases](../../releases) page. It is one `.exe` that runs offline with nothing to install. See `HOW TO RUN.txt`.

## What's in here

| Folder | Contents |
|---|---|
| `traffic_sim/` | Python discrete-time model: one-second steps, paired random seeds, experiments, graphs and tests |
| `godot_traffic_sim/` | Godot 4 project for the 3D app |
| `report/` | Project report and bibliography (PDF) |

## Key results

- Across 360 paired-seed runs, the adaptive methods cut average waiting by about 20–34% in normal, peak and uneven traffic.
- **Tipping point:** sweeping traffic from 10% to 120% of capacity, queue-responsive is worse than a plain timer at every level from **60%** upwards (95% confidence intervals apart from 70%).
- A fixed-time signal timed with **Webster's method** is the best of all four methods once traffic passes **85%** of capacity.

![Tipping point](traffic_sim/evidence/further/tipping_point.png)

## Running the Python model

```bash
cd traffic_sim
pip install matplotlib
python run_experiments.py    # 360 paired-seed runs -> evidence/results.csv
python plot_results.py       # graphs in evidence/
python further_analysis.py   # tipping-point sweep, 95% CIs, Webster timing
python -m pytest -q          # 52 tests
```

## The app

- **Your junction:** answer three questions about a road you know, or type in cars per minute for each road, and see which method gives the shortest wait.
- **Compare all:** all three methods on the same traffic, side by side.
- **Race:** all three methods running live on the same cars.

Open `godot_traffic_sim/` in Godot 4.7 to edit or export. Headless checks:

```bash
godot --headless --path godot_traffic_sim res://scenes/overlap_check.tscn
godot --headless --path godot_traffic_sim --script res://scripts/extension_check.gd
```

This is a simplified educational model of a generic junction. It is not advice for real traffic control.

## Full project files

`pp-project/` holds the whole Personal Project working folder: planning documents, research, success criteria, product plan and timeline, Criterion A–C documents, report drafts and backups, poster files and the scripts used to build them.

To protect other people, the expert, supervisor and coordinator are named only by role, unblurred screenshots of their emails are left out, and other students' exemplar reports and IB-copyrighted guides are not included. Files over GitHub's 100 MB limit (the app builds) are on the Releases page instead.
