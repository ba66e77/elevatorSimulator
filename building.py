"""
building.py — the building owns all floors and the elevator bank.
"""
from __future__ import annotations
from .config import Config
from .floor import Floor
from .elevator import Elevator
from .dispatcher import Dispatcher


class Building:
    """
    Instantiate with a :class:`Config` to get a fully-wired building.

    Example
    -------
    >>> from elevator_sim import Config, Building
    >>> b = Building(Config(num_floors=20, num_elevators=4))
    >>> len(b.elevators)
    4
    >>> len(b.floors)
    20
    """

    def __init__(self, config: Config) -> None:
        config.validate()
        self.config = config

        self.floors: dict[int, Floor] = {
            n: Floor(n) for n in range(1, config.num_floors + 1)
        }

        self.elevators: list[Elevator] = [
            Elevator(
                id=i,
                num_floors=config.num_floors,
                capacity=config.elevator_capacity,
                ticks_per_floor=config.ticks_per_floor,
                door_dwell_ticks=config.door_dwell_ticks,
            )
            for i in range(config.num_elevators)
        ]

        self.dispatcher = Dispatcher()

    # ── Convenience properties ───────────────────────────────────────────────

    @property
    def num_floors(self) -> int:
        return self.config.num_floors

    @property
    def num_elevators(self) -> int:
        return self.config.num_elevators

    # ── Per-tick update ──────────────────────────────────────────────────────

    def tick(self, current_tick: int) -> None:
        """
        Advance the building one tick:
        1. Dispatcher assigns any unhandled hall calls.
        2. Every elevator advances its own state machine.
        """
        self.dispatcher.assign(self.floors, self.elevators)
        for elevator in self.elevators:
            elevator.tick(self.floors, current_tick)

    def __repr__(self) -> str:
        return (f"Building(floors={self.num_floors}, "
                f"elevators={self.num_elevators})")
