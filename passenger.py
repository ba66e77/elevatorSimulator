"""
passenger.py — represents a single passenger journey.
"""
from dataclasses import dataclass, field


_next_id = 0


def _new_id() -> int:
    global _next_id
    _next_id += 1
    return _next_id


@dataclass
class Passenger:
    origin: int          # floor they started on
    destination: int     # floor they want to reach
    arrived_tick: int    # tick they appeared on the floor queue

    id: int = field(default_factory=_new_id)
    boarded_tick: int | None = None    # tick they stepped into an elevator
    exited_tick: int | None = None     # tick they stepped out

    # ── Derived metrics ──────────────────────────────────────────────────────
    @property
    def wait_ticks(self) -> int | None:
        """Ticks spent waiting on the floor (None if never boarded)."""
        if self.boarded_tick is None:
            return None
        return self.boarded_tick - self.arrived_tick

    @property
    def travel_ticks(self) -> int | None:
        """Ticks spent riding inside the elevator (None if never exited)."""
        if self.boarded_tick is None or self.exited_tick is None:
            return None
        return self.exited_tick - self.boarded_tick

    @property
    def total_ticks(self) -> int | None:
        """Total ticks from arrival to exit."""
        if self.exited_tick is None:
            return None
        return self.exited_tick - self.arrived_tick

    @property
    def going_up(self) -> bool:
        return self.destination > self.origin

    def __repr__(self) -> str:
        return (f"Passenger(id={self.id}, "
                f"{self.origin}→{self.destination}, "
                f"wait={self.wait_ticks}, travel={self.travel_ticks})")
