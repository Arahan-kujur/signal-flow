"""Core entities: Vehicle, ApproachQueue, Signal."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional, Tuple
from collections import deque

from . import config


@dataclass
class Vehicle:
    vehicle_id: int
    approach: str
    arrived_tick: int
    movement: str = "straight"  # left | straight | right
    kind: str = "car"  # car | truck | bus
    wait_ticks: int = 0
    exited: bool = False
    exit_tick: Optional[int] = None
    # Ticks already spent clearing the stop line (right turns need more than one)
    service_ticks_done: int = 0
    # Set once a driver has decided to enter on red: "free-left" or "right-on-red"
    red_permission: Optional[str] = None
    # Realistic mode: whether this right-turner has already rolled the jump decision
    jump_checked: bool = False
    # True if the vehicle actually left while its own light was red
    released_on_red: bool = False

    def destination(self) -> str:
        return config.TURN_DESTINATION[(self.approach, self.movement)]


@dataclass
class ApproachQueue:
    name: str
    vehicles: Deque[Vehicle] = field(default_factory=deque)

    def __len__(self) -> int:
        return len(self.vehicles)

    def enqueue(self, vehicle: Vehicle) -> None:
        self.vehicles.append(vehicle)

    def peek(self) -> Optional[Vehicle]:
        return self.vehicles[0] if self.vehicles else None

    def dequeue(self) -> Optional[Vehicle]:
        return self.vehicles.popleft() if self.vehicles else None

    def composition(self) -> Dict[str, int]:
        counts = {m: 0 for m in config.MOVEMENTS}
        for v in self.vehicles:
            counts[v.movement] += 1
        return counts


class Signal:
    """Two-phase signal: NS green or EW green (plus yellow / all-red)."""

    def __init__(self) -> None:
        self.phase_index = 0  # 0 = NS, 1 = EW
        self.state = "green"  # green | yellow | all_red
        self.state_ticks = 0  # ticks spent in current state
        self.green_ticks_this_phase = 0
        self.colours: Dict[str, str] = {a: "red" for a in config.APPROACHES}
        self._apply_colours()

    @property
    def active_phase(self) -> Tuple[str, ...]:
        return config.PHASES[self.phase_index]

    def _apply_colours(self) -> None:
        for a in config.APPROACHES:
            self.colours[a] = "red"
        if self.state == "green":
            for a in self.active_phase:
                self.colours[a] = "green"
        elif self.state == "yellow":
            for a in self.active_phase:
                self.colours[a] = "amber"

    def is_green(self, approach: str) -> bool:
        return self.colours.get(approach) == "green"

    def set_state(self, state: str, *, reset_timer: bool = True) -> None:
        self.state = state
        if reset_timer:
            self.state_ticks = 0
            if state == "green":
                self.green_ticks_this_phase = 0
        self._apply_colours()

    def tick_timers(self) -> None:
        self.state_ticks += 1
        if self.state == "green":
            self.green_ticks_this_phase += 1

    def switch_to_other_phase(self) -> None:
        self.phase_index = 1 - self.phase_index
        self.set_state("green")
