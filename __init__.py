"""
elevator_sim
============
A discrete-tick elevator simulator.

Quick start
-----------
>>> from elevator_sim import Config, Simulation
>>> result = Simulation(Config(num_floors=10, num_elevators=3)).run()
>>> print(result)

Changing the building layout
-----------------------------
>>> cfg = Config(num_floors=20, num_elevators=6)
>>> result = Simulation(cfg).run()

Tuning physics and load
-----------------------
>>> cfg = Config(
...     num_floors=15,
...     num_elevators=4,
...     elevator_capacity=12,
...     ticks_per_floor=3,
...     door_dwell_ticks=4,
...     arrival_rate=1.5,
...     duration_ticks=600,
...     random_seed=42,
... )
>>> result = Simulation(cfg).run()
>>> print(result.summary())
"""

from .config import Config
from .building import Building
from .elevator import Elevator, ElevatorState
from .floor import Floor
from .passenger import Passenger
from .dispatcher import Dispatcher
from .simulation import Simulation, SimulationResult

__all__ = [
    "Config",
    "Building",
    "Elevator",
    "ElevatorState",
    "Floor",
    "Passenger",
    "Dispatcher",
    "Simulation",
    "SimulationResult",
]

__version__ = "1.0.0"
