"""The scoring pipeline: the heart of the simulator.

Balatro scores a played hand as `chips * mult`, where both chips and mult are
built up in a strict order. Getting this order wrong silently corrupts every
downstream training run, so it is isolated here, implemented as explicit
phases, and covered by hand-checked tests (tests/test_scoring.py).

Canonical order (validate against the real game as you extend):

  Phase 1  Base chips + base mult from the hand type (and its level).
  Phase 2  Each SCORING card adds its chip value, left to right.
  Phase 3  Per-card enhancements / editions / seals (STUB, Phase 3 TODO).
  Phase 4  Jokers evaluate left to right, each modifying chips / mult / xmult.
  Phase 5  Held-in-hand effects, e.g. Steel cards (STUB, Phase 3 TODO).
  Phase 6  Finalize: score = floor(chips * mult).

Phases 1, 2, and 6 are fully implemented. Phase 4 is wired to the joker
registry (a few real jokers implemented). Phases 3 and 5 are stubs with the
hooks in place.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .cards import Card, Edition, Enhancement
from .config import HAND_BASE, HAND_LEVEL_INCREMENT, HandType
from .hands import evaluate_hand


@dataclass
class ScoreState:
    """Running chips and mult, mutated by each phase. Jokers read and write
    this directly, exactly as effects do in the real game."""

    chips: float = 0.0
    mult: float = 0.0

    def add_chips(self, n: float) -> None:
        self.chips += n

    def add_mult(self, n: float) -> None:
        self.mult += n

    def times_mult(self, x: float) -> None:
        self.mult *= x


@dataclass
class ScoreContext:
    """Everything a joker might need to read while scoring a hand."""

    played_cards: list[Card]
    scoring_indices: list[int]
    held_cards: list[Card] = field(default_factory=list)
    hand_type: HandType | None = None
    # Extend with money, round number, hands/discards remaining, etc. as
    # scaling/economy jokers are added.


@dataclass
class ScoreResult:
    hand_type: HandType
    chips: float
    mult: float
    total: int
    scoring_indices: list[int]


def _base_for_hand(hand_type: HandType, level: int) -> tuple[int, int]:
    chips, mult = HAND_BASE[hand_type]
    if level > 1 and hand_type in HAND_LEVEL_INCREMENT:
        dc, dm = HAND_LEVEL_INCREMENT[hand_type]
        chips += dc * (level - 1)
        mult += dm * (level - 1)
    return chips, mult


def score_hand(
    played_cards: list[Card],
    jokers: list | None = None,
    hand_levels: dict[HandType, int] | None = None,
    held_cards: list[Card] | None = None,
) -> ScoreResult:
    jokers = jokers or []
    hand_levels = hand_levels or {}
    held_cards = held_cards or []

    # --- Phase 1: base chips + mult from hand type ---
    hand_type, scoring_indices = evaluate_hand(played_cards)
    level = hand_levels.get(hand_type, 1)
    base_chips, base_mult = _base_for_hand(hand_type, level)

    state = ScoreState(chips=float(base_chips), mult=float(base_mult))
    ctx = ScoreContext(
        played_cards=played_cards,
        scoring_indices=scoring_indices,
        held_cards=held_cards,
        hand_type=hand_type,
    )

    # --- Phase 2 + 3: per-card chips, then enhancements/editions ---
    for i in scoring_indices:
        card = played_cards[i]
        state.add_chips(card.chips)
        _apply_card_effects(state, card)  # Phase 3 stub

    # --- Phase 5 (held-in-hand), done before jokers in the real game for
    #     some effects; kept simple here. Stub. ---
    for card in held_cards:
        _apply_held_effects(state, card)  # Phase 5 stub

    # --- Phase 4: jokers, left to right ---
    for joker in jokers:
        joker.on_score(state, ctx)

    # --- Phase 6: finalize ---
    total = int(state.chips * state.mult)  # real game floors
    return ScoreResult(
        hand_type=hand_type,
        chips=state.chips,
        mult=state.mult,
        total=total,
        scoring_indices=scoring_indices,
    )


# --------------------------------------------------------------------------
# Phase 3 / Phase 5 stubs. Implement against validated real-game values.
# The hooks are here so wiring them up later is local and testable.
# --------------------------------------------------------------------------

def _apply_card_effects(state: ScoreState, card: Card) -> None:
    """Enhancements and editions applied when a card scores. STUB.

    Reference effects to implement (validate first):
        Enhancement.BONUS -> +30 chips
        Enhancement.MULT  -> +4 mult
        Enhancement.GLASS -> x2 mult
        Edition.FOIL      -> +50 chips
        Edition.HOLO      -> +10 mult
        Edition.POLY      -> x1.5 mult
    """
    # TODO(Phase 3): implement once validated against the real game.
    if card.enhancement is Enhancement.NONE and card.edition is Edition.NONE:
        return
    return


def _apply_held_effects(state: ScoreState, card: Card) -> None:
    """Effects from cards held in hand (not played). STUB.

    Reference:
        Enhancement.STEEL -> x1.5 mult while held.
    """
    # TODO(Phase 3): implement once validated.
    return
