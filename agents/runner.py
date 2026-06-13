"""Drive an agent through a full run."""

from __future__ import annotations

from balatro_sim.engine import Engine, Phase


def play_run(engine: Engine, agent, max_steps: int = 10_000) -> Engine:
    """Step the agent until the run ends. The cap only guards against a
    buggy agent looping in the shop; real runs take a few hundred steps."""
    for _ in range(max_steps):
        if engine.phase in (Phase.WON, Phase.LOST):
            return engine
        engine.step(agent.act(engine))
    raise RuntimeError(f"Run did not finish within {max_steps} steps.")


def antes_cleared(engine: Engine) -> int:
    """How many antes were fully cleared (boss beaten). engine.ante advances
    past the boss, so a run sitting in ante N has cleared N-1."""
    if engine.phase is Phase.WON:
        return 8
    return engine.ante - 1
