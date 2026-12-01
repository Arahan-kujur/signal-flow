"""Behaviour and scenario ratio tests (stdlib unittest)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config
from sim.behaviour import BEHAVIOURS, REAL_WORLD
from sim.controllers import CONTROLLERS
from sim.engine import DiscreteTimeSim, run_simulation
from sim.scenarios import CHAOS, NORMAL, PEAK, UNEVEN, SCENARIOS


class TestBehaviour(unittest.TestCase):
    def test_three_strategies_run(self):
        for name in CONTROLLERS:
            result = run_simulation(name, "Normal", seed=1, ticks=120)
            self.assertGreaterEqual(result["vehicles_exited"], 0)
            self.assertEqual(result["red_light_violations"], 0.0)

    def test_no_red_violations_long_run(self):
        for strategy in CONTROLLERS:
            for behaviour in BEHAVIOURS:
                result = run_simulation(
                    strategy, "Peak", seed=42, ticks=600, behaviour=behaviour
                )
                self.assertEqual(
                    result["red_light_violations"],
                    0.0,
                    f"{strategy} / {behaviour} had unexplained red crossings",
                )

    def test_scenario_ratios(self):
        self.assertGreaterEqual(PEAK.total_rate(), 1.5 * NORMAL.total_rate())
        mx = max(UNEVEN.arrival_rate.values())
        mn = min(UNEVEN.arrival_rate.values())
        self.assertGreaterEqual(mx / mn, 2.0)

    def test_paired_seed_determinism(self):
        a = run_simulation("fixed-time", "Normal", seed=7, ticks=200)
        b = run_simulation("fixed-time", "Normal", seed=7, ticks=200)
        self.assertEqual(a["vehicles_exited"], b["vehicles_exited"])
        self.assertEqual(a["average_waiting_time_s"], b["average_waiting_time_s"])

    def test_live_snapshot_keys(self):
        sim = DiscreteTimeSim("queue-responsive", "Uneven", seed=3)
        for _ in range(30):
            sim.step()
        snap = sim.live_snapshot()
        for key in (
            "strategy",
            "scenario",
            "behaviour",
            "queues",
            "queue_composition",
            "colours",
            "average_waiting_time_s",
        ):
            self.assertIn(key, snap)

    def test_all_scenarios_named(self):
        self.assertEqual(set(SCENARIOS), {"Normal", "Peak", "Uneven", "Chaos"})

    def test_chaos_queues_keep_growing(self):
        """Chaos is oversaturated, so the queue at the end must be far longer than
        it was halfway through — if it settled, the scenario is not doing its job."""
        sim = DiscreteTimeSim("fixed-time", "Chaos", seed=3)
        for _ in range(600):
            sim.step()
        halfway = sum(len(q) for q in sim.queues.values())
        for _ in range(600):
            sim.step()
        at_end = sum(len(q) for q in sim.queues.values())
        self.assertGreater(at_end, halfway * 1.5)

    def test_chaos_waits_longer_than_peak(self):
        peak = run_simulation("fixed-time", "Peak", seed=3, ticks=1200)
        chaos = run_simulation("fixed-time", "Chaos", seed=3, ticks=1200)
        self.assertGreater(
            chaos["average_waiting_time_s"], peak["average_waiting_time_s"]
        )
        self.assertGreater(
            chaos["average_queue_length_vehicles"],
            peak["average_queue_length_vehicles"],
        )

    def test_all_behaviours_named(self):
        self.assertEqual(set(BEHAVIOURS), {"Rule-following", "Free-left", "Real-world"})

    # --- turning movements ---

    def test_every_vehicle_gets_a_movement(self):
        sim = DiscreteTimeSim("fixed-time", "Peak", seed=5)
        for _ in range(600):
            sim.step()
        self.assertGreater(len(sim.all_vehicles), 0)
        for v in sim.all_vehicles:
            self.assertIn(v.movement, config.MOVEMENTS)
            self.assertIn(v.destination(), config.APPROACHES)
            self.assertNotEqual(v.destination(), v.approach)

    def test_turn_split_roughly_matches_config(self):
        sim = DiscreteTimeSim("fixed-time", "Peak", seed=11)
        for _ in range(4000):
            sim.step()
        total = len(sim.all_vehicles)
        for movement, share in config.TURN_SPLIT.items():
            observed = sum(1 for v in sim.all_vehicles if v.movement == movement) / total
            self.assertAlmostEqual(observed, share, delta=0.05)

    def test_right_turns_wait_longest(self):
        result = run_simulation("fixed-time", "Peak", seed=2, ticks=1800)
        self.assertGreater(result["average_wait_right_s"], result["average_wait_straight_s"])

    # --- driver behaviour modes ---

    def test_rule_following_never_enters_on_red(self):
        for strategy in CONTROLLERS:
            result = run_simulation(
                strategy, "Peak", seed=4, ticks=900, behaviour="Rule-following"
            )
            self.assertEqual(result["free_left_on_red"], 0.0)
            self.assertEqual(result["right_turns_on_red"], 0.0)

    def test_free_left_filters_on_red(self):
        result = run_simulation("fixed-time", "Peak", seed=4, ticks=900, behaviour="Free-left")
        self.assertGreater(result["free_left_on_red"], 0.0)
        self.assertEqual(result["right_turns_on_red"], 0.0)

    def test_real_world_has_red_jumping_right_turns(self):
        result = run_simulation("fixed-time", "Peak", seed=4, ticks=1800, behaviour="Real-world")
        self.assertGreater(result["free_left_on_red"], 0.0)
        self.assertGreater(result["right_turns_on_red"], 0.0)

    def test_real_world_jumps_once_after_long_wait(self):
        sim = DiscreteTimeSim("fixed-time", "Peak", seed=4, behaviour="Real-world")
        for _ in range(1800):
            sim.step()
        jumped = [v for v in sim.all_vehicles if v.red_permission == "right-on-red"]
        self.assertGreater(len(jumped), 0)
        for v in jumped:
            self.assertEqual(v.movement, "right")
            self.assertTrue(v.jump_checked)
            self.assertGreaterEqual(v.wait_ticks, REAL_WORLD.right_jump_after_s)
        declined = [
            v
            for v in sim.all_vehicles
            if v.movement == "right" and v.jump_checked and v.red_permission is None
        ]
        self.assertGreater(len(declined), 0)

    def test_behaviour_modes_share_identical_traffic(self):
        """Same seed must give the same arrivals and the same turn intentions."""
        runs = {}
        for behaviour in BEHAVIOURS:
            sim = DiscreteTimeSim("fixed-time", "Peak", seed=9, behaviour=behaviour)
            for _ in range(600):
                sim.step()
            runs[behaviour] = [
                (v.vehicle_id, v.approach, v.movement, v.kind, v.arrived_tick)
                for v in sim.all_vehicles
            ]
        reference = runs["Rule-following"]
        for behaviour, arrivals in runs.items():
            self.assertEqual(arrivals, reference, f"{behaviour} saw different traffic")

    def test_free_left_reduces_left_turn_waiting(self):
        strict = run_simulation(
            "fixed-time", "Peak", seed=6, ticks=1800, behaviour="Rule-following"
        )
        filtering = run_simulation(
            "fixed-time", "Peak", seed=6, ticks=1800, behaviour="Free-left"
        )
        self.assertLess(filtering["average_wait_left_s"], strict["average_wait_left_s"])

    def test_every_vehicle_gets_a_kind(self):
        sim = DiscreteTimeSim("fixed-time", "Peak", seed=5)
        for _ in range(800):
            sim.step()
        self.assertGreater(len(sim.all_vehicles), 0)
        for v in sim.all_vehicles:
            self.assertIn(v.kind, config.VEHICLE_KINDS)

    def test_heavy_vehicles_do_not_enter_on_red(self):
        sim = DiscreteTimeSim("fixed-time", "Peak", seed=4, behaviour="Real-world")
        for _ in range(1800):
            sim.step()
        for v in sim.all_vehicles:
            if v.kind in ("truck", "bus"):
                self.assertFalse(v.released_on_red, f"{v.kind} entered on red")

    def test_buses_need_more_green_than_cars(self):
        self.assertGreater(
            config.service_ticks("bus", "straight", False),
            config.service_ticks("car", "straight", False),
        )
        self.assertGreater(
            config.service_ticks("truck", "straight", False),
            config.service_ticks("car", "straight", False),
        )


if __name__ == "__main__":
    unittest.main()
