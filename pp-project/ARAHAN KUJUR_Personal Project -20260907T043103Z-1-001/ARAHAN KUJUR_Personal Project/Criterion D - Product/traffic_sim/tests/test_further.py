"""Tests for the further development added after the product deadline."""

import unittest

from sim import config
from sim.scenarios import SCENARIOS
from sim.webster import LOST_TIME_PER_PHASE, MAX_CYCLE, webster_greens
from further_analysis import run, uniform


class TestWebster(unittest.TestCase):
    def test_greens_fill_the_cycle(self):
        for name, s in SCENARIOS.items():
            cycle, g_ns, g_ew = webster_greens(s.arrival_rate)
            lost = LOST_TIME_PER_PHASE * len(config.PHASES)
            # rounding may move the total by a second or two either way
            self.assertLessEqual(abs(g_ns + g_ew + lost - cycle), 2, name)

    def test_busier_phase_gets_more_green(self):
        _, g_ns, g_ew = webster_greens({"N": 0.28, "E": 0.10, "S": 0.10, "W": 0.10})
        self.assertGreater(g_ns, g_ew)

    def test_overfull_junction_uses_longest_cycle(self):
        cycle, _, _ = webster_greens(SCENARIOS["Chaos"].arrival_rate)
        self.assertEqual(cycle, MAX_CYCLE)


class TestFurtherRuns(unittest.TestCase):
    def test_same_seed_gives_same_result(self):
        a = run("queue-responsive", uniform(0.5), seed=3, warm_up=60, measure=200)
        b = run("queue-responsive", uniform(0.5), seed=3, warm_up=60, measure=200)
        self.assertEqual(a, b)

    def test_warm_up_is_not_measured(self):
        r = run("fixed-time", uniform(0.3), seed=1, warm_up=300, measure=100)
        # throughput is per measured hour, so 100 measured seconds cannot
        # show more vehicles than could physically leave in 100 seconds
        self.assertLessEqual(r["vehicles_exited"], 4 * 100)
        self.assertEqual(r["run_ticks"], 100)

    def test_no_illegal_red_running(self):
        for strategy in ("fixed-time", "fixed-time (Webster)", "queue-responsive", "vehicle-actuated"):
            r = run(strategy, uniform(0.9), seed=2, warm_up=60, measure=300)
            self.assertEqual(r["red_light_violations"], 0, strategy)


if __name__ == "__main__":
    unittest.main()
