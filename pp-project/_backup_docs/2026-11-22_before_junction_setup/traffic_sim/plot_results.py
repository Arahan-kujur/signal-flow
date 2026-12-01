"""Create labelled Matplotlib comparison graphs from evidence/results.csv."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EVIDENCE = ROOT / "evidence"
BASELINE_BEHAVIOUR = "Rule-following"
SCENARIO_ORDER = ["Normal", "Peak", "Uneven", "Chaos"]
BEHAVIOUR_ORDER = ["Rule-following", "Free-left", "Real-world"]
MOVEMENTS = ["left", "straight", "right"]


def load_rows(path: Path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mean_by(rows, group_key, metric: str):
    buckets = defaultdict(list)
    for r in rows:
        buckets[group_key(r)].append(float(r[metric]))
    return {k: sum(v) / len(v) for k, v in buckets.items()}


def grouped_bars(categories, series, values, ylabel, xlabel, title, outfile, legend_title):
    """values[(series_name, category)] -> float"""
    import matplotlib.pyplot as plt
    import numpy as np

    x = np.arange(len(categories))
    width = 0.8 / max(len(series), 1)
    fig, ax = plt.subplots(figsize=(9.5, 5))
    offset = -(len(series) - 1) / 2.0
    for i, name in enumerate(series):
        vals = [values.get((name, c), 0.0) for c in categories]
        ax.bar(x + (offset + i) * width, vals, width, label=name)

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel(ylabel)
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    ax.legend(title=legend_title)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(outfile, dpi=140)
    plt.close(fig)
    print(f"Saved {outfile}")


def baseline_rows(rows):
    """Rule-following only, so the core strategy graphs stay a like-for-like test."""
    if not rows or "behaviour" not in rows[0]:
        return rows
    filtered = [r for r in rows if r["behaviour"] == BASELINE_BEHAVIOUR]
    return filtered or rows


def plot_strategy_by_scenario(rows, metric, ylabel, title, outfile):
    rows = baseline_rows(rows)
    strategies = sorted({r["strategy"] for r in rows})
    scenarios = [s for s in SCENARIO_ORDER if any(r["scenario"] == s for r in rows)]
    means = mean_by(rows, lambda r: (r["strategy"], r["scenario"]), metric)
    grouped_bars(
        scenarios, strategies, means, ylabel, "Traffic scenario", title, outfile, "Strategy"
    )


def plot_behaviour_comparison(rows, scenario, outfile):
    if not rows or "behaviour" not in rows[0]:
        print("No behaviour column — skipping behaviour graph.")
        return
    subset = [r for r in rows if r["scenario"] == scenario]
    if not subset:
        return
    strategies = sorted({r["strategy"] for r in subset})
    behaviours = [b for b in BEHAVIOUR_ORDER if any(r["behaviour"] == b for r in subset)]
    means = mean_by(subset, lambda r: (r["strategy"], r["behaviour"]), "average_waiting_time_s")
    grouped_bars(
        behaviours,
        strategies,
        means,
        "Average waiting time (seconds)",
        "Driver behaviour mode",
        f"Does adaptive control still help when drivers break the rules? ({scenario} traffic)",
        outfile,
        "Strategy",
    )


def plot_turn_comparison(rows, scenario, outfile):
    if not rows or "average_wait_right_s" not in rows[0]:
        print("No per-movement columns — skipping turn graph.")
        return
    subset = [r for r in baseline_rows(rows) if r["scenario"] == scenario]
    if not subset:
        return
    strategies = sorted({r["strategy"] for r in subset})
    values = {}
    for strategy in strategies:
        for movement in MOVEMENTS:
            vals = [
                float(r[f"average_wait_{movement}_s"])
                for r in subset
                if r["strategy"] == strategy
            ]
            values[(strategy, movement)] = sum(vals) / len(vals) if vals else 0.0
    grouped_bars(
        MOVEMENTS,
        strategies,
        values,
        "Average waiting time (seconds)",
        "Turning movement",
        f"Waiting time by turning movement ({scenario} traffic, rule-following drivers)",
        outfile,
        "Strategy",
    )


def main() -> None:
    results = EVIDENCE / "results.csv"
    if not results.exists():
        print("No results.csv — run run_experiments.py first.")
        sys.exit(1)
    rows = load_rows(results)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    plot_strategy_by_scenario(
        rows,
        "average_waiting_time_s",
        "Average waiting time (seconds)",
        "Average waiting time by strategy and scenario",
        EVIDENCE / "graph_waiting_time.png",
    )
    plot_strategy_by_scenario(
        rows,
        "average_queue_length_vehicles",
        "Average queue length (vehicles)",
        "Average queue length by strategy and scenario",
        EVIDENCE / "graph_queue_length.png",
    )
    plot_strategy_by_scenario(
        rows,
        "throughput_vehicles_per_hour",
        "Throughput (vehicles per hour)",
        "Throughput by strategy and scenario",
        EVIDENCE / "graph_throughput.png",
    )
    plot_behaviour_comparison(rows, "Peak", EVIDENCE / "graph_behaviour_waiting_time.png")
    plot_turn_comparison(rows, "Peak", EVIDENCE / "graph_turn_waiting_time.png")


if __name__ == "__main__":
    main()
