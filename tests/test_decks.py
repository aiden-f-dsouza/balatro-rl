"""Deck modifier tests.

Expected values were read directly from the real game via the bridge
(scripts/probe_decks_economy.py). Base = 4 hands / 3 discards / $4 / hand
size 8 / 5 joker slots / 52 cards.
"""

from balatro_sim.cards import Rank
from balatro_sim.config import DeckType
from balatro_sim.deck import build_deck
from balatro_sim.engine import Engine, SelectBlind


def started(deck):
    eng = Engine(seed=0, deck=deck)
    eng.step(SelectBlind())
    return eng


def test_red_deck_is_default_with_four_discards():
    eng = Engine(seed=0)
    assert eng.deck_type is DeckType.RED
    eng.step(SelectBlind())
    assert (eng.hands_left, eng.discards_left) == (4, 4)


def test_blue_deck_adds_a_hand():
    eng = started(DeckType.BLUE)
    assert (eng.hands_left, eng.discards_left) == (5, 3)


def test_yellow_deck_starts_with_extra_money():
    assert Engine(seed=0, deck=DeckType.YELLOW).money == 14


def test_black_deck_trades_a_hand_for_a_joker_slot():
    eng = started(DeckType.BLACK)
    assert eng.hands_left == 3
    assert eng.max_jokers == 6


def test_painted_deck_changes_hand_size_and_joker_slots():
    eng = started(DeckType.PAINTED)
    assert len(eng.hand) == 10
    assert eng.max_jokers == 4


def test_abandoned_deck_has_no_face_cards():
    cards = build_deck("no_face")
    assert len(cards) == 40
    assert not any(c.rank in (Rank.JACK, Rank.QUEEN, Rank.KING) for c in cards)


def test_checkered_deck_is_spades_and_hearts_only():
    cards = build_deck("checkered")
    assert len(cards) == 52
    assert {c.suit.value for c in cards} == {"S", "H"}


def test_unknown_composition_raises():
    try:
        build_deck("nonsense")
        assert False, "expected ValueError"
    except ValueError:
        pass
