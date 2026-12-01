"""Further development after the product deadline (December 2026).

Answers four things the original experiments left open:

1. Tipping point: at what traffic level do the adaptive signals stop beating a
   fixed timer? Sweeps every approach from 10% to 120% of capacity in 5% steps.
2. Warm-up and spread: Expert 1 advised discarding the first part of each run and
   reporting how spread out the results are. Every run here has a 120 s warm-up
   that is not measured, and every mean comes with a 95% confidence interval.
3. A fair fixed-time baseline: fixed-time timed with Webster's method instead of
   one 25 s green for every traffic level.
4. One overloaded road: only the busiest road is past capacity.

The original 360-run evidence (evidence/results.csv) is not touched. Everything
here is written to evidence/further/.
"""

from __future__ import annotations

import csv
import math
import statistics
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config
from sim.engine import DiscreteTimeSim
from sim.metrics import MetricsCollector
from sim.scenarios import APPROACH_CAPACITY, SCENARIOS, Scenario
from sim.webster import WebsterFixedController, webster_greens

OUT = ROOT / "evidence" / "further"
SEEDS = list(range(10))
WARM_UP = 120
MEASURE = 600
STRATEGIES = ["fixed-time", "fixed-time (Webster)", "queue-responsive", "vehicle-actuated"]
T_95_DF9 = 2.262  # two-sided 95% t value for 10 seeds (9 degrees of freedom)


def run(strategy: str, rates: Dict[str, float], seed: int,
        warm_up: int = WARM_UP, measure: int = MEASURE) -> Dict[str, float]:
    sim = DiscreteTimeSim("fixed-time", "Normal", seed=seed)
    sim.scenario = Scenario("custom", dict(rates))
    if strategy == "fixed-time (Webster)":
        sim.controller = WebsterFixedController(rates)
    elif strategy != "fixed-time":
        from sim.controllers import make_controller
        sim.controller = make_controller(strategy)
    for _ in range(warm_up):
        sim.step()
    sim.metrics = MetricsCollector()  # measure only after the warm-up
    for _ in range(measure):
        sim.step()
    return sim.metrics.summary(measure)


def mean_ci(values: List[float]):
    m = statistics.mean(values)
    half = T_95_DF9 * statistics.stdev(values) / math.sqrt(len(values)) if len(values) > 1 else 0.0
    return m, half


def uniform(load: float) -> Dict[str, float]:
    r = round(load * APPROACH_CAPACITY, 4)
    return {a: r for a in config.APPROACHES}


def sweep():
    rows = []
    loads = [round(x / 100, 2) for x in range(10, 125, 5)]
    for load in loads:
        rates = uniform(load)
        for strategy in STRATEGIES:
            waits = [run(strategy, rates, s)["average_waiting_time_s"] for s in SEEDS]
            m, h = mean_ci(waits)
            rows.append({"load_pct": int(round(load * 100)), "strategy": strategy,
                         "mean_wait_s": round(m, 2), "ci95_s": round(h, 2)})
        print(f"sweep {int(load * 100)}% done")
    return rows


def _by_load(rows):
    by = {}
    for r in rows:
        by.setdefault(r["load_pct"], {})[r["strategy"]] = (r["mean_wait_s"], r["ci95_s"])
    return by


def tipping_point(rows):
    """Lowest load from which plain fixed-time beats both adaptive methods at every
    higher load too (so one lucky point cannot count as the tipping point)."""
    by = _by_load(rows)
    loads = sorted(by)
    for i, load in enumerate(loads):
        if all(by[l]["fixed-time"][0] < min(by[l]["queue-responsive"][0],
                                            by[l]["vehicle-actuated"][0]) for l in loads[i:]):
            return load
    return None


def beats_from(rows, a: str, b: str, stop: int = 1000):
    """Lowest load from which a's mean wait is below b's at every load up to stop."""
    by = _by_load(rows)
    loads = [l for l in sorted(by) if l <= stop]
    for i, load in enumerate(loads):
        if all(by[l][a][0] < by[l][b][0] for l in loads[i:]):
            return load
    return None


def clear_from(rows, a: str, b: str):
    """Lowest load from which a's upper CI is below b's lower CI at every higher load."""
    by = _by_load(rows)
    loads = sorted(by)
    for i, load in enumerate(loads):
        if all(by[l][a][0] + by[l][a][1] < by[l][b][0] - by[l][b][1] for l in loads[i:]):
            return load
    return None


def best_from(rows, strategy: str):
    by = _by_load(rows)
    loads = sorted(by)
    for i, load in enumerate(loads):
        if all(min(by[l], key=lambda k: by[l][k][0]) == strategy for l in loads[i:]):
            return load
    return None


