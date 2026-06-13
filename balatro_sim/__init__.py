"""Reduced-scope Balatro simulator (v1).

Public API for now is the scoring path. The game loop (engine.py), shop, deck,
and the Gymnasium env are built in later phases (see .claude/ROADMAP.md).
"""

from .cards import C, Card, Edition, Enhancement, Rank, Seal, Suit
from .config import HandType
from .hands import evaluate_hand
from .jokers import JOKER_REGISTRY, Joker, make
from .scoring import ScoreResult, score_hand

__all__ = [
    "C",
    "Card",
    "Rank",
    "Suit",
    "Enhancement",
    "Edition",
    "Seal",
    "HandType",
    "evaluate_hand",
    "score_hand",
    "ScoreResult",
    "Joker",
    "JOKER_REGISTRY",
    "make",
]
