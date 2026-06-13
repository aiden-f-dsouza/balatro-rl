"""Deck tests: composition, seeded reproducibility, draw mechanics."""

import random

from balatro_sim.cards import Rank, Suit
from balatro_sim.deck import Deck, standard_52


def test_standard_52_is_complete():
    cards = standard_52()
    assert len(cards) == 52
    assert len(set(cards)) == 52  # Card is frozen/hashable; all distinct
    assert {c.suit for c in cards} == set(Suit)
    assert {c.rank for c in cards} == set(Rank)


def test_draw_removes_from_pile():
    deck = Deck(random.Random(0))
    deck.new_round()
    hand = deck.draw(8)
    assert len(hand) == 8
    assert deck.remaining == 44


def test_same_seed_same_order():
    a = Deck(random.Random(42))
    b = Deck(random.Random(42))
    a.new_round()
    b.new_round()
    assert a.draw(52) == b.draw(52)


def test_different_seed_different_order():
    a = Deck(random.Random(1))
    b = Deck(random.Random(2))
    a.new_round()
    b.new_round()
    assert a.draw(52) != b.draw(52)


def test_new_round_restores_full_deck():
    deck = Deck(random.Random(0))
    deck.new_round()
    deck.draw(30)
    deck.new_round()
    assert deck.remaining == 52


def test_overdraw_raises():
    deck = Deck(random.Random(0))
    deck.new_round()
    deck.draw(50)
    try:
        deck.draw(3)
        assert False, "expected ValueError"
    except ValueError:
        pass
