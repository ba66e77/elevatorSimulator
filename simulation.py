"""
simulation.py — the discrete-tick event loop and result reporting.
"""
from __future__ import annotations
import random
import statistics
from dataclasses import dataclass, field

from .config import Config
from .building import Building
from .passenger import Passenger, _new_id


@dataclass
class SimulationResult:
    """Aggregate statistics collected after a completed run."""
    config: Config
    duration_ticks: int

    total_passengers_generated: int
    total_passengers_served: int       # exited elevator
    total_passengers_stranded: int     # still waiting or riding at end

    avg_wait_ticks: float | None       # None if no one was served
    median_wait_ticks: float | None
    max_wait_ticks: int | None

    avg_travel_ticks: float | None
    median_travel_ticks: float | None
    max_travel_ticks: int | None

    avg_total_ticks: float | None
    elevator_utilization: list[float]  # fraction of ticks each car was busy

    all_passengers: list[Passenger] = field(repr=False)

    def summary(self) -> str:
        lines = [
            "═" * 55,
            "  ELEVATOR SIMULATION RESULTS",
            "═" * 55,
            f"  Building      : {self.config.num_floors} floors, "
            f"{self.config.num_elevators} elevator(s)",
            f"  Duration       : {self.duration_ticks} ticks",
            f"  Arrival rate   : {self.config.arrival_rate:.2f} passengers/tick",
            "─" * 55,
            f"  Generated      : {self.total_passengers_generated}",
            f"  Served         : {self.total_passengers_served}",
            f"  Stranded       : {self.total_passengers_stranded}",
            "─" * 55,
        ]

        def fmt(val: float | int | None) -> str:
            return f"{val:.1f}" if isinstance(val, float) else (str(val) if val is not None else "N/A")

        lines += [
            f"  Avg wait       : {fmt(self.avg_wait_ticks)} ticks",
            f"  Median wait    : {fmt(self.median_wait_ticks)} ticks",
            f"  Max wait       : {fmt(self.max_wait_ticks)} ticks",
            "─" * 55,
            f"  Avg travel     : {fmt(self.avg_travel_ticks)} ticks",
            f"  Median travel  : {fmt(self.median_travel_ticks)} ticks",
            f"  Max travel     : {fmt(self.max_travel_ticks)} ticks",
            "─" * 55,
            f"  Avg total time : {fmt(self.avg_total_ticks)} ticks",
            "─" * 55,
        ]
        for i, util in enumerate(self.elevator_utilization):
            lines.append(f"  Elevator {i:>2}    : {util * 100:.1f}% utilization")
        lines.append("═" * 55)
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.summary()


class Simulation:
    """
    Run a full elevator simulation.

    Parameters
    ----------
    config : Config
        All simulation parameters including num_floors and num_elevators.

    Example
    -------
    >>> from elevator_sim import Config, Simulation
    >>> result = Simulation(Config(num_floors=15, num_elevators=4)).run()
    >>> print(result)
    """

    def __init__(self, config: Config) -> None:
        config.validate()
        self.config = config
        self._rng = random.Random(config.random_seed)

    def run(self, verbose: bool = False) -> SimulationResult:
        """Execute the simulation and return a :class:`SimulationResult`."""
        building = Building(self.config)
        all_passengers: list[Passenger] = []

        for tick in range(1, self.config.duration_ticks + 1):
            # 1. Generate arrivals (Poisson process)
            new_arrivals = self._generate_arrivals(tick, building)
            all_passengers.extend(new_arrivals)

            # 2. Advance building (dispatch + elevator state machines)
            building.tick(tick)

            if verbose and tick % 20 == 0:
                self._print_snapshot(tick, building, all_passengers)

        return self._collect_results(all_passengers, building)

    # ── Private helpers ──────────────────────────────────────────────────────

    def _generate_arrivals(self, tick: int, building: Building) -> list[Passenger]:
        """Draw arrivals from a Poisson distribution and place on floors."""
        n = self._rng.poisson_approx(self.config.arrival_rate)
        arrivals: list[Passenger] = []
        floors = list(building.floors.keys())
        for _ in range(n):
            origin = self._rng.choice(floors)
            # Destination must differ from origin
            choices = [f for f in floors if f != origin]
            if not choices:
                continue
            destination = self._rng.choice(choices)
            p = Passenger(origin=origin, destination=destination, arrived_tick=tick)
            building.floors[origin].add_passenger(p)
            arrivals.append(p)
        return arrivals

    @staticmethod
    def _print_snapshot(tick: int, building: Building, all_passengers: list[Passenger]) -> None:
        served = sum(1 for p in all_passengers if p.exited_tick is not None)
        print(f"[Tick {tick:>4}] Passengers: generated={len(all_passengers)}, "
              f"served={served}")
        for e in building.elevators:
            print(f"         {e}")

    def _collect_results(
        self,
        all_passengers: list[Passenger],
        building: Building,
    ) -> SimulationResult:
        served = [p for p in all_passengers if p.exited_tick is not None]
        stranded = len(all_passengers) - len(served)

        wait_times = [p.wait_ticks for p in served if p.wait_ticks is not None]
        travel_times = [p.travel_ticks for p in served if p.travel_ticks is not None]
        total_times = [p.total_ticks for p in served if p.total_ticks is not None]

        def safe_mean(lst: list) -> float | None:
            return statistics.mean(lst) if lst else None

        def safe_median(lst: list) -> float | None:
            return statistics.median(lst) if lst else None

        utilization = [
            e.ticks_busy / e.total_ticks if e.total_ticks > 0 else 0.0
            for e in building.elevators
        ]

        return SimulationResult(
            config=self.config,
            duration_ticks=self.config.duration_ticks,
            total_passengers_generated=len(all_passengers),
            total_passengers_served=len(served),
            total_passengers_stranded=stranded,
            avg_wait_ticks=safe_mean(wait_times),
            median_wait_ticks=safe_median(wait_times),
            max_wait_ticks=max(wait_times) if wait_times else None,
            avg_travel_ticks=safe_mean(travel_times),
            median_travel_ticks=safe_median(travel_times),
            max_travel_ticks=max(travel_times) if travel_times else None,
            avg_total_ticks=safe_mean(total_times),
            elevator_utilization=utilization,
            all_passengers=all_passengers,
        )


# ── Monkey-patch a Poisson sampler onto random.Random ───────────────────────
# Python's stdlib doesn't include a Poisson RNG, so we attach one.

def _poisson(self: random.Random, lam: float) -> int:
    """Knuth's algorithm for small λ."""
    L = 2.718281828459045 ** (-lam)   # e^(-λ)
    k, p = 0, 1.0
    while p > L:
        k += 1
        p *= self.random()
    return k - 1

random.Random.poisson_approx = _poisson  # type: ignore[attr-defined]
