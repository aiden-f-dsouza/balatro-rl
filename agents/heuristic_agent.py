"""Heuristic baseline: exact best-5-card play, flush chasing, simple economy.

Decision rules, in priority order (deterministic given engine state):

  Playing:
    1. Score all C(8,5)=56 five-card plays exactly (with current jokers);
       if the best one clears the remaining blind requirement, play it.
    2. Flush chase: with exactly 4 of one suit and a discard left, discard
       the 4 off-suit cards.
    3. Weak hand: if the best play is below the per-hand pace
       (remaining requirement / hands left) and a discard is left, discard
       the lowest unpaired cards.
    4. Otherwise play the best 5-card hand.

  Shop: buy the most preferred affordable offer (xmult > conditional mult >
  flat mult > chips) while a joker slot is free and at least $5 stays in
  reserve for interest. Never rerolls or sells.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations

from balatro_sim.config import V1_MAX_JOKERS
from balatro_sim.engine import (
    Action,
    BuyJoker,
    Discard,
    Engine,
    LeaveShop,
    Phase,
    PlayHand,
    SelectBlind,
)
from balatro_sim.scoring import score_hand


class HeuristicAgent:
    SHOP_PREFERENCE = ("cavendish", "jolly", "joker", "sly")
    MONEY_RESERVE = 5

    def act(self, engine: Engine) -> Action:
        if engine.phase is Phase.BLIND_SELECT:
            return SelectBlind()
        if engine.phase is Phase.PLAYING:
            return self._play_or_discard(engine)
        if engine.phase is Phase.SHOP:
            return self._shop_action(engine)
        raise ValueError(f"No action to take in phase {engine.phase}.")

    def _play_or_discard(self, engine: Engine) -> Action:
        best, best_score = self._best_five(engine)
        need = engine.blind_requirement - engine.round_score

        if best_score >= need:
            return PlayHand(best)

        if engine.discards_left > 0:
            suit, count = Counter(c.suit for c in engine.hand).most_common(1)[0]
            if count == 4:
                off_suit = tuple(
                    i for i, c in enumerate(engine.hand) if c.suit is not suit
                )
                return Discard(off_suit)

            if best_score < need / engine.hands_left:
                rank_counts = Counter(c.rank for c in engine.hand)
                unpaired = sorted(
                    (i for i, c in enumerate(engine.hand) if rank_counts[c.rank] == 1),
                    key=lambda i: int(engine.hand[i].rank),
                )
                if unpaired:
                    return Discard(tuple(sorted(unpaired[:5])))

        return PlayHand(best)

    def _best_five(self, engine: Engine) -> tuple[tuple[int, ...], int]:
        best, best_score = (), -1
        for idx in combinations(range(len(engine.hand)), 5):
            total = score_hand(
                [engine.hand[i] for i in idx], jokers=engine.jokers
            ).total
            if total > best_score:
                best, best_score = idx, total
        return best, best_score

    def _shop_action(self, engine: Engine) -> Action:
        if len(engine.jokers) < V1_MAX_JOKERS:
            affordable = [
                (slot, joker)
                for slot, joker in enumerate(engine.shop.offers)
                if joker is not None
                and engine.money - joker.cost >= self.MONEY_RESERVE
            ]
            if affordable:
                slot, _ = min(affordable, key=lambda sj: self._preference(sj[1].key))
                return BuyJoker(slot)
        return LeaveShop()

    def _preference(self, key: str) -> int:
        try:
            return self.SHOP_PREFERENCE.index(key)
        except ValueError:
            return len(self.SHOP_PREFERENCE)
