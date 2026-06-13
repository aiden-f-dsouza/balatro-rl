"""Hand detection.

evaluate_hand() takes the played cards (1 to 5) and returns the best poker
hand type plus the indices of the cards that actually SCORE. Which cards score
matters: in a Pair, only the two paired cards contribute chips, not the
kickers. This is fully implemented for the v1 hand set.

Out of v1 scope (return None / not detected): Five of a Kind, Flush House,
Flush Five, and joker-modified detection (Four Fingers, Shortcut, Wild suits).
"""

from __future__ import annotations

from collections import Counter

from .cards import Card, Rank, Suit
from .config import HandType


def _is_flush(cards: list[Card]) -> bool:
    # Base game: a flush needs exactly 5 cards of one suit.
    if len(cards) != 5:
        return False
    return len({c.suit for c in cards}) == 1


def _straight_ranks(cards: list[Card]) -> bool:
    # Base game: a straight needs 5 cards with consecutive ranks.
    if len(cards) != 5:
        return False
    ranks = sorted(int(c.rank) for c in cards)
    if len(set(ranks)) != 5:
        return False
    # Normal run.
    if ranks[-1] - ranks[0] == 4:
        return True
    # Ace-low wheel: A,2,3,4,5 -> ranks {14,2,3,4,5}.
    if set(ranks) == {14, 2, 3, 4, 5}:
        return True
    return False


def evaluate_hand(cards: list[Card]) -> tuple[HandType, list[int]]:
    """Return (hand_type, scoring_card_indices).

    Indices are into the input `cards` list. Higher hands take precedence.
    """
    n = len(cards)
    if n == 0:
        raise ValueError("Cannot evaluate an empty hand.")

    rank_counts = Counter(c.rank for c in cards)
    counts_sorted = sorted(rank_counts.values(), reverse=True)

    is_flush = _is_flush(cards)
    is_straight = _straight_ranks(cards)

    def indices_for_ranks(target_ranks: set[Rank]) -> list[int]:
        return [i for i, c in enumerate(cards) if c.rank in target_ranks]

    # Straight flush.
    if is_flush and is_straight:
        return HandType.STRAIGHT_FLUSH, list(range(n))

    # Four of a kind.
    if counts_sorted and counts_sorted[0] == 4:
        quad_rank = {r for r, c in rank_counts.items() if c == 4}
        return HandType.FOUR_OF_A_KIND, indices_for_ranks(quad_rank)

    # Full house.
    if counts_sorted[:2] == [3, 2]:
        return HandType.FULL_HOUSE, list(range(n))

    # Flush.
    if is_flush:
        return HandType.FLUSH, list(range(n))

    # Straight.
    if is_straight:
        return HandType.STRAIGHT, list(range(n))

    # Three of a kind.
    if counts_sorted and counts_sorted[0] == 3:
        trip_rank = {r for r, c in rank_counts.items() if c == 3}
        return HandType.THREE_OF_A_KIND, indices_for_ranks(trip_rank)

    # Two pair.
    if counts_sorted[:2] == [2, 2]:
        pair_ranks = {r for r, c in rank_counts.items() if c == 2}
        return HandType.TWO_PAIR, indices_for_ranks(pair_ranks)

    # Pair.
    if counts_sorted and counts_sorted[0] == 2:
        pair_rank = {r for r, c in rank_counts.items() if c == 2}
        return HandType.PAIR, indices_for_ranks(pair_rank)

    # High card: only the single highest-ranked card scores.
    best_idx = max(range(n), key=lambda i: int(cards[i].rank))
    return HandType.HIGH_CARD, [best_idx]
