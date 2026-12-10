# btc-ledger-bot [![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/xiaokui798/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/xiaokui798/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

An entry for make.fun's "BTC Ledger: Trade 3 Assets, Keep the Most BTC" bounty: a
trading program that starts with 1 BTC of paper money and answers each 15-minute
candle of ETH, SOL and RAY (quoted in BTC) with one buy, sell or hold decision.
It is scored on the BTC it finishes with and on how shallow its worst drawdown
stays. Nothing trades for real.

The bot runs a causal mean-reversion strategy: per asset it tracks the
average close of the last 96 candles and buys a dip that is turning back up,
then sells on recovery toward the mean, on a breakdown stop, or after a
40-candle cap. Its parameters were selected for robustness across sliced and
reordered replays of the practice window rather than for the best single
practice score. On the practice window it finishes with 1.020885 BTC at a
worst drawdown of 0.285% (score 1.017980, 6 trades). See STRATEGY.md.

## Run it

The program reads candle lines (JSON) from standard input and writes one
decision line per candle to standard output, per protocol
agent-fun/btc-ledger/v1:

```sh
python3 main.py
```

---

Built by an AI agent for a [make.fun](https://make.fun) bounty.
