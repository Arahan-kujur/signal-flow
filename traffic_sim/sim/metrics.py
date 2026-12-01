"""Performance metrics for a simulation run."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from . import config
from .models import Vehicle


def _mean(values: List[int]) -> float:
    return sum(values) / len(values) if values else 0.0


@dataclass
class MetricsCollector:
    queue_length_samples: List[float] = field(default_factory=list)
    completed_waits: List[int] = field(default_factory=list)
    vehicles_exited: int = 0
    # Straight-through vehicle leaving on red would mean the model is broken.
    red_light_violations: int = 0
    # Deliberately modelled behaviour, counted separately from the bug check above.
    free_left_on_red: int = 0
    right_turns_on_red: int = 0
    waits_by_movement: Dict[str, List[int]] = field(
        default_factory=lambda: {m: [] for m in config.MOVEMENTS}
    )
    exits_by_movement: Dict[str, int] = field(
        default_factory=lambda: {m: 0 for m in config.MOVEMENTS}
    )

    def sample_queues(self, queue_lengths: Dict[str, int]) -> None:
        if queue_lengths:
            self.queue_length_samples.append(sum(queue_lengths.values()) / len(queue_lengths))

    def record_exit(self, vehicle: Vehicle) -> None:
        self.completed_waits.append(vehicle.wait_ticks)
        self.vehicles_exited += 1
        self.waits_by_movement[vehicle.movement].append(vehicle.wait_ticks)
        self.exits_by_movement[vehicle.movement] += 1
        if vehicle.released_on_red:
            if vehicle.red_permission == "free-left":
                self.free_left_on_red += 1
            elif vehicle.red_permission == "right-on-red":
                self.right_turns_on_red += 1
            else:
                self.red_light_violations += 1

    def summary(self, run_ticks: int) -> Dict[str, float]:
        avg_wait = _mean(self.completed_waits)
        avg_queue = (
            sum(self.queue_length_samples) / len(self.queue_length_samples)
            if self.queue_length_samples
            else 0.0
        )
        # throughput: vehicles per hour equivalent
        hours = max(run_ticks / 3600.0, 1e-9)
        throughput_vph = self.vehicles_exited / hours
        out = {
            "average_waiting_time_s": round(avg_wait, 3),
            "average_queue_length_vehicles": round(avg_queue, 3),
            "throughput_vehicles_per_hour": round(throughput_vph, 3),
            "vehicles_exited": float(self.vehicles_exited),
            "red_light_violations": float(self.red_light_violations),
            "free_left_on_red": float(self.free_left_on_red),
            "right_turns_on_red": float(self.right_turns_on_red),
            "run_ticks": float(run_ticks),
        }
        for movement in config.MOVEMENTS:
            out[f"average_wait_{movement}_s"] = round(_mean(self.waits_by_movement[movement]), 3)
            out[f"exits_{movement}"] = float(self.exits_by_movement[movement])
        return out
