# ROADMAP.md

Phased plan. A phase is done when its "Done when" holds. Do not start the next
phase's agent work before the current sim work is validated.

## Phase 0: engine + heuristic baseline (2-4 weeks)
- [x] cards, hands, scoring core with hand-checked tests
- [x] joker system + a few archetype jokers
- [x] deck.py: 52-card deck, shuffle with a seedable RNG, draw to hand size
- [x] engine.py: round/ante state machine (blind select -> play/discard ->
      cash out -> shop -> repeat), money, blind requirements, win/lose
- [x] shop.py: minimal shop (offer jokers + reroll + buy/sell), economy
- [x] agents/heuristic_agent.py: flush / strongest-hand + simple economy
- [x] agents/random_agent.py: uniform over legal_actions() (smoke-tests the loop)
- [x] install Lovely + Steamodded + coder/balatrobot; drive the REAL game with
      a scripted policy; validate 3 scoring cases from tests against the real game
      (scripts/validate_scoring_vs_real.py: 12/12 hands match across High Card,
      Pair, Two Pair, Flush)
- [x] deck modifiers modeled from real-game data (7 in-scope decks, default RED);
      ante-1 blinds + small-blind cash-out validated live (D12)
- Done when: heuristic clears antes 1-2 consistently in sim; scoring validated
  against the real game on a few hands; you can step the real game programmatically.
  ALL THREE MET -> Phase 0 complete.

## Phase 1: RL on the simulator (3-6 weeks)
- [ ] balatro_env/: Gymnasium env, observation encoder, factored+masked actions
- [ ] balatro_env/rewards.py: start sparse (per-blind clear, ante bonus, death),
      add potential-based economic shaping only if learning stalls
- [ ] tests/test_env.py: check_env passes; masks are always correct
- [ ] agents/ppo_train.py: MaskablePPO via sb3-contrib, SubprocVecEnv, W&B logging
- [ ] modal/sweep.py: parallel seed/hparam sweep on CPU containers
- Done when: trained agent decisively beats random and matches or beats the
  heuristic on the reduced game, with W&B curves showing learning.

## Phase 2: scale + hybrid (4-8 weeks)
- [ ] expand sim toward full rules: more jokers, boss blinds, planet cards
- [ ] in-hand play helper: enumerate 5-card subsets, score exactly, compare to PPO
- [ ] eval/benchmark.py: fixed-seed evaluation harness
- Done when: agent reaches mid antes (4-6) on the fuller game; ablation shows
  whether the search helper helps.

## Phase 3: bridge to the real game (2-4 weeks)
- [ ] bridge/live_backend.py + adapter.py: same obs/masks/actions, live backend
- [ ] measure sim-to-real gap; fix the worst sim inaccuracies; re-validate
- [ ] modal/eval_batch.py: batch eval across fixed seeds
- Done when: the agent plays full real-game runs unattended and clears several
  antes; you report an honest fixed-seed win rate (mirror BalatroBench method).

## Stretch (not promised)
Reliably clearing ante 8. Even prompted frontier LLMs only hit ~60% on the
easiest settings, so treat this as aspirational, not a milestone.
