"""Lane geometry of the Godot visual demo, kept in Python so it can be tested.

The Python model itself does not need coordinates — it only tracks queues. These
constants mirror godot_traffic_sim/scripts/main.gd so the layout rules (traffic
keeps left, straight movements stay in lane, which turns cross which) can be
checked automatically instead of by squinting at the 3D demo.

Axes match Godot: points are (x, z) with y up. Nothing here is hand-placed per
arm; every lane is derived from the direction of travel, because working out
"which side is the driver's left" by hand is exactly how the sides got swapped
the first time.
"""

from __future__ import annotations

from math import hypot
from typing import Dict, List, Tuple

from . import config

LANE = 2.6  # lane centre offset from the road centreline
ROAD_HALF = 5.2  # half width of one carriageway
JUNCTION_HALF = 5.2  # half width of the junction box
STOP_LINE = 7.0  # junction centre to stop line (a stopped car stays clear of the box)
EXIT_DIST = 45.0  # how far past the junction a car drives before it is removed
ARC_SAMPLES = 12  # samples along the turn inside the junction
DENSIFY_SPACING = 0.6
CONFLICT_RADIUS = 3.4  # matches MIN_GAP in main.gd; opposing lanes sit 5.2 apart
CAR_LENGTH = 2.9  # car body, used to check a stopped car stays out of the box
CAR_WIDTH = 1.5
JUNCTION_MARGIN = JUNCTION_HALF + 1.2

Point = Tuple[float, float]

# Direction pointing out of the junction along each arm. In Godot's axes the
# forward direction is -z, so the "north" arm lies at negative z.
ARM_OUTWARD: Dict[str, Point] = {
    "N": (0.0, -1.0),
    "S": (0.0, 1.0),
    "E": (1.0, 0.0),
    "W": (-1.0, 0.0),
}


def travel(approach: str) -> Point:
    """Direction a car on this approach is driving (inwards, towards the junction)."""
    out = ARM_OUTWARD[approach]
    return (-out[0], -out[1])


def left_of(d: Point) -> Point:
    """The driver's left, for a driver heading in direction d with y up.

    right = d x up = (-dz, dx), so left is the negative of that.
    """
    return (d[1], -d[0])


def right_of(d: Point) -> Point:
    return (-d[1], d[0])


def _lane_offset(base: Point, distance: float, heading: Point) -> Point:
    """A point `distance` out along `base`, shifted into the left-hand lane."""
    left = left_of(heading)
    return (base[0] * distance + left[0] * LANE, base[1] * distance + left[1] * LANE)


def stop_point(approach: str) -> Point:
    return _lane_offset(ARM_OUTWARD[approach], STOP_LINE, travel(approach))


def entry_edge(approach: str) -> Point:
    """Where the approach lane meets the junction box."""
    return _lane_offset(ARM_OUTWARD[approach], JUNCTION_HALF, travel(approach))


def exit_point(side: str) -> Point:
    """Far end of the outbound lane on the given arm."""
    return _lane_offset(ARM_OUTWARD[side], EXIT_DIST, ARM_OUTWARD[side])


def exit_edge(side: str) -> Point:
    """Where the outbound lane leaves the junction box."""
    return _lane_offset(ARM_OUTWARD[side], JUNCTION_HALF, ARM_OUTWARD[side])


STOP_POINT: Dict[str, Point] = {a: stop_point(a) for a in ARM_OUTWARD}
EXIT_POINT: Dict[str, Point] = {a: exit_point(a) for a in ARM_OUTWARD}
TRAVEL: Dict[str, Point] = {a: travel(a) for a in ARM_OUTWARD}


def _bezier(p0: Point, p1: Point, p2: Point, t: float) -> Point:
    inv = 1.0 - t
    return (
        p0[0] * inv * inv + p1[0] * 2 * inv * t + p2[0] * t * t,
        p0[1] * inv * inv + p1[1] * 2 * inv * t + p2[1] * t * t,
    )


def _corner(inner: Point, d_in: Point, outer: Point, d_out: Point) -> Point:
    """Where the inbound and outbound lane centrelines meet."""
    l_out = left_of(d_out)
    denom = d_in[0] * l_out[0] + d_in[1] * l_out[1]
    t = ((outer[0] - inner[0]) * l_out[0] + (outer[1] - inner[1]) * l_out[1]) / denom
    return (inner[0] + d_in[0] * t, inner[1] + d_in[1] * t)


def path(approach: str, movement: str) -> List[Point]:
    """Straight up to the junction, turn inside it, then straight out again.

    Turning only inside the box is what makes it look like a real junction: a
    single long curve to the horizon leaves cars still steering hundreds of
    metres down the exit road.
    """
    stop = STOP_POINT[approach]
    side = config.TURN_DESTINATION[(approach, movement)]
    far = EXIT_POINT[side]
    if movement == "straight":
        return [stop, far]
    inner = entry_edge(approach)
    outer = exit_edge(side)
    ctrl = _corner(inner, travel(approach), outer, ARM_OUTWARD[side])
    points = [stop, inner]
    points += [
        _bezier(inner, ctrl, outer, i / ARC_SAMPLES) for i in range(1, ARC_SAMPLES + 1)
    ]
    points.append(far)
    return points


def densify(points: List[Point], spacing: float = DENSIFY_SPACING) -> List[Point]:
    """Resample a polyline at a fixed spacing so conflict tests cannot miss a crossing."""
    out: List[Point] = [points[0]]
    for a, b in zip(points, points[1:]):
        length = hypot(b[0] - a[0], b[1] - a[1])
        steps = max(int(length / spacing), 1)
        for i in range(1, steps + 1):
            t = i / steps
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def heading_between(a: Point, b: Point) -> Point:
    """Unit direction from a to b."""
    length = hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / length, (b[1] - a[1]) / length)


def body_corners(point: Point, heading: Point) -> List[Point]:
    """The four corners of a car centred on `point` and facing `heading`.

    Needed because a car is not a dot: the junction has to be wide enough that the
    body of a turning car stays on the tarmac, not just the line it drives along.
    """
    half_len = CAR_LENGTH / 2.0
    half_wid = CAR_WIDTH / 2.0
    side = right_of(heading)
    return [
        (
            point[0] + heading[0] * along + side[0] * across,
            point[1] + heading[1] * along + side[1] * across,
        )
        for along in (half_len, -half_len)
        for across in (half_wid, -half_wid)
    ]


def path_length(approach: str, movement: str) -> float:
    points = path(approach, movement)
    return sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def in_junction(p: Point) -> bool:
    return abs(p[0]) < JUNCTION_MARGIN and abs(p[1]) < JUNCTION_MARGIN


def on_asphalt(p: Point) -> bool:
    """True if the point lies on one of the two carriageways (or the junction box)."""
    return abs(p[0]) <= ROAD_HALF or abs(p[1]) <= ROAD_HALF


def conflict(a: Tuple[str, str], b: Tuple[str, str]) -> bool:
    """Do two movements cross inside the junction? Same approach never conflicts."""
    if a == b or a[0] == b[0]:
        return False
    pa = [p for p in densify(path(*a)) if in_junction(p)]
    pb = [p for p in densify(path(*b)) if in_junction(p)]
    return any(
        hypot(x[0] - y[0], x[1] - y[1]) < CONFLICT_RADIUS for x in pa for y in pb
    )
