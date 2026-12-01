"""Traffic demand scenarios: Normal, Peak, Uneven, Chaos.

How much traffic the junction can actually take
-----------------------------------------------
With fixed-time signals the cycle is 58 s (25 s green + 3 s amber + 1 s all-red,
twice over). The average vehicle needs 1.2 ticks to clear the stop line, because
a right turn takes two and a fifth of the traffic turns right. So one approach
gets through about 25 / 1.2 = 20.8 vehicles per cycle, which is roughly

    0.36 vehicles per second per approach of capacity.

Comparing each scenario against that number is the whole point of having them:

    Normal  0.12  ->  33% of capacity
    Peak    0.20  ->  56%
    Uneven  0.28  ->  78% on the busy arm
    Chaos   0.40  -> 111%  (more traffic arrives than can ever leave)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from . import config


@dataclass(frozen=True)
class Scenario:
    name: str
    # mean arrivals per tick per approach (Bernoulli probability approx for small p)
    arrival_rate: Dict[str, float]

    def total_rate(self) -> float:
        return sum(self.arrival_rate.values())


def _rates(n: float, e: float, s: float, w: float) -> Dict[str, float]:
    return {"N": n, "E": e, "S": s, "W": w}


# Roughly how many vehicles one approach can discharge per second (see module docstring)
APPROACH_CAPACITY = 0.36

# Tuned so Peak >= 1.5x Normal total, Uneven max/min >= 2
NORMAL = Scenario("Normal", _rates(0.12, 0.12, 0.12, 0.12))  # total 0.48
PEAK = Scenario("Peak", _rates(0.20, 0.20, 0.20, 0.20))  # total 0.80 (>= 1.5 * 0.48)
UNEVEN = Scenario("Uneven", _rates(0.28, 0.10, 0.10, 0.10))  # max/min = 2.8
# Deliberately past capacity: more cars arrive than the junction can ever release,
# so the queues grow for as long as the run lasts. That is the point of it — it
# shows where signal timing stops being the problem and the junction itself is.
CHAOS = Scenario("Chaos", _rates(0.40, 0.40, 0.40, 0.40))  # total 1.60, 111% of capacity

SCENARIOS: Dict[str, Scenario] = {
    "Normal": NORMAL,
    "Peak": PEAK,
    "Uneven": UNEVEN,
    "Chaos": CHAOS,
}


def get_scenario(name: str) -> Scenario:
    if name not in SCENARIOS:
        raise KeyError(f"Unknown scenario '{name}'. Choose from: {list(SCENARIOS)}")
    return SCENARIOS[name]


def busiest_load(scenario: Scenario) -> float:
    """Busiest approach as a share of what one approach can discharge."""
    return max(scenario.arrival_rate.values()) / APPROACH_CAPACITY


def arrival_rate_table() -> str:
    lines = [
        "Approach arrival rates (mean vehicles per simulated second)",
        "",
        f"One approach can discharge about {APPROACH_CAPACITY:.2f} vehicles per second",
        "under fixed-time signals, so the load column says how close each scenario",
        "comes to filling the junction. Over 100% means the queues never stop growing.",
        "",
        "Scenario | N | E | S | W | Total | Busiest load | Notes",
        "---------|---|---|---|---|-------|--------------|------",
    ]
    for s in (NORMAL, PEAK, UNEVEN, CHAOS):
        r = s.arrival_rate
        note = ""
        if s.name == "Peak":
            note = f">=1.5x Normal ({s.total_rate() / NORMAL.total_rate():.2f}x)"
        elif s.name == "Uneven":
            mx = max(r.values())
            mn = min(r.values())
            note = f"max/min={mx / mn:.2f}"
        elif s.name == "Chaos":
            note = "past capacity on purpose - queues grow for the whole run"
        lines.append(
            f"{s.name} | {r['N']:.2f} | {r['E']:.2f} | {r['S']:.2f} | {r['W']:.2f} | "
            f"{s.total_rate():.2f} | {busiest_load(s) * 100:.0f}% | {note}"
        )
    return "\n".join(lines)


assert PEAK.total_rate() >= 1.5 * NORMAL.total_rate()
assert max(UNEVEN.arrival_rate.values()) / min(UNEVEN.arrival_rate.values()) >= 2.0
# Chaos is only meaningful if it really is beyond what the junction can clear
assert busiest_load(CHAOS) > 1.0
assert busiest_load(UNEVEN) < 1.0
