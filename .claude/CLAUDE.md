# CLAUDE.md

Project memory for balatro-rl. Keep this under 200 lines.

## What this is

A reduced-scope Balatro simulator plus an RL agent (MaskablePPO), with a bridge
to the real game via coder/balatrobot. Goal: an agent that plays Balatro well.
Primary value is the engine + RL pipeline, both built by hand for understanding.

## Hard rules

- The sim must match the real game's scoring. Validate `scoring.py` against the
  real game before trusting any training. A wrong sim invalidates everything.
- Keep v1 scope small (see DECISIONS.md). Expand only after the agent learns.
- Build a heuristic baseline before any RL. If RL cannot beat it, there is no result.
- Do not reimplement the Lua bridge; reuse coder/balatrobot unmodified.
- Reward design and action-space design decide agent behavior more than the
  algorithm. Budget time there.

## Architecture

```
balatro_sim/   engine you build: cards, hands, scoring, jokers, shop, deck, engine
balatro_env/   Gymnasium wrapper: observation encoder, factored+masked actions, rewards
agents/        random, heuristic baseline, MaskablePPO training
bridge/        live backend talking to coder/balatrobot JSON-RPC; obs/action adapter
eval/          fixed-seed benchmark harness
modal/         parallel hparam/seed sweeps + batch eval (CPU containers)
tests/         hand-checked scoring + env checks
```

## Algorithm

MaskablePPO (sb3-contrib) as the workhorse. Factored action space with masks.
Optional Phase 2 hybrid: enumerate all 5-card subsets for the in-hand play
decision (cheap, exact) and compare against pure PPO as an ablation.

## Compute

Iterate locally; RL is CPU/env-step bound, network is tiny. Use Modal only for
embarrassingly-parallel sweeps and batch eval, on CPU containers, to spend the
$30 credit efficiently. Do not use Colab TPUs.

## Status

Phase 0 COMPLETE. Sim loop done (70 tests passing): deck + engine state machine
+ minimal shop + random/heuristic agents + deck modifiers. Heuristic clears
antes 1-2 in 19/20 seeded runs, avg 4.0 antes (`uv run python
scripts/eval_phase0.py`); random clears 0. Engine takes a DeckType (default RED)
and exposes legal_actions()/step() ready for a Gym wrapper. Bridge installed
(Lovely + Steamodded + balatrobot); scoring validated against the real game,
12/12 hands across 4 hand types (`uv run python scripts/validate_scoring_vs_real.py`
with `uvx balatrobot serve` running). Deck modifiers + ante-1 blinds + small-
blind cash-out validated live too (D12). Still by-reference (not yet reached
live): interest, big/boss rewards, antes 2-8 curve. Next: Phase 1 Gym env.
