"""Draw the junction layout used by the Godot demo -> evidence/junction_layout.png."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim import config, junction_layout as jl

EVIDENCE = ROOT / "evidence"
COLOURS = {"left": "#2ecc71", "straight": "#3498db", "right": "#e67e22"}
VIEW = 16.0


def main() -> None:
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(8.5, 8.5))

    # Carriageways and junction box
    ax.add_patch(Rectangle((-jl.ROAD_HALF, -VIEW), jl.ROAD_HALF * 2, VIEW * 2,
                           color="#2f2f33", zorder=1))
    ax.add_patch(Rectangle((-VIEW, -jl.ROAD_HALF), VIEW * 2, jl.ROAD_HALF * 2,
                           color="#2f2f33", zorder=1))
    ax.add_patch(Rectangle((-jl.JUNCTION_HALF, -jl.JUNCTION_HALF),
                           jl.JUNCTION_HALF * 2, jl.JUNCTION_HALF * 2,
                           color="#3a3a3f", zorder=2))
    for sign in (1, -1):
        ax.plot([0, 0], [sign * (jl.JUNCTION_HALF + 1), sign * VIEW],
                color="w", lw=1, ls=(0, (4, 4)), zorder=3)
        ax.plot([sign * (jl.JUNCTION_HALF + 1), sign * VIEW], [0, 0],
                color="w", lw=1, ls=(0, (4, 4)), zorder=3)

    # The twelve movements
    for approach in config.APPROACHES:
        for movement in config.MOVEMENTS:
            pts = [p for p in jl.densify(jl.path(approach, movement), 0.4)
                   if abs(p[0]) <= VIEW and abs(p[1]) <= VIEW]
            # North is -z in Godot's axes, so flip z to draw a normal map
            ax.plot([p[0] for p in pts], [-p[1] for p in pts],
                    color=COLOURS[movement], lw=2.0, alpha=0.9, zorder=4)
        x, z = jl.STOP_POINT[approach]
        ax.plot([x], [-z], marker="s", color="w", ms=7, zorder=5)
        ax.annotate(f"{approach} approach", (x, -z), textcoords="offset points",
                    xytext=(10, 8), color="w", fontsize=10, weight="bold", zorder=6)

    handles = [
        plt.Line2D([], [], color=COLOURS[m], lw=2.5,
                   label=f"{m} turn" if m != "straight" else "straight on")
        for m in config.MOVEMENTS
    ]
    ax.legend(handles=handles, loc="upper right", framealpha=0.9)
    ax.set_title("Junction layout in the Godot demo (traffic keeps left)\n"
                 "left turns hug the near corner; right turns cross the opposing lane")
    ax.set_xlabel("east  →")
    ax.set_ylabel("north  →")
    ax.set_xlim(-VIEW, VIEW)
    ax.set_ylim(-VIEW, VIEW)
    ax.set_aspect("equal")
    ax.set_facecolor("#4a7a3a")
    fig.tight_layout()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    out = EVIDENCE / "junction_layout.png"
    fig.savefig(out, dpi=140)
    print(f"Saved {out}")

    conflicts = sum(
        1
        for a in config.APPROACHES
        for ma in config.MOVEMENTS
        for b in config.APPROACHES
        for mb in config.MOVEMENTS
        if jl.conflict((a, ma), (b, mb))
    )
    print(f"Conflicting movement pairs (ordered): {conflicts}")


if __name__ == "__main__":
    main()
