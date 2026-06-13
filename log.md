# Project Log

A narrative record of what we did each session — the story behind the commits,
including the dead ends and the findings that aren't obvious from the code.
For the *why* behind specific decisions, see `.claude/DECISIONS.md`; for the
plan, `.claude/ROADMAP.md`.

---

## Day 1 — 2026-06-12

**Goal for the day:** finish the Phase 0 simulator loop so a full Balatro run is
playable in sim, add a heuristic baseline agent, and — once that was done —
stand up the real-game bridge and validate the sim against actual Balatro.

We ended the day with **Phase 0 complete**: 70 passing tests, a heuristic that
clears antes 1–2 in 19/20 seeded runs, and the simulator's scoring confirmed
against the real game on live hands.

### Where we started

The repo was a scaffold: a clean, hand-checked scoring core (`cards`, `hands`,
`scoring`, `jokers`, `config`) with 22 passing tests, and not much else. The
scoring pipeline (chips × mult, in explicit phases) was the trustworthy
foundation — the rule was "don't regress it."

First surprise before writing any code: the real project was nested under
`balatro-rl-scaffold/balatro-rl/`, with **byte-identical duplicates** of the
core modules also sitting loose at the repo root (leftovers from unzipping).
We flattened everything to the root so there's a single source of truth, and
deleted the zip. Second surprise: `uv` couldn't hardlink because the repo lives
under **OneDrive**, which rejects hardlinks — so we pinned `link-mode = "copy"`
in `pyproject.toml`. (If installs ever error with "incompatible hardlinks,"
that's the fix.)

### Building the Phase 0 loop

We built the loop bottom-up, test-first where it was natural, each piece its own
commit:

- **`deck.py`** — a standard 52-card deck with a seedable RNG and full reshuffle
  each round. Seeding is the whole game: one `random.Random(seed)` per run means
  a run replays identically, which we'll lean on hard for RL and for validation.
- **`shop.py`** — a deliberately minimal shop: offer jokers from the existing
  registry, reroll, buy, sell. No packs/vouchers/consumables (out of v1 scope).
- **`engine.py`** — the round/ante state machine: `BLIND_SELECT → PLAYING →
  (auto cash-out) SHOP → next blind`, across antes 1–8, with win/lose terminals.
  The key design choice: the engine exposes `legal_actions()` + `step(action)`
  with actions as frozen dataclasses, so the Phase 1 Gymnasium wrapper can mask
  over the legal set without any refactor. Cash-out is automatic (no decision
  there); no blind-skipping in v1 (skip tags are out of scope, so skipping would
  be strictly worse).
- **`agents/`** — a `RandomAgent` (uniform over legal actions; the floor) and a
  `HeuristicAgent` that enumerates all 5-card subsets, plays the exact best hand,
  chases 4-card flushes, and buys jokers by archetype preference while keeping a
  $5 interest reserve.

First eval: random cleared **0** antes (as it should), heuristic cleared antes
1–2 in **19/20** seeded runs and even won one full run to ante 8.

### Standing up the real-game bridge

With the loop green, we set up the live bridge to validate scoring against actual
Balatro — the check the whole project's trust depends on. This was a guided
install on the Windows machine:

- Good news along the way: **Lovely and Steamodded were already installed**
  (`version.dll` in the game folder, `smods` already in the mods directory). We
  only needed to add the **balatrobot** mod. A useful find: balatrobot now ships
  as a `uvx` tool — `uvx balatrobot serve` launches the game with a JSON-RPC API
  on `127.0.0.1:12346` — much simpler than the old manual-clone route.
- The folder gotcha that trips everyone: the `Mods/` folder is **not** in the
  Steam game directory; it's in `%AppData%\Balatro\Mods\`, and that folder only
  exists after the game has been launched once. We hit exactly that — the data
  folder didn't exist until first launch.

Once `uvx balatrobot api health` returned `{"status":"ok"}`, the bridge was live.

### Validating the sim against reality

We wrote `scripts/validate_scoring_vs_real.py`, which drives the live game over
seeded runs: it deals a real hand, plays the best 5-card hand our evaluator
finds, and asserts the **real game's score equals our `score_hand()`** on the
same cards. Result: **12/12 seeded hands matched exactly**, across High Card,
Pair, Two Pair, and Flush. The scoring core is validated.

(Findings while probing the API: cards are encoded `<SUIT>_<RANK>` — e.g. `H_A`
for the ace of hearts — which is *reversed* from our `C("AH")` helper, so the
harness maps between them. The `start` method accepts a `seed`, which is what
makes the whole validation reproducible.)

### Two things the validation surfaced

1. **No Balatro deck is "base."** Validating on the RED deck, the round dealt
   **4 discards, not 3** — the Red Deck grants +1. That exposed a latent design
   flaw: the engine was hardcoding base rules as if deck-neutral. So we modeled
   decks explicitly: the engine now takes a `DeckType` (default RED) and applies
   a `DeckModifier`, with values **read directly from the live game** for the 7
   decks expressible with our current knobs (RED, BLUE, YELLOW, BLACK, PAINTED,
   ABANDONED, CHECKERED). The 8 decks that need out-of-scope features (vouchers,
   consumables, spectral, economy/scoring changes) are deliberately *omitted*,
   not faked as base. Aligning the default to RED also made the sim match the
   deck the scoring harness runs on. The heuristic baseline nudged up to 4.0 avg
   antes with the extra discard.

2. **The economy numbers were right.** We validated them live too: ante-1 blinds
   read 300/450/600 (exactly our config), and beating the small blind with 2
   hands left paid $3 reward + $2 unused-hands = $5, matching our cash-out
   formula. No values needed changing. Interest and big/boss rewards weren't
   exercised (held under $5; those blinds not reached), so they stay
   canonical-by-reference until a longer run hits them.

### State at end of Day 1

- **Phase 0 complete.** All three "Done when" conditions hold: heuristic clears
  antes 1–2 in sim, scoring validated against the real game, game is steppable
  programmatically.
- **70 tests passing.** Engine exposes the masked-action interface Phase 1 needs.
- Bridge installed and working; reusable scoring-validation harness committed.

### Next session

Phase 1: the Gymnasium environment — observation encoder and factored, masked
action space — which the engine's `DeckType` + `legal_actions()`/`step()`
interface is already shaped for. Then sparse rewards and a MaskablePPO baseline
that has to beat this heuristic to count as a result.
