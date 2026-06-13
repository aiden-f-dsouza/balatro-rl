"""Game configuration and reduced v1 scope.

The reduced scope is deliberate. Build the agent on this first; expand only
after it demonstrably learns. See .claude/DECISIONS.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class HandType(Enum):
    HIGH_CARD = "High Card"
    PAIR = "Pair"
    TWO_PAIR = "Two Pair"
    THREE_OF_A_KIND = "Three of a Kind"
    STRAIGHT = "Straight"
    FLUSH = "Flush"
    FULL_HOUSE = "Full House"
    FOUR_OF_A_KIND = "Four of a Kind"
    STRAIGHT_FLUSH = "Straight Flush"
    # Exotic hands (need special jokers/cards). Out of v1 scope; listed for
    # completeness so the enum is stable when you add them.
    FIVE_OF_A_KIND = "Five of a Kind"
    FLUSH_HOUSE = "Flush House"
    FLUSH_FIVE = "Flush Five"


# (base_chips, base_mult) at hand level 1. Validated against base Balatro.
# IMPORTANT: re-confirm these against the real game before trusting training.
HAND_BASE: dict[HandType, tuple[int, int]] = {
    HandType.HIGH_CARD: (5, 1),
    HandType.PAIR: (10, 2),
    HandType.TWO_PAIR: (20, 2),
    HandType.THREE_OF_A_KIND: (30, 3),
    HandType.STRAIGHT: (30, 4),
    HandType.FLUSH: (35, 4),
    HandType.FULL_HOUSE: (40, 4),
    HandType.FOUR_OF_A_KIND: (60, 7),
    HandType.STRAIGHT_FLUSH: (100, 8),
    HandType.FIVE_OF_A_KIND: (120, 12),
    HandType.FLUSH_HOUSE: (140, 14),
    HandType.FLUSH_FIVE: (160, 16),
}

# Per-level increment (chips, mult) added for each level above 1.
# These differ per hand type in the real game. Filled in for the common hands;
# verify and complete in Phase 1 (TODO). Defaulting to a rough placeholder
# would corrupt training, so leveling is OFF by default (all hands stay L1)
# until these are validated. See scoring.score_hand(hand_levels=...).
HAND_LEVEL_INCREMENT: dict[HandType, tuple[int, int]] = {
    HandType.HIGH_CARD: (10, 1),
    HandType.PAIR: (15, 1),
    HandType.TWO_PAIR: (20, 1),
    HandType.THREE_OF_A_KIND: (20, 2),
    HandType.STRAIGHT: (30, 3),
    HandType.FLUSH: (15, 2),
    HandType.FULL_HOUSE: (25, 2),
    HandType.FOUR_OF_A_KIND: (30, 3),
    HandType.STRAIGHT_FLUSH: (40, 4),
    # exotic hands: TODO
}


# ----- Reduced v1 scope -----------------------------------------------------
# White stake, antes 1..8. A curated joker set spanning the real archetypes
# (see jokers.py). No vouchers, tarot, spectral, editions, or seals in v1.
# Deck is chosen per run (see DeckType below); default is RED.

V1_ANTES = 8
# Base per-round values (the "no-modifier" baseline a deck modifies). Confirmed
# against the real game: every deck reports 4 hands / 3 discards / $4 / hand
# size 8 / 5 joker slots before its own modifier is applied.
V1_HANDS_PER_ROUND = 4
V1_DISCARDS_PER_ROUND = 3
V1_HAND_SIZE = 8
V1_STARTING_MONEY = 4
V1_MAX_JOKERS = 5

# Cash-out economy. Validated against the real game (RED deck, ante 1): small
# reward $3 and $1 per unused hand are exact (beat small blind with 2 hands
# left -> +$5 = $3 + $2). Interest ($1 per $5 held, capped) and big/boss
# rewards ($4/$5) are canonical values not yet exercised live (held < $5; big/
# boss not reached). TODO: confirm interest + big/boss when reachable.
BLIND_CASH_REWARD = (3, 4, 5)  # small, big, boss
INTEREST_CAP = 5

# Blind score requirements per ante (white stake). small = ante base, big =
# 1.5x, boss = 2x. Ante 1 (300/450/600) confirmed live; antes 2-8 use the
# canonical white-stake base curve. TODO: confirm antes 2-8 when reachable.
BLIND_BASE_REQUIREMENT = {
    1: (300, 450, 600),
    2: (800, 1200, 1600),
    3: (2000, 3000, 4000),
    4: (5000, 7500, 10000),
    5: (11000, 16500, 22000),
    6: (20000, 30000, 40000),
    7: (35000, 52500, 70000),
    8: (50000, 75000, 100000),
}


# ----- Decks ----------------------------------------------------------------
# In Balatro no deck is "base" -- every deck modifies something. v1 models the
# decks whose effects fit the knobs we already have (per-round hands/discards,
# starting money, hand size, joker slots, deck composition). All values below
# were read directly from the real game via the bridge (scripts probe).
#
# Out of v1 scope (need features we don't model yet -- vouchers, consumables,
# spectral cards, end-of-round economy changes, or scoring/blind changes):
# GREEN, MAGIC, NEBULA, GHOST, ZODIAC, ANAGLYPH, PLASMA, ERRATIC. They are
# deliberately omitted rather than modeled as "base", which would be wrong.

class DeckType(Enum):
    RED = "RED"
    BLUE = "BLUE"
    YELLOW = "YELLOW"
    BLACK = "BLACK"
    PAINTED = "PAINTED"
    ABANDONED = "ABANDONED"
    CHECKERED = "CHECKERED"


@dataclass(frozen=True)
class DeckModifier:
    """Absolute per-run values for a deck. Defaults are the base baseline;
    each deck overrides only what it changes. composition selects the card set
    built in deck.py: 'standard' 52, 'no_face' (no J/Q/K, 40 cards), or
    'checkered' (spades + hearts only, 52 cards)."""

    hands: int = V1_HANDS_PER_ROUND
    discards: int = V1_DISCARDS_PER_ROUND
    starting_money: int = V1_STARTING_MONEY
    hand_size: int = V1_HAND_SIZE
    joker_slots: int = V1_MAX_JOKERS
    composition: str = "standard"


DECK_MODIFIERS: dict[DeckType, DeckModifier] = {
    DeckType.RED: DeckModifier(discards=4),                  # +1 discard
    DeckType.BLUE: DeckModifier(hands=5),                    # +1 hand
    DeckType.YELLOW: DeckModifier(starting_money=14),        # +$10 start
    DeckType.BLACK: DeckModifier(hands=3, joker_slots=6),    # -1 hand, +1 joker
    DeckType.PAINTED: DeckModifier(hand_size=10, joker_slots=4),  # +2 hand, -1 joker
    DeckType.ABANDONED: DeckModifier(composition="no_face"),  # no face cards
    DeckType.CHECKERED: DeckModifier(composition="checkered"),  # spades + hearts
}
