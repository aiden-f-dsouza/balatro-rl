"""Uniform-random baseline: the floor every other agent must beat."""

from __future__ import annotations

import random

from balatro_sim.engine import Action, Engine


class RandomAgent:
    def __init__(self, rng: random.Random):
        self.rng = rng

    def act(self, engine: Engine) -> Action:
        return self.rng.choice(engine.legal_actions())
