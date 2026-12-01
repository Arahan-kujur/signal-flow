"""Driver behaviour modes: how closely drivers obey the signal.

The traffic scenarios (Normal / Peak / Uneven) change how many cars arrive.
These behaviour modes change how the cars behave when the light is red, which is
a separate question. Keeping them separate means the same arrival pattern can be
replayed under obedient and disobedient driving.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class DriverBehaviour:
    name: str
    # Left turns may filter through on red (the signposted "free left" turn).
    free_left_on_red: bool
    # Seconds a right-turner must wait at the front of a red before they may jump.
    # 0 means they never jump.
    right_jump_after_s: int
    # Of those who reach that wait, the share that jump. Decided once, not every tick.
    right_jump_share: float
    description: str


RULE_FOLLOWING = DriverBehaviour(
    name="Rule-following",
    free_left_on_red=False,
    right_jump_after_s=0,
    right_jump_share=0.0,
    description="Nobody enters on red. Left turns still happen, but only on green.",
)

FREE_LEFT = DriverBehaviour(
    name="Free-left",
    free_left_on_red=True,
    right_jump_after_s=0,
    right_jump_share=0.0,
    description="Left turns may filter on red if the box is clear. Straight and right wait.",
)

REAL_WORLD = DriverBehaviour(
    name="Real-world",
    free_left_on_red=True,
    right_jump_after_s=25,
    right_jump_share=0.35,
    description="Free lefts with give-way, plus some right-turners who jump after a long red.",
)

BEHAVIOURS: Dict[str, DriverBehaviour] = {
    "Rule-following": RULE_FOLLOWING,
    "Free-left": FREE_LEFT,
    "Real-world": REAL_WORLD,
}

DEFAULT_BEHAVIOUR = "Rule-following"


def get_behaviour(name: str) -> DriverBehaviour:
    if name not in BEHAVIOURS:
        raise KeyError(f"Unknown behaviour '{name}'. Choose from: {list(BEHAVIOURS)}")
    return BEHAVIOURS[name]


def behaviour_table() -> str:
    lines = [
        "Driver behaviour modes",
        "Mode | Free left on red | Jump red after (s) | Share who jump | Meaning",
        "-----|------------------|--------------------|----------------|--------",
    ]
    for b in BEHAVIOURS.values():
        lines.append(
            f"{b.name} | {'yes' if b.free_left_on_red else 'no'} | "
            f"{b.right_jump_after_s} | {b.right_jump_share:.2f} | {b.description}"
        )
    return "\n".join(lines)
