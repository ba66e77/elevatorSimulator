"""
elevator.py — the elevator car state machine.

States
------
IDLE        Car is stationary, doors closed, no targets.
MOVING_UP   Car is travelling upward toward the next target floor.
MOVING_DOWN Car is travelling downward toward the next target floor.
LOADING     Car is stopped with doors open (loading/unloading passengers).
"""
from __future__ import annotations
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .passenger import Passenger
    from .floor import Floor


class ElevatorState(Enum):
    IDLE = auto()
    MOVING_UP = auto()
    MOVING_DOWN = auto()
    LOADING = auto()


class Elevator:
    def __init__(
        self,
        id: int,
        num_floors: int,
        capacity: int,
        ticks_per_floor: int,
        door_dwell_ticks: int,
    ) -> None:
        self.id = id
        self.num_floors = num_floors
        self.capacity = capacity
        self.ticks_per_floor = ticks_per_floor
        self.door_dwell_ticks = door_dwell_ticks

        # ── Runtime state ────────────────────────────────────────────────────
        self.current_floor: int = 1
        self.state: ElevatorState = ElevatorState.IDLE
        self.passengers: list[Passenger] = []

        # Floors the car must stop at (sorted set maintained as a list)
        self._targets: set[int] = set()

        # Ticks remaining in current movement or dwell
        self._ticks_remaining: int = 0

        # Direction the car last moved (used for directional affinity)
        self._last_direction: str = "up"

        # Metrics
        self.ticks_busy: int = 0   # ticks spent NOT in IDLE
        self.total_ticks: int = 0

    # ── Public API ───────────────────────────────────────────────────────────

    @property
    def is_idle(self) -> bool:
        return self.state == ElevatorState.IDLE

    @property
    def direction(self) -> str | None:
        """Current travel direction, or None if idle/loading."""
        if self.state == ElevatorState.MOVING_UP:
            return "up"
        if self.state == ElevatorState.MOVING_DOWN:
            return "down"
        return None

    @property
    def spaces_available(self) -> int:
        return self.capacity - len(self.passengers)

    @property
    def is_full(self) -> bool:
        return self.spaces_available == 0

    def add_target(self, floor: int) -> None:
        """Ask the elevator to stop at *floor* (e.g. assigned by dispatcher)."""
        if 1 <= floor <= self.num_floors:
            self._targets.add(floor)

    # ── Tick update ──────────────────────────────────────────────────────────

    def tick(self, floors: dict[int, Floor], current_tick: int) -> None:
        """Advance the elevator by one simulation tick."""
        self.total_ticks += 1
        if self.state != ElevatorState.IDLE:
            self.ticks_busy += 1

        if self.state == ElevatorState.IDLE:
            self._handle_idle()
        elif self.state in (ElevatorState.MOVING_UP, ElevatorState.MOVING_DOWN):
            self._handle_moving(floors, current_tick)
        elif self.state == ElevatorState.LOADING:
            self._handle_loading(floors, current_tick)

    # ── Private helpers ──────────────────────────────────────────────────────

    def _handle_idle(self) -> None:
        if not self._targets:
            return
        next_floor = self._choose_next_target()
        self._begin_moving_to(next_floor)

    def _handle_moving(self, floors: dict[int, Floor], current_tick: int) -> None:
        self._ticks_remaining -= 1
        if self._ticks_remaining > 0:
            return

        # Arrived at a floor
        if self.state == ElevatorState.MOVING_UP:
            self.current_floor = min(self.current_floor + 1, self.num_floors)
        else:
            self.current_floor = max(self.current_floor - 1, 1)

        self._targets.discard(self.current_floor)
        self._begin_loading()

    def _handle_loading(self, floors: dict[int, Floor], current_tick: int) -> None:
        self._ticks_remaining -= 1
        if self._ticks_remaining > 0:
            return

        # Doors closing — first unload, then load
        self._unload_passengers(current_tick)
        self._load_passengers(floors[self.current_floor], current_tick)

        # Decide what to do next
        if self._targets:
            next_floor = self._choose_next_target()
            self._begin_moving_to(next_floor)
        else:
            self.state = ElevatorState.IDLE

    def _unload_passengers(self, current_tick: int) -> None:
        remaining = []
        for p in self.passengers:
            if p.destination == self.current_floor:
                p.exited_tick = current_tick
            else:
                remaining.append(p)
        self.passengers = remaining

    def _load_passengers(self, floor: Floor, current_tick: int) -> None:
        if self.spaces_available == 0:
            return
        # Load passengers travelling in our preferred direction first
        for direction in (self._last_direction,
                          "down" if self._last_direction == "up" else "up"):
            if self.spaces_available == 0:
                break
            boarded = floor.board_passengers(direction, self.spaces_available, current_tick)
            for p in boarded:
                self.passengers.append(p)
                self.add_target(p.destination)

    def _begin_moving_to(self, target: int) -> None:
        if target > self.current_floor:
            self.state = ElevatorState.MOVING_UP
            self._last_direction = "up"
        else:
            self.state = ElevatorState.MOVING_DOWN
            self._last_direction = "down"
        self._ticks_remaining = self.ticks_per_floor

    def _begin_loading(self) -> None:
        self.state = ElevatorState.LOADING
        self._ticks_remaining = self.door_dwell_ticks

    def _choose_next_target(self) -> int:
        """
        SCAN algorithm: continue in the current direction while targets exist
        ahead; reverse only when no more targets remain in that direction.
        """
        if self._last_direction == "up":
            above = [f for f in self._targets if f > self.current_floor]
            if above:
                return min(above)
            return max(self._targets)   # reverse
        else:
            below = [f for f in self._targets if f < self.current_floor]
            if below:
                return max(below)
            return min(self._targets)   # reverse

    # ── Representation ───────────────────────────────────────────────────────

    def __repr__(self) -> str:
        return (f"Elevator(id={self.id}, floor={self.current_floor}, "
                f"state={self.state.name}, "
                f"passengers={len(self.passengers)}/{self.capacity}, "
                f"targets={sorted(self._targets)})")
