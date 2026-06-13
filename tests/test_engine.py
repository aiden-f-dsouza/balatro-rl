"""Engine tests: state machine transitions, legal actions, economy math.

Several tests set engine internals directly (hand, requirement) to make
outcomes deterministic; that is intentional white-box testing of transitions,
not of shuffling.
"""

import pytest

from balatro_sim.cards import C
from balatro_sim.config import V1_MAX_JOKERS
from balatro_sim.engine import (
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
from balatro_sim.jokers import make

PAIR_OF_ACES = [C("AH"), C("AS"), C("KD"), C("5C"), C("2H"), C("3D"), C("4S"), C("9C")]


def engine_in_round(requirement=None, hand=None):
    """An engine advanced into PLAYING, optionally with forced state."""
    eng = Engine(seed=0)
    eng.step(SelectBlind())
    if requirement is not None:
        eng.blind_requirement = requirement
    if hand is not None:
        eng.hand = list(hand)
    return eng


def test_initial_state():
    eng = Engine(seed=0)
    assert eng.phase is Phase.BLIND_SELECT
    assert eng.money == 4
    assert eng.ante == 1
    assert eng.legal_actions() == [SelectBlind()]


def test_select_blind_deals_a_round():
    eng = Engine(seed=0)
    eng.step(SelectBlind())
    assert eng.phase is Phase.PLAYING
    assert len(eng.hand) == 8
    assert eng.hands_left == 4
    assert eng.discards_left == 4  # default RED deck: base 3 discards + 1
    assert eng.round_score == 0
    assert eng.blind_requirement == 300  # ante 1 small blind


def test_legal_actions_while_playing():
    eng = engine_in_round()
    acts = eng.legal_actions()
    plays = [a for a in acts if isinstance(a, PlayHand)]
    discards = [a for a in acts if isinstance(a, Discard)]
    # C(8,1..5) = 8+28+56+70+56 = 218 subsets each.
    assert len(plays) == 218
    assert len(discards) == 218


def test_no_discard_actions_when_exhausted():
    eng = engine_in_round()
    eng.discards_left = 0
    assert not any(isinstance(a, Discard) for a in eng.legal_actions())


def test_discard_redraws_to_hand_size():
    eng = engine_in_round()
    kept = [eng.hand[i] for i in range(3, 8)]
    eng.step(Discard((0, 1, 2)))
    assert eng.discards_left == 3  # RED deck starts with 4
    assert len(eng.hand) == 8
    assert eng.hand[:5] == kept  # kept cards stay, draws append


def test_play_accumulates_score_and_redraws():
    eng = engine_in_round(requirement=10_000, hand=PAIR_OF_ACES)
    eng.step(PlayHand((0, 1, 2, 3, 4)))  # pair of aces = 64
    assert eng.round_score == 64
    assert eng.hands_left == 3
    assert len(eng.hand) == 8
    assert eng.phase is Phase.PLAYING


def test_loss_when_hands_run_out():
    eng = engine_in_round(requirement=10_000)
    for _ in range(4):
        eng.step(PlayHand((0,)))
    assert eng.phase is Phase.LOST
    assert eng.legal_actions() == []


def test_win_pays_out_and_opens_shop():
    # Pair of aces scores 64 >= 50. Money: 4 + $3 small blind + $3 unused
    # hands + interest min(4 // 5, 5) = 0 -> 10.
    eng = engine_in_round(requirement=50, hand=PAIR_OF_ACES)
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.phase is Phase.SHOP
    assert eng.money == 10
    assert len(eng.shop.offers) == 2


def test_interest_is_paid_and_capped():
    eng = engine_in_round(requirement=50, hand=PAIR_OF_ACES)
    eng.money = 13  # interest min(13 // 5, 5) = 2
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.money == 13 + 3 + 3 + 2

    eng = engine_in_round(requirement=50, hand=PAIR_OF_ACES)
    eng.money = 40  # interest capped at 5
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.money == 40 + 3 + 3 + 5


def test_jokers_apply_during_round_scoring():
    eng = engine_in_round(requirement=10_000, hand=PAIR_OF_ACES)
    eng.jokers = [make("joker")]  # +4 mult: pair of aces 32 * 6 = 192
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.round_score == 192


def engine_in_shop(money=20):
    eng = engine_in_round(requirement=50, hand=PAIR_OF_ACES)
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    eng.money = money
    return eng


def test_buy_joker():
    eng = engine_in_shop(money=20)
    cost = eng.shop.offers[0].cost
    eng.step(BuyJoker(0))
    assert len(eng.jokers) == 1
    assert eng.money == 20 - cost
    assert not any(a == BuyJoker(0) for a in eng.legal_actions())  # slot empty


def test_cannot_buy_without_money_or_slots():
    eng = engine_in_shop(money=0)
    assert not any(isinstance(a, BuyJoker) for a in eng.legal_actions())

    eng = engine_in_shop(money=99)
    eng.jokers = [make("joker") for _ in range(V1_MAX_JOKERS)]
    assert not any(isinstance(a, BuyJoker) for a in eng.legal_actions())


def test_sell_joker():
    eng = engine_in_shop(money=10)
    eng.jokers = [make("cavendish")]  # cost 4, sells for 2
    eng.step(SellJoker(0))
    assert eng.jokers == []
    assert eng.money == 12


def test_reroll_charges_and_restocks():
    eng = engine_in_shop(money=10)
    eng.step(Reroll())
    assert eng.money == 5
    assert eng.shop.reroll_cost == 6
    # Next reroll costs 6; with $5 left it is now illegal.
    assert not any(isinstance(a, Reroll) for a in eng.legal_actions())


def test_reroll_illegal_when_broke():
    eng = engine_in_shop(money=4)  # reroll costs 5
    assert not any(isinstance(a, Reroll) for a in eng.legal_actions())


def test_leave_shop_advances_blinds_and_antes():
    eng = engine_in_shop()
    assert (eng.ante, eng.blind_index) == (1, 0)
    eng.step(LeaveShop())
    assert eng.phase is Phase.BLIND_SELECT
    assert (eng.ante, eng.blind_index) == (1, 1)

    # Walk the big and boss blinds of ante 1 the same way.
    for expected in [(1, 2), (2, 0)]:
        eng.step(SelectBlind())
        eng.blind_requirement = 50
        eng.hand = list(PAIR_OF_ACES)
        eng.step(PlayHand((0, 1, 2, 3, 4)))
        eng.step(LeaveShop())
        assert (eng.ante, eng.blind_index) == expected


def test_winning_ante_8_boss_wins_the_run():
    eng = Engine(seed=0)
    eng.ante = 8
    eng.blind_index = 2
    eng.step(SelectBlind())
    eng.blind_requirement = 50
    eng.hand = list(PAIR_OF_ACES)
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.phase is Phase.WON
    assert eng.legal_actions() == []


def test_illegal_actions_raise():
    eng = Engine(seed=0)
    with pytest.raises(ValueError):
        eng.step(PlayHand((0,)))  # not in PLAYING
    eng.step(SelectBlind())
    with pytest.raises(ValueError):
        eng.step(PlayHand(()))  # empty selection
    with pytest.raises(ValueError):
        eng.step(PlayHand((0, 0, 1)))  # duplicate indices
    with pytest.raises(ValueError):
        eng.step(PlayHand((0, 1, 2, 3, 4, 5)))  # six cards
    with pytest.raises(ValueError):
        eng.step(Discard((8,)))  # out of range
    eng.discards_left = 0
    with pytest.raises(ValueError):
        eng.step(Discard((0,)))


def test_same_seed_reproduces_run():
    a, b = Engine(seed=123), Engine(seed=123)
    for eng in (a, b):
        eng.step(SelectBlind())
    assert a.hand == b.hand
    a.step(Discard((0, 1)))
    b.step(Discard((0, 1)))
    assert a.hand == b.hand
