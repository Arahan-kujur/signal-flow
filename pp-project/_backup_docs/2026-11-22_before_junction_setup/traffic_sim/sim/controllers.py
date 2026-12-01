"""Signal controllers: fixed-time, queue-responsive, gap-actuated.

Minimum green is a shared safeguard inside responsive/actuated logic — not a fourth strategy.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, TYPE_CHECKING

from . import config

if TYPE_CHECKING:
    from .engine import DiscreteTimeSim


class Controller(ABC):
    name: str

    @abstractmethod
    def update(self, sim: "DiscreteTimeSim") -> None:
        """Decide signal state transitions for this tick (called after arrivals)."""


class FixedTimeController(Controller):
    name = "fixed-time"

    def update(self, sim: "DiscreteTimeSim") -> None:
        signal = sim.signal
        signal.tick_timers()

        if signal.state == "green":
            target = config.FIXED_GREEN_NS if signal.phase_index == 0 else config.FIXED_GREEN_EW
            if signal.green_ticks_this_phase >= target:
                signal.set_state("yellow")
        elif signal.state == "yellow":
            if signal.state_ticks >= config.YELLOW:
                signal.set_state("all_red")
        elif signal.state == "all_red":
            if signal.state_ticks >= config.ALL_RED:
                signal.switch_to_other_phase()


class QueueResponsiveController(Controller):
    """Serve current phase at least MIN_GREEN, up to MAX_GREEN; switch toward longer queue."""

    name = "queue-responsive"

    def update(self, sim: "DiscreteTimeSim") -> None:
        signal = sim.signal
        signal.tick_timers()
        queues = sim.queue_lengths()

        if signal.state == "green":
            active = sum(queues[a] for a in signal.active_phase)
            other_phase = config.PHASES[1 - signal.phase_index]
            other = sum(queues[a] for a in other_phase)
            min_done = signal.green_ticks_this_phase >= sim.min_green
            max_hit = signal.green_ticks_this_phase >= config.MAX_GREEN
            should_switch = max_hit or (min_done and other > active)
            if should_switch:
                signal.set_state("yellow")
        elif signal.state == "yellow":
            if signal.state_ticks >= config.YELLOW:
                signal.set_state("all_red")
        elif signal.state == "all_red":
            if signal.state_ticks >= config.ALL_RED:
                # Prefer phase with longer total queue
                q0 = sum(queues[a] for a in config.PHASE_NS)
                q1 = sum(queues[a] for a in config.PHASE_EW)
                signal.phase_index = 0 if q0 >= q1 else 1
                signal.set_state("green")


class GapActuatedController(Controller):
    """Extend green while arrivals/gaps stay busy; gap-out or max-out ends the phase."""

    name = "vehicle-actuated"

    def __init__(self) -> None:
        self._ticks_since_arrival_on_green = 0

    def update(self, sim: "DiscreteTimeSim") -> None:
        signal = sim.signal
        signal.tick_timers()

        if signal.state == "green":
            arrivals_on_active = sum(
                1 for a in signal.active_phase if sim.arrivals_this_tick.get(a, 0) > 0
            )
            if arrivals_on_active > 0:
                self._ticks_since_arrival_on_green = 0
            else:
                self._ticks_since_arrival_on_green += 1

            min_done = signal.green_ticks_this_phase >= sim.min_green
            max_hit = signal.green_ticks_this_phase >= config.MAX_GREEN
            gap_out = self._ticks_since_arrival_on_green >= config.PASSAGE_GAP
            if max_hit or (min_done and gap_out):
                signal.set_state("yellow")
                self._ticks_since_arrival_on_green = 0
        elif signal.state == "yellow":
            if signal.state_ticks >= config.YELLOW:
                signal.set_state("all_red")
        elif signal.state == "all_red":
            if signal.state_ticks >= config.ALL_RED:
                signal.switch_to_other_phase()
                self._ticks_since_arrival_on_green = 0


CONTROLLERS = {
    "fixed-time": FixedTimeController,
    "queue-responsive": QueueResponsiveController,
    "vehicle-actuated": GapActuatedController,
}


def make_controller(name: str) -> Controller:
    if name not in CONTROLLERS:
        raise KeyError(f"Unknown strategy '{name}'. Choose from: {list(CONTROLLERS)}")
    return CONTROLLERS[name]()
