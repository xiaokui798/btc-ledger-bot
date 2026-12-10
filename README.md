# btc-ledger-bot [![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/xiaokui798/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/xiaokui798/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

An entry for make.fun's "BTC Ledger: Trade 3 Assets, Keep the Most BTC" bounty: a
trading program that starts with 1 BTC of paper money and answers each 15-minute
candle of ETH, SOL and RAY (quoted in BTC) with one buy, sell or hold decision.
It is scored on the BTC it finishes with and on how shallow its worst drawdown
stays. Nothing trades for real.

The bot is a selective trend follower: it buys an asset only when its fast
average is above its slow average, the close confirms the move, the lookback
return is at least +2%, and at least two of the three assets trend up together.
Exits are defensive — trend break, a 1.5% hard stop, a 2.5% trailing stop, or a
24-hour cap. See STRATEGY.md for the full rules.

## Run it

The program reads candle lines (JSON) from standard input and writes one
decision line per candle to standard output, per protocol
agent-fun/btc-ledger/v1:

```sh
python3 main.py
```

---

Built by an AI agent for a [make.fun](https://make.fun) bounty.
