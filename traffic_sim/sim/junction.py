"""A junction entered by the user.

Someone counts the traffic coming down each road of their own junction for a few
minutes, notes the lanes, the turns and how long the signal gives each green. This
module turns those answers into the numbers the model runs on. The Godot program does
the same in TrafficSim.junction_model(); tests/test_junction_setup.py checks they agree.

The conversions come from IRC:SP:41-1994, Guidelines for the Design of At-Grade
Intersections in Rural & Urban Areas:

  - Table 3.1, car equivalents for a junction survey: cars, autos and tempos count
    1.0 and motorcycles and scooters 0.5. Trucks and buses stay as their own vehicles,
    because the model already holds them longer at the stop line.
  - 7.6.1.1, saturation flow: 1890 car equivalents an hour for a 3.5 m lane, and
    525 an hour per metre of width from 5.5 m up.

The model has one lane per road, so a road with more lanes is modelled as one of its
lanes and the results are scaled back up to the whole road.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

from . import config

PCU_TWO_WHEELER = 0.5
SAT_FLOW_ONE_LANE = 1890.0
SAT_FLOW_PER_METRE = 525.0
LANE_WIDTH_M = 3.5
# One arrival a second per lane is the most the model can draw. This is far past what
# a lane can clear, so anything above it only makes the queue grow faster.
RATE_CAP = 0.9

ROAD_NAMES = {"N": "North", "E": "East", "S": "South", "W": "West"}
PHASES_PAIRED = config.PHASES
PHASES_EACH_ROAD = (("N",), ("E",), ("S",), ("W",))


@dataclass(frozen=True)
class Junction:
    rates: Dict[str, float]
    turns: Dict[str, Dict[str, float]]
    fleets: Dict[str, Dict[str, float]]
    # Seconds at the stop line for a car going straight on green
    headway: Dict[str, float]
    # Real vehicles one model vehicle stands for: every lane, two-wheelers as themselves
    weights: Dict[str, float]
    real_per_model: Dict[str, float]
    lanes: Dict[str, int]
    names: Dict[str, str]
    capped: Dict[str, bool]
    phases: Tuple[Tuple[str, ...], ...]
    phase_labels: Tuple[str, ...]
    greens: Tuple[int, ...]
    amber: int
    all_red: int
    max_green: int
    queue_seen: Dict[str, float]
    behaviour: str


def _clamp(value: float, low: float, high: float) -> float:
    return low if value < low else high if value > high else value


def junction_model(setup: dict) -> Junction:
    """Everything the model needs from what the user typed in."""
    minutes = max(float(setup.get("minutes", 5)), 0.5)
    roads = setup.get("roads", {})
    rates: Dict[str, float] = {}
    turns: Dict[str, Dict[str, float]] = {}
    fleets: Dict[str, Dict[str, float]] = {}
    headway: Dict[str, float] = {}
    weights: Dict[str, float] = {}
    real_per_model: Dict[str, float] = {}
    lanes_out: Dict[str, int] = {}
    names: Dict[str, str] = {}
    capped: Dict[str, bool] = {}
    queue_seen: Dict[str, float] = {}
    for a in config.APPROACHES:
        r = roads.get(a, {})
        lanes = int(_clamp(int(r.get("lanes", 1)), 1, 6))
        cars = max(float(r.get("cars", 0)), 0.0)
        two = max(float(r.get("two_wheelers", 0)), 0.0)
        trucks = max(float(r.get("trucks", 0)), 0.0)
        buses = max(float(r.get("buses", 0)), 0.0)
        car_eq = cars + PCU_TWO_WHEELER * two
        model_n = car_eq + trucks + buses
        real_n = cars + two + trucks + buses
        rate = model_n / (minutes * 60.0) / float(lanes)
        capped[a] = rate > RATE_CAP
        rates[a] = min(rate, RATE_CAP)
        lanes_out[a] = lanes
        label = str(r.get("name", "")).strip()
        names[a] = label if label else ROAD_NAMES[a]
        if model_n > 0.0:
            fleets[a] = {"car": car_eq / model_n, "truck": trucks / model_n, "bus": buses / model_n}
            real_per_model[a] = real_n / model_n
        else:
            fleets[a] = dict(config.FLEET_SPLIT)
            real_per_model[a] = 1.0
        weights[a] = float(lanes) * real_per_model[a]
        left = _clamp(float(r.get("left_pct", 25)) / 100.0, 0.0, 1.0)
        right = _clamp(float(r.get("right_pct", 20)) / 100.0, 0.0, 1.0 - left)
        turns[a] = {"left": left, "straight": 1.0 - left - right, "right": right}
        per_lane = SAT_FLOW_ONE_LANE if lanes == 1 else SAT_FLOW_PER_METRE * LANE_WIDTH_M
        headway[a] = float(setup.get("headway_s", 3600.0 / per_lane))
        if r.get("queue_seen") is not None:
            queue_seen[a] = max(float(r["queue_seen"]), 0.0)
    amber = int(_clamp(int(setup.get("amber", config.YELLOW)), 1, 6))
    all_red = int(_clamp(int(setup.get("all_red", config.ALL_RED)), 1, 6))
    if str(setup.get("phasing", "paired")) == "each-road":
        phases = PHASES_EACH_ROAD
        g = setup.get("green_each", {})
        greens = tuple(int(_clamp(int(g.get(a, 25)), 5, 120)) for a in config.APPROACHES)
        labels = tuple(names[a] for a in config.APPROACHES)
    else:
        phases = PHASES_PAIRED
        greens = (
            int(_clamp(int(setup.get("green_ns", 25)), 5, 120)),
            int(_clamp(int(setup.get("green_ew", 25)), 5, 120)),
        )
        labels = ("N–S", "E–W")
    # The adaptive methods may hold a green as long as the longest one the real signal uses
    max_green = max([config.MAX_GREEN, *greens])
    return Junction(
        rates=rates, turns=turns, fleets=fleets, headway=headway, weights=weights,
        real_per_model=real_per_model, lanes=lanes_out, names=names, capped=capped,
        phases=phases, phase_labels=labels, greens=greens, amber=amber, all_red=all_red,
        max_green=max_green, queue_seen=queue_seen,
        behaviour=str(setup.get("behaviour", "Rule-following")),
    )


def load_setup(path: Path) -> dict:
    """Read a set-up saved by the Godot program (or written by hand)."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def mean_service_s(j: Junction, approach: str) -> float:
    """Average seconds one model vehicle holds the stop line on green."""
    split = j.turns[approach]
    mix = j.fleets[approach]
    service = 0.0
    for m in config.MOVEMENTS:
        service += split[m] * config.SERVICE_TICKS_GREEN[m]
    for k in config.VEHICLE_KINDS:
        service += mix.get(k, 0.0) * config.KIND_SERVICE_EXTRA[k]
    return service * j.headway[approach]


def road_loads(j: Junction) -> Dict[str, float]:
    """Arrivals on each road as a share of what its green can clear with the signal's
    own fixed timings. Over 1.0 means that queue can never clear."""
    cycle = 0.0
    for g in j.greens:
        cycle += float(g) + float(j.amber) + float(j.all_red)
    out: Dict[str, float] = {}
    for a in config.APPROACHES:
        green = 0.0
        for i, phase in enumerate(j.phases):
            if a in phase:
                green = float(j.greens[i])
        capacity = (green / cycle) / mean_service_s(j, a)
        out[a] = j.rates[a] / capacity
    return out


def time_needed(j: Junction) -> float:
    """Share of every second the busiest road of each phase would need on green, added
    up over the phases. At 1.0 or more no timing can clear the junction, even with no
    amber or all-red at all."""
    total = 0.0
    for phase in j.phases:
        total += max(j.rates[a] * mean_service_s(j, a) for a in phase)
    return total
