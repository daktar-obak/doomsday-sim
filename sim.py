#!/usr/bin/env python3
"""Doomsday Sim — a reality-breach containment simulation.

A breach has opened. You run a containment cell: each tick the breach grows,
your teams push back, and random surges test your margins. The run ends when
the breach is sealed (instability <= 0) or reality collapses (instability
>= 100). A final report is printed either way.

    python3 sim.py                 # default run
    python3 sim.py --seed 7        # reproducible run
    python3 sim.py --ticks 60      # cap the number of ticks
    python3 sim.py --delay 0.15    # pause between ticks to watch the meter

No third-party dependencies. Python 3.8+.
"""

import argparse
import random
import sys
import time

MAX_INSTABILITY = 100.0
SEAL_THRESHOLD = 0.0


def meter(value, width=40, lo=0.0, hi=MAX_INSTABILITY):
    span = hi - lo
    frac = 0.0 if span == 0 else max(0.0, min(1.0, (value - lo) / span))
    filled = int(round(width * frac))
    bar = "#" * filled + "-" * (width - filled)
    return "[%s] %5.1f%%" % (bar, value)


def band(value):
    if value >= 80:
        return "CRITICAL"
    if value >= 55:
        return "SEVERE"
    if value >= 30:
        return "ELEVATED"
    if value > 0:
        return "STABILIZING"
    return "SEALED"


class Simulation:
    def __init__(self, rng, max_ticks=80):
        self.rng = rng
        self.max_ticks = max_ticks
        self.instability = 50.0
        self.containment = 12.0   # base push-back per tick
        self.integrity = 100.0    # containment cell integrity
        self.tick = 0
        self.events = []
        self.peak = self.instability

    def surge(self):
        """Random per-tick perturbation of the breach."""
        roll = self.rng.random()
        if roll < 0.12:
            amt = self.rng.uniform(6, 14)
            self.instability += amt
            return ("SURGE", "breach surge +%.1f" % amt)
        if roll < 0.20:
            self.integrity -= self.rng.uniform(4, 10)
            return ("STRAIN", "containment strain, integrity down")
        if roll < 0.30:
            amt = self.rng.uniform(3, 7)
            self.instability -= amt
            return ("LULL", "breach lull -%.1f" % amt)
        return (None, None)

    def step(self):
        self.tick += 1

        # Breach grows, scaled by how unstable it already is.
        growth = 2.0 + self.instability * 0.04
        self.instability += growth

        # Containment pushes back, but degraded integrity weakens it.
        effective = self.containment * (self.integrity / 100.0)
        self.instability -= effective

        kind, note = self.surge()

        # Teams slowly recover integrity when things are calm.
        if self.instability < 40 and self.integrity < 100:
            self.integrity = min(100.0, self.integrity + 1.5)

        self.instability = max(0.0, self.instability)
        self.integrity = max(0.0, self.integrity)
        self.peak = max(self.peak, self.instability)

        if kind:
            self.events.append((self.tick, kind, note))
        return kind, note

    def finished(self):
        if self.instability <= SEAL_THRESHOLD:
            return "SEALED"
        if self.instability >= MAX_INSTABILITY:
            return "COLLAPSE"
        if self.tick >= self.max_ticks:
            return "TIMEOUT"
        return None


def run(seed=None, max_ticks=80, delay=0.0):
    rng = random.Random(seed)
    sim = Simulation(rng, max_ticks=max_ticks)

    print("\n" + "=" * 56)
    print(" DOOMSDAY SIM — reality-breach containment")
    print("=" * 56)
    print(" seed=%s  max_ticks=%d" % (str(seed), max_ticks))
    print("=" * 56 + "\n")

    outcome = None
    while outcome is None:
        kind, note = sim.step()
        line = " t%03d  %s  %-11s  int %5.1f" % (
            sim.tick, meter(sim.instability), band(sim.instability), sim.integrity
        )
        print(line)
        if note:
            print("        > %s" % note)
        if delay:
            time.sleep(delay)
        outcome = sim.finished()

    report(sim, outcome)
    return outcome


def report(sim, outcome):
    print("\n" + "=" * 56)
    print(" FINAL REPORT")
    print("=" * 56)
    verdict = {
        "SEALED":   "Breach SEALED. Containment holds.",
        "COLLAPSE": "Reality COLLAPSE. Containment failed.",
        "TIMEOUT":  "Run ended (tick cap). Breach still open.",
    }[outcome]
    print(" Outcome        : %s" % outcome)
    print(" Verdict        : %s" % verdict)
    print(" Ticks elapsed  : %d" % sim.tick)
    print(" Final reading  : %.1f%% (%s)" % (sim.instability, band(sim.instability)))
    print(" Peak reading   : %.1f%%" % sim.peak)
    print(" Cell integrity : %.1f%%" % sim.integrity)
    print(" Notable events : %d" % len(sim.events))
    for tick, kind, note in sim.events[:12]:
        print("    t%03d  %-7s %s" % (tick, kind, note))
    if len(sim.events) > 12:
        print("    ... and %d more" % (len(sim.events) - 12))
    print("=" * 56 + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Doomsday reality-breach sim")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed")
    parser.add_argument("--ticks", type=int, default=80, help="max ticks")
    parser.add_argument("--delay", type=float, default=0.0,
                        help="seconds between ticks")
    args = parser.parse_args(argv)
    outcome = run(seed=args.seed, max_ticks=args.ticks, delay=args.delay)
    # Non-zero exit if reality collapsed, for scripting.
    return 1 if outcome == "COLLAPSE" else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(130)
