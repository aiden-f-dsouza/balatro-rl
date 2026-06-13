"""The round/ante state machine: a full run from ante 1 to win/lose.

Phases and transitions:

    BLIND_SELECT --SelectBlind--> PLAYING
    PLAYING --PlayHand--> PLAYING | SHOP (blind beaten, auto cash-out)
                                  | WON  (ante 8 boss beaten)
                                  | LOST (hands exhausted, score short)
    PLAYING --Discard---> PLAYING
    SHOP --BuyJoker/SellJoker/Reroll--> SHOP
    SHOP --LeaveShop----> BLIND_SELECT (next blind / next ante)

Agents (and later the Gymnasium wrapper) consume this through two calls:
`legal_actions()` -> the exact list of legal Action values, and `step(action)`.
Actions are frozen dataclasses so they are hashable and comparable, which is
what a masked discrete action space needs.

v1 decisions (see DECISIONS.md):
  - Cash-out is automatic on a blind win: no agent decision exists there.
  - No blind skipping: skip tags are out of v1 scope, so skipping would be
    strictly dominated. Re-add when tags arrive.
  - Boss blinds are plain blinds with the higher requirement; boss effects
    are out of v1 scope.

TODO(validate): blind requirements (placeholder curve in config), cash-out
money math (see config), and that won runs end at the boss win (we skip the
final cash-out/shop since nothing can be spent after a win).
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum
from itertools import combinations

from .cards import Card
from .config import (
    BLIND_BASE_REQUIREMENT,
    BLIND_CASH_REWARD,
    DECK_MODIFIERS,
    INTEREST_CAP,
    V1_ANTES,
    DeckType,
)
from .deck import Deck, build_deck
from .jokers import Joker
from .scoring import score_hand
from .shop import Shop, sell_value


class Phase(Enum):
    BLIND_SELECT = "blind_select"
    PLAYING = "playing"
    SHOP = "shop"
    WON = "won"
    LOST = "lost"


# ----- Actions --------------------------------------------------------------

@dataclass(frozen=True)
class SelectBlind:
    pass


@dataclass(frozen=True)
class PlayHand:
    indices: tuple[int, ...]  # 1-5 indices into engine.hand


@dataclass(frozen=True)
class Discard:
    indices: tuple[int, ...]  # 1-5 indices into engine.hand


@dataclass(frozen=True)
class BuyJoker:
    slot: int  # shop offer slot


@dataclass(frozen=True)
class SellJoker:
    index: int  # index into engine.jokers


@dataclass(frozen=True)
class Reroll:
    pass


@dataclass(frozen=True)
class LeaveShop:
    pass


Action = SelectBlind | PlayHand | Discard | BuyJoker | SellJoker | Reroll | LeaveShop


class Engine:
    def __init__(self, seed: int | None = None, deck: DeckType = DeckType.RED):
        self.rng = random.Random(seed)
        self.deck_type = deck
        mod = DECK_MODIFIERS[deck]
        self.base_hands = mod.hands
        self.base_discards = mod.discards
        self.hand_size = mod.hand_size
        self.max_jokers = mod.joker_slots

        self.deck = Deck(self.rng, build_deck(mod.composition))
        self.shop = Shop(self.rng)

        self.phase = Phase.BLIND_SELECT
        self.ante = 1
        self.blind_index = 0  # 0 small, 1 big, 2 boss
        self.money = mod.starting_money
        self.jokers: list[Joker] = []

        # Per-round state, set by SelectBlind.
        self.hand: list[Card] = []
        self.hands_left = 0
        self.discards_left = 0
        self.round_score = 0
        self.blind_requirement = 0

    # ----- Legal actions ----------------------------------------------------

    def legal_actions(self) -> list[Action]:
        if self.phase is Phase.BLIND_SELECT:
            return [SelectBlind()]

        if self.phase is Phase.PLAYING:
            subsets = [
                idx for k in range(1, 6) for idx in combinations(range(len(self.hand)), k)
            ]
            actions: list[Action] = [PlayHand(s) for s in subsets]
            if self.discards_left > 0:
                actions += [Discard(s) for s in subsets]
            return actions

        if self.phase is Phase.SHOP:
            actions = []
            if len(self.jokers) < self.max_jokers:
                actions += [
                    BuyJoker(i)
                    for i, j in enumerate(self.shop.offers)
                    if j is not None and self.money >= j.cost
                ]
            actions += [SellJoker(i) for i in range(len(self.jokers))]
            if self.money >= self.shop.reroll_cost:
                actions.append(Reroll())
            actions.append(LeaveShop())
            return actions

        return []  # WON / LOST: terminal

    # ----- Transitions ------------------------------------------------------

    def step(self, action: Action) -> None:
        if self.phase is Phase.BLIND_SELECT and isinstance(action, SelectBlind):
            self._start_round()
        elif self.phase is Phase.PLAYING and isinstance(action, PlayHand):
            self._play(action.indices)
        elif self.phase is Phase.PLAYING and isinstance(action, Discard):
            if self.discards_left <= 0:
                raise ValueError("No discards left.")
            self._take_from_hand(action.indices)
            self.discards_left -= 1
            self._refill_hand()
        elif self.phase is Phase.SHOP and isinstance(action, BuyJoker):
            self._buy(action.slot)
        elif self.phase is Phase.SHOP and isinstance(action, SellJoker):
            self.money += sell_value(self.jokers.pop(action.index))
        elif self.phase is Phase.SHOP and isinstance(action, Reroll):
            if self.money < self.shop.reroll_cost:
                raise ValueError("Cannot afford reroll.")
            self.money -= self.shop.reroll_cost
            self.shop.reroll()
        elif self.phase is Phase.SHOP and isinstance(action, LeaveShop):
            self._advance_blind()
        else:
            raise ValueError(f"Illegal action {action} in phase {self.phase}.")

    def _start_round(self) -> None:
        self.blind_requirement = BLIND_BASE_REQUIREMENT[self.ante][self.blind_index]
        self.round_score = 0
        self.hands_left = self.base_hands
        self.discards_left = self.base_discards
        self.deck.new_round()
        self.hand = self.deck.draw(self.hand_size)
        self.phase = Phase.PLAYING

    def _play(self, indices: tuple[int, ...]) -> None:
        played = self._take_from_hand(indices)
        result = score_hand(played, jokers=self.jokers, held_cards=self.hand)
        self.round_score += result.total
        self.hands_left -= 1

        if self.round_score >= self.blind_requirement:
            self._win_round()
        elif self.hands_left == 0:
            self.phase = Phase.LOST
        else:
            self._refill_hand()

    def _win_round(self) -> None:
        if self.ante == V1_ANTES and self.blind_index == 2:
            self.phase = Phase.WON
            return
        # Auto cash-out. Interest is computed on money held before this
        # cash-out's earnings (TODO validate, see config).
        interest = min(self.money // 5, INTEREST_CAP)
        self.money += BLIND_CASH_REWARD[self.blind_index] + self.hands_left + interest
        self.shop.open()
        self.phase = Phase.SHOP

    def _buy(self, slot: int) -> None:
        offer = self.shop.offers[slot]
        if offer is None:
            raise ValueError(f"Shop slot {slot} is empty.")
        if len(self.jokers) >= self.max_jokers:
            raise ValueError("Joker slots full.")
        if self.money < offer.cost:
            raise ValueError("Cannot afford joker.")
        self.money -= offer.cost
        self.jokers.append(self.shop.take(slot))

    def _advance_blind(self) -> None:
        self.blind_index += 1
        if self.blind_index == 3:
            self.blind_index = 0
            self.ante += 1
        self.phase = Phase.BLIND_SELECT

    def _take_from_hand(self, indices: tuple[int, ...]) -> list[Card]:
        if not 1 <= len(indices) <= 5:
            raise ValueError("Select 1 to 5 cards.")
        if len(set(indices)) != len(indices):
            raise ValueError("Duplicate card indices.")
        if any(i < 0 or i >= len(self.hand) for i in indices):
            raise ValueError("Card index out of range.")
        taken = [self.hand[i] for i in indices]
        self.hand = [c for i, c in enumerate(self.hand) if i not in set(indices)]
        return taken

    def _refill_hand(self) -> None:
        self.hand += self.deck.draw(self.hand_size - len(self.hand))
