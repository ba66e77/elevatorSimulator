"""
config.py — simulation configuration dataclass.
All tuneable parameters live here; pass a Config to Building or Simulation.
"""
from dataclasses import dataclass, field


@dataclass
class Config:
    # ── Building layout ──────────────────────────────────────────────────────
    num_floors: int = 10
    """Total number of floors (1 … num_floors, ground = 1)."""

    num_elevators: int = 3
    """Number of elevator cars in the bank."""

    # ── Elevator physics ─────────────────────────────────────────────────────
    elevator_capacity: int = 8
    """Maximum passengers per car."""

    ticks_per_floor: int = 2
    """Simulated-second ticks required to travel one floor."""

    door_dwell_ticks: int = 3
    """Ticks doors stay open at a stop (loading/unloading)."""

    # ── Passenger arrival ────────────────────────────────────────────────────
    arrival_rate: float = 0.5
    """Mean passengers arriving per tick across the whole building (Poisson λ)."""

    # ── Simulation runtime ───────────────────────────────────────────────────
    duration_ticks: int = 300
    """How many ticks to run the simulation."""

    random_seed: int | None = None
    """Set for reproducible runs; None = non-deterministic."""

    def validate(self) -> None:
        """Raise ValueError for obviously bad configurations."""
        if self.num_floors < 2:
            raise ValueError("num_floors must be ≥ 2")
        if self.num_elevators < 1:
            raise ValueError("num_elevators must be ≥ 1")
        if self.elevator_capacity < 1:
            raise ValueError("elevator_capacity must be ≥ 1")
        if self.ticks_per_floor < 1:
            raise ValueError("ticks_per_floor must be ≥ 1")
        if self.door_dwell_ticks < 1:
            raise ValueError("door_dwell_ticks must be ≥ 1")
        if self.arrival_rate <= 0:
            raise ValueError("arrival_rate must be > 0")
        if self.duration_ticks < 1:
            raise ValueError("duration_ticks must be ≥ 1")
