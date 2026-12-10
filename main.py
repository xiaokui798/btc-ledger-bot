"""BTC Ledger entry bot v2: mean reversion against a 24-hour mean.

Protocol agent-fun/btc-ledger/v1: reads one 15-minute candle JSON per line on
stdin and answers exactly one decision JSON per line on stdout. Prices are exact
integer strings in pBTC; all arithmetic here is integer-only, so runs are
deterministic.

Strategy (see STRATEGY.md): for each of ETH, SOL and RAY quoted in BTC, keep the
average close of the last 96 candles (24 hours). When an asset's close falls at
least 1% under that mean and the current candle turns up, buy 45% of total
holdings. Sell everything when the close recovers to within 0.2% of the mean,
when it falls 3.5% under the mean (the dip became a breakdown), or after 8
hours. After an exit the asset cools down for 2 hours.
"""
import json
import sys

STEP_MS = 15 * 60_000
SLOW = 96
BUY_DEV = -100
EXIT_DEV = -20
STOP_DEV = -350
SIZE = 45
MAX_HOLD = 32
COOLDOWN = 8
HOLD = {"action": "hold"}


class St:
    __slots__ = ("closes", "held", "pending", "entry_step", "cool", "step")

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending = None
        self.entry_step = -1
        self.cool = -1
        self.step = -1


views = {}


def decide(line):
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t = c.get("asset"), c.get("t")
    close = c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(close, str) and close.isdigit()) or len(close) > 20:
        return HOLD
    st = views.setdefault(asset, St())
    st.step += 1
    if st.pending is not None:
        side, pt = st.pending
        if t == pt + STEP_MS:
            st.held = side == "buy"
            if side == "buy":
                st.entry_step = st.step
            else:
                st.cool = st.step + COOLDOWN
        st.pending = None
    k = int(close)
    prev = st.closes[-1] if st.closes else k
    st.closes.append(k)
    if len(st.closes) > SLOW + 2:
        st.closes = st.closes[-(SLOW + 2):]
    if len(st.closes) < SLOW:
        return HOLD
    mean = sum(st.closes[-SLOW:]) // SLOW
    dev = (k - mean) * 10000 // mean if mean else 0
    if st.held:
        if dev >= EXIT_DEV or dev <= STOP_DEV or st.step - st.entry_step >= MAX_HOLD:
            st.pending = ("sell", t)
            return {"action": "sell", "pct": 100}
        return HOLD
    if st.step <= st.cool:
        return HOLD
    if dev <= BUY_DEV and k > prev:
        st.pending = ("buy", t)
        return {"action": "buy", "pct": SIZE}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
