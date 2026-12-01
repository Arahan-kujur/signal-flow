"""Fixed-time signals timed with Webster's method, as a fairer fixed-time baseline.

The plain fixed-time controller always gives 25 s green to each phase, whatever the
traffic. A traffic engineer would not do that: they would set the cycle and the
green split from the expected flows. Webster (1958) is the standard textbook way:

    optimum cycle   C0 = (1.5 L + 5) / (1 - Y)
    green for phase i = (C0 - L) * y_i / Y

where y_i is the busiest approach's flow divided by the saturation flow in that
phase, Y is the sum of the y_i, and L is the total lost time per cycle (amber plus
all-red for every phase change). Values are clamped to sensible limits, because the
formula breaks down as Y approaches 1 (a junction that is close to full).
"""

from __future__ import annotations

from typing import Dict, Tuple

from . import config
from .controllers import Controller

# Average time the front vehicle needs on the stop line, weighted by the turn split
# (straight and left 1 s, right 2 s). Saturation flow is its inverse.
MEAN_SERVICE_S = sum(
    config.TURN_SPLIT[m] * config.SERVICE_TICKS_GREEN[m] for m in config.MOVEMENTS
)
SATURATION_FLOW = 1.0 / MEAN_SERVICE_S  # vehicles per second of green

LOST_TIME_PER_PHASE = config.YELLOW + config.ALL_RED
MIN_CYCLE, MAX_CYCLE = 30, 120
MIN_PHASE_GREEN = 8


def webster_greens(arrival_rate: Dict[str, float]) -> Tuple[int, int, int]:
    """(cycle, green NS, green EW) in whole seconds for these arrival rates."""
    y = []
    for phase in config.PHASES:
        y.append(max(arrival_rate[a] for a in phase) / SATURATION_FLOW)
    big_y = sum(y)
    lost = LOST_TIME_PER_PHASE * len(config.PHASES)
    if big_y >= 0.95:
        cycle = MAX_CYCLE
    else:
        cycle = (1.5 * lost + 5) / (1 - big_y)
    cycle = int(round(min(max(cycle, MIN_CYCLE), MAX_CYCLE)))
    effective = cycle - lost
    greens = [max(MIN_PHASE_GREEN, int(round(effective * yi / big_y))) for yi in y]
    return cycle, greens[0], greens[1]


class WebsterFixedController(Controller):
    """Fixed-time, but with the cycle and green split worked out by Webster's method."""

    name = "fixed-time (Webster)"

    def __init__(self, arrival_rate: Dict[str, float]) -> None:
        self.cycle, self.green_ns, self.green_ew = webster_greens(arrival_rate)

    def update(self, sim) -> None:
        signal = sim.signal
        signal.tick_timers()
        if signal.state == "green":
            target = self.green_ns if signal.phase_index == 0 else self.green_ew
            if signal.green_ticks_this_phase >= target:
                signal.set_state("yellow")
        elif signal.state == "yellow":
            if signal.state_ticks >= config.YELLOW:
                signal.set_state("all_red")
        elif signal.state == "all_red":
            if signal.state_ticks >= config.ALL_RED:
                signal.switch_to_other_phase()
