"""BTC Ledger entry bot: selective trend-following on ETH/SOL/RAY quoted in BTC.

Protocol agent-fun/btc-ledger/v1: reads one 15-minute candle JSON per line on stdin
and answers exactly one decision JSON per line on stdout. Prices are exact integer
strings in pBTC; all arithmetic here is integer-only, so runs are deterministic.

Strategy (see STRATEGY.md): an asset is bought only when its fast average is above
its slow average, its close is above the fast average, its return over the lookback
is at least 2%, and at least two of the three assets are in an uptrend at the same
time. Positions exit on a trend break, a 1.5% hard stop from the entry reference,
a 2.5% trailing stop from the highest close since entry, or after 24 hours.
"""

import json
import sys

STEP_MS = 15 * 60_000
FAST = 8
SLOW = 32
LOOKBACK = 32
MIN_RET_BPS = 200
BUY_PCT = 30
ADD_PCT = 20
TRAIL_BPS = 250
MAX_HOLD = 96
COOLDOWN = 16
HOLD = {"action": "hold"}


class AssetState:
    __slots__ = ("closes", "held", "pending", "entry_step", "peak_close", "added", "cooldown_until", "step", "entry_ref", "trend_up")

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending = None  # (side, t)
        self.entry_step = -1
        self.peak_close = 0
        self.added = False
        self.cooldown_until = -1
        self.step = -1
        self.entry_ref = 0
        self.trend_up = False


views = {}


def sma(closes, n):
    if len(closes) < n:
        return None
    return sum(closes[-n:]) // n


def decide(line):
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t = c.get("asset"), c.get("t")
    open_, close = c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isdigit() and isinstance(close, str) and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    st = views.setdefault(asset, AssetState())
    st.step += 1
    # Resolve the pending order: it filled only if this candle is the very next step.
    if st.pending is not None:
        side, pt = st.pending
        if t == pt + STEP_MS:
            st.held = side == "buy"
            if side == "buy":
                st.entry_step = st.step
                st.added = False
            else:
                st.cooldown_until = st.step + COOLDOWN
        st.pending = None
    k = int(close)
    st.closes.append(k)
    if len(st.closes) > SLOW + LOOKBACK + 8:
        st.closes = st.closes[-(SLOW + LOOKBACK + 8):]
    if st.held and k > st.peak_close:
        st.peak_close = k
    fast = sma(st.closes, FAST)
    slow = sma(st.closes, SLOW)
    if fast is None or slow is None or len(st.closes) <= LOOKBACK:
        return HOLD
    st.trend_up = fast > slow and k > fast
    if st.held:
        hard_stop = st.entry_ref > 0 and k * 10000 < st.entry_ref * (10000 - 150)
        trend_break = k < fast or hard_stop
        trail_hit = st.peak_close > 0 and (st.peak_close - k) * 10000 >= st.peak_close * TRAIL_BPS
        time_out = st.entry_step >= 0 and st.step - st.entry_step >= MAX_HOLD
        if trend_break or trail_hit or time_out:
            st.pending = ("sell", t)
            return {"action": "sell", "pct": 100}
        if not st.added and k >= max(st.closes[-17:-1] or [k]) and fast * 10000 >= slow * 10000 + slow * 30:
            st.added = True
            st.pending = ("buy", t)
            return {"action": "buy", "pct": ADD_PCT}
        return HOLD
    # Not held: look for a confirmed uptrend entry.
    if st.step <= st.cooldown_until:
        return HOLD
    past = st.closes[-LOOKBACK - 1]
    ret_bps = (k - past) * 10000 // past if past else 0
    breadth = sum(1 for v in views.values() if v.trend_up)
    if fast > slow and k > fast and ret_bps >= MIN_RET_BPS and breadth >= 2:
        st.pending = ("buy", t)
        st.peak_close = k
        st.entry_ref = k
        return {"action": "buy", "pct": BUY_PCT}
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
