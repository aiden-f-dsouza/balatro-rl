"""Phase 0 baseline summary: random vs heuristic over seeded runs.

Usage: uv run python scripts/eval_phase0.py [n_seeds]
"""

from __future__ import annotations

import random
import sys
from collections import Counter

from agents import HeuristicAgent, RandomAgent, antes_cleared, play_run
from balatro_sim.engine import Engine, Phase


def evaluate(make_agent, n_seeds: int) -> None:
    cleared = []
    for seed in range(n_seeds):
        engine = play_run(Engine(seed=seed), make_agent(seed))
        cleared.append(antes_cleared(engine))

    wins = sum(c == 8 for c in cleared)
    ante2 = sum(c >= 2 for c in cleared)
    print(f"  runs: {n_seeds}   wins (ante 8): {wins}   "
          f"cleared ante 2+: {ante2} ({100 * ante2 // n_seeds}%)   "
          f"avg antes cleared: {sum(cleared) / n_seeds:.2f}")
    print(f"  antes-cleared distribution: {dict(sorted(Counter(cleared).items()))}")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20

    print("RandomAgent:")
    evaluate(lambda seed: RandomAgent(random.Random(seed)), n)
    print("HeuristicAgent:")
    evaluate(lambda seed: HeuristicAgent(), n)
