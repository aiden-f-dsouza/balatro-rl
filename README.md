# balatro-rl

A reduced-scope Balatro simulator and reinforcement-learning agent, with a
bridge to the real game. The goal is an agent that plays Balatro well, built
on a fast, faithful, hand-tested engine.

## Current state (Phase 0, in progress)

Implemented and tested:
- `balatro_sim/cards.py`: ranks, suits, chip values, enhancements/editions (effects come later).
- `balatro_sim/hands.py`: poker hand detection, including which cards score.
- `balatro_sim/scoring.py`: the `chips x mult` pipeline as explicit phases. Phases 1, 2, 6 done; jokers wired; enhancements/held-card effects stubbed.
- `balatro_sim/jokers.py`: extensible joker system with a few real jokers spanning archetypes.
- `tests/`: 22 hand-checked tests (hand detection + scoring arithmetic + joker order-of-operations).

Not built yet (see `.claude/ROADMAP.md`): the game loop / state machine, shop and economy, deck and RNG, the Gymnasium environment, agents, the live-game bridge, and Modal sweeps.

## Setup

Uses [uv](https://docs.astral.sh/uv/). Core sim has light deps (just numpy) so
tests run without installing the RL stack.

```bash
uv sync                  # core sim + dev (pytest)
uv run pytest -q         # should print "22 passed"

uv sync --extra rl       # Phase 1: gymnasium, SB3, sb3-contrib, torch, wandb
uv sync --extra bridge   # Phase 3: requests (talks to coder/balatrobot)
uv sync --extra sweep    # Modal, for parallel sweeps / batch eval
```

Quick check:

```python
from balatro_sim import score_hand, C, make
score_hand([C("AH"), C("KH"), C("9H"), C("5H"), C("2H")]).total          # 288 (flush)
score_hand([C("AH"), C("AS"), C("KD"), C("5C"), C("2H")],
           jokers=[make("joker"), make("cavendish")]).total              # 576
```

## The one rule that matters most

The scoring pipeline must match the real game. Before trusting any training
run, open the real game through the bridge, play a few of the exact hands in
`tests/test_scoring.py`, and confirm the scores match. A sim that scores
differently from the real game will train an agent that fails the moment it is
bridged. Validate early and often.

## Reusing existing infrastructure

Do not rebuild the Lua mod. The real-game bridge uses
[`coder/balatrobot`](https://github.com/coder/balatrobot) (Lovely + JSON-RPC)
unmodified. `jackdaw-balatro` is a useful reference reimplementation; consult
it when in doubt, but the engine here is your own so you understand every line.
