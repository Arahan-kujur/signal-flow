"""Discrete-time simulation engine.

Tick order (1 simulated second):
  1) vehicle arrivals
  2) signal update (controller)
  3) vehicle movement / queue update
  4) metrics update
"""

from __future__ import annotations

import random
from typing import Dict, List, Optional

from . import config
from .behaviour import DEFAULT_BEHAVIOUR, DriverBehaviour, get_behaviour
from .controllers import Controller, make_controller
from .metrics import MetricsCollector
from .models import ApproachQueue, Signal, Vehicle
from .scenarios import Scenario, get_scenario

# Offsets keep the arrival stream and the turn choices independent of each other,
# so the same seed gives the same traffic under every behaviour mode.
TURN_SEED_OFFSET = 10_000
COMPLIANCE_SEED_OFFSET = 20_000
FLEET_SEED_OFFSET = 30_000


class DiscreteTimeSim:
    def __init__(
        self,
        strategy: str = "fixed-time",
        scenario: str = "Normal",
        seed: int = 0,
        behaviour: str = DEFAULT_BEHAVIOUR,
        fleet: Optional[Dict[str, float]] = None,
        min_green: Optional[int] = None,
    ) -> None:
        self.strategy_name = strategy
        self.scenario_name = scenario
        self.behaviour_name = behaviour
        self.seed = seed
        self.rng = random.Random(seed)  # arrivals only
        self.turn_rng = random.Random(seed + TURN_SEED_OFFSET)  # left/straight/right
        self.compliance_rng = random.Random(seed + COMPLIANCE_SEED_OFFSET)  # red jumps
        self.fleet_rng = random.Random(seed + FLEET_SEED_OFFSET)
        self.scenario: Scenario = get_scenario(scenario)
        self.behaviour: DriverBehaviour = get_behaviour(behaviour)
        self.controller: Controller = make_controller(strategy)
        self.min_green = int(min_green if min_green is not None else config.MIN_GREEN)
        self.fleet: Dict[str, float] = dict(fleet if fleet is not None else config.FLEET_SPLIT)
        self.signal = Signal()
        self.queues: Dict[str, ApproachQueue] = {
            a: ApproachQueue(a) for a in config.APPROACHES
        }
        self.metrics = MetricsCollector()
        self.tick = 0
        self.next_vehicle_id = 1
        self.arrivals_this_tick: Dict[str, int] = {a: 0 for a in config.APPROACHES}
        self.all_vehicles: List[Vehicle] = []

    def queue_lengths(self) -> Dict[str, int]:
        return {a: len(q) for a, q in self.queues.items()}

    def queue_composition(self) -> Dict[str, Dict[str, int]]:
        return {a: q.composition() for a, q in self.queues.items()}

    def queued_vehicles(self) -> List[Dict]:
        """Waiting vehicles with their position in the lane (0 = at the stop line)."""
        out: List[Dict] = []
        for approach, q in self.queues.items():
            for index, v in enumerate(q.vehicles):
                out.append(
                    {
                        "id": v.vehicle_id,
                        "approach": approach,
                        "index": index,
                        "movement": v.movement,
                        "wait": v.wait_ticks,
                        "kind": v.kind,
                    }
                )
        return out

    def _pick_movement(self) -> str:
        roll = self.turn_rng.random()
        cumulative = 0.0
        for movement in config.MOVEMENTS:
            cumulative += config.TURN_SPLIT[movement]
            if roll < cumulative:
                return movement
        return "straight"

    def _pick_kind(self) -> str:
        roll = self.fleet_rng.random()
        cumulative = 0.0
        for kind in config.VEHICLE_KINDS:
            cumulative += float(self.fleet.get(kind, 0.0))
            if roll < cumulative:
                return kind
        return "car"

    def _spawn_arrivals(self) -> None:
        self.arrivals_this_tick = {a: 0 for a in config.APPROACHES}
        for approach, rate in self.scenario.arrival_rate.items():
            # Bernoulli trial each tick (rate = probability of one arrival)
            if self.rng.random() < rate:
                v = Vehicle(
                    vehicle_id=self.next_vehicle_id,
                    approach=approach,
                    arrived_tick=self.tick,
                    movement=self._pick_movement(),
                    kind=self._pick_kind(),
                )
                self.next_vehicle_id += 1
                self.queues[approach].enqueue(v)
                self.all_vehicles.append(v)
                self.arrivals_this_tick[approach] += 1

    def _update_waiting(self) -> None:
        for q in self.queues.values():
            for v in q.vehicles:
                v.wait_ticks += 1

    def _red_permission(self, vehicle: Vehicle) -> Optional[str]:
        """Decide whether this driver enters the junction against a red light."""
        if (
            vehicle.movement == "left"
            and self.behaviour.free_left_on_red
            and config.KIND_FREE_LEFT.get(vehicle.kind, True)
        ):
            return "free-left"
        after = self.behaviour.right_jump_after_s
        if (
            vehicle.movement == "right"
            and after > 0
            and config.KIND_MAY_JUMP.get(vehicle.kind, False)
        ):
            if vehicle.wait_ticks < after:
                return None
            if vehicle.jump_checked:
                return None
            vehicle.jump_checked = True
            if self.compliance_rng.random() < self.behaviour.right_jump_share:
                return "right-on-red"
        return None

    def _move_vehicles(self) -> None:
        for approach, q in self.queues.items():
            served = 0
            while served < config.DISCHARGE_PER_TICK:
                v = q.peek()
                if v is None:
                    break

                green = self.signal.is_green(approach)
                if green:
                    needed = config.service_ticks(v.kind, v.movement, on_red=False)
                else:
                    if v.red_permission is None:
                        v.red_permission = self._red_permission(v)
                    if v.red_permission is None:
                        break  # front vehicle waits, so the whole lane waits
                    needed = config.service_ticks(v.kind, v.movement, on_red=True)

                v.service_ticks_done += 1
                if v.service_ticks_done < needed:
                    break  # still occupying the stop line this tick

                out = q.dequeue()
                assert out is not None
                out.exited = True
                out.exit_tick = self.tick
                out.released_on_red = not green
                self.metrics.record_exit(out)
                served += 1

    def step(self) -> None:
        self._spawn_arrivals()
        self.controller.update(self)
        self._move_vehicles()
        self._update_waiting()
        self.metrics.sample_queues(self.queue_lengths())
        self.tick += 1

    def run(self, ticks: int) -> Dict[str, float]:
        for _ in range(ticks):
            self.step()
        summary = self.metrics.summary(ticks)
        summary["strategy"] = self.strategy_name  # type: ignore[assignment]
        summary["scenario"] = self.scenario_name  # type: ignore[assignment]
        summary["behaviour"] = self.behaviour_name  # type: ignore[assignment]
        summary["seed"] = float(self.seed)
        return summary

    def live_snapshot(self) -> Dict:
        m = self.metrics.summary(max(self.tick, 1))
        return {
            "tick": self.tick,
            "strategy": self.strategy_name,
            "scenario": self.scenario_name,
            "behaviour": self.behaviour_name,
            "queues": self.queue_lengths(),
            "queue_composition": self.queue_composition(),
            "vehicles": self.queued_vehicles(),
            "colours": dict(self.signal.colours),
            "signal_state": self.signal.state,
            "phase": self.signal.active_phase,
            "average_waiting_time_s": m["average_waiting_time_s"],
            "throughput_vehicles_per_hour": m["throughput_vehicles_per_hour"],
            "vehicles_exited": int(m["vehicles_exited"]),
            "free_left_on_red": int(m["free_left_on_red"]),
            "right_turns_on_red": int(m["right_turns_on_red"]),
            "average_wait_right_s": m["average_wait_right_s"],
        }


def run_simulation(
    strategy: str,
    scenario: str,
    seed: int,
    ticks: int = config.DEFAULT_RUN_TICKS,
    behaviour: str = DEFAULT_BEHAVIOUR,
) -> Dict[str, float]:
    sim = DiscreteTimeSim(
        strategy=strategy, scenario=scenario, seed=seed, behaviour=behaviour
    )
    return sim.run(ticks)
