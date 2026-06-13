"""Minimal v1 shop: joker offers, reroll, sell value.

Scope (see DECISIONS.md D2): jokers from the registry only. No vouchers,
packs, tarot, spectral, or planet cards. The engine owns money and the
player's jokers; this module only manages what is on offer and at what price.

Real-game values used here that still need bridge validation (TODO):
  - 2 joker slots per shop (real shops show 2 card slots).
  - Reroll: $5 base, +$1 per reroll within one shop, resets each shop.
  - Sell value: max(1, cost // 2).
Simplifications, flagged deliberately:
  - Offers are sampled uniformly from the registry with replacement; the real
    game weights by rarity and hides jokers you already own (sans Showman).
"""

from __future__ import annotations

import random

from .jokers import JOKER_REGISTRY, Joker

SHOP_SLOTS = 2
BASE_REROLL_COST = 5


def sell_value(joker: Joker) -> int:
    return max(1, joker.cost // 2)


class Shop:
    def __init__(self, rng: random.Random):
        self._rng = rng
        self.offers: list[Joker | None] = []
        self.reroll_cost = BASE_REROLL_COST

    def open(self) -> None:
        """Stock the shop for a new visit; reroll cost resets."""
        self.reroll_cost = BASE_REROLL_COST
        self._roll()

    def reroll(self) -> None:
        """Replace all offers (the engine charges reroll_cost first)."""
        self._roll()
        self.reroll_cost += 1

    def take(self, slot: int) -> Joker:
        """Remove and return the joker in `slot` (the engine charges cost)."""
        joker = self.offers[slot]
        if joker is None:
            raise ValueError(f"Shop slot {slot} is empty.")
        self.offers[slot] = None
        return joker

    def _roll(self) -> None:
        keys = sorted(JOKER_REGISTRY)  # sorted: registry order must not matter
        self.offers = [JOKER_REGISTRY[self._rng.choice(keys)]() for _ in range(SHOP_SLOTS)]
