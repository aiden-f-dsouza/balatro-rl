"""Validate the sim's scoring against the REAL game via balatrobot.

Closes the Phase 0 roadmap item "validate scoring against the real game on a
few hands". Requires the live bridge running in another terminal:

    uvx balatrobot serve

For each seed it deals a real hand, plays the best 5-card hand our evaluator
finds, and asserts the real game's resulting score equals score_hand() on the
exact same cards (level 1, no jokers). Exits non-zero on any mismatch.

    uv run python scripts/validate_scoring_vs_real.py

Notes / assumptions, flagged honestly:
  - Uses the RED deck + WHITE stake (v1 scope). RED grants +1 discard, which
    does not affect a hand's score, so it is irrelevant to scoring validation.
  - One play per seeded run from a fresh round, so the real score is read
    directly from round.chips (which starts at 0).
"""

from __future__ import annotations

import json
import sys
import urllib.request
from itertools import combinations

from balatro_sim.cards import Card, Rank, Suit
from balatro_sim.scoring import score_hand

API = "http://127.0.0.1:12346"
SEEDS = [f"VALIDATE{i}" for i in range(12)]

RANK_MAP: dict[str, Rank] = {str(int(r)): r for r in Rank if r < Rank.TEN}
RANK_MAP.update({"T": Rank.TEN, "10": Rank.TEN, "J": Rank.JACK, "Q": Rank.QUEEN,
                 "K": Rank.KING, "A": Rank.ACE})
SUIT_MAP = {"S": Suit.SPADES, "H": Suit.HEARTS, "D": Suit.DIAMONDS, "C": Suit.CLUBS}


def call(method: str, params: dict | None = None) -> dict:
    payload = {"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}
    req = urllib.request.Request(
        API, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as r:
        resp = json.load(r)
    if "error" in resp:
        raise RuntimeError(f"{method} failed: {resp['error']}")
    return resp["result"]


def to_card(card_json: dict) -> Card:
    v = card_json["value"]
    return Card(RANK_MAP[v["rank"]], SUIT_MAP[v["suit"]])


def best_five(hand: list[Card]) -> tuple[int, ...]:
    return max(
        combinations(range(len(hand)), 5),
        key=lambda idx: score_hand([hand[i] for i in idx]).total,
    )


def validate_seed(seed: str) -> dict:
    if call("gamestate")["state"] != "MENU":
        call("menu")
    call("start", {"deck": "RED", "stake": "WHITE", "seed": seed})
    call("select")
    hand = [to_card(c) for c in call("gamestate")["hand"]["cards"]]
    idx = best_five(hand)
    ours = score_hand([hand[i] for i in idx])
    real_chips = call("play", {"cards": list(idx)})["round"]["chips"]
    return {
        "seed": seed,
        "hand_type": ours.hand_type.value,
        "cards": [hand[i] for i in idx],
        "ours": ours.total,
        "real": real_chips,
        "match": ours.total == real_chips,
    }


def main() -> int:
    try:
        call("health")
    except Exception as e:  # noqa: BLE001 - top-level guard with a clear message
        print(f"Cannot reach BalatroBot at {API}. Start it with `uvx balatrobot serve`.\n{e}")
        return 2

    rows = [validate_seed(s) for s in SEEDS]
    call("menu")  # leave the game at a clean state

    print(f"{'seed':<11} {'hand type':<16} {'ours':>6} {'real':>6}  cards")
    for r in rows:
        flag = "" if r["match"] else "  <-- MISMATCH"
        cards = " ".join(repr(c) for c in r["cards"])
        print(f"{r['seed']:<11} {r['hand_type']:<16} {r['ours']:>6} {r['real']:>6}  {cards}{flag}")

    covered = sorted({r["hand_type"] for r in rows})
    mismatches = [r for r in rows if not r["match"]]
    print(f"\n{len(rows) - len(mismatches)}/{len(rows)} hands match the real game.")
    print(f"hand types covered ({len(covered)}): {', '.join(covered)}")
    if mismatches:
        print("FAIL: scoring diverges from the real game on the rows marked above.")
        return 1
    print("PASS: sim scoring matches the real game on every hand.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
