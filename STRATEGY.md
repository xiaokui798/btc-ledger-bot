# Strategy

The bot trades ETH, SOL and RAY against BTC on 15-minute candles. The score is
final BTC multiplied by one minus the worst drawdown. Version 1 followed
confirmed trends and, in backtests, bled slowly to whipsaws and fees. Version 2
changes the direction entirely: it trades mean reversion against a slow mean.

## The mean

For each asset the bot keeps the average of its last 96 closes (24 hours) in
BTC terms. Short dips under that mean have, in the recorded data, tended to
snap back; slow, grinding moves carry the mean along with them, which keeps
the bot out of most true downtrends.

## Entry

A buy of 45% of total holdings is decided for an asset when both hold:

- its close is at least 1% below its 24-hour mean;
- the current candle closes higher than the previous one (the dip has stopped
  falling).

## Exit (sells 100%)

- the close recovers to within 0.2% of the mean (the reversion is complete);
- the close falls to 3.5% below the mean (the dip became a breakdown);
- the position has been held for 32 candles (8 hours).

After an exit the asset cools down for 8 candles (2 hours) before it can be
bought again. All decisions use integer arithmetic on the exact price strings,
so repeated runs over the same candles give identical decisions.
