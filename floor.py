"""
floor.py — a single floor in the building.

Each floor maintains two waiting queues:
  • up_queue   — passengers heading upward
  • down_queue — passengers heading downward

The floor also tracks whether the up/down hall buttons are currently lit.
"""
from __future__ import annotations
from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .passenger import Passenger


class Floor:
    def __init__(self, number: int) -> None:
        self.number = number
        self._up_queue: deque[Passenger] = deque()
        self._down_queue: deque[Passenger] = deque()

    # ── Button state (derived from queue contents) ───────────────────────────
    @property
    def up_call(self) -> bool:
        return len(self._up_queue) > 0

    @property
    def down_call(self) -> bool:
        return len(self._down_queue) > 0

    @property
    def has_waiting(self) -> bool:
        return self.up_call or self.down_call

    @property
    def waiting_count(self) -> int:
        return len(self._up_queue) + len(self._down_queue)

    # ── Passenger management ─────────────────────────────────────────────────
    def add_passenger(self, passenger: Passenger) -> None:
        """Place a newly-arrived passenger into the correct directional queue."""
        if passenger.going_up:
            self._up_queue.append(passenger)
        else:
            self._down_queue.append(passenger)

    def board_passengers(
        self,
        direction: str,          # "up" or "down"
        capacity_remaining: int,
        current_tick: int,
    ) -> list[Passenger]:
        """
        Remove up to *capacity_remaining* passengers travelling in *direction*
        from this floor's queue, record their board tick, and return them.
        """
        queue = self._up_queue if direction == "up" else self._down_queue
        boarded: list[Passenger] = []
        while queue and len(boarded) < capacity_remaining:
            p = queue.popleft()
            p.boarded_tick = current_tick
            boarded.append(p)
        return boarded

    # ── Representation ───────────────────────────────────────────────────────
    def __repr__(self) -> str:
        return (f"Floor({self.number}, "
                f"↑={len(self._up_queue)} ↓={len(self._down_queue)})")
