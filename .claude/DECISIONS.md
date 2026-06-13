# DECISIONS.md

Append-only log of decisions and why. Newest at top.

## D12. Decks modeled as explicit modifiers; economy validated live (resolves D11)
In Balatro no deck is "base", so the engine no longer hardcodes base per-round
values; it takes a DeckType (default RED) and applies a DeckModifier. We model
only the decks expressible with the knobs we have (hands, discards, starting
money, hand size, joker slots, deck composition), with values read directly
from the real game: RED +1 discard, BLUE +1 hand, YELLOW +$10, BLACK -1 hand
/+1 joker, PAINTED +2 hand size/-1 joker, ABANDONED no face cards (40),
CHECKERED spades+hearts (52). Decks needing out-of-scope features (GREEN
economy, MAGIC/NEBULA/GHOST/ZODIAC consumables-vouchers, ANAGLYPH tags, PLASMA
scoring, ERRATIC random composition) are deliberately omitted, not faked as
base. Default is RED (the v1 deck), so the sim now matches the deck the scoring
harness validates against. This resolves D11. Heuristic baseline shifted from
3.85 to 4.00 avg antes cleared with the extra discard (still 19/20 ante 2+).

Economy validated live (RED, ante 1): blind requirements 300/450/600 match
config exactly; small-blind cash-out paid $3 reward + $1/unused hand exactly
($4->$9 with 2 hands left). Interest and big/boss rewards not exercised (held
< $5; not reached) and remain canonical-by-reference. config.py comments now
record validated-vs-by-reference status; no values needed changing.

## D11. RED deck +1 discard is a known, unmodelled sim-vs-real gap
UPDATE: RESOLVED by D12 (decks are now modeled; RED default gives 4 discards).
Validating against the real game (RED deck) showed the round deals 4 discards,
not 3 — the Red Deck grants +1 discard. config.V1_DISCARDS_PER_ROUND is 3 (the
base). This does not affect scoring (validated independently), so it did not
block Phase 0, but the sim under-models discards by one for the RED deck. TODO:
either model deck modifiers or switch the documented v1 deck to a plain 52 with
base rules. Left unchanged for now to avoid perturbing the heuristic baseline
and its tests mid-validation.
Validating against the real game (RED deck) showed the round deals 4 discards,
not 3 — the Red Deck grants +1 discard. config.V1_DISCARDS_PER_ROUND is 3 (the
base). This does not affect scoring (validated independently), so it did not
block Phase 0, but the sim under-models discards by one for the RED deck. TODO:
either model deck modifiers or switch the documented v1 deck to a plain 52 with
base rules. Left unchanged for now to avoid perturbing the heuristic baseline
and its tests mid-validation.

## D10. Scoring validated against the real game via a scripted harness
scripts/validate_scoring_vs_real.py drives the live balatrobot JSON-RPC API
(reused unmodified, per D4): seeds a run, reads the dealt hand, plays the best
5-card hand, and asserts the real game's round.chips equals score_hand() on the
same cards. 12/12 seeded hands matched exactly across High Card, Pair, Two Pair,
and Flush. This is the validation the whole project's trust depends on (CLAUDE.md
hard rule) and it passed. The harness lives in scripts/ (not bridge/) because
bridge/ is reserved for the Phase 3 live RL backend; this is a one-shot
validation tool, not the training bridge. It needs the game running, so it is a
script, not a pytest test.

## D9. Repo flattened to root
The scaffold shipped nested at balatro-rl-scaffold/balatro-rl/ with byte-identical
duplicate modules also loose at the repo root. Flattened to the root and deleted
the duplicates and the extracted zip, so there is one source of truth. uv
link-mode is pinned to "copy" in pyproject because the repo lives under OneDrive,
which rejects uv's default hardlinking.

## D8. Engine exposes legal_actions() + step(); actions are frozen dataclasses
The agent interface is `legal_actions()` -> exact legal Action list and
`step(action)`. Actions are frozen dataclasses (SelectBlind, PlayHand, Discard,
BuyJoker, SellJoker, Reroll, LeaveShop) so they are hashable/comparable, which is
what a masked discrete action space needs in Phase 1 — the Gym wrapper can wrap
this without refactoring the engine. PlayHand/Discard enumerate every 1-5 card
subset of the hand (218 each at hand size 8).

## D7. Phase 0 loop simplifications (flagged, not silent)
- Cash-out is automatic on a blind win: no agent decision exists there, so it is
  not an action.
- No blind skipping in v1: skip tags are out of scope (D2), so skipping would be
  strictly dominated. Re-add when tags arrive.
- Boss blinds are plain blinds with the higher requirement; boss effects are out
  of v1 scope.
- A won run (ante 8 boss beaten) ends immediately at WON, skipping the final
  cash-out/shop, since nothing can be bought after winning.

## D6. Phase 0 economy values are placeholders pending bridge validation
The cash-out math (blind reward $3/$4/$5, $1 per unused hand, $1 interest per $5
held capped at $5), shop reroll cost ($5 base +$1 per reroll, reset each shop),
sell value (cost // 2, min $1), and 2 shop slots are best-effort real-game values.
They live in config.py / shop.py with TODO(validate) markers and must be confirmed
against the real game via the bridge before training is trusted. The blind
requirement curve was already a flagged placeholder in config.py.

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
