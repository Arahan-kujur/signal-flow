"""Checks the scenarios, and that the Godot demo uses the same traffic as the model.

The arrival rates exist twice — once in Python for the experiments, once in GDScript
for the 3D demo — because the two halves of the product do not share code. They had
silently drifted apart: the demo was running Normal at 0.10 while the graphs used
0.12, so the thing being demonstrated was about 20% quieter than the thing being
measured. Nothing caught it, so this does.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config, scenarios as sc

TRAFFIC_SIM_GD = ROOT.parent / "godot_traffic_sim" / "scripts" / "traffic_sim.gd"


def _godot_arrival_rates() -> dict:
    """Parse the ARRIVAL_RATES constant out of traffic_sim.gd."""
    if not TRAFFIC_SIM_GD.exists():
        raise unittest.SkipTest(f"{TRAFFIC_SIM_GD} not found")
    text = TRAFFIC_SIM_GD.read_text(encoding="utf-8")
    block = re.search(r"const ARRIVAL_RATES := \{(.*?)\n\}", text, re.DOTALL)
    if block is None:
        raise AssertionError("could not find ARRIVAL_RATES in traffic_sim.gd")
    out = {}
    for name, body in re.findall(r'"(\w+)":\s*\{([^}]*)\}', block.group(1)):
        out[name] = {
            arm: float(value)
            for arm, value in re.findall(r'"(\w)":\s*([\d.]+)', body)
        }
    return out


class TestScenarioRates(unittest.TestCase):
    def test_capacity_estimate_matches_the_timing_config(self):
        """The capacity number the scenarios are judged against has to follow from
        the signal timings, not be a figure someone typed in once."""
        cycle = (
            config.FIXED_GREEN_NS + config.YELLOW + config.ALL_RED
            + config.FIXED_GREEN_EW + config.YELLOW + config.ALL_RED
        )
        mean_service = sum(
            config.TURN_SPLIT[m] * config.SERVICE_TICKS_GREEN[m] for m in config.MOVEMENTS
        )
        per_cycle = config.FIXED_GREEN_NS / mean_service
        capacity = per_cycle / cycle
        self.assertAlmostEqual(capacity, sc.APPROACH_CAPACITY, delta=0.02)

    def test_chaos_is_beyond_capacity(self):
        self.assertGreater(sc.busiest_load(sc.CHAOS), 1.0)

    def test_quieter_scenarios_are_within_capacity(self):
        for scenario in (sc.NORMAL, sc.PEAK, sc.UNEVEN):
            self.assertLess(
                sc.busiest_load(scenario), 1.0,
                f"{scenario.name} should be a junction that can cope",
            )

    def test_scenarios_get_busier_in_order(self):
        """Each scenario leans on its busiest approach harder than the last.

        Deliberately not comparing total arrivals: Uneven has fewer cars in total
        than Peak (0.58 against 0.80) because only one arm is loaded. The busiest
        approach is what decides whether a junction copes, so that is the ordering
        that actually means something.
        """
        order = [sc.NORMAL, sc.PEAK, sc.UNEVEN, sc.CHAOS]
        loads = [sc.busiest_load(s) for s in order]
        self.assertEqual(
            loads, sorted(loads),
            "scenarios should get progressively harder on their busiest approach",
        )

    def test_godot_demo_uses_the_same_arrival_rates(self):
        godot = _godot_arrival_rates()
        self.assertEqual(
            set(godot), set(sc.SCENARIOS),
            "traffic_sim.gd and scenarios.py offer different scenarios",
        )
        for name, scenario in sc.SCENARIOS.items():
            for arm, rate in scenario.arrival_rate.items():
                self.assertAlmostEqual(
                    godot[name][arm], rate, places=4,
                    msg=f"{name}/{arm}: demo uses {godot[name][arm]}, model uses {rate}",
                )

    def test_godot_scenario_list_matches(self):
        """main.gd drives the on-screen buttons from its own list of names."""
        main_gd = ROOT.parent / "godot_traffic_sim" / "scripts" / "main.gd"
        if not main_gd.exists():
            raise unittest.SkipTest(f"{main_gd} not found")
        found = re.search(r"const SCENARIOS := \[(.*?)\]", main_gd.read_text(encoding="utf-8"))
        self.assertIsNotNone(found, "could not find SCENARIOS in main.gd")
        names = re.findall(r'"([^"]+)"', found.group(1))
        # "Your road" is not a fixed level: its rates are the counts the user types
        # in, so there is nothing on the Python side to compare it with.
        fixed = set(names) - {"Your road"}
        self.assertEqual(fixed, set(sc.SCENARIOS))


if __name__ == "__main__":
    unittest.main()
