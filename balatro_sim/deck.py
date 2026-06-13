"""Deck: the standard 52-card draw pile with a seedable RNG.

Reproducibility contract: the engine owns one `random.Random(seed)` per run
and passes it in, so a whole run replays identically from its seed.

Real-game behavior mirrored here: the full deck is reshuffled at the start of
every round (blind); cards played or discarded during a round do not return
until the next round. In v1 (52 cards, 4 hands + 3 discards, hand size 8) the
pile can never run dry, so draw() treats overdraw as a bug, not a game state.

TODO(validate): confirm against the real game that draw order is simply
top-of-pile after shuffle (no sorting or insertion quirks).
"""

from __future__ import annotations

import random

from .cards import Card, Rank, Suit


def standard_52() -> list[Card]:
    """A fresh standard 52-card deck (no enhancements), unshuffled."""
    return build_deck("standard")


def build_deck(composition: str) -> list[Card]:
    """Build a deck's card set for a given composition (see config.DeckModifier):
    'standard' (52), 'no_face' (no J/Q/K, 40 -- Abandoned deck), or 'checkered'
    (clubs->spades, diamonds->hearts: two of each rank in spades and hearts, 52).
    """
    if composition == "standard":
        return [Card(rank, suit) for suit in Suit for rank in Rank]
    if composition == "no_face":
        ranks = [r for r in Rank if r not in (Rank.JACK, Rank.QUEEN, Rank.KING)]
        return [Card(rank, suit) for suit in Suit for rank in ranks]
    if composition == "checkered":
        return [
            Card(rank, suit)
            for suit in (Suit.SPADES, Suit.HEARTS)
            for rank in Rank
            for _ in range(2)
        ]
    raise ValueError(f"Unknown deck composition: {composition!r}")


class Deck:
    def __init__(self, rng: random.Random, cards: list[Card] | None = None):
        self._rng = rng
        self._prototype = list(cards) if cards is not None else standard_52()
        self._pile: list[Card] = []

    @property
    def remaining(self) -> int:
        return len(self._pile)

    def new_round(self) -> None:
        """Rebuild the full deck and shuffle. Call at the start of each blind."""
        self._pile = list(self._prototype)
        self._rng.shuffle(self._pile)

    def draw(self, n: int) -> list[Card]:
        """Draw n cards from the top of the pile."""
        if n > len(self._pile):
            raise ValueError(f"Cannot draw {n}; only {len(self._pile)} left.")
        drawn = self._pile[-n:][::-1]  # end of list = top of pile
        del self._pile[-n:]
        return drawn
