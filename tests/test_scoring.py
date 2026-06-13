"""Scoring tests with hand-checked arithmetic.

Every base case below shows the arithmetic in a comment. These values are
checked against my understanding of base Balatro (level-1 hands, no jokers,
no enhancements). BEFORE you trust training results, re-validate a few of
these inside the real game via the bridge: open a run, play the exact hand,
and confirm the displayed score matches.
"""

from balatro_sim.cards import C
from balatro_sim.config import HandType
from balatro_sim.jokers import make
from balatro_sim.scoring import score_hand


def test_high_card():
    # base 5 chips, 1 mult; King scores 10 chips. (5+10)*1 = 15
    r = score_hand([C("KD"), C("9S"), C("5H"), C("3C"), C("2D")])
    assert r.hand_type is HandType.HIGH_CARD
    assert r.chips == 15 and r.mult == 1
    assert r.total == 15


def test_pair_of_aces():
    # base 10 chips, 2 mult; two Aces score 11+11=22. (10+22)*2 = 64
    r = score_hand([C("AH"), C("AS"), C("KD"), C("5C"), C("2H")])
    assert r.hand_type is HandType.PAIR
    assert r.total == 64


def test_three_of_a_kind_sevens():
    # base 30 chips, 3 mult; 7+7+7=21. (30+21)*3 = 153
    r = score_hand([C("7H"), C("7S"), C("7D"), C("KC"), C("2H")])
    assert r.total == 153


def test_straight():
    # base 30 chips, 4 mult; 5+6+7+8+9=35. (30+35)*4 = 260
    r = score_hand([C("5H"), C("6S"), C("7D"), C("8C"), C("9H")])
    assert r.total == 260


def test_flush():
    # base 35 chips, 4 mult; A+K+9+5+2 = 11+10+9+5+2 = 37. (35+37)*4 = 288
    r = score_hand([C("AH"), C("KH"), C("9H"), C("5H"), C("2H")])
    assert r.total == 288


def test_full_house():
    # base 40 chips, 4 mult; 7+7+7+10+10 = 41. (40+41)*4 = 324
    r = score_hand([C("7H"), C("7S"), C("7D"), C("KC"), C("KH")])
    assert r.total == 324


def test_four_of_a_kind():
    # base 60 chips, 7 mult; 7*4 = 28. (60+28)*7 = 616
    r = score_hand([C("7H"), C("7S"), C("7D"), C("7C"), C("KH")])
    assert r.total == 616


# ----- Joker interactions: these pin down ORDER-OF-OPERATIONS -----

def test_basic_joker_adds_flat_mult():
    # Pair of aces = (10+22) chips, 2 mult; +4 mult -> 32 * 6 = 192
    r = score_hand([C("AH"), C("AS"), C("KD"), C("5C"), C("2H")], jokers=[make("joker")])
    assert r.total == 192


def test_joker_order_mult_before_xmult():
    # Pair of aces base: 32 chips, 2 mult.
    # Order A: BasicJoker(+4) then Cavendish(x3) -> mult (2+4)*3 = 18 -> 32*18 = 576
    r_a = score_hand(
        [C("AH"), C("AS"), C("KD"), C("5C"), C("2H")],
        jokers=[make("joker"), make("cavendish")],
    )
    assert r_a.total == 576

    # Order B: Cavendish(x3) then BasicJoker(+4) -> mult (2*3)+4 = 10 -> 32*10 = 320
    r_b = score_hand(
        [C("AH"), C("AS"), C("KD"), C("5C"), C("2H")],
        jokers=[make("cavendish"), make("joker")],
    )
    assert r_b.total == 320

    # The whole point: order changes the score. This is a real decision the
    # agent must learn.
    assert r_a.total != r_b.total


def test_conditional_joker_only_fires_on_pair():
    # Jolly Joker (+8 mult if pair). On a high card it should do nothing.
    high = score_hand([C("KD"), C("9S"), C("5H"), C("3C"), C("2D")], jokers=[make("jolly")])
    assert high.total == 15  # unchanged

    # On a pair of aces: 32 chips, (2+8)=10 mult -> 320
    pair = score_hand([C("AH"), C("AS"), C("KD"), C("5C"), C("2H")], jokers=[make("jolly")])
    assert pair.total == 320
