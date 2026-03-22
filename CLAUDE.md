# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dev dependencies
pipenv install --dev

# Run all tests
pipenv run pytest

# Run a single test file
pipenv run pytest tests/test_simulation.py

# Run a single test by name
pipenv run pytest -k "test_name"

# Run the bundled examples
pipenv run python examples.py
```

## Architecture

The simulator is a **discrete-tick event loop** with no third-party dependencies. All tuneable parameters flow through a single `Config` dataclass into every other component.

**Data flow each tick** (`Simulation.run` → `Building.tick`):
1. `Simulation` draws Poisson arrivals, creates `Passenger` objects, and places them on `Floor` queues.
2. `Dispatcher.assign` scans all floors for active hall calls and scores idle/moving elevators using a nearest-car + directional-affinity algorithm. Winning car gets a target floor added via `Elevator.add_target`.
3. Each `Elevator` advances its state machine: `IDLE` → picks next target via SCAN → `MOVING_UP/DOWN` (counts down `ticks_per_floor`) → `LOADING` (counts down `door_dwell_ticks`, unloads arriving passengers, loads waiting passengers and adds their destinations as new targets) → repeats.

**Key design points:**
- `Elevator._targets` is a `set[int]` — the SCAN algorithm in `_choose_next_target` selects from it each time a new movement begins, so targets accumulate freely and are resolved in sweep order.
- `Dispatcher` is stateless — it re-evaluates coverage every tick via `_already_covered`, so it naturally handles cases where an elevator's trajectory changes.
- `Passenger` timestamps (`arrived_tick`, `boarded_tick`, `exited_tick`) are stamped by `Floor.board_passengers` and `Elevator._unload_passengers`; `SimulationResult` aggregates them after the run.
- `random.Random.poisson_approx` is monkey-patched onto the stdlib `Random` class in `simulation.py` (Knuth's algorithm) since the stdlib has no native Poisson sampler.
