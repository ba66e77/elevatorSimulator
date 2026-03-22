"""
dispatcher.py — assigns hall calls to elevator cars.

Algorithm: Nearest Car with Directional Affinity
-------------------------------------------------
For each unassigned hall call (floor + direction), score every elevator:

  score = base_distance_penalty
        - bonus if already moving toward the call in the right direction
        - bonus if idle

Lower score = better candidate.  The elevator with the lowest score wins.
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .elevator import Elevator
    from .floor import Floor


class Dispatcher:
    """Stateless dispatcher — call assign() each tick."""

    def assign(
        self,
        floors: dict[int, "Floor"],
        elevators: list["Elevator"],
    ) -> None:
        """
        Scan every floor for waiting passengers and, for each hall call,
        ensure at least one elevator has that floor as a target.
        """
        for floor_num, floor in floors.items():
            if floor.up_call:
                self._assign_call(floor_num, "up", elevators)
            if floor.down_call:
                self._assign_call(floor_num, "down", elevators)

    # ── Private ──────────────────────────────────────────────────────────────

    def _assign_call(
        self,
        floor_num: int,
        direction: str,
        elevators: list["Elevator"],
    ) -> None:
        # Skip if an elevator is already heading here in the right direction
        if self._already_covered(floor_num, direction, elevators):
            return

        best = min(elevators, key=lambda e: self._score(e, floor_num, direction))
        best.add_target(floor_num)

    @staticmethod
    def _already_covered(
        floor_num: int,
        direction: str,
        elevators: list["Elevator"],
    ) -> bool:
        for e in elevators:
            if floor_num not in e._targets:
                continue
            # Is this elevator approaching from the right side?
            if direction == "up" and e.current_floor <= floor_num:
                return True
            if direction == "down" and e.current_floor >= floor_num:
                return True
        return False

    @staticmethod
    def _score(elevator: "Elevator", floor_num: int, direction: str) -> float:
        distance = abs(elevator.current_floor - floor_num)

        # Idle elevators are cheap — just the raw distance
        if elevator.is_idle:
            return float(distance)

        # Already moving toward the call *in the right direction* — great
        moving_toward = (
            (elevator.direction == "up" and elevator.current_floor <= floor_num)
            or
            (elevator.direction == "down" and elevator.current_floor >= floor_num)
        )
        direction_matches = elevator.direction == direction

        if moving_toward and direction_matches:
            return float(distance) * 0.5          # big bonus
        if moving_toward:
            return float(distance) * 1.0          # partial bonus
        # Moving away — penalise: car must finish, reverse, then travel back
        return float(distance) * 2.0 + 10.0
