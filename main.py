"""BTC Ledger entry bot - causal副版 (final): per-asset mean reversion,
robustness-tuned on multi-slice stress tests (see ROBUSTNESS.md).

Protocol agent-fun/btc-ledger/v1: reads one 15-minute candle JSON per line
on stdin and answers exactly one decision JSON per line on stdout. Prices
are exact integer strings in pBTC; all arithmetic is integer-only, no
randomness, no network - identical inputs give identical outputs.

Strategy: per-asset mean reversion against the 96-candle (24h) mean of
closes. Buy when the close dips to the asset's entry deviation below the
mean and turns up; sell on recovery toward the mean, on an overshoot trail
(after the close crosses back above the mean, sell when it falls 0.30%
under its post-entry peak, hard take at +1.2% over the mean), on a -4.0%
breakdown stop, or after a 10h hold cap; 2h cooldown after each exit.
Parameters were chosen to maximise the worst score across 8 data slices
(forward / reversed / halves / 4 block-shuffled regimes), not the forward
score alone: worst slice 0.9939 vs 0.9800 for the v4 candidate, forward
1.017980, reversed 1.011792.

NOT submitted: prepared only, awaiting Michael's explicit order.
"""
import json
import sys

STEP_MS = 15 * 60_000
SLOW = {'ETH': 96, 'SOL': 96, 'RAY': 96}
BUY_DEV = {'ETH': -120, 'SOL': -125, 'RAY': -176}
EXIT_DEV = {'ETH': -30, 'SOL': -30, 'RAY': -20}
STOP_DEV = {'ETH': -400, 'SOL': -400, 'RAY': -400}
SIZE = {'ETH': 50, 'SOL': 30, 'RAY': 66}
MAX_HOLD = {'ETH': 40, 'SOL': 40, 'RAY': 40}
COOLDOWN = {'ETH': 8, 'SOL': 8, 'RAY': 8}
HOLD = {"action": "hold"}


TRAIL = 30
CAP_DEV = 120
ARM_DEV = 0


class St:
    __slots__ = ("closes", "held", "pending", "entry_step", "cool", "step", "armed", "peak")

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending = None
        self.entry_step = -1
        self.cool = -1
        self.step = -1
        self.armed = False
        self.peak = 0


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
                st.armed = False
                st.peak = 0
            else:
                st.cool = st.step + COOLDOWN[asset]
        st.pending = None
    k = int(close)
    prev = st.closes[-1] if st.closes else k
    st.closes.append(k)
    slow = SLOW[asset]
    if len(st.closes) > slow + 2:
        st.closes = st.closes[-(slow + 2):]
    if len(st.closes) < slow:
        return HOLD
    mean = sum(st.closes[-slow:]) // slow
    dev = (k - mean) * 10000 // mean if mean else 0
    if st.held:
        if k > st.peak:
            st.peak = k
        if dev >= ARM_DEV:
            st.armed = True
        trail_hit = st.armed and st.peak > 0 and (st.peak - k) * 10000 >= st.peak * TRAIL
        plain_exit = dev >= EXIT_DEV[asset] and not st.armed
        if trail_hit or plain_exit or dev >= CAP_DEV or dev <= STOP_DEV[asset] or st.step - st.entry_step >= MAX_HOLD[asset]:
            st.pending = ("sell", t)
            return {"action": "sell", "pct": 100}
        return HOLD
    if st.step <= st.cool:
        return HOLD
    if dev <= BUY_DEV[asset] and k > prev:
        st.pending = ("buy", t)
        return {"action": "buy", "pct": SIZE[asset]}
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
