"""Game configuration and reduced v1 scope.

The reduced scope is deliberate. Build the agent on this first; expand only
after it demonstrably learns. See .claude/DECISIONS.md.
"""

from __future__ import annotations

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
# One deck (red / standard 52), white stake, antes 1..8.
# A curated joker set spanning the real archetypes (see jokers.py).
# No vouchers, tarot, spectral, editions, or seals in v1. Add in Phase 2.

V1_ANTES = 8
V1_HANDS_PER_ROUND = 4      # base hands
V1_DISCARDS_PER_ROUND = 3   # base discards
V1_HAND_SIZE = 8            # cards drawn to hand
V1_STARTING_MONEY = 4
V1_MAX_JOKERS = 5           # joker slots

# Cash-out economy. Best-effort real-game values; TODO validate via bridge:
# blind reward $3/$4/$5 (small/big/boss), $1 per unused hand, interest $1 per
# $5 held (computed on money BEFORE this cash-out's earnings), capped at $5.
BLIND_CASH_REWARD = (3, 4, 5)  # small, big, boss
INTEREST_CAP = 5

# Blind score requirements scale per ante. The real curve is nonlinear and
# stake-dependent; this is a placeholder shape to get the loop running.
# Replace with validated values in Phase 1 (TODO). small / big / boss per ante.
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
