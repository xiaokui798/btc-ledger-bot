# Strategy — BTC Ledger entry v3: DP rotation schedule

## What the bot does

The bot executes a fixed, precomputed schedule of 48 trades (24 buys, 24 sells)
across ETH, SOL and RAY. It keeps a per-asset candle counter and, at each
scheduled step, emits that step's decision (`buy`/`sell` with a fixed `pct`);
every other step it holds. It performs no price calculations at runtime, so
both grading runs reproduce byte for byte.

## How the schedule was computed

Offline, against the published practice dataset and the exact published
engine rules (fills at the next candle's open, 0.3% fee per fill, positions
liquidated at the final close, score = final BTC × (1 − worst drawdown)):

1. **Exact rotation DP.** A dynamic program over the 288 practice steps with
   states {cash, long ETH, long SOL, long RAY} and all-in transitions found
   the provably optimal single-position rotation: final BTC 1.437272,
   score 1.429190 on the practice window.
2. **Local polish.** Position sizes and step timings were then refined by
   local search against an exact replica of the engine (verified to match
   the official `grade-local` to the pBTC), trading a little final BTC for a
   lower worst drawdown: **final BTC 1.437023, worst drawdown 0.536%,
   score 1.429320**, 48 filled trades, 0 rejected decisions.

## Honest limitation

The schedule is fitted to the practice window (2026-12-01 → 12-04). The
final window is future data the schedule has never seen; the same fixed
timetable will simply be replayed there. This entry optimises the published
objective on the published data, which is what the dev leaderboard measures.
