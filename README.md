# elevator_sim

A discrete-tick elevator simulator written in Python. Model a multi-floor building with a configurable number of elevator cars, tune physics and passenger load, and collect per-passenger and per-elevator metrics.

## How it works

Time advances in discrete **ticks**. Each tick:

1. New **Passengers** arrive on random floors according to a Poisson process at the configured `arrival_rate`.
2. The **Dispatcher** scans every floor for waiting passengers and assigns unhandled hall calls to elevator cars using a nearest-car + directional-affinity scoring algorithm.
3. Each **Elevator** advances its own state machine (`IDLE → MOVING_UP/MOVING_DOWN → LOADING → …`), unloading and loading passengers at stops.

Elevators use the **SCAN algorithm** internally — they continue in the current direction while targets remain ahead, then reverse.

## Project structure

```
elevatorSimulator/
├── config.py       # Config dataclass — all tuneable parameters
├── building.py     # Building: owns all floors and the elevator bank
├── elevator.py     # Elevator state machine
├── floor.py        # Floor: directional waiting queues + hall-call state
├── passenger.py    # Passenger dataclass with wait/travel/total metrics
├── dispatcher.py   # Nearest-car dispatcher with directional affinity
├── simulation.py   # Simulation event loop + SimulationResult reporting
├── examples.py     # Runnable side-by-side scenario comparisons
└── __init__.py     # Public API exports
```

## Quick start

```python
from elevator_sim import Config, Simulation

result = Simulation(Config(num_floors=10, num_elevators=3)).run()
print(result)
```

Run the bundled examples:

```bash
python examples.py
```

## Configuration

All parameters are set via the `Config` dataclass. Every field has a sensible default.

| Parameter | Default | Description |
|---|---|---|
| `num_floors` | `10` | Total floors (ground = 1) |
| `num_elevators` | `3` | Number of elevator cars |
| `elevator_capacity` | `8` | Max passengers per car |
| `ticks_per_floor` | `2` | Ticks to travel one floor |
| `door_dwell_ticks` | `3` | Ticks doors stay open at a stop |
| `arrival_rate` | `0.5` | Mean passengers arriving per tick (Poisson λ) |
| `duration_ticks` | `300` | How many ticks to run |
| `random_seed` | `None` | Set for reproducible runs |

Example — high-traffic 20-floor building with reproducible output:

```python
cfg = Config(
    num_floors=20,
    num_elevators=4,
    elevator_capacity=12,
    ticks_per_floor=3,
    door_dwell_ticks=4,
    arrival_rate=1.5,
    duration_ticks=600,
    random_seed=42,
)
result = Simulation(cfg).run()
print(result.summary())
```

## Results

`Simulation.run()` returns a `SimulationResult` with the following attributes:

| Attribute | Description |
|---|---|
| `total_passengers_generated` | All passengers that arrived during the run |
| `total_passengers_served` | Passengers who reached their destination |
| `total_passengers_stranded` | Still waiting or riding when the simulation ended |
| `avg_wait_ticks` / `median_wait_ticks` / `max_wait_ticks` | Time on the floor before boarding |
| `avg_travel_ticks` / `median_travel_ticks` / `max_travel_ticks` | Time riding inside the elevator |
| `avg_total_ticks` | Door-to-door time (wait + travel) |
| `elevator_utilization` | List of per-car busy fractions (0.0 – 1.0) |
| `all_passengers` | Full list of `Passenger` objects for custom analysis |

Calling `result.summary()` (or `print(result)`) prints a formatted report:

```
═══════════════════════════════════════════════════════
  ELEVATOR SIMULATION RESULTS
═══════════════════════════════════════════════════════
  Building      : 10 floors, 3 elevator(s)
  Duration       : 300 ticks
  Arrival rate   : 0.50 passengers/tick
───────────────────────────────────────────────────────
  Generated      : 147
  Served         : 131
  Stranded       : 16
───────────────────────────────────────────────────────
  Avg wait       : 8.3 ticks
  ...
```

### Verbose mode

Pass `verbose=True` to print a snapshot every 20 ticks showing each elevator's floor, state, passenger count, and targets:

```python
result = Simulation(cfg).run(verbose=True)
```

## Core classes

**`Simulation(config)`** — runs the event loop. Call `.run()` to execute and return a `SimulationResult`.

**`Building(config)`** — top-level container. Holds a `dict[int, Floor]` and a `list[Elevator]`. Call `building.tick(current_tick)` to advance one step manually.

**`Elevator`** — state machine with states `IDLE`, `MOVING_UP`, `MOVING_DOWN`, `LOADING`. Key properties: `current_floor`, `state`, `passengers`, `is_idle`, `spaces_available`, `ticks_busy`.

**`Floor`** — maintains separate up and down waiting queues. `up_call` / `down_call` reflect whether the hall button is lit.

**`Passenger`** — tracks `arrived_tick`, `boarded_tick`, and `exited_tick`. Computed properties: `wait_ticks`, `travel_ticks`, `total_ticks`.

**`Dispatcher`** — stateless; call `dispatcher.assign(floors, elevators)` each tick. Scores each car by distance with bonuses for cars already moving toward the call in the correct direction.

## Requirements

Python 3.10+ (uses `int | None` union syntax). No third-party dependencies.

## Instructions Given to Claude

### Project Details
> I want to create creat an elevator simulator that will allow me simulate different types of elevator control systems’ ability to manage flows of traffic over the course of a day

### Project Instructions
> Implement the simulator as a python package. 
>
> Provide a means to change the number of floors in the building and the number of individual elevators in the elevator bank
> 
> update the code so that either a direction-based or destination dispatch system can be used, based on configuration
> 
> write a README that describes the use of the simulatr [sic]
