"""Agent tests: full seeded runs plus the heuristic's individual rules."""

import random

from agents import HeuristicAgent, RandomAgent, antes_cleared, play_run
from balatro_sim.cards import C
from balatro_sim.engine import BuyJoker, Discard, Engine, LeaveShop, Phase, PlayHand, SelectBlind
from balatro_sim.jokers import make


def test_random_agent_finishes_20_runs():
    for seed in range(20):
        engine = play_run(Engine(seed=seed), RandomAgent(random.Random(seed)))
        assert engine.phase in (Phase.WON, Phase.LOST)


def test_heuristic_clears_antes_1_2_consistently():
    # Measured 19/20 at time of writing; 16 leaves slack for engine tweaks
    # without letting a real regression through.
    cleared = [
        antes_cleared(play_run(Engine(seed=seed), HeuristicAgent()))
        for seed in range(20)
    ]
    assert sum(c >= 2 for c in cleared) >= 16


def test_heuristic_is_deterministic():
    runs = [play_run(Engine(seed=5), HeuristicAgent()) for _ in range(2)]
    assert runs[0].phase is runs[1].phase
    assert runs[0].ante == runs[1].ante
    assert runs[0].money == runs[1].money


def in_round(hand, requirement):
    eng = Engine(seed=0)
    eng.step(SelectBlind())
    eng.hand = [C(code) for code in hand]
    eng.blind_requirement = requirement
    return eng


def test_heuristic_plays_the_flush():
    eng = in_round(["AH", "KH", "9H", "5H", "2H", "3C", "4C", "7C"], requirement=300)
    action = HeuristicAgent().act(eng)
    assert action == PlayHand((0, 1, 2, 3, 4))  # the hearts flush, 288


def test_heuristic_chases_a_four_flush():
    eng = in_round(["AH", "KH", "9H", "5H", "2C", "3D", "7S", "8C"], requirement=300)
    action = HeuristicAgent().act(eng)
    assert action == Discard((4, 5, 6, 7))  # the four off-suit cards


def test_heuristic_plays_immediately_when_it_clears():
    # Pair of aces (64) clears a 50 blind; no discard detour.
    eng = in_round(["AH", "AS", "KD", "5C", "2H", "3D", "4S", "9C"], requirement=50)
    action = HeuristicAgent().act(eng)
    assert isinstance(action, PlayHand)


def in_shop(money, offers):
    eng = in_round(["AH", "AS", "KD", "5C", "2H", "3D", "4S", "9C"], requirement=50)
    eng.step(PlayHand((0, 1, 2, 3, 4)))
    assert eng.phase is Phase.SHOP
    eng.money = money
    eng.shop.offers = [make(k) for k in offers]
    return eng


def test_heuristic_buys_the_preferred_joker():
    eng = in_shop(money=20, offers=["sly", "cavendish"])
    assert HeuristicAgent().act(eng) == BuyJoker(1)  # xmult over chips


def test_heuristic_keeps_a_money_reserve():
    eng = in_shop(money=6, offers=["sly", "cavendish"])  # would dip below $5
    assert HeuristicAgent().act(eng) == LeaveShop()
