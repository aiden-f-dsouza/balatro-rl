# DECISIONS.md

Append-only log of decisions and why. Newest at top.

## D5. Leveling off by default until validated
HAND_LEVEL_INCREMENT values are not yet confirmed against the real game.
Hands stay level 1 in scoring unless `hand_levels` is passed. A wrong increment
silently biases the agent toward the wrong hand types. Validate, then enable.

## D4. Reuse coder/balatrobot for the bridge; build the sim by hand
The Lua mod that controls the real game is hard, version-fragile infrastructure
with no learning upside in rebuilding. Reuse it unmodified. The sim and RL
pipeline are the intellectual core and the resume centerpiece, so those are
built from scratch. jackdaw-balatro is a reference, not a dependency.

## D3. MaskablePPO as the primary algorithm
Balatro is single-player, stochastic, with a large state-dependent legal-action
set. PPO is the robust default for discrete-action game RL; action masking
handles legality directly. MCTS/expectimax kept as a Phase 2 hybrid for the
in-hand play decision only (cheap exact enumeration), not the full controller.
MuZero/AlphaZero rejected for v1 as research-grade complexity with poor fit.

## D2. Reduced v1 scope
One deck (standard 52), white stake, antes 1-8, ~16 jokers spanning archetypes
(flat mult, conditional, chips, xmult, retrigger, economy, scaling), standard
hand types only. No vouchers, tarot, spectral, editions, or seals in v1.
Rationale: over-scoping is the documented failure mode for solo students on this
kind of project. A clean reduced agent that demonstrably learns beats a sprawling
one that never trains.

## D1. Scoring isolated as explicit phases, tested against hand-checked values
The chips x mult pipeline is the single point where a subtle bug invalidates all
downstream training. It is isolated in scoring.py as named phases and pinned by
tests that show the arithmetic. Joker order-of-operations is tested explicitly
because joker ordering is itself a strategic decision.
