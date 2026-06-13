"""Baseline agents for the Phase 0 simulator.

An agent is anything with `act(engine) -> Action`. Agents read engine state
directly and must choose from engine.legal_actions().
"""

from .heuristic_agent import HeuristicAgent
from .random_agent import RandomAgent
from .runner import antes_cleared, play_run

__all__ = ["RandomAgent", "HeuristicAgent", "play_run", "antes_cleared"]
