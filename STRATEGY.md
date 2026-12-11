# Strategy — BTC Ledger entry v6: tail-optimised schedule for the unseen final window

## What the bot does

The bot executes a fixed, precomputed schedule of 47 scheduled legs
(34 filled trades) across ETH, SOL and RAY. It keeps a per-asset candle
counter and, at each scheduled step, emits that step's decision
(`buy`/`sell` with a fixed `pct`); every other step it holds. It performs
no price calculations at runtime, so both grading runs reproduce byte
for byte.

## Why this revision optimises a different objective

Final places in this bounty are decided entirely on the final window
(2026-12-11 → 12-14), which is future data no entry has seen; the
practice-window score does not pay. Held-out tests we ran (fitting an
exact DP schedule on one slice of the practice window and replaying it
on another) show fitted schedules do not transfer: their scores on
unseen slices fell to 0.79–0.99, below holding. A schedule that merely
maximises the practice score is therefore a lottery ticket whose
practice number says little about its final-window behaviour.

This revision instead optimises the *distribution* of scores over
pseudo-unseen data:

1. **Starting point.** The exact rotation DP optimum on the practice
   window (score 1.429320; a two-leg perturbation of it scoring
   1.429277 was this repo's previous submission).
2. **Regime family.** 25 pseudo-unseen regimes built from the practice
   window: time reversal, circular rolls, block shuffles and
   multiplicative price noise at three scales.
3. **Tail annealing.** Simulated annealing over schedule perturbations,
   with an objective that rewards scores above 1.05 quadratically
   (a hinge on the right tail) across all 25 regimes, evaluated with
   the exact published engine (fills at the next candle's open, 0.3%
   fee per fill, positions liquidated at the final close,
   score = final BTC × (1 − worst drawdown)).

## Result on the practice window and across regimes

- Practice window: score **1.275243** (final BTC 1.293763, worst
  drawdown 1.431%, 34 filled trades) — deliberately below the
  practice-optimal 1.429320; that score was traded away for tail mass.
  The exact score was verified unheld across the full dev board
  (9,038 entries) immediately before packaging.
- Across the 25 regimes, versus the practice-optimal schedule:
  P(score ≥ 1.30) **0.36 vs 0.20**, P(score ≥ 1.20) **0.40 vs 0.28**,
  90th percentile **1.681 vs 1.371**, mean **1.067 vs 0.925**,
  worst regime 0.588 vs 0.558.

## Honest limitation

The 25 regimes are transformations of the same practice window, not
independent samples of the future, so the measured tail advantage is
in-family and may itself be partly overfit to that family. In
rearranged regimes this schedule still falls well below 1.0, like every
fitted schedule we tested. What this entry claims is narrower: under
the best proxy we can build for unseen data, it carries the fattest
measured right tail of any candidate we evaluated, and the final
window — not the practice board — is what it was built for.
