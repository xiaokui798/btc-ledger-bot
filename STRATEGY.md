# Strategy — BTC Ledger backup entry: causal mean reversion

## What the bot does

The bot trades causally — every decision uses only candles seen so far, so it
behaves the same way on any data, including the unseen final window. Per asset
(ETH, SOL, RAY against BTC) it tracks the average close of the last 96
candles (24 h) in integer arithmetic:

- **Buy** when the close is at least the asset's dip threshold below that
  mean and the current candle closes higher than the previous one (the dip is
  turning): ETH −120 bp at 50% size, SOL −125 bp at 30%, RAY −176 bp at 66%.
- **Sell everything** when the close recovers to the exit line (ETH/SOL
  −30 bp from the mean, RAY −20 bp), when it falls to −400 bp below the mean
  (breakdown stop), or after 40 candles (10 h) in the position.
- **Overshoot trailing**: if a rebound carries the close back above the mean,
  the exit trails 0.30% under the best close instead of selling at the mean,
  with a hard take at +120 bp over the mean. Weak rebounds still exit at the
  exit line.
- After an exit, an 8-candle (2 h) cooldown before re-entry on that asset.

The bot is deterministic: integer math only, no randomness, no clock, no
network. Both grading runs reproduce byte for byte.

## How the parameters were chosen

Not by maximising the practice-window score. The strategy was evaluated on
eight replays of the practice data (forward, time-reversed, two halves, and
four block-shuffled recombinations) and the parameters were selected to
maximise the **worst** slice score subject to a forward score ≥ 1.005 and at
least 4 trades, after a sensitivity pass that found and defused three
fragile points in the earlier version (a knife-edge −350 bp stop, a jagged
position-size surface, and a cliff on the deep side of RAY's dip threshold).

Results (local simulator, an exact replica of the published engine):

| replay | score | final BTC | worst DD | trades |
|---|---|---|---|---|
| practice, forward | 1.017980 | 1.020885 | 0.285% | 6 |
| practice, reversed | 1.011792 | — | — | — |
| worst of 8 slices | 0.993905 | — | — | — |
| mean of 8 slices | 1.007147 | — | — | — |

All four block-shuffled stress replays finish above 1.0 BTC. The full
methodology and slice table are in the build record (ROBUSTNESS.md in the
development workspace).

## Honest limitation

Mean reversion on 15-minute candles is a modest edge, not a guarantee: on the
final window the result depends on how often prices dip below and recover to
their 24 h mean. The strategy's defence is that it risks a small, capped
fraction per trade, keeps drawdown shallow (0.285% on practice), and needs no
assumption about the future price path — unlike a fixed schedule, it reacts
to the data it is actually given.
