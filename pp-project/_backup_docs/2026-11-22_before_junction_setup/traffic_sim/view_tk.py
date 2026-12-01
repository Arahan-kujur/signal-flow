"""Reliable 2D viewer (tkinter — built into Python).

Optional 2D fallback. Preferred visual product is the Godot 4 project in ../godot_traffic_sim/.
Same simulation engine as main.py.
"""

from __future__ import annotations

import random
import sys
import tkinter as tk
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sim.behaviour import BEHAVIOURS
from sim.controllers import CONTROLLERS
from sim.engine import DiscreteTimeSim
from sim.scenarios import SCENARIOS

STRATEGIES = list(CONTROLLERS.keys())
SCENARIOS_LIST = list(SCENARIOS.keys())
BEHAVIOURS_LIST = list(BEHAVIOURS.keys())

W, H = 900, 700
CX, CY = W // 2, H // 2 + 20
ROAD = 70

# Turning intention is colour-coded so viewers can see why a queue is slow.
MOVEMENT_COLOUR = {"left": "#2ecc71", "straight": "#3498db", "right": "#e67e22"}
MOVEMENT_LETTER = {"left": "L", "straight": "S", "right": "R"}


class App:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("PP Traffic Junction — 2D Viewer")
        self.strategy_i = 0
        self.scenario_i = 1
        self.behaviour_i = 0
        self.seed = 1
        self.paused = False
        self.sim = self._new_sim()

        top = tk.Frame(self.root)
        top.pack(fill=tk.X, padx=8, pady=6)
        tk.Button(top, text="Fixed-time (1)", command=lambda: self.set_strategy(0)).pack(side=tk.LEFT, padx=2)
        tk.Button(top, text="Queue (2)", command=lambda: self.set_strategy(1)).pack(side=tk.LEFT, padx=2)
        tk.Button(top, text="Actuated (3)", command=lambda: self.set_strategy(2)).pack(side=tk.LEFT, padx=2)
        # Built from the scenario list rather than typed out, so adding a scenario
        # in scenarios.py gives it a button here automatically
        for i, name in enumerate(SCENARIOS_LIST):
            pad = 8 if i == 0 else 2
            tk.Button(
                top, text=name, command=lambda i=i: self.set_scenario(i)
            ).pack(side=tk.LEFT, padx=pad)
        tk.Button(top, text="Behaviour (B)", command=self.cycle_behaviour).pack(side=tk.LEFT, padx=8)
        tk.Button(top, text="Pause", command=self.toggle_pause).pack(side=tk.LEFT, padx=8)
        tk.Button(top, text="Restart", command=self.restart).pack(side=tk.LEFT, padx=2)

        self.info = tk.Label(self.root, text="", font=("Consolas", 11), justify=tk.LEFT, anchor="w")
        self.info.pack(fill=tk.X, padx=10)
        self.info2 = tk.Label(self.root, text="", font=("Consolas", 11), justify=tk.LEFT, anchor="w")
        self.info2.pack(fill=tk.X, padx=10)

        self.canvas = tk.Canvas(self.root, width=W, height=H, bg="#2d7a38")
        self.canvas.pack(padx=8, pady=8)

        self.root.bind("1", lambda e: self.set_strategy(0))
        self.root.bind("2", lambda e: self.set_strategy(1))
        self.root.bind("3", lambda e: self.set_strategy(2))
        for key, name in (("n", "Normal"), ("p", "Peak"), ("u", "Uneven"), ("c", "Chaos")):
            if name in SCENARIOS_LIST:
                index = SCENARIOS_LIST.index(name)
                self.root.bind(key, lambda e, i=index: self.set_scenario(i))
        self.root.bind("b", lambda e: self.cycle_behaviour())
        self.root.bind("<space>", lambda e: self.toggle_pause())
        self.root.bind("r", lambda e: self.restart())

        self.tick()
        self.root.mainloop()

    def _new_sim(self) -> DiscreteTimeSim:
        sim = DiscreteTimeSim(
            strategy=STRATEGIES[self.strategy_i],
            scenario=SCENARIOS_LIST[self.scenario_i],
            seed=self.seed,
            behaviour=BEHAVIOURS_LIST[self.behaviour_i],
        )
        for _ in range(60):
            sim.step()
        return sim

    def set_strategy(self, i: int) -> None:
        self.strategy_i = i
        self.restart()

    def set_scenario(self, i: int) -> None:
        self.scenario_i = i
        self.restart()

    def cycle_behaviour(self) -> None:
        self.behaviour_i = (self.behaviour_i + 1) % len(BEHAVIOURS_LIST)
        self.restart()

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def restart(self) -> None:
        self.seed = random.randint(1, 9999)
        self.sim = self._new_sim()

    def tick(self) -> None:
        if not self.paused:
            for _ in range(3):
                self.sim.step()
        self.draw()
        self.root.after(50, self.tick)

    def _car_xy(self, approach: str, index: int):
        if approach == "N":
            return CX - 22, CY - ROAD - 30 - index * 28
        if approach == "S":
            return CX + 22, CY + ROAD + 30 + index * 28
        if approach == "E":
            return CX + ROAD + 30 + index * 28, CY + 22
        return CX - ROAD - 30 - index * 28, CY - 22

    def draw(self) -> None:
        c = self.canvas
        c.delete("all")
        snap = self.sim.live_snapshot()

        # Roads
        c.create_rectangle(CX - ROAD, 40, CX + ROAD, H - 40, fill="#333338", outline="")
        c.create_rectangle(40, CY - ROAD, W - 40, CY + ROAD, fill="#333338", outline="")
        c.create_rectangle(CX - ROAD - 8, CY - ROAD - 8, CX + ROAD + 8, CY + ROAD + 8, fill="#444448", outline="")

        # Lights
        light_xy = {
            "N": (CX + ROAD + 25, CY - ROAD - 10),
            "S": (CX - ROAD - 25, CY + ROAD + 10),
            "E": (CX + ROAD + 10, CY + ROAD + 25),
            "W": (CX - ROAD - 10, CY - ROAD - 25),
        }
        colour = {"red": "#e74c3c", "amber": "#f39c12", "green": "#2ecc71"}
        for a, (x, y) in light_xy.items():
            col = colour.get(snap["colours"][a], "#e74c3c")
            c.create_oval(x - 16, y - 16, x + 16, y + 16, fill=col, outline="white", width=2)
            c.create_text(x, y - 28, text=a, fill="white", font=("Arial", 12, "bold"))

        # Cars in queues, coloured and labelled by turning intention
        for v in snap["vehicles"]:
            if v["index"] > 9:
                continue
            x, y = self._car_xy(v["approach"], v["index"])
            c.create_rectangle(
                x - 12, y - 10, x + 12, y + 10,
                fill=MOVEMENT_COLOUR[v["movement"]],
                outline="black",
            )
            c.create_text(
                x, y, text=MOVEMENT_LETTER[v["movement"]],
                fill="black", font=("Arial", 9, "bold"),
            )

        # Legend
        lx, ly = 60, 60
        c.create_text(lx, ly - 22, text="Turning intention", fill="white",
                      anchor="w", font=("Arial", 11, "bold"))
        for i, movement in enumerate(("left", "straight", "right")):
            c.create_rectangle(lx, ly + i * 24 - 8, lx + 24, ly + i * 24 + 8,
                               fill=MOVEMENT_COLOUR[movement], outline="black")
            c.create_text(lx + 32, ly + i * 24, text=movement, fill="white",
                          anchor="w", font=("Arial", 10))

        q = snap["queues"]
        L = snap["colours"]
        comp = snap["queue_composition"]
        status = "PAUSED" if self.paused else "RUNNING"
        self.info.config(
            text=(
                f"Strategy: {snap['strategy']}   Scenario: {snap['scenario']}   "
                f"Behaviour: {snap['behaviour']}   "
                f"Queues N/E/S/W: {q['N']}/{q['E']}/{q['S']}/{q['W']}   "
                f"Lights: {L['N'][0]}/{L['E'][0]}/{L['S'][0]}/{L['W'][0]}   "
                f"Wait: {snap['average_waiting_time_s']:.1f}s   "
                f"Thru: {snap['throughput_vehicles_per_hour']:.0f} vph   "
                f"t={snap['tick']}s [{status}]"
            )
        )
        waiting_right = sum(comp[a]["right"] for a in comp)
        self.info2.config(
            text=(
                f"Right-turners waiting: {waiting_right}   "
                f"Avg right-turn wait: {snap['average_wait_right_s']:.1f}s   "
                f"Free lefts on red: {snap['free_left_on_red']}   "
                f"Right turns on red: {snap['right_turns_on_red']}"
            )
        )


if __name__ == "__main__":
    App()
