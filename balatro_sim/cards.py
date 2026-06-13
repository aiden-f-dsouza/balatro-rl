"""Cards: ranks, suits, and per-card chip values.

This module is fully implemented and should match the real game exactly for
base cards. Enhancements / editions / seals are defined here but their scoring
effects live in scoring.py (and are stubbed for now).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum


class Suit(Enum):
    SPADES = "S"
    HEARTS = "H"
    DIAMONDS = "D"
    CLUBS = "C"


class Rank(IntEnum):
    """Ordered ranks. Values are chosen so comparisons and straight detection
    are natural. Note: chip value is NOT the same as this ordinal (see
    chip_value below). Ace is high here (14) but can act low in A-2-3-4-5.
    """

    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14


def chip_value(rank: Rank) -> int:
    """Chips a card contributes when it is a scoring card.

    Validated against base Balatro:
      Ace = 11, K/Q/J/10 = 10, and 2..9 = face value.
    """
    if rank is Rank.ACE:
        return 11
    if rank in (Rank.TEN, Rank.JACK, Rank.QUEEN, Rank.KING):
        return 10
    return int(rank)


class Enhancement(Enum):
    """Card enhancements. Effects are STUBBED in scoring.py (Phase 3 TODO).
    Values listed in comments are the real-game effects, to implement later.
    """

    NONE = "none"
    BONUS = "bonus"      # +30 chips when scored
    MULT = "mult"        # +4 mult when scored
    WILD = "wild"        # counts as any suit
    GLASS = "glass"      # x2 mult when scored, 1/4 chance to break after
    STEEL = "steel"      # x1.5 mult while held in hand
    STONE = "stone"      # +50 chips, no rank/suit
    GOLD = "gold"        # +$3 if held in hand at end of round
    LUCKY = "lucky"      # chance of +20 mult / +$20


class Edition(Enum):
    """Card / joker editions. STUBBED in scoring.py (Phase 3 TODO)."""

    NONE = "none"
    FOIL = "foil"        # +50 chips
    HOLO = "holo"        # +10 mult
    POLY = "poly"        # x1.5 mult
    NEGATIVE = "negative"  # +1 joker slot (jokers only)


class Seal(Enum):
    """Card seals. STUBBED (Phase 3 TODO)."""

    NONE = "none"
    GOLD = "gold"
    RED = "red"          # retrigger this card
    BLUE = "blue"
    PURPLE = "purple"


@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Suit
    enhancement: Enhancement = Enhancement.NONE
    edition: Edition = Edition.NONE
    seal: Seal = Seal.NONE

    @property
    def chips(self) -> int:
        return chip_value(self.rank)

    def __repr__(self) -> str:
        tag = ""
        if self.enhancement is not Enhancement.NONE:
            tag += f"+{self.enhancement.value}"
        if self.edition is not Edition.NONE:
            tag += f"+{self.edition.value}"
        return f"{self.rank.name[:1] if self.rank >= Rank.TEN else int(self.rank)}{self.suit.value}{tag}"


# Convenience constructor for tests and quick scripts: C("AH") -> Ace of Hearts.
_RANK_FROM_CHAR = {
    "2": Rank.TWO, "3": Rank.THREE, "4": Rank.FOUR, "5": Rank.FIVE,
    "6": Rank.SIX, "7": Rank.SEVEN, "8": Rank.EIGHT, "9": Rank.NINE,
    "T": Rank.TEN, "J": Rank.JACK, "Q": Rank.QUEEN, "K": Rank.KING, "A": Rank.ACE,
}
_SUIT_FROM_CHAR = {s.value: s for s in Suit}


def C(code: str) -> Card:
    """Build a plain card from a 2-char code like 'AH', 'TS', '7D'."""
    rank_char, suit_char = code[0].upper(), code[1].upper()
    return Card(_RANK_FROM_CHAR[rank_char], _SUIT_FROM_CHAR[suit_char])
