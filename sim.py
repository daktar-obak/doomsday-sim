#!/usr/bin/env python3
"""Doomsday Sim — a reality-breach containment simulation.

Each tick the breach spreads and the coalition pushes back. The run ends
when the breach is sealed or the map collapses. Standard library only.
"""

import argparse
import random

WIDTH = 30


def bar(value, width=WIDTH):
    """Render a 0..1 value as an ASCII meter."""
    filled = int(round(value * width))
    filled = max(0, min(width, filled))
    return "[" + "#" * filled + "-" * (width - filled) + "]"


def run(steps, defense, seed=None, quiet=False):
    if seed is not None:
        random.seed(seed)

    breach = 0.15          # fraction of the map breached, 0..1
    peak = breach
    outcome = "ongoing"
    tick = 0

    if not quiet:
        print("Reality-breach containment simulation\n")

    while tick < steps:
        tick += 1

        # Breach grows; defense pushes back. Both noisy.
        growth = random.uniform(0.02, 0.14) * (1.0 + breach)
        pushback = random.uniform(0.0, 0.18) * defense * (1.5 - breach)

        breach = breach + growth - pushback
        breach = max(0.0, min(1.0, breach))
        peak = max(peak, breach)

        if not quiet:
            status = f"tick {tick:>2}  {bar(breach)}  {breach*100:5.1f}%"
            print(status)

        if breach <= 0.001:
            outcome = "contained"
            break
        if breach >= 0.999:
            outcome = "collapse"
            break
    else:
        outcome = "unresolved"

    report(outcome, breach, peak, tick, quiet)
    return outcome


def report(outcome, breach, peak, tick, quiet):
    print("\n--- final report ---")
    labels = {
        "contained":  "The breach was sealed. The line held.",
        "collapse":   "The map collapsed. The breach consumed everything.",
        "unresolved": "Time ran out with the breach still open.",
    }
    print(f"outcome      : {outcome}")
    print(f"note         : {labels.get(outcome, '')}")
    print(f"final spread : {breach*100:.1f}%")
    print(f"peak spread  : {peak*100:.1f}%")
    print(f"ticks        : {tick}")


def main():
    ap = argparse.ArgumentParser(description="Doomsday breach-containment sim.")
    ap.add_argument("--steps", type=int, default=15, help="number of ticks")
    ap.add_argument("--defense", type=float, default=0.5,
                    help="coalition defense strength, 0..1")
    ap.add_argument("--seed", type=int, help="fix the random seed")
    ap.add_argument("--quiet", action="store_true", help="final report only")
    args = ap.parse_args()

    defense = max(0.0, min(1.0, args.defense))
    run(args.steps, defense, seed=args.seed, quiet=args.quiet)


if __name__ == "__main__":
    main()
