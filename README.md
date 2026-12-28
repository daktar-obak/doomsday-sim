# doomsday-sim

A small simulation of the "reality breach" scenario — timelines fail, the
breach spreads, and the coalition tries to hold. Runs in the terminal and
prints a step-by-step log plus a final report. Plain Python 3, no deps.

## Run

```bash
python3 sim.py
```

## Options

```bash
python3 sim.py --steps 20        # number of simulation ticks (default 15)
python3 sim.py --defense 0.6     # coalition defense strength, 0..1 (default 0.5)
python3 sim.py --seed 7          # repeatable run
python3 sim.py --quiet           # final report only
```

## What it models

Each tick, the breach grows and the coalition pushes back. Growth and
defense are stochastic. The run ends when the breach is sealed (contained)
or fully consumes the map (collapse). The final report summarises the
outcome, peak spread, and tick count.
