"""Hand detection tests.

These pin down which hand is detected and which cards score. If you change
detection, these should still pass (or you should know why they changed).
"""

from balatro_sim.cards import C
from balatro_sim.config import HandType
from balatro_sim.hands import evaluate_hand


def test_high_card_scores_only_highest():
    cards = [C("KD"), C("9S"), C("5H"), C("3C"), C("2D")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.HIGH_CARD
    assert idx == [0]  # only the King


def test_pair_scores_only_the_pair():
    cards = [C("AH"), C("AS"), C("KD"), C("5C"), C("2H")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.PAIR
    assert sorted(idx) == [0, 1]  # the two Aces, not the kickers


def test_two_pair():
    cards = [C("AH"), C("AS"), C("KD"), C("KC"), C("2H")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.TWO_PAIR
    assert sorted(idx) == [0, 1, 2, 3]  # both pairs, not the 2


def test_three_of_a_kind():
    cards = [C("7H"), C("7S"), C("7D"), C("KC"), C("2H")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.THREE_OF_A_KIND
    assert sorted(idx) == [0, 1, 2]


def test_full_house_all_score():
    cards = [C("7H"), C("7S"), C("7D"), C("KC"), C("KH")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.FULL_HOUSE
    assert sorted(idx) == [0, 1, 2, 3, 4]


def test_four_of_a_kind():
    cards = [C("7H"), C("7S"), C("7D"), C("7C"), C("KH")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.FOUR_OF_A_KIND
    assert sorted(idx) == [0, 1, 2, 3]


def test_flush_all_score():
    cards = [C("AH"), C("KH"), C("9H"), C("5H"), C("2H")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.FLUSH
    assert sorted(idx) == [0, 1, 2, 3, 4]


def test_straight_basic():
    cards = [C("5H"), C("6S"), C("7D"), C("8C"), C("9H")]
    ht, _ = evaluate_hand(cards)
    assert ht is HandType.STRAIGHT


def test_straight_ace_low_wheel():
    cards = [C("AH"), C("2S"), C("3D"), C("4C"), C("5H")]
    ht, _ = evaluate_hand(cards)
    assert ht is HandType.STRAIGHT


def test_straight_ace_high():
    cards = [C("TH"), C("JS"), C("QD"), C("KC"), C("AH")]
    ht, _ = evaluate_hand(cards)
    assert ht is HandType.STRAIGHT


def test_straight_flush_beats_flush_and_straight():
    cards = [C("5H"), C("6H"), C("7H"), C("8H"), C("9H")]
    ht, idx = evaluate_hand(cards)
    assert ht is HandType.STRAIGHT_FLUSH
    assert sorted(idx) == [0, 1, 2, 3, 4]


def test_not_a_straight_with_gap():
    cards = [C("5H"), C("6S"), C("7D"), C("8C"), C("TH")]
    ht, _ = evaluate_hand(cards)
    assert ht is HandType.HIGH_CARD
