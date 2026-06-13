"""Reduced-scope Balatro simulator (v1).

Public API: the scoring path plus the Phase 0 game loop (deck, engine, shop).
The Gymnasium env comes in Phase 1 (see .claude/ROADMAP.md).
"""

from .cards import C, Card, Edition, Enhancement, Rank, Seal, Suit
from .config import DECK_MODIFIERS, DeckModifier, DeckType, HandType
from .deck import Deck, build_deck, standard_52
from .engine import (
    Action,
    BuyJoker,
    Discard,
    Engine,
    LeaveShop,
    Phase,
    PlayHand,
    Reroll,
    SelectBlind,
    SellJoker,
)
from .hands import evaluate_hand
from .jokers import JOKER_REGISTRY, Joker, make
from .scoring import ScoreResult, score_hand
from .shop import Shop, sell_value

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
    "Deck",
    "standard_52",
    "build_deck",
    "DeckType",
    "DeckModifier",
    "DECK_MODIFIERS",
    "Shop",
    "sell_value",
    "Engine",
    "Phase",
    "Action",
    "SelectBlind",
    "PlayHand",
    "Discard",
    "BuyJoker",
    "SellJoker",
    "Reroll",
    "LeaveShop",
]
