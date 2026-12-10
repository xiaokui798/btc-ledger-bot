# Strategy

The bot trades ETH, SOL and RAY against BTC on 15-minute candles. The score is
final BTC multiplied by one minus the worst drawdown, so the bot is built to
protect the equity curve first and to trade only when several independent
signals agree.

## Entry (per asset)

A buy of 30% of total holdings is decided only when all of these hold for that
asset at the same candle:

- the fast average of closes (8 candles) is above the slow average (32 candles);
- the close itself is above the fast average;
- the return over the last 32 candles is at least +2%;
- at least two of the three assets are in an uptrend (fast above slow, close
  above fast) at the same time — a market-breadth gate against isolated spikes.

One add-on buy of 20% is allowed per position when the close makes a new
16-candle high while the trend spread keeps widening.

## Exit (sells 100%)

- the close falls below the fast average (trend break);
- the close falls 1.5% under the entry reference close (hard stop);
- the close falls 2.5% under the highest close since entry (trailing stop);
- the position has been held for 96 candles (24 hours).

After an exit the asset cools down for 16 candles before it can be bought
again. All decisions use integer arithmetic on the exact price strings, so
repeated runs over the same candles give identical decisions.
