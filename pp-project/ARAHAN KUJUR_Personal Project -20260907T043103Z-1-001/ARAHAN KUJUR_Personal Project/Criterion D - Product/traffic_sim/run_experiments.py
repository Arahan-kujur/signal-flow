"""Paired-seed batch experiments → evidence/results.csv + seeds.txt."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config
from sim.behaviour import BEHAVIOURS, behaviour_table
from sim.controllers import CONTROLLERS
from sim.engine import DiscreteTimeSim, run_simulation
from sim.scenarios import SCENARIOS, arrival_rate_table

EVIDENCE = ROOT / "evidence"
DEFAULT_SEEDS = list(range(10))  # 10 paired seeds

COLUMNS = [
    "strategy",
    "scenario",
    "behaviour",
    "seed",
    "average_waiting_time_s",
    "average_queue_length_vehicles",
    "throughput_vehicles_per_hour",
    "average_wait_left_s",
    "average_wait_straight_s",
    "average_wait_right_s",
    "exits_left",
    "exits_straight",
    "exits_right",
    "free_left_on_red",
    "right_turns_on_red",
    "vehicles_exited",
    "red_light_violations",
    "run_ticks",
]

INT_COLUMNS = {
    "exits_left",
    "exits_straight",
    "exits_right",
    "free_left_on_red",
    "right_turns_on_red",
    "vehicles_exited",
    "red_light_violations",
    "run_ticks",
}


def signal_efficiency_table(ticks: int, seed: int = 3) -> str:
    """How much of each run is spent on green, and how often the phase changes.

    Written because the Chaos results look wrong until you see this. Chaos is the
    one scenario where queue-responsive comes out worse than fixed-time on both
    waiting time and throughput, and the reason is here: with every approach
    saturated, the "is the other queue longer?" test is true almost as soon as
    minimum green has elapsed, so it switches early, over and over, and pays the
    amber plus all-red cost every time.
    """
    lines = [
        "Where each strategy spends its time",
        "-----------------------------------",
        "Every phase change costs YELLOW + ALL_RED "
        f"({config.YELLOW} + {config.ALL_RED} = {config.YELLOW + config.ALL_RED} s) "
        "during which nobody moves.",
        f"One run of {ticks} simulated seconds, seed {seed}.",
        "",
        f"{'Strategy':<18}{'Traffic':<10}{'Phase changes':>14}"
        f"{'Mean green (s)':>16}{'Time not green':>16}",
    ]
    for scenario in SCENARIOS:
        for strategy in CONTROLLERS:
            sim = DiscreteTimeSim(strategy, scenario, seed=seed)
            switches = 0
            green_ticks = 0
            previous = None
            for _ in range(ticks):
                sim.step()
                if sim.signal.state == "green":
                    green_ticks += 1
                if previous is not None and sim.signal.phase_index != previous:
                    switches += 1
                previous = sim.signal.phase_index
            mean_green = green_ticks / max(switches, 1)
            lost = 100.0 * (ticks - green_ticks) / ticks
            lines.append(
                f"{strategy:<18}{scenario:<10}{switches:>14}"
                f"{mean_green:>16.1f}{lost:>15.0f}%"
            )
    return "\n".join(lines)


def main(seeds=None, ticks: int = config.DEFAULT_RUN_TICKS) -> Path:
    seeds = list(seeds) if seeds is not None else DEFAULT_SEEDS
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    seeds_path = EVIDENCE / "seeds.txt"
    seeds_path.write_text(
        "Paired seeds used for all strategy x scenario x behaviour combinations\n"
        + "\n".join(str(s) for s in seeds)
        + "\n",
        encoding="utf-8",
    )

    # Written here rather than kept by hand. It used to be a loose file in evidence/
    # that nothing generated, so when the Chaos scenario was added it silently went
    # on describing three scenarios.
    (EVIDENCE / "arrival_rates.txt").write_text(
        arrival_rate_table() + "\n\n" + behaviour_table() + "\n", encoding="utf-8"
    )
    (EVIDENCE / "signal_efficiency.txt").write_text(
        signal_efficiency_table(ticks) + "\n", encoding="utf-8"
    )

    rows = []
    strategies = list(CONTROLLERS.keys())
    scenarios = list(SCENARIOS.keys())
    behaviours = list(BEHAVIOURS.keys())
    total = len(strategies) * len(scenarios) * len(behaviours) * len(seeds)
    done = 0
    for scenario in scenarios:
        for behaviour in behaviours:
            for strategy in strategies:
                for seed in seeds:
                    result = run_simulation(
                        strategy, scenario, seed=seed, ticks=ticks, behaviour=behaviour
                    )
                    row = {"strategy": strategy, "scenario": scenario,
                           "behaviour": behaviour, "seed": seed}
                    for column in COLUMNS:
                        if column in row:
                            continue
                        value = result[column]
                        row[column] = int(value) if column in INT_COLUMNS else value
                    rows.append(row)
                    done += 1
                    if done % 30 == 0 or done == total:
                        print(f"Progress: {done}/{total}")

    out = EVIDENCE / "results.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    note = EVIDENCE / "pairing_method.txt"
    note.write_text(
        "Fair comparison method\n"
        "---------------------\n"
        "Each strategy faces the same arrival patterns because the same random seed "
        "is used for each strategy within a scenario (paired seeds).\n"
        "Arrivals, turn choices and red-light decisions use three separate random "
        "streams from the same seed, so a given seed produces identical traffic and "
        "identical left/straight/right intentions under every behaviour mode. Only "
        "the drivers' obedience changes.\n"
        f"Design: {len(strategies)} strategies x {len(scenarios)} scenarios x "
        f"{len(behaviours)} behaviour modes x {len(seeds)} seeds = {total} runs.\n"
        f"Run length: {ticks} simulated seconds per run.\n"
        f"Turn split: {config.TURN_SPLIT}\n"
        f"Service ticks on green: {config.SERVICE_TICKS_GREEN}\n\n"
        + behaviour_table()
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {out} ({len(rows)} rows)")
    return out


if __name__ == "__main__":
    main()
