"""Jokers: the extensible scoring-modifier system.

Each joker is a small object with an `on_score(state, ctx)` hook called in
Phase 4 of scoring, left to right. This mirrors the real game, where joker
ORDER matters (+mult jokers should sit left of xmult jokers to compound).

Only a few jokers are implemented, chosen to span the real archetypes so the
RL agent faces real strategic tradeoffs early:

    flat mult      -> Joker (+4 mult)
    conditional    -> Jolly Joker (+8 mult if hand contains a pair)
    chips          -> Sly Joker (+50 chips if hand contains a pair)
    xmult          -> Cavendish (x3 mult)

Add more by subclassing Joker and decorating with @register. Validate every
value against the real game before trusting it in training.
"""

from __future__ import annotations

from collections import Counter

from .config import HandType
from .scoring import ScoreContext, ScoreState

JOKER_REGISTRY: dict[str, type["Joker"]] = {}


def register(cls: type["Joker"]) -> type["Joker"]:
    JOKER_REGISTRY[cls.key] = cls
    return cls


class Joker:
    key: str = "base"
    name: str = "Joker"
    cost: int = 2

    def on_score(self, state: ScoreState, ctx: ScoreContext) -> None:
        """Modify the running ScoreState. Override in subclasses."""
        raise NotImplementedError


def _hand_contains_pair(ctx: ScoreContext) -> bool:
    # True if the played hand contains at least a pair (pair, two pair, trips,
    # full house, quads all qualify).
    counts = Counter(c.rank for c in ctx.played_cards)
    return any(v >= 2 for v in counts.values())


@register
class BasicJoker(Joker):
    key = "joker"
    name = "Joker"
    cost = 2

    def on_score(self, state: ScoreState, ctx: ScoreContext) -> None:
        state.add_mult(4)


@register
class JollyJoker(Joker):
    key = "jolly"
    name = "Jolly Joker"
    cost = 3

    def on_score(self, state: ScoreState, ctx: ScoreContext) -> None:
        if _hand_contains_pair(ctx):
            state.add_mult(8)


@register
class SlyJoker(Joker):
    key = "sly"
    name = "Sly Joker"
    cost = 3

    def on_score(self, state: ScoreState, ctx: ScoreContext) -> None:
        if _hand_contains_pair(ctx):
            state.add_chips(50)


@register
class Cavendish(Joker):
    key = "cavendish"
    name = "Cavendish"
    cost = 4

    def on_score(self, state: ScoreState, ctx: ScoreContext) -> None:
        state.times_mult(3)


def make(key: str) -> Joker:
    """Instantiate a joker by key."""
    return JOKER_REGISTRY[key]()
