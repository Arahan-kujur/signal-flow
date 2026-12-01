"""Checks the lane layout used by the Godot demo (left-hand traffic)."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config, junction_layout as jl

MAIN_GD = ROOT.parent / "godot_traffic_sim" / "scripts" / "main.gd"


class TestJunctionGeometry(unittest.TestCase):
    @staticmethod
    def _lane_offset(point, heading):
        """The part of a position that is across the road rather than along it."""
        along = point[0] * heading[0] + point[1] * heading[1]
        return (point[0] - heading[0] * along, point[1] - heading[1] * along)

    def test_arriving_traffic_keeps_left(self):
        """India drives on the left, so every approach lane is left of its centreline."""
        for approach in config.APPROACHES:
            heading = jl.travel(approach)
            offset = self._lane_offset(jl.STOP_POINT[approach], heading)
            left = jl.left_of(heading)
            self.assertGreater(
                offset[0] * left[0] + offset[1] * left[1], 0,
                f"{approach} traffic is driving on the right",
            )

    def test_leaving_traffic_keeps_left(self):
        for side in config.APPROACHES:
            heading = jl.ARM_OUTWARD[side]
            offset = self._lane_offset(jl.EXIT_POINT[side], heading)
            left = jl.left_of(heading)
            self.assertGreater(
                offset[0] * left[0] + offset[1] * left[1], 0,
                f"traffic leaving by {side} is driving on the right",
            )

    def test_turn_names_match_the_geometry(self):
        """'left' must actually go left, not just be labelled that way."""
        for approach in config.APPROACHES:
            heading = jl.travel(approach)
            wanted = {
                "left": jl.left_of(heading),
                "straight": heading,
                "right": jl.right_of(heading),
            }
            for movement, direction in wanted.items():
                side = config.TURN_DESTINATION[(approach, movement)]
                actual = jl.ARM_OUTWARD[side]
                self.assertAlmostEqual(
                    actual[0], direction[0], places=6,
                    msg=f"{approach} {movement} leaves by the wrong arm ({side})",
                )
                self.assertAlmostEqual(actual[1], direction[1], places=6)

    def test_straight_movements_stay_in_lane(self):
        """Going straight on must not shuffle the car sideways into another lane."""
        for approach in config.APPROACHES:
            heading = jl.travel(approach)
            start = self._lane_offset(jl.STOP_POINT[approach], heading)
            exit_side = config.TURN_DESTINATION[(approach, "straight")]
            end = self._lane_offset(jl.EXIT_POINT[exit_side], heading)
            self.assertAlmostEqual(start[0], end[0], places=6,
                                   msg=f"{approach} straight changes lane")
            self.assertAlmostEqual(start[1], end[1], places=6,
                                   msg=f"{approach} straight changes lane")

    def test_every_path_stays_on_the_road(self):
        for approach in config.APPROACHES:
            for movement in config.MOVEMENTS:
                for point in jl.path(approach, movement):
                    self.assertTrue(
                        jl.on_asphalt(point),
                        f"{approach}/{movement} leaves the carriageway at {point}",
                    )

    def test_turning_car_body_stays_on_the_road(self):
        """The whole car has to fit round the corner, not just the line it follows.

        The path tests only check the centre of the car, so a body that swings off
        the tarmac mid-turn would slip past them.
        """
        for approach in config.APPROACHES:
            for movement in ("left", "right"):
                points = jl.densify(jl.path(approach, movement), 0.3)
                for here, nxt in zip(points, points[1:]):
                    heading = jl.heading_between(here, nxt)
                    for corner in jl.body_corners(here, heading):
                        self.assertTrue(
                            jl.on_asphalt(corner),
                            f"{approach}/{movement}: car corner {corner} is off the road",
                        )

    def test_left_turns_are_tighter_than_right_turns(self):
        for approach in config.APPROACHES:
            self.assertLess(
                jl.path_length(approach, "left"),
                jl.path_length(approach, "right"),
                f"{approach}: left turn should be the shorter, near-side turn",
            )

    def test_opposing_straight_movements_do_not_conflict(self):
        for a, b in (("N", "S"), ("E", "W")):
            self.assertFalse(jl.conflict((a, "straight"), (b, "straight")))

    def test_left_turn_does_not_cross_opposing_traffic(self):
        """Driving on the left, a left turn is the free one."""
        for a, b in (("N", "S"), ("S", "N"), ("E", "W"), ("W", "E")):
            self.assertFalse(
                jl.conflict((a, "left"), (b, "straight")),
                f"{a} left should not cross {b} straight",
            )

    def test_right_turn_crosses_opposing_traffic(self):
        for a, b in (("N", "S"), ("S", "N"), ("E", "W"), ("W", "E")):
            self.assertTrue(
                jl.conflict((a, "right"), (b, "straight")),
                f"{a} right must cross {b} straight",
            )

    def test_crossing_streams_conflict(self):
        """A car on the other phase always conflicts, which is why phases exist."""
        for a, b in (("N", "E"), ("N", "W"), ("S", "E"), ("S", "W")):
            self.assertTrue(jl.conflict((a, "straight"), (b, "straight")))

    def test_same_approach_never_conflicts(self):
        for approach in config.APPROACHES:
            for m1 in config.MOVEMENTS:
                for m2 in config.MOVEMENTS:
                    self.assertFalse(jl.conflict((approach, m1), (approach, m2)))

    def test_stop_line_is_outside_the_junction_box(self):
        for approach in config.APPROACHES:
            x, z = jl.STOP_POINT[approach]
            self.assertGreater(max(abs(x), abs(z)), jl.JUNCTION_HALF)

    def test_stopped_car_does_not_stick_into_the_junction(self):
        """A car halted at the stop line must keep its nose out of the box."""
        car_length = self._gd_constants()["CAR_LENGTH"]
        nose = jl.STOP_LINE - car_length / 2.0
        self.assertGreaterEqual(nose, jl.JUNCTION_HALF)

    def test_queued_cars_do_not_overlap(self):
        gd = self._gd_constants()
        self.assertGreater(gd["CAR_SPACING"], gd["CAR_LENGTH"])

    def test_car_body_constants_match_the_mesh(self):
        """main.gd decides how close cars may get from CAR_HALF_LEN / CAR_HALF_WID,
        so those have to describe the box mesh it actually draws."""
        gd = self._gd_constants()
        self.assertAlmostEqual(gd["CAR_HALF_LEN"] * 2, gd["CAR_LENGTH"], places=4)
        self.assertAlmostEqual(gd["CAR_HALF_WID"] * 2, gd["CAR_WIDTH"], places=4)
        self.assertAlmostEqual(jl.CAR_LENGTH, gd["CAR_LENGTH"], places=4)
        self.assertAlmostEqual(jl.CAR_WIDTH, gd["CAR_WIDTH"], places=4)

    def test_cars_in_neighbouring_lanes_are_not_forced_to_give_way(self):
        """The margin cars keep around each other has to be smaller than the gap
        between opposing lanes, or traffic would stop for oncoming cars it passes."""
        gd = self._gd_constants()
        reach_across = gd["CAR_HALF_WID"] + gd["BODY_MARGIN"]
        self.assertLess(reach_across * 2, jl.LANE * 2)

    def test_opposing_lanes_are_clear_of_the_conflict_radius(self):
        """Two movements are treated as crossing if their paths pass within
        CONFLICT_RADIUS, so opposing lanes must sit comfortably further apart than
        that — otherwise cars going straight past each other would give way for
        nothing. This is why the junction is as wide as it is: at the 3.8 lane
        separation it started with, the 3.4 radius had only 0.4 m of headroom.
        """
        self.assertGreater(jl.LANE * 2, jl.CONFLICT_RADIUS * 1.25)

    def test_layout_matches_the_godot_scene(self):
        """These numbers live in two languages, so drift has to be caught here."""
        gd = self._gd_constants()
        for name in ("LANE", "ROAD_HALF", "JUNCTION_HALF", "STOP_LINE", "EXIT_DIST",
                     "CONFLICT_RADIUS", "ARC_SAMPLES"):
            self.assertAlmostEqual(
                getattr(jl, name), gd[name], places=4,
                msg=f"{name} differs between junction_layout.py and main.gd",
            )

    @staticmethod
    def _gd_constants() -> dict:
        if not MAIN_GD.exists():
            raise unittest.SkipTest(f"{MAIN_GD} not found")
        text = MAIN_GD.read_text(encoding="utf-8")
        found = {
            m.group(1): float(m.group(2))
            for m in re.finditer(r"^const (\w+) := (-?[\d.]+)$", text, re.MULTILINE)
        }
        # The car body mesh is written inline rather than as a constant
        body = re.search(r"_box\(Vector3\(([\d.]+), ([\d.]+), ([\d.]+)\), Vector3\.ZERO, col\)", text)
        if body:
            found["CAR_WIDTH"] = float(body.group(1))
            found["CAR_LENGTH"] = float(body.group(3))
        return found


if __name__ == "__main__":
    unittest.main()
