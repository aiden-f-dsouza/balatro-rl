"""Shop tests: offers, reroll pricing, buying slots, sell value."""

import random

from balatro_sim.jokers import JOKER_REGISTRY, Joker, make
from balatro_sim.shop import SHOP_SLOTS, Shop, sell_value


def test_open_rolls_offers_and_resets_reroll_cost():
    shop = Shop(random.Random(0))
    shop.open()
    assert len(shop.offers) == SHOP_SLOTS
    assert all(isinstance(j, Joker) for j in shop.offers)
    assert shop.reroll_cost == 5


def test_reroll_replaces_offers_and_costs_one_more():
    shop = Shop(random.Random(0))
    shop.open()
    assert shop.reroll_cost == 5
    shop.reroll()
    assert shop.reroll_cost == 6
    shop.reroll()
    assert shop.reroll_cost == 7
    assert all(isinstance(j, Joker) for j in shop.offers)


def test_reroll_cost_resets_next_shop():
    shop = Shop(random.Random(0))
    shop.open()
    shop.reroll()
    shop.open()
    assert shop.reroll_cost == 5


def test_take_empties_slot_and_reroll_refills_it():
    shop = Shop(random.Random(0))
    shop.open()
    taken = shop.take(0)
    assert isinstance(taken, Joker)
    assert shop.offers[0] is None
    shop.reroll()
    assert all(isinstance(j, Joker) for j in shop.offers)


def test_offers_are_seeded():
    a = Shop(random.Random(7))
    b = Shop(random.Random(7))
    a.open()
    b.open()
    assert [j.key for j in a.offers] == [j.key for j in b.offers]


def test_offers_come_from_registry():
    shop = Shop(random.Random(3))
    shop.open()
    assert all(j.key in JOKER_REGISTRY for j in shop.offers)


def test_sell_value_is_half_cost_floor_min_one():
    assert sell_value(make("joker")) == 1      # cost 2 -> 1
    assert sell_value(make("jolly")) == 1      # cost 3 -> 1
    assert sell_value(make("cavendish")) == 2  # cost 4 -> 2
