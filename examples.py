#!/usr/bin/env python3
"""
examples.py — demonstrates both dispatch modes in elevator_sim.

Run:   python examples.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from elevator_sim import Config, Simulation, DISPATCH_DIRECTION, DISPATCH_DESTINATION


def run(label: str, **kwargs) -> None:
    print(f"\n{'#' * 60}")
    print(f"  {label}")
    print(f"{'#' * 60}")
    result = Simulation(Config(**kwargs)).run()
    print(result)


if __name__ == "__main__":

    # ── Side-by-side comparison: same building, same seed ───────────────────
    COMMON = dict(num_floors=15, num_elevators=4, arrival_rate=1.0,
                  duration_ticks=400, random_seed=99)

    run("Direction-based dispatch — 15 floors, 4 elevators",
        dispatch_mode=DISPATCH_DIRECTION, **COMMON)

    run("Destination dispatch    — 15 floors, 4 elevators",
        dispatch_mode=DISPATCH_DESTINATION, **COMMON)

    # ── Stressed system comparison ───────────────────────────────────────────
    STRESSED = dict(num_floors=20, num_elevators=3, arrival_rate=2.0,
                    duration_ticks=300, random_seed=7)

    run("Direction-based — stressed (20 floors, 3 elevators, high load)",
        dispatch_mode=DISPATCH_DIRECTION, **STRESSED)

    run("Destination     — stressed (20 floors, 3 elevators, high load)",
        dispatch_mode=DISPATCH_DESTINATION, **STRESSED)