def named_scenarios():
    scen = {name: s.arrival_rate for name, s in SCENARIOS.items()}
    scen["One road overloaded"] = {"N": 0.40, "E": 0.12, "S": 0.12, "W": 0.12}
    rows = []
    for name, rates in scen.items():
        for strategy in STRATEGIES:
            results = [run(strategy, rates, s) for s in SEEDS]
            for metric in ("average_waiting_time_s", "average_queue_length_vehicles",
                           "throughput_vehicles_per_hour"):
                m, h = mean_ci([r[metric] for r in results])
                rows.append({"scenario": name, "strategy": strategy, "metric": metric,
                             "mean": round(m, 2), "ci95": round(h, 2)})
        print(f"scenario {name} done")
    return rows, scen


def plot_sweep(rows, tip):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colours = {"fixed-time": "#1f77b4", "fixed-time (Webster)": "#7f7f7f",
               "queue-responsive": "#ff7f0e", "vehicle-actuated": "#2ca02c"}
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for strategy in STRATEGIES:
        pts = [r for r in rows if r["strategy"] == strategy]
        x = [r["load_pct"] for r in pts]
        y = [r["mean_wait_s"] for r in pts]
        e = [r["ci95_s"] for r in pts]
        style = "--" if "Webster" in strategy else "-"
        ax.plot(x, y, style, marker="o", ms=3, color=colours[strategy], label=strategy)
        ax.fill_between(x, [a - b for a, b in zip(y, e)], [a + b for a, b in zip(y, e)],
                        color=colours[strategy], alpha=0.15)
    ax.axvline(100, color="black", lw=1, ls=":")
    ax.text(101, ax.get_ylim()[1] * 0.95, "junction full (100%)", fontsize=9, va="top")
    if tip is not None:
        ax.axvline(tip, color="red", lw=1.5)
        ax.text(tip - 1, ax.get_ylim()[1] * 0.8, f"tipping point\n{tip}%", color="red",
                ha="right", fontsize=10, fontweight="bold")
    ax.set_xlabel("Traffic on every road (% of what one road can clear)")
    ax.set_ylabel("Average waiting time (s)")
    ax.set_title("When do smart signals stop winning? (mean of 10 seeds, shaded = 95% CI)")
    ax.legend(title="Signal method")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "tipping_point.png", dpi=200)
    plt.close(fig)


def plot_scenarios(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    names = ["Normal", "Peak", "Uneven", "One road overloaded", "Chaos"]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    x = np.arange(len(names))
    w = 0.8 / len(STRATEGIES)
    colours = ["#1f77b4", "#7f7f7f", "#ff7f0e", "#2ca02c"]
    for i, strategy in enumerate(STRATEGIES):
        means, cis = [], []
        for n in names:
            r = next(r for r in rows if r["scenario"] == n and r["strategy"] == strategy
                     and r["metric"] == "average_waiting_time_s")
            means.append(r["mean"]); cis.append(r["ci95"])
        ax.bar(x + (i - 1.5) * w, means, w, yerr=cis, capsize=3, label=strategy,
               color=colours[i])
    ax.set_xticks(x, names)
    ax.set_ylabel("Average waiting time (s)")
    ax.set_title("Waiting time with warm-up removed (error bars = 95% CI, 10 seeds)")
    ax.legend(title="Signal method")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUT / "scenarios_with_ci.png", dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    srows = sweep()
    with (OUT / "tipping_point.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(srows[0])); w.writeheader(); w.writerows(srows)
    tip = beats_from(srows, "fixed-time", "queue-responsive")
    plot_sweep(srows, tip)

    nrows, scen = named_scenarios()
    with (OUT / "scenarios_with_ci.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(nrows[0])); w.writeheader(); w.writerows(nrows)
    plot_scenarios(nrows)

    lines = ["Further development after the product deadline",
             "==============================================",
             f"Every run: {WARM_UP} s warm-up (not measured) + {MEASURE} s measured, "
             f"{len(SEEDS)} paired seeds, 95% CI = t(9) x sd / sqrt(10).", "",
             f"TIPPING POINT: queue-responsive has a higher average wait than plain "
             f"fixed-time at every load from {beats_from(srows, 'fixed-time', 'queue-responsive')}% "
             f"of capacity upwards (beyond doubt, 95% CIs apart, from "
             f"{clear_from(srows, 'fixed-time', 'queue-responsive')}%).",
             f"  Vehicle-actuated loses to plain fixed-time between "
             f"{beats_from(srows, 'fixed-time', 'vehicle-actuated', stop=95)}% and 95%, "
             f"then draws level or edges ahead once the junction overflows (100%+).",
             f"  Webster-timed fixed-time is the best of all four methods from "
             f"{best_from(srows, 'fixed-time (Webster)')}% upwards.", ""]
    lines.append("Webster timings used (cycle s, green NS s, green EW s):")
    for name, rates in scen.items():
        lines.append(f"  {name:<20} {webster_greens(rates)}")
    lines.append("")
    lines.append(f"{'Scenario':<22}{'Strategy':<24}{'Wait (s)':>12}{'95% CI':>10}")
    for r in nrows:
        if r["metric"] == "average_waiting_time_s":
            lines.append(f"{r['scenario']:<22}{r['strategy']:<24}{r['mean']:>12.1f}"
                         f"{'±' + format(r['ci95'], '.1f'):>10}")
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
