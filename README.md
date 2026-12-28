# doomsday-sim

A reality-breach containment simulation for the **Doomsday** setting. Pure
Python, no dependencies, Python 3.8+.

## Run it

```
python3 sim.py                 # default run
python3 sim.py --seed 7        # reproducible run
python3 sim.py --ticks 60      # cap the number of ticks
python3 sim.py --delay 0.15    # pause between ticks to watch the meter
```

## What it models

A breach sits at **50% instability**. Each tick:

- the breach **grows**, faster the more unstable it already is;
- your **containment** cell pushes back, weakened by any loss of integrity;
- a **random surge** may spike instability, strain the cell, or give a lull;
- when things are calm, the cell slowly recovers integrity.

An ASCII meter prints every tick with the current reading and band
(`STABILIZING → ELEVATED → SEVERE → CRITICAL`).

## Outcomes

| Outcome    | Meaning                                   | Exit code |
|------------|-------------------------------------------|-----------|
| `SEALED`   | Instability reached 0 — breach closed     | 0         |
| `COLLAPSE` | Instability reached 100 — reality lost    | 1         |
| `TIMEOUT`  | Hit the tick cap with the breach still open | 0       |

A final report summarizes ticks elapsed, final and peak readings, remaining
cell integrity, and the notable events along the way. Use `--seed` for a
repeatable run.
