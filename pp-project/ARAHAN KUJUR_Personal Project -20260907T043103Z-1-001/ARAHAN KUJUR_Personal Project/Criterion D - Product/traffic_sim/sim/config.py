"""Default timing parameters for the educational signal model.

Values are simplified defaults informed by FHWA / timing-manual style ranges
(min green, max green, passage/gap). They are not calibrated to any real junction.
"""

from __future__ import annotations

# Simulation
TICK_SECONDS = 1  # one discrete time step = 1 simulated second
DEFAULT_RUN_TICKS = 600  # 10 minutes

# Signal timing (seconds)
MIN_GREEN = 12
MAX_GREEN = 45
PASSAGE_GAP = 3  # gap-out threshold for vehicle-actuated
YELLOW = 3
ALL_RED = 1

# Fixed-time: green per phase before yellow/all-red
FIXED_GREEN_NS = 25  # North-South through phase
FIXED_GREEN_EW = 25  # East-West through phase

# Discharge: vehicles that can leave a green approach per tick
DISCHARGE_PER_TICK = 1

# Approaches
APPROACHES = ("N", "E", "S", "W")

# Phases: which approaches get green together (simple 2-phase junction)
PHASE_NS = ("N", "S")
PHASE_EW = ("E", "W")
PHASES = (PHASE_NS, PHASE_EW)

# --- Turning movements -------------------------------------------------------
# India drives on the LEFT, so a left turn is the "easy" turn (it does not cross
# oncoming traffic) and a right turn is the one that has to cut across it.
MOVEMENTS = ("left", "straight", "right")

# Share of arriving vehicles wanting each movement (must sum to 1.0)
TURN_SPLIT = {"left": 0.25, "straight": 0.55, "right": 0.20}

# Ticks the front vehicle needs to clear the stop line. There are no separate
# turning lanes in this model, so a slow right-turner blocks the cars behind it.
SERVICE_TICKS_GREEN = {"left": 1, "straight": 1, "right": 2}

# Moving on red is slower still: the driver has to pick a gap in moving traffic.
SERVICE_TICKS_ON_RED = {"left": 2, "straight": 2, "right": 2}

# Which side of the junction each movement leaves by (left-hand traffic).
TURN_DESTINATION = {
    ("N", "straight"): "S",
    ("N", "left"): "E",
    ("N", "right"): "W",
    ("S", "straight"): "N",
    ("S", "left"): "W",
    ("S", "right"): "E",
    ("E", "straight"): "W",
    ("E", "left"): "S",
    ("E", "right"): "N",
    ("W", "straight"): "E",
    ("W", "left"): "N",
    ("W", "right"): "S",
}

# --- Vehicle kinds -----------------------------------------------------------
# Same shared lane. Kinds change size, how long they occupy the stop line, and
# whether they may filter or jump on red.
VEHICLE_KINDS = ("car", "truck", "bus")

# Default city mix. Must sum to 1.0.
FLEET_SPLIT = {"car": 0.80, "truck": 0.12, "bus": 0.08}

# Extra seconds on the stop line on top of the turning-movement time.
KIND_SERVICE_EXTRA = {"car": 0, "truck": 1, "bus": 2}

# Heavy vehicles wait for green. Cars follow the driver-behaviour mode.
KIND_FREE_LEFT = {"car": True, "truck": False, "bus": False}
KIND_MAY_JUMP = {"car": True, "truck": False, "bus": False}


def service_ticks(kind: str, movement: str, on_red: bool) -> int:
    table = SERVICE_TICKS_ON_RED if on_red else SERVICE_TICKS_GREEN
    extra = KIND_SERVICE_EXTRA.get(kind, 0)
    return max(1, table[movement] + extra)


assert abs(sum(FLEET_SPLIT.values()) - 1.0) < 1e-9
assert set(FLEET_SPLIT) == set(VEHICLE_KINDS)
